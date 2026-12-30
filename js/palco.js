// O palco 3D: um canvas só, que as seções usam uma de cada vez.
import * as THREE from 'three';
import { carregaAparelho, estudio, ACABAMENTOS } from './aparelho.js';
import { lim, mix, imagem } from './nucleo.js';
export { ACABAMENTOS, THREE };

const D = 60, FOV = 24, V = 2 * D * Math.tan(FOV / 2 * Math.PI / 180), ALT = 15.7;
// O vagão: a faixa retificada volta a passar pela mesma lente olho de peixe do filme, na velocidade que a página quiser.
const FRAG = `precision highp float; uniform sampler2D tira,plano; uniform vec2 res; uniform float s,cauda,borr,luz,som,fx; varying vec2 u;
  const float F=750., YAW=.0418879;
  void main(){ float e=max(res.x/1920.,res.y/1080.); vec2 q=(vec2(u.x,1.-u.y)-.5)*res/e; q.x+=fx*max(0.,960.-.5*res.x/e);
    vec3 c=texture2D(plano,vec2(q.x/1920.+.5,.5-q.y/1080.)).rgb;
    float r=length(q), t=r/F, k=r>.001?sin(t)/r:1./F; vec3 d=vec3(q*k,cos(t)); float z=-d.x*sin(YAW)+d.z*cos(YAW), X=(d.x*cos(YAW)+d.z*sin(YAW))/z, Y=d.y/z, v=(Y+.92)/1.84;
    if(z>.02){ float a=smoothstep(.052,.062,v)*(1.-smoothstep(.985,1.,v)); vec3 m=vec3(0.); float n=0.;
      for(int i=0;i<12;i++){ float x=X+(float(i)/11.-.5)*borr; float g=step(x,cauda); m+=texture2D(tira,vec2((x+s)*.10547,1.-v)).rgb*g; n+=g; }
      n/=12.; float longe=1./(1.+.10*max(0.,abs(X)-1.2)); c=mix(c,m/12./max(n,.001)*longe*.92,n*a); c*=mix(1.,.55,n*(1.-a)); }
    c*=1.-som*.62*smoothstep(.72,.05,u.x)*smoothstep(1.1,.2,u.y); if(fx>0.) c*=1.-som*.55*smoothstep(.5,.9,u.y); gl_FragColor=vec4(c*luz,1.); }`;
export const paredeParaPx = (X, Y, W, H, fx = 0) => { const b = 2.4 * Math.PI / 180, x = X * Math.cos(b) - Math.sin(b), z = X * Math.sin(b) + Math.cos(b), R = Math.hypot(x, Y), th = Math.atan2(R, z), k = 750 * th / Math.max(R, 1e-6), e = Math.max(W / 1920, H / 1080); return [(x * k - fx * Math.max(0, 960 - .5 * W / e)) * e + W / 2, Y * k * e + H / 2]; };

export async function montaPalco(cv, passo = () => { }) {
  const r = new THREE.WebGLRenderer({ canvas: cv, alpha: true, antialias: true, powerPreference: 'high-performance' }); r.toneMapping = THREE.ACESFilmicToneMapping; r.autoClear = false; r.setClearColor(0, 0);
  const cena = new THREE.Scene(), cam = new THREE.PerspectiveCamera(FOV, 1, 5, 200); cam.position.z = D; cena.environment = estudio(r);
  const chave = new THREE.DirectionalLight(0xffffff, 1.6); chave.position.set(-6, 12, 14); cena.add(chave);
  const textura = async (u, rep) => { const t = new THREE.Texture(await imagem(u)); t.colorSpace = THREE.NoColorSpace; if (rep) t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true; passo(); return t; };
  const [A, tira, plano] = await Promise.all([carregaAparelho(r).then(a => (passo(), a)), textura('cenas/trem.webp', true), textura('cenas/tunel.webp')]);
  cena.add(A.raiz); const B = A.raiz.clone(true); B.visible = false; cena.add(B);

  // trem: tela cheia + versão para a tela do aparelho
  const uTrem = () => ({ tira: { value: tira }, plano: { value: plano }, res: { value: new THREE.Vector2(1, 1) }, s: { value: 0 }, cauda: { value: 99 }, borr: { value: .04 }, luz: { value: 1 }, som: { value: 0 }, fx: { value: 0 } });
  const quad = () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: uTrem(), vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: FRAG, depthTest: false, depthWrite: false, toneMapped: false })); m.frustumCulled = false; const s = new THREE.Scene(); s.add(m); s.u = m.material.uniforms; return s; };
  const tremG = quad(), tremP = quad(), alvo = new THREE.WebGLRenderTarget(506, 1112, { depthBuffer: false }); tremP.u.res.value.set(506, 1112); alvo.texture.colorSpace = THREE.NoColorSpace;

  // sombra solta do aparelho, clarão da tela no asfalto e respingo
  const borrao = (w, h, rr, cor) => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.shadowColor = cor; g.shadowBlur = 44; g.shadowOffsetX = 600; g.beginPath(); g.roundRect(128 - w / 2 - 600, 128 - h / 2, w, h, rr); g.fill(); return new THREE.CanvasTexture(c); };
  const placa = (t, op, soma) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: op, depthWrite: false, toneMapped: false, blending: soma ? THREE.AdditiveBlending : THREE.NormalBlending })); m.visible = false; m.renderOrder = -1; cena.add(m); return m; };
  const sombra = placa(borrao(64, 132, 16, '#000'), .3);

  let W = 1, H = 1; const v3 = new THREE.Vector3();
  const P = {
    r, cena, cam, A, B, tremG, tremP, sombra, textura, get W() { return W; }, get H() { return H; },
    medida(w, h, dpr) { W = w; H = h; r.setPixelRatio(dpr); r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); tremG.u.res.value.set(w, h); },
    // põe o aparelho com o centro em (x, y) px e altura h px
    poe(o, x, y, h, rx = 0, ry = 0, rz = 0, z = 0) { const s = h / H * V / ALT, k = (D - z) / D; o.scale.setScalar(s); o.position.set((x / W - .5) * V * W / H * k, (.5 - y / H) * V * k, z); o.rotation.set(rx, ry, rz, 'XYZ'); return s; },
    px(o, x, y, z) { o.updateMatrixWorld(); v3.set(x, y, z).applyMatrix4(o.matrixWorld).project(cam); return [(v3.x * .5 + .5) * W, (.5 - v3.y * .5) * H]; },
    un(px) { return px / H * V; },
    // aproxima da lente: o centro dela vai para (x, y) e a escala cresce k vezes; devolve o raio em px
    lente(o, k, x, y) { o.scale.multiplyScalar(k); o.updateMatrixWorld(); v3.set(-1.92, 5.55, -.72).applyMatrix4(o.matrixWorld); const z0 = 1; o.position.x += (x / W - .5) * V * W / H * (D - z0) / D - v3.x; o.position.y += (.5 - y / H) * V * (D - z0) / D - v3.y; o.position.z += z0 - v3.z; return .56 * o.scale.x / V * H * D / (D - z0); },
    tela(base, sx = 1, sy = 1, ox = 0, oy = 0, deitado = 0, cima = null, luz = 1) { const q = A.tela.uniforms; q.base.value = base; q.corte.value.set(sx, sy, ox, oy); q.deitado.value = deitado; q.cima.value = cima; q.temCima.value = cima ? 1 : 0; q.luz.value = luz; },
    limpa() { r.setRenderTarget(null); r.clear(); sombra.visible = B.visible = false; A.raiz.visible = true; cena.environmentIntensity = 1; chave.intensity = 1.6; },
    chave, desenha() { r.render(cena, cam); },
    trem(naTela) { if (naTela) { r.setRenderTarget(alvo); r.render(tremP, cam); r.setRenderTarget(null); return alvo.texture; } r.render(tremG, cam); }
  };
  return P;
}

// Interfaces desenhadas na tela do aparelho
const feitas = {};
export function interfaceTela(nome, f, w = 690, h = 1518) { let q = feitas[nome]; if (!q) { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; q = feitas[nome] = { g: c.getContext('2d'), t, k: null }; } return (chave, ...a) => { if (q.k !== chave) { q.k = chave; q.g.clearRect(0, 0, w, h); f(q.g, w, h, ...a); q.t.needsUpdate = true; } return q.t; }; }
