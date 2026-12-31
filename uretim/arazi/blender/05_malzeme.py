# Yaprak ve ot malzemesi: isigi geciren yuzey, orneklere gore degisen renk, uzakta kararmayi onlemek icin yukari kirilmis normal, pus.
import bpy, numpy as np
def yaprak_malz(ad, diff, alfa, A, B, gecir=.35, yukari=.5, dalga=60.):
    m = bpy.data.materials.get(ad) or bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new; k = nt.links.new
    d = bpy.data.images.load(diff, check_existing=True); al = bpy.data.images.load(alfa, check_existing=True); al.colorspace_settings.name = "Non-Color"
    px = np.empty(d.size[0] * d.size[1] * d.channels, np.float32); d.pixels.foreach_get(px); px = px.reshape(-1, d.channels)[:, :3]; pa = np.empty(al.size[0] * al.size[1] * al.channels, np.float32); al.pixels.foreach_get(pa); pa = pa.reshape(-1, al.channels)[:, 0]
    ort = float((px[pa > .5] if len(pa) == len(px) else px).mean()); ort = ort if d.is_float else ((ort + .055) / 1.055) ** 2.4
    def mt(op, a, b=None, c=False):
        x = n("ShaderNodeMath"); x.operation = op; x.use_clamp = c
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: k(v, x.inputs[i])
        return x.outputs[0]
    def mix(f, a, b, tur="MIX"):
        x = n("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = tur; s = [q for q in x.inputs if q.enabled]
        for q, v in zip(s, (f, a, b)):
            if isinstance(v, tuple): q.default_value = (*v, 1)
            elif isinstance(v, (int, float)): q.default_value = v
            else: k(v, q)
        return [q for q in x.outputs if q.enabled][0]
    ti = n("ShaderNodeTexImage"); ti.image = d; ta = n("ShaderNodeTexImage"); ta.image = al; bw = n("ShaderNodeRGBToBW"); k(ti.outputs[0], bw.inputs[0]); par = mt("ADD", mt("MULTIPLY", mt("DIVIDE", bw.outputs[0], ort), .6), .4)
    oi = n("ShaderNodeObjectInfo"); ge = n("ShaderNodeNewGeometry"); no = n("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1 / dalga; no.inputs["Detail"].default_value = 3; k(oi.outputs["Location"], no.inputs["Vector"])
    t = mt("ADD", mt("MULTIPLY", oi.outputs["Random"], .55), mt("MULTIPLY", mt("SUBTRACT", no.outputs[0], .28), 1.), True); c = mix(t, A, B); cc = n("ShaderNodeCombineColor"); [k(par, cc.inputs[i]) for i in range(3)]; c = mix(1., c, cc.outputs[0], "MULTIPLY")
    v1 = n("ShaderNodeVectorMath"); v1.operation = "SCALE"; v1.inputs["Scale"].default_value = 1 - yukari; k(ge.outputs["Normal"], v1.inputs[0]); v2 = n("ShaderNodeVectorMath"); v2.inputs[1].default_value = (0, 0, yukari); k(v1.outputs[0], v2.inputs[0]); v3 = n("ShaderNodeVectorMath"); v3.operation = "NORMALIZE"; k(v2.outputs[0], v3.inputs[0])
    b1 = n("ShaderNodeBsdfDiffuse"); b2 = n("ShaderNodeBsdfTranslucent"); [k(c, b.inputs["Color"]) for b in (b1, b2)]; k(v3.outputs[0], b1.inputs["Normal"]); mx = n("ShaderNodeMixShader"); mx.inputs[0].default_value = gecir; k(b1.outputs[0], mx.inputs[1]); k(b2.outputs[0], mx.inputs[2])
    pg = n("ShaderNodeGroup"); pg.node_tree = bpy.data.node_groups["pus"]; k(mx.outputs[0], pg.inputs[0]); sf = n("ShaderNodeBsdfTransparent"); my = n("ShaderNodeMixShader"); k(mt("GREATER_THAN", ta.outputs[0], .4), my.inputs[0]); k(sf.outputs[0], my.inputs[1]); k(pg.outputs[0], my.inputs[2]); o = n("ShaderNodeOutputMaterial"); k(my.outputs[0], o.inputs[0]); return m
