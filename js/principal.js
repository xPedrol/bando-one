// Bando: a rolagem é a câmera. Cada seção tem um trecho e uma função que desenha a cena naquele ponto.
import Lenis from '../vendor/lenis.mjs';
import { lim, mix, tr, sua, peso, $, $$, est, calmo, Quadros, cobre, entre, imagem } from './nucleo.js';

const raizH = document.documentElement, corpo = document.body, glEl = $('#gl'), teste = /[?&]teste/.test(location.search), forca2d = /[?&]sem3d/.test(location.search);
let W = 1, H = 1, retrato = false, dpr = 1, S = null, A = null, lenis = null, y = 0, relogio = 0, meio = 0; const PI = Math.PI;
const erros = []; if (teste) { addEventListener('error', e => erros.push(e.message || 'recurso: ' + (e.target.src || e.target.href))); addEventListener('unhandledrejection', e => erros.push(String(e.reason))); }

// ---------- trechos ----------
const sec = {}; for (const el of $$('main>section')) sec[el.id] = { el, id: el.id, fundo: $('.fundo', el), frente: $('.frente', el), topo: 0, alt: 1, len: +el.dataset.len || 0, videos: $$('video', el) };
const ordem = Object.values(sec), cx = {};
function mede(forca) {
  const w = innerWidth, sonda = glEl.clientHeight || innerHeight; if (!forca && w === W && Math.abs(sonda - H) < 2) return; W = w; H = sonda; cx.m = cx.sobra = null; retrato = W / H < .8 || W <= 760; dpr = Math.min(devicePixelRatio || 1, retrato ? 2 : 1.75);
  for (const s of ordem) if (s.len) s.el.style.height = Math.round(s.len * (retrato ? .82 : 1) * H / 100) + 'px';
  for (const c of $$('.c-fundo,.c-frente')) { const k = Math.min(dpr, 1.5); c.width = Math.round(W * k); c.height = Math.round(H * k); c._k = null; c._dpr = k; }
  const r = scrollY; for (const s of ordem) { const b = s.el.getBoundingClientRect(); s.topo = b.top + r; s.alt = b.height; }
  if (S) S.medida(W, H, retrato ? Math.min(dpr, 2) : Math.min(dpr, 1.6)); medeCenas(); lenis && lenis.resize();
}
function medeCenas() {
  medePalhetas();
  const g = $('.ga-foto').getBoundingClientRect(); cx.foto = [g.left + g.width / 2, g.top + scrollY + g.height / 2, g.width, g.height];
  // retrato da pose deitada, para o filme da dança encaixar exatamente na tela do aparelho
  const ph = Math.min(W * (retrato ? .95 : .76), H * .66 / .4726); cx.deita = [W / 2, H * (retrato ? .45 : .455), ph];
  if (S) { S.poe(A.raiz, ...cx.deita, 0, 0, -PI / 2); const a = S.px(A.raiz, -3.45, -7.59, .42), b = S.px(A.raiz, 3.45, 7.59, .42); const tw = b[0] - a[0], th = Math.abs(b[1] - a[1]); cx.tela = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, tw, th]; }
  // letras pintadas no concreto e no muro
  const c = $('.chao'); if (!retrato) { est(c, 'left', 'var(--m)'); est(c, 'bottom', '4vh'); est(c, 'top', 'auto'); } else { est(c, 'left', 'var(--m)'); est(c, 'top', 'calc(var(--topo) + 1vh)'); est(c, 'bottom', 'auto'); }
}

// ---------- filmes ----------
const n3 = i => String(i).padStart(3, '0');
const F = {
  danca: new Quadros(136, i => [`cenas/danca/${n3(i)}.webp`, i < 48 ? `cenas/danca/p${n3(i)}.webp` : null]),
  skate: new Quadros(98, i => [`cenas/skate/${n3(i)}.webp`], 60), radio: new Quadros(56, i => [`cenas/radio/${n3(i)}.webp`, `cenas/radio/p${n3(i)}.webp`]), muro: new Quadros(51, i => [`cenas/muro/${n3(i)}.webp`]),
  chuva: new Quadros(48, i => [`cenas/chuva/${n3(i)}.webp`]), chuvaV: new Quadros(48, i => [`cenas/chuva/v${n3(i)}.webp`]),
};
const dados = {}, foto = {};
const carregaCena = { danca() { F.danca.carrega(); }, skate() { F.skate.carrega(); }, radio() { F.radio.carrega(); }, muro() { F.muro.carrega(); }, chuva() { F[retrato ? 'chuvaV' : 'chuva'].carrega(); } };
function limpaTela(c) { const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); return g; }
const poeT = (c, g, T) => g.setTransform(T.s * c._dpr, 0, 0, T.s * c._dpr, T.x * c._dpr, T.y * c._dpr), chaveT = T => `${T.s.toFixed(4)},${T.x.toFixed(1)},${T.y.toFixed(1)}`;
const cam = (sec, n) => { const s = sec[n]; return s._c || (s._c = [$('.c-fundo', s.el), $('.c-frente', s.el)]); };
const emI = (v, i) => { const a = Math.floor(lim(i, 0, v.length - 1)), b = Math.min(a + 1, v.length - 1), t = i - a; return Array.isArray(v[a]) ? v[a].map((x, k) => mix(x, v[b][k], lim(t))) : mix(v[a], v[b], lim(t)); };

// ---------- interfaces na tela do aparelho ----------
let ui = {};
function fazInterfaces(itf) {
  const L = (g, p, t, x, y, a = 'center', c = '#fff') => { g.font = `${p[0]} ${p[1]}px "Libre Franklin"`; g.textAlign = a; g.fillStyle = c; g.fillText(t, x, y); };
  const disparo = (g, x, y, R, rec) => { g.lineWidth = 9; g.strokeStyle = '#fff'; g.beginPath(); g.arc(x, y, R, 0, 7); g.stroke(); g.fillStyle = '#E5A01C'; g.beginPath(); rec ? g.roundRect(x - R * .42, y - R * .42, R * .84, R * .84, 12) : g.arc(x, y, R * .8, 0, 7); g.fill(); };
  const tempo = (g, x, y, t) => { g.fillStyle = '#E5A01C'; g.beginPath(); g.roundRect(x - 92, y - 38, 184, 60, 10); g.fill(); L(g, [800, 40], t, x, y + 6, 'center', '#1F1812'); };
  ui.grava = itf('grava', (g, w, h, t) => { const d = g.createLinearGradient(0, h - 420, 0, h); d.addColorStop(0, 'rgba(0,0,0,0)'); d.addColorStop(1, 'rgba(0,0,0,.75)'); g.fillStyle = d; g.fillRect(0, h - 420, w, 420); tempo(g, w / 2, 118, t); disparo(g, w / 2, h - 210, 74, true); L(g, [700, 38], '1x', w / 2, h - 335); L(g, [600, 34], 'Vídeo', w / 2, h - 66); L(g, [600, 34], 'Foto', w / 2 + 170, h - 66, 'center', 'rgba(255,255,255,.7)'); L(g, [600, 34], 'Sequência', w / 2 - 205, h - 66, 'center', 'rgba(255,255,255,.7)'); });
  ui.deita = itf('deita', (g, w, h, t) => { disparo(g, w - 140, h / 2, 70, true); tempo(g, 142, 90, t); L(g, [700, 36], '1x', 142, h / 2 + 12); L(g, [600, 32], 'Vídeo', 142, h - 64); }, 1518, 690);
  ui.ver = itf('ver', (g, w, h, k) => { L(g, [800, 52], 'Galpão', 54, 210, 'left'); L(g, [500, 34], 'Hoje, 16h40', 54, 262, 'left', 'rgba(255,255,255,.75)'); g.fillStyle = 'rgba(255,255,255,.28)'; g.beginPath(); g.roundRect(54, h - 330, w - 108, 10, 5); g.fill(); g.fillStyle = '#E5A01C'; g.beginPath(); g.roundRect(54, h - 330, Math.max(10, (w - 108) * k / 40), 10, 5); g.fill(); g.beginPath(); g.arc(54 + (w - 108) * k / 40, h - 325, 17, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillRect(w / 2 - 30, h - 230, 20, 74); g.fillRect(w / 2 + 10, h - 230, 20, 74); L(g, [700, 36], '10 s', w / 2 - 170, h - 180); L(g, [700, 36], '10 s', w / 2 + 170, h - 180); });
}

// ================= 1. trem =================
const trem = { s: 3, s2: 0, s0: null, n: 0, D: 0 }; const PE = [$('.porta.e'), $('.porta.d')], T1 = $('.trem-1'), T2 = $('.trem-2');
function porta(f) { const k = (1 - f) * 102; est(PE[0], 'transform', `translateX(${-k}%)`); est(PE[1], 'transform', `translateX(${k}%)`); est(PE[0], 'visibility', f > .001 ? 'visible' : 'hidden'); est(PE[1], 'visibility', f > .001 ? 'visible' : 'hidden'); }
const fxTrem = () => retrato ? .2 : 0;
function cenaTrem(p, dt) {
  const P0 = .1, P1 = .7, L = 9.4815, fx = fxTrem(); let dir = 1.4, esq = -1.4; for (; S && paredeParaPx(dir, .3, W, H, fx)[0] < W * 1.15 && dir < 9; dir += .3); for (; S && paredeParaPx(esq, .3, W, H, fx)[0] > -W * .15 && esq > -9; esq -= .3);
  const ritmo = calmo ? 0 : 1.25; let v = 0;
  if (p <= P0) { v = ritmo * (1 - sua(p / P0) * .9); trem.s += v * dt; trem.s0 = null; trem.x = 99; }
  else { if (trem.s0 == null) { trem.s0 = trem.s; trem.n = Math.ceil((dir + trem.s0) / L); } const x0 = trem.n * L - trem.s0; trem.D = x0 - esq; const d = trem.D * sua(tr(p, P0, P1)); v = Math.abs(d - (trem.d || 0)) / Math.max(dt, .008); trem.d = d; trem.s = trem.s0 + d; trem.x = x0 - d; }
  trem.s2 += (calmo ? 0 : 1.25) * dt;
  const xp = trem.x > 90 ? W * 2 : paredeParaPx(trem.x, .35, W, H, fx)[0], m = cx.m || (cx.m = parseFloat(getComputedStyle(T1).left));
  est(T1, 'clipPath', xp > W ? 'none' : `inset(-1em ${Math.max(0, W - m - xp - (cx.sobra ?? (cx.sobra = W - m - T1.offsetWidth - 0)))}px -1em -4em)`); est(T1, 'visibility', xp < m ? 'hidden' : ''); est(T2, 'visibility', xp > W ? 'hidden' : ''); est(T2, 'clipPath', `inset(-1em -4em -1em ${Math.max(-60, xp - m)}px)`);
  porta(peso(tr(p, .84, .985)));
  if (!S) return; S.limpa(); const u = S.tremG.u, q = S.tremP.u; u.s.value = trem.s; u.cauda.value = trem.x; u.borr.value = lim(v * .05, .004, .42); u.som.value = 1; u.fx.value = fx; q.s.value = trem.s2 + 2; q.borr.value = calmo ? .004 : .05; q.fx.value = 0;
  const t = S.trem(true); S.trem(false); S.r.clearDepth();
  const e = peso(tr(p, .3, .74)), osc = calmo ? 0 : Math.sin(relogio * .9) * .012; S.cena.environmentIntensity = 1.1; S.chave.intensity = .6; const seg = Math.floor(14 + relogio) % 60;
  S.tela(t, 1, -1, 0, 0, 0, ui.grava(seg, '00:' + String(seg).padStart(2, '0')), .96);
  retrato ? S.poe(A.raiz, W * mix(.66, .56, e), H * mix(1.0, .68, e), H * mix(.8, .62, e), -.1 + osc, -.3 + .14 * e, mix(-.1, .04, e) + osc) : S.poe(A.raiz, W * mix(.76, .71, e), H * mix(.93, .55, e), H * mix(1.32, .86, e), -.12 + osc + .1 * e, -.34 + .1 * e, mix(-.1, .035, e) + osc);
  A.abre = 0; A.quadro(dt); S.desenha();
}

// ================= 2. dança =================
const telinha = document.createElement('canvas'); telinha.width = 844; telinha.height = 600; let texTelinha = null, tqAtual = -1; const D2 = $('.danca-2'), DT = $('.parede');
function pintaTelinha(q) { if (!q || q[0] === tqAtual || !dados.ret) return; tqAtual = q[0]; const r = emI(dados.ret, q[0] - 60), g = telinha.getContext('2d'); g.drawImage(q[1][0], r[0] + 4, r[1] + 4, r[2] - r[0] - 8, r[3] - r[1] - 8, 0, 0, 844, 600); if (texTelinha) texTelinha.needsUpdate = true; }
const quadroDanca = p => p * 135;
function cenaDanca(p, dt) {
  porta(1 - peso(tr(p, .005, .1))); const i = quadroDanca(tr(p, .03, .84)), q = F.danca.pega(i), [c, c2] = cam(sec, 'danca'); est(DT, 'opacity', (.92 * (1 - tr(i, 36, 46))).toFixed(3)); est(D2, 'opacity', sua(tr(p, .8, .88)).toFixed(3));
  if (q) {
    const fx = retrato ? emI(dados.cDanca, Math.min(i, 47)) : .5; let T = cobre(W, H, 1440, 810, mix(fx, .5, 0), .5);
    if (cx.tela && i > 48) { const r = dados.ret[75], ph = cx.tela[3], s = ph / (r[3] - r[1]); const T2_ = { s, x: cx.tela[0] - (r[0] + r[2]) / 2 * s, y: cx.tela[1] - (r[1] + r[3]) / 2 * s }; T = entre(T, T2_, sua(tr(i, 50, 118))); }
    const k = q[0] + chaveT(T); if (c._k !== k) { c._k = k; let g = limpaTela(c); g.fillStyle = '#16110D'; g.fillRect(0, 0, c.width, c.height); poeT(c, g, T); g.drawImage(q[1][0], 0, 0, 1440, 810); g = limpaTela(c2); const o = dados.pDanca[q[0]]; if (q[1][1] && o) { poeT(c2, g, T); g.drawImage(q[1][1], o[0], o[1], o[2], o[3]); } }
    if (q[0] >= 60) pintaTelinha(q);
  }
  if (!S) return; const f = sua(tr(p, .86, .94)); est(glEl, 'opacity', f.toFixed(3)); if (f <= 0) return; S.limpa(); poseDeita(0, dt); S.desenha();
}
function telaDanca(rz) { const deit = rz < -PI / 4; if (deit) S.tela(texTelinha, 2.2 / 1.4067, 1, 0, 0, 1, ui.deita(0, '00:41')); else S.tela(texTelinha, 1, 2.2 * 1.4067, 0, .12, 0, ui.ver(Math.round((135 - tqAtual)), Math.round(135 - tqAtual))); }
function poseDeita(e, dt) { S.poe(A.raiz, ...cx.deita, 0, 0, -PI / 2); telaDanca(-PI / 2); S.cena.environmentIntensity = 1.3; S.chave.intensity = 1.2; A.abre = 0; A.quadro(dt); }

// ================= 3. aparelho =================
const ap = { ry: PI - .55, rx: .1, vy: 0, vx: 0, alvoY: null, alvoX: null, aberto: false, ab: 0, acab: 'lixa', usou: false, peca: 0, pega: false }; const COR = $('.cor'), APEL = sec.aparelho.el, SKF = sec.skate.fundo;
const PECAS = [
  ['Tela', ['vidro', 'painel'], 'OLED de 6,5 polegadas, 120 Hz. Brilho de até 2.000 nits, para uso sob sol direto.'],
  ['Câmera', ['cameras', 'ilha'], 'Duas câmeras de 50 MP com estabilização óptica. Aro de aço com rolamento 608, padrão de roda de skate.'],
  ['Placa', ['placa'], 'Processador de 3 nanômetros com blindagem de aço, que dissipa o calor em gravações longas.'],
  ['Bateria', ['bateria'], '5.600 mAh. Abas de remoção rápida permitem a troca sem cola e sem ferramenta de calor.'],
  ['Alto-falante', ['falante', 'motor'], 'Par estéreo com câmara própria e resposta de graves a partir de 60 Hz.'],
  ['Traseira', ['traseira', 'bobina'], 'Acabamento antiderrapante e carregamento sem fio de 15 W.'],
];
const perto = a => { const k = 2 * PI; return a + k * Math.round((ap.ry - a) / k); };
function montaAparelho() {
  const G = $('.ap-acab'), pal = $('.palco'), ul = $('.ap-pecas ul'), pp = $('.ap-pecas p'), bt = $('.ap-abre');
  for (const [k, a] of Object.entries(ACABAMENTOS)) { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'radio'); b.dataset.k = k; b.innerHTML = `<i style="background:${a.costas}"></i><span>${a.nome}</span>`; b.onclick = () => troca(k); G.append(b); }
  G.onkeydown = e => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (!d) return; e.preventDefault(); const v = $$('button', G), n = v[(v.findIndex(b => b.dataset.k === ap.acab) + d + v.length) % v.length]; n.focus(); troca(n.dataset.k); };
  PECAS.forEach(([n, , t], i) => { const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.onclick = () => mostra(i); li.append(b); ul.append(li); });
  const mostra = i => { ap.peca = i; A.foco = PECAS[i][1]; pp.textContent = PECAS[i][2]; $$('button', ul).forEach((b, k) => b.setAttribute('aria-pressed', k === i)); };
  bt.onclick = () => rola(sec.aparelho.topo + sec.aparelho.alt * (ap.aberto ? .17 : .42), 1.3);
  ap.mostra = mostra; ap.abre = v => { ap.aberto = v; APEL.classList.toggle('aberto', v); bt.textContent = v ? 'Montar' : 'Desmontar'; bt.setAttribute('aria-pressed', v); ap.alvoY = perto(PI - (v ? 1 : .55)); ap.alvoX = v ? .2 : .1; if (!v) { A.foco = null; ap.passo = -1; } };
  let x0 = 0, y0 = 0, t0 = 0; pal.onpointerdown = e => { ap.pega = true; ap.alvoY = ap.alvoX = null; ap.vy = ap.vx = 0; x0 = e.clientX; y0 = e.clientY; t0 = performance.now(); pal.setPointerCapture(e.pointerId); };
  pal.onpointermove = e => { if (!ap.pega) return; const dx = e.clientX - x0, dy = e.clientY - y0, t = performance.now(), d = Math.max(8, t - t0) / 1000, k = 2.6 / Math.min(W, 900); x0 = e.clientX; y0 = e.clientY; t0 = t; ap.ry += dx * k; ap.vy = mix(ap.vy, dx * k / d, .5); if (e.pointerType === 'mouse') { ap.rx = lim(ap.rx + dy * k, -1.1, 1.1); ap.vx = mix(ap.vx, dy * k / d, .5); } A.giro += dx * .012; if (Math.abs(dx) > 2) { ap.usou = true; APEL.classList.add('usou'); } };
  pal.onpointerup = pal.onpointercancel = () => { ap.pega = false; ap.vy = lim(ap.vy, -9, 9); };
  pal.onkeydown = e => { const v = { ArrowLeft: [-.35, 0], ArrowRight: [.35, 0], ArrowUp: [0, -.2], ArrowDown: [0, .2] }[e.key]; if (!v) return; e.preventDefault(); ap.usou = true; APEL.classList.add('usou'); ap.alvoY = (ap.alvoY ?? ap.ry) + v[0]; ap.alvoX = lim((ap.alvoX ?? ap.rx) + v[1], -1.1, 1.1); A.giro += v[0] * 6; };
}
function troca(k, daLoja) {
  if (!ACABAMENTOS[k]) return; ap.acab = k; const a = ACABAMENTOS[k]; if (A) A.acabamento(k); est(COR, 'backgroundColor', a.fundo); APEL.style.setProperty('--ap', a.tinta); $$('.ap-acab button').forEach(b => { b.setAttribute('aria-checked', b.dataset.k === k); b.tabIndex = b.dataset.k === k ? 0 : -1; }); $$('.op.acab input').forEach(i => i.checked = i.value === k);
  if (A && !daLoja && !ap.aberto) { ap.alvoY = perto(PI + (Math.sin(ap.ry - PI) > 0 ? .5 : -.5)); ap.alvoX = .1; } mudaTema();
}
let pingue = 135, sentido = -1, acum = 0;
function cenaAparelho(p, dt) {
  const e1 = peso(tr(p, .0, .13)), e2 = sua(tr(p, .8, .88)), e3 = tr(p, .84, .985), ab = sua(tr(p, .2, .36)) * (1 - sua(tr(p, .72, .84)));
  // física do giro: segue o alvo (botões e teclas) ou a inércia da mão
  if (ap.alvoY != null) { const k = 1 - Math.exp(-5 * dt); ap.ry += (ap.alvoY - ap.ry) * k; ap.rx += (ap.alvoX - ap.rx) * k; } else if (!ap.pega) { ap.ry += ap.vy * dt; ap.rx = lim(ap.rx + ap.vx * dt, -1.1, 1.1); ap.vy *= Math.exp(-2.6 * dt); ap.vx *= Math.exp(-4 * dt); }
  if (S && (ab > .25) !== ap.aberto) ap.abre(ab > .25); ap.ab += (ab - ap.ab) * (1 - Math.exp(-11 * dt)); if (ap.ab < .0005) ap.ab = 0;
  if (S && ap.aberto) { const n = Math.min(PECAS.length - 1, Math.floor(tr(p, .33, .74) * PECAS.length)); if (n !== ap.passo) { ap.passo = n; ap.mostra(n); } }
  const R = Math.hypot(W, H); est(COR, 'clipPath', p > .12 ? 'none' : `circle(${(R * .62 * sua(tr(p, .015, .12))).toFixed(0)}px at 50% 46%)`); est(sec.aparelho.frente, 'opacity', (sua(tr(p, .1, .15)) * (1 - tr(p, .8, .85))).toFixed(3)); est(sec.aparelho.frente, 'visibility', p > .09 && p < .86 ? '' : 'hidden');
  if (!S) { est(SKF, 'clipPath', p > .85 ? `circle(${tr(p, .85, 1) * R}px at 50% 50%)` : 'circle(0px)'); return; }
  S.limpa(); acum += dt; if (acum > 1 / 14) { acum = 0; pingue += sentido; if (pingue <= 96) sentido = 1; if (pingue >= 135) sentido = -1; const q = calmo ? null : F.danca.pega(pingue); if (q && q[0] >= 60) pintaTelinha(q); }
  const bal = ap.usou || calmo ? 0 : Math.sin(relogio * .7) * .1, alvoFim = PI + 2 * PI * Math.round((ap.ry - PI) / (2 * PI));
  let ry = mix(0, ap.ry + bal, e1), rx = mix(0, ap.rx, e1), rz = mix(-PI / 2, retrato ? 0 : .06, e1); ry = mix(ry, alvoFim, e2); rx = mix(rx, 0, e2); rz = mix(rz, 0, e2);
  const hf = retrato ? .5 : .76, ha = retrato ? .4 : .6, h = mix(cx.deita[2], H * mix(hf, ha, ap.ab), e1), x = W * mix(.5, retrato ? .5 : mix(.52, .4, ap.ab), e1), yy = mix(cx.deita[1], H * (retrato ? mix(.535, .38, ap.ab) : .52), e1);
  const s = S.poe(A.raiz, x, yy, h, rx, ry, rz); telaDanca(rz); S.cena.environmentIntensity = mix(1.3, 1.15 + .75 * ap.ab, e1); S.chave.intensity = mix(1.2, 1.9 + 1.3 * ap.ab, e1); A.abre = lim(ap.ab); A.quadro(dt);
  if (e1 > .3 && e3 < .4) { const m = S.sombra, k = s * (1 + .5 * ap.ab); m.visible = true; m.position.copy(A.raiz.position); m.position.x += .8 * s; m.position.y -= 1.3 * s; m.position.z = -8 * s; m.rotation.set(0, 0, rz); m.scale.set((Math.abs(Math.cos(ry)) * 7.4 + Math.abs(Math.sin(ry)) * (1 + 13 * ap.ab)) * k * 3.6, 15.7 * k * 1.95, 1); m.material.opacity = (.34 - .2 * ap.ab) * tr(e1, .3, 1) * (1 - e3 / .4); }
  if (e3 > 0) { const A0 = S.px(A.raiz, -1.92, 5.55, -.72), k = Math.exp(Math.log(R / 2 / (.56 * s / S.un(1)) * 1.12) * e3 ** 1.5), c = sua(lim(e3 * 1.5)), X = mix(A0[0], W / 2, c), Y = mix(A0[1], H / 2, c), r = S.lente(A.raiz, k, X, Y), ab = sua(tr(e3, .3, .8)); est(SKF, 'clipPath', ab > 0 ? `circle(${(r * ab).toFixed(1)}px at ${X.toFixed(1)}px ${Y.toFixed(1)}px)` : 'circle(0px at 0 0)'); } else est(SKF, 'clipPath', 'circle(0px at 0 0)');
  S.desenha();
}

// ================= 4. skate =================
const POSES = [5, 13, 23, 33, 43, 60, 69, 79, 91], NOTA = $('.sk-nota'), CH = $('.chao');
function pintaSkate(g, i) {
  const poe = k => { const im = F.skate.imgs.get(k), o = dados.pSkate[k]; if (im && im[0] && o) g.drawImage(im[0], o[0], o[1], o[2], o[3]); else if (!im) falta = true; };
  let falta = false; for (const k of POSES) if (k >= 48 && k <= i) poe(k); const q = F.skate.pega(i); if (q && q[0] >= 48) poe(q[0]); for (const k of POSES) if (k < 48 && k <= i) poe(k); if (q && q[0] < 48) poe(q[0]); return falta;
}
function cenaSkate(p) {
  const i = tr(p, 0, .72) * 97, [c, c2] = cam(sec, 'skate'); for (const k of POSES) F.skate.abre(k); let T;
  if (retrato) { const alt = H * .6, s = alt / 900, X = emI(dados.cSkate, i), a = { s, x: lim(W / 2 - X * 1600 * s, W - 1600 * s, 0), y: H * .34 }, s2 = (W * .94) / 1600, b = { s: s2, x: W * .03, y: H * .4 }; T = entre(a, b, peso(tr(p, .7, .86))); }
  else T = cobre(W, H, 1600, 900, .5, .5);
  const g0 = `${Math.round(i)}|${chaveT(T)}|${F.skate.imgs.size}`; if (c._k !== g0 && foto.pista) { c._k = g0; const g = limpaTela(c); g.fillStyle = '#1F1812'; g.fillRect(0, 0, c.width, c.height); poeT(c, g, T); g.drawImage(foto.pista, 0, 0, 1600, 900); const f = limpaTela(c2); poeT(c2, f, T); pintaSkate(f, i); }
  if (p > .05) est(SKF, 'clipPath', 'none'); est(NOTA, 'opacity', sua(tr(p, .76, .84)).toFixed(3)); est(CH, 'opacity', (retrato ? 1 : .88 * sua(tr(p, .02, .12))).toFixed(3));
  const sobe = peso(tr(p, .9, 1)); est(SKF, 'transform', `translateY(${(-100 * sobe).toFixed(2)}%)`); est(sec.skate.frente, 'transform', `translateY(${(-100 * sobe).toFixed(2)}%)`); est(sec.radio.fundo, 'transform', `translateY(${(100 - 100 * sobe).toFixed(2)}%)`);
}

// ================= 5. rádio =================
const RA = $('.azul'), ZN = $('.ra-nota'), RB = $('#radio .breu');
function cenaRadio(p) {
  est(sec.radio.fundo, 'transform', 'none'); const i = tr(p, 0, .74) * 50, q = F.radio.pega(i), [c, c2] = cam(sec, 'radio'); if (!q) return; const z = tr(p, .7, .97), fx = retrato ? mix(emI(dados.cRadio, i), .2, sua(tr(p, .5, .76))) : .5;
  let T = cobre(W, H, 1440, 810, fx, .5); if (z > 0) { const k = Math.exp(Math.log(Math.hypot(W, H) / 2 / (78 * T.s)) * z ** 1.35), ax = 270, ay = 596, X = mix(T.x + ax * T.s, W / 2, sua(lim(z * 1.4))), Y = mix(T.y + ay * T.s, H / 2, sua(lim(z * 1.4))); T = { s: T.s * k, x: X - ax * T.s * k, y: Y - ay * T.s * k }; }
  const k = q[0] + chaveT(T); if (c._k !== k) { c._k = k; let g = limpaTela(c); poeT(c, g, T); g.drawImage(q[1][0], 0, 0, 1440, 810); g = limpaTela(c2); const o = dados.pRadio[q[0]]; if (q[1][1] && o) { poeT(c2, g, T); g.drawImage(q[1][1], o[0], o[1], o[2], o[3]); } }
  est(RA, 'opacity', (1 - sua(tr(p, .36, .5))).toFixed(3)); est(ZN, 'opacity', (sua(tr(p, .16, .26)) * (1 - tr(p, .68, .72))).toFixed(3)); est(RB, 'opacity', sua(tr(z, .62, .98)).toFixed(3));
}

// ================= 6. chuva =================
const CB = $('#chuva .breu'), CT = $('.ch-tit'), CN = $('.ch-nota');
function cenaChuva(p) {
  const [c] = cam(sec, 'chuva'), fl = F[retrato ? 'chuvaV' : 'chuva'], q = fl.pega(tr(p, .02, .97) * 47);
  if (q) { const im = q[1][0], T = cobre(W, H, im.width, im.height, .5, .5), k = q[0] + chaveT(T); if (c._k !== k) { c._k = k; const g = limpaTela(c); poeT(c, g, T); g.drawImage(im, 0, 0); } }
  est(CB, 'opacity', (1 - sua(tr(p, 0, .12))).toFixed(3)); const sai = 1 - tr(p, .88, .95); est(CT, 'opacity', (sua(tr(p, .2, .3)) * sai).toFixed(3)); est(CN, 'opacity', (sua(tr(p, .42, .52)) * sai).toFixed(3));
}

// ================= 7. noite =================
// Relógio de palhetas: cada folha tem a hora impressa de um lado e o filme do outro. A primeira folha é a chuva; a última, o muro.
const FOLHAS = [null,
  { h: '19:00', cor: '#97402B', t: 'Barbearia', u: 'Bateria carregada', b: 100, fx: .52 }, { h: '22:00', cor: '#2B4C7E', t: 'Garagem', u: 'Após duas horas de vídeo', b: 78, fx: .5 },
  { h: '00:00', cor: '#34513F', t: 'Quadra', u: 'Com vídeo noturno', b: 61, fx: .46 }, { h: '02:00', cor: '#1F1812', t: 'Esquina', u: 'Com mapa e música', b: 40, fx: .5 },
  { h: '06:00', cor: '#E5A01C', tinta: '#1F1812', t: 'Muro', u: 'Fim do uso', b: 12, fx: .3 }, null];
const [PC, PB, PF, PV] = ['cima', 'baixo', 'frente', 'verso'].map(n => $('.pa-' + n)), VIRA = [[0, .1], [.2, .29], [.39, .48], [.58, .67], [.76, .84], [.92, 1]]; let impressa = [], folhaV = -1;
function medePalhetas() { const k = Math.min(dpr, 1.5); for (const c of [PC, PB, PF, PV]) { c.width = Math.round(W * k); c.height = Math.round(H * k / 2); c._k = null; } impressa = []; }
function imprime(i) {                                                        // o lado de papel da folha, desenhado uma vez por tamanho de tela
  if (impressa[i]) return impressa[i]; const f = FOLHAS[i], k = Math.min(dpr, 1.5), [x, y0, w, h] = retrato ? [0, H * .36, W, H * .64] : [0, 0, W * .43, H], c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); const g = c.getContext('2d'); g.scale(k, k); g.fillStyle = f.cor; g.fillRect(0, 0, w, h);
  const m = retrato ? W * .055 + 8 : Math.max(24, W * .042), tx = f.tinta || '#F1E5CB', L = w - m * (retrato ? 2 : 1.7), T = (t, px, peso_, x_, y_, fam = 'Libre Franklin', esp = 0) => { g.font = `${peso_} ${px}px "${fam}"`; g.letterSpacing = esp * px + 'px'; g.fillText(t, x_, y_); };
  g.fillStyle = tx; g.textBaseline = 'alphabetic'; g.font = '900 100px "Libre Franklin"'; g.letterSpacing = '-6px'; const px = L / g.measureText('00:00').width * 100, meioH = H / 2 - y0, larg = () => g.measureText(f.h).width;
  T(f.h, px, 900, m, meioH + px * .355, 'Libre Franklin', -.06); const tp = Math.min(L * .118, H * .06), topo = retrato ? meioH + px * .5 + tp * 1.35 : Math.max(H * .17, 96);
  T('Onze horas de uso', tp, 900, m, topo, 'Libre Franklin', -.045); T('com uma carga.', tp, 900, m, topo + tp * 1.02, 'Libre Franklin', -.045);
  const base = h - (retrato ? Math.max(56, H * .085) : H * .1), nb = Math.min(L * .27, H * .16), ct = Math.max(17, Math.min(24, W * .0165)); T(f.b + '%', nb, 900, m, base, 'Libre Franklin', -.06); T(f.u, ct, 450, m, base - nb * .72 - ct * 1.1, 'Besley'); T(f.t, ct * 1.35, 800, m, base - nb * .72 - ct * 2.6, 'Libre Franklin', -.03);
  return impressa[i] = c;
}
function folha(g, i) {                                                       // desenha a folha inteira, em pontos de tela
  if (i <= 0 || i >= 6) { const c = cam(sec, i <= 0 ? 'chuva' : 'muro')[0]; g.fillStyle = '#16110D'; g.fillRect(0, 0, W, H); if (c.width) g.drawImage(c, 0, 0, W, H); return; }
  const f = FOLHAS[i], v = i < 5 ? sec.noite.videos[i - 1] : foto.muro, [x, y0, w, h] = retrato ? [0, 0, W, H * .36] : [W * .43, 0, W * .57, H], vw = i < 5 ? v.videoWidth : v ? v.width : 0, vh = i < 5 ? v.videoHeight : v ? v.height : 0;
  g.fillStyle = '#2A2019'; g.fillRect(x, y0, w, h); if (vw && (i === 5 || v.readyState > 1)) { const s = Math.max(w / vw, h / vh), sx = lim(f.fx * vw - w / s / 2, 0, vw - w / s); g.drawImage(v, sx, (vh - h / s) * (i === 5 ? .35 : .5), w / s, h / s, x, y0, w, h); }
  const c = imprime(i); retrato ? g.drawImage(c, 0, H * .36, W, H * .64) : g.drawImage(c, 0, 0, W * .43, H);
}
function metade(c, i, baixo, sombra) {
  const v = i > 0 && i < 5 ? sec.noite.videos[i - 1].currentTime.toFixed(3) + sec.noite.videos[i - 1].readyState : i <= 0 ? cam(sec, 'chuva')[0]._k : i > 5 ? cam(sec, 'muro')[0]._k : !!foto.muro, k = i + '|' + v + '|' + sombra.toFixed(2); if (c._k === k) return; c._k = k;
  const g = c.getContext('2d'), e = c.width / W; g.setTransform(e, 0, 0, e, 0, baixo ? -c.height : 0); folha(g, i); if (sombra > .004) { g.fillStyle = `rgba(10,6,3,${sombra})`; g.fillRect(0, 0, W, H); }
}
function cenaNoite(p) {
  let i = 0; while (i < 6 && p >= VIRA[i][1]) i++; const q = i < 6 ? tr(p, ...VIRA[i]) : 0, a = 180 * (q * q * (2.2 - 1.2 * q)); folhaV = a > 70 ? i + 1 : i;   // cai devagar e ganha velocidade
  if (i === 0) cenaChuva(1); if (i >= 5) { const t = sec.muro.fundo.style.transform; cenaMuro(0); est(sec.muro.fundo, 'transform', t || 'none'); }
  const vira = q > 0 && i < 6, s = Math.sin(a * PI / 180); metade(PC, vira ? i + 1 : i, false, vira ? .5 * (1 - lim(a / 90)) : 0); metade(PB, i, true, vira ? .5 * lim((a - 40) / 140) : 0);
  const fr = vira && a < 90, ve = vira && a >= 90; est(PF, 'visibility', fr ? '' : 'hidden'); est(PV, 'visibility', ve ? '' : 'hidden');
  if (fr) { metade(PF, i, false, .42 * s); est(PF, 'transform', `rotateX(${-a.toFixed(2)}deg)`); } if (ve) { metade(PV, i + 1, true, .3 * s); est(PV, 'transform', `rotateX(${(180 - a).toFixed(2)}deg)`); }
  est(DOB, 'opacity', (tr(p, .0, .03) * (1 - tr(p, .975, 1))).toFixed(3));
}
const DOB = $('.dobra');

// ================= 8. muro =================
const RL = $('.rolo'), SP = $('.spray'); let tinta = null; const FX = 86, NF = Math.ceil(1600 / FX) + 1;
function fazTinta() { const c = document.createElement('canvas'); c.width = 1600; c.height = 440; const g = c.getContext('2d'); let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < NF; i++) { const v = 168 + r() * 9 | 0, x = i * FX, a = r() * 16, b = 405 + r() * 22; g.fillStyle = `rgba(${v + 9},${v},${v - 20},.975)`; g.fillRect(x - 3, a, FX + 6, b - a); for (let k = 0; k < 5; k++) { g.fillStyle = `rgba(${r() < .5 ? '255,255,250' : '40,44,48'},${r() * .022})`; g.fillRect(x + r() * FX, a, 8 + r() * 30, b - a); } for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(${r() < .5 ? '255,255,250' : '30,34,38'},${r() * .07})`; g.fillRect(x + r() * FX, a + r() * (b - a), 1.5, 1 + r() * 4); } } tinta = c; }
function cenaMuro(p) {
  est(sec.muro.fundo, 'transform', 'none'); const i = tr(p, .0, .5) * 50, fora = tr(p, .5, .6) * 640, q = F.muro.pega(i), [c, c2] = cam(sec, 'muro'); if (!foto.muro) return; const px = p <= 0 ? 1700 : emI(dados.cMuro, i) * 1600 - fora;
  const fx = retrato ? mix(lim(px / 1600, .12, .88), .4, sua(tr(p, .42, .6))) : .5, T = cobre(W, H, 1600, 900, fx, .4), xw = px + 70, k = `${q ? q[0] : -1}|${px.toFixed(1)}|${chaveT(T)}`;
  if (c._k !== k) { c._k = k; let g = limpaTela(c); poeT(c, g, T); g.drawImage(foto.muro, 0, 0, 1600, 900); for (let j = 0; j < NF; j++) { const x = j * FX, f = sua(lim((x + FX * 1.4 - xw) / 150)); if (f <= 0) continue; const h = 440 * f, w = Math.min(FX, 1600 - x); if (w > 0) g.drawImage(tinta, x, 0, w, h, x, 146, w, h); } g = limpaTela(c2); const o = q && dados.pMuro[q[0]]; if (o && p > 0) { poeT(c2, g, T); g.drawImage(q[1][0], o[0] - fora, o[1], o[2], o[3]); } }
  const ty = T.y + 150 * T.s, fa = 410 * T.s, xp = T.x + (xw + 40) * T.s, m = cx.m || 40, ap2 = tr(p, .7, .76) * 100; est(RL, 'left', `${m}px`); est(RL, 'top', `${(ty + fa * .16).toFixed(0)}px`); est(RL, 'clipPath', `inset(-.2em calc(${ap2.toFixed(1)}% - ${(.2 * (1 - ap2 / 100)).toFixed(3)}em) -.2em ${Math.max(-20, xp - m).toFixed(0)}px)`);
  const fs = Math.min(fa * 1.12, W * .4); est(SP, 'height', `${fs.toFixed(0)}px`); est(SP, 'width', `${(fs * 1800 / 760).toFixed(0)}px`); est(SP, 'left', '50%'); est(SP, 'top', `${(ty + fa / 2).toFixed(0)}px`); est(SP, 'transform', 'translate(-50%,-52%) rotate(-4deg)'); est(SP, '--w', sua(tr(p, .78, .96)).toFixed(3));
}

// ================= 9. garantir =================
let telaLoja = null; 
function cenaGarantir(dt) {
  if (!S) return; S.limpa(); if (!telaLoja) { telaLoja = new S.THREE.CanvasTexture(foto.muro); telaLoja.flipY = false; telaLoja.colorSpace = S.THREE.NoColorSpace; }
  const [x, y0, w, h] = cx.foto, yy = y0 - y, hp = Math.min(h * .86, w * 1.32), o = calmo ? 0 : Math.sin(relogio * .6) * .03; if (yy < -h || yy > H + h) return;
  A.abre = 0; A.foco = null; A.quadro(dt); S.tela(telaLoja, .2557, 1, -.19, 0, 0, null); S.B.visible = true;
  S.poe(S.B, x - hp * .15, yy - hp * .035, hp * .93, .02, PI - .42 + o, .07, -5); S.poe(A.raiz, x + hp * .19, yy + hp * .045, hp * .93, 0, -.3 + o, .07, 5);
  const m = S.sombra; m.visible = true; m.position.set(A.raiz.position.x * .9, A.raiz.position.y - 1.2, -14); m.rotation.set(0, 0, .05); m.scale.set(hp / H * 56, hp / H * 50, 1); m.material.opacity = .42; S.desenha();
}
function montaLoja() {
  const g = $('.op.acab'); for (const [k, a] of Object.entries(ACABAMENTOS)) { const l = document.createElement('label'); l.innerHTML = `<input type="radio" name="acab" value="${k}"${k === 'lixa' ? ' checked' : ''}><span><i style="background:${a.costas}"></i>${a.nome}</span>`; g.append(l); }
  const f = $('.ga-form'), real = v => v.toLocaleString('pt-BR'), av = $('.aviso'); f.onchange = e => { if (e.target.name === 'acab') troca(e.target.value, true); else { const v = +e.target.dataset.preco; $('.preco b').textContent = 'R$ ' + real(v); $('.preco span').textContent = 'ou 12 vezes de R$ ' + (v / 12).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); } av.textContent = ''; };
  f.onsubmit = e => { e.preventDefault(); const d = new FormData(f); av.textContent = `Sua escolha: Bando One ${ACABAMENTOS[d.get('acab')].nome}, ${d.get('mem')}. Página demonstrativa: nenhum pedido foi enviado e nada foi cobrado.`; };
}

// ---------- quem está em cena ----------
let ACABAMENTOS = {}, paredeParaPx = null, atual = null;
const CENAS = { trem: cenaTrem, danca: cenaDanca, aparelho: cenaAparelho, skate: cenaSkate, radio: cenaRadio, chuva: cenaChuva, noite: cenaNoite, muro: cenaMuro };
const ANTES = { skate: p => sec.aparelho.p > .83, radio: () => sec.skate.p > .89 }, NIVEL = { skate: 10, radio: 11, noite: 12, muro: 13 };
for (const [k, n] of Object.entries(NIVEL)) sec[k].fundo.style.zIndex = n; for (const s of ordem) if (s.frente) s.frente.style.zIndex = 20;
const TOPO = $('.topo'); let temaV = ''; function mudaTema() {
  if (!atual) return; const p = atual.p, id = atual.id; let t = atual.el.dataset.tema, am = false; if (id === 'danca') t = p < .52 ? 'claro' : 'escuro'; if (id === 'aparelho') { t = p < .09 ? 'escuro' : ACABAMENTOS[ap.acab] && ACABAMENTOS[ap.acab].tinta === '#FFFFFF' ? 'escuro' : 'claro'; am = p > .07 && ap.acab === 'lixa'; if (p > .95) { t = 'escuro'; am = false; } } if (id === 'noite' && folhaV >= 5) { t = 'claro'; am = folhaV === 5; } if (id === 'trem' && p > .93) t = 'escuro'; if (id === 'muro') t = 'claro'; if (id === 'radio' && p > .88) t = 'escuro';
  const k = t + am; if (k !== temaV) { temaV = k; corpo.dataset.tema = t; corpo.toggleAttribute('data-amarelo', am); }
}
function videos(s, on) { for (const v of s.videos) { if (!v.src && Math.abs(meio - s.meio) < s.alt / 2 + H * 2.5) { v.preload = 'auto'; v.src = v.dataset.src; } let ok = on; if (on && s.id === 'noite') { const n = s.videos.indexOf(v) + 1; let i = 0; while (i < 6 && s.p >= VIRA[i][1]) i++; ok = n === i || n === i + 1; } if (calmo) ok = false; if (ok && v.paused && v.src) v.play().catch(() => { }); else if (!ok && !v.paused) v.pause(); } }
function quadro(dt) {
  relogio += dt; meio = y + H / 2; const fim = sec.muro.topo + sec.muro.alt - H;
  for (const s of ordem) { s.meio = s.topo + s.alt / 2; s.q = (y - s.topo) / (s.id === 'muro' ? s.alt - H : s.alt); s.p = lim(s.q); }
  const naLoja = y > fim + 1; atual = ordem.find(s => s.len && y >= s.topo - .5 && y < s.topo + s.alt - .5) || sec.garantir; if (naLoja && y > sec.garantir.topo - 90) atual = sec.garantir;
  for (const s of ordem) if (s.len) { const on = s === atual || (naLoja && s.id === 'muro' && y < sec.garantir.topo) || (ANTES[s.id] && s.q < 0 && ANTES[s.id]()); s.ativo = on; if (s._on !== on) { s._on = on; s.el.classList.toggle('on', on); } if (s.videos.length) videos(s, on); if (carregaCena[s.id] && Math.abs(meio - s.meio) < s.alt / 2 + H * 3) carregaCena[s.id](); }
  const g3 = ['trem', 'danca', 'aparelho'].includes(atual.id) || naLoja; est(glEl, 'display', g3 ? '' : 'none'); est(glEl, 'zIndex', naLoja ? '85' : '5'); if (atual.id !== 'danca') est(glEl, 'opacity', '1'); if (!['trem', 'danca'].includes(atual.id)) porta(0);
  // quem entra por cima de outra cena precisa estar desenhado antes de aparecer
  for (const s of ordem) if (s.ativo && s !== atual && s.q < 0) { if (s.id === 'skate') { cenaSkate(0); } else if (s.id === 'radio') { const t = sec.radio.fundo.style.transform; cenaRadio(0); est(sec.radio.fundo, 'transform', t); } else if (s.id === 'muro') { const t = sec.muro.fundo.style.transform; cenaMuro(0); est(sec.muro.fundo, 'transform', t); } }
  if (CENAS[atual.id] && !naLoja) CENAS[atual.id](atual.p, dt); else if (naLoja) { if (y < sec.garantir.topo) cenaMuro(1); cenaGarantir(dt); }
  if (atual.id !== 'aparelho' && atual.id !== 'skate') est(SKF, 'clipPath', 'none'); if (atual.id === 'aparelho' && !S) est(glEl, 'display', 'none'); mudaTema(); const some = y > sec.garantir.topo + 40; est(TOPO, 'opacity', some ? '0' : '1'); est(TOPO, 'visibility', some ? 'hidden' : '');
}

// ---------- partida ----------
let feito = 0; const passo = () => { feito++; est(raizH, '--c', Math.min(1, feito / 6).toFixed(2)); };
function vai(alvo) { const s = sec[alvo.slice(1)]; if (!s) return; let t = s.topo; if (s.id === 'aparelho') t += s.alt * .16; rola(t, Math.min(2.2, .9 + Math.abs(t - y) / H * .08)); }
function rola(t, d) { if (lenis) lenis.scrollTo(t, { duration: d, easing: sua }); else scrollTo(0, t); }
async function comeca() {
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; const json = u => fetch(u).then(r => r.json());
  await Promise.all([document.fonts.load('900 100px "Libre Franklin"'), document.fonts.load('100px "Sedgwick Ave Display"'), document.fonts.load('450 20px "Besley"')]).catch(() => { }); passo();
  const [pd, rt, ps, pr, pm, ce] = await Promise.all(['danca/pos', 'danca/ret', 'skate/pos', 'radio/pos', 'muro/pos', 'centro'].map(n => json(`cenas/${n}.json`)));
  Object.assign(dados, { pDanca: pd, ret: rt.ret, pSkate: ps, pRadio: pr, pMuro: pm, cDanca: ce.danca, cSkate: ce.skate, cRadio: ce.radio, cMuro: ce.muro }); passo();
  imagem('cenas/skate/fundo.webp').then(i => foto.pista = i); const muroP = imagem('cenas/muro/fundo.webp').then(i => foto.muro = i); fazTinta();
  try { if (forca2d) throw 0; const m = await import('./palco.js'); ACABAMENTOS = m.ACABAMENTOS; paredeParaPx = m.paredeParaPx; S = await m.montaPalco(glEl, passo); S.THREE = m.THREE; A = S.A; fazInterfaces(m.interfaceTela); texTelinha = new m.THREE.CanvasTexture(telinha); texTelinha.flipY = false; texTelinha.colorSpace = m.THREE.NoColorSpace; }
  catch (e) { if (e) console.warn('Sem 3D:', e); S = null; raizH.classList.add('sem3d'); paredeParaPx = (X, Y, w) => [w / 2 + X * w * .3, 0]; ACABAMENTOS = (await import('./cores.js')).ACABAMENTOS; }
  await muroP; if (S) montaAparelho(); montaLoja(); await document.fonts.ready;
  if (!calmo) lenis = new Lenis({ lerp: .12, wheelMultiplier: 1.1, autoRaf: false, syncTouch: false }); mede(true); troca('lixa');
  addEventListener('resize', () => { mede(); }); document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a) { e.preventDefault(); vai(a.getAttribute('href')); const s = sec[a.getAttribute('href').slice(1)]; if (s && a.classList.contains('pula')) { s.el.tabIndex = -1; s.el.focus({ preventScroll: true }); } } });
  y = scrollY; quadro(.016); window.__pronto = true; raizH.classList.add('pronto'); if (location.hash.length > 1 && sec[location.hash.slice(1)]) { const s = sec[location.hash.slice(1)]; scrollTo(0, s.topo + (s.id === 'aparelho' ? s.alt * .16 : 0)); }
  let ant = performance.now(); const um = t => { const dt = Math.min(.05, (t - ant) / 1000); ant = t; if (lenis) lenis.raf(t); const n = scrollY; y = n; quadro(dt); }; const laco = t => { requestAnimationFrame(laco); if (!window.__para) um(t); }; requestAnimationFrame(laco); if (teste) window.__um = um;
}
if (teste) {
  document.head.append(Object.assign(document.createElement('style'), { textContent: '*{transition:none!important}' })); const dorme = t => new Promise(r => setTimeout(r, t)); Object.assign(window, { __sec: sec, __ap: ap, __erros: erros, __S: () => S, __F: F });
  window.__vai = async (id, p, esp = 350) => { window.__para = true; const s = sec[id], a = id === 'muro' ? s.alt - H : s.alt; const t = Math.round(s.topo + a * p); if (lenis) lenis.scrollTo(t, { immediate: true, force: true }); scrollTo(0, t); y = t; for (let k = 0; k < 6; k++) { quadro(.05); await dorme(esp / 6); } for (let k = 0; k < 20; k++) quadro(.05); return [atual.id, +atual.p.toFixed(3)]; };
  window.__teste = async () => { const r = []; for (const s of ordem) for (const p of [.02, .3, .6, .9]) if (s.len || p < .1) { await window.__vai(s.id, p, 120); if (raizH.scrollWidth > W + 1) r.push(`${s.id} ${p}: sobra lateral ${raizH.scrollWidth - W}px`); } return { erros, avisos: r, H: Math.round(sec.garantir.topo / H) + ' telas' }; };
}
comeca().catch(e => { console.error(e); erros.push(String(e)); raizH.classList.add('pronto'); });
