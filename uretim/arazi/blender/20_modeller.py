# Poly Haven modellerini (CC0) "m_" koleksiyonlarina alir. Sahneye bagli degiller, yalniz ornek olarak kullanilirlar.
import bpy, os
P = bpy.app.driver_namespace["ks"]["G"] + "polyhaven"
for ad in ("island_tree_01", "searsia_burchellii", "grass_medium_01", "grass_medium_02"):
    if bpy.data.collections.get("m_" + ad): continue
    with bpy.data.libraries.load(os.path.join(P, ad, ad + ".blend"), link=False) as (d, t): t.objects = d.objects
    kol = bpy.data.collections.new("m_" + ad)
    for o in t.objects:
        if o and o.type == "MESH": kol.objects.link(o)
print("eksik doku", [i.name for i in bpy.data.images if i.source == "FILE" and not os.path.exists(bpy.path.abspath(i.filepath)) and not i.packed_file])
