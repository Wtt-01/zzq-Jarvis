'use strict';
/* ---- navigation map for the route hologram ----
   Two views of the same AMap street map, switchable at any time from the legend bar:
     · 3D 全息: tilted point-cloud hologram, the map is re-toned in the shader into a luminous
       blueprint (ink -> cyan-white, water -> blue, parks -> green, highways -> amber)
     · 2D 平面: flat north-up navigation map drawn at native detail with a vector route overlay,
       traffic colours, start / destination markers, a live scale bar, wheel zoom & drag pan */
const HOLO = { compass: [], on: false, prog: 0, until: 0, mesh: null, routeGrp: null, tag: null, end: new THREE.Vector3(), start: new THREE.Vector3(),
  zoom: 1, zoomGoal: 1, pan: new THREE.Vector2(), panGoal: new THREE.Vector2(), drag: null, tap: 0,
  yaw: 0, yawGoal: 0, yawVel: 0, spin: false, tilt: -0.93, tiltGoal: -0.93,
  mode: '3d', sw: 1, data: null, info: null, mapUrl: '', mapHalf: 1.28, mapSeq: 0 };
try { if (localStorage.getItem('jarvis.holoMode') === '2d') HOLO.mode = '2d'; } catch (_) {}
const HOLO_BASE = 1.82;
const HOLO_TILT = -0.93, HOLO_TILT_MIN = -1.26, HOLO_TILT_MAX = -0.34;
const holoRoot = new THREE.Group(); holoRoot.position.set(0, -0.3, 0); holoRoot.rotation.x = HOLO_TILT; holoRoot.scale.setScalar(HOLO_BASE); scene.add(holoRoot);
const holoSpin = new THREE.Group(); holoRoot.add(holoSpin);
const HU = { uProg: { value: 0 }, uTime: U.uTime, uPixel: U.uPixel };
const holoMat = new THREE.ShaderMaterial({
  uniforms: HU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `uniform float uProg,uTime,uPixel; attribute vec3 aFrom; attribute vec3 aCol; attribute vec4 aK; varying vec3 vC; varying float vA;
    // aK: kind (0 route pulse, 1 building, 2 grid, 3 beacon), along-route position, seed, size
    void main(){
      float kind=aK.x, seed=aK.z;
      float p=clamp(uProg*1.6-seed*0.6,0.0,1.0); p=p*p*(3.0-2.0*p);
      vec3 t=position;
      if(kind>0.5&&kind<1.5) t.z*=smoothstep(0.55,1.0,uProg);
      if(kind>2.5) t.z*=0.4+0.6*smoothstep(0.6,1.0,uProg);
      vec3 q=mix(aFrom,t,p);
      q.xy+=(1.0-p)*vec2(sin(seed*91.0+uTime),cos(seed*57.0+uTime))*0.12;
      vec4 mv=modelViewMatrix*vec4(q,1.0); gl_Position=projectionMatrix*mv;
      float r=length(t.xy); float fade=smoothstep(1.25,0.88,r);
      float a=1.0, s=aK.w;
      if(kind<0.5){ float f=fract(aK.y*4.0-uTime*0.32); float pulse=pow(1.0-f,14.0); a=0.18+0.75*pulse; s*=0.8+0.55*pulse; fade=1.0; }
      else if(kind<1.5){ a=0.35+0.15*sin(uTime*(0.6+seed)+seed*80.0); }
      else if(kind<2.5){ a=0.55; }
      else { a=0.55+0.3*sin(uTime*3.0+seed*20.0); fade=1.0; }
      gl_PointSize=s*uPixel*(7.0/-mv.z);
      vC=aCol; vA=a*fade*mix(0.4,1.0,p)*smoothstep(0.0,0.08,uProg);
    }`,
  fragmentShader: `varying vec3 vC; varying float vA; void main(){ vec2 d=gl_PointCoord-0.5; float r=dot(d,d)*4.0; if(r>1.0) discard; gl_FragColor=vec4(vC*vA*exp(-r*3.2),1.0); }`
});
/* Blueprint re-tone of the real AMap tiles: instead of classifying pixels with hard thresholds
   (which speckles anti-aliased text and turns pale building blocks into blue blotches), the map is
   re-inked by luminance — every dark pixel (labels, road casings, POI icons) becomes luminous cyan-white
   with its anti-aliasing intact — over a deep navy ground; only clearly coloured families (water,
   parks, amber highways) get a soft tint. The fade follows the square map edge, not an ellipse. */
const mapMat = new THREE.ShaderMaterial({
  uniforms: { uMap: { value: null }, uProg: HU.uProg, uR: { value: 1.28 } },
  transparent: true, depthWrite: false, blending: THREE.NormalBlending,
  vertexShader: `varying vec2 vUv; varying vec2 vP; void main(){ vUv=uv; vP=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform sampler2D uMap; uniform float uProg,uR; varying vec2 vUv; varying vec2 vP;
    void main(){
      vec3 c=texture2D(uMap,vUv).rgb;
      vec3 s=c*1.12-vec3(0.105,0.115,0.125);                 /* gentle contrast around paper-white ground */
      float lum=dot(s,vec3(0.299,0.587,0.114));
      float inv=max(0.0,1.0-lum);                            /* ink density: text, casings, icons, outlines */
      float water=smoothstep(0.09,0.30,s.b-s.r);             /* AMap water is clearly blue (b-r ~ 0.3) */
      float green=smoothstep(0.03,0.12,s.g-s.r)*(1.0-water);
      float hwy=smoothstep(0.16,0.36,s.r-s.b)*smoothstep(0.42,0.72,s.g)*(1.0-water);
      vec3 col=vec3(0.006,0.018,0.040);
      col=mix(col,vec3(0.022,0.090,0.170),water*0.95);
      col=mix(col,vec3(0.018,0.108,0.074),green*0.90);
      col=mix(col,vec3(0.560,0.330,0.085),hwy*0.92);
      col+=vec3(0.56,0.84,1.00)*pow(inv,1.45)*1.12;          /* smooth re-inking keeps edges crisp */
      float d=max(abs(vP.x),abs(vP.y));
      float alpha=smoothstep(uR,uR*0.90,d)*smoothstep(0.25,0.78,uProg)*0.97;
      gl_FragColor=vec4(col,alpha);
    }`
});
let mapMesh = null;
const TCOL = { '-1': [0.35, 0.78, 0.96], 0: [0.24, 0.84, 0.56], 1: [0.95, 0.68, 0.24], 2: [0.95, 0.30, 0.26], 3: [0.80, 0.14, 0.20] };
const C2 = { '-1': '#3bb8ff', 0: '#3ddc97', 1: '#ffc24a', 2: '#ff5b52', 3: '#d81f3a' };
const M2_FONT = '"Microsoft YaHei","PingFang SC","Noto Sans SC",system-ui,sans-serif';
function disposeRouteGrp() {
  if (!HOLO.routeGrp) return;
  HOLO.routeGrp.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) o.material.dispose();
  });
  holoSpin.remove(HOLO.routeGrp);
  HOLO.routeGrp = null;
}
function buildRouteTubes(holo) {
  const grp = new THREE.Group();
  const zTop = 0.018;
  /* dark casing beneath the route so it separates cleanly from bright roads */
  const allPts = [];
  holo.segs.forEach((sg, idx) => {
    const start = idx === 0 ? 0 : 1;
    for (let i = start; i < sg.p.length; i++) allPts.push(new THREE.Vector3(sg.p[i][0], sg.p[i][1], zTop - 0.008));
  });
  if (allPts.length >= 2) {
    const curve = new THREE.CatmullRomCurve3(allPts, false, 'centripetal');
    const bgGeo = new THREE.TubeGeometry(curve, Math.min(400, Math.max(24, allPts.length * 2)), 0.0105, 6, false);
    const bgMat = new THREE.MeshBasicMaterial({ color: 0x02070c, transparent: true, opacity: 0.78, depthWrite: false });
    const bgMesh = new THREE.Mesh(bgGeo, bgMat); bgMesh.renderOrder = 1; grp.add(bgMesh);
  }
  holo.segs.forEach(sg => {
    if (!sg.p || sg.p.length < 2) return;
    const pts = sg.p.map(q => new THREE.Vector3(q[0], q[1], zTop));
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
    const geo = new THREE.TubeGeometry(curve, Math.min(180, Math.max(8, pts.length * 2)), 0.0078, 8, false);
    const c = TCOL[sg.s] || TCOL[-1];
    const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(c[0], c[1], c[2]), transparent: true, opacity: 0.96, depthWrite: false });
    const tube = new THREE.Mesh(geo, mat); tube.renderOrder = 2; grp.add(tube);
  });
  return grp;
}
function holoBuild(holo, hasMap) {
  const P = [], F = [], C = [], K = [];
  const rnd = (a, b) => a + Math.random() * (b - a);
  const from = () => { const u = rnd(-1, 1), th = rnd(0, 6.283), r = 0.55 + 0.25 * Math.random(), s = Math.sqrt(1 - u * u); return [r * s * Math.cos(th), r * u, r * s * Math.sin(th) + 0.2]; };
  const add = (x, y, z, col, kind, along, size) => { P.push(x, y, z); F.push(...from()); C.push(...col); K.push(kind, along, Math.random(), size); };
  /* subtle pulse dots travelling along the crisp route ribbon */
  const route = [];
  holo.segs.forEach(sg => { for (let i = 1; i < sg.p.length; i++) route.push([sg.p[i - 1], sg.p[i], sg.s]); });
  let total = 0; route.forEach(r => { r.len = Math.hypot(r[1][0] - r[0][0], r[1][1] - r[0][1]); total += r.len; });
  const step = Math.max(total / 260, 0.012); let acc = 0;
  route.forEach(([a, b, s], idx) => {
    const len = route[idx].len, n = Math.max(1, Math.round(len / step));
    for (let i = 0; i < n; i++) {
      const f = i / n, x = a[0] + (b[0] - a[0]) * f, y = a[1] + (b[1] - a[1]) * f, along = (acc + len * f) / (total || 1);
      add(x, y, 0.025, TCOL[s] || TCOL[-1], 0, along, 1.7);
    }
    acc += len;
  });
  const rpts = route.map(r => r[0]);
  const near = (x, y) => { let d = 9; for (let i = 0; i < route.length; i += 2) { const [a, b] = route[i]; const vx = b[0] - a[0], vy = b[1] - a[1], L = vx * vx + vy * vy || 1e-9; const t = Math.max(0, Math.min(1, ((x - a[0]) * vx + (y - a[1]) * vy) / L)); d = Math.min(d, Math.hypot(x - a[0] - vx * t, y - a[1] - vy * t)); } return d; };
  /* buildings: keep sparse and off the route when a real map is loaded so roads and labels stay clear */
  const N = hasMap ? (small ? 14 : 26) : (small ? 90 : 180);
  const minDist = hasMap ? 0.14 : 0.06;
  for (let b = 0, tries = 0; b < N && tries < N * 10; tries++) {
    let x, y;
    if (Math.random() < 0.65 && rpts.length) { const p = rpts[Math.floor(Math.random() * rpts.length)]; x = p[0] + rnd(-0.42, 0.42); y = p[1] + rnd(-0.42, 0.42); }
    else { x = rnd(-1.1, 1.1); y = rnd(-1.1, 1.1); }
    if (Math.hypot(x, y) > 1.1) continue;
    const d = near(x, y); if (d < minDist) continue;
    const w = rnd(0.022, 0.048), dd = rnd(0.022, 0.048), h = (0.03 + Math.pow(Math.random(), 2.2) * (hasMap ? 0.22 : 0.38)) * (d < 0.3 ? 1.1 : 0.7);
    const col = Math.random() < 0.16 ? [0.95, 0.62, 0.35] : [0.35, 0.68, 0.92];
    const lv = Math.max(3, Math.round(h / 0.01));
    const cs = [[-w, -dd], [w, -dd], [w, dd], [-w, dd]];
    cs.forEach(([cx, cy]) => { for (let k = 0; k <= lv; k++) add(x + cx, y + cy, h * k / lv, col, 1, 0, 0.8); });
    for (let e = 0; e < 4; e++) { const [ax, ay] = cs[e], [bx, by] = cs[(e + 1) % 4]; for (let k = 1; k < 6; k++) { const f = k / 6; add(x + ax + (bx - ax) * f, y + ay + (by - ay) * f, h, col, 1, 0, 1.0); } }
    b++;
  }
  /* ground grid (fallback only when no AMap street map) */
  if (!hasMap) for (let g = -1.2; g <= 1.201; g += 0.15) for (let t = -1.2; t <= 1.2; t += 0.018) { add(g, t, 0, [0.3, 0.62, 0.9], 2, 0, 0.9); add(t, g, 0, [0.3, 0.62, 0.9], 2, 0, 0.9); }
  /* beacons: clean light column and ring at start (cyan) and destination (amber) */
  const S = holo.segs[0].p[0], lastSeg = holo.segs[holo.segs.length - 1], E = lastSeg.p[lastSeg.p.length - 1];
  [[S, [0.45, 0.88, 1.0], 0.30], [E, [1.0, 0.62, 0.25], 0.48]].forEach(([p, col, h]) => {
    for (let k = 0; k < 44; k++) add(p[0], p[1], h * k / 44, col, 3, 0, 1.7);
    for (let k = 0; k < 40; k++) { const a = k / 40 * 6.283; add(p[0] + Math.cos(a) * 0.055, p[1] + Math.sin(a) * 0.055, 0.01, col, 3, 0, 1.4); }
  });
  HOLO.start.set(S[0], S[1], 0.34); HOLO.end.set(E[0], E[1], 0.56);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aFrom', new THREE.Float32BufferAttribute(F, 3));
  g.setAttribute('aCol', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 4));
  return new THREE.Points(g, holoMat);
}

/* ================= 2D plan map (crisp native AMap detail + vector route overlay) ================= */
const M2 = { ui: null, box: null, mapCv: null, ovCv: null, mctx: null, octx: null, V: 0, dpr: 0, zoom: 1, zoomGoal: 1,
  pan: { x: 0, y: 0 }, panGoal: { x: 0, y: 0 }, drag: null, tap: 0, seq: 0, src: '', img: null, imgReady: false, cur: null, needMap: true, title: null, tools: null,
  geo: null, tileTz: 0, tileScale: 1 };
function m2ClampPanGoal() {
  const V = M2.V || 1, lim = V * (M2.zoomGoal - 1) / 2;
  M2.panGoal.x = Math.max(-lim, Math.min(lim, M2.panGoal.x));
  M2.panGoal.y = Math.max(-lim, Math.min(lim, M2.panGoal.y));
}
function m2Reset() { M2.zoomGoal = 1; M2.panGoal.x = 0; M2.panGoal.y = 0; M2.drag = null; M2.tap = 0; }
function m2ZoomAt(z1, cx, cy) {
  const V = M2.V || 1; z1 = Math.max(1, Math.min(8, z1));
  const z0 = M2.zoomGoal, k = z1 / z0;
  M2.panGoal.x = cx - (cx - M2.panGoal.x) * k;
  M2.panGoal.y = cy - (cy - M2.panGoal.y) * k;
  M2.zoomGoal = z1; m2ClampPanGoal();
}
function holoIs2d() { return HOLO.mode === '2d' && !!HOLO.mapUrl; }
function holo2dLive() { return HOLO.on && holoIs2d(); }
function m2Round(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}
function m2Chip(ctx, ax, ay, text, bg, fg, align, vAlign) {
  const V = M2.V;
  ctx.font = `600 12px ${M2_FONT}`;
  const w = Math.ceil(ctx.measureText(text).width) + 16, h = 24;
  let x = align === 'right' ? ax - w : align === 'center' ? ax - w / 2 : ax;
  let y = vAlign === 'bottom' ? ay - h : vAlign === 'middle' ? ay - h / 2 : ay;
  x = Math.max(8, Math.min(V - w - 8, x)); y = Math.max(8, Math.min(V - h - 12, y));
  /* keep chips clear of the title card, the zoom tools and the attribution */
  const br = M2.box.getBoundingClientRect();
  [M2.title, M2.tools, M2.srcEl].forEach(el => {
    if (!el) return;
    const r = el.getBoundingClientRect(), g = 6;
    const o = { l: r.left - br.left - g, t: r.top - br.top - g, r: r.right - br.left + g, b: r.bottom - br.top + g };
    if (x < o.r && x + w > o.l && y < o.b && y + h > o.t) { if (el !== M2.tools && el !== M2.srcEl) y = o.b; else x = o.l - w; }
  });
  x = Math.max(8, Math.min(V - w - 8, x)); y = Math.max(8, Math.min(V - h - 8, y));
  m2Round(ctx, x, y, w, h, 7); ctx.fillStyle = bg; ctx.fill();
  ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(255,255,255,.28)'; ctx.stroke();
  ctx.fillStyle = fg; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(text, x + 8, y + h / 2 + 0.6);
}
const m2Clip = (s, n) => { s = String(s || ''); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
const M2_TILES = new Map();
function m2TilePx(lng, lat, z) {
  const n = Math.pow(2, z), la = lat * Math.PI / 180;
  return [(lng + 180) / 360 * n * 256, (1 - Math.log(Math.tan(la) + 1 / Math.cos(la)) / Math.PI) / 2 * n * 256];
}
function m2Tile(z, x, y) {
  const k = z + '/' + x + '/' + y, hit = M2_TILES.get(k);
  if (hit) return hit;
  const rec = { img: null, ok: false, tries: 0, fail: false };
  M2_TILES.set(k, rec);
  const load = src => {
    const im = new Image(); im.decoding = 'async';
    im.onload = () => { rec.img = im; rec.ok = true; M2.needMap = true; };
    im.onerror = () => {
      /* local endpoint missing (HUD served some other way) -> fetch the CDN tile directly */
      if (rec.tries === 1) { rec.tries = 2; load(`https://webrd0${1 + ((x + y) % 4)}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x=${x}&y=${y}&z=${z}`); }
      else rec.fail = true;
    };
    im.src = src;
  };
  rec.tries = 1; load(`/__tile/${z}/${x}/${y}.png`);
  return rec;
}
function m2DrawMap() {
  const ctx = M2.mctx, V = M2.V, dpr = M2.dpr;
  if (!ctx || !V) { M2.needMap = true; return; }
  if (!M2.imgReady && !M2.geo) { M2.needMap = true; return; }
  M2.needMap = false;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.fillStyle = '#081320'; ctx.fillRect(0, 0, V, V);
  ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  const z = M2.zoom, size = V * z, ox = V / 2 + M2.pan.x - size / 2, oy = V / 2 + M2.pan.y - size / 2;
  /* soft stitched overview underneath so there is never a blank flash while tiles load */
  if (M2.img && M2.imgReady) ctx.drawImage(M2.img, ox, oy, size, size);
  const geo = M2.geo; if (!geo) return;
  /* Native AMap raster tiles at the zoom level whose pixels land ~1:1 on screen: labels stay exactly
     as crisp as the real AMap map at every zoom, and finer streets appear as you zoom in. */
  const hf = HOLO.mapHalf || 1.28, u = 0.5 * V * z / hf;                    /* css px per hologram unit */
  const bpx = 256 / 360 * (geo.half / (0.9 * geo.k));                      /* px per hologram unit at tile zoom 0 */
  const tz = Math.max(3, Math.min(18, Math.ceil(Math.log2(u / bpx / 1.35))));
  const scale = u / (bpx * Math.pow(2, tz));                               /* css px per tile pixel */
  M2.tileTz = tz; M2.tileScale = scale;
  const cw = m2TilePx(geo.lng, geo.lat, tz), cwx = cw[0], cwy = cw[1];     /* route centre in tile-world px */
  const cx0 = V / 2 + M2.pan.x, cy0 = V / 2 + M2.pan.y;
  const tx0 = Math.floor((cwx - cx0 / scale) / 256), tx1 = Math.floor((cwx + (V - cx0) / scale) / 256);
  const ty0 = Math.floor((cwy - cy0 / scale) / 256), ty1 = Math.floor((cwy + (V - cy0) / scale) / 256);
  const lim = 1 << tz, ts = 256 * scale;
  for (let ty = ty0; ty <= ty1; ty++) for (let tx = tx0; tx <= tx1; tx++) {
    if (tx < 0 || ty < 0 || tx >= lim || ty >= lim) continue;
    const rec = m2Tile(tz, tx, ty);
    if (!rec.ok) continue;
    ctx.drawImage(rec.img, cx0 + (tx * 256 - cwx) * scale, cy0 + (ty * 256 - cwy) * scale, ts + 0.5, ts + 0.5);   /* slight overlap hides seams */
  }
}
function m2DrawOv(now) {
  const ctx = M2.octx, V = M2.V, dpr = M2.dpr, holo = M2.cur;
  if (!ctx || !V || !holo) return;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, V, V);
  const hf = HOLO.mapHalf || 1.28, z = M2.zoom, px = M2.pan.x, py = M2.pan.y;
  const u = 0.5 * V * z / hf;                               /* css px per hologram unit */
  const X = x => V / 2 + px + x * u, Y = y => V / 2 + py - y * u;
  const segs = holo.segs || [];
  const pts = []; segs.forEach((sg, si) => (sg.p || []).forEach((q, i) => { if (!(si > 0 && i === 0)) pts.push(q); }));
  if (pts.length < 2) return;
  /* soft darkness + light rim under the route so it reads on any map colour */
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const lw = Math.max(3.6, Math.min(7.5, 5.4 * Math.pow(z, 0.3)));
  const segPath = sg => { ctx.beginPath(); sg.p.forEach((q, i) => i ? ctx.lineTo(X(q[0]), Y(q[1])) : ctx.moveTo(X(q[0]), Y(q[1]))); };
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 7; ctx.shadowOffsetY = 1;
  segs.forEach(sg => { if (!sg.p || sg.p.length < 2) return; segPath(sg); ctx.strokeStyle = 'rgba(5,13,24,.94)'; ctx.lineWidth = lw + 4; ctx.stroke(); });
  ctx.restore();
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 3;
  segs.forEach(sg => { if (!sg.p || sg.p.length < 2) return; segPath(sg); ctx.strokeStyle = C2[sg.s] || C2[-1]; ctx.lineWidth = lw; ctx.stroke(); });
  ctx.restore();
  /* animated direction flow drawn as white dashes gliding toward the destination */
  ctx.beginPath(); pts.forEach((q, i) => i ? ctx.lineTo(X(q[0]), Y(q[1])) : ctx.moveTo(X(q[0]), Y(q[1])));
  ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = Math.max(1.2, lw * 0.28);
  ctx.setLineDash([lw * 1.5, lw * 3.6]); ctx.lineDashOffset = -(now * 30) % 1000; ctx.stroke(); ctx.setLineDash([]);
  /* markers */
  const S = pts[0], E = pts[pts.length - 1];
  const sx = X(S[0]), sy = Y(S[1]), ex = X(E[0]), ey = Y(E[1]);
  const pulse = (now * 0.75) % 1;
  ctx.strokeStyle = `rgba(90,215,255,${(0.8 * (1 - pulse)).toFixed(3)})`; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(sx, sy, 9 + pulse * 14, 0, 6.2832); ctx.stroke();
  ctx.beginPath(); ctx.arc(ex, ey, 13, 0, 6.2832); ctx.fillStyle = `rgba(255,179,71,${(0.28 * (1 - pulse)).toFixed(3)})`; ctx.fill();
  ctx.beginPath(); ctx.arc(sx, sy, 8.5, 0, 6.2832); ctx.fillStyle = '#0b1b28'; ctx.fill();
  ctx.lineWidth = 3; ctx.strokeStyle = '#59d7ff'; ctx.stroke();
  ctx.beginPath(); ctx.arc(sx, sy, 3.2, 0, 6.2832); ctx.fillStyle = '#eafaff'; ctx.fill();
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 6; ctx.shadowOffsetY = 1;
  ctx.beginPath(); ctx.arc(ex, ey, 10, 0, 6.2832); ctx.fillStyle = '#ffb347'; ctx.fill();
  ctx.restore();
  ctx.lineWidth = 2.2; ctx.strokeStyle = '#0b1b28'; ctx.stroke();
  ctx.beginPath(); ctx.arc(ex, ey, 3.6, 0, 6.2832); ctx.fillStyle = '#2a1604'; ctx.fill();
  /* name chips */
  const info = HOLO.info || {};
  const fromTxt = info.from ? '起点 · ' + m2Clip(info.from, 13) : '起点';
  const toTxt = '终点 · ' + m2Clip(info.to || '目的地', 13);
  if (sx > V * 0.6) m2Chip(ctx, sx - 18, sy - 12, fromTxt, 'rgba(6,20,32,.92)', '#c4f1ff', 'right');
  else m2Chip(ctx, sx + 18, sy - 12, fromTxt, 'rgba(6,20,32,.92)', '#c4f1ff', 'left');
  if (ey > 120) m2Chip(ctx, ex, ey - 17, toTxt, 'rgba(34,19,4,.92)', '#ffe2b4', 'center', 'bottom');
  else m2Chip(ctx, ex, ey + 17, toTxt, 'rgba(34,19,4,.92)', '#ffe2b4', 'center');
  /* live scale bar: length follows the zoom, always a round metric number */
  const kpu = holo.km_per_unit || 11.1;
  const mpp = (kpu * 1000) / u;                             /* metres per css px */
  const nice = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
  let pick = nice[0]; for (const n of nice) { if (n / mpp <= 118) pick = n; }
  const bw = pick / mpp, label = pick >= 1000 ? (pick / 1000) + ' 公里' : pick + ' 米';
  ctx.font = `600 11px ${M2_FONT}`;
  const tw = ctx.measureText(label).width, boxW = Math.max(bw, tw) + 18, bx = 12, by = V - 12 - 34;
  ctx.fillStyle = 'rgba(5,12,20,.68)'; m2Round(ctx, bx, by, boxW, 34, 7); ctx.fill();
  ctx.fillStyle = '#e8f6ff'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(label, bx + 9, by + 12);
  ctx.strokeStyle = '#e8f6ff'; ctx.lineWidth = 1.6; ctx.beginPath();
  ctx.moveTo(bx + 9, by + 25); ctx.lineTo(bx + 9, by + 21); ctx.moveTo(bx + 9, by + 25); ctx.lineTo(bx + 9 + bw, by + 25); ctx.lineTo(bx + 9 + bw, by + 21);
  ctx.stroke();
}
function m2Frame(dt) {
  const box = M2.box; if (!box) return;
  const r = box.getBoundingClientRect(), V = Math.round(Math.min(r.width, r.height)), dpr = Math.min(2, Math.max(1, window.devicePixelRatio || 1));
  if (V < 20) return;
  if (M2.V !== V || M2.dpr !== dpr) {
    M2.V = V; M2.dpr = dpr;
    [M2.mapCv, M2.ovCv].forEach(cv => { cv.width = Math.round(V * dpr); cv.height = Math.round(V * dpr); });
    M2.needMap = true; if (M2.zoomGoal > 1) m2ClampPanGoal();
  }
  const ez = 1 - Math.pow(0.0015, dt);
  M2.zoom += (M2.zoomGoal - M2.zoom) * ez;
  M2.pan.x += (M2.panGoal.x - M2.pan.x) * ez; M2.pan.y += (M2.panGoal.y - M2.pan.y) * ez;
  const moved = Math.abs(M2.zoom - M2.zoomGoal) > 2e-4 || Math.abs(M2.pan.x - M2.panGoal.x) > 0.06 || Math.abs(M2.pan.y - M2.panGoal.y) > 0.06;
  if (M2.needMap || moved) m2DrawMap();
  m2DrawOv(performance.now() / 1000);
}
function m2BuildUi() {
  const root = document.createElement('div'); root.id = 'map2d'; root.className = 'map2d'; root.setAttribute('aria-hidden', 'true');
  root.innerHTML =
    '<div class="m2-box" id="m2box">' +
      '<canvas class="m2-map" id="m2map"></canvas><canvas class="m2-ov" id="m2ov"></canvas>' +
      '<div class="m2-title" id="m2title"></div>' +
      '<div class="m2-tools" id="m2tools">' +
        '<button type="button" data-act="in" title="放大" aria-label="放大"><svg viewBox="0 0 16 16"><path d="M8 3.2v9.6M3.2 8h9.6"/></svg></button>' +
        '<button type="button" data-act="out" title="缩小" aria-label="缩小"><svg viewBox="0 0 16 16"><path d="M3.2 8h9.6"/></svg></button>' +
        '<button type="button" data-act="reset" title="复位全图" aria-label="复位全图"><svg viewBox="0 0 16 16"><path d="M2.8 6V2.8H6M10 2.8h3.2V6M13.2 10v3.2H10M6 13.2H2.8V10"/></svg></button>' +
      '</div>' +
      '<div class="m2-north" aria-hidden="true"><i></i><span>N</span></div>' +
      '<div class="m2-src">© 高德地图</div>' +
    '</div>';
  document.body.appendChild(root);
  M2.ui = root; M2.box = root.querySelector('#m2box');
  M2.mapCv = root.querySelector('#m2map'); M2.ovCv = root.querySelector('#m2ov');
  M2.mctx = M2.mapCv.getContext('2d'); M2.octx = M2.ovCv.getContext('2d');
  M2.title = root.querySelector('#m2title'); M2.tools = root.querySelector('#m2tools'); M2.srcEl = root.querySelector('.m2-src');
  const box = M2.box;
  box.addEventListener('wheel', e => {
    if (!holo2dLive()) return;
    e.preventDefault(); e.stopPropagation();
    const r = box.getBoundingClientRect(), cx = e.clientX - r.left - r.width / 2, cy = e.clientY - r.top - r.height / 2;
    const z1 = M2.zoomGoal * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0016));
    m2ZoomAt(z1, cx, cy);
  }, { passive: false });
  box.addEventListener('pointerdown', e => {
    if (!holo2dLive() || e.button !== 0 || e.target.closest('.m2-tools')) return;
    e.stopPropagation(); e.preventDefault();
    M2.drag = { x: e.clientX, y: e.clientY, pan: { x: M2.panGoal.x, y: M2.panGoal.y }, moved: 0 };
    try { box.setPointerCapture(e.pointerId); } catch (_) {}
    box.classList.add('grab');
  });
  box.addEventListener('pointermove', e => {
    const d = M2.drag; if (!d) return;
    d.moved += Math.abs(e.clientX - (d.lx ?? e.clientX)) + Math.abs(e.clientY - (d.ly ?? e.clientY));
    d.lx = e.clientX; d.ly = e.clientY;
    M2.panGoal.x = d.pan.x + (e.clientX - d.x); M2.panGoal.y = d.pan.y + (e.clientY - d.y);
    m2ClampPanGoal(); e.stopPropagation();
  });
  const up = e => {
    const d = M2.drag; if (!d) return;
    M2.drag = null; box.classList.remove('grab');
    if (d.moved < 7) {                     /* a tap (not a drag): two quick taps reset the view */
      const now = performance.now();
      if (now - M2.tap < 380) m2Reset(); else M2.tap = now;
    }
  };
  box.addEventListener('pointerup', up); box.addEventListener('pointercancel', up);
  M2.tools.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    e.stopPropagation();
    const V = M2.V || 1, act = b.dataset.act;
    if (act === 'in') m2ZoomAt(M2.zoomGoal * 1.6, 0, 0);
    else if (act === 'out') m2ZoomAt(M2.zoomGoal / 1.6, 0, 0);
    else m2Reset();
  });
  M2.tools.addEventListener('pointerdown', e => e.stopPropagation());
  M2.tools.addEventListener('wheel', e => e.stopPropagation(), { passive: true });
}
function holoEnsureUi() {
  if (HOLO.tag) return;
  HOLO.tag = document.createElement('div'); HOLO.tag.className = 'holo-tag'; document.body.appendChild(HOLO.tag);
  HOLO.home = document.createElement('div'); HOLO.home.className = 'holo-tag start'; HOLO.home.textContent = '起点'; document.body.appendChild(HOLO.home);
  HOLO.legend = document.createElement('div'); HOLO.legend.className = 'holo-legend'; HOLO.legend.setAttribute('role', 'toolbar');
  HOLO.legend.innerHTML =
    '<span class="hl-keys" id="hlKeys"></span>' +
    '<span class="hmode" role="group" aria-label="地图视图"><button type="button" data-m="3d">3D 全息</button><button type="button" data-m="2d">2D 平面</button></span>' +
    '<span class="zhint">滚轮缩放 · 拖动平移 · 双击复位</span>' +
    '<button type="button" class="hclose" id="hlClose" aria-label="收起地图">收起 ×</button>';
  document.body.appendChild(HOLO.legend);
  HOLO.keys = HOLO.legend.querySelector('#hlKeys');
  HOLO.legend.querySelector('.hmode').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    e.stopPropagation(); holoSetMode(b.dataset.m);
  });
  HOLO.legend.querySelector('#hlClose').addEventListener('click', e => { e.stopPropagation(); holoHide(); });
  HOLO.compass = [['北', 0, 1.24], ['东', 1.28, 0], ['南', 0, -1.2], ['西', -1.28, 0]].map(([t, x, y]) => {
    const el = document.createElement('div'); el.className = 'holo-dir' + (t === '北' ? ' n' : ''); el.textContent = t; document.body.appendChild(el);
    return [new THREE.Vector3(x, y, 0), el];
  });
  m2BuildUi();
}
function holoSyncMode() {
  if (!HOLO.legend) return;
  const is2d = holoIs2d();                 /* a trip without a street map stays in 3D even if 2D was stored */
  HOLO.legend.querySelectorAll('.hmode button').forEach(b => { const on = (b.dataset.m === '2d') === is2d; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
  const zh = HOLO.legend.querySelector('.zhint');
  if (zh) zh.textContent = is2d ? '滚轮缩放 · 拖动平移 · 双击复位' : '拖动旋转 · 上下拖动调倾角 · Shift/右键拖动平移 · 滚轮缩放 · 双击复位';
}

function holoReset3d() {                     /* back to the standard north-up view, spinning the short way round */
  HOLO.zoomGoal = 1; HOLO.panGoal.set(0, 0); HOLO.spin = false; HOLO.yawVel = 0;
  HOLO.yawGoal = Math.round(HOLO.yaw / 6.283185307) * 6.283185307; HOLO.tiltGoal = HOLO_TILT; HOLO.tap = 0;
}
function holoSetMode(m) {
  m = m === '2d' ? '2d' : '3d';
  if (m === '2d' && !HOLO.mapUrl) return;
  const was = HOLO.mode; HOLO.mode = m;
  try { localStorage.setItem('jarvis.holoMode', m); } catch (_) {}
  if (was !== m) { HOLO.sw = 0; if (m === '2d') m2Reset(); else { HOLO.zoom = HOLO.zoomGoal = 1; HOLO.pan.set(0, 0); HOLO.panGoal.set(0, 0); } }
  holoSyncMode();
  if (M2.ui) { const on = HOLO.on && holoIs2d(); M2.ui.classList.toggle('on', on); M2.ui.setAttribute('aria-hidden', String(!on)); }
}
function m2Prepare(holo, info) {
  M2.cur = holo;
  M2.zoom = M2.zoomGoal = 1; M2.pan.x = M2.pan.y = M2.panGoal.x = M2.panGoal.y = 0; M2.drag = null; M2.tap = 0;
  const seq = ++M2.seq, url = HOLO.mapUrl || '';
  if (url && M2.src !== url) {
    M2.src = url; M2.imgReady = false; M2.needMap = true;
    const img = new Image(); img.decoding = 'async';
    img.onload = () => { if (seq === M2.seq) { M2.img = img; M2.imgReady = true; M2.needMap = true; } };
    img.src = url; M2.img = img;
  } else if (url) { M2.imgReady = !!(M2.img && M2.img.complete && M2.img.naturalWidth); M2.needMap = true; }
  M2.geo = holo.geo || null;
  /* title strip inside the 2D panel */
  const modeMap = { car: '驾车', transit: '公交地铁', walk: '步行', bike: '骑行' };
  const extra = [modeMap[info.mode] || '', info.traffic || ''].filter(Boolean).join(' · ');
  M2.title.innerHTML = `<b>${info.from ? escapeHtml(info.from) + ' → ' : '去 '}${escapeHtml(info.to || '目的地')}</b>` +
    `<span>${info.minutes} 分钟 · ${info.km} km · 预计 ${escapeHtml(String(info.eta || ''))} 到${extra ? ' · ' + escapeHtml(extra) : ''}</span>`;
  const b2 = HOLO.legend && HOLO.legend.querySelector('.hmode button[data-m="2d"]');
  if (b2) { b2.disabled = !url; b2.title = url ? '切换为平面地图' : '本次路线没有可用街景底图'; }
  holoSyncMode();
}
function holoShow(holo, info) {
  if (!holo || !holo.segs || !holo.segs.length) return;
  info = info || {};
  HOLO.data = holo; HOLO.info = info;
  HOLO.mapUrl = (holo.map && holo.map.img) || ''; HOLO.mapHalf = (holo.map && holo.map.half) || 1.28;
  HOLO.sw = 0;
  HOLO.zoom = HOLO.zoomGoal = 1; HOLO.pan.set(0, 0); HOLO.panGoal.set(0, 0); HOLO.drag = null;
  HOLO.yaw = HOLO.yawGoal = 0; HOLO.yawVel = 0; HOLO.spin = false; HOLO.tilt = HOLO.tiltGoal = HOLO_TILT; HOLO.tap = 0;
  if (HOLO.mesh) { holoSpin.remove(HOLO.mesh); HOLO.mesh.geometry.dispose(); }
  disposeRouteGrp();
  HOLO.mesh = holoBuild(holo, !!holo.map); HOLO.mesh.renderOrder = 3; holoSpin.add(HOLO.mesh);
  HOLO.routeGrp = buildRouteTubes(holo); holoSpin.add(HOLO.routeGrp);
  if (mapMesh) { holoSpin.remove(mapMesh); mapMesh.geometry.dispose(); mapMat.uniforms.uMap.value && mapMat.uniforms.uMap.value.dispose(); mapMesh = null; }
  mapMat.uniforms.uMap.value = null;
  const mapSeq = (HOLO.mapSeq = (HOLO.mapSeq || 0) + 1);
  if (holo.map && holo.map.img) new THREE.TextureLoader().load(holo.map.img, tex => {
    if (mapSeq !== HOLO.mapSeq) { tex.dispose(); return; }
    tex.colorSpace = THREE.NoColorSpace;
    tex.generateMipmaps = true;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    if (renderer && renderer.capabilities) tex.anisotropy = Math.min(16, renderer.capabilities.getMaxAnisotropy());
    tex.needsUpdate = true;
    mapMat.uniforms.uMap.value = tex;
    mapMat.uniforms.uR.value = holo.map.half || 1.28;   /* fade ends right at the map's own edge */
    mapMesh = new THREE.Mesh(new THREE.PlaneGeometry(holo.map.half * 2, holo.map.half * 2), mapMat); mapMesh.renderOrder = 0; mapMesh.position.z = -0.004; holoSpin.add(mapMesh);
  });
  holoSpin.rotation.z = 0; HU.uProg.value = Math.min(HU.uProg.value, 0.3);
  HOLO.on = true; HOLO.until = performance.now() + 30 * 60 * 1000;   /* stays until the user closes it (收起 / 返回 / Esc) */
  document.body.classList.add('map-open');                          /* CSS hook: keep the bilingual caption on screen */
  holoEnsureUi();
  /* legend traffic keys + tags */
  const modeMap = { car: '驾车', transit: '公交地铁', walk: '步行', bike: '骑行' };
  const extra = [modeMap[info.mode] || '', info.traffic || ''].filter(Boolean).join(' · ');
  HOLO.home.textContent = info.from ? `起点 · ${info.from}` : '起点';
  HOLO.tag.innerHTML = `<b>${escapeHtml(info.to || '目的地')}</b><span>${info.minutes} 分钟 · ${info.km} km · 预计 ${escapeHtml(String(info.eta || ''))} 到${extra ? ' · ' + escapeHtml(extra) : ''}</span>`;
  const live = holo.segs.some(s => s.s >= 0);
  HOLO.keys.innerHTML = live
    ? '<i style="--c:#3DDC97"></i>畅通<i style="--c:#FFC24A"></i>缓行<i style="--c:#FF5555"></i>拥堵'
    : '<i style="--c:rgb(var(--sk-pri))"></i>路线';
  m2Prepare(holo, info);
  holoSetMode(HOLO.mode);       /* refreshes visibility + button states for the stored/current mode */
}
function holoHide() { HOLO.on = false; document.body.classList.remove('map-open'); if (M2.ui) { M2.ui.classList.remove('on'); M2.ui.setAttribute('aria-hidden', 'true'); } }
function holoFrame(dt, w, h) {
  if (HOLO.on && performance.now() > HOLO.until) HOLO.on = false;
  document.body.classList.toggle('map-open', HOLO.on);
  const is2d = holoIs2d();
  const goal = HOLO.on ? 1 : 0;
  HU.uProg.value = goal ? Math.min(1, HU.uProg.value + dt / 2.2) : Math.max(0, HU.uProg.value - dt / 1.4);
  const p = HU.uProg.value, vis = p > 0.001;
  holoRoot.visible = vis && !is2d;
  if (HOLO.routeGrp) {
    const rp = Math.max(0, Math.min(1, (p - 0.3) / 0.55));
    HOLO.routeGrp.visible = rp > 0.01;
    HOLO.routeGrp.children.forEach(m => { if (m.material) m.material.opacity = (m.renderOrder === 1 ? 0.78 : 0.96) * rp; });
  }
  U.uGain.value = 1 - Math.min(1, p * 1.6);
  const d = U.uDorm.value; U.uDorm.value += ((document.body.classList.contains('dormant') || document.body.classList.contains('demo') ? 1 : 0) - d) * (1 - Math.pow(0.2, dt));
  rainM.opacity = 0.15 * (1 - p * 0.85) * (1 - U.uDorm.value); rpM.opacity = 0.8 * (1 - p * 0.85) * (1 - U.uDorm.value);
  orbits.visible = p < 0.3 && U.uDorm.value < 0.6; labelBox.style.opacity = p > 0.05 ? '0' : '';
  if (bloom) bloom.strength = Math.min(bloom.strength, 0.30 - 0.24 * p);
  HOLO.sw = Math.min(1, HOLO.sw + dt / 0.45);
  if (!HOLO.tag) return;
  const show = p > 0.85, show3d = show && !is2d;
  if (vis && !is2d) {
    const ez = 1 - Math.pow(0.0015, dt);
    HOLO.zoom += (HOLO.zoomGoal - HOLO.zoom) * ez; HOLO.pan.lerp(HOLO.panGoal, ez);
    const rotHeld = !!(HOLO.drag && HOLO.drag.mode === 'rot');
    if (HOLO.spin) {                          /* release inertia: keep spinning and wind down */
      HOLO.yawGoal += HOLO.yawVel * dt; HOLO.yawVel *= Math.pow(0.045, dt);
      if (Math.abs(HOLO.yawVel) < 0.04) { HOLO.yawVel = 0; HOLO.spin = false; }
    }
    HOLO.yaw += (HOLO.yawGoal - HOLO.yaw) * (rotHeld ? 0.62 : 1 - Math.pow(0.000004, dt));
    HOLO.tilt += (HOLO.tiltGoal - HOLO.tilt) * ez;
    const pop = 0.94 + 0.06 * (1 - Math.pow(1 - HOLO.sw, 3));
    holoRoot.scale.setScalar(HOLO_BASE * HOLO.zoom * pop); holoSpin.position.set(HOLO.pan.x, HOLO.pan.y, 0);
    holoSpin.rotation.z = HOLO.yaw;           /* 360° turntable: the map spins in its own tilted plane */
    holoRoot.rotation.x = HOLO.tilt + target.x * 0.22;
    [[HOLO.end, HOLO.tag], [HOLO.start, HOLO.home], ...HOLO.compass].forEach(([v, el]) => {
      tmp.copy(v); HOLO.mesh.localToWorld(tmp); tmp.project(camera);
      const sx = (tmp.x + 1) / 2 * w, sy = (1 - tmp.y) / 2 * h;
      el.style.left = sx + 'px'; el.style.top = sy + 'px';
      /* as the map turns: name tags flip under their pin when they would hit the legend bar, and anything
         sliding off the screen fades out */
      const isTag = el === HOLO.tag || el === HOLO.home;
      el.classList.toggle('below', isTag && sy < 200 && sy >= 150);
      const mx = isTag ? 56 : 24;
      el.classList.toggle('clip', sy < 150 || sx < mx || sx > w - mx || sy > h - (isTag ? 14 : 22) || tmp.z > 1);
    });
  }
  HOLO.compass.forEach(([, el]) => el.classList.toggle('on', show3d));
  HOLO.tag.classList.toggle('on', show3d); HOLO.home.classList.toggle('on', show3d); HOLO.legend.classList.toggle('on', show);
  if (M2.ui) {
    const on2 = HOLO.on && is2d;
    M2.ui.classList.toggle('on', on2); M2.ui.setAttribute('aria-hidden', String(!on2));
    if (on2) m2Frame(dt);
  }
}
/* ---- 3D map manipulation while the hologram is up: wheel zooms around the pointer, drag pans, double tap resets ---- */
const holoLive = () => HOLO.on && !holoIs2d() && HU.uProg.value > 0.8;
const holoRay = new THREE.Raycaster(), holoProxy = new THREE.Object3D(), holoPlane = new THREE.Plane();
const holoHit = new THREE.Vector3(), holoNrm = new THREE.Vector3(), holoOrg = new THREE.Vector3();
function holoPlanePoint(cx, cy) {           /* pointer -> unscaled root-local point on the map plane (independent of pan) */
  const r = canvas.getBoundingClientRect();
  holoRay.setFromCamera({ x: ((cx - r.left) / r.width) * 2 - 1, y: -((cy - r.top) / r.height) * 2 + 1 }, camera);
  holoProxy.position.copy(holoRoot.position); holoProxy.rotation.copy(holoRoot.rotation);
  holoProxy.scale.setScalar(HOLO_BASE * HOLO.zoomGoal); holoProxy.updateMatrixWorld();
  holoNrm.set(0, 0, 1).transformDirection(holoProxy.matrixWorld); holoProxy.getWorldPosition(holoOrg);
  holoPlane.setFromNormalAndCoplanarPoint(holoNrm, holoOrg);
  if (!holoRay.ray.intersectPlane(holoPlane, holoHit)) return null;
  return holoProxy.worldToLocal(holoHit.clone());
}
canvas.addEventListener('wheel', e => {
  if (!holoLive()) return;
  e.preventDefault();
  const W = holoPlanePoint(e.clientX, e.clientY);
  const z0 = HOLO.zoomGoal, z1 = Math.min(5.5, Math.max(0.9, z0 * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0016))));
  if (W) { const k = z0 / z1 - 1; HOLO.panGoal.set(HOLO.panGoal.x + W.x * k, HOLO.panGoal.y + W.y * k); }
  HOLO.zoomGoal = z1;
}, { passive: false });
canvas.addEventListener('contextmenu', e => { if (holoLive()) e.preventDefault(); });
addEventListener('pointerdown', e => {
  if (!holoLive() || e.target !== canvas || (e.button !== 0 && e.button !== 2)) return;
  e.stopImmediatePropagation(); e.preventDefault();
  const now = performance.now();
  if (e.button === 2 || e.shiftKey) {        /* Shift + drag (or right-drag): pan across the map */
    HOLO.drag = { mode: 'pan', W: holoPlanePoint(e.clientX, e.clientY), pan: HOLO.panGoal.clone(), moved: 0, t: now };
  } else {                                   /* plain drag: spin the turntable, vertical movement tilts the plane */
    HOLO.spin = false; HOLO.yawVel = 0;
    HOLO.drag = { mode: 'rot', lx: e.clientX, ly: e.clientY, x0: e.clientX, y0: e.clientY, t: now, moved: 0, v: 0, tilt0: HOLO.tiltGoal };
  }
  try { canvas.setPointerCapture(e.pointerId); } catch (_) {}
  canvas.style.cursor = 'grabbing';
}, true);
addEventListener('pointermove', e => {
  const d = HOLO.drag; if (!d) return;
  if (d.mode === 'pan') {
    d.moved += Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0);
    const W = holoPlanePoint(e.clientX, e.clientY);
    if (W && d.W) HOLO.panGoal.set(d.pan.x + (W.x - d.W.x), d.pan.y + (W.y - d.W.y));
    e.stopImmediatePropagation(); return;
  }
  const dx = e.clientX - d.lx, dy = e.clientY - d.ly; d.lx = e.clientX; d.ly = e.clientY;
  d.moved += Math.abs(dx) + Math.abs(dy);
  const now = performance.now(), dtm = Math.max(4, now - d.t) / 1000; d.t = now;
  const dYaw = -dx * 0.0072;                 /* horizontal drag -> continuous yaw (no limit, unlimited turns) */
  HOLO.yawGoal += dYaw;
  if (dtm < 0.14) d.v = d.v * 0.55 + (dYaw / dtm) * 0.45;
  HOLO.tiltGoal = Math.max(HOLO_TILT_MIN, Math.min(HOLO_TILT_MAX, d.tilt0 + (e.clientY - d.y0) * 0.0036));
  e.stopImmediatePropagation();
}, true);
addEventListener('pointerup', () => {
  const d = HOLO.drag; if (!d) return;
  HOLO.drag = null; canvas.style.cursor = '';
  const now = performance.now();
  if (d.moved < 6) {                         /* a click (not a drag): two quick clicks reset the view */
    if (now - HOLO.tap < 350) holoReset3d(); else HOLO.tap = now;
  } else if (d.mode === 'rot' && Math.abs(d.v) > 0.35 && now - d.t < 120) {
    HOLO.yawVel = Math.max(-9, Math.min(9, d.v)); HOLO.spin = true;   /* let it glide to a stop */
  }
}, true);
window.holoShow = holoShow; window.holoHide = holoHide; window.holoSetMode = holoSetMode;
