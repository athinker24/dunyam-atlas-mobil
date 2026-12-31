# Sahneyi bastan kurar ve goruntu alir. Blender'in Python modulu ile (pip install bpy==5.3.1, Python 3.13) ekran karti olmadan da calisir:
#   (360 derece icin KS_PANO=1 eklenir, gok saydam cikar)
#   KS_KOK=<calisma klasoru> KS_CPU=1 python calistir.py <genislik> <ornek sayisi> <cikti.png>
# Ince ufuk seridi (KS_PANO=1 ile): python calistir.py 16384 32 <klasor> <ust satir> <alt satir> <parca sayisi>
# Calisma klasoru: Builds/Kaynak/002/Combine_Out.exr (Gaea), Blender/*.py, Blender/girdi/{renk.jpg,maske.png,polyhaven/}.
import bpy, sys, os, time
K = os.environ["KS_KOK"]; w, orn, cikti = int(sys.argv[1]), int(sys.argv[2]), os.path.abspath(sys.argv[3])
for f in ("10_arazi.py", "20_modeller.py", "25_agac.py", "30_bitki.py", "40_cayir.py"):
    t = time.time(); exec(compile(open(os.path.join(K, "Blender", f), encoding="utf-8").read(), f, "exec"), {"__name__": f}); print(f, "%.0f sn" % (time.time() - t), flush=True)
sc = bpy.data.scenes["Kaynak Sirasi"]; sc.render.resolution_x, sc.render.resolution_y = w, w // 2; sc.cycles.samples = orn; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = cikti
if len(sys.argv) > 6:   # ince serit: 360 derecenin <ust>..<alt> satirlari <n> parcada; cikti klasordur, biten parca yeniden cizilmez (yarida kalirsa surer)
    ust, alt, n = map(int, sys.argv[4:7]); h, pay = w // 2, 24; os.makedirs(cikti, exist_ok=True); r = sc.render; r.use_border = r.use_crop_to_border = r.use_persistent_data = True
    for i in range(n):
        ad = os.path.join(cikti, "%d.png" % i)
        if os.path.exists(ad): continue
        x0, x1 = max(0, i * w // n - pay), min(w, (i + 1) * w // n + pay); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / w, x1 / w, 1 - alt / h, 1 - ust / h
        r.filepath = os.path.join(cikti, "_yarim.png"); t = time.time(); bpy.ops.render.render(write_still=True, scene=sc.name); os.replace(r.filepath, ad); print("parca", i, "%.0f sn" % (time.time() - t), flush=True)
else: bpy.ops.render.render(write_still=True, scene=sc.name)
