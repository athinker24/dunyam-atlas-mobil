"""Boy karşılaştırmasının resimleri: arka planından ayrılmış hayvan ve gerçek ölçüsü. Bir kez koşulur (önce tur_kesim.mjs):

    python uretim/hayvan/tur_kesim.py --kesim <tur_kesim.mjs çıktısı> && python uretim/hayvan/tur.py

Çıktı: `data/tur/<id>-s.webp` (saydam, boşluğu kırpılmış) ve `uretim/hayvan/tur/boy.json` (id -> ölçü türü, cm, resmin eni ve boyu cm,
tahmin mi). Ölçü tür künyesinden ya da resim tarifinden; yıldızlı beş türde yazılı değildi, kütlesinden TAHMİN. Ölçünün resimde kaç
piksel tuttuğu 120 resimde gözle okundu (~%5 hata); duruş ve perspektif düzeltilmedi.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402

# id, ölçü (o omuz, q kalça, b uçtan uca uzunluk, g baş ve gövde, d ayakta boy, k kabuk, a kanat açıklığı), cm, 400 piksellik resimde kaç piksel
OLCU = """11-A o 42 151|11-B o 95 180|11-C g 45 229|11-D o 44 153|11-E d 110 185|12-A-ada g* 37 186|12-A g* 36 150|12-B o 78 172|13-A g 45 242|13-B o 72 165|13-C o 150 202|13-D g 48 230|13-E o 50 140|13-F b 85 316|13-primat g 42 175|14-A g 50 210|14-B o 180 198|14-C g 50 205|ada-yilani b 400 1720|boynuzgaga g 90 195
14-D g 130 265|14-E g 75 160|14-F g 90 230|14-F-dogu g 85 279|14-G b 95 305|14-G-dogu b 82 307|14-H o 75 160|15-A b 70 295|15-B o 75 152|15-C o 115 184|15-D o 270 203|15-E g 55 225|15-F d 180 230|15-G g 150 260|15-primat g 60 182|15-primat-ara g 50 182|15-primat-bk g 60 230|15-primat-gece g 27 205|15-primat-gece-ara g 27 185|16-A o 55 169
16-B g* 50 230|16-C d 45 252|16-C-guney d 45 257|ada-kaplumbagasi k 110 178|ada-timsahi b 350 355|ada-timsahi-dogu b 350 430|arctotherium o 130 230|b1-kucuk-kus b 18 295|b5-step-kusu d 95 250|bataklik-geyigi o 195 177|bathornis d 140 248|boselaphin-b7 o 145 210|boselaphin-b7-dogu o 145 208|chasmaporthetes o 80 178|dev-asya-civeti g 90 260|dev-deve o 220 180|dev-eagle-owl d 85 237|dev-kuzgun b 85 356|dev-leporid b 65 275|dev-nehir-timsahi b 1000 460
dev-varanid b 275 480|dorcatherium o 50 172|elasmotherium o 215 190|elasmotherium-kuzey o 200 188|eomellivora o 34 135|euceratherium o 158 187|gyps-melitensis d 120 248|halic-timsahi b 600 445|hexaprotodon-b7 o 120 146|homotherium o 105 182|huracan o 60 192|huracan-dogu o 56 148|hyaenodon o 72 135|karakulak o 48 155|kolobin-primat g 55 215|kolobin-primat-dogu g 55 198|leptomeryx o 53 166|leptomeryx-dogu o 50 175|leptoptilos d 180 253|lycalopex o 35 145
lynx-issiodorensis o 65 162|mamut o 350 208|mangrov-chevrotain o 38 169|megantereon o 70 151|pachycrocuta o* 95 195|pachyrukhos o 32 158|pachyrukhos-ada o 35 160|palaeocastor b 32 300|palaeocastor-kuzeydogu b 35 293|palaeolama o 140 165|panthera-blytheae o 63 149|paradolichopithecus o 75 168|pelagornis-b1 d* 120 195|pelagornis-chilensis a 510 410|pithecophaga b 95 320|plesiogulo o 48 148|proailurus g 65 255|proailurus-dogu g 65 240|procapra o 55 162|protocyon o 58 151
protocyon-guneybati o 56 159|puma-pardoides o 78 159|sarkastodon o 100 166|sarkastodon-guneydogu o 95 140|sivatherium o 220 222|sivatherium-dogu o 195 195|spirocerus o 145 174|stegodon o 270 188|step-ati-b5 o 140 169|synthetoceras o 150 173|tarak-boynuzlu-geyik o 158 155|toplu-otlayici o 150 182|tossunnoria o 80 153|tossunnoria-b5 o 80 176|toxodon q 150 176|uc-parmakli-at o 125 176|uc-parmakli-at-kuzeydogu o 125 177|vishnuonyx b 120 470|vulpes-alopecoides o 41 163|zodiolestes b 62 325"""
# yılanın arkasındaki taş ve dallar kesimde kaldı: elle çizilmiş iki çokgen silinir (800 × 600)
SIL = {"ada-yilani": [[(0, 0), (470, 0), (470, 172), (432, 190), (424, 212), (400, 202), (370, 191), (330, 188), (290, 193), (250, 208), (224, 235), (215, 268), (205, 300), (188, 318), (150, 321), (100, 338), (84, 350), (0, 420)],
                      [(440, 427), (800, 427), (800, 600), (440, 600)]]}
EN = 420


def main():
    a = argparse.ArgumentParser(); a.add_argument("--kesim", required=True); kes = a.parse_args().kesim; J = {}; top = 0
    for s in OLCU.replace("\n", "|").split("|"):
        i, tur, cm, px = s.split(); cm, px = float(cm), float(px)
        A = np.array(Image.open(os.path.join(kes, i + ".png")).convert("RGBA"))[..., 3].astype(float) / 255
        for p in SIL.get(i, ()):
            m = Image.new("1", (800, 600)); ImageDraw.Draw(m).polygon(p, fill=1); A[np.array(m)] = 0
        l, _ = ndimage.label(ndimage.binary_dilation(A > .35, iterations=2)); g = l == np.argmax(np.bincount(l.ravel())[1:]) + 1      # en büyük parça hayvan
        dolu = g & (A > .35); d, _ = ndimage.label(~dolu); n = np.bincount(d.ravel())
        A = np.clip((A - .25) / .45, 0, 1) * g; A[(d > 0) & (n[d] < 260)] = 1       # küçük delik benektir, doldurulur; bacak arası kalır
        im = Image.open(os.path.join(_Y.DATA, "tur", i + ".webp")).convert("RGBA"); im.putalpha(Image.fromarray((A * 255).astype(np.uint8)))
        im = im.crop(Image.fromarray(A > .4).getbbox()); o = cm / (px * 2); w, h = im.size; k = EN / max(w, h)
        im.resize((round(w * k), round(h * k)), Image.LANCZOS).save(os.path.join(_Y.DATA, "tur", i + "-s.webp"), quality=80, method=4)
        J[i] = [tur[0], int(cm), round(w * o, 1), round(h * o, 1), int("*" in tur)]; top += os.path.getsize(os.path.join(_Y.DATA, "tur", i + "-s.webp"))
    json.dump(J, open(os.path.join(_Y.U("hayvan"), "tur", "boy.json"), "w"), separators=(",", ":"))
    print(len(J), "tür, resimler toplam %.0f KB, tahmin %d" % (top / 1024, sum(v[4] for v in J.values())))


if __name__ == "__main__":
    main()
