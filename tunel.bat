@echo off
rem Telefona kurmak ya da guncellemek icin: yerel sunucu + gecici Cloudflare tuneli.
rem Ekranda cikan https://....trycloudflare.com adresini telefonda ac.
rem Is bitince bu pencereyi ve sunucu penceresini kapat; uygulama telefonda cevrimdisi calismaya devam eder.
rem Tunel herkese aciktir: depo kokunu degil yalniz uygulama dosyalarini sunar
rem (once .git, motor ve dunya tanimi de indirilebiliyordu; gece denetimi).
rem Liste yayinla.sh ile ayni olmali.
title Dunyam Atlasi - tunel
cd /d "%~dp0"
if exist site rmdir /s /q site
mkdir site\data
for %%f in (index.html app.js style.css sw.js manifest.webmanifest) do copy /y %%f site\ >nul
xcopy /e /i /q /y icons site\icons >nul
for %%f in (atlas.json doku.png derinlik.png ayrinti.png kar_yil.png kar_01.png kar_02.png kar_03.png kar_04.png kar_05.png kar_06.png kar_07.png kar_08.png kar_09.png kar_10.png kar_11.png kar_12.png yagis_yil.png yagis_01.png yagis_02.png yagis_03.png yagis_04.png yagis_05.png yagis_06.png yagis_07.png yagis_08.png yagis_09.png yagis_10.png yagis_11.png yagis_12.png yukseklik.png kabartma.jpg kabartma_gri.jpg kabartma_bir.jpg dolasim.png su.json tektonik.json levha.png bitki.json bitki.png bitki_veri.png toprak.json toprak.png toprak_veri.png tarim.json tarim.png tarim_veri.png tarim_yagmur.png tarim_yagmur_veri.png tarim_ekin.png tarim_yagmur_ekin.png hayvan.json hayvan.png hayvan_zengin.png hayvan_veri.png kaya.json kaya.png kaya_yuzey.png kaya_veri.png) do copy /y data\%%f site\data\ >nul
mkdir site\gercek
for %%f in (index.html app.js gercek.css) do copy /y gercek\%%f site\gercek\ >nul
xcopy /e /i /q /y gercek\veri site\gercek\veri >nul
rem Sunucu YALNIZ bu makineye baglanir. Varsayilan 0.0.0.0 idi: tunel
rem acikken site/ ayni zamanda yerel aga da aciliyordu (baslat.bat
rem zaten --bind 127.0.0.1 kullaniyordu, burasi atlanmisti). Tunelin
rem kendisi 127.0.0.1 uzerinden bagladigi icin bir sey kaybolmaz.
start "Dunyam sunucu" python -m http.server 8778 --bind 127.0.0.1 --directory site
npx --yes cloudflared tunnel --url http://127.0.0.1:8778
