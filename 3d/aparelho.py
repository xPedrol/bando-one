# Bando One: aparelho inteiro, por dentro e por fora. Unidade: 1 = 1 cm.
# Eixos do site: x direita, y cima, z para quem olha a tela.
# blender -b --factory-startup -P 3d/aparelho.py -- modelos/aparelho.glb
import bpy, bmesh, math, sys, os
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'modelos/aparelho.glb')
W, H, T, R = 7.42, 15.7, .80, 1.22        # largura, altura, espessura, raio do canto
LX, LY, LR = 1.92, 5.55, 1.14             # centros e raio dos dois rolamentos (608: 22 mm)

# ---------- contornos: campo de distância 2D percorrido pela borda ----------
def d_caixa(w, h, r, n=2.35):             # canto em superelipse
    def f(x, y):
        qx, qy = abs(x)-w/2+r, abs(y)-h/2+r
        return (max(qx,0)**n+max(qy,0)**n)**(1/n)+min(max(qx,qy),0)-r
    return f
def d_circ(cx, cy, r): return lambda x, y: math.hypot(x-cx, y-cy)-r
def smin(a, b, k): h = max(k-abs(a-b), 0)/k; return min(a, b)-h*h*k/4
def d_eixo(cx, cy, r, b):                 # as duas rodas e o eixo
    c = d_caixa(cx*2, b*2, .1, 2)
    return lambda x, y: smin(min(math.hypot(x-cx, y-cy), math.hypot(x+cx, y-cy))-r, c(x, y-cy), .7)
def contorno(f, p0, passo, desl=0):
    e = 1e-3; g = lambda x, y: np.array([(f(x+e,y)-f(x-e,y)), (f(x,y+e)-f(x,y-e))])/(2*e)
    def proj(p):
        for _ in range(5): n = g(*p); p = p-n*(f(*p)-desl)/max(n@n, .2)
        return p
    p = proj(np.array(p0, float)); ini = p.copy(); o = [p]; an = 0
    for i in range(4000):
        n = g(*p); n /= np.linalg.norm(n); t = np.array([-n[1], n[0]]); q = proj(p+t*passo); an += np.linalg.norm(q-p)
        if an > passo*4 and np.linalg.norm(q-ini) < passo*.75: break
        o.append(q); p = q
    # reamostra: poucos pontos nas retas, muitos nas curvas
    o = np.array(o); m = len(o); keep = [0]; ac = 0
    ang = [math.atan2(*(o[(i+1)%m]-o[i])[::-1]) for i in range(m)]
    dist = 0
    for i in range(1, m):
        da = abs((ang[i]-ang[i-1]+math.pi)%(2*math.pi)-math.pi); ac += da; dist += passo
        if ac > math.radians(5) or dist > 1.6: keep.append(i); ac = 0; dist = 0
    return o[keep]
def desloca(C, f, d):                     # mesmo número de pontos, para costurar
    e = 1e-3; o = []
    for x, y in C:
        n = np.array([(f(x+e,y)-f(x-e,y)), (f(x,y+e)-f(x,y-e))]); n /= max(np.linalg.norm(n), 1e-9); o.append((x+n[0]*d, y+n[1]*d))
    return np.array(o)

# ---------- malhas ----------
mats = {}
def mat(n):
    if n not in mats:
        m = bpy.data.materials.new(n); m.use_nodes = True; mats[n] = m
        b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .4
        c = COR.get(n, (.5,.5,.5)); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = 1 if n in METAL else 0
    return mats[n]
COR = dict(moldura=(.55,.56,.58), traseira=(.03,.03,.035), vidro=(.004,.004,.005), tela=(.1,.1,.1), aco=(.75,.76,.78), preto=(.01,.01,.012), plastico=(.05,.05,.055), bateria=(.02,.02,.022),
           rotulo=(.8,.8,.8), pcb=(.01,.05,.035), chip=(.015,.015,.018), blindagem=(.62,.62,.6), ouro=(.85,.55,.2), cobre=(.8,.36,.18), faixa=(1,.55,.01), lente=(.005,.005,.01), flex=(.42,.2,.05), chassi=(.36,.37,.39), grafite=(.045,.045,.05), flash=(.95,.9,.7), parafuso=(.5,.5,.52), marca=(1,1,1))
METAL = {'moldura','aco','blindagem','ouro','cobre','chassi','parafuso'}
def B(p): return (p[0], -p[2], p[1])      # eixos do site -> Blender
def obj(nome, bm, material, ang=32):
    me = bpy.data.meshes.new(nome); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); me.materials.append(mat(material))
    try: me.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass
    return o
def aneis(bm, niveis, fecha0=True, fecha1=True, laco=False):
    """costura contornos (lista de (pontos2d, z))"""
    rs = [[bm.verts.new(B((x, y, z))) for x, y in C] for C, z in niveis]; n = len(rs[0])
    pares = list(zip(rs, rs[1:])) + ([(rs[-1], rs[0])] if laco else [])
    for a, b in pares:
        for i in range(n): bm.faces.new((a[i], a[(i+1)%n], b[(i+1)%n], b[i]))
    if not laco:
        if fecha0: bm.faces.new(rs[0][::-1])
        if fecha1: bm.faces.new(rs[-1])
    return rs
def bisel(f, C, z0, z1, b, passos=3):     # perfil com cantos arredondados
    o = []
    for i in range(passos+1): a = math.pi/2*i/passos; o.append((desloca(C, f, -b*(1-math.sin(a))), z0+b*(1-math.cos(a))))
    for i in range(passos+1): a = math.pi/2*i/passos; o.append((desloca(C, f, -b*(1-math.cos(a))), z1-b*(1-math.sin(a))))
    return o
def bloco(nome, f, p0, z0, z1, b, material, passo=.04, passos=2):
    bm = bmesh.new(); C = contorno(f, p0, passo); aneis(bm, bisel(f, C, z0, z1, b, passos)); return obj(nome, bm, material)
def caixa(nome, cx, cy, w, h, z0, z1, b, material, r=.05, passos=1):
    f0 = d_caixa(w, h, min(r, w/2-.001, h/2-.001), 2); f = lambda x, y: f0(x-cx, y-cy)
    return bloco(nome, f, (cx+w/2, cy), z0, z1, b, material, max(.012, min(w, h)/14), passos)
def torno(nome, cx, cy, perfil, material, n=72, fecha=False, eixo='z', ang=32):
    """revolução: perfil = [(raio, z)]"""
    bm = bmesh.new(); rs = []
    for r, z in perfil:
        rs.append([bm.verts.new(B((cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n), z))) for i in range(n)] if r > 1e-6 else [bm.verts.new(B((cx, cy, z)))])
    for a, b in zip(rs, rs[1:]) if not fecha else list(zip(rs, rs[1:]))+[(rs[-1], rs[0])]:
        for i in range(n):
            j = (i+1) % n
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    return obj(nome, bm, material, ang)
def esfera(nome, c, r, material, u=20, v=12):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r); bmesh.ops.translate(bm, verts=bm.verts, vec=B(c)); return obj(nome, bm, material, 180)
def tubo(nome, pts, r, material, n=8, achata=1):
    bm = bmesh.new(); P = np.array(pts, float); rs = []; up = np.array([0,0,1.])
    for i in range(len(P)):
        t = P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t /= np.linalg.norm(t); s = np.cross(t, up); s /= np.linalg.norm(s); u = np.cross(s, t)
        rs.append([bm.verts.new(B(P[i]+s*r*math.cos(a)+u*r*achata*math.sin(a))) for a in [2*math.pi*k/n for k in range(n)]])
    for a, b in zip(rs, rs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1)%n], b[(i+1)%n], b[i]))
    bm.faces.new(rs[0][::-1]); bm.faces.new(rs[-1]); return obj(nome, bm, material, 60)
def plano(nome, C, z, material, cx=0, cy=0, w=W, h=H, frente=True):
    """face única com UV de 0 a 1 na área w x h"""
    bm = bmesh.new(); vs = [bm.verts.new(B((x, y, z))) for x, y in C]; bm.faces.new(vs if frente else vs[::-1]); uv = bm.loops.layers.uv.new('UVMap')
    for fa in bm.faces:
        for l in fa.loops: x, y = l.vert.co.x, l.vert.co.z; l[uv].uv = ((x-cx)/w+.5 if frente else .5-(x-cx)/w, (y-cy)/h+.5)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); me.materials.append(mat(material)); return o
def uv_plana(o, w=W, h=H, esp=False):
    me = o.data; uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for l in me.loops: c = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((-c.x if esp else c.x)/w+.5, c.z/h+.5)
def grupo(nome, objs):
    e = bpy.data.objects.new(nome, None); bpy.context.collection.objects.link(e)
    # junta por material para poucas chamadas de desenho
    porm = {}
    for o in objs: porm.setdefault(o.data.materials[0].name, []).append(o)
    for m, os_ in porm.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in os_: o.select_set(True)
        bpy.context.view_layer.objects.active = os_[0]
        if len(os_) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = f'{nome}_{m}'; o.data.name = o.name; o.parent = e
    return e

Z0, Z1 = -T/2, T/2
fE = d_caixa(W, H, R); CE = contorno(fE, (W/2, 0), .03)

# ---------- moldura ----------
esp = .17; ch = .055
ext = [(desloca(CE, fE, -ch), Z0), (desloca(CE, fE, -ch*.35), Z0+ch*.35), (CE, Z0+ch), (CE, Z1-ch), (desloca(CE, fE, -ch*.35), Z1-ch*.35), (desloca(CE, fE, -ch), Z1)]
inn = [(desloca(CE, fE, -.125), Z1), (desloca(CE, fE, -.125), Z1-.085), (desloca(CE, fE, -esp), Z1-.085), (desloca(CE, fE, -esp), Z0+.085), (desloca(CE, fE, -.125), Z0+.085), (desloca(CE, fE, -.125), Z0)]
bm = bmesh.new(); aneis(bm, ext+inn, laco=True); mold = [obj('m', bm, 'moldura', 25)]
def lado(nome, eixo, pos, c, comp, larg, alto, material, fundo=.02, b=.03):
    """cápsula sobre a lateral. eixo 'x' (direita/esquerda) ou 'y' (topo/base)"""
    f = d_caixa(comp, larg, larg/2-.001, 2); C = contorno(f, (comp/2, 0), .012); bm = bmesh.new(); s = 1 if pos > 0 else -1
    niv = [(C, -fundo), (C, alto-b), (desloca(C, f, -b*.4), alto-b*.3), (desloca(C, f, -b), alto)] if alto > 0 else [(C, alto), (C, .0015)]
    rs = []
    for CC, d in niv:
        rs.append([bm.verts.new(B((pos+s*d, c+u, v) if eixo == 'x' else (c+u, pos+s*d, v))) for u, v in CC])
    n = len(C)
    for a, bb in zip(rs, rs[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1)%n], bb[(i+1)%n], bb[i]))
    bm.faces.new(rs[-1]); bm.faces.new(rs[0][::-1]); return obj(nome, bm, material, 30)
mold += [lado('vol+', 'x', -W/2, 3.0, 1.15, .27, .045, 'moldura'), lado('vol-', 'x', -W/2, 1.55, 1.15, .27, .045, 'moldura'), lado('liga', 'x', W/2, 2.4, 1.7, .27, .045, 'moldura')]
mold += [lado('rec', 'x', W/2, .35, .82, .30, .065, 'faixa')]                       # botão de gravar, amarelo
for x, c in ((-W/2, 3.0), (-W/2, 1.55), (W/2, 2.4), (W/2, .35)): mold.append(lado('fr', 'x', x, c, {3.0:1.23,1.55:1.23,2.4:1.78,.35:.9}[c], .35, -.01, 'preto'))
mold += [lado('usb', 'y', -H/2, 0, .93, .33, -.01, 'preto'), lado('usb2', 'y', -H/2, 0, .60, .09, .004, 'aco', b=.002)]
for i in range(6): mold += [lado('sp', 'y', -H/2, 1.05+i*.27, .14, .139, -.01, 'preto'), lado('mc', 'y', -H/2, -1.05-i*.27, .14, .139, -.01, 'preto')]
for i in range(3): mold.append(lado('tp', 'y', H/2, 1.6+i*.24, .11, .109, -.01, 'preto'))
for s in (-1, 1): mold.append(lado('pf', 'y', -H/2, s*.72, .17, .169, .003, 'aco', b=.002))
# linhas de antena: faixas finas em volta da moldura
def linha(c, eixo, s):
    bm = bmesh.new(); d = .0025; z = Z1-ch; e = .05
    P = [(s*(W/2+d), c-e), (s*(W/2+d), c+e)] if eixo == 'x' else [(c-e, s*(H/2+d)), (c+e, s*(H/2+d))]
    q = [B((*P[0], -z)), B((*P[1], -z)), B((*P[1], z)), B((*P[0], z))]; bm.faces.new([bm.verts.new(v) for v in q]); o = obj('an', bm, 'plastico')
    o.data.update(); n = o.data.polygons[0].normal; alvo = (s, 0) if eixo == 'x' else (0, s)
    if n.x*alvo[0]+n.z*alvo[1] < 0: o.data.flip_normals()
    return o
for s in (-1, 1):
    for c in (6.0, -6.0): mold.append(linha(c, 'x', s))
    mold.append(linha(-2.35*s, 'y', s))
grupo('moldura', mold)

# ---------- frente ----------
CG = desloca(CE, fE, -.135); fG = lambda x, y: fE(x, y)+.135
bm = bmesh.new(); aneis(bm, bisel(fG, CG, Z1-.08, Z1+.018, .03, 3)); vid = obj('g', bm, 'vidro')
aud = caixa('au', 0, H/2-.21, 1.1, .045, Z1+.0181, Z1+.0186, .0001, 'plastico', .02)
grupo('vidro', [vid, aud])
fT = d_caixa(W-.52, H-.52, R-.26); CT = contorno(fT, (W/2-.26, 0), .03); tela = plano('tela', CT, Z1+.0195, 'tela', w=W-.52, h=H-.52); tela.parent = bpy.data.objects['vidro']
fO = d_caixa(W-.5, H-.5, R-.25); oled = bloco('oled', fO, (W/2-.25, 0), Z1-.15, Z1-.10, .01, 'grafite', .03)
grupo('painel', [oled, caixa('fx1', -1.2, -6.9, 1.6, .7, Z1-.18, Z1-.15, .005, 'flex', .1), caixa('fx2', -1.2, -6.2, .9, .35, Z1-.21, Z1-.15, .01, 'chip', .03), caixa('fx3', 0, 1, 5.6, 9.5, Z1-.156, Z1-.15, .001, 'cobre', .2)])

# ---------- chassi ----------
fC = d_caixa(W-.40, H-.40, R-.2); ch_ = [bloco('c', fC, (W/2-.2, 0), .02, .07, .008, 'chassi', .03)]
for x in (-2.9, 2.9):
    for y in (-7.0, -3.2, .8, 3.4, 7.0): ch_.append(torno('p', x, y, [(0,.1),(.07,.1),(.09,.085),(.09,.06)], 'parafuso', 20))
for y in (-5.5, -1.5, 2.6): ch_.append(caixa('n', 0, y, 5.2, .07, .07, .085, .005, 'chassi', .02))
grupo('chassi', ch_)

# ---------- bateria ----------
bat = [caixa('b', .62, -1.75, 4.75, 8.1, -.27, .0, .05, 'bateria', .22, 3), caixa('b2', .62, 2.42, 4.3, .28, -.2, -.05, .02, 'flex', .04), caixa('b3', -1.2, 2.72, .9, .34, -.24, -.12, .02, 'chip', .03)]
ab = [caixa('aba', .62+s*1.2, -5.7, .5, .6, -.278, -.27, .002, 'faixa', .06) for s in (-1, 1)]
gb = grupo('bateria', bat+ab)
C = contorno(lambda x, y: d_caixa(4.2, 7.2, .12, 2)(x-.62, y+1.55), (.62+2.1, -1.55), .05); r = plano('rotulo', C, -.2745, 'rotulo', .62, -1.55, 4.2, 7.2, frente=False); r.parent = gb

# ---------- placa ----------
rng = np.random.default_rng(7)
pl = [caixa('pb', .0, 5.15, 6.5, 4.2, -.06, -.01, .004, 'pcb', .5), caixa('pb2', -2.55, -.9, 1.25, 8.2, -.06, -.01, .004, 'pcb', .15)]
zt = -.06
def cp(x, y, w, h, a, m='chip'): pl.append(caixa('k', x, y, w, h, zt-a, zt, min(.012, a/3), m, .03))
cp(-.2, 3.75, 1.45, 1.3, .1); cp(-1.95, 3.7, 1.25, .95, .08); cp(1.55, 3.7, 1.3, 1.1, .11, 'blindagem'); cp(2.65, 3.9, .55, 1.2, .08, 'blindagem'); cp(-2.55, 1.5, .95, 1.2, .1, 'blindagem'); cp(-2.55, .1, .9, .8, .07); cp(-2.6, -1.1, .8, .9, .09, 'blindagem'); cp(-2.5, -2.3, .7, .6, .06)
cp(0, 6.95, 2.2, .35, .08, 'blindagem'); cp(-.0, 5.35, .9, .9, .07)
for _ in range(230):                       # componentes miúdos
    if rng.random() < .6: x, y = rng.uniform(-3.05, 3.05), rng.uniform(3.15, 7.05)
    else: x, y = rng.uniform(-3.05, -2.05), rng.uniform(-4.85, 3.0)
    if min(math.hypot(x-LX, y-LY), math.hypot(x+LX, y-LY)) < 1.2: continue
    w, h = ((.1, .055) if rng.random() < .5 else (.055, .1)); w *= rng.uniform(.8, 1.7); h *= rng.uniform(.8, 1.7); pl.append(caixa('s', x, y, w, h, zt-.045, zt, .004, rng.choice(['chip','ouro','blindagem','plastico'], p=[.35,.2,.25,.2]), .008))
for x, y in ((-1.1, 3.0), (.6, 2.98), (2.3, 3.0), (-2.55, -3.4), (-2.55, -4.3)): cp(x, y, .8, .26, .05, 'plastico'); cp(x, y, .62, .07, .06, 'ouro')
for x, y in ((-3.05, 7.0), (3.05, 7.0), (-3.02, 3.25), (3.02, 3.2), (-3.0, -4.75), (0, 6.3)): pl.append(torno('pf', x, y, [(0,zt-.045),(.07,zt-.045),(.1,zt-.03),(.1,zt)], 'parafuso', 20))
grupo('placa', pl)

# ---------- câmeras internas ----------
cam = []
for s in (-1, 1):
    x = s*LX; cam += [caixa('cb', x, LY, 1.75, 1.75, -.30, .0, .03, 'plastico', .18, 2), torno('ct', x, LY, [(.78,-.30),(.78,-.36),(.74,-.375),(.60,-.375),(.58,-.33),(.40,-.30),(.0,-.30)], 'blindagem', 56),
        torno('cl', x, LY, [(.57,-.33),(.5,-.355),(.3,-.375),(0,-.382)], 'lente', 48, ang=180), caixa('cf', x-s*.2, LY-1.35, .7, 1.0, -.09, -.07, .004, 'flex', .08)]
    for a in range(4): cam.append(torno('cp', x+(.76 if a%2 else -.76), LY+(.76 if a>1 else -.76), [(0,-.32),(.05,-.32),(.06,-.30)], 'parafuso', 14))
grupo('cameras', cam)

# ---------- alto-falante, motor, usb ----------
fal = [caixa('f', 1.72, -6.72, 3.0, 1.35, -.28, .0, .04, 'plastico', .25, 2), caixa('f2', 1.72, -6.72, 1.7, .85, -.295, -.28, .006, 'blindagem', .2)]
for i in range(9):
    for j in range(4): fal.append(torno('ff', 1.72-.64+i*.16, -6.72-.24+j*.16, [(0,-.297),(.045,-.297),(.045,-.29)], 'preto', 10))
grupo('falante', fal)
grupo('motor', [caixa('v', -1.55, -6.6, 2.5, .95, -.26, .0, .04, 'blindagem', .16, 2), caixa('v2', -1.55, -6.6, 1.5, .5, -.268, -.26, .003, 'aco', .06), caixa('u', 0, -7.42, 1.0, .42, -.2, .16, .04, 'aco', .16, 2), caixa('u2', -.2, -5.85, 5.2, .32, -.06, -.04, .004, 'flex', .1), caixa('u3', -2.3, -5.9, .8, .4, -.12, -.04, .01, 'chip', .03)])

# ---------- bobina e ímãs ----------
bob = []; n = 11; pts = []
for i in range(n*56+1): a = 2*math.pi*i/56; r = .95+.088*i/56; pts.append((r*math.cos(a), -1.6+r*math.sin(a), -.305))
bob.append(tubo('w', pts, .04, 'cobre', 6)); bob.append(tubo('w2', [(1.92,-1.6,-.305),(2.3,-1.2,-.31),(2.4,.4,-.31),(1.9,1.6,-.31)], .035, 'cobre', 6))
bob.append(torno('gr', 0, -1.6, [(0,-.285),(2.05,-.285),(2.05,-.279),(0,-.279)], 'grafite', 64))
for k in range(18):
    a0, a1 = 2*math.pi*(k+.06)/18, 2*math.pi*(k+.94)/18
    if k == 13: continue
    bm = bmesh.new(); N = 6; rr = []
    for r, z in ((2.16,-.28),(2.16,-.325),(2.5,-.325),(2.5,-.28)): rr.append([bm.verts.new(B((r*math.cos(a0+(a1-a0)*i/N), -1.6+r*math.sin(a0+(a1-a0)*i/N), z))) for i in range(N+1)])
    for a, b in zip(rr, rr[1:]+rr[:1]):
        for i in range(N): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
    for i in (0, N): bm.faces.new([q[i] for q in rr])
    bob.append(obj('im', bm, 'aco'))
grupo('bobina', bob)

# ---------- traseira ----------
fB = lambda x, y: fE(x, y)+.135; CB = desloca(CE, fE, -.135); bm = bmesh.new(); aneis(bm, bisel(fB, CB, Z0-.02, Z0+.08, .035, 3)[::-1]); tr = obj('t', bm, 'traseira'); uv_plana(tr, esp=True)
gt = grupo('traseira', [tr]); C = np.array([(-1.5,-5.75),(1.5,-5.75),(1.5,-4.75),(-1.5,-4.75)]); mk = plano('marca', C, Z0-.0225, 'marca', 0, -5.25, 3, 1, frente=False); mk.parent = gt

# ---------- eixo das lentes: duas rodas e a barra ----------
ZI = Z0-.02; EI = .20; fI = d_eixo(LX, LY, LR+.10, .52); CI = contorno(fI, (LX+LR+.10, LY), .03)
bm = bmesh.new(); aneis(bm, bisel(fI, CI, ZI-EI, ZI+.01, .06, 4)); il = [obj('i', bm, 'moldura')]
zt = ZI-EI
for s in (-1, 1):
    x = s*LX
    il += [torno('pista', x, LY, [(LR,zt+.01),(LR,zt-.045),(LR-.02,zt-.07),(LR-.16,zt-.07),(LR-.18,zt-.055),(LR-.18,zt-.01),(LR-.21,zt+.0)], 'aco', 96),      # pista de fora
           torno('fundo', x, LY, [(LR-.17,zt-.004),(.55,zt-.004)], 'preto', 64),
           torno('pista2', x, LY, [(.72,zt+.0),(.70,zt-.055),(.68,zt-.07),(.60,zt-.07),(.575,zt-.05),(.565,zt-.02)], 'aco', 80),                               # pista de dentro
           torno('corpo', x, LY, [(.565,zt-.03),(.50,zt-.01),(.47,zt+.03),(.36,zt+.045),(.34,zt+.07),(.24,zt+.08),(0,zt+.085)], 'preto', 64),
           torno('aro', x, LY, [(.44,zt+.012),(.40,zt+.004),(.38,zt+.03)], 'aco', 64)]
il += [torno('fl', 0, LY+.12, [(.17,zt+.002),(.17,zt-.012),(.15,zt-.018),(0,zt-.018)], 'flash', 40), torno('fa', 0, LY+.12, [(.2,zt+.002),(.2,zt-.008),(.17,zt-.008)], 'aco', 40), torno('mi', 0, LY-.26, [(.035,zt-.001),(0,zt-.001)], 'preto', 16)]
gi = grupo('ilha', il)
for s, nm in ((-1, 'a'), (1, 'b')):       # vidro da lente e esferas, separados para girar
    x = s*LX; v = torno('lente_'+nm, x, LY, [(.565,zt-.045),(.50,zt-.062),(.34,zt-.082),(.18,zt-.092),(0,zt-.096)], 'lente', 64, ang=180); v.parent = gi
    e = bpy.data.objects.new('esferas_'+nm, None); bpy.context.collection.objects.link(e); e.location = B((x, LY, zt-.03)); e.parent = gi; os_ = []
    for k in range(7): a = 2*math.pi*k/7; os_.append(esfera('e', (.835*math.cos(a), .835*math.sin(a), 0), .105, 'aco'))
    bm = bmesh.new(); N = 84; rr = []     # gaiola ondulada entre as esferas
    for r in (-.035, .035): rr.append([bm.verts.new(B(((.835+r)*math.cos(2*math.pi*i/N), (.835+r)*math.sin(2*math.pi*i/N), -.03-.028*math.cos(7*2*math.pi*i/N)))) for i in range(N)])
    for i in range(N): bm.faces.new((rr[0][i], rr[0][(i+1)%N], rr[1][(i+1)%N], rr[1][i]))
    os_.append(obj('g', bm, 'blindagem', 180))
    por = [(m, [o for o in os_ if o.data.materials[0].name == m]) for m in ('aco', 'blindagem')]
    for m, sel in por:
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in sel]; bpy.context.view_layer.objects.active = sel[0]
        if len(sel) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = f'esf_{nm}_{m}'; o.parent = e

tris = sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons); print('triangulos', tris, 'objetos', len(bpy.data.objects))
os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_yup=True, export_apply=False, export_texcoords=True, export_normals=True, export_materials='EXPORT')
if '--blend' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RAIZ, '3d', 'aparelho.blend'))
print('glb', os.path.getsize(SAIDA)//1024, 'KB')
