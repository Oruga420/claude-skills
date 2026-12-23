// "El faro": ejemplo de estudio-anime para Claude Animation Base. Personaje y escenario originales, 11.4 s, sin GPU.
// Para correrlo: copia este archivo a src/scenes/, pon { duration: 11.4, bpm: 96, offset: 0 } en src/config.js y cambia
// la etiqueta de demo.js por la de faro.js en studio.html. La boca lee window.BOCAS, el JSON que saca bocas.py:
//   <script>window.BOCAS = { paso: 0.083333, bocas: [0,2,2,1,2,1,2,2,1,2,2,1,1,0] };</script>
// Un clip por toma:  node render.mjs --clip --range=0:3.4 --fps=12 --soft-gl --out=crudas/t01.mp4
//   (t02 = 3.4:6.8, t03 = 6.8:11.4)
// Lo reutilizable: ojo(), cara() y nina(). Los colores del personaje estan todos en C.
(() => {
  const C = { cielo1: '#1b2350', cielo2: '#2b3a78', cielo3: '#4a5a9c', nube: '#26305f', mar: '#16204a', mar2: '#22346c', brillo: '#6f86c9', roca: '#141a3a', muelle: '#3a2f4a', muelle2: '#4d3f5e', torre: '#d9d4e8', torreS: '#8f8bb8', roja: '#b8465a', rojaS: '#6f3355',
    piel: '#ffdcc4', pielS: '#e6a596', pelo: '#2a2547', peloL: '#4b4480', capa: '#ffc93f', capaS: '#dd8f34', capaD: '#a45f34', forro: '#6a3d45', ojo: '#2f9e9a', ojoD: '#164c66', ojoL: '#8ff0dc', blanco: '#fff8ee', bota: '#c2424f', luz: '#ffd27a' };
  const INK = '#19142c';
  const P = (pts, c, o = {}) => paint(pts, { wash: c, ink: INK, sw: 1, ...o });
  const N = (pts, c, a = 255) => paint(pts, { wash: c, washOp: a, ink: null });
  const curva = (P0) => through(P0, 7);

  // ---------- escenario ----------
  function cielo(claro = 0) {
    boilSeed('cielo');
    N(rectPts(-300, -300, W + 600, H + 600), mixCol(C.cielo1, '#4c4f96', claro));
    N(curva([[-300, 470], [200, 400], [700, 450], [1200, 380], [1700, 440], [2250, 390], [2250, 900], [-300, 900]]), mixCol(C.cielo2, '#7a6db4', claro));
    N(curva([[-300, 610], [300, 570], [900, 620], [1500, 560], [2250, 600], [2250, 900], [-300, 900]]), mixCol(C.cielo3, '#e08fa0', claro));
  }
  function nubes(t, claro = 0) {
    for (let i = 0; i < 4; i++) {
      boilSeed('nube' + i);
      const x = 200 + i * 520 - t * (10 + 5 * i), y = 130 + 90 * hash(i + 3), k = 1 + .6 * hash(i);
      const p = []; for (let a = 0; a <= 10; a++) p.push([x - 330 * k + 66 * k * a, y - (a % 2 ? 66 : 34) * k * Math.sin(a / 10 * Math.PI) ]);
      N(curva([...p, [x + 330 * k, y + 26 * k], [x, y + 48 * k], [x - 330 * k, y + 26 * k]]), mixCol(C.nube, '#8a78b8', claro));
    }
  }
  function mar(t, claro = 0) {
    boilSeed('mar');
    N(rectPts(-300, 690, W + 600, 700), mixCol(C.mar, '#3a3f80', claro));
    for (let i = 0; i < 26; i++) {
      const y = 700 + (i / 26) ** 1.5 * 360, l = 50 + 260 * hash(i) * (y - 640) / 300, x = (hash(i + 40) * 2300 + t * (18 + 30 * hash(i + 9)) * (i % 2 ? 1 : -1)) % 2300 - 150, a = wob(t, .4, hash(i)) * 5;
      N([[x - l, y + a], [x, y - 3 - (y - 690) * .012 + a], [x + l, y + a], [x, y + 3 + (y - 690) * .012 + a]], i % 3 ? mixCol(C.mar2, '#6a62ac', claro) : mixCol(C.brillo, '#ffc7a8', claro), i % 3 ? 255 : 150);
    }
  }
  // Faro en (x, y) = pie de la torre; luz 0..1.
  function faro(x, y, s, luz, t) {
    boilSeed('roca');
    P(curva([[x - 260 * s, y + 90 * s], [x - 190 * s, y + 8 * s], [x - 90 * s, y - 22 * s], [x + 60 * s, y - 18 * s], [x + 170 * s, y + 20 * s], [x + 280 * s, y + 90 * s]]), C.roca);
    boilSeed('torre');
    const w0 = 74 * s, w1 = 46 * s, h = 460 * s, lado = (k, q) => x + q * lerp(w0, w1, k);
    P([[lado(0, -1), y], [lado(1, -1), y - h], [lado(1, 1), y - h], [lado(0, 1), y]], C.torre);
    N([[lado(0, .15), y - 3], [lado(1, .15), y - h + 3], [lado(1, 1) - 3, y - h + 3], [lado(0, 1) - 3, y - 3]], C.torreS);
    for (const [a, b] of [[.16, .36], [.58, .78]]) { N([[lado(a, -1), y - h * a], [lado(b, -1), y - h * b], [lado(b, 1), y - h * b], [lado(a, 1), y - h * a]], C.roja); N([[lado(a, .15), y - h * a], [lado(b, .15), y - h * b], [lado(b, 1), y - h * b], [lado(a, 1), y - h * a]], C.rojaS); }
    boilSeed('cabina');
    P(rectPts(x - 66 * s, y - h - 16 * s, 132 * s, 18 * s), C.roca);
    P(rectPts(x - 38 * s, y - h - 82 * s, 76 * s, 66 * s), luz > .05 ? mixCol('#46508a', '#fff3c4', luz) : '#46508a');
    inkLine([[x, y - h - 82 * s], [x, y - h - 16 * s]], .7, INK);
    P([[x - 54 * s, y - h - 80 * s], [x, y - h - 134 * s], [x + 54 * s, y - h - 80 * s]], C.roja);
    if (luz > .02) glow(x, y - h - 48 * s, 210 * s * (.7 + .5 * luz), C.luz, luz);
  }
  function muelle() {
    boilSeed('muelle');
    for (const x of [90, 470, 850, 1200]) P(rectPts(x, 880, 44, 260), C.muelle);
    P([[-200, 820], [1330, 838], [1330, 884], [-200, 896]], C.muelle2, { sw: 1.3 });
    for (let i = 0; i < 9; i++) inkLine([[-60 + i * 165, 826 + i], [-64 + i * 165, 890]], .6, INK, 'inkfine');
  }
  // ---------- la nina, de cuerpo entero. (x, y) = pies; u = alto/10 ----------
  function nina(x, y, u, t, o = {}) {
    const v = wob(t, .9) * .12 + (o.viento || 0), paso = o.paso ? Math.sin(o.paso * TAU) : 0, by = -Math.abs(paso) * .16 * u - (o.sube || 0) * .25 * u;
    boilSeed('botas');
    for (const q of [-1, 1]) { const px = x + q * .62 * u + (q > 0 ? 1 : -1) * paso * .75 * u, py = y - Math.max(0, q * paso) * .42 * u; P([[px - .42 * u, py - 1.7 * u], [px + .36 * u, py - 1.7 * u], [px + .4 * u, py - .45 * u], [px + .82 * u, py - .3 * u], [px + .82 * u, py], [px - .46 * u, py]], C.bota); }
    const Y = y + by;
    boilSeed('capa');
    const capa = curva([[x - .7 * u, Y - 6.1 * u], [x - 1.35 * u, Y - 4.4 * u], [x - (2.05 + v) * u, Y - 1.45 * u], [x - (.6 + v * .5) * u, Y - 1.05 * u], [x + .9 * u, Y - 1.05 * u], [x + (2.0 - v) * u, Y - 1.5 * u], [x + 1.3 * u, Y - 4.4 * u], [x + .7 * u, Y - 6.1 * u]]);
    P(capa, C.capa, { sw: 1.1 });
    N(curva([[x - .55 * u, Y - 5.6 * u], [x - 1.2 * u, Y - 4.2 * u], [x - (1.9 + v) * u, Y - 1.55 * u], [x - .85 * u, Y - 1.25 * u], [x - .55 * u, Y - 3.6 * u]]), C.capaS);
    inkLine([[x + .1 * u, Y - 5.4 * u], [x + .16 * u, Y - 1.1 * u]], .6, INK, 'inkfine');
    for (const k of [4.6, 3.5, 2.4]) N(ellPts(x + .42 * u, Y - k * u, .12 * u, .12 * u, 10), C.capaD);
    // brazo con el farol
    const a = o.brazo ?? -.35, sx = x + .75 * u, sy = Y - 5.0 * u, lb = (2.1 + 1.5 * clamp(a)) * u, hx = sx + Math.cos(a) * lb, hy = sy - Math.sin(a) * lb;
    boilSeed('brazo');
    const dx = hx - sx, dy = hy - sy, dl = Math.hypot(dx, dy), nx = -dy / dl, ny = dx / dl;
    P(ellPts(hx + dx / dl * .22 * u, hy + dy / dl * .22 * u, .3 * u, .3 * u, 12), C.piel, { sw: .7 });
    P(curva([[sx - nx * .42 * u, sy - ny * .42 * u], [sx + dx * .5 - nx * .5 * u, sy + dy * .5 - ny * .5 * u], [hx - nx * .56 * u, hy - ny * .56 * u], [hx + nx * .5 * u, hy + ny * .5 * u], [sx + dx * .5 + nx * .5 * u, sy + dy * .5 + ny * .5 * u], [sx + nx * .5 * u, sy + ny * .5 * u]]), C.capa);
    const osc = (o.osc ?? wob(t, .8) * .14), fx = hx + .3 * u + Math.sin(osc) * 1.0 * u, fy = hy + .2 * u + Math.cos(osc) * .55 * u;
    boilSeed('farol');
    inkLine([[hx + .3 * u, hy], [fx, fy - .1 * u]], .7);
    P(rectPts(fx - .36 * u, fy, .72 * u, 1.0 * u), mixCol('#f0a040', '#fff6cf', o.llama ?? .5));
    P([[fx - .5 * u, fy], [fx, fy - .42 * u], [fx + .5 * u, fy]], C.bota);
    P(rectPts(fx - .46 * u, fy + .98 * u, .92 * u, .2 * u), C.bota);
    glow(fx, fy + .5 * u, u * (3.6 + 5 * (o.llama ?? .5)) * (1 + .04 * wob(t, 3)), C.luz, .55 + .45 * (o.llama ?? .5));
    // cabeza de 3/4 mirando a la derecha
    const cx = x + .1 * u, cy = Y - 7.35 * u - (o.mira || 0) * .1 * u;
    boilSeed('capucha');
    P(curva([[cx - 1.0 * u, cy + 1.35 * u], [cx - 1.75 * u, cy + .5 * u], [cx - 1.7 * u, cy - .8 * u], [cx - .75 * u, cy - 1.85 * u], [cx + .55 * u, cy - 1.75 * u], [cx + 1.35 * u, cy - .85 * u], [cx + 1.3 * u, cy + .7 * u], [cx + .75 * u, cy + 1.4 * u]]), C.capa, { sw: 1.1 });
    N(curva([[cx - .95 * u, cy + 1.25 * u], [cx - 1.6 * u, cy + .5 * u], [cx - 1.55 * u, cy - .7 * u], [cx - 1.1 * u, cy - 1.35 * u], [cx - 1.0 * u, cy + .2 * u]]), C.capaS);
    boilSeed('cara');
    P(curva([[cx - .55 * u, cy - .75 * u], [cx + .45 * u, cy - 1.1 * u], [cx + 1.12 * u, cy - .5 * u], [cx + 1.08 * u, cy + .45 * u], [cx + .55 * u, cy + 1.08 * u], [cx - .2 * u, cy + .8 * u], [cx - .62 * u, cy + .15 * u]]), C.piel, { sw: .8 });
    for (const [ex, ew] of [[.18, .16], [.82, .12]]) N(ellPts(cx + ex * u, cy + .1 * u, ew * u, .27 * u * (o.ojos ?? 1), 12), INK);
    P(curva([[cx - .7 * u, cy + .35 * u], [cx - .72 * u, cy - .7 * u], [cx + .3 * u, cy - 1.22 * u], [cx + 1.2 * u, cy - .6 * u], [cx + 1.12 * u, cy - .12 * u], [cx + .86 * u, cy - .5 * u], [cx + .62 * u, cy - .1 * u], [cx + .4 * u, cy - .5 * u], [cx + .05 * u, cy - .06 * u], [cx - .15 * u, cy - .42 * u], [cx - .4 * u, cy + .1 * u]]), C.pelo, { sw: .7 });
    return { fx, fy: fy + .5 * u };
  }

  // ---------- primer plano ----------
  function ojo(x, y, s, d, o) {   // d = -1 izquierdo, 1 derecho; o.b = apertura 0..1
    const b = Math.max(.04, o.b), h = 78 * s * b, w = 66 * s, ix = x + o.mx * 13 * s, iy = y + o.my * 9 * s + (1 - b) * 26 * s;
    boilSeed('ojo' + d);
    if (b > .15) {
      N(curva([[x - w, y + 6 * s], [x - w * .55, y - h * .9], [x + w * .5, y - h * .92], [x + w, y - 2 * s], [x + w * .6, y + h * .78], [x - w * .5, y + h * .8]]), C.blanco);
      N(ellPts(ix, iy, 45 * s, 66 * s * b, 26), C.ojoD);
      N(ellPts(ix, iy + 14 * s * b, 38 * s, 47 * s * b, 24), C.ojo);
      N(ellPts(ix, iy + 34 * s * b, 26 * s, 22 * s * b, 20), C.ojoL, 200);
      N(ellPts(ix, iy - 2 * s, 17 * s, 27 * s * b, 18), INK);
      N(ellPts(ix - 17 * s, iy - 30 * s * b, 15 * s, 18 * s * b, 14), C.blanco);
      N(ellPts(ix + 17 * s, iy + 26 * s * b, 7 * s, 8 * s * b, 10), C.luz);
    }
    const ty = y - h * .92 + (1 - b) * 54 * s, q = b > .15 ? 1 : -.35;   // pestana: gruesa arriba, con punta hacia afuera
    N(curva([[x - w * 1.12 * 1, y + (d < 0 ? 16 : 8) * s * b + (1 - b) * 46 * s], [x - w * .62, ty + 3 * s], [x, ty - 9 * s * q], [x + w * .62, ty + 2 * s], [x + w * 1.12, y + (d > 0 ? 16 : 8) * s * b + (1 - b) * 46 * s], [x + w * .6, ty + 19 * s * q + 6 * s], [x, ty + 12 * s * q + 7 * s], [x - w * .6, ty + 19 * s * q + 6 * s]]), INK);
    N([[x + d * w * .95, y - 4 * s * b + (1 - b) * 40 * s], [x + d * w * 1.45, y - 22 * s * b + (1 - b) * 34 * s], [x + d * w * 1.08, y + 16 * s * b + (1 - b) * 46 * s]], INK);
    inkLine([[x - w * .6, ty - 25 * s], [x, ty - 34 * s], [x + w * .6, ty - 24 * s]], .55, C.pielS, 'inkfine');
    if (b > .3) inkLine([[x - w * .45, y + h * .84], [x + w * .1, y + h * .9], [x + w * .55, y + h * .8]], .6, INK, 'inkfine');
  }
  function cara(cx, cy, s, t, o) {
    const g = o.giro || 0, v = o.viento, L = (pts) => curva(pts.map(([x, y]) => [cx + x * s, cy + y * s]));
    boilSeed('capuchaG');
    P(L([[-300, 520], [-430, 180], [-440, -160], [-270, -430], [20, -520], [300, -420], [450, -150], [430, 190], [300, 520]]), C.capa, { sw: 1.8 });
    N(L([[-290, 510], [-415, 180], [-425, -150], [-330, -330], [-330, 60], [-230, 420]]), C.capaS);
    P(L([[-250, 500], [-352, 160], [-350, -130], [-220, -345], [20, -410], [240, -340], [362, -120], [350, 170], [250, 500]]), C.forro, { sw: 1.2 });
    boilSeed('peloAtras');
    P(L([[-250, 420], [-318, 120], [-300, -170], [-150, -340], [30, -372], [200, -320], [314, -150], [326, 130], [262, 410], [120, 330], [-110, 330]]), C.pelo, { sw: 1.2 });
    boilSeed('cuello');
    P(L([[-78, 230], [-84, 400], [-160, 470], [160, 470], [88, 400], [80, 230]]), C.pielS, { sw: 1 });
    P(L([[-420, 640], [-330, 460], [-150, 410], [-20, 476], [130, 410], [320, 460], [430, 640]]), C.capa, { sw: 1.8 });
    N(L([[-410, 640], [-322, 470], [-150, 424], [-60, 460], [-190, 520], [-230, 640]]), C.capaS);
    inkLine([[cx - 20 * s, cy + 476 * s], [cx - 14 * s, cy + 640 * s]], 1.2);
    boilSeed('caraG');
    P(L([[-222, -150], [-238, 20], [-214, 130], [-128, 232], [4 + g * 10, 292], [132, 232], [220, 130], [240, 20], [224, -150], [0, -300]]), C.piel, { sw: 1.4 });
    N(L([[-216, -140], [-226, 0], [-120, -28], [0, -10], [110, -30], [228, 0], [216, -140], [0, -290]]), C.pielS, 150);   // sombra del fleco
    N(L([[-128, 228], [4 + g * 10, 288], [132, 228], [60, 236], [0, 246], [-60, 236]]), C.luz, 120);                    // luz del farol desde abajo
    for (const d of [-1, 1]) { boilSeed('rubor' + d); for (const k of [-1, 0, 1]) inkLine([[cx + (d * 150 + k * 20 + g * 14 + 6) * s, cy + 104 * s], [cx + (d * 150 + k * 20 + g * 14 - 8) * s, cy + 128 * s]], .6, '#e8788a', 'inkfine'); }
    ojo(cx + (-112 + g * 16) * s, cy + 28 * s, s, -1, o); ojo(cx + (112 + g * 16) * s, cy + 28 * s, s, 1, o);
    boilSeed('nariz'); inkLine([[cx + (g * 26 - 2) * s, cy + 118 * s], [cx + (g * 26 + 9) * s, cy + 132 * s], [cx + (g * 26 - 3) * s, cy + 136 * s]], .8, '#b86a6a', 'inkfine');
    boilSeed('boca'); const mx = cx + g * 20 * s, my = cy + 196 * s;
    if (o.boca === 0) inkLine([[mx - 26 * s, my + (o.fija ? 0 : 3) * s], [mx, my + (o.fija ? 3 : -1) * s], [mx + 26 * s, my + (o.fija ? -2 : 3) * s]], .9);
    else { const a = (o.boca === 1 ? 13 : 27) * s, w = (o.boca === 1 ? 25 : 31) * s; P(curva([[mx - w, my - a * .3], [mx, my - a * .55], [mx + w, my - a * .3], [mx + w * .6, my + a * .75], [mx, my + a], [mx - w * .6, my + a * .75]]), '#8c2f45', { sw: .8 }); N(ellPts(mx, my + a * .62, w * .55, a * .32, 12), '#f08a8a'); }
    // fleco: mechones con punta; la punta se mueve mas que la raiz y cada uno llega tarde a su manera
    const M = [[-236, -40, 172, -34], [-150, -96, 92, -20], [-62, -110, 116, -6], [30, -112, 84, 14], [112, -98, 104, 20], [226, -46, 176, 30]];
    boilSeed('coronilla'); P(L([[-262, -20], [-262, -180], [-130, -330], [20, -366], [170, -328], [268, -180], [272, 40], [222, 14], [176, -40], [0, -150], [-150, -118], [-196, -60]]), C.pelo, { sw: 1.2 });
    M.forEach(([x, y, l, inc], i) => { boilSeed('mechon' + i); const m = v * (14 + 6 * hash(i)) + wob(t, .55, i * .13) * 8, an = i === 0 || i === 5 ? 46 : 58;
      N(L([[x - an, y - 120], [x - an * .92, y + l * .25], [x + inc + m, y + l], [x + an * .82, y + l * .2], [x + an, y - 120]]), C.pelo);
      inkLine([[cx + (x - an * .92) * s, cy + (y + l * .2) * s], [cx + (x + (inc + m) * .5 - an * .4) * s, cy + (y + l * .7) * s], [cx + (x + inc + m) * s, cy + (y + l) * s], [cx + (x + an * .5) * s, cy + (y + l * .55) * s], [cx + (x + an * .8) * s, cy + (y + l * .18) * s]], .8); });
    boilSeed('brilloPelo'); N(L([[-190, -196], [-90, -246], [30, -262], [150, -236], [206, -186], [120, -214], [20, -232], [-90, -214]]), C.peloL);
    for (const d of [-1, 1]) { boilSeed('ceja' + d); const e = o.ceja; inkLine([[cx + (d * 66 + g * 16) * s, cy + (-74 + e * 17) * s], [cx + (d * 112 + g * 16) * s, cy + (-90 - e * 2) * s], [cx + (d * 168 + g * 16) * s, cy + (-78 - e * 13) * s]], 1.3, INK, 'ink'); }
  }

  // ---------- tomas ----------
  const BOCAS = window.BOCAS || { paso: 1 / 12, bocas: [] };
  function A(t, lt, dur) {
    const lt2 = onTwos(lt), luz = lt < 1.7 ? .85 + .15 * wob(lt, 2.3) : lt < 1.86 ? .1 : lt < 2.0 ? .75 : lt < 2.1 ? .15 : lt < 2.22 ? .5 : 0;
    camBegin(960 + 26 * lt, 560 - 4 * lt, 1.02 + .012 * lt);
    cielo(); nubes(lt); mar(lt); faro(1490, 730, 1.12, luz, lt);
    if (luz > .1) for (let i = 0; i < 9; i++) { boilSeed('estela' + i); const l = (34 + 9 * i) * (.7 + .5 * hash(i + Math.floor(lt * 6))), yy = 826 + i * 17; N([[1490 - l, yy], [1490, yy - 3], [1490 + l, yy], [1490, yy + 4]], C.luz, 190 * luz * (1 - i / 11)); }
    muelle();
    const k = ease(seg(lt2, 0, 1.75)), x = lerp(250, 690, k);
    nina(x, 832, 40, lt2, { paso: k < 1 ? k * 2.5 : 0, brazo: -.25, llama: .42, viento: .1, mira: seg(lt, 1.9, 2.1), ojos: lt > 1.9 ? 1.25 : 1 });
    camEnd();
  }
  function B(t, lt, dur) {
    const lt2 = onTwos(lt), p = [.55, 2.5], cierre = p.reduce((m, q) => Math.min(m, Math.abs(lt2 - q) < .05 ? .04 : Math.abs(lt2 - q) < .13 ? .45 : 1), 1), dec = ease(seg(lt2, 2.45, 2.75));
    camBegin(960, 560 - 8 * lt, 1 + .022 * lt);
    cielo(); nubes(lt + 4);
    const hab = lt2 - .95, i = Math.floor(hab / BOCAS.paso + 1e-6), boca = hab >= 0 && i < BOCAS.bocas.length ? BOCAS.bocas[i] : 0;
    cara(960, 520 + wob(lt2, .35) * 5, 1.12, lt2, { b: Math.min(cierre, 1 - .16 * dec), mx: lerp(.55, .1, dec), my: lerp(-.5, -.1, dec), boca, fija: dec > .5, ceja: lerp(-.9, 1, dec), viento: wob(lt2, .5) * .8 + .5, giro: .35 });
    glow(960, 1180, 620 + 30 * wob(lt, 2.1), '#ff9d4a', .55);
    camEnd();
  }
  function D(t, lt, dur) {
    const lt2 = onTwos(lt), ant = ease(seg(lt2, .1, .45)), sube = backOut(seg(lt2, .5, .74)), brazo = lt2 < .5 ? lerp(-.3, -1.0, ant) : lerp(-1.0, 1.12, sube), golpe = .74, claro = ease(seg(lt, 1.35, 2.1)), faroL = ease(seg(lt, 1.3, 1.45));
    const sh = lt > golpe && lt < 1.1 ? shakeXY(lt, 16 * (1.1 - lt) / .36) : [0, 0];
    camBegin(960 + sh[0], 540 + sh[1], 1.0 + .045 * ease(seg(lt, 1.2, 4.6)));
    cielo(claro); nubes(lt + 8, claro); mar(lt + 8, claro);
    faro(1530, 720, .86, faroL, lt);
    boilSeed('muelleC'); P([[-200, 950], [1180, 972], [1180, 1040], [-200, 1060]], C.muelle2, { sw: 1.5 }); for (let i = 0; i < 6; i++) inkLine([[-40 + i * 230, 956 + i * 3], [-46 + i * 230, 1050]], .7, INK, 'inkfine'); N(rectPts(-200, 1046, 1300, 200), C.muelle);
    if (faroL > .02) { boilSeed('haz'); const a = lerp(-.5, .16, ease(seg(lt, 1.35, 2.5))) + .035 * Math.sin(Math.max(0, lt - 2.5) * 1.3), ox = 1530, oy = 283, R = 2200; for (const [ab, op] of [[.13, 46], [.075, 70], [.03, 110]]) N([[ox, oy], [ox - Math.cos(a - ab) * R, oy + Math.sin(a - ab) * R], [ox - Math.cos(a + ab) * R, oy + Math.sin(a + ab) * R]], '#fff0c0', op * faroL); }
    nina(560, 975, 78, lt2, { brazo, llama: lt < golpe ? .45 : 1, sube: seg(lt2, .5, .7), viento: lt > golpe ? .28 * Math.exp(-(lt - golpe) * 1.6) + .05 : 0, osc: spring(lt2, .74, 3, 13) * .6, ojos: lt > 1.5 ? 1.2 : 1 });
    camEnd();
  }
  shots([[0, A], [3.4, B], [6.8, D]]);
})();
