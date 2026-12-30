#!/usr/bin/env python3
# Oasis-Blueprints · https://github.com/oasiseng/Oasis-Blueprints · MIT License, Copyright (c) 2026 Oasis Engineering, LLC
"""release_check.py - last check on a PDF before it is sealed: nothing hidden inside, and small enough to send.

    python release_check.py sheet-set.pdf [--limit 10] [--no-light]

print.py runs it by itself on a set that is issued for permit or released for construction.

1. Hidden content. Fails on text a reader cannot see, text off the sheet, notes, attached files, scripts, form
   fields, extra metadata and local file paths. What is visible on a sheet can always be read by software.
2. Size. Rewrites the PDF without waste, then lists the heaviest sheets. A large set is a warning, not a failure.
3. Light copy. Over the limit (MB), saves <name>-light.pdf beside the PDF, with heavy sheets turned into images.
   Each converted sheet is compared with the original, and a sheet that does not match stays as it was.
   The original PDF keeps its drawing. Text on a converted sheet can no longer be searched.

Run it before sealing. Rewriting a signed PDF breaks its signature, so a signed file is refused.
Exits 2 on hidden content, 3 on a signed file, 4 when PyMuPDF or Pillow is missing. Installs nothing.
"""
import argparse, io, os, re, sys
from pathlib import Path

LOCAL_PATH = re.compile(r"[A-Za-z]:\\\\?[\w. -]+\\|/(?:home|Users|mnt|tmp)/\w+")
META_OK = {"format", "title", "author", "subject", "creator", "producer", "creationDate", "modDate", "encryption"}
COLS, ROWS, BLOCK_IN, TOLERANCE = 9, 6, 0.12, 40


def signed(doc):
    return any(re.search(r"/ByteRange\s*\[", doc.xref_object(x, compressed=True)) for x in range(1, doc.xref_length()))


def hidden(doc):
    import pymupdf
    out = []
    if doc.embfile_count():
        out.append("%d attached file(s)" % doc.embfile_count())
    if doc.get_xml_metadata():
        out.append("an XMP metadata block")
    if doc.is_form_pdf:
        out.append("form fields")
    if doc.get_ocgs():
        out.append("layers that can be switched off")
    out += ["metadata field " + k for k, v in (doc.metadata or {}).items() if v and k not in META_OK]
    out += ["a local file path in the metadata (%s)" % k for k, v in (doc.metadata or {}).items() if v and LOCAL_PATH.search(str(v))]
    if any("/JavaScript" in doc.xref_object(x, compressed=True) or "/Launch" in doc.xref_object(x, compressed=True) for x in range(1, doc.xref_length())):
        out.append("a script or launch action")
    for n, page in enumerate(doc, 1):
        notes = len(list(page.annots() or []))
        if notes:
            out.append("sheet %d: %d note(s) or markup" % (n, notes))
        pix, z = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), colorspace=pymupdf.csGRAY, annots=False), 2
        buf, seen = pix.samples, 0
        for s in page.get_texttrace():
            text = "".join(chr(c[0]) for c in s["chars"]).strip()
            if not text:
                continue
            if LOCAL_PATH.search(text):
                out.append("sheet %d: a local file path, %r" % (n, text[:60]))
            box = pymupdf.Rect(s["bbox"]) * page.rotation_matrix
            r = box & page.rect
            why = "off the sheet" if r.is_empty else "too small to read" if s["size"] < 1.5 else "invisible" if s["type"] == 3 or s["opacity"] < 0.05 else ""
            if not why:                                  # nothing shows where the text is: white on white, or covered
                x0, x1, y0, y1 = int(r.x0 * z), min(pix.w, int(r.x1 * z) + 1), int(r.y0 * z), min(pix.h, int(r.y1 * z) + 1)
                rows = [buf[y * pix.stride + x0:y * pix.stride + x1] for y in range(y0, y1)]
                if rows and max(map(max, rows)) - min(map(min, rows)) < 12:
                    why = "covered or the same color as the paper"
            if why:
                seen += 1
                if seen <= 5:
                    out.append("sheet %d: text %s, %r" % (n, why, text[:60]))
        if seen > 5:
            out.append("sheet %d: %d more pieces of hidden text" % (n, seen - 5))
    return out


def pack(doc):
    return doc.tobytes(garbage=4, deflate=True, use_objstms=1)


def sheet_sizes(doc):
    import pymupdf
    out = []
    for i in range(len(doc)):
        one = pymupdf.open()
        one.insert_pdf(doc, from_page=i, to_page=i)
        out.append(len(pack(one)))
    return out


def worst(a, b, dpi):
    """largest difference between two pictures of one sheet, averaged over small squares, any color channel"""
    from PIL import Image, ImageChops
    size = (max(1, round(a.width / (dpi * BLOCK_IN))), max(1, round(a.height / (dpi * BLOCK_IN))))
    small = [p.convert("RGB").resize(size, Image.Resampling.BOX) for p in (a, b)]
    return max(hi for _, hi in ImageChops.difference(*small).getextrema())


def as_images(page, target):
    """draw one sheet as image tiles: pure black and white where that matches, 64 colors where it does not"""
    import pymupdf
    from PIL import Image
    full = page.rect
    m = page.get_pixmap(dpi=400)
    whole = Image.frombytes("RGB", (m.width, m.height), m.samples)
    for c in range(COLS):
        for r in range(ROWS):
            px = [round(whole.width * c / COLS), round(whole.height * r / ROWS), round(whole.width * (c + 1) / COLS), round(whole.height * (r + 1) / ROWS)]
            clip = pymupdf.Rect(px[0] / whole.width * full.width, px[1] / whole.height * full.height, px[2] / whole.width * full.width, px[3] / whole.height * full.height)
            pic = whole.crop(px)
            lo = pic.convert("L").getextrema()
            if lo[0] > 250:
                continue
            tile = pic.convert("L").point(lambda v: 255 if v > 175 else 0).convert("1", dither=Image.Dither.NONE)
            if worst(pic, tile, 400) > TOLERANCE:
                tile = pic.resize((pic.width * 3 // 4, pic.height * 3 // 4), Image.Resampling.BOX).quantize(64, dither=Image.Dither.NONE)
            b = io.BytesIO()
            tile.save(b, "PNG", optimize=True)
            target.insert_image(clip, stream=b.getvalue(), keep_proportion=False)


def light(doc, sizes, limit):
    import pymupdf
    from PIL import Image
    out, note, total = pymupdf.open(), [], sum(sizes)
    turn = [i for i in sorted(range(len(sizes)), key=lambda i: -sizes[i]) if sizes[i] > 700000]
    done = {}
    for i in turn:
        if total <= limit:
            break
        one = pymupdf.open()
        page = one.new_page(width=doc[i].rect.width, height=doc[i].rect.height)
        as_images(doc[i], page)
        small = len(pack(one))
        if small > .9 * sizes[i]:
            continue
        shots = [Image.frombytes("RGB", (m.width, m.height), m.samples) for m in (doc[i].get_pixmap(dpi=100), page.get_pixmap(dpi=100))]
        gap = worst(*shots, 100)
        if gap > TOLERANCE * 1.5:
            note.append("sheet %d kept as drawn: its image did not match" % (i + 1))
            continue
        done[i] = one
        total -= sizes[i] - small
    for i in range(len(doc)):
        out.insert_pdf(done[i] if i in done else doc, from_page=0 if i in done else i, to_page=0 if i in done else i)
    out.set_toc(doc.get_toc())
    out.set_metadata({k: v for k, v in (doc.metadata or {}).items() if k not in ("format", "encryption")})
    return out, sorted(i + 1 for i in done), note


def check(pdf, limit_mb=10, make_light=True):
    """returns the exit code and prints what it found"""
    try:
        import pymupdf
        from PIL import Image  # noqa: F401
    except ImportError:
        print("RELEASE CHECK NOT RUN: it needs PyMuPDF and Pillow (pip install pymupdf pillow).")
        return 4
    pdf = Path(pdf)
    doc = pymupdf.open(pdf)
    if signed(doc):
        print("RELEASE CHECK: this PDF is already signed. Run the check on the unsigned PDF, then seal.")
        return 3
    found = hidden(doc)
    data = pack(doc)
    if len(data) < pdf.stat().st_size:
        doc.close()
        tmp = pdf.with_suffix(".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, pdf)
        doc = pymupdf.open("pdf", data)
    size, limit = pdf.stat().st_size, limit_mb * 1e6
    print("RELEASE CHECK:\n - " + "\n - ".join("HIDDEN: " + f for f in found) if found else "release check: nothing hidden in the PDF")
    print("size: %.1f MB, %d sheets" % (size / 1e6, len(doc)))
    if size > limit:
        sizes = sheet_sizes(doc)
        top = sorted(range(len(sizes)), key=lambda i: -sizes[i])[:5]
        print("WARNING: over %g MB. Heaviest: %s" % (limit_mb, ", ".join("sheet %d %.1f MB" % (i + 1, sizes[i] / 1e6) for i in top)))
        if make_light and not found:
            small, turned, note = light(doc, sizes, limit)
            for n in note:
                print(" - " + n)
            if turned:
                name = pdf.with_name(pdf.stem + "-light.pdf")
                name.write_bytes(pack(small))
                print("light copy: %s, %.1f MB. Now images, matched to the original: sheets %s" % (name, name.stat().st_size / 1e6, ", ".join(map(str, turned))))
                print("Look at those sheets before sealing the light copy.")
                if name.stat().st_size > limit:
                    print("The light copy is still over %g MB. The other sheets would not get smaller as images." % limit_mb)
            else:
                print("No sheet would get smaller as an image, so there is no light copy.")
    print("Send the PDF, not the HTML: the HTML holds the whole project file. Seal last, and change nothing after.")
    return 2 if found else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Check a PDF for hidden content and size before it is sealed.")
    ap.add_argument("pdf"), ap.add_argument("--limit", type=float, default=10, help="size in MB that calls for a light copy")
    ap.add_argument("--no-light", action="store_true", help="only report, make no light copy")
    a = ap.parse_args()
    sys.exit(check(a.pdf, a.limit, not a.no_light))
