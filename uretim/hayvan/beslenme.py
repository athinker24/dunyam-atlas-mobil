"""Dünyam'ın hayvanları: ne yer, kim kimi avlar. tur.py okur. GÖZLEM DEĞİL, ÇIKARIM.

Elle yazılan: her türün besini, nerede bulunduğu, avcının nereye erişebildiği. Hesaplanan: av ile avcı aynı yerde mi
yaşıyor (bugünün maskeleri), beden ölçüsü uyuyor mu. Ölçü sınırları VARSAYIM; dayanakları:
- Owen-Smith ve Mills 2008 (Kruger): etobur en çok kendi kütlesinin yarısı ile iki katı arasını seçer, bütün aralık onda birden on katına.
  https://repository.up.ac.za/handle/2263/9023
- Carbone 1999: yaklaşık 21,5 kg altındaki etobur kendinden epey küçük avla ve omurgasızla, üstündeki kendine yakın avla geçinir.
  https://www.nature.com/articles/46266
Yırtıcıların birbirini öldürmesi ve leş paylaşımı hesapta yok. Yetişkini fazla iri olan avın yalnız yavrusu yazılır.
"""
from donem import N

# avcı biçimi: yetişkin avın alt ve üst sınırı, yavrusu alınan avın üst sınırı (avcının kütlesinin katı)
BICIM = dict(tek=(.1, 2, 8), suru=(.1, 4, 12), kucuk=(.05, .45, 1.2), kartal=(.1, 1, 3.5), kosucu=(.05, 1, 3), timsah=(.05, 1, 2), varan=(.01, .3, 1.5), yilan=(.02, .25, .25))
# avın bulunduğu yer ve avcının eriştiği yer: k düz yer, d dik yamaç, a ağaç, s su, y yuva ve kovuk, h uçan kuş, m kıyı kolonisi, z zırhlı, n mangrov kökleri (timsah giremez)
YER = {"14-A": "a", "14-E": "a", "15-primat": "ka", "15-primat-bk": "ka", "15-primat-ara": "ka", "15-primat-gece": "a", "15-primat-gece-ara": "y",
       "13-primat": "ka", "kolobin-primat": "ka", "kolobin-primat-dogu": "ka", "palaeocastor": "ky", "palaeocastor-kuzeydogu": "ky", "12-A": "ky", "12-A-ada": "ky",
       "13-A": "kdy", "16-A": "kd", "13-B": "d", "tossunnoria": "d", "tossunnoria-b5": "d", "boynuzgaga": "ha", "14-F": "ha", "14-F-dogu": "ha", "b1-kucuk-kus": "h",
       "hexaprotodon-b7": "ks", "15-B": "ks", "dorcatherium": "ks", "mangrov-chevrotain": "n", "11-E": "m", "ada-kaplumbagasi": "z", "16-B": "ka"}
# avcı: biçim, eriştiği yer. Burada olmayan etçilin avı bu listeden bir hayvan değildir (balık, leş, böcek)
AVCI = {"ada-timsahi": ("timsah", "kd"), "ada-timsahi-dogu": ("timsah", "k"), "homotherium": ("suru", "k"), "b5-step-kusu": ("kartal", "k"), "bathornis": ("kosucu", "k"),
        "chasmaporthetes": ("suru", "k"), "pachycrocuta": ("tek", "k"), "vulpes-alopecoides": ("kucuk", "k"), "sarkastodon": ("tek", "k"), "sarkastodon-guneydogu": ("tek", "kd"),
        "eomellivora": ("kucuk", "kay"), "zodiolestes": ("kucuk", "ky"), "lynx-issiodorensis": ("tek", "k"), "puma-pardoides": ("suru", "k"), "panthera-blytheae": ("tek", "d"),
        "huracan": ("tek", "k"), "huracan-dogu": ("tek", "k"), "proailurus": ("kucuk", "kah"), "proailurus-dogu": ("kucuk", "kah"), "megantereon": ("tek", "k"),
        "arctotherium": ("tek", "k"), "protocyon": ("suru", "kz"), "protocyon-guneybati": ("suru", "k"), "lycalopex": ("kucuk", "k"), "karakulak": ("tek", "kd"),
        "dev-eagle-owl": ("kartal", "kd"), "dev-asya-civeti": ("kucuk", "kan"), "pithecophaga": ("kartal", "ahn"), "halic-timsahi": ("timsah", "ks"), "dev-nehir-timsahi": ("timsah", "ks"),
        "11-C": ("kucuk", "k"), "11-D": ("tek", "km"), "dev-varanid": ("varan", "k"), "13-D": ("kucuk", "ka"), "13-E": ("tek", "kd"), "13-F": ("kartal", "dm"),
        "14-C": ("kucuk", "a"), "14-D": ("tek", "ka"), "14-G": ("kartal", "ah"), "14-G-dogu": ("kartal", "ah"), "15-E": ("kucuk", "a"), "15-F": ("kosucu", "k"), "15-G": ("tek", "ks"),
        "ada-yilani": ("yilan", "y"), "hyaenodon": ("suru", "k"), "plesiogulo": ("tek", "k")}
# tarifi başka av yazdığı için listeden çıkarılan çiftler
YOK = {"14-G-dogu": ["15-primat", "15-primat-gece"]}

OT, DAL, KARISIK, MEYVE = "Ot", "Dal, yaprak ve sürgün", "Ot, yaprak ve sürgün", "Meyve, yaprak ve sürgün"
BESIN = {
    OT: "toplu-otlayici step-ati-b5 elasmotherium elasmotherium-kuzey uc-parmakli-at-kuzeydogu spirocerus mamut boselaphin-b7-dogu 15-C hexaprotodon-b7",
    DAL: "dev-deve synthetoceras sivatherium sivatherium-dogu palaeolama 14-B 15-D 13-C 14-H",
    KARISIK: "16-A pachyrukhos-ada pachyrukhos uc-parmakli-at tarak-boynuzlu-geyik procapra tossunnoria tossunnoria-b5 boselaphin-b7 toxodon stegodon euceratherium 11-A 11-B 12-B 13-B 13-A dev-leporid ada-kaplumbagasi",
    MEYVE: "leptomeryx leptomeryx-dogu mangrov-chevrotain dorcatherium 15-primat 15-primat-bk 15-primat-ara",
    "Tohum, kök ve kuru bitki": "12-A 12-A-ada", "Kök, soğan ve ot": "palaeocastor palaeocastor-kuzeydogu", "Su bitkisi, dal ve yaprak": "bataklik-geyigi",
    "Meyve, tohum ve kabuk": "16-B", "Su bitkisi ve ot": "15-B", "Düşmüş meyve ve tohum": "15-A", "Yaprak": "14-A", "Meyve": "14-E boynuzgaga 14-F", "Sert tohum ve meyve": "14-F-dogu",
    "Kozalak tohumu": "b1-kucuk-kus", "Sert tohum, meyve ve yaprak": "kolobin-primat", "Sert yaprak ve tohum": "kolobin-primat-dogu", "Tohum, kök, meyve ve böcek": "paradolichopithecus",
    "Sert kabuklu yemiş, meyve ve böcek": "13-primat", "Böcek, meyve ve ağaç özsuyu": "15-primat-gece 15-primat-gece-ara", "Solucan, böcek, tohum ve düşmüş meyve": "16-C 16-C-guney",
    "Et; sürüyle avlanır": "homotherium puma-pardoides protocyon protocyon-guneybati hyaenodon", "Et; kovalayarak avlanır": "chasmaporthetes huracan", "Et, leş ve kemik": "pachycrocuta",
    "Et; pusu kurar": "huracan-dogu megantereon 14-D 15-G panthera-blytheae lynx-issiodorensis", "Et ve leş": "sarkastodon sarkastodon-guneydogu arctotherium plesiogulo ada-timsahi ada-timsahi-dogu 15-F",
    "Küçük hayvan, leş ve böcek": "vulpes-alopecoides eomellivora bathornis", "Yuva kazan kemirgenler ve böcek": "zodiolestes", "Küçük memeli ve kuş": "proailurus proailurus-dogu 14-C karakulak",
    "Balık, kabuklu ve su kuşu": "vishnuonyx", "Böcek, küçük hayvan, meyve ve leş": "lycalopex dev-asya-civeti", "Küçük memeli, sürüngen ve böcek": "b5-step-kusu", "Maymun, kuş ve küçük memeli": "pithecophaga 14-G",
    "Kuş, kemirgen ve kertenkele": "14-G-dogu", "Küçük memeli ve kuş; gece avlanır": "dev-eagle-owl", "Leş": "gyps-melitensis", "Leş, balık ve küçük hayvan": "leptoptilos", "Leş, küçük hayvan ve tohum": "dev-kuzgun",
    "Balık ve kalamar": "pelagornis-b1 pelagornis-chilensis", "Balık": "11-E", "İri balık, kıyıya inen hayvan": "dev-nehir-timsahi halic-timsahi", "Yengeç, deniz kuşu yumurtası ve leş": "11-C",
    "Leş, küçük hayvan ve kıyıya vuranlar": "11-D", "Leş, yumurta ve küçük memeli": "dev-varanid", "Küçük hayvan, böcek ve yazın meyve": "13-D", "Et, leş ve gerekince meyve": "13-E",
    "Balık, deniz kuşu ve kaya kemirgeni": "13-F", "Böcek, kuş yumurtası ve küçük hayvan": "15-E", "Küçük memeli; haftada bir av yeter": "ada-yilani"}
BESIN = {i: b for b, l in BESIN.items() for i in l.split()}
EN_AZ = .08      # ortak yer, avcının ya da avın yerinin en az bu payı (VARSAYIM)


def zincir(T, M, alan):
    """T: turler.json kayıtları + kg, M: id -> 18 maske (donem.py), alan: hücre alanı. id -> [besin, avlar, düşmanlar (avcıda None)]; av [kimlik, yavrusu mu], en çok karşılaşılan önce"""
    son = {t["id"]: t["sondu"] - 2 if t["sondu"] else N for t in T}; KG = {t["id"]: t["kg"] for t in T}; o = {i: [BESIN[i], [], []] for i in KG}
    av, dus = {i: [] for i in KG}, {i: [] for i in KG}
    A = {(i, f): float((alan * M[i][f]).sum()) for i in KG for f in {N, *son.values()}}
    for c, (b, er) in AVCI.items():
        alt, ust, yavru = (x * KG[c] for x in BICIM[b])
        for p in KG:
            if p in AVCI or p == c or p in YOK.get(c, ()) or not alt <= KG[p] <= yavru or not set(er) & set(YER.get(p, "k")) or p in UZAK:
                continue
            f = min(son[c], son[p]); s = float((alan * (M[c][f] & M[p][f])).sum()); a, d = s / max(A[c, f], 1e-9), s / max(A[p, f], 1e-9)
            if max(a, d) < EN_AZ or s < 1:
                continue
            y = int(KG[p] > ust)
            if not son[p] < son[c]:
                av[c].append((a, p, y))
            if not son[c] < son[p]:
                dus[p].append((d, c, y))
    for i in KG:
        o[i][1] = [[p, y] for _, p, y in sorted(av[i], reverse=True)]; o[i][2] = None if i in AVCI or i in UZAK else [[c, y] for _, c, y in sorted(dus[i], reverse=True)]
    return o


# uçan ya da açık denizde yaşayan, listedeki hiçbir türün düzenli avı olmayan kuşlar ile su avcısı
UZAK = {"gyps-melitensis", "leptoptilos", "dev-kuzgun", "pelagornis-b1", "pelagornis-chilensis", "vishnuonyx"}
