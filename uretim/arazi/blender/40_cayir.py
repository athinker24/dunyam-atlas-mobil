# Bozkir ortusu: ot obeklerinden 3 m'lik cayir parcalari yapar, kameradan 1000 m'ye kadar egime yatirarak doser. 30_bitki.py'den sonra.
import bpy, numpy as np, math
q = bpy.app.driver_namespace["ks"]; exec(open(q["K"] + "/Blender/30_bitki.py", encoding="utf-8").read().split("# agac\n")[0].replace("startswith(\"b_\")", "startswith(\"yok_\")"), globals())
for o in [o for o in sc.collection.objects if o.name.startswith("c_")]: bpy.data.objects.remove(o, do_unlink=True)
rg = np.random.default_rng(5)

def oku(ad):
    m = bpy.data.objects[ad].data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); l = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", l)
    s = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("loop_start", s); u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get("uv", u); return v.reshape(-1, 3), l, s, u, m.materials[0]
yesil = [oku("grass_medium_01_%s_LOD2" % k) for k in ("mid_a", "mid_b", "tall_a", "tall_b", "tall_c")]; kuru = [oku("grass_medium_02_" + k) for k in "bcde"]
kc = bpy.data.collections.get("k_cayir") or bpy.data.collections.new("k_cayir")
for o in list(kc.objects): bpy.data.objects.remove(o, do_unlink=True)
for p in range(6):
    V, L_, S, U_, M_ = [], [], [], [], []; nv = nl = 0; oran = (.08, .16, .3, .45, .7, .85)[p]
    for t in range(230):
        y_ = rg.random() < oran; v, l, s, u, _ = (yesil if y_ else kuru)[rg.integers(5 if y_ else 4)]; f = rg.uniform(0, 6.283); b = rg.uniform(.8, 1.7) * (1.15 if y_ else 1.); c, d = math.cos(f), math.sin(f); x, y = np.clip(rg.normal(0, .95, 2), -2.2, 2.2)
        w = v * b; V.append(np.stack([w[:, 0] * c - w[:, 1] * d + x, w[:, 0] * d + w[:, 1] * c + y, w[:, 2] - .015], -1)); L_.append(l + nv); S.append(s + nl); U_.append(u); M_.append(np.full(len(s), 0 if y_ else 1, np.int32)); nv += len(v); nl += len(l)
    m = bpy.data.meshes.new("cayir%d" % p); m.vertices.add(nv); m.vertices.foreach_set("co", np.concatenate(V).astype(np.float32).ravel()); m.loops.add(nl); m.loops.foreach_set("vertex_index", np.concatenate(L_).astype(np.int32)); S = np.concatenate(S).astype(np.int32)
    m.polygons.add(len(S)); m.polygons.foreach_set("loop_start", S); m.update(calc_edges=True); m.materials.append(yesil[0][4]); m.materials.append(kuru[0][4]); m.polygons.foreach_set("material_index", np.concatenate(M_)); m.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(U_)); m.shade_smooth()
    kc.objects.link(bpy.data.objects.new("cayir%d" % p, m))

def dose(ad, A, r0, r1, buyut):      # A: parca araligi m
    n = int(r1 / A); ix, iy = np.meshgrid(np.arange(-n, n), np.arange(-n, n)); x = (ix.ravel() + rg.uniform(0, 1, ix.size)) * A; y = (iy.ravel() + rg.uniform(0, 1, ix.size)) * A
    s = yelpaze(x, y, r0, r1) & alan(x, y); x, y = x[s], y[s]; k_ = .6 * g(x, y, 17, 7) + .5 * g(x, y, 70, 8); rr_, cc_ = rc(x, y)
    s = (rg.random(len(x)) < np.clip(.95 + .2 * k_, .45, 1)) & (bil(DIK, rr_, cc_) < .6) & (mas(x, y, 2) < .1); x, y, k_ = x[s], y[s], k_[s]
    e = 1.; dx = (yuk(x + e, y) - yuk(x - e, y)) / 2; dy = (yuk(x, y + e) - yuk(x, y - e)) / 2; f = rg.uniform(0, 6.283, len(x)); c, d = np.cos(f), np.sin(f)
    s = ek(ad, x, y, buyut * rg.uniform(.85, 1.25, len(x)), np.clip(np.round(2.2 + 1.7 * k_ + rg.normal(0, .9, len(x))), 0, 5).astype(int), kc)
    D = np.stack([np.arctan(-dx * d + dy * c), -np.arctan(dx * c + dy * d), f], -1); bpy.data.objects[ad].data.attributes["don"].data.foreach_set("vector", D[s].astype(np.float32).ravel())
dose("c_cayir", 1.8, 2.6, 900, 1.); dose("c_uzak", 4.2, 900, 3200, 2.4)
