# Orman agaci uretir (yaprak doken, genis tacli): dallar "uzay kolonilestirme" ile buyur (Runions vd. 2007), yaprak obekleri
# Poly Haven island_tree_01'in ince dallarindan (CC0). Dort bicim, "k_yagac" koleksiyonuna. Sahneye dogrudan bagli degildir.
import numpy as np, math

def iskelet(seed, boy=14., tac_r=4.6, tac_alt=.24, D=.34, di=3.2, dk=.75, say=1500):
    r = np.random.default_rng(seed); zt = boy * tac_alt; hz = (boy - zt) / 2; zc = zt + hz
    p = r.normal(size=(say * 3, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= (r.random(len(p)) ** .28)[:, None]
    lob = r.normal(size=(6, 3)); lob /= np.linalg.norm(lob, axis=1)[:, None]; u = p / np.linalg.norm(p, axis=1)[:, None]; f = .62 + .5 * np.clip((np.maximum(u @ lob.T, 0) ** 5).max(1), 0, 1)
    A = p * f[:, None] * [tac_r, tac_r, hz]; A[:, :2] *= (1 - .22 * (A[:, 2:3] / hz)); A[:, 2] += zc; A = A[A[:, 2] > zt * .9][:say]
    P = [np.zeros(3)]; U = [-1]; e = r.normal(0, .035, 2); y = np.array([0, 0, 1.])
    while P[-1][2] < zt + hz * .55:
        y = y + np.r_[r.normal(0, .05, 2) + e * .2, .1]; y /= np.linalg.norm(y); P.append(P[-1] + y * D); U.append(len(P) - 2)
    P = np.array(P); U = list(U); d = np.full(len(A), 1e9); en = np.zeros(len(A), int)
    def yakinla(k0):
        nonlocal d, en
        k = np.linalg.norm(A[:, None] - P[None, k0:], axis=2); j = k.argmin(1); m = k[np.arange(len(A)), j]; s = m < d; d = np.where(s, m, d); en = np.where(s, j + k0, en)
    P_min = zt * .8; yakinla(0)
    for _ in range(90):
        s = d < di
        if len(A) < 12 or not s.any(): break
        v = A[s] - P[en[s]]; v /= np.linalg.norm(v, axis=1)[:, None] + 1e-9; T = np.zeros_like(P); np.add.at(T, en[s], v); b = np.unique(en[s]); b = b[P[b, 2] > P_min]
        if not len(b): break
        y = T[b] / (np.linalg.norm(T[b], axis=1)[:, None] + 1e-9) + r.normal(0, .16, (len(b), 3)) + [0, 0, .06]; y /= np.linalg.norm(y, axis=1)[:, None]; k0 = len(P); P = np.r_[P, P[b] + y * D]; U += list(b)
        yakinla(k0); s = d > dk; A, d, en = A[s], d[s], en[s]
    U = np.array(U); n = len(P); alan = np.zeros(n); cocuk = np.bincount(U[1:], minlength=n)
    for i in range(n - 1, 0, -1):
        if cocuk[i] == 0: alan[i] = .011 ** 2.35
        alan[U[i]] += alan[i]
    R = np.maximum(alan, 1e-9) ** (1 / 2.35); R *= .26 / R[0]; R = np.maximum(R, .009); R[P[:, 2] < 1.2] *= (1 + .55 * (1 - P[P[:, 2] < 1.2, 2] / 1.2) ** 2)
    return P, U, R, r

def govde(P, U, R, K=7):
    n = len(P); ana = np.full(n, -1)
    for i in range(1, n):
        u = U[i]
        if ana[u] < 0 or R[i] > R[ana[u]]: ana[u] = i
    y = np.zeros((n, 3)); y[1:] = P[1:] - P[U[1:]]; y[0] = [0, 0, 1]; y /= np.linalg.norm(y, axis=1)[:, None]; a = np.cross(y, [1, .13, .07]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(y, a); t = np.arange(K) * 2 * np.pi / K
    H = lambda i, r: P[i][:, None] + (a[i][:, None] * np.cos(t)[None, :, None] + b[i][:, None] * np.sin(t)[None, :, None]) * r[:, None, None]
    V = [H(np.arange(n), R)]; i = np.arange(1, n); yan = i[ana[U[i]] != i]; taban = U.copy(); W = P[U[yan]][:, None] + (V[0][yan] - P[yan][:, None]) * 1.15; V.append(W); taban[yan] = n + np.arange(len(yan))
    k = np.arange(K); k2 = (k + 1) % K; Q = np.stack([taban[i][:, None] * K + k, taban[i][:, None] * K + k2, i[:, None] * K + k2, i[:, None] * K + k], -1).reshape(-1, 4); return np.concatenate(V).reshape(-1, 3), Q

def yapraklar(P, U, R, r, tur, olcek=3.7, en_cok=2500):
    # her ince dal ucuna obek: konum, 3x3 donme*olcek, tur
    uc = np.zeros(len(P)); say = np.bincount(U[1:], minlength=len(P))
    for j in range(len(P) - 1, 0, -1): uc[j] += say[j] == 0; uc[U[j]] += uc[j]      # dalin tasidigi uc sayisi
    a = (P[:, 2] > 1.5) * np.where(uc <= 1, 1., np.where(uc <= 5, .55, 0.)); i = r.choice(len(P), en_cok, p=a / a.sum()); m = len(i); dis = P[i] - [0, 0, P[:, 2].mean()]; dis /= np.linalg.norm(dis, axis=1)[:, None]
    z = dis * .7 + r.normal(0, .45, (m, 3)) + [0, 0, .55]; z /= np.linalg.norm(z, axis=1)[:, None]; x = np.cross(z, r.normal(size=(m, 3))); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(z, x)
    return P[i] + r.normal(0, .2, (m, 3)), np.stack([x, y, z], -1) * (olcek * r.uniform(.75, 1.25, m))[:, None, None], r.integers(0, tur, m)

import bpy
q = bpy.app.driver_namespace["ks"]; exec(open(q["K"] + "/Blender/05_malzeme.py", encoding="utf-8").read(), globals())
yol = q["G"] + "polyhaven/island_tree_01/textures/island_tree_01_leaves_"
myap = yaprak_malz("ks_yaprak", yol + "diff_1k.png", yol + "alpha_1k.png", (.085, .150, .034), (.235, .260, .060), gecir=.42, yukari=.38, dalga=110.)
kb = bpy.data.materials.get("ks_kabuk") or bpy.data.materials.new("ks_kabuk"); kb.use_nodes = True; nt = kb.node_tree; nt.nodes.clear(); n = nt.nodes.new; k = nt.links.new
tc = n("ShaderNodeTexCoord"); mp = n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (9, 9, 1.6); no = n("ShaderNodeTexNoise"); no.inputs["Detail"].default_value = 6; no.inputs["Scale"].default_value = 1.; cr = n("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .68; cr.color_ramp.elements[0].color = (.028, .022, .017, 1); cr.color_ramp.elements[1].color = (.17, .145, .115, 1)
bp = n("ShaderNodeBump"); bp.inputs["Distance"].default_value = .03; bs = n("ShaderNodeBsdfDiffuse"); pg = n("ShaderNodeGroup"); pg.node_tree = bpy.data.node_groups["pus"]; o = n("ShaderNodeOutputMaterial")
k(tc.outputs["Object"], mp.inputs[0]); k(mp.outputs[0], no.inputs["Vector"]); k(no.outputs[0], cr.inputs[0]); k(cr.outputs[0], bs.inputs["Color"]); k(no.outputs[0], bp.inputs["Height"]); k(bp.outputs[0], bs.inputs["Normal"]); k(bs.outputs[0], pg.inputs[0]); k(pg.outputs[0], o.inputs[0])

def oku_obek(ad):
    m = bpy.data.objects[ad].data; f = lambda s, a, t, c=1: (lambda z: (s.foreach_get(a, z), z)[1])(np.empty(len(s) * c, t)); yer = 0 if "leaves" in m.materials[0].name else 1
    return f(m.vertices, "co", np.float32, 3).reshape(-1, 3), f(m.loops, "vertex_index", np.int32), f(m.polygons, "loop_start", np.int32), f(m.uv_layers.active.data, "uv", np.float32, 2), (f(m.polygons, "material_index", np.int32) == yer).astype(np.int32)
OB = [oku_obek("island_tree_01_leaves_%s_LOD1" % s) for s in "ab"]
kc = bpy.data.collections.get("k_yagac") or bpy.data.collections.new("k_yagac")
for o in list(kc.objects): bpy.data.objects.remove(o, do_unlink=True)
for t, (s, b, tr) in enumerate(((1, 15, 5.2), (2, 13, 4.8), (3, 16.5, 4.9), (4, 11.5, 4.5), (6, 14, 5.4))):
    P, U, R, r = iskelet(s, b, tr); V0, Q = govde(P, U, R); L, M, T = yapraklar(P, U, R, r, len(OB)); V, I, S, UV, MI = [V0], [Q.ravel()], [np.arange(0, Q.size, 4)], [np.zeros(Q.size * 2, np.float32)], [np.zeros(len(Q), np.int32)]; nv, nl = len(V0), Q.size
    for j, (v, l, ps, u, mi) in enumerate(OB):
        s_ = T == j; c = int(s_.sum()); V.append((np.einsum("nij,vj->nvi", M[s_], v) + L[s_][:, None]).reshape(-1, 3)); I.append((l[None] + nv + np.arange(c)[:, None] * len(v)).ravel()); S.append((ps[None] + nl + np.arange(c)[:, None] * len(l)).ravel()); UV.append(np.tile(u, c)); MI.append(np.tile(mi, c)); nv += c * len(v); nl += c * len(l)
    m = bpy.data.meshes.new("yagac%d" % t); m.vertices.add(nv); m.vertices.foreach_set("co", np.concatenate(V).astype(np.float32).ravel()); m.loops.add(nl); m.loops.foreach_set("vertex_index", np.concatenate(I).astype(np.int32)); S = np.concatenate(S).astype(np.int32); m.polygons.add(len(S)); m.polygons.foreach_set("loop_start", S); m.update(calc_edges=True)
    m.materials.append(kb); m.materials.append(myap); m.polygons.foreach_set("material_index", np.concatenate(MI)); m.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(UV)); m.shade_smooth(); kc.objects.link(bpy.data.objects.new("yagac%d" % t, m)); print("agac", t, len(L), "obek", len(S), "yuz")
