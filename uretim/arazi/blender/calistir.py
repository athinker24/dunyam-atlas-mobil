# Sahneyi bastan kurar ve goruntu alir. Blender'in Python modulu ile (pip install bpy==5.3.1, Python 3.13) ekran karti olmadan da calisir:
#   (360 derece icin KS_PANO=1 eklenir, gok saydam cikar)
#   KS_KOK=<calisma klasoru> KS_CPU=1 python calistir.py <genislik> <ornek sayisi> <cikti.png>
# Calisma klasoru: Builds/Kaynak/002/Combine_Out.exr (Gaea), Blender/*.py, Blender/girdi/{renk.jpg,maske.png,polyhaven/}.
import bpy, sys, os, time
K = os.environ["KS_KOK"]; w, orn, cikti = int(sys.argv[1]), int(sys.argv[2]), os.path.abspath(sys.argv[3])
for f in ("10_arazi.py", "20_modeller.py", "25_agac.py", "30_bitki.py", "40_cayir.py"):
    t = time.time(); exec(compile(open(os.path.join(K, "Blender", f), encoding="utf-8").read(), f, "exec"), {"__name__": f}); print(f, "%.0f sn" % (time.time() - t), flush=True)
sc = bpy.data.scenes["Kaynak Sirasi"]; sc.render.resolution_x, sc.render.resolution_y = w, w // 2; sc.cycles.samples = orn; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = cikti
bpy.ops.render.render(write_still=True, scene=sc.name)
