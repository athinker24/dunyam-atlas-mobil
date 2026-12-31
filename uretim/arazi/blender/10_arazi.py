# Kaynak Sirasi: arazi, isik, kamera. Yeni bir sahne acar, var olan sahneye dokunmaz.
# Olcu: 1 birim = 1 m, orijin = kameranin ayak dibi (buyuk koordinatta titreme olmasin). x dogu, y kuzey.
import bpy, numpy as np, os, math
K = os.environ.get("KS_KOK") or os.path.join(os.path.expanduser("~"), "Documents", "Gaea")      # Gaea calisma klasoru
G = K + "/Blender/girdi/"
N = 4096; KM = 50.0; PX = KM * 1000 / N
KX, KY = 18.84, 20.09          # kamera: karenin batisindan ve kuzeyinden km
GOZ = 3.0; AZ = 315.5; EGIM = 0.0; MM = 46.0; GUNES = 222.0
PANO = bool(os.environ.get("KS_PANO"))      # 360 derece: arazi ve bitki her yone, kamera es dikdortgen, gok saydam
if PANO: GOZ = 2.2; AZ = 0.0; KX, KY = [float(v) for v in os.environ.get("KS_YER", "22.66,20.68").split(",")]      # ortasi kuzey

def exr(ad):
    b = open(ad, "rb").read(); bas = len(b) - N * (8 + N * 4)
    return np.frombuffer(b, np.uint8, offset=bas).reshape(N, 8 + N * 4)[:, 8:].copy().view("<f4").astype(np.float32)

def resim(ad, renk=True):
    i = bpy.data.images.load(G + ad, check_existing=True); i.colorspace_settings.name = "sRGB" if renk else "Non-Color"
    return i

def dizi(i):
    a = np.empty(i.size[0] * i.size[1] * i.channels, np.float32); i.pixels.foreach_get(a)
    return a.reshape(i.size[1], i.size[0], i.channels)[::-1]      # satir 0 = kuzey

def bil(A, r, c):
    h, w = A.shape[:2]; r = np.clip(r, 0, h - 1.001); c = np.clip(c, 0, w - 1.001); r0 = r.astype(np.int32); c0 = c.astype(np.int32); f = r - r0; g = c - c0
    return (A[r0, c0] * (1 - f) + A[r0 + 1, c0] * f) * (1 - g) + (A[r0, c0 + 1] * (1 - f) + A[r0 + 1, c0 + 1] * f) * g

def kub(A, r, c):                 # Catmull-Rom: yakinda ucgen yuz gorunmesin
    h, w = A.shape; r = np.clip(r, 1, h - 3); c = np.clip(c, 1, w - 3); r0 = r.astype(np.int32); c0 = c.astype(np.int32); f = r - r0; g = c - c0
    k = lambda t: ((-.5*t+t*t-.5*t**3), (1-2.5*t*t+1.5*t**3), (.5*t+2*t*t-1.5*t**3), (-.5*t*t+.5*t**3))
    kr, kc = k(f), k(g); s = 0
    for i in range(4):
        for j in range(4): s = s + kr[i] * kc[j] * A[r0 + i - 1, c0 + j - 1]
    return s

Z = exr(K + "/Builds/Kaynak/002/Combine_Out.exr") * 2600 + 800
MS = resim("maske.png", False); M = dizi(MS)
gy, gx = np.gradient(Z, PX); DIK = np.hypot(gx, gy)
rg = np.random.default_rng(3)
def yumusak():
    a = np.fft.rfft2(rg.standard_normal((1024, 1024))); fy = np.fft.fftfreq(1024)[:, None]; fx = np.fft.rfftfreq(1024)[None]
    t = np.fft.irfft2(a * np.exp(-2 * (np.pi * 6) ** 2 * (fy ** 2 + fx ** 2))); return (t / t.std()).astype(np.float32)
T = yumusak(); T = np.pad(T, ((0, 1), (0, 1)), mode="wrap")
def g(x, y, dal, k=0):
    s = 32 / dal; return bil(T, (y * s + k * 137.3) % 1024, (x * s + k * 71.9) % 1024)
E0, S0 = KX * 1000, KY * 1000     # sahne (x, y) -> kare (E0 + x, S0 - y)
def rc(x, y): return (S0 - y) / PX - .5, (E0 + x) / PX - .5
def mas(x, y, k): return bil(M[..., k], (S0 - y) / (PX * 2) - .5, (E0 + x) / (PX * 2) - .5)
def yuk(x, y, aralik=0.0):
    r, c = rc(x, y); h = kub(Z, r, c); s = .35 + 3 * np.clip(bil(DIK, r, c), 0, .7); s = s * (1 - np.clip(mas(x, y, 2) * 3, 0, 1))
    for dal, am in ((420, 5.), (150, 1.7), (55, .5), (20, .2), (7, .09), (2.5, .035)):
        h = h + s * am * g(x, y, dal, dal) * np.clip(2 - 4 * aralik / dal, 0, 1)
    return h
CKM = 360.0; ZC = dizi(resim("cevre_yukseklik.png", False))[..., 0] * 6500      # kare disi: atlasin kendi arazisi
BX, BY = (KX - KM / 2) * 1000, (KM / 2 - KY) * 1000      # kameranin kare ortasina gore yeri
ic_yuk = yuk
def yuk(x, y, aralik=0.0):
    x = np.asarray(x, float); y = np.asarray(y, float); ic = (E0 + x > 60) & (E0 + x < 49940) & (S0 - y > 60) & (S0 - y < 49940); h = np.empty(x.shape); s = CKM * 1000 / ZC.shape[0]
    A = np.broadcast_to(aralik, x.shape)
    if ic.any(): h[ic] = ic_yuk(x[ic], y[ic], A[ic])
    d = ~ic
    if d.any():
        u, v = x[d], y[d]; h[d] = kub(ZC, (CKM * 500 - v - BY) / s - .5, (u + BX + CKM * 500) / s - .5)
        eg = np.clip((h[d] - 1300) / 1500, 0, 1)
        for dal, am in ((3000, 95.), (1300, 45.), (550, 17.)): h[d] += eg * am * (np.abs(g(u, v, dal, dal)) * -1 + .8) * np.clip(2 - 4 * A[d] / dal, 0, 1)      # dagda sirt puruzu, VARSAYIM
    return h
H0 = float(yuk(np.array([0.]), np.array([0.]))[0])

sc = bpy.data.scenes.get("Kaynak Sirasi") or bpy.data.scenes.new("Kaynak Sirasi"); 
if bpy.context.window: bpy.context.window.scene = sc
for o in list(sc.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
a = math.radians(AZ); FOV = 2 * math.pi if PANO else 2 * math.atan(18 / MM)

# arazi: kameradan acilan yelpaze, yakin sik uzak seyrek
na = 1700; nr = 0; th = np.linspace(-FOV / 2 - math.radians(24), FOV / 2 + math.radians(24), na); rr = np.r_[np.geomspace(1.2, 4000, 1500)[:-1], np.arange(4000, 9000, 22.), np.arange(9000, 26000, 14.), np.arange(26000, 46000, 60.)]; rr = np.r_[np.geomspace(.6, 4000, 1150)[:-1], np.arange(4000, 9000, 35.), np.arange(9000, 26000, 24.), np.geomspace(26000, 170000, 220)] if PANO else rr; nr = len(rr)      # daglar Gaea cozunurlugunde (12 m)
if PANO: na = 4600; th = np.linspace(-math.pi, math.pi, na)
R, TH = np.meshgrid(rr, a + th, indexing="ij"); X = (R * np.sin(TH)).astype(np.float64); Y = (R * np.cos(TH)).astype(np.float64)
ic = (np.abs(X + BX) < CKM * 498) & (np.abs(Y + BY) < CKM * 498)
H = yuk(X, Y, np.maximum(np.gradient(rr)[:, None], R * (th[1] - th[0]))) - H0 - R * R / 12742000
# gorunurluk: her yonde kameradan bakinca o uzakliga kadarki en yuksek aci; arkasinda kalan yuz, agac ve ot kurulmaz (bellek)
UFUK = np.maximum.accumulate(((H - GOZ) / R).astype(np.float32), axis=0); TH0 = float(th[0]); TD = float(th[1] - th[0])
def gorunur(x, y, ust):      # ust: nesnenin tepesi, sahne z'si
    r = np.hypot(x, y); t = (np.arctan2(x, y) - a - TH0 + 1e-9) % (2 * math.pi) + TH0; j = np.clip(np.round((t - TH0) / TD).astype(int), 0, na - 1); i = np.clip(np.searchsorted(rr, r * .985) - 1, 0, nr - 1); return (r < 160) | ((ust - GOZ) / r > UFUK[i, j] - .0004)
gor = ((H + 6 - GOZ) / R >= UFUK - .0002) | (R < 300)
V = np.stack([X, Y, H], -1).reshape(-1, 3).astype(np.float32)
i = np.arange(na * nr).reshape(nr, na); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1); q = q[(ic[:-1, :-1] & ic[:-1, 1:] & ic[1:, 1:] & ic[1:, :-1]) & (gor[:-1, :-1] | gor[1:, 1:] | gor[1:, :-1] | gor[:-1, 1:])]
q = q.reshape(-1, 4)[:, ::-1]
me = bpy.data.meshes.new("arazi"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
uv = me.uv_layers.new(name="UVMap"); U = np.stack([(E0 + X) / 50000, 1 - (S0 - Y) / 50000], -1).reshape(-1, 2)[q.ravel()]; uv.data.foreach_set("uv", U.astype(np.float32).ravel())
ar = bpy.data.objects.new("arazi", me); sc.collection.objects.link(ar)

cam = bpy.data.objects.new("kamera", bpy.data.cameras.new("kamera")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, 0, GOZ); cam.rotation_euler = (math.pi / 2 + EGIM, 0, -a); cam.data.lens = MM; cam.data.clip_start = .1; cam.data.clip_end = 400000
if PANO: cam.data.type = "PANO"; cam.data.panorama_type = "EQUIRECTANGULAR"; cam.rotation_euler = (math.pi / 2, 0, -a)

# gok: gercek fotograf (Poly Haven, CC0); gunesi istenen yone cevrilir
gk = resim("polyhaven/gok.hdr"); gk.colorspace_settings.name = "Linear Rec.709"; P = dizi(gk)[..., :3]; L = P.sum(-1); hh, ww = L.shape
sy, sx = np.unravel_index(L[:hh // 2].argmax(), (hh // 2, ww)); sel = 90 - (sy + .5) / hh * 180; tt = ((sx + .5) / ww - .5) * 2 * math.pi
don = math.atan2(math.sin(tt), -math.cos(tt)) - math.radians(90 - GUNES)
w = bpy.data.worlds.get("gok") or bpy.data.worlds.new("gok"); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
n = nt.nodes.new; tc = n("ShaderNodeTexCoord"); mp = n("ShaderNodeMapping"); en = n("ShaderNodeTexEnvironment"); bg = n("ShaderNodeBackground"); ou = n("ShaderNodeOutputWorld")
mp.inputs["Rotation"].default_value[2] = don; en.image = gk; nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], en.inputs[0]); nt.links.new(en.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ou.inputs[0])
bant = P[int(hh * .465):int(hh * .495)].reshape(-1, 3); pus = np.median(bant, 0); print("gunes yuksekligi %.0f, ufuk rengi" % sel, pus.round(3), "zemin", round(H0))
sc["pus"] = [float(v) for v in pus]; sc["gunes_y"] = float(sel)

# pus: uzaklikla ufuk rengine karisir (gurultusuz)
gr = bpy.data.node_groups.get("pus")
if gr: gr.nodes.clear()
else: gr = bpy.data.node_groups.new("pus", "ShaderNodeTree"); gr.interface.new_socket("Yuzey", in_out="INPUT", socket_type="NodeSocketShader"); gr.interface.new_socket("Yuzey", in_out="OUTPUT", socket_type="NodeSocketShader")
n = gr.nodes.new; gi = n("NodeGroupInput"); go = n("NodeGroupOutput"); cd = n("ShaderNodeCameraData"); lp = n("ShaderNodeLightPath"); m1 = n("ShaderNodeMath"); m1.operation = "DIVIDE"; m1.inputs[1].default_value = -95000
m2 = n("ShaderNodeMath"); m2.operation = "EXPONENT"; m3 = n("ShaderNodeMath"); m3.operation = "SUBTRACT"; m3.inputs[0].default_value = 1; m4 = n("ShaderNodeMath"); m4.operation = "MULTIPLY"
em = n("ShaderNodeEmission"); em.inputs[0].default_value = (*[float(v) for v in pus], 1); mx = n("ShaderNodeMixShader"); k = gr.links.new
k(cd.outputs["View Distance"], m1.inputs[0]); k(m1.outputs[0], m2.inputs[0]); k(m2.outputs[0], m3.inputs[1]); k(m3.outputs[0], m4.inputs[0]); k(lp.outputs["Is Camera Ray"], m4.inputs[1]); k(m4.outputs[0], mx.inputs[0]); k(gi.outputs[0], mx.inputs[1]); k(em.outputs[0], mx.inputs[2]); k(mx.outputs[0], go.inputs[0])

# zemin malzemesi
ma = bpy.data.materials.get("zemin")
if ma: bpy.data.materials.remove(ma)
ma = bpy.data.materials.new("zemin"); ma.use_nodes = True; nt = ma.node_tree; nt.nodes.clear(); n = nt.nodes.new; k = nt.links.new
def nd(t, **kw):
    x = n(t)
    for a_, b_ in kw.items(): setattr(x, a_, b_)
    return x
def mat(op, a_, b_=None, sinir=False):
    x = nd("ShaderNodeMath", operation=op, use_clamp=sinir)
    for i_, v_ in enumerate((a_, b_)):
        if v_ is None: continue
        if isinstance(v_, (int, float)): x.inputs[i_].default_value = v_
        else: k(v_, x.inputs[i_])
    return x.outputs[0]
def kar(f, a_, b_, tur="MIX"):
    x = nd("ShaderNodeMix", data_type="RGBA", blend_type=tur); s_ = [q_ for q_ in x.inputs if q_.enabled]
    for q_, v_ in zip(s_, (f, a_, b_)):
        if isinstance(v_, tuple): q_.default_value = (*v_, 1)
        elif isinstance(v_, (int, float)): q_.default_value = v_
        else: k(v_, q_)
    return [q_ for q_ in x.outputs if q_.enabled][0]
geo = nd("ShaderNodeNewGeometry"); cd = nd("ShaderNodeCameraData"); uz = cd.outputs["View Distance"]
rk = nd("ShaderNodeTexImage", image=resim("renk.jpg")); rk.interpolation = "Cubic"; mk = nd("ShaderNodeTexImage", image=MS); mk.interpolation = "Cubic"; sp = nd("ShaderNodeSeparateColor"); k(mk.outputs[0], sp.inputs[0]); mk.extension = "CLIP"
def doku(olcek, ayr=5.):
    x = nd("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 1 / olcek; x.inputs["Detail"].default_value = ayr; k(geo.outputs["Position"], x.inputs["Vector"]); return x.outputs[0]
yakin = mat("SUBTRACT", 1, mat("DIVIDE", uz, 500), True)
mp = nd("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 5.5,) * 3; k(geo.outputs["Position"], mp.inputs[0])
y1 = "polyhaven/aerial_grass_rock/textures/aerial_grass_rock_"
def yt(ad, renk):
    x = nd("ShaderNodeTexImage", image=resim(y1 + ad, renk)); k(mp.outputs[0], x.inputs[0]); return x.outputs[0]
px_ = nd("ShaderNodeSeparateXYZ"); k(geo.outputs["Position"], px_.inputs[0]); cu = nd("ShaderNodeCombineXYZ")
for i_, o_ in enumerate((BX, BY)): k(mat("ADD", mat("DIVIDE", mat("ADD", px_.outputs[i_], o_), CKM * 1000), .5), cu.inputs[i_])
ck = nd("ShaderNodeTexImage", image=resim("cevre_renk.jpg")); ck.interpolation = "Cubic"; k(cu.outputs[0], ck.inputs[0])
kenar = [mat("MULTIPLY", mat("SUBTRACT", KM * 500, mat("ABSOLUTE", mat("ADD", px_.outputs[i_], o_))), 1 / 1500, True) for i_, o_ in enumerate((BX, BY))]; icde = mat("MINIMUM", *kenar)      # karenin son 1,5 km'sinde cevreye gecer
rk = rk.outputs[0]; rk = kar(icde, ck.outputs[0], rk); c = rk
kb = nd("ShaderNodeSeparateColor"); k(rk, kb.inputs[0]); c = kar(mat("SUBTRACT", 1, mat("MULTIPLY", mat("SUBTRACT", kb.outputs[2], .42), 8), True), c, kar(1., c, (.46, .43, .50), "MULTIPLY")); c = kar(mat("MULTIPLY", yakin, .28), c, kar(1., yt("diff_2k.jpg", True), (1.7, 1.55, 1.7), "MULTIPLY"))
dl = mat("ADD", mat("MULTIPLY", doku(180.), .55), .72); cc = nd("ShaderNodeCombineColor"); [k(dl, cc.inputs[i_]) for i_ in range(3)]; c = kar(1., c, cc.outputs[0], "MULTIPLY")
nz = nd("ShaderNodeSeparateXYZ"); k(geo.outputs["Normal"], nz.inputs[0])
kaya = mat("MULTIPLY", mat("SUBTRACT", mat("ADD", .84, mat("MULTIPLY", mat("SUBTRACT", doku(70.), .5), .22)), nz.outputs[2]), 9, True)
kr = nd("ShaderNodeSeparateColor"); k(rk, kr.inputs[0]); kaya = mat("MULTIPLY", kaya, mat("LESS_THAN", kr.outputs[2], .55))
c = kar(kaya, c, kar(mat("MULTIPLY", mat("SUBTRACT", doku(140., 4.), .32), 2.8, True), (.085, .075, .065), (.34, .31, .275)))
su = mat("MULTIPLY", mat("SUBTRACT", sp.outputs[2], .45), 6, True); c = kar(su, c, (.02, .045, .05))
bs = nd("ShaderNodeBsdfPrincipled"); k(c, bs.inputs["Base Color"]); k(mat("SUBTRACT", .92, mat("MULTIPLY", su, .86)), bs.inputs["Roughness"]); bs.inputs["Specular IOR Level"].default_value = .25
bp = nd("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = 1.; k(mat("ADD", mat("ADD", mat("MULTIPLY", doku(16., 6.), 1.6), mat("MULTIPLY", mat("MULTIPLY", doku(120., 3.5), 34), kaya)), mat("MULTIPLY", yt("disp_2k.png", False), mat("MULTIPLY", yakin, .12))), bp.inputs["Height"]); k(bp.outputs[0], bs.inputs["Normal"])
pg = nd("ShaderNodeGroup", node_tree=gr); k(bs.outputs[0], pg.inputs[0]); mo = nd("ShaderNodeOutputMaterial"); k(pg.outputs[0], mo.inputs[0]); me.materials.append(ma)

# gunes lambasi: gokyuzu fotografinda gunes kirpik, golge verecek kadar guclu degil
gu = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", "SUN")); sc.collection.objects.link(gu); gu.data.energy = 6.5; gu.data.angle = math.radians(.53); gu.data.color = (1., .90, .76)
gy_ = math.radians(sel if PANO else min(sel, 27)); gz_ = math.radians(90 - GUNES); from mathutils import Vector
gu.rotation_euler = Vector((math.cos(gz_) * math.cos(gy_), math.sin(gz_) * math.cos(gy_), math.sin(gy_))).to_track_quat("Z", "Y").to_euler()
bpy.app.driver_namespace["ks"] = globals()

# cizim
ekran = not os.environ.get("KS_CPU")
if ekran:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"
    for d in pr.devices: d.use = d.type == "OPTIX"
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "GPU" if ekran else "CPU"; cy.samples = 256; cy.use_adaptive_sampling = True; cy.use_denoising = True; cy.max_bounces = 6; sc.render.film_transparent = PANO; cy.sample_clamp_indirect = 4
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2400, 1200, 100; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -.05
print("arazi", len(V), "nokta", len(q), "yuz")
for ad_ in ("X", "Y", "H", "V", "U", "q", "i", "R", "TH", "ic", "gor", "P", "L"): globals().pop(ad_, None)
