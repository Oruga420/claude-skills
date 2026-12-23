#!/usr/bin/env node
// Dibuja los efectos p5.js del plan y los guarda como WebM con transparencia en fx/.
//   node fx_render.mjs episodio.json            todos los efectos de todas las tomas
//   node fx_render.mjs episodio.json t03        solo los de esa toma
//   node fx_render.mjs --muestra hoja.png       una hoja con todos los efectos, para elegir
// Antes, una vez, en la carpeta del episodio:   npm install p5 puppeteer-core
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const muestra = args[0] === '--muestra' ? path.resolve(args[1] ?? 'fx_muestra.png') : null;
const ruta = muestra ? null : path.resolve(args[0] ?? 'episodio.json');
const raiz = muestra ? process.cwd() : path.dirname(ruta);

function modulo(nombre) {
  for (const base of [raiz, process.cwd(), AQUI]) { try { return createRequire(path.join(base, 'x.js')).resolve(nombre); } catch { /* sigue */ } }
  console.error(`Falta ${nombre}. En ${raiz}: npm install p5 puppeteer-core`); process.exit(1);
}
function buscaP5() {
  for (const base of [raiz, process.cwd(), AQUI]) { const f = path.join(base, 'node_modules/p5/lib/p5.min.js'); if (existsSync(f)) return f; }
  console.error(`Falta p5. En ${raiz}: npm install p5 puppeteer-core`); process.exit(1);
}
function buscaChrome() {
  const c = [process.env.CHROME_PATH, process.env.PUPPETEER_EXECUTABLE_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'];
  const f = c.find((x) => x && existsSync(x)); if (f) return f;
  console.error('No encuentro Chrome. Define CHROME_PATH.'); process.exit(1);
}

const p5js = buscaP5();
const { default: puppeteer } = await import(pathToFileURL(modulo('puppeteer-core')).href);
const nav = await puppeteer.launch({ executablePath: buscaChrome(), headless: true, args: ['--no-sandbox', '--force-color-profile=srgb'] });

const COLOR = { petalos: '#ffc2d4', lluvia: '#dcebff', motas: '#fff1b8', chispas: '#ffb347', impacto: '#ff5d73', lineas_foco: '#ffffff', lineas_velocidad: '#ffffff' };
const completa = (f, W, H, semilla, paleta = {}) => ({ x: .5, y: .5, intensidad: .5, ...f, color: f.color ?? COLOR[f.tipo], tinta: paleta.tinta ?? '#141020', k: f.intensidad ?? .5, semilla: f.semilla ?? semilla, dur: f.dur ?? 1, W, H });

async function pagina(W, H) {
  const pag = await nav.newPage();
  pag.on('pageerror', (e) => { console.error('Error en el efecto: ' + e.message); process.exitCode = 1; });
  await pag.setViewport({ width: W, height: H });
  await pag.setContent('<body style="margin:0;background:transparent"></body>');
  await pag.addScriptTag({ path: p5js });
  await pag.addScriptTag({ path: path.join(AQUI, 'fx_anime.js') });
  await pag.evaluate((w, h) => new Promise((ok) => {
    new p5((p) => { p.setup = () => { p.pixelDensity(1); const c = p.createCanvas(w, h); p.noLoop(); window.P = p; window.C = c.elt; ok(); }; });
  }), W, H);
  return pag;
}
const cuadro = async (pag, o, t) => Buffer.from((await pag.evaluate((o, t) => { FX.dibuja(P, o, t); return C.toDataURL('image/png').slice(22); }, o, t)), 'base64');

if (muestra) {
  const W = 640, H = 360, pag = await pagina(W, H);
  const url = await pag.evaluate((colores, W, H) => {
    const n = FX.tipos.length, c = document.createElement('canvas'), cols = 3; c.width = W * cols; c.height = (H + 34) * Math.ceil(n / cols);
    const x = c.getContext('2d'); x.fillStyle = '#2b2440'; x.fillRect(0, 0, c.width, c.height); x.font = '600 20px sans-serif';
    FX.tipos.forEach((tipo, i) => {
      FX.dibuja(P, { tipo, color: colores[tipo], tinta: '#141020', x: .5, y: .5, k: .6, semilla: 3, dur: 3, W, H }, tipo === 'impacto' ? .02 : tipo === 'chispas' ? .16 : 1.2);
      const X = (i % cols) * W, Y = Math.floor(i / cols) * (H + 34); x.drawImage(C, X, Y, W, H); x.fillStyle = '#fff'; x.fillText(tipo, X + 12, Y + H + 23);
    });
    return c.toDataURL('image/png').slice(22);
  }, COLOR, W, H);
  writeFileSync(muestra, Buffer.from(url, 'base64')); console.log(muestra);
} else {
  const plan = JSON.parse(readFileSync(ruta, 'utf8')), { ancho: W, alto: H, fps } = plan, solo = new Set(args.slice(1));
  mkdirSync(path.join(raiz, 'fx'), { recursive: true });
  const pag = await pagina(W, H);
  for (const [i, toma] of plan.tomas.entries()) {
    if (solo.size && !solo.has(toma.id)) continue;
    for (const [k, f] of (toma.fx ?? []).entries()) {
      if (f.archivo) continue; // un efecto ya hecho (LayerDiffuse, por ejemplo) no se redibuja
      const ini = f.t ?? 0, o = { ...completa({ dur: toma.dur - ini, ...f }, W, H, i * 10 + k, plan.paleta), entra: ini > .05, sale: ini + (f.dur ?? 1e9) < toma.dur - .05 }, n = Math.max(1, Math.round(o.dur * fps)), fin = path.join(raiz, 'fx', `${toma.id}_${k + 1}.webm`), t0 = Date.now();
      const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-auto-alt-ref', '0', '-b:v', '0', '-crf', '26', '-deadline', 'good', '-cpu-used', '5', '-row-mt', '1', fin], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let c = 0; c < n; c++) if (!ff.stdin.write(await cuadro(pag, o, c / fps))) await once(ff.stdin, 'drain');
      ff.stdin.end(); const [cod] = await once(ff, 'close'); if (cod) process.exitCode = 1;
      console.log(`${path.relative(raiz, fin)}  ${o.tipo}, ${n} cuadros, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    }
  }
}
await nav.close();
