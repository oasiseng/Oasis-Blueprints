// Project-specific views use the embedded kit's model inches, dimensions,
// paper-sized annotations, patterns, scale checks and panel footer.
function windowPanel(P, slot) {
  const {W, D, rectangle, openings} = P.windowData;
  const o = openings[slot.index];
  const denFor = (w, h, marginX, marginY) =>
    [24, 32, 40, 48, 64, 96, 128, 192, 384, 768].find(d =>
      w / d + marginX < slot.w && h / d + marginY < slot.h);
  const inch = n => {
    if (n == null) return 'TBC';
    const q = Math.round(n * 8);
    if (Math.abs(q / 8 - n) > 1e-8) return n + '"';
    return Math.floor(q / 8) + ['', ' 1/8',' 1/4',' 3/8',' 1/2',' 5/8',' 3/4',' 7/8'][q % 8] + '"';
  };
  function draw(view, note = '') {
    const scale = view.den === 40 ? '5/16" = 1\'-0"' : scaleText(view.den);
    return panel(slot.num, slot.title, view.den, view.svg(), {style: at(slot), scale, note});
  }
  const middle = {anchor: 'middle'};
  if (slot.windowView === 'plan') {
    if (!rectangle) {
      // Independent wall fragments. The white space between them has no site meaning.
      const den = denFor(Math.max(...openings.map(a => a.width)), 8, 4, 9);
      const v = new View(den, 'segments');
      openings.forEach((a, i) => {
        const y = -i * den * 3, x = -a.width / 2;
        v.rect(x - den, y, x, y + 8, 'ex').rect(x, y, -x, y + 8, 'new').rect(-x, y, den - x, y + 8, 'ex');
        v.dimH(x, -x, y - v.pt(30), y, {text: inch(a.width)});
        v.text(a.id + ' / ' + a.room + ' / ' + (a.wall || 'wall TBC'), 0, y + 8 + v.pt(23), {...middle, cls:'th'});
      });
      return draw(v, 'Separate fragments. Positions and wall lengths to verify.');
    }
    const w = W * 12, h = D * 12, den = denFor(w, h, 2.6, 3.5);
    const v = new View(den,'walls'), fill = {fill: v.pat('wall')};
    v.rect(0,0,w,8,'o',fill).rect(0,h-8,w,h,'o',fill);
    v.rect(0,8,8,h-8,'o',fill).rect(w-8,8,w,h-8,'o',fill);
    v.dimH(0,w,h+v.pt(67),h,{text: W + ' ft'});
    v.dimV(0,h,-v.pt(67),0,{text: D + ' ft'});
    v.text('FRONT',w/2,-v.pt(60),{...middle,cls:'tm'});
    const unplaced = [];
    openings.forEach(a => {
      if (a.offset == null) { unplaced.push(a.id); return; }
      // Looking at each wall from outside reverses the rear and left axes.
      const l = a.offset, r = l + a.width, m = (l+r)/2, gap = v.pt(32);
      const [x,y,X,Y,tx,ty] = {
        front: [l,0,r,8,m,-gap], rear: [w-r,h-8,w-l,h,w-m,h+gap],
        left: [0,h-r,8,h-l,-gap,h-m], right: [w-8,l,w,r,w+gap,m]
      }[a.wall];
      v.rect(x,y,X,Y,'new').line((x+X)/2,(y+Y)/2,tx,ty + (ty < 0 ? v.pt(12) : ty > h ? -v.pt(6) : 0),'ld');
      v.text(a.id,tx,ty,{...middle,cls:'tN'});
    });
    return draw(v, unplaced.length ? 'Unplaced / ' + unplaced.join(', ') : 'Exterior only / openings in scope');
  }

  const existing = slot.windowView === 'existing', structure = slot.windowView === 'structure';
  const den = denFor(o.width, o.height + (o.sill ?? 0), structure ? 5.5 : 1.32, structure ? 2.1 : 1.45);
  const v = new View(den, 'wall-' + slot.num + '-' + slot.windowView);
  const x = existing && o.leftAdd != null ? o.leftAdd : 0;
  const width = existing ? o.existingWidth : o.width;
  const bottom = o.sill ?? 0, top = bottom + o.height;
  const pad = v.pt(24), end = o.width + pad;
  const concrete = {fill: structure ? v.pat('wall') : '#f4f1ea'};
  v.rect(-pad,0,end,top+pad,'o',concrete);
  if (o.sill != null) v.line(-pad-v.pt(6),0,end+v.pt(6),0,'o');
  if (width != null) {
    v.rect(x,bottom,x+width,top,existing ? 'o' : 'new',{fill: existing ? '#fff' : '#eaf1ff'});
    if (!structure && Math.min(width,o.height) > v.pt(11)) {
      const inset = v.pt(3); // Graphic frame symbol, no product or frame size assigned.
      v.rect(x+inset,bottom+inset,x+width-inset,top-inset,'o2');
      v.line(x+inset,bottom+inset,x+width-inset,top-inset,'dm');
    }
    v.dimH(x,x+width,-v.pt(22),0,{text:inch(width)});
    if (!structure) {
      v.dimV(bottom,top,end+v.pt(13),end,{text:inch(o.height)});
      if (bottom > v.pt(34)) v.dimV(0,bottom,end+v.pt(13),end,{text:inch(bottom)});
    }
  } else {
    v.text(o.kind === 'new' ? 'SOLID WALL' : 'WIDTH TBC',o.width/2,top/2,{...middle,cls:'tm'});
  }
  if (structure) {
    if (o.leftAdd != null) {
      const right = o.leftAdd + o.existingWidth;
      for (const [a,b] of [[0,o.leftAdd],[right,o.width]]) if (a < b)
        v.rect(a,bottom,b,top,'newH',{fill: v.pat('wall')});
      v.rect(o.leftAdd,bottom,right,top,'cutl');
    }
    const ex = end + v.pt(20);
    v.note('HEAD SUPPORT / LINTEL\nBY THE ENGINEER',o.width,top,ex,Math.max(top+v.pt(12),top/2+v.pt(32)),{kind:'R'});
    v.note('JAMBS AND CONNECTIONS\nBY THE ENGINEER',o.width,bottom+o.height/2,ex,top/2,{kind:'R'});
    v.note('HEIGHT ' + inch(o.height) + '\nSILL ' + inch(o.sill),o.width,bottom,ex,Math.min(-v.pt(4),top/2-v.pt(32)),{kind:o.sill == null ? 'R' : ''});
  }
  // With no leftAdd the existing opening is drawn at the left only because it has to go somewhere: say so on the view.
  const unknown = [o.sill == null ? 'sill' : '', existing && o.kind === 'widen' && o.leftAdd == null ? 'position' : ''].filter(Boolean).join(', ');
  return draw(v, unknown && unknown[0].toUpperCase() + unknown.slice(1) + ' TBC');
}
