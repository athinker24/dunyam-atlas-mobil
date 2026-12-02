#!/bin/sh
# Cloudflare Workers derleme komutu: yalniz uygulamanin dosyalarini site/'ye
# kopyalar. Motor, dunya tanimi, kabartma kaynagi ve belgeler yayinlanmaz.
# Ayar: derleme komutu "sh yayinla.sh", yayin "npx wrangler deploy"
# (wrangler.jsonc assets.directory = ./site). uygulama.yml testi site/'de kosar.
# Dosya listesi tunel.bat ile ayni olmali (tunel de yalniz bu kumeyi sunar).
set -eu
cd "$(dirname "$0")"
rm -rf site
mkdir -p site/data
cp index.html app.js style.css sw.js manifest.webmanifest site/
cp -R icons site/
# ikinci tasarim (B) onizlemesi: /b/ adresinde, ayni veri ve app.js
mkdir -p site/b
cp b/index.html b/b.css b/b.js site/b/
cp data/atlas.json data/doku.png data/kar_yil.png data/kar_01.png data/kar_02.png data/kar_03.png data/kar_04.png data/kar_05.png data/kar_06.png data/kar_07.png data/kar_08.png data/kar_09.png data/kar_10.png data/kar_11.png data/kar_12.png data/yukseklik.png data/kabartma.jpg data/kabartma_gri.jpg data/kabartma_bir.jpg data/dolasim.png data/su.json data/tektonik.json data/levha.png data/bitki.json data/bitki.png data/bitki_veri.png data/toprak.json data/toprak.png data/toprak_veri.png data/tarim.json data/tarim.png data/tarim_veri.png data/tarim_yagmur.png data/tarim_yagmur_veri.png data/hayvan.json data/hayvan.png data/hayvan_zengin.png data/hayvan_veri.png site/data/
echo "site/ hazir: $(find site -type f | wc -l) dosya"
