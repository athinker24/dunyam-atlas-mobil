"""Hayvanların zamanı: 17 dönem ve bugün. Bütün hayvan üreticileri buradan okur.

Tür reposunun takviminde 12. dönemin sonu "bugün"dü ve 13-17. dönemler gelecekti. Sahibi 28 Aralık'ta atlasın bugününü insanın çağı
(17. dönemin sonu) yaptı: "Onaylıyorum, tarihleri kaydır ve insanı haritaya koy". Bu yüzden orada yazan her tarih burada 1,65 milyon yıl eskir.
Bugünkü yerler değişmedi: 12. dönemden sonra sönen ve yeni tür yok (`atlas-faz-13..15-17.md`), bugün için 12. dönemin ılık ucu kullanılır (sahibinin kararı).
"""
ZAMAN = ["5,65 ile 5,3 milyon yıl önce", "5,3 ile 5 milyon yıl önce", "5 ile 4,7 milyon yıl önce", "4,7 ile 4,3 milyon yıl önce",
         "4,3 ile 4 milyon yıl önce", "4 ile 3,7 milyon yıl önce", "3,7 ile 3,3 milyon yıl önce", "3,3 ile 3 milyon yıl önce",
         "3 ile 2,7 milyon yıl önce", "2,7 ile 2,35 milyon yıl önce", "2,35 ile 2 milyon yıl önce", "2 ile 1,65 milyon yıl önce",
         "1,65 ile 1,3 milyon yıl önce", "1,3 ile 1 milyon yıl önce", "1 milyon ile 660 bin yıl önce", "660 ile 330 bin yıl önce", "Son 330 bin yıl"]
# her dönemin soğuk ucunda deniz (m): 1-12 kilitli takvim, 13-17 atlas-gelecek-takvimi.md. 17. dönemde haritası çizilen buzul sonuncusu (20 bin yıl önce)
DENIZ = [-8, -13, -16, -21, -51, -53, -55, -58, -59, -95, -119, -119, -119, -116, -119, -119, -99]
N = len(ZAMAN)          # dönem sayısı; dizilerde N. sıra bugün
# soğuk ucun iklimi hangi dönemin koşusu: 13-16 on ikincininki, 17. dönemin sığ buzulu onuncununki (tür reposu, atlas-faz-15-17.md)
IKLIM = {**{f: f for f in range(1, 13)}, 13: 12, 14: 12, 15: 12, 16: 12, 17: 10}
