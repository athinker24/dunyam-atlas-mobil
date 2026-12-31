# Agac, cali ve ot: yerleri atlasin orman haritasindan, agaclar 25_agac.py ile uretilir, ot ve cali Poly Haven (CC0). Once 10, 20 ve 25 calismis olmali.
import bpy, numpy as np, math
q = bpy.app.driver_namespace["ks"]; yuk, mas, rc, bil, g = q["yuk"], q["mas"], q["rc"], q["bil"], q["g"]; H0, DIK, Z, E0, S0, a, FOV = (q[k] for k in ("H0", "DIK", "Z", "E0", "S0", "a", "FOV"))
sc = bpy.data.scenes["Kaynak Sirasi"]; rg = np.random.default_rng(11)
for o in [o for o in sc.collection.objects if o.name.startswith("b_")]: bpy.data.objects.remove(o, do_unlink=True)

def kol(ad, isimler):
    c = bpy.data.collections.get(ad) or bpy.data.collections.new(ad)
    for o in list(c.objects): c.objects.unlink(o)
    for i in isimler: c.objects.link(bpy.data.objects[i])
    return c, len(isimler)

# malzemelere pus ve renk ayari
def ayarla(ad, carp):
    for m in {s for o in bpy.data.collections["m_" + ad].objects for s in o.data.materials if s and s.use_nodes}:
        nt = m.node_tree
        es = nt.nodes.get("ks_pus")
        if es and not (es.inputs and es.inputs[0].links): nt.nodes.remove(es); es = None
        if es: x = nt.nodes.get("ks_carp")
        else:
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); l = out.inputs[0].links[0].from_socket
            p = nt.nodes.new("ShaderNodeGroup"); p.name = "ks_pus"; p.node_tree = bpy.data.node_groups["pus"]; nt.links.new(l, p.inputs[0]); nt.links.new(p.outputs[0], out.inputs[0]); x = None
            for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                i = b.inputs["Base Color"]
                if i.links:
                    x = nt.nodes.new("ShaderNodeMix"); x.name = "ks_carp"; x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; s = [k for k in x.inputs if k.enabled]; s[0].default_value = 1; nt.links.new(i.links[0].from_socket, s[1]); nt.links.new([k for k in x.outputs if k.enabled][0], i)
        nt.nodes["ks_pus"].node_tree = bpy.data.node_groups["pus"]
        if x and ("trunk" not in m.name): [k for k in x.inputs if k.enabled][2].default_value = (*carp, 1)
        elif x: [k for k in x.inputs if k.enabled][2].default_value = (1, 1, 1, 1)
ayarla("searsia_burchellii", (2.6, 2.5, 1.7))
exec(open(q["K"] + "/Blender/05_malzeme.py", encoding="utf-8").read(), globals())
P1 = q["G"] + "polyhaven/%s/textures/%s_"
def otlar():
    for ad, A_, B_ in (("grass_medium_01", (.17, .22, .06), (.40, .36, .12)), ("grass_medium_02", (.40, .29, .12), (.62, .49, .25))):
        m = yaprak_malz("ks_" + ad, P1 % (ad, ad) + "diff_2k.jpg", P1 % (ad, ad) + "alpha_2k.png", A_, B_, gecir=.35, yukari=.62, dalga=38.)
        for o in bpy.data.collections["m_" + ad].objects:
            for i_, s in enumerate(o.data.materials):
                if s and s.name.startswith((ad, "ks_")) and "sphere" not in s.name: o.data.materials[i_] = m
otlar()

def ek(ad, x, y, boy, tur, koleksiyon, egik=0., ust=1.):      # ust: 1 olcekte yukseklik (m); gorunmeyenler atilir, gorunenlerin sirasi doner
    z = yuk(x, y, np.hypot(x, y) * .006) - H0 - (x * x + y * y) / 12742000; gr_ = q["gorunur"](x, y, z + boy * ust); x, y, z, boy, tur = (v[gr_] for v in (x, y, z, boy, tur))
    me = bpy.data.meshes.new(ad); me.vertices.add(len(x)); me.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
    for n_, t, v in (("boy", "FLOAT", boy.astype(np.float32)), ("tur", "INT", tur.astype(np.int32))): me.attributes.new(n_, t, "POINT").data.foreach_set("value", v)
    r = np.stack([rg.normal(0, egik, len(x)), rg.normal(0, egik, len(x)), rg.uniform(0, 6.283, len(x))], -1); me.attributes.new("don", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", r.astype(np.float32).ravel())
    ob = bpy.data.objects.new(ad, me); sc.collection.objects.link(ob); eski = bpy.data.node_groups.get("gn_" + ad)
    if eski: bpy.data.node_groups.remove(eski)
    gr = bpy.data.node_groups.new("gn_" + ad, "GeometryNodeTree"); gr.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); gr.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = gr.nodes.new; k = gr.links.new; gi, go, mp, ip, ci = n("NodeGroupInput"), n("NodeGroupOutput"), n("GeometryNodeMeshToPoints"), n("GeometryNodeInstanceOnPoints"), n("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = koleksiyon; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    def oz(ad_, tip):
        x_ = n("GeometryNodeInputNamedAttribute"); x_.data_type = tip; x_.inputs["Name"].default_value = ad_; return next(s for s in x_.outputs if s.enabled and s.name == "Attribute")
    er = n("FunctionNodeEulerToRotation"); k(oz("don", "FLOAT_VECTOR"), er.inputs[0]); k(gi.outputs[0], mp.inputs[0]); k(mp.outputs[0], ip.inputs["Points"]); k(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True
    k(oz("tur", "INT"), ip.inputs["Instance Index"]); k(er.outputs[0], ip.inputs["Rotation"]); k(oz("boy", "FLOAT"), ip.inputs["Scale"]); k(ip.outputs[0], go.inputs[0]); m = ob.modifiers.new("gn", "NODES"); m.node_group = gr; print(ad, len(x), "/", len(gr_)); return gr_

def alan(x, y): return (E0 + x > 60) & (E0 + x < 49900) & (S0 - y > 60) & (S0 - y < 49900)
def yelpaze(x, y, r0, r1, pay=.12):
    r = np.hypot(x, y); t = (np.arctan2(x, y) - a + math.pi) % (2 * math.pi) - math.pi; return (r > r0) & (r < r1) & (np.abs(t) < FOV / 2 + pay)

# agac
C, U = 9.0, 14000; n = int(U / C); ix, iy = np.meshgrid(np.arange(-n, n), np.arange(-n, n)); x = (ix.ravel() + rg.uniform(.05, .95, ix.size)) * C; y = (iy.ravel() + rg.uniform(.05, .95, ix.size)) * C
s = yelpaze(x, y, 75, U) & alan(x, y); x, y = x[s], y[s]; r, c = rc(x, y); K = mas(x, y, 0); nm = mas(x, y, 1); kot = bil(Z, r, c); eg = bil(DIK, r, c); sinir = np.clip((2250 - kot) / 200, 0, 1)
p = np.clip((K - .22) * 1.5, 0, .93) + np.clip(g(x, y, 420, 3) - 1.2, 0, 1) * (.05 + .25 * nm) * sinir + .0012 * sinir; p *= (mas(x, y, 2) < .1) & (eg < .95)
s = rg.random(len(x)) < p; x, y, K = x[s], y[s], K[s]
kl = bpy.data.collections["k_yagac"]; nk = len(kl.objects); kt = kot[s]; b = rg.normal(.92, .13, len(x)).clip(.55, 1.25) * (.7 + .3 * np.clip(K * 1.6, 0, 1)) * (1 - .35 * np.clip((kt - 1850) / 400, 0, 1)); ek("b_agac", x, y, b, rg.integers(0, nk, len(x)), kl, .035, 17.)
# cali
m = int(60000 * max(1, FOV / .75)); rr = np.sqrt(rg.uniform(130 ** 2, 1500 ** 2, m)); th = a + rg.uniform(-1, 1, m) * (FOV / 2 + .1); x, y = rr * np.sin(th), rr * np.cos(th); s = alan(x, y); x, y = x[s], y[s]; k_ = g(x, y, 90, 5); p = np.clip(k_ - .9, 0, 1) * .16 + .012 + .06 * mas(x, y, 0); p = p * np.clip(np.hypot(x, y) / 60, .15, 1); s = rg.random(len(x)) < p; x, y = x[s], y[s]
kl, nk = kol("k_cali", ["searsia_burchellii_small_LOD2", "searsia_burchellii_medium_LOD2", "searsia_burchellii_large_LOD2"]); ek("b_cali", x, y, rg.uniform(.35, .85, len(x)), rg.integers(0, nk, len(x)), kl, .05, 3.)
# ot: yakinda sik, uzaklastikca seyrek ama iri
def ot(r0, r1, yog, us, sayi):
    w = np.geomspace(r0, r1, 400); f = w * yog * (r0 / w) ** us; cdf = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(w))]); toplam = cdf[-1] * 2 * (FOV / 2 + .08); m = int(min(sayi, toplam)); r = np.interp(rg.random(m) * cdf[-1], cdf, w); t = a + rg.uniform(-1, 1, m) * (FOV / 2 + .08); return r * np.sin(t), r * np.cos(t), r
x1, y1, r1 = ot(.7 if FOV > 6 else 1.6, 22, 26, 0., 60000); x2, y2, r2 = ot(22, 420, 26, 1.55, 160000 if FOV < 6 else 400000); x, y, r = np.r_[x1, x2], np.r_[y1, y2], np.r_[r1, r2]
k_ = .6 * g(x, y, 14, 7) + .5 * g(x, y, 60, 8); s = rg.random(len(x)) < np.clip(.72 + .3 * k_, .12, 1); x, y, r, k_ = x[s], y[s], r[s], k_[s]
ad = ["grass_medium_01_%s_LOD1" % v for v in ("mid_a", "mid_b", "tall_a", "tall_b", "tall_c")] + ["grass_medium_02_%s" % v for v in "bcde"]; kl, nk = kol("k_ot", sorted(ad)); yes = rg.random(len(x)) < np.clip(.33 + .2 * k_, .05, .8)
t = np.where(yes, rg.integers(0, 5, len(x)), rg.integers(5, 9, len(x))); b = rg.uniform(.9, 1.7, len(x)) * (1 + .15 * k_).clip(.6, 1.4) * np.clip(r / 22, 1, 6) ** .55; ek("b_ot", x, y, b, t, kl, .1)
