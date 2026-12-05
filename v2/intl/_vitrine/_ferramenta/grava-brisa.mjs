// Prévia animada de uma página estática (abre por file://), no padrão dos lotes de páginas:
// grava em 1440x810 (em 1280x720 a capa corta os botões) e reduz para 1280x720.
// Roteiro de 7 s: a abertura anima, o mouse passa nos 2 botões da capa e sai. Capa = quadro de 2,2 s.
// Só deixa sair o file:// e as Google Fonts; o resto (mapas, WhatsApp etc.) é bloqueado.
// uso: node grava-pagina-simples.mjs "<pasta da página>" saida.mp4 capa.jpg
import { chromium } from '/Users/washingtonmelodesouza/Documents/Central/sistemas/area-de-membros/_biblioteca/_ferramentas/node_modules/playwright/index.mjs';
import { spawnSync } from 'node:child_process';
import { mkdtemp, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';

const FFMPEG = '/Users/washingtonmelodesouza/Documents/Central/sistemas/area-de-membros/_biblioteca/_ferramentas/node_modules/ffmpeg-static/ffmpeg';
const [PASTA, OUT, CAPA] = process.argv.slice(2);
const W = 1280, H = 720, SEG = 10.7, CAPA_EM = 3.0;
const url = PASTA;

const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--hide-scrollbars', `--window-size=${W},${H}`] });
const context = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, reducedMotion: 'no-preference', locale: 'en-US', serviceWorkers: 'block' });
await context.route('**/*', (route) => {
  const u = route.request().url();
  if (u.startsWith('http://127.0.0.1:') || /^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(u) || u.startsWith('data:')) return route.continue();
  return route.abort();
});
const page = await context.newPage();
const erros = [];
page.on('pageerror', (e) => erros.push(e.message));

// 1ª visita: aquece o cache (fontes e fotos) e acha os 2 botões da capa.
await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
await page.waitForTimeout(1500);
const botoes = await page.evaluate(() => [...document.querySelectorAll('.sabores__bolhas button, .sabores__bolhas [role=radio]')].map((e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2)]; }));
await page.goto('about:blank');

const cdp = await context.newCDPSession(page);
const quadros = [];
cdp.on('Page.screencastFrame', ({ data, metadata, sessionId }) => {
  quadros.push({ t: metadata.timestamp, data });
  cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
});
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: W, maxHeight: H, everyNthFrame: 1 });
await page.mouse.move(W - 6, H - 6);
await page.goto(url, { waitUntil: 'commit', timeout: 60000 });
const desdeFcp = await page.evaluate(() => new Promise((resolve) => {
  const pronto = () => { const e = performance.getEntriesByName('first-contentful-paint')[0]; resolve(e ? performance.now() - e.startTime : 0); };
  if (performance.getEntriesByName('first-contentful-paint').length) return pronto();
  new PerformanceObserver(pronto).observe({ type: 'paint', buffered: true });
  setTimeout(pronto, 5000);
}));
const inicio = Date.now() / 1000 - desdeFcp / 1000;
const em = (s) => Math.max(0, inicio * 1000 + s * 1000 - Date.now());
const [, b2, b3] = botoes;
const clicar = (b, t) => b && setTimeout(async () => { try { await page.mouse.move(b[0], b[1], { steps: 12 }); await page.mouse.click(b[0], b[1]); await page.mouse.move(W - 6, H - 6, { steps: 10 }); } catch {} }, em(t));
clicar(b2, 3.6); clicar(b3, 6.9);
await page.waitForTimeout(em(SEG) + 600);
await cdp.send('Page.stopScreencast');
const dims = await page.evaluate(() => [innerWidth, innerHeight]);
await browser.close();

const fim = inicio + SEG;
const usados = quadros.filter((q) => q.t >= inicio - 0.05 && q.t <= fim);
if (!usados.length) { console.error('sem quadros'); process.exit(1); }
const dir = await mkdtemp(path.join(tmpdir(), 'grava-'));
let lista = '';
for (let i = 0; i < usados.length; i++) {
  const f = path.join(dir, String(i).padStart(5, '0') + '.jpg');
  await writeFile(f, Buffer.from(usados[i].data, 'base64'));
  const prox = i + 1 < usados.length ? usados[i + 1].t : fim;
  lista += `file '${f}'\nduration ${Math.max(0.001, prox - Math.max(usados[i].t, inicio)).toFixed(4)}\n`;
  if (i === usados.length - 1) lista += `file '${f}'\n`;
}
await writeFile(path.join(dir, 'lista.txt'), lista);
const ff = spawnSync(FFMPEG, ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'lista.txt'),
  '-vf', 'fps=30,scale=1280:720:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-movflags', '+faststart', '-an', OUT]);
if (ff.status !== 0) { console.error(String(ff.stderr)); process.exit(1); }
const q = usados.reduce((m, f) => (Math.abs(f.t - (inicio + CAPA_EM)) < Math.abs(m.t - (inicio + CAPA_EM)) ? f : m), usados[0]);
const bruto = path.join(dir, 'capa.jpg');
await writeFile(bruto, Buffer.from(q.data, 'base64'));
const fc = spawnSync(FFMPEG, ['-y', '-hide_banner', '-loglevel', 'error', '-i', bruto, '-vf', 'scale=1280:720:flags=lanczos', '-q:v', '3', CAPA]);
if (fc.status !== 0) { console.error(String(fc.stderr)); process.exit(1); }
await rm(dir, { recursive: true, force: true });
console.log(JSON.stringify({ out: OUT, quadros: usados.length, fps: +(usados.length / SEG).toFixed(1), tela: dims, botoes, erros }));
