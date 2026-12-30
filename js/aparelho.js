// O aparelho: carrega o modelo, veste os materiais, desmonta e troca de acabamento.
import * as THREE from 'three';
import { ACABAMENTOS } from './cores.js'; export { ACABAMENTOS };
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const cor = h => new THREE.Color(h);
// quanto cada parte se afasta quando desmonta (cm), da tela para as costas
const AFASTA = { vidro: 6.4, painel: 4.5, chassi: 2.7, moldura: .9, bateria: -1.0, placa: -1.0, motor: -1.0, falante: -1.0, cameras: -2.6, bobina: -3.7, traseira: -5.4, ilha: -7.2 };

// estúdio: sala escura com painéis de luz, que é o que o metal reflete
export function estudio(renderer) {
  const s = new THREE.Scene(), luz = (w, h, x, y, z, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: cor(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ color: cor('#15171b'), side: THREE.BackSide })));
  luz(14, 5, 0, 15, 3, '#ffffff', 3.4); luz(1.6, 20, -15, 1, 6, '#eaf2ff', 5.5); luz(1.1, 18, 14, 0, 9, '#fff1dc', 5); luz(7, 3, 6, 3, 17, '#ffffff', 1.3); luz(.8, 16, 5, 0, -16, '#ffffff', 4.5); luz(2.4, 14, -10, 2, -13, '#dfe8ff', 3.2); luz(20, 6, 0, -14, 2, '#8a8f96', .5);
  const p = new THREE.PMREMGenerator(renderer), t = p.fromScene(s, .018).texture; p.dispose(); return t;
}
// grão de lixa: cada cristal é uma faceta com inclinação própria; alguns são espelhados e faíscam
function texGrao() {
  const n = 1024, faz = () => { const c = document.createElement('canvas'); c.width = c.height = n; return c.getContext('2d'); }, gn = faz(), gr = faz(), dn = gn.createImageData(n, n), dr = gr.createImageData(n, n), h = new Float32Array(n * n); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n * n; i++) { dn.data.set([128, 128, 255, 255], i * 4); dr.data.set([255, 235, 255, 255], i * 4); }
  for (let i = 0; i < 90000; i++) {
    const x = r() * n | 0, y = r() * n | 0, a = r(), R = 1.1 + r() * 1.9, t = r() * 6.283, k = .15 + r() * .62, nx = Math.cos(t) * k, ny = Math.sin(t) * k, nz = Math.sqrt(1 - Math.min(.8, nx * nx + ny * ny)), esp = r() < .13 ? 60 + r() * 60 : 210 + r() * 45;
    for (let j = -3; j <= 3; j++) for (let l = -3; l <= 3; l++) { if (Math.abs(j * Math.cos(t) + l * Math.sin(t)) + Math.abs(l * Math.cos(t) - j * Math.sin(t)) * .7 > R) continue; const o = ((y + j + n) % n) * n + (x + l + n) % n; if (a > h[o]) { h[o] = a; dn.data.set([(nx * .5 + .5) * 255, (ny * .5 + .5) * 255, (nz * .5 + .5) * 255, 255], o * 4); dr.data.set([255, esp, 255, 255], o * 4); } }
  }
  gn.putImageData(dn, 0, 0); gr.putImageData(dr, 0, 0); return [gn, gr].map(g => { const t = new THREE.CanvasTexture(g.canvas); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.6, 3.4); t.anisotropy = 8; return t; });
}
const tela2d = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.flipY = false; return t; };
function texMarca() { return tela2d(1024, 340, (g, w, h) => { g.font = '250px "Sedgwick Ave Display"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText('Bando', w / 2, h / 2 + 12); }); }
function texRotulo() {
  return tela2d(720, 1234, (g, w, h) => {
    g.fillStyle = '#1b1c1f'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9ebe6'; g.font = '900 150px "Libre Franklin"'; g.fillText('5.600', 48, 190); g.font = '700 46px "Libre Franklin"'; g.fillText('mAh', 480, 190);
    g.font = '500 30px "Libre Franklin"'; ['Bateria Bando B1', 'Polímero de lítio, 3,87 V', '21,67 Wh'].forEach((t, i) => g.fillText(t, 50, 270 + i * 44)); g.fillStyle = '#E5A01C'; g.fillRect(0, h - 210, w, 26); g.fillStyle = '#e9ebe6'; g.font = '500 25px "Libre Franklin"'; ['Puxe as abas amarelas para soltar.', 'Não fure. Não esquente. Leve à coleta.'].forEach((t, i) => g.fillText(t, 50, h - 120 + i * 38));
    g.font = '210px "Sedgwick Ave Display"'; g.fillText('Bando', 40, h - 330);
  });
}
// tela: imagem de baixo (filme, quadro, trem) + interface por cima
export const matTela = () => new THREE.ShaderMaterial({ toneMapped: false,
  uniforms: { base: { value: null }, cima: { value: null }, corte: { value: new THREE.Vector4(1, 1, 0, 0) }, deitado: { value: 0 }, luz: { value: 1 }, temCima: { value: 0 }, faixaP: { value: 0 } },
  vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform sampler2D base,cima; uniform vec4 corte; uniform float deitado,luz,temCima,faixaP; varying vec2 u;
    void main(){ vec2 q=mix(u,vec2(1.-u.y,u.x),step(.5,deitado)); vec2 b=(q-.5)*corte.xy+.5+corte.zw; vec3 c=texture2D(base,b).rgb*step(0.,b.x)*step(b.x,1.)*step(0.,b.y)*step(b.y,1.);
      vec4 o=texture2D(cima,q)*temCima; c=mix(c,o.rgb,o.a); gl_FragColor=vec4(c*luz,1.); }` });

export async function carregaAparelho(renderer, aniso = 8) {
  const g = await new GLTFLoader().loadAsync('modelos/aparelho.glb'), raiz = new THREE.Group(), P = {}, M = {};
  while (g.scene.children.length) { const c = g.scene.children[0]; P[c.name] = c; raiz.add(c); }
  const [gr, grAsp] = texGrao(), fis = (o) => new THREE.MeshPhysicalMaterial(o);
  const def = {
    moldura: fis({ color: cor('#3b3d41'), metalness: 1, roughness: .34 }),
    traseira: fis({ color: cor('#131416'), metalness: 0, roughness: .82, normalMap: gr, roughnessMap: grAsp, specularIntensity: 1, sheen: .25, sheenRoughness: .6, sheenColor: cor('#8d949c') }),
    vidro: fis({ color: 0x030304, roughness: .05, metalness: 0, clearcoat: 1, clearcoatRoughness: .02 }), tela: matTela(),
    aco: fis({ color: cor('#d5d8dc'), metalness: 1, roughness: .16 }), preto: fis({ color: 0x050506, roughness: .5 }), plastico: fis({ color: cor('#17181b'), roughness: .55 }),
    bateria: fis({ color: cor('#1c1d20'), roughness: .38, metalness: .35 }), rotulo: fis({ map: texRotulo(), roughness: .6 }), pcb: fis({ color: cor('#0b3a2c'), roughness: .42, clearcoat: .6, clearcoatRoughness: .3 }),
    chip: fis({ color: cor('#131418'), roughness: .5 }), blindagem: fis({ color: cor('#b9b7ae'), metalness: 1, roughness: .38 }), ouro: fis({ color: cor('#d9a043'), metalness: 1, roughness: .28 }), cobre: fis({ color: cor('#c9693a'), metalness: 1, roughness: .3 }),
    faixa: fis({ color: cor('#FFB800'), roughness: .42, clearcoat: .5, clearcoatRoughness: .25 }), lente: fis({ color: 0x020206, roughness: .03, clearcoat: 1, clearcoatRoughness: .01, iridescence: 1, iridescenceIOR: 1.9, iridescenceThicknessRange: [240, 420], specularIntensity: 1, ior: 1.7 }),
    flex: fis({ color: cor('#8a4a14'), roughness: .4, clearcoat: .4 }), chassi: fis({ color: cor('#7d8086'), metalness: 1, roughness: .46 }), grafite: fis({ color: cor('#26272b'), roughness: .55, metalness: .5 }), flash: fis({ color: cor('#fff3cf'), roughness: .3, clearcoat: 1, emissive: cor('#fff1c4'), emissiveIntensity: .12 }), parafuso: fis({ color: cor('#9b9da2'), metalness: 1, roughness: .3 }),
    marca: fis({ map: texMarca(), transparent: true, roughness: .35, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2, color: cor('#e9ebe6') }),
  };
  raiz.traverse(o => { if (o.isMesh) { const n = o.material.name; if (def[n]) o.material = def[n]; M[n] = o.material; o.castShadow = n !== 'tela' && n !== 'marca'; o.receiveShadow = true; } });
  // reflexo do vidro por cima da tela acesa
  const telaM = raiz.getObjectByName('tela'), rf = new THREE.Mesh(telaM.geometry, fis({ color: 0, roughness: .06, clearcoat: 1, clearcoatRoughness: .02, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); rf.position.z = .004; telaM.add(rf);
  const nomes = Object.keys(AFASTA), base = {}, tira = {}; for (const n of nomes) { base[n] = P[n].position.clone(); tira[n] = 0; }
  const esf = ['a', 'b'].map(k => raiz.getObjectByName('esferas_' + k)); let giroR = 0;
  const alvo = {}; const A = { raiz, P, M, tela: M.tela, reflexo: rf.material, abre: 0, foco: null, giro: 0,
    acabamento(k, ja) { const a = ACABAMENTOS[k]; alvo.a = a; alvo.t = ja ? 1 : 0; alvo.c0 = [def.traseira.color.clone(), def.moldura.color.clone(), def.marca.color.clone(), def.traseira.metalness, def.traseira.roughness, def.moldura.roughness, def.traseira.normalScale.x]; if (ja) A.pinta(1); },
    pinta(t) { const a = alvo.a, z = alvo.c0, L = THREE.MathUtils.lerp; if (!a) return; def.traseira.color.lerpColors(z[0], cor(a.costas), t); def.moldura.color.lerpColors(z[1], cor(a.lado), t); def.marca.color.lerpColors(z[2], cor(a.marca), t); def.traseira.metalness = L(z[3], a.metal, t); def.traseira.roughness = L(z[4], a.asp, t); def.moldura.roughness = L(z[5], a.ladoAsp, t); const n = L(z[6], a.grao, t); def.traseira.normalScale.set(n, n); def.traseira.sheen = a.metal ? 0 : .25; },
    quadro(dt) {
      if (alvo.a && alvo.t < 1) { alvo.t = Math.min(1, alvo.t + dt / .7); A.pinta(alvo.t * alvo.t * (3 - 2 * alvo.t)); }
      for (const n of nomes) { const k = 1 - Math.exp(-7 * dt), q = A.foco && A.foco.includes(n) ? 1 : 0; tira[n] += (q - tira[n]) * k; P[n].position.set(base[n].x, base[n].y + tira[n] * 3.4 * A.abre, base[n].z + AFASTA[n] * A.abre); }
      giroR += (A.giro - giroR) * (1 - Math.exp(-5 * dt)); for (const e of esf) e.rotation.z = giroR;
    } };
  A.acabamento('lixa', true); return A;
}
