#!/bin/sh
# Cloudflare Workers derleme komutu: yalniz uygulamanin dosyalarini site/'ye
# kopyalar (uygulama/, data/ kumesi, gercek/ atlasi). Ureticiler, girdiler ve
# belgeler yayinlanmaz. Ayar Cloudflare panelinde: derleme komutu
# "sh yayinla.sh", yayin "npx wrangler deploy" (wrangler.jsonc
# assets.directory = ./site). Bu dosya ve wrangler.jsonc KOKTE KALMALI:
# panel onlari kokte arar. uygulama.yml testi site/'de kosar.
set -eu
cd "$(dirname "$0")"
rm -rf site
mkdir -p site/data
cp uygulama/index.html uygulama/app.js uygulama/gok.js uygulama/gok_hesap.js uygulama/uzay.js uygulama/arazi.js uygulama/arazi_doku.js uygulama/arazi_tur.js uygulama/tutulma.js uygulama/hayvan.js uygulama/insan.js uygulama/style.css uygulama/gok.css uygulama/sw.js uygulama/manifest.webmanifest site/
cp -R uygulama/icons site/
cp data/atlas.json data/doku.png data/derinlik.png data/ayrinti.png data/kar_yil.png data/kar_01.png data/kar_02.png data/kar_03.png data/kar_04.png data/kar_05.png data/kar_06.png data/kar_07.png data/kar_08.png data/kar_09.png data/kar_10.png data/kar_11.png data/kar_12.png data/yagis_yil.png data/yagis_01.png data/yagis_02.png data/yagis_03.png data/yagis_04.png data/yagis_05.png data/yagis_06.png data/yagis_07.png data/yagis_08.png data/yagis_09.png data/yagis_10.png data/yagis_11.png data/yagis_12.png data/yukseklik.png data/kabartma.jpg data/kabartma_gri.jpg data/kabartma_bir.jpg data/dolasim.png data/akinti.png data/su.json data/su_doku.png data/tektonik.json data/levha.png data/blok.png data/taban_yasi.png data/tektonik_gecmis.json data/bitki.json data/bitki.png data/bitki_yapi.png data/bitki_veri.png data/toprak.json data/toprak.png data/toprak_veri.png data/tarim.json data/tarim.png data/tarim_veri.png data/tarim_yagmur.png data/tarim_yagmur_veri.png data/tarim_ekin.png data/tarim_yagmur_ekin.png data/hayvan.json data/hayvan.png data/hayvan_tur.png data/insan.json data/insan.png data/insan_veri.png data/ilk_tarim.json data/insan_halk.png data/insan_tarim.png data/insan_orman.png data/insan_tarim_veri.png data/tur.json data/tur_bugun.bin data/tur_kara.bin data/deniz_bugun.bin data/deniz_kara.bin data/hayvan_veri.png data/kaya.json data/kaya.png data/kaya_yuzey.png data/kaya_veri.png data/gorunum.json data/gorunum.png data/gorunum_veri.png data/gorunum_tur.png data/sade.json data/tarim_sistem.png data/tarim_sistem_genel.png data/kaya_genel.png data/kaya_yuzey_genel.png data/toprak_genel.png data/bitki_genel.png data/bitki_yapi_genel.png data/hayvan_genel.png data/hayvan_tur_genel.png data/insan_genel.png data/tarim_ekin_genel.png data/tarim_yagmur_ekin_genel.png data/maden.json data/maden.png data/maden_veri.png data/maden_genel.png data/tehlike.json data/tehlike_yatak.json data/tehlike_*.png data/ulasim.json data/ulasim_nehir.json data/ulasim_*.png data/gok.json data/gok_durum.bin data/gok_ornek.json site/data/
# Dunyam'in kendi hayvanlari: resimler ve donem haritalari (uretim/hayvan/tur.py)
cp -R data/tur site/data/
# insanin on iki halki: resimler (uretim/insan/halk.py)
cp -R data/halk site/data/
# gercek Dunya atlasi (gercek/README.md): uygulama ve on-uretilmis dosemeler
mkdir -p site/gercek
cp gercek/index.html gercek/app.js gercek/ulasim.js gercek/gercek.css gercek/bak.js gercek/bak_hesap.js gercek/yerden.js gercek/bak.css site/gercek/
cp -R gercek/veri site/gercek/
echo "site/ hazir: $(find site -type f | wc -l) dosya"
