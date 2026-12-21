# Window openings with ChatGPT

1. [Open the starter](https://docs.oasisengineering.com/ref/examples/window-opening/starter.html) and select **Copy prompt**.
   The [plain text version](starter/prompt.txt) has the same fields.
2. Paste that prompt into ChatGPT with your measurements, sketch and quote. Check the table.
3. Copy the JSON back to the starter and select **Draw three sheets**.
4. Review each sheet, save the measurements and HTML, then open the HTML and print to PDF.

## For an assistant with a repository checkout

Paste this into a new chat, attach your sketch, your notes and your window quote, and fill in the blanks.

```
I am a homeowner, not an engineer. I want to prepare a draft set of plans that I can take to a
local engineer.

Use the Oasis Blueprints sheet framework: https://github.com/oasiseng/Oasis-Blueprints
Start from its example "examples/window-opening" (a homeowner draft for widening window openings
in a concrete block house) and follow that example's README.
Read starter/prompt.txt. Use the measured JSON workflow in build_starter.js.
Keep the original sheet renderer, fonts, title block, audit and concept details.
If you cannot run the builder, give me the checked JSON for the browser starter
and the starter link. Do not substitute another renderer or invent missing data.

My project: <one or two sentences: which openings, how wide now, how wide I want them>.
Attached: my sketch with measurements, my notes, and the window quote.

Rules for this draft:
1. Draw only what I measured or told you. Do not invent dimensions. Ask me for any that are missing.
2. Do not choose any structural size or product (rebar, embedment, grout, epoxy, lintel). Show the
   detail from the framework's library and mark those items in red as "by the engineer".
3. Wind: use V = <___> mph, from the ASCE Hazard Tool (ASCE/SEI 7-22, Risk Category II), and
   Exposure <___>. Run the framework's wind kit for the pressure table and mark it
   "engineer to confirm".
4. List every red item as an open item on the first sheet.
5. Title block: my address, and "Homeowner draft: not engineered, not for permit". No engineer's
   name and no seal.
6. Give me the set as HTML and PDF. Then show me each sheet and ask me what to fix.
```
