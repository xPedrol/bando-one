# Cena da chuva: o aparelho no asfalto molhado, em câmera lenta. Renderizada no Cycles.
# blender -b --factory-startup -P chuva3d.py -- <glb> <tela.png> <rua.png> <saida> <largura> <altura> <quadros> <amostras> [lista]
import bpy, sys, math, os, numpy as np
from mathutils import Vector, Matrix, Euler
a = sys.argv[sys.argv.index('--') + 1:]; GLB, TELA, RUA, SAI = a[:4]; W, H, N, AM = map(int, a[4:8]); LISTA = [int(x) for x in a[8].split(',')] if len(a) > 8 else range(N)
RET = H > W; rng = np.random.default_rng(12); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
for tipo in ('OPTIX', 'CUDA'):
    try:
        p.compute_device_type = tipo; p.get_devices(); [setattr(d, 'use', d.type == tipo) for d in p.devices]; sc.cycles.device = 'GPU'; break
    except Exception as e: print(e)
cy = sc.cycles; cy.samples = AM; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 9; cy.transmission_bounces = 7; cy.transparent_max_bounces = 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35; sc.render.image_settings.file_format = 'PNG'

def mat(n, **k):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], o.inputs[0])
    for q, v in k.items(): b.inputs[q.replace('_', ' ')].default_value = v
    return m, nt, b, o
def malha(n, v, f, m, liso=True):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist() if hasattr(v, 'tolist') else v, [], f.tolist() if hasattr(f, 'tolist') else f); me.polygons.foreach_set('use_smooth', [liso] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new(n, me); col.objects.link(o); return o

# ---------- o aparelho ----------
bpy.ops.import_scene.gltf(filepath=GLB); pe = [o for o in bpy.context.scene.objects if o.parent is None]; base = bpy.data.objects.new('base', None); col.objects.link(base)
for o in pe: o.parent = base
C = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)) + (1,)
for n, k in dict(moldura=dict(Base_Color=C('#4a4b50'), Metallic=1, Roughness=.3), traseira=dict(Base_Color=C('#131416'), Roughness=.8), aco=dict(Base_Color=C('#d5d8dc'), Metallic=1, Roughness=.16), preto=dict(Base_Color=C('#060607'), Roughness=.5), plastico=dict(Base_Color=C('#17181b'), Roughness=.5), faixa=dict(Base_Color=C('#f0a512'), Roughness=.35), lente=dict(Base_Color=C('#030308'), Roughness=.03), blindagem=dict(Base_Color=C('#b9b7ae'), Metallic=1, Roughness=.35), flash=dict(Base_Color=C('#fff3cf'), Roughness=.3), vidro=dict(Base_Color=C('#040405'), Roughness=.04)).items(): mat(n, **k)
_, nt, b, _o = mat('tela', Base_Color=(0, 0, 0, 1), Roughness=.035); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(TELA); nt.links.new(im.outputs[0], b.inputs['Emission Color']); LUZ = b.inputs['Emission Strength']
# deitado de costas, em diagonal, um pouco apoiado na ilha das câmeras
giro = math.radians(24 if RET else 52); base.matrix_world = Matrix.Translation((0 if RET else 1.2, 0, .74)) @ Matrix.Rotation(giro, 4, 'Z') @ Matrix.Rotation(math.radians(1.2), 4, 'X') @ Matrix.Rotation(-math.pi / 2, 4, 'X')
bpy.context.view_layer.update(); TOPO = base.matrix_world.copy()            # ponto (x, y) da tela -> mundo: glTF (x,y,z) = Blender (x,-z,y)
naTela = lambda x, y, z=.425: TOPO @ Vector((x, -z, y))

# ---------- asfalto: pedrinhas de verdade, com poças nos pontos baixos ----------
def ruido(n, c):
    g = rng.random((c + 3, c + 3)); q = np.linspace(0, c, n); i = q.astype(int); t = q - i; t = t * t * (3 - 2 * t); L = lambda A, B, w: A * (1 - w) + B * w
    return L(L(g[i][:, i], g[i + 1][:, i], t[:, None]), L(g[i][:, i + 1], g[i + 1][:, i + 1], t[:, None]), t[None])
n, LG = 760, 74.; xs = np.linspace(-LG / 2, LG / 2, n); X, Y = np.meshgrid(xs, xs + 12)
passo = .58; gi = int(LG / passo) + 4; jx, jy, ja, tx_, ty_ = rng.random((5, gi, gi)); D1 = np.full((n, n), 9.); D2 = D1.copy(); Al = np.zeros((n, n)); Inc = np.zeros((n, n)); U = (X - X.min()) / passo + 1; Vv = (Y - Y.min()) / passo + 1; iu, iv = U.astype(int), Vv.astype(int)
for du in (-1, 0, 1):
    for dv in (-1, 0, 1):
        a_, b_ = np.clip(iu + du, 0, gi - 1), np.clip(iv + dv, 0, gi - 1); ox, oy = U - a_ - .1 - .8 * jx[b_, a_], Vv - b_ - .1 - .8 * jy[b_, a_]; d = np.hypot(ox, oy); m = d < D1; D2 = np.where(m, D1, np.minimum(D2, d)); D1 = np.where(m, d, D1); Al = np.where(m, ja[b_, a_], Al); Inc = np.where(m, (tx_[b_, a_] - .5) * ox + (ty_[b_, a_] - .5) * oy, Inc)
bd = np.clip((D2 - D1) / .22, 0, 1); bd = bd * bd * (3 - 2 * bd)      # pedra britada: faces planas, cada uma inclinada para um lado
Z = bd * (.10 + .13 * Al + .20 * Inc) + ruido(n, 7) * .55 + ruido(n, 19) * .22 + ruido(n, 240) * .035; Z -= np.percentile(Z, 58)
# o chão cede onde o aparelho encosta
inv = np.array(TOPO.inverted()); PX = inv[0, 0] * X + inv[0, 1] * Y + inv[0, 3]; PY = inv[2, 0] * X + inv[2, 1] * Y + inv[2, 3]; dd = np.maximum(np.abs(PX) - 3.7, np.abs(PY) - 7.9); s = np.clip(1 - dd / 2.4, 0, 1); s = s * s * (3 - 2 * s); Z = Z * (1 - s) + np.minimum(Z * .5 - .16, -.05) * s
idx = np.arange(n * n).reshape(n, n); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
mA, nt, b, _o = mat('asfalto', Base_Color=(.03, .03, .032, 1), Roughness=.55); b.inputs['Coat Weight'].default_value = .45; b.inputs['Coat Roughness'].default_value = .2; tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 9; tx.inputs['Detail'].default_value = 5; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], tx.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .05; nt.links.new(tx.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
malha('chao', np.stack([X, Y, Z], -1).reshape(-1, 3), F, mA)
malha('longe', [(-120, 40, -.35), (120, 40, -.35), (120, 76, -.35), (-120, 76, -.35)], [(0, 1, 2, 3)], mA)
# água: reflete conforme o ângulo e deixa ver o fundo
mW = bpy.data.materials.new('agua'); mW.use_nodes = True; nt = mW.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.33; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.62, .64, .66, 1); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .015
nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
nw = 460; xw = np.linspace(-26, 26, nw); XW, YW = np.meshgrid(xw, xw + 5); iw = np.arange(nw * nw).reshape(nw, nw); FW = np.stack([iw[:-1, :-1], iw[:-1, 1:], iw[1:, 1:], iw[1:, :-1]], -1).reshape(-1, 4); agua = malha('agua', np.stack([XW, YW, XW * 0 - .02], -1).reshape(-1, 3), FW, mW)

# ---------- gotas ----------
mG, nt, b, _o = mat('gota', Base_Color=(1, 1, 1, 1), Roughness=0.0, IOR=1.333); b.inputs['Transmission Weight'].default_value = 1
def calota(u=18, v=7, ang=1.15):
    P = [(0, 0, 1 - math.cos(ang))]; R = math.sin(ang)
    for i in range(1, v + 1):
        t = ang * i / v
        for j in range(u): P.append((math.sin(t) * math.cos(2 * math.pi * j / u) / R, math.sin(t) * math.sin(2 * math.pi * j / u) / R, (math.cos(t) - math.cos(ang)) / R))
    P = np.array(P); P[0, 2] = (1 - math.cos(ang)) / R; T = [(0, 1 + j, 1 + (j + 1) % u) for j in range(u)] + [(1 + (i - 1) * u + j, 1 + i * u + j, 1 + i * u + (j + 1) % u, 1 + (i - 1) * u + (j + 1) % u) for i in range(1, v) for j in range(u)] + [tuple(1 + (v - 1) * u + j for j in range(u))[::-1]]
    return P, T
CP, CT = calota(); tam = np.sort(np.clip(np.exp(rng.normal(-2.35, .60, 520)), .03, .40))[::-1]; pos = []
for r in tam:
    for _ in range(14):
        x, y = rng.uniform(-3.4, 3.4), rng.uniform(-7.5, 7.5)
        if abs(x) + r > 3.5 or abs(y) + r > 7.6: continue
        if all((x - q[0]) ** 2 + (y - q[1]) ** 2 > ((r + q[2]) * 1.06) ** 2 for q in pos): pos.append((x, y, r)); break
    if len(pos) > 430: break
VV, FF = [], []
for x, y, r in pos:
    e = rng.uniform(.82, 1.2); th = rng.uniform(0, 3.14); q = CP * r; q = np.stack([q[:, 0] * e * math.cos(th) - q[:, 1] / e * math.sin(th), q[:, 0] * e * math.sin(th) + q[:, 1] / e * math.cos(th), q[:, 2] * rng.uniform(.7, .95)], 1); k = len(VV)
    VV += [tuple(TOPO @ Vector((x + c[0], -(.421 + c[2]), y + c[1]))) for c in q]; FF += [tuple(k + i for i in t) for t in CT]
malha('contas', VV, FF, mG); print('gotas', len(pos))
# chuva caindo e respingos: posições por quadro, tudo pela conta
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); esf = bpy.context.object; esf.data.materials.append(mG); esf.data.polygons.foreach_set('use_smooth', [True] * len(esf.data.polygons)); ME = esf.data; bpy.data.objects.remove(esf)
VEL, INC = 2.1, Vector((-.10, .02, 0)); K = 170; gotas = []
for i in range(K):
    y = rng.uniform(-13, 24); gx = rng.uniform(-15, 15) * (1 + max(0, y) * .03); t0 = rng.uniform(-22, N + 12); q = TOPO.inverted() @ Vector((gx, y, 1.2)); no = abs(q.x) < 3.5 and abs(q.z) < 7.6; o = bpy.data.objects.new('g', ME); col.objects.link(o); gotas.append((o, gx, y, t0, 1.2 if no else 0., rng.uniform(.045, .105), no))
resp = []
for g in gotas:
    if g[3] < -14: continue
    for j in range(9 if g[6] else 7):
        an = j / 8 * 6.283 + rng.uniform(-.3, .3); vh = rng.uniform(.07, .2); vz = rng.uniform(.12, .34); o = bpy.data.objects.new('r', ME); col.objects.link(o); resp.append((o, g, an, vh, vz, rng.uniform(.018, .06)))

# ---------- luz: a rua de verdade ao fundo, desfocada ----------
im = bpy.data.images.load(RUA); mR = bpy.data.materials.new('rua'); mR.use_nodes = True; nt = mR.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; hs = nt.nodes.new('ShaderNodeGamma'); hs.inputs[1].default_value = 1.35; nt.links.new(ti.outputs[0], hs.inputs[0]); nt.links.new(hs.outputs[0], em.inputs[0]); em.inputs[1].default_value = 6.5; nt.links.new(em.outputs[0], o_.inputs[0])
def rua(y, w, h, u0, u1, v0, v1, x=0, rz=0):
    me = bpy.data.meshes.new('rua'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])]; me.materials.append(mR); o = bpy.data.objects.new('rua', me); o.location = (x, y, -1); o.rotation_euler.z = rz; col.objects.link(o)
rua(74, 190, 62, 0, 1, .60, 1)
def area(loc, alvo, w, h, cor, f):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.color = cor; l.energy = f; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
area((-26, 30, 26), (0, 0, 0), 14, 10, (.62, .78, 1), 9000); area((30, 22, 12), (0, 0, 0), 5, 16, (1, .56, .2), 7000); area((-6, -14, 34), (0, 2, 0), 22, 12, (.8, .88, 1), 1500)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .012, .018, 1)

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); col.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .05 / .62
sua = lambda t: t * t * (3 - 2 * t)
def quadro(f):
    t = f / (N - 1); e = sua(t); LUZ.default_value = 0 if t < .30 else 1.15 * min(1, (t - .30) / .05)
    az = math.radians((-14 + 26 * e) if not RET else (-6 + 12 * e)); el = math.radians(19 + 14 * e if not RET else 51 + 9 * e); d = (31 - 3.5 * e) if not RET else (34 - 4 * e); al = Vector((-1.6, 1.0, 1.4)) if not RET else Vector((0, 4.6, .6))
    cam.location = al + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d; cam.rotation_euler = (al - cam.location).to_track_quat('-Z', 'Y').to_euler(); fo = naTela(0, -1.5); cam.data.dof.focus_distance = (fo - cam.location).dot((al - cam.location).normalized())
    z = np.zeros((nw, nw))
    for o, x, y, t0, z0, r, no in gotas:
        q = f - t0; o.hide_render = q >= 0 or q < -20; o.location = (x - INC.x * q * -1, y, z0 - q * VEL); o.scale = (r, r, r * 1.25)
        if q > 0 and not no and q < 46:
            R = np.hypot(XW - x, YW - y); fr_ = R - .34 * q; z += .05 * (r / .08) * np.cos(fr_ * 5.2) * np.exp(-(fr_ / .75) ** 2) / (1 + .16 * q) * (1 - q / 46)
    for o, g, an, vh, vz, r in resp:
        q = f - g[3]; h = vz * q - .0135 * q * q; o.hide_render = q <= 0 or h < 0; o.location = (g[1] + math.cos(an) * (vh * q + .1), g[2] + math.sin(an) * (vh * q + .1), g[4] + h + .02); o.scale = (r, r, r)
    co = np.stack([XW, YW, z - .02], -1).astype(np.float32).ravel(); agua.data.vertices.foreach_set('co', co); agua.data.update()
for f in LISTA:
    s_ = f'{SAI}/{f:03d}.png'
    if os.path.exists(s_) and len(a) <= 8: continue
    quadro(f); sc.render.filepath = s_; bpy.ops.render.render(write_still=True); print('feito', f, flush=True)
