// Two small excerpts from 24AfterYou, V8. The surrounding study is new.
// All geometry below is synthetic. This file has no machine interface.
'use strict';
const Brush = (() => {
  const EPS = 1e-7;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(v, hi));

  // V8, planner.js. Fractional span of AB inside a round-ended segment.
  function capsuleInterval(a,b,segment,radius) {
    const dx=b[0]-a[0],dy=b[1]-a[1],den=dx*dx+dy*dy;
    if(den<EPS*EPS)return null;
    const c=segment.a,d=segment.b;
    let low=Infinity,high=-Infinity;
    function circle(p) {
      const wx=a[0]-p[0],wy=a[1]-p[1],center=-(wx*dx+wy*dy)/den;
      const cross=wx*dy-wy*dx,disc=radius*radius-cross*cross/den;
      if(disc<=0)return;
      const half=Math.sqrt(disc/den),lo=Math.max(0,center-half),hi=Math.min(1,center+half);
      if(hi>lo){low=Math.min(low,lo);high=Math.max(high,hi);}
    }
    circle(c);circle(d);
    const len=segment.length;
    if(len>EPS) {
      const ux=(d[0]-c[0])/len,uy=(d[1]-c[1])/len,wx=a[0]-c[0],wy=a[1]-c[1];
      let lo=0,hi=1;
      for(const [start,delta,min,max] of [[wx*ux+wy*uy,dx*ux+dy*uy,0,len],[-wx*uy+wy*ux,-dx*uy+dy*ux,-radius,radius]]) {
        if(Math.abs(delta)<EPS){if(start<min||start>max){hi=-1;break;}}
        else {const x=(min-start)/delta,y=(max-start)/delta;lo=Math.max(lo,Math.min(x,y));hi=Math.min(hi,Math.max(x,y));}
        if(hi<=lo)break;
      }
      if(hi>lo){low=Math.min(low,lo);high=Math.max(high,hi);}
    }
    return high>low?[low,high]:null;
  }

  // V8, simulation-core.js. 'pressure' is a displacement proxy in mm.
  function footprint(radius, pressure, tapered = true) {
    const contactRadius=tapered?radius*(.22+.78*Math.sqrt(Math.max(0,pressure)/7)):radius;
    return contactRadius;
  }

  function paintAtEdge(coverage, wet, edge, across, phaseSeed, px, py, pressure, tooth, i) {
    const bristle=.5+.5*Math.cos(across*6.3+phaseSeed+.14*(px+py));
    coverage*=clamp(.73+.22*wet+.07*pressure/7-.30*edge**3*(1-bristle)-.28*(1-wet)*tooth[i],0,1);
    return coverage;
  }

  // Everything below is a new, isolated example for the paper.
  // Local coordinates in mm. u runs along the leaves, v across them.
  const nominalRadius = 7.5 * 1.07 / 2;
  const samples = 64;
  const extent = [32, 24];
  function leaf({ separation, relief }, side) {
    return Array.from({ length: samples + 1 }, (_, i) => {
      const t = i / samples;
      const belly = Math.sin(Math.PI * t);
      const arc = 1.8 * Math.sin(2 * Math.PI * t);
      const v = arc + side * (1.48 + (separation / 2 - 1.48) * belly);
      const u = 25 * (t - 0.5) + 0.95 * side;
      const depth = 5.3 * belly ** 0.84 - (side > 0 ? relief * belly ** 9 : 0);
      return { point: [16 + 0.8*u + 0.6*v, 12 - 0.6*u + 0.8*v], depth, t };
    });
  }

  // Measure the continuous open interval containing the centre of the sheet.
  // A segment takes the greater endpoint radius to bound its interpolated width.
  function opening(strokes) {
    const a = [10, 4], b = [22, 20]; // 20 mm transect, perpendicular to u
    let left = 0, right = 1;
    for (const stroke of strokes) {
      for (let j = 1; j < stroke.length; j++) {
        const p = stroke[j-1], q = stroke[j];
        const length = Math.hypot(q.point[0]-p.point[0], q.point[1]-p.point[1]);
        const radius = footprint(nominalRadius, Math.max(p.depth, q.depth));
        const hit = capsuleInterval(a, b, { a:p.point, b:q.point, length }, radius);
        if (!hit) continue;
        if (hit[0] <= 0.5 && hit[1] >= 0.5) return 0;
        if (hit[1] < 0.5) left = Math.max(left, hit[1]);
        else right = Math.min(right, hit[0]);
      }
    }
    return 20 * (right - left);
  }

  // A repeatable paper texture. Both pictures in a pair use the same sheet.
  function paper(size) {
    let seed = 93;
    return Float32Array.from({length:size}, () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    });
  }

  function render(study, pixelsPerMm = 18) {
    const width = extent[0]*pixelsPerMm, height = extent[1]*pixelsPerMm;
    const pixels = new Uint8ClampedArray(width * height * 4).fill(255);
    const tooth = paper(width * height);
    const mask = new Float32Array(width * height);
    const aa = 0.65 / pixelsPerMm;
    for (const side of [-1, 1]) {
      mask.fill(0);
      const pts = leaf(study, side);
      for (let j = 1; j < pts.length; j++) {
        const a = pts[j-1], b = pts[j];
        const [ax,ay] = a.point, [bx,by] = b.point;
        const dx = bx-ax, dy = by-ay, den = dx*dx + dy*dy;
        const outer = footprint(nominalRadius, Math.max(a.depth,b.depth)) + aa;
        const lo = (u,v) => Math.max(0, Math.floor((Math.min(u,v)-outer)*pixelsPerMm));
        const hi = (u,v,limit) => Math.min(limit, Math.ceil((Math.max(u,v)+outer)*pixelsPerMm));
        const x0 = lo(ax,bx), x1 = hi(ax,bx,width);
        const y0 = lo(ay,by), y1 = hi(ay,by,height);
        for (let y=y0; y<y1; y++) for (let x=x0; x<x1; x++) {
          const i = y*width+x, px = (x+.5)/pixelsPerMm, py = (y+.5)/pixelsPerMm;
          const t = clamp(((px-ax)*dx + (py-ay)*dy) / den, 0, 1);
          const distance = Math.hypot(px-ax-t*dx, py-ay-t*dy);
          const depth = a.depth + t*(b.depth-a.depth);
          const radius = footprint(nominalRadius, depth);
          if (distance >= radius+aa) continue;
          const coverage = clamp((radius+aa-distance)/(2*aa), 0, 1);
          const across = ((px-ax)*dy-(py-ay)*dx) / Math.sqrt(den);
          const edge = Math.min(1, distance/radius);
          const s = a.t + t*(b.t-a.t);
          // Fictional drag and striation for this illustration only.
          const wet = study.charge * (1 - 0.42*s);
          const alpha = paintAtEdge(coverage,wet,edge,across,side,px,py,depth,tooth,i);
          const fibre = Math.sin(9*across + .8*Math.cos(6*s)) + .6*Math.sin(27*across);
          const body = clamp(.84 + .22*wet + .11*fibre - .34*edge**3, 0, 1);
          // A path crossing itself deposits once in this proxy. A new stroke
          // gets a fresh mask, so overlaps between two strokes still accumulate.
          mask[i] = Math.max(mask[i], alpha*body);
        }
      }
      const ink = side < 0 ? [15,68,65] : [20,102,83];
      for (let i=0; i<mask.length; i++) {
        if (!mask[i]) continue;
        for (let k=0; k<3; k++) {
          const pos = 4*i+k;
          pixels[pos] += mask[i]*(ink[k]-pixels[pos]);
        }
      }
    }
    return {width, height, pixels};
  }

  return { capsuleInterval, footprint, leaf, opening, render };
})();
if (typeof module !== 'undefined') module.exports = Brush;
