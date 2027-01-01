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
const AD = 'dunyam-atlas-v54';   // v54: insan ekranları baştan (1 Ocak); v53: ilk tarım, halk yurtları, orman kaybı ve on ikinci halk (ilk_tarim.json, insan_halk.png, insan_tarim.png, insan_orman.png, insan_tarim_veri.png, 1 küçük resim, 1 Ocak); v52: on birinci halk (1 küçük resim, 1 Ocak); v51: insanın on halkı (10 küçük resim, 28 Aralık); v50: insan (insan.js, insan.json, insan.png, insan_genel.png, insan_veri.png, 28 Aralık); v49: göl hayvanları (6 küçük resim, 26 Aralık); v48: deniz hayvanları (deniz_bugun.bin, deniz_kara.bin, 23 küçük resim, 26 Aralık); v47: gök kipinin zemini hızlandı (arazi.js, arazi_doku.js, gok.js, 25 Aralık); v46: bitki resimleri işlemcide boyanıyor (arazi_doku.js, 25 Aralık); v45: zeminin resimleri (arazi_doku.js, arazi_tur.js, 25 Aralık); v44: üçlü geçiş örneği (gok_ornek.json, 25 Aralık); v43: Dünyam'ın kendi hayvanları (hayvan.js, tur.json, hayvan_tur*.png, tur_*.bin ve 120 küçük resim, 24 Aralık; büyük resimler ve dönem haritaları açıldıkça); v42: yatak değiştirme riski (tehlike_yatak.json, tehlike_yatak.png, 23 Aralık); v41: tutulma yolu (tutulma.js, 23 Aralık); v40: gök kipi (gok.js, gok_hesap.js, uzay.js, gok.css, gok.json, gok_durum.bin, 23 Aralık); v39: nehir ağı (ulasim_nehir.json, 21 Aralık); v38: ulaşım (ulasim*.png, ulasim.json, 20 Aralık); v37: doğal tehlikeler (tehlike*.png, tehlike.json, 19 Aralık); v36: kabuk blokları, okyanus tabanı yaşı ve tektonik geçmiş (blok.png, taban_yasi.png, tektonik_gecmis.json, 18 Aralık); v35: maden 17. yy haritaları kalktı (17 Aralık); v34: maden yatakları (maden*.png, maden.json, 17 Aralık); v33: yüzey akıntısı alanı (akinti.png, 16 Aralık); v32: suyun dokusu (su_doku.png: yatak oyması ve göller) ve WebGL nehirleri (10 Aralık); v31: Görünüm türleri ayrıntılı haritası (gorunum_tur.png, 10 Aralık); v30: tarım sistemleri (tarim_sistem.png, 10 Aralık); v29: Görünüm doğal renk portresi, gorunum_genel.png kalktı (9 Aralık); v28: uzak ölçekte genel haritalar (*_genel.png, sade.json, 9 Aralık); v27: görünüm türleri (gorunum.png, 9 Aralık); v26: bitki örtü yapısı (bitki_yapi.png) ve yüzey çökel türleri (9 Aralık); v25: kaya tutarlılık turu (toprak ve bitki kayayı okur, yeni toprak ve biyom kodları, 8 Aralık); v24: kaya yüzey haritası (kaya_yuzey.png); v23: kaya illeri (kaya.png, kaya_veri.png, 8 Aralık); v22: ince yağış dokuları (yagis_*.png, 7 Aralık); v21: en uygun ekin haritaları (tarim_ekin, 5 Aralık); v20: yakın ölçekte arazi ayrıntısı (data/ayrinti.png, deneme); v19: ölçüm aracı (4 Aralık); v18: deniz derinliği (data/derinlik.png, 3 Aralık); v17: yeni arayüz (C)
const KABUK = [
  './', 'index.html', 'app.js', 'style.css', 'gok.js', 'gok_hesap.js', 'uzay.js', 'arazi.js', 'arazi_doku.js', 'arazi_tur.js', 'tutulma.js', 'hayvan.js', 'insan.js', 'gok.css', 'data/gok.json', 'data/gok_durum.bin', 'data/gok_ornek.json', 'manifest.webmanifest', 'data/atlas.json',
  'data/doku.png', 'data/derinlik.png', 'data/ayrinti.png', 'data/kar_yil.png', 'data/kar_01.png', 'data/kar_02.png', 'data/kar_03.png', 'data/kar_04.png', 'data/kar_05.png', 'data/kar_06.png', 'data/kar_07.png', 'data/kar_08.png', 'data/kar_09.png', 'data/kar_10.png', 'data/kar_11.png', 'data/kar_12.png', 'data/yagis_yil.png', 'data/yagis_01.png', 'data/yagis_02.png', 'data/yagis_03.png', 'data/yagis_04.png', 'data/yagis_05.png', 'data/yagis_06.png', 'data/yagis_07.png', 'data/yagis_08.png', 'data/yagis_09.png', 'data/yagis_10.png', 'data/yagis_11.png', 'data/yagis_12.png', 'data/yukseklik.png', 'data/kabartma.jpg', 'data/kabartma_gri.jpg', 'data/kabartma_bir.jpg', 'data/dolasim.png', 'data/akinti.png', 'data/su.json', 'data/su_doku.png', 'data/tektonik.json', 'data/levha.png', 'data/blok.png', 'data/taban_yasi.png', 'data/tektonik_gecmis.json', 'data/bitki.json', 'data/bitki.png', 'data/bitki_yapi.png', 'data/bitki_veri.png', 'data/toprak.json', 'data/toprak.png', 'data/toprak_veri.png', 'data/tarim.json', 'data/tarim.png', 'data/tarim_veri.png', 'data/tarim_yagmur.png', 'data/tarim_yagmur_veri.png', 'data/tarim_ekin.png', 'data/tarim_yagmur_ekin.png', 'data/hayvan.json', 'data/hayvan.png', 'data/hayvan_tur.png', 'data/insan.json', 'data/insan.png', 'data/insan_veri.png', 'data/ilk_tarim.json', 'data/insan_halk.png', 'data/insan_tarim.png', 'data/insan_orman.png', 'data/insan_tarim_veri.png', 'data/tur.json', 'data/tur_bugun.bin', 'data/tur_kara.bin', 'data/deniz_bugun.bin', 'data/deniz_kara.bin', 'data/hayvan_veri.png', 'data/kaya.json', 'data/kaya.png', 'data/kaya_yuzey.png', 'data/kaya_veri.png', 'data/gorunum.json', 'data/gorunum.png', 'data/gorunum_veri.png', 'data/gorunum_tur.png', 'data/sade.json', 'data/tarim_sistem.png', 'data/tarim_sistem_genel.png', 'data/kaya_genel.png', 'data/kaya_yuzey_genel.png', 'data/toprak_genel.png', 'data/bitki_genel.png', 'data/bitki_yapi_genel.png', 'data/hayvan_genel.png', 'data/hayvan_tur_genel.png', 'data/insan_genel.png', 'data/tarim_ekin_genel.png', 'data/tarim_yagmur_ekin_genel.png', 'data/maden.json', 'data/maden.png', 'data/maden_veri.png', 'data/maden_genel.png', 'data/tehlike.json', 'data/tehlike_birlesik.png', 'data/tehlike_deprem.png', 'data/tehlike_volkan.png', 'data/tehlike_tsunami.png', 'data/tehlike_heyelan.png', 'data/tehlike_cig.png', 'data/tehlike_taskin.png', 'data/tehlike_sel.png', 'data/tehlike_tropik.png', 'data/tehlike_firtina.png', 'data/tehlike_yangin.png', 'data/tehlike_yatak.json', 'data/tehlike_yatak.png', 'data/tehlike_veri.png', 'data/tehlike_veri2.png', 'data/ulasim.json', 'data/ulasim_nehir.json', 'data/ulasim_a.png', 'data/ulasim_b.png', 'data/ulasim_c.png', 'data/ulasim_koridor.png',
  ...("16-A 16-C 16-C-guney ada-timsahi pachyrukhos-ada 12-A-ada 16-B toplu-otlayici step-ati-b5 uc-parmakli-at uc-parmakli-at-kuzeydogu dev-deve elasmotherium elasmotherium-kuzey homotherium b5-step-kusu palaeocastor palaeocastor-kuzeydogu spirocerus pachyrukhos bathornis procapra gyps-melitensis chasmaporthetes pachycrocuta vulpes-alopecoides dev-leporid synthetoceras tarak-boynuzlu-geyik bataklik-geyigi leptomeryx leptomeryx-dogu sarkastodon sarkastodon-guneydogu eomellivora zodiolestes lynx-issiodorensis dev-kuzgun b1-kucuk-kus mamut puma-pardoides panthera-blytheae tossunnoria-b5 tossunnoria pelagornis-b1 sivatherium boselaphin-b7 boselaphin-b7-dogu huracan huracan-dogu proailurus proailurus-dogu vishnuonyx megantereon kolobin-primat toxodon palaeolama arctotherium protocyon protocyon-guneybati lycalopex karakulak leptoptilos dev-eagle-owl stegodon mangrov-chevrotain dev-asya-civeti paradolichopithecus 15-primat 15-primat-bk 15-primat-ara pithecophaga boynuzgaga halic-timsahi ada-timsahi-dogu 11-A 11-B 11-C 11-D 11-E 12-A 12-B dev-varanid pelagornis-chilensis 13-A 13-B 13-D 13-E 13-F 13-primat 14-A 14-B 14-C 14-D 14-E 14-F 14-F-dogu 14-G 14-G-dogu 14-H 15-A 15-B 15-C 15-D 15-E 15-F 15-G 15-primat-gece 15-primat-gece-ara ada-kaplumbagasi ada-yilani plesiogulo dev-nehir-timsahi hexaprotodon-b7 euceratherium 13-C hyaenodon dorcatherium sivatherium-dogu kolobin-primat-dogu avci-mors kiyi-ayisi desmostylus uzun-boyunlu-fok deniz-tembeli deniz-inegi bati-balinasi dogu-balinasi aci-su-balinasi mors-disli-yunus uzun-burunlu-yunus dev-mersin disli-avci-balina dev-kopekbaligi kiyi-ahtapotu dev-ahtapot yelkenli-ahtapot duz-kabuklu sarmal-kabuklu dev-kaplumbaga kutuk-zambagi suzgecli-zirhli deniz-akrebi yuzen-flamingo keseli-su-avcisi ucamayan-dalgic boynuz-kaplumbaga dev-semender dev-kugu").split(' ').map(x => `data/tur/${x}-k.webp`), ...[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(n => `data/halk/${n}-k.webp`),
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
