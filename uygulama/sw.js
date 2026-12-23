/* Ag-once, onbellek-yedek + kurulumda TAM on-bellekleme.
   Desen Goc ve Evrim Simulasyonu'ndan (Proje 2) alindi, orada telefonda sinandi.

   - Kod ve veri her zaman taze: sunucu (gecici tunel) aciksa her istek
     sunucuyla dogrulanir, 304 ise ucuz.
   - Sunucu yoksa onbellekten. Kurulumda her sey bir kere indirildigi icin
     telefona eklendikten sonra PC ve internet gerekmez.
   - Olu tunel adresine giden istek ne hata verir ne doner, asili kalir.
     Proje 2'de sayfa sonsuza dek "yukleniyor"da kaldi; bu yuzden ag istegi
     4 saniyede iptal edilip onbellege dusulur.

   AD'yi yalnizca KABUK listesi degistiginde artir. Kod ve veri guncellemesi
   icin gerekmez: ag-once zaten tazesini getirir. */
const AD = 'dunyam-atlas-v42';   // v42: yatak değiştirme riski (tehlike_yatak.json, tehlike_yatak.png, 23 Aralık); v41: tutulma yolu (tutulma.js, 23 Aralık); v40: gök kipi (gok.js, gok_hesap.js, uzay.js, gok.css, gok.json, gok_durum.bin, 23 Aralık); v39: nehir ağı (ulasim_nehir.json, 21 Aralık); v38: ulaşım (ulasim*.png, ulasim.json, 20 Aralık); v37: doğal tehlikeler (tehlike*.png, tehlike.json, 19 Aralık); v36: kabuk blokları, okyanus tabanı yaşı ve tektonik geçmiş (blok.png, taban_yasi.png, tektonik_gecmis.json, 18 Aralık); v35: maden 17. yy haritaları kalktı (17 Aralık); v34: maden yatakları (maden*.png, maden.json, 17 Aralık); v33: yüzey akıntısı alanı (akinti.png, 16 Aralık); v32: suyun dokusu (su_doku.png: yatak oyması ve göller) ve WebGL nehirleri (10 Aralık); v31: Görünüm türleri ayrıntılı haritası (gorunum_tur.png, 10 Aralık); v30: tarım sistemleri (tarim_sistem.png, 10 Aralık); v29: Görünüm doğal renk portresi, gorunum_genel.png kalktı (9 Aralık); v28: uzak ölçekte genel haritalar (*_genel.png, sade.json, 9 Aralık); v27: görünüm türleri (gorunum.png, 9 Aralık); v26: bitki örtü yapısı (bitki_yapi.png) ve yüzey çökel türleri (9 Aralık); v25: kaya tutarlılık turu (toprak ve bitki kayayı okur, yeni toprak ve biyom kodları, 8 Aralık); v24: kaya yüzey haritası (kaya_yuzey.png); v23: kaya illeri (kaya.png, kaya_veri.png, 8 Aralık); v22: ince yağış dokuları (yagis_*.png, 7 Aralık); v21: en uygun ekin haritaları (tarim_ekin, 5 Aralık); v20: yakın ölçekte arazi ayrıntısı (data/ayrinti.png, deneme); v19: ölçüm aracı (4 Aralık); v18: deniz derinliği (data/derinlik.png, 3 Aralık); v17: yeni arayüz (C)
const KABUK = [
  './', 'index.html', 'app.js', 'style.css', 'gok.js', 'gok_hesap.js', 'uzay.js', 'arazi.js', 'tutulma.js', 'gok.css', 'data/gok.json', 'data/gok_durum.bin', 'manifest.webmanifest', 'data/atlas.json',
  'data/doku.png', 'data/derinlik.png', 'data/ayrinti.png', 'data/kar_yil.png', 'data/kar_01.png', 'data/kar_02.png', 'data/kar_03.png', 'data/kar_04.png', 'data/kar_05.png', 'data/kar_06.png', 'data/kar_07.png', 'data/kar_08.png', 'data/kar_09.png', 'data/kar_10.png', 'data/kar_11.png', 'data/kar_12.png', 'data/yagis_yil.png', 'data/yagis_01.png', 'data/yagis_02.png', 'data/yagis_03.png', 'data/yagis_04.png', 'data/yagis_05.png', 'data/yagis_06.png', 'data/yagis_07.png', 'data/yagis_08.png', 'data/yagis_09.png', 'data/yagis_10.png', 'data/yagis_11.png', 'data/yagis_12.png', 'data/yukseklik.png', 'data/kabartma.jpg', 'data/kabartma_gri.jpg', 'data/kabartma_bir.jpg', 'data/dolasim.png', 'data/akinti.png', 'data/su.json', 'data/su_doku.png', 'data/tektonik.json', 'data/levha.png', 'data/blok.png', 'data/taban_yasi.png', 'data/tektonik_gecmis.json', 'data/bitki.json', 'data/bitki.png', 'data/bitki_yapi.png', 'data/bitki_veri.png', 'data/toprak.json', 'data/toprak.png', 'data/toprak_veri.png', 'data/tarim.json', 'data/tarim.png', 'data/tarim_veri.png', 'data/tarim_yagmur.png', 'data/tarim_yagmur_veri.png', 'data/tarim_ekin.png', 'data/tarim_yagmur_ekin.png', 'data/hayvan.json', 'data/hayvan.png', 'data/hayvan_zengin.png', 'data/hayvan_veri.png', 'data/kaya.json', 'data/kaya.png', 'data/kaya_yuzey.png', 'data/kaya_veri.png', 'data/gorunum.json', 'data/gorunum.png', 'data/gorunum_veri.png', 'data/gorunum_tur.png', 'data/sade.json', 'data/tarim_sistem.png', 'data/tarim_sistem_genel.png', 'data/kaya_genel.png', 'data/kaya_yuzey_genel.png', 'data/toprak_genel.png', 'data/bitki_genel.png', 'data/bitki_yapi_genel.png', 'data/hayvan_genel.png', 'data/hayvan_zengin_genel.png', 'data/tarim_ekin_genel.png', 'data/tarim_yagmur_ekin_genel.png', 'data/maden.json', 'data/maden.png', 'data/maden_veri.png', 'data/maden_genel.png', 'data/tehlike.json', 'data/tehlike_birlesik.png', 'data/tehlike_deprem.png', 'data/tehlike_volkan.png', 'data/tehlike_tsunami.png', 'data/tehlike_heyelan.png', 'data/tehlike_cig.png', 'data/tehlike_taskin.png', 'data/tehlike_sel.png', 'data/tehlike_tropik.png', 'data/tehlike_firtina.png', 'data/tehlike_yangin.png', 'data/tehlike_yatak.json', 'data/tehlike_yatak.png', 'data/tehlike_veri.png', 'data/tehlike_veri2.png', 'data/ulasim.json', 'data/ulasim_nehir.json', 'data/ulasim_a.png', 'data/ulasim_b.png', 'data/ulasim_c.png', 'data/ulasim_koridor.png',
  'icons/icon-192.png', 'icons/icon-512.png',
  'icons/icon-maskable-192.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png',
];
const AG_ZAMAN_ASIMI_MS = 4000;

self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(caches.open(AD).then(c =>
    Promise.allSettled(KABUK.map(u => fetch(u, { cache: 'no-cache' }).then(r => r.ok && c.put(u, r))))));
});

self.addEventListener('activate', e => e.waitUntil(
  caches.keys()
    .then(k => Promise.all(k.filter(x => x !== AD).map(x => caches.delete(x))))
    .then(() => self.clients.claim())
));

function zamanAsimliFetch(istek, ms) {
  const denetci = new AbortController();
  const zt = setTimeout(() => denetci.abort(), ms);
  return fetch(istek, { signal: denetci.signal, cache: 'no-cache' }).finally(() => clearTimeout(zt));
}

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  // X-Taze: uygulamanin "Guncellemeleri denetle" istegi; onbellege dusulmez,
  // yoksa cevrimdisiyken de "Guncel" deniyordu (gece denetimi).
  const taze = e.request.headers.get('X-Taze') === '1';
  e.respondWith(caches.open(AD).then(async c => {
    // ?v=... gibi sorgu parametreleri ayni dosyayi farkli anahtara bolmesin
    const hit = taze ? undefined : await c.match(e.request, { ignoreSearch: true });
    try {
      const r = await zamanAsimliFetch(e.request, AG_ZAMAN_ASIMI_MS);
      if (r.ok) { c.put(e.request, r.clone()); return r; }
      // Cloudflare Access oturumu dolunca sayfa istegi giris sayfasina
      // yonlendirilir. Onbellekten eski sayfayi vermek yerine yonlendirmeyi
      // tarayiciya birak: yoksa uygulama sessizce eski veride kalir.
      if (r.type === 'opaqueredirect') return r;
      return hit || r;   // sunucu hata dondu (or. olu tunel 502) ama onbellek varsa ondan
    } catch (err) {
      if (hit) return hit;
      throw err;
    }
  }));
});
