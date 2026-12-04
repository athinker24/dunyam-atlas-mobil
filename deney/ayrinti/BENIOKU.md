# Arazi ayrıntısı seçenekleri (4 Aralık, deneme betikleri)

Oturumda yazılan deneme betikleri, olduğu gibi (yollar oturumun /tmp klasörünü gösterir; yeniden koşmak için düzeltilmeli).
Hepsi harita dokusunun 4 kat incesinde (0,00825°, ~0,7-0,9 km) Mor ve Kaynak kırpıntıları üretir.

- `proto.py`: A, Johansen aşınma süzgecinin numpy portu ve tarama (`tara`). Uygulamadaki gölgelendirici bunun karşılığı.
- `secB.py`: B, akış gücü aşınması (örtük, Braun ve Willett 2013) + yamaç yayılımı + `su.json` nehirlerini 25 m oyma;
  her adımda büyük ölçek (Gauss 6 piksel) tabana sabitlenir. Seçilen K 3e-6, yayılım 0,03, 60 adım (~40 s / kırpıntı).
- `secD_kutuphane.py`: ETOPO 2022 30″ (repoda yok; gercek/_ham) yama kütüphanesi; `secD.py`: D, en yakın gerçek yamanın ayrıntısı.
- `secC.py`: C, PyTorch kurulamadığı için (izin reddi) klasik öğrenme: 128 küme, küme başına sırt regresyonu.
- `karsilastir.py`: beş paneli yan yana çizer.
