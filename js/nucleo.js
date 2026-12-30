// Contas, quadros de filme e trechos de rolagem.
export const lim = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const mix = (a, b, t) => a + (b - a) * t;
export const tr = (p, a, b) => lim((p - a) / (b - a));                       // trecho a→b vira 0→1
export const sua = t => t * t * (3 - 2 * t);                                 // suave nas duas pontas
export const peso = t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2;    // demora a sair, para de uma vez
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

// só escreve no estilo quando o valor muda
const visto = new WeakMap();
export function est(el, k, v) { let m = visto.get(el); if (!m) visto.set(el, m = {}); if (m[k] === v) return; m[k] = v; k[0] === '-' ? el.style.setProperty(k, v) : el.style[k] = v; }

// Sequência de quadros: guarda os arquivos comprimidos e mantém descomprimidos só os vizinhos do quadro atual.
export class Quadros {
  constructor(n, urls, janela = 9) { this.n = n; this.urls = urls; this.j = janela; this.blobs = []; this.imgs = new Map(); this.abrindo = new Set(); this.on = false; }
  carrega() {
    if (this.on) return; this.on = true; let i = 0; const fila = [...Array(this.n).keys()].sort((a, b) => (a % 4 ? 1 : 0) - (b % 4 ? 1 : 0) || a - b);   // primeiro um em cada quatro, depois o resto
    const puxa = async () => { while (i < fila.length) { const k = fila[i++]; try { this.blobs[k] = await Promise.all(this.urls(k).map(u => u ? fetch(u).then(r => r.ok ? r.blob() : null) : null)); } catch { } } };
    for (let k = 0; k < 6; k++) puxa();
  }
  abre(k) {
    if (k < 0 || k >= this.n || this.imgs.has(k) || this.abrindo.has(k) || !this.blobs[k]) return; this.abrindo.add(k);
    Promise.all(this.blobs[k].map(b => b ? createImageBitmap(b) : null)).then(v => { this.imgs.set(k, v); this.novo = true; }).catch(() => { }).finally(() => this.abrindo.delete(k));
  }
  pega(i) {                                                                   // devolve [índice, imagens] do quadro pronto mais perto
    i = Math.round(lim(i, 0, this.n - 1)); this.abre(i); for (let d = 1; d <= this.j; d++) { this.abre(i + d); if (d < 5) this.abre(i - d); }
    if (this.imgs.size > this.j * 2 + 6) for (const [k, v] of this.imgs) if (Math.abs(k - i) > this.j + 3) { v.forEach(b => b && b.close()); this.imgs.delete(k); }
    for (let d = 0; d < 40; d++) { if (this.imgs.has(i - d)) return [i - d, this.imgs.get(i - d)]; if (this.imgs.has(i + d)) return [i + d, this.imgs.get(i + d)]; }
    return null;
  }
  larga() { for (const v of this.imgs.values()) v.forEach(b => b && b.close()); this.imgs.clear(); }
}
// encaixe que cobre a tela, olhando para (fx, fy) da imagem
export function cobre(W, H, w, h, fx = .5, fy = .5) { const s = Math.max(W / w, H / h); return { s, x: lim(W / 2 - fx * w * s, W - w * s, 0), y: lim(H / 2 - fy * h * s, H - h * s, 0) }; }
export const entre = (a, b, t) => { const s = a.s * (b.s / a.s) ** t, k = Math.abs(b.s - a.s) < 1e-4 ? t : (s - a.s) / (b.s - a.s); return { s, x: mix(a.x, b.x, k), y: mix(a.y, b.y, k) }; };
export const imagem = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
