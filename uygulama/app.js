"use strict";
/* Dunyam Atlasi: C tasarımı (3 Aralık, sahibi: "tamamen sıfırdan… yüksek kaliteli bir uygulama
   gibi olsun; gecikme olmasın; harita hiçbir şeyin arkasında kalmasın; koyu mod"; aynı gün
   "olmuş bu, birleştir": önceki arayüzün (A) yerine geçti). Önceki motorla farklar:
   Yaşam katmanları (bitki, toprak, tarım, hayvan) Canvas2D kaplaması yerine WebGL dokusu
   (kaydırma bitince yeniden boyama yok, kabartma shader'da), katman görünümleri önbellekte,
   kaydırmada atalet, yakınlaştırmada geçiş, preserveDrawingBuffer kapalı.

   Dunyam Atlasi, mobil.

   Veri data/atlas.json'dan, harita dokulari data/doku.png, yukseklik.png,
   kabartma.jpg'den gelir; hepsini uret.py yazar. Dunya yeniden kosuldugunda
   uygulama koduna dokunmak gerekmez.

   Cizim WebGL: harita her kareye ekran cozunurlugunde yeniden cizilir,
   yakinlasinca bulaniklasmaz. Yumusak gorunumde kiyi ve sinif sinirlari
   ince dokulardan, sicaklik/yagis alanlari GPU'da cift dogrusal
   aradegerlenerek gelir; renk aradegerlemeden SONRA verilir (ara renk
   uydurulmaz). Piksel gorunumu modelin hucrelerini oldugu gibi cizer.
   WebGL yoksa Canvas2D ile piksel gorunumune duser. */

const $ = s => document.querySelector(s);
const AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"];
const AY_HARF = ["O","Ş","M","N","M","H","T","A","E","E","K","A"];

/* ---- renkler ----
   Koppen paleti Beck vd.'nin yayimladigi renkler (legend.txt), uretici uret.LEG
   ve deney panelleriyle ayni; gercek Dunya haritalariyla birebir karsilastirilir.
   Eylul 2026'daki koyu zemin paleti (dusuk doygunluk, Aw tozlu gul) 2 Aralik'ta
   birakildi, bkz CLAUDE.md 7.4. */
// Beck vd. (2018, 2023) Koppen-Geiger paleti, uret.LEG ile ayni (2 Aralik, sahibi:
// "bizim renkleri bunun ile ayni yap"). Onceki koyu arayuz paleti (Eylul) birakildi.
const KPAL = {
  Af:"#0000ff", Am:"#0078ff", Aw:"#46aafa",
  BWh:"#ff0000", BWk:"#ff9696", BSh:"#f5a500", BSk:"#ffdc64",
  Csa:"#ffff00", Csb:"#c8c800", Csc:"#969600",
  Cwa:"#96ff96", Cwb:"#64c864", Cwc:"#329632",
  Cfa:"#c8ff50", Cfb:"#64ff50", Cfc:"#32c800",
  Dsa:"#ff00ff", Dsb:"#c800c8", Dsc:"#963296", Dsd:"#966496",
  Dwa:"#aaafff", Dwb:"#5a78dc", Dwc:"#4b50b4", Dwd:"#320087",
  Dfa:"#00ffff", Dfb:"#37c8ff", Dfc:"#007d7d", Dfd:"#00465f",
  ET:"#b2b2b2", EF:"#666666",
};
// Dunya'da ayni sinifin dustugu yerler: "BSk" degil, "Konya, Kayseri". Turkiye'de olan
// siniflarda once Turkiye'den ornek (2 Aralik, sahibi: "Great Basin yerine dogu Anadolu de,
// daha iyi anlarim"); siniflar Beck vd. 2023 1 km haritasindan, sehirlerin 5 km cevresinde
// en cok gorulen sinif olarak olculdu.
const KREF = {
  Af:"Amazon, Kongo Havzası", Am:"Hindistan'ın batı kıyısı, Miami",
  Aw:"Serengeti, Kuzey Avustralya", BWh:"Sahra, Arabistan",
  BWk:"Gobi, Taklamakan", BSh:"Akçakale, Ceylanpınar (Urfa'nın güneyi); Sahel",
  BSk:"Konya, Kayseri, Eskişehir; Moğolistan bozkırı", Csa:"İstanbul, İzmir, Adana, Ankara; Akdeniz kıyıları",
  Csb:"Kütahya, Tavşanlı, Bozüyük; Portekiz", Csc:"Yüksek And ve Kaskad yamaçları",
  Cwa:"Kuzey Hindistan, Güney Çin", Cwb:"Meksika ve Etiyopya yaylaları",
  Cwc:"And yüksek yaylaları", Cfa:"Samsun, Ordu, Sakarya, Düzce; ABD'nin güneydoğusu",
  Cfb:"Kastamonu; Batı Avrupa", Cfc:"İzlanda ve Faroe kıyıları",
  Dsa:"Van, Muş, Erzincan, Bingöl; İran Platosu", Dsb:"Sivas, Ağrı, Yozgat, Bayburt (Doğu Anadolu yaylaları)",
  Dsc:"Erciyes, Uludağ, Süphan yamaçları; Gümüşhane yaylaları", Dsd:"Doğu Sibirya yükseltileri (çok nadir)",
  Dwa:"Pekin, Kuzey Çin Ovası", Dwb:"Vladivostok, Kuzey Kore dağları",
  Dwc:"Transbaykal, Moğolistan'ın kuzeyindeki tayga", Dwd:"Oymyakon, Verhoyansk",
  Dfa:"Kağızman (Aras Vadisi); Ukrayna, Chicago", Dfb:"Erzurum, Kars, Ardahan; Moskova",
  Dfc:"Ardahan ve Kars yaylalarının yüksek kesimi; Sibirya taygası", Dfd:"Yakutistan",
  ET:"Ağrı Dağı, Kaçkarlar, Aladağlar zirveleri; kutup tundrası", EF:"Grönland ve Antarktika buz örtüsü",
};
const GRUP = {A:"Tropikal", B:"Kurak", C:"Ilıman", D:"Soğuk", E:"Kutup"};
const GRUP_RENK = {A:"#0078ff", B:"#ffdc64", C:"#64ff50", D:"#37c8ff", E:"#b2b2b2"};
// Gokkusagi degil; koyu zeminde iki ucu da secilir kalir.
const RAMPA = {
  sicaklik:["#2b3a6e","#34599a","#4c84ae","#83aec0","#c3d3cb","#e3d4a3","#e0ab67","#cf7c46","#b0503a","#852d33"],
  // ruzgar hizi: sakin koyu mavi -> ruzgarli sicak tonlar; koyu zeminde okunur
  ruzgar:["#28345a","#2c5f86","#2f8a93","#5aa77f","#a2b865","#d7b957","#dc8b47","#c75a44","#99405d"],
  // kar: soluk mavi -> beyaz; karsiz kara ayrica notr gri
  kar:["#3e5572","#56718f","#7892ad","#a0b6c9","#c9d6e1","#eef2f5"],
  yagis:["#5f5139","#86724a","#a3955a","#8aa86a","#5d9f79","#3f8d83","#2f7489","#2b5a86","#2d4478","#2a3163"],
};
// Sabit iklim olcekleri (6 Aralik, sahibi: "gercek dunyaya gore sabitle… ikisine bakinca ayni seyi anlatsin"):
// Gercek Dunya uygulamasiyla (gercek-dunya dali, gercek/app.js) AYNI olcekler. Once yuzdelik (esit alanli) rampaydi:
// renk degerin butun karadaki sirasiydi, ayni renk her haritada baska bir mm/°C demekti. Sicaklik dogrusal,
// ortada 0 °C; yagis karekok (kucuk degerlerde ayrinti). Bantli secenekte sinirlar atlaslardaki gibi
// (USGS Kuzey Amerika aylik yagis 25/50/100/150/200 mm, IRI ±10/25/50/100… mm/ay).
// Aralik Dunyam'a gore (6 Aralik, sahibi: "bizim dunyaya daha uygun bir araliga getirelim"): kara alanin %1-99'u
// aylik sicaklikta -25..26 °C, yillikta -15..25 °C; yagisin %95'i ayda 260, yilda 2480 mm altinda. Gercek Dunya
// uygulamasi da ayni araliga cekildi (orada Sibirya kisi ve Sahra yazi uca yapisir).
const OLCEK = {
  sicaklik: {ay: {lo:-30, hi:30, et:[-30,-15,0,15,30],       bant:[-20,-10,0,10,20]},
             yil:{lo:-20, hi:30, et:[-20,-10,0,10,20,30],    bant:[-10,0,10,20]}},
  yagis:    {ay: {kok:300,  et:[0,25,100,200,300],         bant:[10,25,50,100,200]},
             yil:{kok:3000, et:[0,250,1000,2000,3000],     bant:[250,500,1000,2000]}},
};
// deger -> rampa konumu (0..1), olcegin uclarinda kelepce
const olcekQ = (o, v) => Math.max(0, Math.min(1, o.kok ? Math.sqrt(Math.max(v, 0)/o.kok) : (v - o.lo)/(o.hi - o.lo)));
// bantliyken degerin bandinin rampa konumu (bant sinirlarinin q ortasi); sinirlar disi uclar olcegin ucu
function bantQ(o, v){ const b = o.bant; let k = 0; while(k < b.length && v >= b[k]) k++;
  const a = k ? olcekQ(o, b[k-1]) : 0, z = k < b.length ? olcekQ(o, b[k]) : 1; return (a + z)/2; }
// lejant: surekli rampa ya da bant sinirlarinda keskin duraklar
function olcekLejant(o, dur, bant, fmt, birim){
  let serit = cssRampa(dur);
  if(bant){ const q = [0, ...o.bant.map(v => olcekQ(o, v)), 1], par = [];
    for(let k=0;k<q.length-1;k++){ const c = css(rampa(dur, (q[k]+q[k+1])/2)); par.push(`${c} ${(q[k]*100).toFixed(2)}% ${(q[k+1]*100).toFixed(2)}%`); }
    serit = `linear-gradient(90deg,${par.join(",")})`; }
  const deg = bant ? [...new Set([o.kok ? 0 : o.lo, ...o.bant, o.kok || o.hi])] : o.et;
  return {serit, birim, etiket: deg.map(v => ({x: olcekQ(o, v), t: fmt(v)}))}; }
// Arazi: yuzdelik degil MUTLAK metre duraklari (hipsometrik renk)
const ARAZI_DURAK = [[0,"#3c6446"],[200,"#557a4a"],[500,"#7d8a52"],[900,"#9c9160"],[1500,"#a3815c"],
                     [2500,"#8a6a55"],[3500,"#827a74"],[4500,"#aeb0b0"],[6000,"#e6e8e8"]];
// Deniz (3 Aralık, sahibi: "deniz derinlik ile birlikte"): Gerçek Dünya'nın deniz renkleri (gercek/uret/zemin.py):
// sığ, orta, derin üç durak, derinliğin logaritmasıyla; tropikte turkuaza, yüksek enlemde griye kayar; kıyıda
// ince köpük; taban gölgesi zayıf. Derinlik tektonik/derinlik.py'den (sahibin haritasında deniz tabanı yok).
// Kutu dışı ve derinlik dosyası yoksa derin ton.
const OKYANUS_KIYI = "#11232c", OKYANUS_DERIN = "#070f16";

const hex = h => [parseInt(h.slice(1,3),16), parseInt(h.slice(3,5),16), parseInt(h.slice(5,7),16)];
function rampa(dur, t){ t = Math.max(0, Math.min(1, t));
  const x = t*(dur.length-1), i = Math.min(dur.length-2, Math.floor(x)), f = x-i, a = hex(dur[i]), b = hex(dur[i+1]);
  return [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f]; }
function araziRenk(m){ const d = ARAZI_DURAK;
  if(m <= d[0][0]) return hex(d[0][1]);
  for(let i=1;i<d.length;i++) if(m <= d[i][0]){ const f=(m-d[i-1][0])/(d[i][0]-d[i-1][0]), a=hex(d[i-1][1]), b=hex(d[i][1]);
    return [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f]; }
  return hex(d[d.length-1][1]); }
const css = c => `rgb(${c[0]|0},${c[1]|0},${c[2]|0})`;
const eksi = v => String(v).replace("-", "\u2212");   // tipografik eksi
// uretim damgasi: yeni veride UTC ("...T19:24Z"), telefonun saatine cevrilir.
// Once makinenin yerel saatiydi: GitHub'da UTC, masaustunde TSI, ayirt
// edilemiyordu (gece denetimi). Eski bicim oldugu gibi gosterilir.
const tarih = u => { const d = /T\d\d:\d\dZ$/.test(u||"") ? new Date(u) : null;
  return d && !isNaN(d) ? d.toLocaleString("tr-TR", {day:"numeric", month:"long", year:"numeric", hour:"2-digit", minute:"2-digit"}) : u; };
// Turkce ondalik virgul. Lejant ve deniz karti virgul, sinif paylari,
// koordinatlar ve uret.py'den gelen metinler nokta yaziyordu (gece denetimi).
const virgul = v => String(v).replace(/(\d)\.(?=\d)/g, "$1,");
const cssRampa = dur => `linear-gradient(90deg,${dur.join(",")})`;

function b64(s){ const bin = atob(s), o = new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++) o[i] = bin.charCodeAt(i); return o; }
function bitAc(by, n){ const o = new Uint8Array(n);
  for(let i=0;i<n;i++) o[i] = (by[i>>3] >> (7-(i&7))) & 1; return o; }
// uret.py kodla() ile ayni: bayt 1..255, olcek "kok" ise karesi alinir
const kodCoz = (k, b) => { const x = (b-1)/254; return k.lo + (k.kok ? x*x : x)*(k.hi-k.lo); };

function bildir(msg, ms=3200){ const t=$("#bildirim"); t.textContent=msg; t.hidden=false;
  clearTimeout(bildir._z); bildir._z=setTimeout(()=>{ t.hidden=true; }, ms); }

const AYAR_ANAHTAR = "dunyam-ayar";
const ayar = Object.assign({kabartma:true, kabartmaKaynak:"bir", piksel:false, izgara:true, bant:false,
  ayrinti:true, dolZemin:"sst", akim:"ruzgar", parcacik:false, sicMod:"ort", deniz:true, su:true, suKol:"ana", araziMod:"yukseklik", tarimSu:"sulamali", tarimMod:"sistem", hayvanOku:"sayi", insanOku:"kisi", kayaMod:"ana", madenMod:"il", tehlikeMod:"birlesik", ulasimGor:"sure", ulasimArac:"yaya", ulasimAy:3, levhaMod:"levha", bitkiMod:"biyom", gorunumMod:"dogal"},
  (()=>{ try{ return JSON.parse(localStorage.getItem(AYAR_ANAHTAR)) || {}; }catch(_){ return {}; } })());
// Dolasim: iki ayri gosterim (Gercek Dunya gibi): ruzgar ya da akinti. Akinti hep deniz sicakligi zemininde.
const dolZ = () => ayar.akim === "akinti" ? "sst" : ayar.dolZemin;
// Eylul 2026: birlesik kabartma varsayilan oldu. Eski surumde "editor"
// kaydedilmis telefonlar bir kez birlesige gecer; sonra secim kullanicinin.
if(ayar.kabSurum !== 2){ if(ayar.kabartmaKaynak === "editor") ayar.kabartmaKaynak = "bir"; ayar.kabSurum = 2; }
if(ayar.araziMod === "yasam") ayar.araziMod = "bitki";   // yaşanabilirlik katmanı kaldırıldı (2 Aralık); eski ayar Bitki örtüsüne düşer
// Arayüz yenileme, 1. aşama (2 Aralık, sahibi seçti): piksel görünüm ve enlem/boylam ızgarası
// kalktı; Sıcaklık haritası Ortalama/Gündüz/Gece, ayın tipik tepesi ve dibi yalnız kartta.
// Eski kayıtlı ayarlar buraya düşer.
ayar.piksel = false; ayar.izgara = false;
if(ayar.sicMod === "tepe" || ayar.sicMod === "dip") ayar.sicMod = "ort";
const KABARTMA = {bir: "data/kabartma_bir.jpg", editor: "data/kabartma.jpg", gri: "data/kabartma_gri.jpg"};
if(!KABARTMA[ayar.kabartmaKaynak]) ayar.kabartmaKaynak = "bir";
const ayarYaz = () => { try{ localStorage.setItem(AYAR_ANAHTAR, JSON.stringify(ayar)); }catch(_){} };

// GL dokusu telefonun MAX_TEXTURE_SIZE'ını aşarsa tuvalde küçültülür (2 Aralık'tan beri dokular
// ~3900 piksel; eski telefonlarda sınır 4096'nın altında olabilir). yumusak=false: sınıf kodu gibi
// en yakın örneklenmesi gereken doku
const boyAl = d => [d.naturalWidth || d.width, d.naturalHeight || d.height];
function dokuSigdir(im, enBuyuk, yumusak = true){
  if(!im || !enBuyuk || Math.max(im.naturalWidth || im.width, im.naturalHeight || im.height) <= enBuyuk) return im;
  const w0 = im.naturalWidth || im.width, h0 = im.naturalHeight || im.height, f = enBuyuk / Math.max(w0, h0);
  const c = document.createElement("canvas"); c.width = Math.floor(w0*f); c.height = Math.floor(h0*f);
  const g = c.getContext("2d"); g.imageSmoothingEnabled = yumusak; g.drawImage(im, 0, 0, c.width, c.height); return c;
}
/* Görsel bir kez indirilir (im.blob) ve en çok bir kez çözülür (29 Aralık, sahibi: "uygulamanın tamamının optimizasyonunu
   elden geçir"). coz: "bit" = GPU'ya gidecek görsel: ImageBitmap (im.bit) ana iş parçacığının dışında çözülür. <img> doğrudan
   verilince WebGL onu ana işte YENİDEN çözüyordu: açılışta CPU x4'te 2,1 sn donma, doku.png iki kez. true = tuvale çizilecek
   görsel. false = çözülmez: katman görselini işçi zaten blob'dan kendisi çözer, buradaki çözüm boşa giderdi. */
async function resimYukle(src, coz = true){
  const r = await fetch(src); if(!r.ok) throw new Error(src+" okunamadı");
  const blob = await r.blob(), im = new Image(); im.decoding = "async"; im.blob = blob;
  await new Promise((ok, hata) => { im.onload = ok; im.onerror = () => hata(new Error(src+" okunamadı")); im.src = URL.createObjectURL(blob); });
  if(coz === "bit" && window.createImageBitmap) im.bit = await createImageBitmap(blob, {colorSpaceConversion: "none", premultiplyAlpha: "none"}).catch(() => null);
  if((coz === "bit" && !im.bit) || coz === true || !isci) await im.decode?.().catch(() => {});
  return im;
}
const cizilir = im => im && im.bit || im;                                  // tuvale ya da GPU'ya verilecek kaynak
const bitBirak = im => { if(im && im.bit){ im.bit.close(); im.bit = null; } };   // çözülmüş kopya (piksel başına 4 bayt) geri verilir

/* ================================================================ veri */
function veriHazirla(J){
  const R = J.data.regions.global, W = R.w, H = R.h, N = W*H;
  const land = bitAc(b64(R.land), N);
  const kop = b64(R.fields.koppen.model);
  const alan = k => ({lo:R.fields[k].lo, hi:R.fields[k].hi, kok:R.fields[k].olcek==="kok", a:b64(R.fields[k].model)});
  const tyil = alan("temp_yil"), pyil = alan("prec_yil");
  const ek = {lo:R.elev.lo, hi:R.elev.hi, kok:false};
  const eb = b64(R.elev.data), elev = new Float32Array(N);
  for(let i=0;i<N;i++) elev[i] = kodCoz(ek, eb[i]);

  // kara sirasi: uret.py aylik veriyi kara hucrelerini satir sirasiyla paketler
  const karaSira = new Int32Array(N).fill(-1); let n = 0;
  for(let i=0;i<N;i++) if(land[i]) karaSira[i] = n++;
  const A = R.aylik;
  if(!A || A.n !== n) throw new Error("aylık veri eksik ya da kara sayısıyla uyuşmuyor");
  const Tk = {lo:A.T.lo, hi:A.T.hi, kok:A.T.olcek==="kok"}, Pk = {lo:A.P.lo, hi:A.P.hi, kok:A.P.olcek==="kok"};
  const Tm = b64(A.T.data), Pm = b64(A.P.data);

  // okyanus hucresine en yakin kara hucresi (cok kaynakli BFS). Alanlar kiyida
  // cift dogrusal aradegerlenirken okyanus degeri karaya sizmasin diye
  // okyanus hucreleri en yakin karanin degeriyle doldurulur.
  const yakin = new Int32Array(N).fill(-1), kuyruk = new Int32Array(N); let bas=0, son=0;
  for(let i=0;i<N;i++) if(land[i]){ yakin[i]=i; kuyruk[son++]=i; }
  while(bas<son){ const i=kuyruk[bas++], x=i%W, y=(i/W)|0;
    if(x>0 && yakin[i-1]<0){ yakin[i-1]=yakin[i]; kuyruk[son++]=i-1; }
    if(x<W-1 && yakin[i+1]<0){ yakin[i+1]=yakin[i]; kuyruk[son++]=i+1; }
    if(y>0 && yakin[i-W]<0){ yakin[i-W]=yakin[i]; kuyruk[son++]=i-W; }
    if(y<H-1 && yakin[i+W]<0){ yakin[i+W]=yakin[i]; kuyruk[son++]=i+W; } }

  const enlem = y => R.bounds[3] - (y+0.5)*(R.bounds[3]-R.bounds[1])/H;
  const agirlik = new Float32Array(H); for(let y=0;y<H;y++) agirlik[y] = Math.cos(enlem(y)*Math.PI/180);

  const ayDegerleri = (enc, ham) => { const o=[]; for(let m=0;m<12;m++){ const a=new Float32Array(n);
      for(let j=0;j<n;j++) a[j]=kodCoz(enc, ham[m*n+j]); o.push(a); } return o; };
  const tAy = ayDegerleri(Tk, Tm), pAy = ayDegerleri(Pk, Pm);
  const karaDeger = f => { const a=new Float32Array(n); for(let i=0;i<N;i++) if(land[i]) a[karaSira[i]]=kodCoz(f, f.a[i]); return a; };
  const tYil = karaDeger(tyil), pYil = karaDeger(pyil);

  return { kar: null, J, R, W, H, N, B:R.bounds, land, kop, tyil, pyil, elev, karaSira, n, Tk, Pk, Tm, Pm, tAy, pAy, tYil, pYil,
    dol: null, akintilar: R.akintilar || [],
    yakin, agirlik, enlem,
    doku: R.doku, KCODE: J.data.koppen_code, KNAME: J.data.koppen_names };
}

/* Dolasim: uret.py dolasim.png'si (12 ay alt alta; R,G = ruzgar u,v; B = deniz
   yuzeyi sicakligi) kaba bir gridde. Buradan m/s ve C olarak acilir; "yil"
   (-1) 12 ayin ortalamasi. */
function dolasimHazirla(D, resim, akResim){
  const k = D.R.dolasim; if(!k || !resim) return null;
  const cv = document.createElement("canvas"); cv.width = k.w; cv.height = k.h*12;
  const c = cv.getContext("2d"); c.drawImage(resim, 0, 0);
  const px = c.getImageData(0, 0, k.w, k.h*12).data, n = k.w*k.h;
  const ay = (kanal, f) => { const o = []; for(let m=0;m<13;m++) o.push(new Float32Array(n));
    for(let m=0;m<12;m++) for(let j=0;j<n;j++){ const v = f(px[(m*n + j)*4 + kanal]); o[m][j] = v; o[12][j] += v/12; }
    return o; };
  const ruz = b => (b-128)/127*k.ruzgar_ust, sic = b => k.sst_lo + (b-1)/254*(k.sst_hi-k.sst_lo);
  const u = ay(0, ruz), v = ay(1, ruz);
  // hiz: aylik vektorlerin buyuklugu (yillik: 12 ayin hizlarinin ortalamasi,
  // ortalama vektorun boyu degil; zit mevsimler birbirini silmesin)
  const hiz = []; for(let m=0;m<13;m++) hiz.push(new Float32Array(n));
  for(let m=0;m<12;m++) for(let j=0;j<n;j++){ const h = Math.hypot(u[m][j], v[m][j]); hiz[m][j] = h; hiz[12][j] += h/12; }
  let hizUst = 0; for(let m=0;m<12;m++) for(let j=0;j<n;j++) hizUst = Math.max(hizUst, hiz[m][j]);
  // akinti.png (uret.py, akinti_alan.py): kendi izgarasi (~0.5°, akinti_w x akinti_h); R,G = yuzey akintisi u,v;
  // B = 255 deniz. Yil: ortalama vektor
  let au = null, av = null, akDeniz = null;
  const akIz = {w: k.akinti_w || k.w, h: k.akinti_h || k.h, blok: k.akinti_blok || k.blok};
  if(akResim && k.akinti_ust){ const c2 = document.createElement("canvas"), n = akIz.w*akIz.h; c2.width = akIz.w; c2.height = akIz.h*12;
    const g2 = c2.getContext("2d"); g2.drawImage(akResim, 0, 0); const q = g2.getImageData(0, 0, akIz.w, akIz.h*12).data;
    const ak = kanal => { const o = []; for(let m=0;m<13;m++) o.push(new Float32Array(n));
      for(let m=0;m<12;m++) for(let j=0;j<n;j++){ const v = (q[(m*n + j)*4 + kanal]-128)/127*k.akinti_ust; o[m][j] = v; o[12][j] += v/12; }
      return o; };
    au = ak(0); av = ak(1); akDeniz = new Uint8Array(n); for(let j=0;j<n;j++) akDeniz[j] = q[j*4+2] > 127 ? 1 : 0; }
  return {...k, u, v, hiz, hizUst: Math.ceil(hizUst), sst: ay(2, sic), au, av, akDeniz, akIz};
}
// kaba griddeki alani ince hucre koordinatinda (x, y: hucre birimi) cift dogrusal oku
function dolOrnek(D, a, x, y, iz){
  const k = iz || D.dol, f = k.blok, gx = Math.max(0, Math.min(k.w-1.001, (x+0.5)/f - 0.5)),
        gy = Math.max(0, Math.min(k.h-1.001, (y+0.5)/f - 0.5)), x0 = gx|0, y0 = gy|0, fx = gx-x0, fy = gy-y0, i = y0*k.w + x0;
  return (a[i]*(1-fx) + a[i+1]*fx)*(1-fy) + (a[i+k.w]*(1-fx) + a[i+k.w+1]*fx)*fy;
}
/* Su: data/su.json (su/disa.py). Koordinatlar 0.01° tamsayı, fark kodlu;
   debi 10·log10(Q). Kol kademesi 1 (büyük ana kollar) .. 4 (küçük dereler). */
function suHazirla(S){
  if(!S || !S.nehirler) return null;
  const coz = kod => { const n = kod.length/2, a = new Float32Array(kod.length); let x = 0, y = 0;
    for(let i=0;i<n;i++){ x += kod[2*i]; y += kod[2*i+1]; a[2*i] = x/100; a[2*i+1] = y/100; } return a; };
  const kutu = a => { let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
    for(let i=0;i<a.length;i+=2){ x0=Math.min(x0,a[i]); x1=Math.max(x1,a[i]); y0=Math.min(y0,a[i+1]); y1=Math.max(y1,a[i+1]); }
    return [x0,y0,x1,y1]; };
  // Egriler bir kez, boylam/enlem uzayinda Path2D olarak kurulur; her karede
  // yalniz donusumle cizilir (her karede kurmak "butun kollar"da kaydirmayi
  // telefonda kare basina ~250 ms yavaslatiyordu, CPU x4 olcumu). Kol,
  // taban kalinligi ayni kalan parcalara bolunur (kalinlik debiyle artar).
  // kalinlik debinin karekokuyle (2 Aralik, 4. asama; once logaritmayla, buyuk ve kucuk kol
  // az ayrisiyordu): akarsu genisligi debinin ~0.5 kuvvetiyle artar (hidrolik geometri;
  // Britannica: us nehirden nehre degisir, yaklasik). 50 m3/s ~0.6 px, 2.000 ~1.3, 20.000 ~3 px
  const tabanK = q => Math.max(0.35, 0.25 + 1.7*Math.pow(Math.max(q, 0)/20000, 0.75));   // 3 Aralık: ince (sahibi: "nehirler çok kalın"); önce 0.45 + 2.6
  const nehirler = S.nehirler.map((n, i0) => { const p = coz(n.p), m = p.length/2;
    const q = Float32Array.from(n.q, v => Math.pow(10, v/10)), parcalar = [];
    const x = i => p[2*i], y = i => p[2*i+1];
    let yol = null, gen = -1;
    for(let i=0;i<m-1;i++){ const g = Math.round(tabanK(q[Math.min(i+1, m-1)])*6)/6;
      if(g !== gen){ yol = new Path2D(); yol.moveTo(x(i), y(i)); gen = g; parcalar.push([g, yol]); }
      const i0 = Math.max(0, i-1), i3 = Math.min(m-1, i+2);
      yol.bezierCurveTo(x(i) + (x(i+1)-x(i0))/6, y(i) + (y(i+1)-y(i0))/6,
        x(i+1) - (x(i3)-x(i))/6, y(i+1) - (y(i3)-y(i))/6, x(i+1), y(i+1)); }
    return {k:n.k, p, q, parcalar, kutu:kutu(p), Q:n.Q, L:n.L, r:n.r || null, y:n.y || null, i0}; });
  // kalın kollar üstte kalsın: önce küçük kademeler çizilir
  nehirler.sort((a, b) => b.k - a.k || a.Q - b.Q);
  const golYolu = a => { const n = a.length/2, yol = new Path2D();
    yol.moveTo((a[0]+a[2*(n-1)])/2, (a[1]+a[2*(n-1)+1])/2);
    for(let i=0;i<n;i++){ const j = (i+1)%n; yol.quadraticCurveTo(a[2*i], a[2*i+1], (a[2*i]+a[2*j])/2, (a[2*i+1]+a[2*j+1])/2); }
    yol.closePath(); return yol; };
  const goller = S.goller.map(g => { const c = g.c.map(coz), yol = new Path2D();
    for(const a of c) yol.addPath(golYolu(a));
    return {...g, c, yol, kutu: kutu(Float32Array.from(c.flatMap(a => [...a])))}; });
  // deltalar: ağızda yelpaze gibi açılan kollar (su/delta.py). Kademe:
  // nehir baskın 1, yay biçimli 2, küçük 3 (ana kollarla aynı seyreltme)
  const deltalar = (S.deltalar || []).map(d => { const c = d.c.map(coz);
    const yollar = c.map(p => { const m = p.length/2, yol = new Path2D(), x = i => p[2*i], y = i => p[2*i+1];
      yol.moveTo(x(0), y(0));
      for(let i=0;i<m-1;i++){ const i0 = Math.max(0, i-1), i3 = Math.min(m-1, i+2);
        yol.bezierCurveTo(x(i) + (x(i+1)-x(i0))/6, y(i) + (y(i+1)-y(i0))/6, x(i+1) - (x(i3)-x(i))/6, y(i+1) - (y(i3)-y(i))/6, x(i+1), y(i+1)); }
      return yol; });
    const k = /^nehir/.test(d.tur) ? 1 : /^yay/.test(d.tur) ? 2 : 3;
    return {...d, c, k, yollar, g: tabanK(d.q / Math.pow(c.length, 0.8)), kutu: kutu(Float32Array.from(c.flatMap(a => [...a])))}; });   // c çözülmüş (nehirVeriKur okur)
  const kol = []; for(const n of nehirler) kol[n.i0] = n;     // su.json sırasıyla (ulaşım nehir ağı kol numarası)
  return {nehirler, goller, deltalar, kol};
}

/* Tektonik: data/tektonik.json ve data/levha.png (tektonik/uygulama.py).
   Sınırlar ve volkan kuşakları 0.01° fark kodlu; levha.png harita kutusuna
   kırpılmış levha kimliği (gri ton = kimlik). */
const LEVHA_RENK = {1:[201,166,107], 2:[217,140,95], 3:[181,138,216], 4:[224,192,96], 5:[111,179,160], 6:[224,122,138],
  7:[143,191,90], 8:[91,143,214], 9:[79,176,198], 10:[122,127,208], 11:[76,120,168], 12:[154,184,200], 13:[138,160,184]};
// okyanus tabanı yaşı (My) rampası: genç kırmızı, yaşlı mor (taban yaşı haritalarının yaygın sırası)
const TABAN_RAMPA = [[0,[205,45,45]],[20,[236,128,52]],[50,[236,206,84]],[80,[124,190,96]],[120,[70,168,190]],[170,[62,104,200]],[230,[112,64,162]]];
const BATIK_RENK = [158,136,104];
function tabanRenk(v){ if(v >= 254) return v === 254 ? BATIK_RENK : null; let i = 1; while(i < TABAN_RAMPA.length-1 && v > TABAN_RAMPA[i][0]) i++;
  const [a, ra] = TABAN_RAMPA[i-1], [b, rb] = TABAN_RAMPA[i], t = Math.max(0, Math.min(1, (v-a)/(b-a))); return ra.map((x, k) => Math.round(x + (rb[k]-x)*t)); }
// gri tonlu kimlik görüntüsünü boyalı tuvale ve kimlik dizisine çevirir (renk(k) -> [r,g,b] ya da null; alfa(x, y) isteğe
// bağlı). Renk 256'lık tablodan. Gösterilen tuval okuma tuvalinden ayrı: willReadFrequently'li tuval GPU'da durmaz, her
// çizimde yeniden yüklenirdi.
function kimlikTuvali(im, renk, alfa){
  const w = im.naturalWidth, h = im.naturalHeight, ok = document.createElement("canvas");
  ok.width = w; ok.height = h; const c = ok.getContext("2d", {willReadFrequently:true}); c.drawImage(cizilir(im), 0, 0);
  const px = c.getImageData(0, 0, w, h), P = new Uint32Array(px.data.buffer), kim = new Uint8Array(w*h), tab = new Uint32Array(256);
  for(let k=0;k<256;k++){ const r = renk(k); if(r) tab[k] = (255 << 24 | r[2] << 16 | r[1] << 8 | r[0]) >>> 0; }
  for(let i=0;i<w*h;i++){ const k = P[i] & 255; kim[i] = k; P[i] = tab[k]; }
  if(alfa) alfa(px.data, w, h);
  ok.width = ok.height = 0; const cv = document.createElement("canvas"); cv.width = w; cv.height = h; cv.getContext("2d").putImageData(px, 0, 0);
  return {cv, kim, w, h};
}
function tektHazirla(T, im, blokIm, tabanIm, alfa){
  if(!T || !im) return null;
  const coz = kod => { const n = kod.length/2, a = new Float32Array(kod.length); let x = 0, y = 0;
    for(let i=0;i<n;i++){ x += kod[2*i]; y += kod[2*i+1]; a[2*i] = x/100; a[2*i+1] = y/100; } return a; };
  const kutu = a => { let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
    for(let i=0;i<a.length;i+=2){ x0=Math.min(x0,a[i]); x1=Math.max(x1,a[i]); y0=Math.min(y0,a[i+1]); y1=Math.max(y1,a[i+1]); }
    return [x0,y0,x1,y1]; };
  const yolKur = (a, kapat) => { const y = new Path2D(); y.moveTo(a[0], a[1]);
    for(let i=2;i<a.length;i+=2) y.lineTo(a[i], a[i+1]); if(kapat) y.closePath(); return y; };
  const sinirlar = T.sinirlar.map(s => { const p = coz(s.p); return {...s, p, yol: yolKur(p), kutu: kutu(p)}; });
  const kusaklar = T.kusaklar.map(k => { const on = coz(k.on), arka = coz(k.arka), n = on.length/2;
    // kuşak alanı: cephe boyunca git, arka çizgiden geri dön
    const alan = new Float32Array(on.length*2); alan.set(on);
    for(let i=0;i<n;i++){ alan[on.length + 2*i] = arka[2*(n-1-i)]; alan[on.length + 2*i+1] = arka[2*(n-1-i)+1]; }
    return {...k, on, alanYol: yolKur(alan, true), onYol: yolKur(on), kutu: kutu(alan)}; });
  const yariklar = T.yariklar.map(r => { const p = coz(r.p); return {...r, p, kutu: kutu(p)}; });
  // boyalı tuvaller ve kimlik dizileri ilk istekte, bir kez (açılışı CPU x4'te ~1,2 sn tutuyordu; boşta ısıtılır)
  const tembel = (g, renk, a) => { let t = null; return () => t || (t = kimlikTuvali(g, renk, a)); };
  const K = T.kesit, lv = tembel(im, k => LEVHA_RENK[k], (d, w, h) => alfa(d, w, h, K));
  const levhaAt = (lon, lat) => { const {w, h, kim} = lv(), x = Math.floor((lon-K[0])/(K[2]-K[0])*w), y = Math.floor((K[3]-lat)/(K[3]-K[1])*h);
    return x < 0 || y < 0 || x >= w || y >= h ? 0 : kim[y*w + x]; };
  // kabuk blokları ve okyanus tabanı yaşı (18 Aralık; eski veride yok): aynı kesitte, tuval çözünürlüğünde
  const BK = T.blok_kesit, bl = blokIm && T.bloklar ? tembel(blokIm, k => T.bloklar[k] && T.bloklar[k].renk) : null,
    tb = tabanIm && BK ? tembel(tabanIm, tabanRenk) : null;
  const ornek = (tm, lon, lat) => { if(!tm) return null; const t = tm(), x = Math.floor((lon-BK[0])/(BK[2]-BK[0])*t.w), y = Math.floor((BK[3]-lat)/(BK[3]-BK[1])*t.h);
    return x < 0 || y < 0 || x >= t.w || y >= t.h ? null : t.kim[y*t.w + x]; };
  return {levhalar: T.levhalar, siniflar: T.siniflar, sinirlar, kusaklar, yariklar, tuval: () => lv().cv, kesit: K, levhaAt,
    bloklar: T.bloklar || {}, blokKesit: BK, blokTuval: bl && (() => bl().cv), tabanTuval: tb && (() => tb().cv),
    blokAt: (lon, lat) => ornek(bl, lon, lat), tabanAt: (lon, lat) => ornek(tb, lon, lat)};
}

const PUSULA = ["kuzeyden","kuzeydoğudan","doğudan","güneydoğudan","güneyden","güneybatıdan","batıdan","kuzeybatıdan"];
// ruzgar geldigi yonle adlandirilir: akis guneye ise "kuzeyden"
const nereden = (u, v) => PUSULA[Math.round(((Math.atan2(-u, -v)*180/Math.PI) + 360) % 360 / 45) % 8];
const YONE = ["kuzeye","kuzeydoğuya","doğuya","güneydoğuya","güneye","güneybatıya","batıya","kuzeybatıya"];
const YONDE = ["kuzeyde","kuzeydoğuda","doğuda","güneydoğuda","güneyde","güneybatıda","batıda","kuzeybatıda"];
// Beaufort olcegi (m/s alt sinirlari, WMO)
const BFT = [0.5, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7];
const beaufort = v => BFT.filter(e => v >= e).length;
const BFT_AD = ["sakin","esinti","hafif rüzgâr","tatlı rüzgâr","mutedil rüzgâr","sert rüzgâr","kuvvetli rüzgâr","fırtınamsı rüzgâr","fırtına","kuvvetli fırtına","tam fırtına","şiddetli fırtına","kasırga"];
// isaretli aylari ardisik araliklar olarak yaz ("Ara–Şub, Tem"), yil sonundan basa sarar
/* Kartın satırları katman açık olmasa da okunur (Yaşam sekmesi dört katmanı birden
   gösterir): veri görselinin tek pikseli 1x1 tuvale çizilip okunur; büyük okuma
   tuvali kurulmaz. Veri görselleri RGB, saydamlık yok: değerler bozulmaz. */
const pkC = (() => { const c = document.createElement("canvas"); c.width = c.height = 1; return c.getContext("2d", {willReadFrequently:true}); })();
function pikselOku(im, x, y){ if(im.oku) return im.oku(x, y); pkC.clearRect(0, 0, 1, 1); pkC.drawImage(cizilir(im), x, y, 1, 1, 0, 0, 1, 1); return pkC.getImageData(0, 0, 1, 1).data; }

/* Görsel işçisi (28 Aralık, sahibi: "sürüklerken, zoom yaparken takılıyor. Hızlı sürükleyip uzaktaki bir yere basınca da
   donuyor"). Büyük görseller ayrı iş parçacığında çözülür: ana işte çözmek ve okumak CPU x4'te 120-340 ms'lik donmalardı.
   "dizi": 8 bitlik doku dizisi (indeksle ile aynı çıktı). "karo": kartın veri görseli, 16 piksellik karolar; tek renkli
   karo tek değer, ötekiler paletle 16 bit (65.536 renkten çoksa üç bayt). Dokuz görsel ~55 MB; tarayıcının çözülmüş
   kopyasına (~200 MB, bellekten düşünce her dokunuşta yeniden çözülüyordu) gerek kalmaz. İşçi yoksa eski yol koşar. */
function isciGovde(){
  const ac = async (b, w, h) => { const m = b instanceof ImageBitmap ? b : await createImageBitmap(b, {colorSpaceConversion: "none"}); w = w || m.width; h = h || m.height;
    const c = new OffscreenCanvas(w, h).getContext("2d", {willReadFrequently: true}); c.imageSmoothingEnabled = false; c.drawImage(m, 0, 0, w, h); m.close(); return {c, w, h}; };
  const dizi = ({c, w, h}, tur) => { const out = new Uint8Array(w*h), pal = new Uint8Array(1024), harita = new Map(); let n = 1;
    for(let y = 0; y < h; y += 128){ const d = c.getImageData(0, y, w, Math.min(128, h - y)).data;
      if(tur === "kar" || tur === "yuk") for(let i = 0, o = y*w; i < d.length; i += 4, o++) out[o] = d[i];
      else if(tur === "doku") for(let i = 0, o = y*w; i < d.length; i += 4, o++) out[o] = Math.min(d[i+2], 127) | (d[i] >= 128 ? 128 : 0);
      else for(let i = 0, o = y*w; i < d.length; i += 4, o++){ if(d[i+3] < 128) continue;
        const a = (d[i] << 16) | (d[i+1] << 8) | d[i+2]; let k = harita.get(a);
        if(k === undefined){ k = n < 256 ? n++ : 255; harita.set(a, k); if(k < 255 || n === 256) pal.set([d[i], d[i+1], d[i+2], 255], k*4); }
        out[o] = k; } }
    return [{v: out, pal, w, h}, [out.buffer, pal.buffer]]; };
  const karo = ({c, w, h}) => { const T = 16, kw = Math.ceil(w/T), kh = Math.ceil(h/T), yer = new Int32Array(kw*kh), tek = new Uint32Array(kw*kh), parca = []; let say = 0;
    for(let y = 0; y < kh; y++){ const yy = Math.min(T, h - y*T), d = new Uint32Array(c.getImageData(0, y*T, w, yy).data.buffer);
      for(let x = 0; x < kw; x++){ const xx = Math.min(T, w - x*T), a = d[x*T], i = y*kw + x; let ayni = true;
        for(let q = 0; q < yy && ayni; q++) for(let p = 0; p < xx; p++) if(d[q*w + x*T + p] !== a){ ayni = false; break; }
        tek[i] = a; if(ayni){ yer[i] = -1; continue; }
        const k = new Uint32Array(T*T); for(let q = 0; q < yy; q++) for(let p = 0; p < xx; p++) k[q*T + p] = d[q*w + x*T + p];
        yer[i] = say++; parca.push(k); } }
    const pal = new Map(); dis: for(const k of parca) for(const v of k){ if(!pal.has(v)){ if(pal.size === 65536) { pal.clear(); break dis; } pal.set(v, pal.size); } }
    let v, renk = null;
    if(pal.size || !say){ renk = new Uint32Array(pal.keys()); v = new Uint16Array(say*T*T); parca.forEach((k, j) => { for(let i = 0; i < 256; i++) v[j*256 + i] = pal.get(k[i]); }); }
    else { v = new Uint8Array(say*T*T*3); parca.forEach((k, j) => { for(let i = 0, o = j*768; i < 256; i++){ v[o++] = k[i]; v[o++] = k[i] >> 8; v[o++] = k[i] >> 16; } }); }
    return [{w, h, kw, yer, tek, v, renk}, [yer.buffer, tek.buffer, v.buffer, ...(renk ? [renk.buffer] : [])]]; };
  onmessage = async e => { const {blob, tur, w, h} = e.data;
    try{ const g = await ac(blob, w, h), [s, t] = tur === "karo" ? karo(g) : dizi(g, tur); postMessage(s, t); }catch(x){ postMessage({hata: String(x)}); } };
}
const isci = (() => { let w = null, bekleyen = null; const sira = [];
  if(!window.Worker || !window.OffscreenCanvas || !window.createImageBitmap) return null;
  const bitir = s => { const q = bekleyen; bekleyen = null; if(q) s && !s.hata ? q.ok(s) : q.hata(Error(s ? s.hata : "işçi")); adim(); };
  const adim = () => { if(bekleyen || !sira.length) return; const q = bekleyen = sira.shift();
    (q.blob ? Promise.resolve(q.blob) : fetch(q.src).then(r => { if(!r.ok) throw Error(q.src); return r.blob(); })).then(blob => {
      if(!w){ const u = URL.createObjectURL(new Blob([`(${isciGovde})()`], {type: "text/javascript"})); w = new Worker(u); w.onmessage = e => bitir(e.data); w.onerror = () => { w.terminate(); w = null; bitir(null); }; }
      w.postMessage({blob, tur: q.tur, w: q.w, h: q.h}, blob instanceof ImageBitmap ? [blob] : []); }).catch(e => bitir({hata: String(e)})); };
  return {ver: (src, tur, on, w, h, blob) => new Promise((ok, hata) => { const q = {src, tur, w, h, blob, ok, hata}; on ? sira.unshift(q) : sira.push(q); adim(); }),
    one: src => { const i = sira.findIndex(q => q.src === src); if(i > 0) sira.unshift(sira.splice(i, 1)[0]); }}; })();
// karolu görsel: Image yerine geçer (boyları ve oku); renkler belleğe ABGR sırasında (küçük uçlu) girer
function karoResim(k){ const {w, h, kw, yer, tek, v, renk} = k, ayir = a => [a & 255, (a >> 8) & 255, (a >> 16) & 255, a >>> 24];
  return {naturalWidth: w, naturalHeight: h, oku: (x, y) => { x |= 0; y |= 0; if(x < 0 || y < 0 || x >= w || y >= h) return [0, 0, 0, 0];
    const i = (y >> 4)*kw + (x >> 4), j = yer[i]; if(j < 0) return ayir(tek[i]);
    const o = j*256 + (y & 15)*16 + (x & 15); return renk ? ayir(renk[v[o]]) : [v[o*3], v[o*3+1], v[o*3+2], 255]; }}; }

// Türkçe ekler: "%59'u", "%62'si"; "Nisan'da", "Mart'ta"
function iyelik(n){ n = Math.round(n); const b = n % 10, o = Math.floor(n/10) % 10;
  const ek = n % 100 === 0 && n ? "ü" : b ? ["", "i", "si", "ü", "ü", "i", "sı", "si", "i", "u"][b] : ["", "u", "si", "u", "ı", "si", "ı", "i", "i", "ı"][o];
  return `${n}'${ek}`; }
const AY_DE = ["Ocak'ta","Şubat'ta","Mart'ta","Nisan'da","Mayıs'ta","Haziran'da","Temmuz'da","Ağustos'ta","Eylül'de","Ekim'de","Kasım'da","Aralık'ta"];
function aySirasi(b){ if(b.every(Boolean)) return "yıl boyu";
  let bas = b.findIndex(v => !v); const ara = [];
  for(let k=1;k<=12;k++){ const j = (bas+k)%12; if(b[j] && !b[(j+11)%12]) ara.push([j, j]); else if(b[j]) ara[ara.length-1][1] = j; }
  return ayListesi(ara.map(([a, z]) => a===z ? AYLAR[a] : `${AYLAR[a]}–${AYLAR[z]}`)); }
// "Mart, Haziran ve Ağustos–Eylül"
const ayListesi = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " ve " + a[a.length-1];


/* Kar: motor kar hesaplamaz; burada aylik ortalama sicaklik ve yagistan
   turetilir (aylik su dengesi modellerindeki kar kovasi). Yagisin kar payi
   KAR_ALT'ta 1, KAR_UST'te 0, arada dogrusal (aylik ORTALAMA sicaklik: +2
   derecelik bir ayda da karli gunler olur). Erime derece-gun: ayda
   ERIME mm su esdegeri / derece. Denge icin uc yil dondurulur. Sonuc su
   esdegeri mm; ORTU_ESIK (~3-5 cm kar) ay ortasinda asilirsa "ortu var". */
const KAR_ALT = -2, KAR_UST = 4, ERIME = 75, ORTU_ESIK = 10, YAGAR_ESIK = 5;
function karHesapla(tAy, pAy, n){
  const swe = [], kar = [];   // ay ortasi kar ortusu, ayda yagan kar (mm su)
  for(let m=0;m<12;m++){ swe.push(new Float32Array(n)); kar.push(new Float32Array(n)); }
  // kalici: kar hic erimiyor, yildan yila birikiyor (buzul). Orada kalinlik
  // yalniz dondurulen yil sayisina bagli, anlamsiz; kart "kalici" yazar.
  const ortu = new Uint8Array(n), yagar = new Uint16Array(n), ortuAy = new Uint16Array(n), kalici = new Uint8Array(n);
  for(let j=0;j<n;j++){ let s = 0, gecen = 0;
    for(let tur=0;tur<3;tur++){ for(let m=0;m<12;m++){ const T = tAy[m][j];
      const k = pAy[m][j]*Math.max(0, Math.min(1, (KAR_UST-T)/(KAR_UST-KAR_ALT)));
      const bas = s, M = ERIME*Math.max(0, T); s += k; s -= Math.min(s, M);
      // Ay ortasi: ay icinde yagis ve erime dogrusal. Once (bas+son)/2
      // aliniyordu; kar ayin basinda eriyip bitse de (son=0) bas buyukse ay
      // "ortulu" sayiliyordu: Moskova normallerinde 6 ay (gercekte ~4.5),
      // Nisan ortasinda 109 mm. Simdi Moskova 5 ay (gece denetimi).
      if(tur===2){ kar[m][j] = k; swe[m][j] = Math.max(0, bas + (k - M)/2); } }
      if(tur===1) gecen = s; }
    if(s > gecen + 1) kalici[j] = 1;
    for(let m=0;m<12;m++){
      if(swe[m][j] >= ORTU_ESIK){ ortu[j]++; ortuAy[j] |= 1<<m; }
      if(kar[m][j] >= YAGAR_ESIK) yagar[j] |= 1<<m; } }
  return {swe, kar, ortu, yagar, ortuAy, kalici};
}
// Kar alani ilk ihtiyacta kurulur. Acilista hesaplamak orta sinif telefonda
// (CPU 4 kat yavas) ~360 ms ekliyordu ve ilk ekran kar gostermiyor; baslat
// ilk kareden sonra bos zamanda cagirir, sekme ya da kart daha once isterse
// o an hesaplanir (gece denetimi).
function karAl(D){ return D.kar || (D.kar = karHesapla(D.tAy, D.pAy, D.n)); }
/* Gunluk sicaklik: gunduz (ortalama gunluk en yuksek), gece (ortalama gunluk
   en dusuk), ayin tipik tepesi ve dibi (her yil o ay gorulen en yuksek/en
   dusuk) ve ~30 yilda bir rekor. Motor yalniz aylik ortalama verir; bunlar
   ondan istatistiksel olarak turetilir (kar gibi, veri dosyasina girmez).
   Katsayilar 209 ABD istasyonunun 1991-2019 gunluk verisinden (CMU/GHCN-D)
   en kucuk karelerle; istasyon disarida birakilarak olculen hata: gunduz-gece
   farki 1.9, tepe 1.7, dip 1.35, rekor ~2 C. Girdiler motorun bildigi
   seyler: aylik yagis (kuru hava gece hizli sogur), yukseklik, kiyiya
   uzaklik, ayin gunes isinimi (gezegenin eksen egikligi ve yilindan), yillik
   sicaklik genligi (karasallik) ve ayin yillik ortalamadan sapmasi.
   Gezegenin gunu Dunya'dan farkliysa gunduz-gece farki sqrt(gun/24) ile
   olceklenir: yuzey sicakliginin gunluk salinimi donemin karekokuyle buyur
   (isinin toprakta yayilmasi). Dunyam'da 15 saat: fark %21 kucuk. Kalibrasyon
   ABD'nin 25-48K araligindan; tropikte ve cok yuksekte kaba bir tahmindir. */
/* Deniz dokusu (yalniz gorunus): okyanus hucrelerinde en yakin karaya
   uzaklik, iki gecisli pah (chamfer) donusumu, dogu-bati adimi cos(enlem)
   ile. 0..255 = 1 - exp(-km/700); kara 0. */
function denizUzak(D){
  const {W, H, N, B, land} = D, km = (B[3]-B[1])/H * (D.J.data.radius_km || 6371) * Math.PI/180;
  const d = new Float32Array(N).fill(1e9);
  for(let i=0;i<N;i++) if(land[i]) d[i] = 0;
  const cx = y => Math.max(0.05, Math.cos(D.enlem(y)*Math.PI/180));
  for(let y=0;y<H;y++){ const ax = cx(y), ac = Math.hypot(ax, 1);
    for(let x=0;x<W;x++){ const i = y*W+x; let v = d[i];
      if(x>0) v = Math.min(v, d[i-1]+ax);
      if(y>0){ v = Math.min(v, d[i-W]+1); if(x>0) v = Math.min(v, d[i-W-1]+ac); if(x<W-1) v = Math.min(v, d[i-W+1]+ac); }
      d[i] = v; } }
  for(let y=H-1;y>=0;y--){ const ax = cx(y), ac = Math.hypot(ax, 1);
    for(let x=W-1;x>=0;x--){ const i = y*W+x; let v = d[i];
      if(x<W-1) v = Math.min(v, d[i+1]+ax);
      if(y<H-1){ v = Math.min(v, d[i+W]+1); if(x<W-1) v = Math.min(v, d[i+W+1]+ac); if(x>0) v = Math.min(v, d[i+W-1]+ac); }
      d[i] = v; } }
  const o = new Uint8Array(N);
  for(let i=0;i<N;i++) o[i] = Math.round(255*(1 - Math.exp(-d[i]*km/700)));
  return o;
}

const GS = {dtr: [11.942, -1.117, 2.417, 1.071, 0.833], ehi: [0.848, 0.292, -0.246, -0.207, 0.228],
  elo: [2.832, 0.195, -0.198, 0.622, 0.015], rekS: [2.12, 0.34], rekC: [0.09, 0.73]};
function gunlukHazirla(D){
  const g = D.J.data.gezegen; if(!g) return null;
  const {W, H, N, n, land, karaSira, elev, tAy, pAy, B} = D;
  // kiyiya uzaklik (km): okyanustan kara hucrelerine 4 komsulu BFS
  const adim = (B[2]-B[0])/W * (D.J.data.radius_km || 6371) * Math.PI/180;
  const uz = new Float32Array(N).fill(-1), q = new Int32Array(N); let bas = 0, son = 0;
  for(let i=0;i<N;i++) if(!land[i]){ uz[i] = 0; q[son++] = i; }
  while(bas < son){ const i = q[bas++], x = i%W;
    for(const k of [x>0 ? i-1 : -1, x<W-1 ? i+1 : -1, i-W, i+W]) if(k >= 0 && k < N && uz[k] < 0){ uz[k] = uz[i] + 1; q[son++] = k; } }
  // ayin ortasinda gunluk ortalama atmosfer ustu gunes isinimi (W/m2), satir basina
  const Q = new Float32Array(H*12), egik = g.eksen_deg*Math.PI/180;
  for(let y=0;y<H;y++){ const f = D.enlem(y)*Math.PI/180;
    for(let m=0;m<12;m++){ const dec = egik*Math.sin(2*Math.PI*((m+0.5)*g.yil_gun/12 - g.ekinoks_gun)/g.yil_gun);
      const h0 = Math.acos(Math.max(-1, Math.min(1, -Math.tan(f)*Math.tan(dec))));
      Q[y*12+m] = 1361/Math.PI*(h0*Math.sin(f)*Math.sin(dec) + Math.cos(f)*Math.cos(dec)*Math.sin(h0)); } }
  const kk = new Float32Array(n), z = new Float32Array(n), A = new Float32Array(n), Tm = new Float32Array(n), satir = new Int32Array(n);
  for(let i=0;i<N;i++){ if(!land[i]) continue; const j = karaSira[i];
    kk[j] = 1 - Math.exp(-uz[i]*adim/150); z[j] = Math.max(0, elev[i])/1000; satir[j] = (i/W)|0;
    let lo = 1e9, hi = -1e9, t = 0; for(let m=0;m<12;m++){ const v = tAy[m][j]; lo = Math.min(lo, v); hi = Math.max(hi, v); t += v/12; }
    A[j] = hi - lo; Tm[j] = t; }
  const don = Math.sqrt(g.gun_saat/24), c = (v, a, b) => Math.max(a, Math.min(b, v));
  // j hucresi, m ayi: {gunduz, gece, tepe, dip, rekS, rekC}
  function ay(j, m){ const T = tAy[m][j], q2 = Q[satir[j]*12+m]/100, dT = T - Tm[j], k = GS;
    const dtr = c(k.dtr[0] + k.dtr[1]*Math.log(pAy[m][j]+5) + k.dtr[2]*z[j] + k.dtr[3]*kk[j] + k.dtr[4]*q2, 3, 22)*don;
    const ehi = c(k.ehi[0] + k.ehi[1]*A[j] + k.ehi[2]*dT + k.ehi[3]*kk[j] + k.ehi[4]*q2, 1, 14);
    const elo = c(k.elo[0] + k.elo[1]*A[j] + k.elo[2]*dT + k.elo[3]*kk[j] + k.elo[4]*q2, 1, 20);
    const gunduz = T + dtr/2, gece = T - dtr/2, tepe = gunduz + ehi, dip = gece - elo;
    return {gunduz, gece, tepe, dip, rekS: tepe + k.rekS[0] + k.rekS[1]*ehi, rekC: dip - k.rekC[0] - k.rekC[1]*elo}; }
  return {ay, don};
}
function gunlukAl(D){ return D.gunluk !== undefined ? D.gunluk : (D.gunluk = gunlukHazirla(D)); }
// ay maskesinden "Kasım–Mart" gibi bir aralik (yil donumunu asan dahil)
function ayAraligi(mask){
  if(!mask) return null; if(mask === 0xfff) return "bütün yıl";
  const var_ = m => (mask >> ((m+12)%12)) & 1, par = [];
  for(let m=0;m<12;m++) if(var_(m) && !var_(m-1)){ let e = m; while(var_(e+1)) e++; par.push([m, e%12, e-m+1]); }
  par.sort((a,b)=>b[2]-a[2]);
  return ayListesi(par.map(([a,b,u]) => u===1 ? AYLAR[a] : AYLAR[a]+"–"+AYLAR[b]));
}

/* Gosterilen alan: tam grid bayt dizisi + 256'lik renk tablosu + lejant. */
function gorunumKur(D, katman, donem, bant){
  const {N, yakin, karaSira, n} = D, a = new Uint8Array(N), lut = new Uint8Array(256*3);
  if(katman==="dolasim"){
    // deniz yuzeyi sicakligi; ince gride aradegerlenir, renk dogrusal
    // zemin: deniz yuzeyi sicakligi (yalniz okyanus) ya da ruzgar hizi (her yer)
    const k = D.dol, m = donem<0 ? 12 : donem, hizZ = dolZ()==="hiz";
    // sabit: deniz suyu -2..32 °C (Gercek Dunya ile ayni), ruzgar 0..20,8 m/s (9 bofor alt siniri); etiketler bofor sinirlarinda
    const alanD = hizZ ? k.hiz[m] : k.sst[m], lo = hizZ ? 0 : -2, hi = hizZ ? 20.8 : 32, dur = RAMPA[hizZ ? "ruzgar" : "sicaklik"];
    for(let i=0;i<N;i++) a[i] = Math.round(Math.max(0, Math.min(1, (dolOrnek(D, alanD, i%D.W, (i/D.W)|0)-lo)/(hi-lo)))*255);
    for(let b=0;b<256;b++) lut.set(rampa(dur, b/255).map(v=>(v*0.82)|0), b*3);
    const etiket = hizZ ? [[0,"0"],[3.4,"3 bf"],[8.0,"5 bf"],[13.9,"7 bf"],[20.8,"9 bf"]].map(([v,t])=>({x:v/hi, t}))
      : [-2,6,15,24,32].map(v=>({x:(v-lo)/(hi-lo), t:eksi(v)}));
    return {a, lut, olcek:{serit: cssRampa(dur), birim: hizZ ? "m/s" : "°C", etiket}};
  }
  if(katman==="kar"){
    // yil: kar ortusunun kac ay yerde kaldigi; ay: o ayin ortasinda yerde kar var mi (ortu esigi
    // ORTU_ESIK mm su). Gercek Dunya ile ayni (6 Aralik); kalinlik kartta. Bayt kodlamasi (kok olcek)
    // ince kar dokulariyla (doku.py) ortak oldugu icin degismedi, yalniz renk tablosu iki renk. Karsiz kara notr gri.
    const K = karAl(D), yil = donem<0, UST = 300;
    for(let i=0;i<N;i++){ const j = karaSira[yakin[i]];
      a[i] = yil ? Math.round(K.ortu[j]/12*255) : Math.round(Math.sqrt(Math.min(1, K.swe[donem][j]/UST))*255); }
    const esik = yil ? 255/24 : Math.sqrt(ORTU_ESIK/UST)*255;
    for(let b=0;b<256;b++) lut.set(b < esik ? [94,92,86] : yil ? rampa(RAMPA.kar, b/255).map(v=>v|0) : [232,238,243], b*3);
    if(!yil) return {a, lut, olcek:{serit:"linear-gradient(90deg,#5e5c56 0% 50%,#e8eef3 50% 100%)", birim: "", etiket:[{x:.25, t:"karsız"},{x:.75, t:"kar örtülü"}]}};
    const etiket = [0,3,6,9,12].map(m=>({x:m/12, t:String(m)}));
    return {a, lut, olcek:{serit:`linear-gradient(90deg,#5e5c56 0% ${(esik/2.55).toFixed(1)}%,${RAMPA.kar.join(",")})`,
      birim: "ay", etiket}};
  }
  if(katman==="arazi"){
    const ust = D.doku.yukseklik_ust;
    for(let i=0;i<N;i++){ const e=D.elev[yakin[i]]; a[i] = Math.round(Math.sqrt(Math.max(e,0)/ust)*255); }
    for(let b=0;b<256;b++){ const c=araziRenk((b/255)**2*ust); lut.set(c.map(v=>v|0), b*3); }
    const etiket=[0,500,1500,3000,6000].filter(m=>m<=ust*1.02);
    return {a, lut, olcek:{serit:`linear-gradient(90deg,${Array.from({length:24},(_,k)=>css(araziRenk((k/23)**2*ust))).join(",")})`,
      etiket: etiket.map(m=>({x:Math.sqrt(m/ust), t:m.toLocaleString("tr-TR")})), birim:"m"}};
  }
  if(katman==="sicaklik" && ayar.sicMod && ayar.sicMod!=="ort" && gunlukAl(D)) return gunlukGorunum(D, donem, bant, a, lut);
  const sic = katman==="sicaklik";
  const enc = donem<0 ? (sic ? D.tyil : D.pyil) : (sic ? D.Tk : D.Pk);
  const ham = donem<0 ? null : (sic ? D.Tm : D.Pm);
  for(let i=0;i<N;i++){ const j=yakin[i]; a[i] = ham ? ham[donem*n + karaSira[j]] : enc.a[j]; }
  const o = OLCEK[sic ? "sicaklik" : "yagis"][donem<0 ? "yil" : "ay"], dur = RAMPA[sic ? "sicaklik" : "yagis"];
  for(let b=1;b<256;b++){ const v = kodCoz(enc, b); lut.set(rampa(dur, bant ? bantQ(o, v) : olcekQ(o, v)).map(v=>v|0), b*3); }
  lut.set(lut.slice(3,6), 0);
  const birim = sic ? "°C" : (donem<0 ? "mm/yıl" : "mm");
  return {a, lut, olcek: olcekLejant(o, dur, bant, v => eksi(v.toLocaleString("tr-TR")), birim)};
}

// Sicaklik sekmesinde gunduz / gece / tepe / dip. Yillikta gunduz ve gece 12
// ayin ortalamasi; tepe yilin en sicak ayinin tepesi, dip en soguk ayin dibi.
// Renk olcegi ortalama katmaniyla ayni sabit olcek (OLCEK.sicaklik).
const SIC_MOD = {gunduz: "gündüz", gece: "gece", tepe: "ayın tipik tepesi", dip: "ayın tipik dibi"};
function gunlukGorunum(D, donem, bant, a, lut){
  const G = gunlukAl(D), mod = ayar.sicMod, {n, N, yakin, karaSira} = D;
  const hv = D.gunlukHavuz || (D.gunlukHavuz = {});
  if(!hv[mod]){ const ay = [], yl = new Float32Array(n); let lo = 1e9, hi = -1e9;
    for(let m=0;m<12;m++){ const f = new Float32Array(n); for(let j=0;j<n;j++){ const v = G.ay(j, m)[mod]; f[j] = v; lo = Math.min(lo, v); hi = Math.max(hi, v); } ay.push(f); }
    for(let j=0;j<n;j++){ let t = mod==="tepe" ? -1e9 : mod==="dip" ? 1e9 : 0;
      for(let m=0;m<12;m++){ const v = ay[m][j]; t = mod==="tepe" ? Math.max(t, v) : mod==="dip" ? Math.min(t, v) : t + v/12; } yl[j] = t; }
    const enc = {lo, hi, kok: false}, kod = v => 1 + Math.round((v-lo)/(hi-lo||1)*254);
    hv[mod] = {ay, yl, enc, kod}; }
  // renk: ortalama sicaklikla ayni sabit olcek (yillikta -30..30, ayda -40..40)
  const h = hv[mod], f = donem<0 ? h.yl : h.ay[donem], dur = RAMPA.sicaklik, o = OLCEK.sicaklik[donem<0 ? "yil" : "ay"];
  for(let i=0;i<N;i++) a[i] = h.kod(f[karaSira[yakin[i]]]);
  for(let b=1;b<256;b++){ const v = kodCoz(h.enc, b); lut.set(rampa(dur, bant ? bantQ(o, v) : olcekQ(o, v)).map(v=>v|0), b*3); }
  lut.set(lut.slice(3,6), 0);
  return {a, lut, olcek: olcekLejant(o, dur, bant, v => eksi(v), "°C")};
}

/* ================================================================ cizim */
const VS = `attribute vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }`;
const vec3s = h => hex(h).map(v=>(v/255).toFixed(4)).join(",");
// Kıyı (23 Aralık; sahibi: "zoom yapınca kıyılar çok pikselleşiyor/kareleşiyor", görselle "C: 16k + ince girinti"): doku.png R
// kıyıya işaretli uzaklık (doku pikseli, 128 = kıyı; uretim/iklim/kiyi.py). ~7 km'den küçük girinti burada üretilir: görüntüdür,
// veri değildir. Katlar ekranda birkaç pikseli bulunca belirir; dar burun ve boğazda (uzaklığın eğimi düşük) kısılır ki silinmesin.
const KIYI_GLSL = `
float ksOzet(vec2 p){ vec3 q = fract(vec3(mod(p, 1024.0).xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float ksGur(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(ksOzet(i), ksOzet(i + vec2(1.0, 0.0)), f.x), mix(ksOzet(i + vec2(0.0, 1.0)), ksOzet(i + vec2(1.0, 1.0)), f.x), f.y) * 2.0 - 1.0; }
float kiyiCoz(float r){ return (r * 255.0 - 128.0) / 42.0; }
// q: doku pikseli, eg: uzaklığın eğimi (0-1), kp: doku pikseli ekranda kaç cihaz pikseli
float kiyiEk(vec2 q, float eg, float kp){ float s = 0.0, dl = 2.2, am = 0.42 * smoothstep(0.35, 0.85, eg);
  for(int i = 0; i < 5; i++){ float g = smoothstep(2.0, 6.0, dl * kp); if(g <= 0.0) break;
    s += ksGur(q / dl + float(i) * 17.3) * am * g; q = vec2(0.8 * q.x - 0.6 * q.y, 0.6 * q.x + 0.8 * q.y) + 300.0; dl *= 0.5; am *= 0.52; }
  return s; }
vec2 kiyiEgim(sampler2D t, vec2 uv, vec2 e){ return vec2(texture2D(t, uv + vec2(e.x, 0.0)).r - texture2D(t, uv - vec2(e.x, 0.0)).r,
  texture2D(t, uv + vec2(0.0, e.y)).r - texture2D(t, uv - vec2(0.0, e.y)).r) * 255.0 / 84.0; }`;
// Sınıflı doku (Köppen, yaşam katmanları) yakında: 16 komşu pikselin ağırlığı (yarısı çift doğrusal, yarısı kübik B-spline: tek
// pikselli sınıf silinmez) dört yakın aday arasında toplanır, en ağır sınıf seçilir; okuma yeri pikselin ~üçte biri kadar gürültüyle
// kayar ki uzun basamaklar düz çizgi kalmasın (23 Aralık, sahibi: "Evet, onları da"). Sınıf uydurulmaz. Çevresi tek sınıfsa 4 okuma.
const secGLSL = (ad, doku, k) => `
float ${ad}(vec2 p, vec2 boy){
  vec2 d = 1.0 / boy, c = (floor(p + 0.5) + 0.5) * d;
  vec4 y = vec4(texture2D(${doku}, c + vec2(-d.x, -d.y)).${k}, texture2D(${doku}, c + vec2(d.x, -d.y)).${k},
                texture2D(${doku}, c + vec2(-d.x, d.y)).${k}, texture2D(${doku}, c + d).${k});
  if(y.x > 0.001 && y.x == y.y && y.x == y.z && y.x == y.w && texture2D(${doku}, c).${k} == y.x) return floor(y.x * 255.0 + 0.5);
  p += 0.36 * vec2(ksGur(p * 0.9), ksGur(p * 0.9 + 71.7)) + 0.16 * vec2(ksGur(p * 2.3 + 31.0), ksGur(p * 2.3 + 113.0));
  vec2 f = fract(p), b = (floor(p) + 0.5) * d, f2 = f * f, f3 = f2 * f, g = 1.0 - f;
  vec4 kn = floor(vec4(texture2D(${doku}, b).${k}, texture2D(${doku}, b + vec2(d.x, 0.0)).${k},
                      texture2D(${doku}, b + vec2(0.0, d.y)).${k}, texture2D(${doku}, b + d).${k}) * 255.0 + 0.5);
  vec2 w0 = g * g * g / 12.0, w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 12.0 + 0.5 * g, w3 = f3 / 12.0, w2 = 1.0 - w0 - w1 - w3;
  vec4 t = vec4(0.0);
  for(int j = 0; j < 4; j++){ float wy = j == 0 ? w0.y : j == 1 ? w1.y : j == 2 ? w2.y : w3.y;
    for(int i = 0; i < 4; i++){ float wx = i == 0 ? w0.x : i == 1 ? w1.x : i == 2 ? w2.x : w3.x;
      float v = floor(texture2D(${doku}, b + vec2(float(i) - 1.0, float(j) - 1.0) * d).${k} * 255.0 + 0.5);
      t += wx * wy * vec4(equal(kn, vec4(v))); } }
  t -= vec4(lessThan(kn, vec4(0.5))) * 2.0;             // deniz (0) yalnız başka aday yoksa
  float en = kn.x, ew = t.x;
  if(t.y > ew){ en = kn.y; ew = t.y; } if(t.z > ew){ en = kn.z; ew = t.z; } if(t.w > ew){ en = kn.w; }
  return en; }`;
const FS = `
#ifdef AYR
#extension GL_OES_standard_derivatives : enable
#endif
precision highp float;
uniform vec2 uRes; uniform float uDpr; uniform vec3 uView; uniform vec2 uGrid; uniform vec4 uBounds;
uniform sampler2D tAlan, tLut, tKop, tPal, tDoku, tDokuN, tYuk, tKab, tKabG, tKat, tDerin, tAyr, tYatak; uniform float uYakin, uYatak, uGol; uniform float uDerin, uAyrT, uYukUst, uAyrVar; uniform vec3 uAyrEski; uniform vec2 uAyrBoy, uAyrDokuBoy, uDokuBoy, uDerinBoy; uniform float uYumusak;
#ifndef AYR_GECIS
uniform sampler2D tAyrS;
#endif
uniform int uMod; uniform float uPiksel, uKabartma, uIzgara, uIzole, uOlcek, uZemin, uKat;
uniform vec4 uKesit; uniform sampler2D tKatPal; uniform vec2 uKatBoy;
const vec3 DERIN = vec3(${vec3s(OKYANUS_DERIN)});
const vec3 KIYI = vec3(${vec3s(OKYANUS_KIYI)});
// Deniz (2 Aralik, arayuz yenileme 4. asama; sahibi "duz koyu deniz" secti): esderinlik
// halkalari (kiyiya uzakliktan cizilip batimetri gibi duruyordu) ve kiyidan ~450 km
// acigina yayilan acik turkuaz ton + kopuk (neon hale) kalkti. Yerine kiyi vinyeti:
// ekranda ~9 px'lik dar, yumusak bir koyu mavi serit (Esri "coastal vignette").
// Genisligi ekran pikselinde sabit: yakinlasinca kalinlasip yeniden haleye donmez.
const vec3 KIYI_SERIT = vec3(0.085, 0.175, 0.245);
const vec3 D_SIG = vec3(0.135, 0.300, 0.320), D_ORTA = vec3(0.060, 0.145, 0.185), D_DERIN = vec3(0.028, 0.058, 0.085);
// kübik B-spline örnekleme, dört çift doğrusal okumayla (Sigg ve Hadwiger, GPU Gems 2 bölüm 20). Çift doğrusal
// örneklemede yakında doku pikselleri kare kare ve merdiven gibi görünüyordu: ayrıntı eğimi, kıyı çizgisi, deniz
// derinliği (5 Aralık, sahibi: "pikselleşme olmasın")
vec4 kubik(sampler2D t, vec2 uv, vec2 boy){
  vec2 p = uv * boy - 0.5, f = fract(p); p -= f;
  vec2 f2 = f * f, f3 = f2 * f;
  vec2 w0 = (1.0 - 3.0 * f + 3.0 * f2 - f3) / 6.0, w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 6.0;
  vec2 w2 = (1.0 + 3.0 * f + 3.0 * f2 - 3.0 * f3) / 6.0, w3 = f3 / 6.0;
  vec2 s0 = w0 + w1, s1 = w2 + w3;
  vec2 t0 = (p - 0.5 + w1 / s0) / boy, t1 = (p + 1.5 + w3 / s1) / boy;
  return s0.y * (s0.x * texture2D(t, t0) + s1.x * texture2D(t, vec2(t1.x, t0.y)))
       + s1.y * (s0.x * texture2D(t, vec2(t0.x, t1.y)) + s1.x * texture2D(t, t1)); }
${KIYI_GLSL}
${secGLSL("sinifSec", "tDokuN", "b")}
${secGLSL("katKod", "tKat", "r")}
vec3 denizRenk(vec2 uv, float px){
  // kübik yalnız kıyıya yakın denizde (merdiven orada görünüyordu); açık denizde tek okuma
  // (üçlü ifade değil if: derleyici üçlüyü iki kolu da hesaplayıp seçecek biçimde düzleştirebiliyor)
  vec4 dd; if(uYumusak > 0.5 && px < 80.0) dd = kubik(tDerin, uv, uDerinBoy); else dd = texture2D(tDerin, uv);
  float m = dd.r * dd.r * 7000.0;                       // derinlik, m (karekök kodlu)
  float t = clamp(log(1.0 + m / 40.0) / log(1.0 + 150.0), 0.0, 1.0);
  vec3 c = mix(mix(D_SIG, D_ORTA, smoothstep(0.0, 0.45, t)), D_DERIN, smoothstep(0.2, 1.0, t));
  float lat = uBounds.w - uv.y * (uBounds.w - uBounds.y);
  float e = clamp(abs(lat) / 60.0, 0.0, 1.0);
  c = mix(c * vec3(0.90, 1.07, 1.05), c * vec3(1.03, 0.98, 0.95), e);
  c *= 1.0 + (dd.g - 0.502) * 1.6;                      // taban gölgesi (128 nötr)
  return c + vec3(0.07, 0.12, 0.13) * clamp(1.0 - px / 1.5, 0.0, 1.0);   // kıyı köpüğü, ~1,5 px
}
// Yaşam katmanı 8 bit sınıf indeksi + palet: dört komşu indeksin RENGİ çift doğrusal karıştırılır
// (indeks karıştırılmaz); sınır yumuşak, sınıf uydurulmaz. Palet saydam = denizi gösterir.
vec4 katPal(vec2 q){ float v = texture2D(tKat, q).r; return texture2D(tKatPal, vec2((v * 255.0 + 0.5) / 256.0, 0.5)); }
// Yakında (uYumusak; 8 Aralık, sahibi: kaya katmanı "zoom yapınca çok kaba"): renk karıştırmak doku pikseli boyunda
// bulanık kareler çiziyordu; en ağır sınıfın rengi alınır (katKod). Saydamlık (kıyı) çift doğrusal.
vec4 katSec(vec2 pk, vec2 bk, vec2 fk, vec2 d){
  vec4 k = vec4(texture2D(tKat, bk).r, texture2D(tKat, bk + vec2(d.x, 0.0)).r, texture2D(tKat, bk + vec2(0.0, d.y)).r, texture2D(tKat, bk + d).r);
  float kara = dot(vec4((1.0 - fk.x) * (1.0 - fk.y), fk.x * (1.0 - fk.y), (1.0 - fk.x) * fk.y, fk.x * fk.y), vec4(greaterThan(k, vec4(0.002))));
  if(kara <= 0.0) return vec4(0.0);
  vec4 c = texture2D(tKatPal, vec2((katKod(pk, uKatBoy) + 0.5) / 256.0, 0.5));
  return vec4(c.rgb * kara, kara * step(0.5, c.a)); }
vec4 katOku(vec2 kuv){
  vec2 pk = kuv * uKatBoy - 0.5, fk = fract(pk), bk = (floor(pk) + 0.5) / uKatBoy, d = 1.0 / uKatBoy;
  if(uYumusak > 0.5) return katSec(pk, bk, fk, d);
  return mix(mix(katPal(bk), katPal(bk + vec2(d.x, 0.0)), fk.x), mix(katPal(bk + vec2(0.0, d.y)), katPal(bk + d), fk.x), fk.y); }
// --- Yakın ölçekte arazi ayrıntısı (4 Aralık, deneme; sahibi: "zoom yapıldığında terrain detaylarını arttıracak bir şey").
// Johansen'in aşınma süzgeci ("Advanced Terrain Erosion Filter", 2026; blog.runevision.com, Shadertoy wXcfWn), Mozilla
// Public License 2.0; bevy_erosion_filter'ın WGSL portundan GLSL ES 1.0'a. Gürültü ve özet: Inigo Quilez (MIT).
// Bu bölümün (#ifdef AYR ... #endif) kaynağı MPL-2.0 kapsamındadır. Üretilmiş görüntüdür, veri değildir: ölçüm, kart ve
// iklim gerçek yükseklikten okur. Birimler: yatay 100 km, düşey 10 km (eğim 1 = %10). Gölge süzülmüş yüksekliğin ekran
// türevinden (dFdx): süzgecin analitik türevi yaklaşık, sayısal türev dallanan olukları doğru veriyor (Python denemesi).
#ifdef AYR
const float TAU = 6.28318530718;
// özet: Dave Hoskins "hash without sine" (MIT); Quilez'in özeti 32 bit kayan noktada büyük hücre
// numaralarında bozuluyor (x·y·(x+y)), yakında yatay tarak çizgileri veriyordu
vec2 ozet2(vec2 x){ vec3 p3 = fract(vec3(mod(x, 1024.0).xyx) * vec3(0.1031, 0.1030, 0.0973));
  p3 += dot(p3, p3.yzx + 33.33); return -1.0 + 2.0 * fract((p3.xx + p3.yz) * p3.zy); }
float kolay(float t){ float v = 1.0 - clamp(t, 0.0, 1.0); return 1.0 - v * v; }
float yumBas(float t, float s){ return t >= s ? t - 0.5 * s : 0.5 * t * t / max(s, 1e-6); }
float tersUs(float t, float p){ return 1.0 - pow(1.0 - clamp(t, 0.0, 1.0), p); }
// Phacelle gürültüsü: yöne hizalı, hücreler arasında karışan dalga; xy = cos, sin; zw = yan yön * frekans * 2pi
vec4 phacelle(vec2 p, vec2 yon, float fr, float kay, float nor){
  vec2 yan = vec2(-yon.y, yon.x) * fr * TAU; float of = kay * TAU;
  vec2 pi = floor(p), pf = fract(p); vec2 fz = vec2(0.0); float ws = 0.0;
  for(int i=-1;i<=2;i++) for(int j=-1;j<=2;j++){
    vec2 go = vec2(float(i), float(j)); vec2 v = pf - go - ozet2(pi + go) * 0.5;
    float w = max(0.0, exp(-dot(v, v) * 2.0) - 0.01111); ws += w;
    float a = dot(v, yan) + of; fz += vec2(cos(a), sin(a)) * w; }
  vec2 ara = fz / ws; float m = max(1.0 - nor, length(ara));
  return vec4(ara / m, yan); }
// p: konum (100 km), g: taban eğimi (birimsiz, eğim 1 = %10), fade: tepe/çukur eğilimi, kat: güç, mpp: metre / cihaz pikseli
float erozyon(vec2 p, vec2 g, float fade, float kat, float mpp){
  const float OLC = 0.3, GUC = 0.22, OLUK = 0.5, AYRI = 1.5, HUC = 0.7, NOR = 0.5;
  const vec4 YUV = vec4(0.1, 0.0, 0.1, 2.0), BAS = vec4(1.25, 1.25, 2.8, 1.5);
  float guc = GUC * OLC * kat, fr = 1.0 / (OLC * HUC), h = 0.0, yuv = 1.0;
  fade = clamp(fade, -1.0, 1.0);
  float sl = max(length(g), 1e-10);
  float rin = mix(YUV.y, YUV.x, clamp(fade + 0.5, 0.0, 1.0)) * YUV.z;
  float mask = kolay(yumBas(sl * BAS.x, rin * BAS.x));
  vec2 gs = g / sl * 0.7;
  for(int i=0;i<6;i++){
    float dalga = 100000.0 / fr;                       // bu katın dalga boyu (m)
    float w = smoothstep(1.5, 3.0, dalga / mpp);       // ekranda 1,5 pikselden küçük kat çizilmez (titreşmesin)
    if(w <= 0.0) break;
    vec4 ph = phacelle(p * fr, normalize(gs + 1e-9), HUC, 0.25, NOR);
    vec2 zw = ph.zw * (-fr); float egik = abs(ph.y);
    gs += sign(ph.y) * zw * guc * OLUK * w;
    float fh = mix(fade, ph.x * OLUK, mask);
    h += fh * guc * w; fade = fh;
    float ro = mix(YUV.y, YUV.x, clamp(ph.x + 0.5, 0.0, 1.0)) * yuv;
    mask = tersUs(mask, AYRI) * kolay(yumBas(egik * BAS.y, ro * BAS.y));
    guc *= 0.5; fr *= 2.0; yuv *= YUV.w; }
  return h * 10000.0; }                                  // metre
// yükseklikten kabartma gölgesi, gercek/uret/zemin.py'deki dört yönlü ışık; -1..1
float egimGolge(vec2 g){
  vec2 n = -g * 3.0; float nn = sqrt(dot(n, n) + 1.0), sa = 0.70711, ca = 0.70711, sh = 0.0;
  sh += 0.5 * (sa + ca * dot(n, vec2(-0.70711, 0.70711))) / nn;
  sh += 0.2 * (sa + ca * dot(n, vec2(-1.0, 0.0))) / nn;
  sh += 0.2 * (sa + ca * dot(n, vec2(0.0, 1.0))) / nn;
  sh += 0.1 * (sa + ca * dot(n, vec2(-0.70711, -0.70711))) / nn;
  return clamp((sh - sa) * 2.6, -1.0, 1.0); }
vec2 egimCoz(vec2 v){ vec2 e = v * 2.0 - 1.0; return sign(e) * e * e * 0.25; }
// süzgeçsiz, yalnız taban eğiminden gölge (hareket sırasında ve şerit hazır olmadan)
float ayrTaban(vec2 uv){ return egimGolge(egimCoz(kubik(tAyr, clamp(uv, 0.0, 1.0), uAyrDokuBoy).rg)); }
// süzgeçli gölge: yalnız ayrıntı geçişinde (AYR_GECIS), görünmeyen tampona şerit şerit
float ayrDetay(vec2 uv){
  vec4 ay = kubik(tAyr, clamp(uv, 0.0, 1.0), uAyrDokuBoy);
  float lat = uBounds.w - uv.y * (uBounds.w - uBounds.y), lon = uBounds.x + uv.x * (uBounds.z - uBounds.x);
  float cl = cos(radians(lat)), der = (uBounds.z - uBounds.x) / uGrid.x / (uView.z * uDpr);   // derece / piksel
  float mx = der * 111320.0 * cl, my = der * 111320.0;
  vec2 g = egimCoz(ay.rg);
  float hy = texture2D(tYuk, clamp(uv, 0.0, 1.0)).r; hy = hy * hy * uYukUst;
  float dh = ay.b > 0.004 ? erozyon(vec2(lon * 1.1132 * cl, lat * 1.1132), g * 10.0, hy / 2500.0 - 1.0, ay.b, min(mx, my)) : 0.0;
  vec2 gt = g + vec2(dFdx(dh) / mx, dFdy(dh) / my);     // ekran y aşağı, gl_FragCoord y yukarı: dFdy kuzeye
  return egimGolge(gt); }
#endif
void main(){
  vec2 ekran = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y) / uDpr;
  vec2 hucre = (ekran - uView.xy) / uView.z;
  vec2 uv = hucre / uGrid;
#ifdef AYR_GECIS
  gl_FragColor = vec4(ayrDetay(uv) * 0.5 + 0.5, 0.0, 0.0, 1.0); return;
#endif
  vec2 muv = (floor(hucre) + 0.5) / uGrid;
  bool icinde = uv.x >= 0.0 && uv.y >= 0.0 && uv.x < 1.0 && uv.y < 1.0;
  // kübik örnekleme ve sınıf seçimi yalnız doku pikseli ekranda görünür boydayken (uYumusak): uzakta fark yok, bedeli
  // ana çizimi ~2 katına çıkarıyordu (yazılımsal GPU'da kaydırma 67-83 -> 133-150 ms)
  vec4 dk = texture2D(tDoku, uv);
  float sdk = kiyiCoz(dk.r), kpk = uView.z / uOlcek; vec2 egim = vec2(0.0);   // kıyıya uzaklık (doku pikseli, kara +)
  if(uYumusak > 0.5 && abs(sdk) < 2.6){ dk = kubik(tDoku, uv, uDokuBoy); sdk = kiyiCoz(dk.r);   // yalnız kıyı şeridinde
    egim = kiyiEgim(tDoku, uv, 1.0 / uDokuBoy);
    if(abs(sdk) < 1.3) sdk += kiyiEk(uv * uDokuBoy, length(egim), kpk * uDpr); }
  dk.r = clamp(0.5 + sdk, 0.0, 1.0);
  // kutu dışı: derinlik dokusunun kenar pikseli dışa uzar (kutu sınırında dikiş olmasın)
  vec3 renk = uDerin > 0.5 ? denizRenk(clamp(uv, 0.0, 1.0), 99.0) : DERIN;
  float ayrS = 0.0;                                      // yükseklikten gölge (+ ayrıntı), -1..1
#if defined(AYR) && !defined(AYR_GECIS)
  // Süzgeç durunca görünmeyen tampona hesaplanır (ayrSerit), bitince gösterilir. Gösterilen tampon hesaplandığı
  // görünümden bugünkü görünüme taşınarak okunur: kaydırırken ve yakınlaşırken ayrıntı haritayla birlikte kayar,
  // her dokunuşta silinip yeniden çizilmez (5 Aralık, sahibi). Tamponun dışında süzgeçsiz taban gölgesi.
  if(uAyrT > 0.0){
    float sh = ayrTaban(uv);
    if(uAyrVar > 0.5){
      vec2 eski = hucre * uAyrEski.z + uAyrEski.xy;                       // bu noktanın hesap anındaki ekran yeri (css px)
      vec2 tp = vec2(eski.x * uDpr, uAyrBoy.y - eski.y * uDpr) / uAyrBoy;
      if(tp.x >= 0.0 && tp.y >= 0.0 && tp.x <= 1.0 && tp.y <= 1.0) sh = texture2D(tAyrS, tp).r * 2.0 - 1.0; }
    ayrS = sh; }
#endif
  if(icinde){
    // doku.png G = karekok(kiyiya uzaklik / 120 ince teksel); ince teksel ekranda uView.z/uOlcek px
    // (kıyı şeridinde çizilen kıyının kendisinden: köpük girintiyi izlesin)
    float px = mix(max(-sdk, 0.0), dk.g * dk.g * 120.0, smoothstep(1.5, 2.5, -sdk)) * kpk, v = 1.0 - smoothstep(0.0, 9.0, px);
    renk = uDerin > 0.5 ? denizRenk(uv, px) : mix(DERIN, KIYI_SERIT, v * v);
  }
  if(uMod == 3 && icinde){   // dolasim: okyanus deniz yuzeyi sicakligiyla
    float sv = uPiksel > 0.5 ? texture2D(tAlan, muv).r : texture2D(tAlan, uv).r;
    // veri karanin ~22 derece otesinde biter; alan orada dikdortgen bir
    // kenarla kesiliyordu, son %4'te zemine karisir (gece denetimi)
    float kenar = smoothstep(0.0, 0.04, min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)));
    renk = mix(DERIN, texture2D(tLut, vec2((sv * 255.0 + 0.5) / 256.0, 0.5)).rgb, kenar); }
  // kiyi kenarinin genisligi: ekranda ~1 piksel, yakinlik ne olursa olsun keskin
  float w = clamp(0.5 * uOlcek / uView.z, 0.015, 0.5);
  float a = 0.0, kod = 0.0;
  if(uPiksel > 0.5){ kod = texture2D(tKop, muv).r * 255.0; a = (icinde && kod > 0.5) ? 1.0 : 0.0; }
  else if(icinde){ a = smoothstep(0.5 - w, 0.5 + w, dk.r);
    if(a > 0.0){                                          // denizde sınıf aranmaz (16 okumanın bedeli)
      if(uMod == 0 && uYumusak > 0.5) kod = sinifSec(uv * uDokuBoy - 0.5, uDokuBoy); else kod = texture2D(tDokuN, (floor(uv * uDokuBoy) + 0.5) / uDokuBoy).b * 255.0;   // piksel merkezi: doku doğrusal süzgeçli
      if(kod < 0.5) kod = texture2D(tKop, muv).r * 255.0; } }
  if(a > 0.0){
    vec3 c;
    if(uMod == 0){
      kod = floor(kod + 0.5);
      c = texture2D(tPal, vec2((kod + 0.5) / 32.0, 0.5)).rgb;
      if(uIzole > 0.5 && abs(kod - uIzole) > 0.5){ float g = dot(c, vec3(0.299, 0.587, 0.114));
        c = mix(vec3(g), vec3(0.13, 0.16, 0.18), 0.62); }
    } else if(uMod == 3){
      // dolasim: deniz sicakliginda kara notr (yalniz kabartma); ruzgar
      // hizinda alan karayi da kaplar
      if(uZemin > 0.5){ float hv = uPiksel > 0.5 ? texture2D(tAlan, muv).r : texture2D(tAlan, uv).r;
        c = texture2D(tLut, vec2((hv * 255.0 + 0.5) / 256.0, 0.5)).rgb; }
      else c = vec3(0.37, 0.36, 0.33);
    } else {
      float v = uPiksel > 0.5 ? texture2D(tAlan, muv).r : (uMod == 2 ? texture2D(tYuk, uv).r : texture2D(tAlan, uv).r);
      c = texture2D(tLut, vec2((v * 255.0 + 0.5) / 256.0, 0.5)).rgb;
    }
    float s = mix((texture2D(tKab, uv).r - 0.5) * 2.0, ayrS, uAyrT);
    // nehir yatağı (10 Aralık, uretim/su/su_doku.py R kanalı; sahibi: "Evet, hafifçe"): oyma derinliğinin eğiminden kuzeybatı
    // ışığıyla gölge; vadi çizgiyle aynı yerde görünür. Görüntüdür, yükseklik verisi değişmez.
    if(uYatak > 0.0){ vec2 e = 1.0 / uDokuBoy;
      float yl = texture2D(tYatak, uv - vec2(e.x, 0.0)).r, yr = texture2D(tYatak, uv + vec2(e.x, 0.0)).r,
            yu = texture2D(tYatak, uv - vec2(0.0, e.y)).r, yd = texture2D(tYatak, uv + vec2(0.0, e.y)).r;
      s -= uYatak * 0.3 * ((yr - yl) + (yd - yu)); }
    if(uKabartma > 0.0) c = s < 0.0 ? c * (1.0 + uKabartma * s * 0.85) : c + (1.0 - c) * uKabartma * s * 0.45;
    // Yaşam katmanı (C): paletli harita kendi kesitinde; kabartma A'daki tuval çarpmasıyla aynı
    // (multiply + kendisiyle toplama = 2 x renk x kabartma). Saydam kıyıda renk alfaya bölünür.
    if(uMod == 2 && uKat > 0.5){
      float lon = uBounds.x + uv.x * (uBounds.z - uBounds.x), lat = uBounds.w - uv.y * (uBounds.w - uBounds.y);
      vec2 kuv = vec2((lon - uKesit.x) / (uKesit.z - uKesit.x), (uKesit.w - lat) / (uKesit.w - uKesit.y));
      if(kuv.x >= 0.0 && kuv.y >= 0.0 && kuv.x <= 1.0 && kuv.y <= 1.0){
        vec4 kt = katOku(kuv);
        // katman haritaları kendi (kaba) kıyısında biter: çizilen kıyı ondan dışarıdaysa değer ~2 piksel içeriden alınır
        if(uYumusak > 0.5 && kt.a < 0.7 && sdk < 2.0 && length(egim) > 0.2){
          vec2 ic = uv + normalize(egim) * (2.4 - sdk) / uDokuBoy;
          vec4 k2 = katOku(vec2((uBounds.x + ic.x * (uBounds.z - uBounds.x) - uKesit.x) / (uKesit.z - uKesit.x),
                                (uKesit.w - uBounds.w + ic.y * (uBounds.w - uBounds.y)) / (uKesit.w - uKesit.y)));
          if(k2.a > kt.a) kt = k2; }
        if(uKat > 1.5) kt = kt.a > 0.01 ? vec4(kt.rgb / kt.a, 1.0) : vec4(0.149, 0.196, 0.227, 1.0);   // göç haritası: kara hep koyu zemin
        if(uKat > 2.5) kt = vec4(0.149, 0.196, 0.227, 1.0);   // deniz hayvanında kara yalnız zemin
        if(kt.a > 0.01){ vec3 kc = clamp(kt.rgb / kt.a, 0.0, 1.0);
          if(uKabartma > 0.0){
            // katman kabartması (9 Aralık, KATMAN_TASARIMI §3.4; sahibi görselle "D: güçlü, ton koruyan"): gölge rengi kendi
            // tonunda koyulaştırır, ışık ölçülü açar (Patterson ve Kelso 2004; eskiden renk × 2 × kabartma, yamaçlar beyaza
            // ve siyaha kaçıyordu); uzakta altıda bir boy genelleştirilmiş kabartma, yakınlaştıkça tam ayrıntıya geçer
            float sk = mix((texture2D(tKabG, uv).r - 0.5) * 2.0, s, uYakin);
            float d = sign(sk) * max(abs(sk) - 0.04, 0.0) / 0.96 * uKabartma * 2.4;
            kc = d < 0.0 ? kc * (1.0 + 0.7 * max(d, -1.0)) : kc + (1.0 - kc) * 0.45 * min(d, 1.0); }
          c = mix(c, kc, smoothstep(0.2, 0.7, kt.a)); } } }
    // kiyi seridi: yalniz kara oraninin 1'den kucuk oldugu kenar teksellerinde.
    // Ust sinir 1'i gecerse (uzak yakinlastirmada w buyur) ic kara da
    // koyulasiyordu: yumusak gorunum piksel gorunumden ~%28 karanlikti.
    if(uPiksel < 0.5){ float e = 1.0 - smoothstep(0.5, min(0.5 + 7.0 * w, 1.0), dk.r); c *= 1.0 - 0.3 * e; }
    renk = mix(renk, c, a);
    // göller (10 Aralık, SU_TASARIMI.md 4. aşama; uretim/su/su_doku.py): haritanın içinde, işaretli uzaklıktan her
    // yakınlıkta keskin kenar; denizle aynı derinlik renkleri (kıyıdan ~3 doku pikseli içeri derinleşir), kıyı köpüğü
    if(uGol > 0.0 && icinde){ vec3 gs = texture2D(tYatak, uv).rgb;
      if(gs.b > 0.002){ float sd = (gs.g * 255.0 - 128.0) / 16.0, kp = uView.z / uOlcek;     // doku pikseli, ekranda css px
        float ga = clamp(sd * kp * uDpr + 0.5, 0.0, 1.0);
        if(ga > 0.0){ float dm = (gs.b * 255.0 - 1.0) / 199.0; float derin = dm * dm * 700.0 * smoothstep(0.0, 3.0, sd);
          float t = clamp(log(1.0 + derin / 40.0) / log(1.0 + 150.0), 0.0, 1.0);
          vec3 gc = mix(mix(D_SIG, D_ORTA, smoothstep(0.0, 0.45, t)), D_DERIN, smoothstep(0.2, 1.0, t));
          if(gs.b > 0.99) gc = gc * vec3(0.95, 1.12, 1.04) + vec3(0.02, 0.045, 0.03);   // tuz gölü: su, hafif yeşil turkuaz (Hazar, Büyük Tuz Gölü)
          gc += vec3(0.07, 0.12, 0.13) * clamp(1.0 - sd * kp / 1.5, 0.0, 1.0);
          renk = mix(renk, gc, ga * uGol); } } }
  }
  // göç haritası (hayvan.js): deniz çekilince açılan kara, bugünkü denizin üstünde
  if(uMod == 2 && uKat > 1.5 && icinde && a < 1.0){
    float lon = uBounds.x + uv.x * (uBounds.z - uBounds.x), lat = uBounds.w - uv.y * (uBounds.w - uBounds.y);
    vec2 kuv = vec2((lon - uKesit.x) / (uKesit.z - uKesit.x), (uKesit.w - lat) / (uKesit.w - uKesit.y));
    if(kuv.x >= 0.0 && kuv.y >= 0.0 && kuv.x <= 1.0 && kuv.y <= 1.0){ vec4 kt = katOku(kuv);
      renk = mix(renk, kt.rgb / max(kt.a, 0.01), smoothstep(0.35, 0.65, kt.a) * (1.0 - a)
        * (uKat > 2.5 ? smoothstep(0.0, 7.0, min(min(lon - uKesit.x, uKesit.z - lon), min(lat - uKesit.y, uKesit.w - lat))) : 1.0)); } }   // hesap penceresinin kenarı düz kesilmez, solar
  if(uIzgara > 0.5){
    float lon = uBounds.x + hucre.x / uGrid.x * (uBounds.z - uBounds.x);
    float lat = uBounds.w - hucre.y / uGrid.y * (uBounds.w - uBounds.y);
    float dpp = (uBounds.z - uBounds.x) / uGrid.x / uView.z;
    float adim = dpp < 0.03 ? 10.0 : 30.0;
    float dx = abs(mod(lon + adim * 0.5, adim) - adim * 0.5) / dpp;
    float dy = abs(mod(lat + adim * 0.5, adim) - adim * 0.5) / dpp;
    float cz = 1.0 - smoothstep(0.35, 1.1, min(dx, dy));
    float ek = 1.0 - smoothstep(0.35, 1.3, abs(lat) / dpp);
    renk = mix(renk, vec3(0.9, 0.88, 0.83), 0.075 * cz + 0.11 * ek);
  }
  gl_FragColor = vec4(renk, 1.0);
}`;

function glKur(canvas){
  // preserveDrawingBuffer kapalı (C): tamponu her karede kopyalamak mobil GPU'da ek bir tam ekran
  // geçişi demek. Büyüteç ve piksel okuma çizimle aynı karede yapılır (kare()).
  const gl = canvas.getContext("webgl", {antialias:false, alpha:false, depth:false, stencil:false,
    premultipliedAlpha:false, preserveDrawingBuffer:false, powerPreference:"high-performance"});
  if(!gl) return null;
  const sh = (t, s) => { const o=gl.createShader(t); gl.shaderSource(o,s); gl.compileShader(o);
    if(!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram();
  // arazi ayrıntısı ekran türevi ister (OES_standard_derivatives); yoksa o bölüm derlenmez, harita bugünkü gibi
  const ayr = !!gl.getExtension("OES_standard_derivatives");
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, (ayr ? "#define AYR 1\n" : "") + FS));
  // ayrıntı geçişi: aynı gölgelendiricinin yalnız süzgeç bölümü, yarım çözünürlüklü dokuya
  let pr2 = null;
  if(ayr){ pr2 = gl.createProgram(); gl.attachShader(pr2, sh(gl.VERTEX_SHADER, VS));
    gl.attachShader(pr2, sh(gl.FRAGMENT_SHADER, "#define AYR 1\n#define AYR_GECIS 1\n" + FS)); gl.linkProgram(pr2);
    if(!gl.getProgramParameter(pr2, gl.LINK_STATUS)){ console.error(gl.getProgramInfoLog(pr2)); pr2 = null; } }
  gl.linkProgram(pr); if(!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  // sinif kodu B kanalinda: renk profili donusumu kodu bozmasin
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  const U = {}; for(const ad of ["uRes","uDpr","uView","uGrid","uBounds","tAlan","tLut","tKop","tPal","tDoku","tDokuN","tYuk","tKab",
    "uMod","uPiksel","uKabartma","tKabG","uYakin","uIzgara","uIzole","uOlcek","uZemin","tKat","uKat","uKesit","tKatPal","uKatBoy","tDerin","uDerin",
    "tAyr","uAyrT","uYukUst","uAyrVar","uAyrEski","uAyrBoy","uAyrDokuBoy","tAyrS","uDokuBoy","uDerinBoy","uYumusak","tYatak","uYatak","uGol"]) U[ad] = gl.getUniformLocation(pr, ad);
  const birimler = {tAlan:0, tLut:1, tKop:2, tPal:3, tDoku:4, tDokuN:5, tYuk:6, tKab:7, tKat:8, tKatPal:9, tDerin:10, tAyr:11, tAyrS:12, tKabG:14, tYatak:15};   // 13 boş birim (KURMA)
  const U2 = {};
  if(pr2){ for(const ad of ["uRes","uDpr","uView","uGrid","uBounds","tAyr","tYuk","uYukUst","uAyrDokuBoy"]) U2[ad] = gl.getUniformLocation(pr2, ad);
    gl.useProgram(pr2); gl.uniform1i(U2.tAyr, birimler.tAyr); gl.uniform1i(U2.tYuk, birimler.tYuk); gl.useProgram(pr); }
  // ayrıntı tamponları: biri gösterilir, öteki arkada hazırlanır (çift tampon; boy ekranla aynı)
  const ayrDoku = [gl.createTexture(), gl.createTexture()], ayrCt = [gl.createFramebuffer(), gl.createFramebuffer()], ayrBoy = [[0, 0], [0, 0]];
  const KURMA = 13;      // doku ayarlarken kullanılan boş birim (gösterilen tamponun birimi bozulmasın)
  function ayrHedef(i, w, h){ if(ayrBoy[i][0] === w && ayrBoy[i][1] === h) return;
    ayrBoy[i] = [w, h]; gl.activeTexture(gl.TEXTURE0 + KURMA); gl.bindTexture(gl.TEXTURE_2D, ayrDoku[i]);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for(const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    gl.bindTexture(gl.TEXTURE_2D, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, ayrCt[i]); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, ayrDoku[i], 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
  function ayrBagla(i){ gl.activeTexture(gl.TEXTURE0 + birimler.tAyrS); gl.bindTexture(gl.TEXTURE_2D, ayrDoku[i]); gl.uniform1i(U.tAyrS, birimler.tAyrS); }
  const doku = {};
  // anahtar: aynı birime birden çok doku (C: Yaşam katmanları ve kar ayları GPU'da hazır durur)
  function kur(ad, veri, w, h, bicim, suz, anahtar = ad){
    let t = doku[anahtar]; if(!t) t = doku[anahtar] = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + birimler[ad]); gl.bindTexture(gl.TEXTURE_2D, t);
    // çözülmüş ImageBitmap RGBA'dır: RGB istemek 13 milyon pikselin ana işte dönüştürülmesi demek (CPU x4'te ~300 ms)
    if(bicim==="RGB" && window.ImageBitmap && veri instanceof ImageBitmap) bicim = "RGBA";
    const f = bicim==="L" ? gl.LUMINANCE : bicim==="LA" ? gl.LUMINANCE_ALPHA : (bicim==="RGBA" ? gl.RGBA : gl.RGB);
    if(veri instanceof Uint8Array) gl.texImage2D(gl.TEXTURE_2D, 0, f, w, h, 0, f, gl.UNSIGNED_BYTE, veri);
    else gl.texImage2D(gl.TEXTURE_2D, 0, f, f, gl.UNSIGNED_BYTE, veri);
    const m = suz ? gl.LINEAR : gl.NEAREST;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, m); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, m);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.uniform1i(U[ad], birimler[ad]);
  }
  function bagla(ad, anahtar){ const t = doku[anahtar]; if(!t) return false;
    gl.activeTexture(gl.TEXTURE0 + birimler[ad]); gl.bindTexture(gl.TEXTURE_2D, t); return true; }
  function paylas(ad, anahtar){ bagla(ad, anahtar); gl.uniform1i(U[ad], birimler[ad]); }
  function sil(anahtar){ const t = doku[anahtar]; if(t){ gl.deleteTexture(t); delete doku[anahtar]; } }
  // bir şerit: geçiş programıyla dokunun [y0, y1) satırları; ana program geri bağlanır
  function ayrSeritCiz(i, w, h, y0, y1, ayarla){ ayrHedef(i, w, h);
    // hazırlanan tampon bir örnekleyiciye bağlı kalmasın (geri besleme döngüsü)
    gl.activeTexture(gl.TEXTURE0 + birimler.tAyrS); gl.bindTexture(gl.TEXTURE_2D, null);
    gl.useProgram(pr2); gl.bindFramebuffer(gl.FRAMEBUFFER, ayrCt[i]); gl.viewport(0, 0, w, h);
    gl.enable(gl.SCISSOR_TEST); gl.scissor(0, y0, w, y1 - y0); ayarla(U2); gl.drawArrays(gl.TRIANGLES, 0, 3);
    // tek piksel okumak şeridi bitirmeye zorlar: şerit kareleri ekrana yansımadığı için tarayıcı onları beklemiyor,
    // GPU işi kuyrukta birikip tampon gösterilirken bir anda ödeniyordu (yazılımsal GPU'da iki ~580 ms'lik kare)
    gl.readPixels(0, y0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, birPiksel);
    gl.disable(gl.SCISSOR_TEST); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(pr); }
  const birPiksel = new Uint8Array(4);
  // Nehirler (10 Aralık, SU_TASARIMI.md 3. aşama; sahibi: kalınlık "Debiyle, sürekli"): haritayla aynı GL tuvalinde,
  // üçgen şeridi olarak. Kalınlık her noktada yerel debiden (√Q, hidrolik geometri), kenar bir cihaz pikselinde
  // yumuşatılır. Önce Canvas2D'de kademe başına sabit kalınlıktı; kaydırırken CSS ile taşınıp sonra yeniden çiziliyordu.
  const NVS = `attribute vec2 aP; attribute vec2 aN; attribute float aW; attribute float aS; attribute float aK;
uniform mediump float uYat; varying mediump float vK;
uniform vec2 uRes; uniform mediump float uDpr; uniform highp vec3 uView; uniform vec2 uGrid; uniform vec4 uBounds; uniform float uKal;
varying mediump float vD; varying mediump float vW; varying mediump float vA; varying vec2 vUV;
void main(){
  vec2 c = vec2(uView.x + (aP.x - uBounds.x) / (uBounds.z - uBounds.x) * uGrid.x * uView.z,
                uView.y + (uBounds.w - aP.y) / (uBounds.w - uBounds.y) * uGrid.y * uView.z);
  vK = aK; float w = aW * uKal * (uYat > 0.5 ? 1.6 + 0.15 * aK : 1.0), wd = max(w, 0.5), pay = 1.0 / uDpr;
  vD = aS * (wd + pay); vW = wd; vA = min(1.0, w / 0.5);
  vec2 q = c + aN * vD;
  vUV = vec2((aP.x - uBounds.x) / (uBounds.z - uBounds.x), (uBounds.w - aP.y) / (uBounds.w - uBounds.y));
  gl_Position = vec4(q.x * uDpr / uRes.x * 2.0 - 1.0, 1.0 - q.y * uDpr / uRes.y * 2.0, 0.0, 1.0);
}`;
  // ağız (10 Aralık, SU_TASARIMI.md 5. aşama): çizgi haritanın kara maskesi (doku.png R) ve göl kıyısıyla (su_doku G)
  // kırpılır; nehir tam çizilen kıyıda biter (veride son nokta ilk su hücresinde, gölden çıkan kol göl hücresinde başlar)
  const NFS = `precision highp float; uniform vec3 uRenk; uniform mediump float uDpr; uniform highp vec3 uView; uniform float uOlcek; uniform vec2 uDokuBoy; uniform float uGolK; uniform sampler2D tDoku, tYatak;
uniform mediump float uYat; uniform vec3 uYatR[4]; varying mediump float vK;   // yatak değiştirme görünümü: sınıf rengi
varying mediump float vD; varying mediump float vW; varying mediump float vA; varying highp vec2 vUV;
${KIYI_GLSL}
void main(){ float a = clamp((vW - abs(vD)) * uDpr + 0.5, 0.0, 1.0) * vA;
  float sd = kiyiCoz(texture2D(tDoku, vUV).r), kp = uView.z / uOlcek * uDpr;
  if(sd < 1.3 && kp > 1.25) sd += kiyiEk(vUV * uDokuBoy, length(kiyiEgim(tDoku, vUV, 1.0 / uDokuBoy)), kp);
  a *= clamp(sd * max(kp, 1.0) + 0.5, 0.0, 1.0);
  if(uGolK > 0.5){ vec3 g = texture2D(tYatak, vUV).rgb; if(g.b > 0.002) a *= 1.0 - smoothstep(-0.25, 0.25, (g.g * 255.0 - 128.0) / 16.0); }
  if(a <= 0.0) discard; vec3 c = uRenk;
  if(uYat > 0.5) c = vK < 0.5 ? uYatR[0] : vK < 1.5 ? uYatR[1] : vK < 2.5 ? uYatR[2] : uYatR[3];
  gl_FragColor = vec4(c, a); }`;
  let prN = null, nBuf = null, NU = {}, NA = {}, nSay = [0, 0, 0];
  try { prN = gl.createProgram(); gl.attachShader(prN, sh(gl.VERTEX_SHADER, NVS)); gl.attachShader(prN, sh(gl.FRAGMENT_SHADER, NFS)); gl.linkProgram(prN);
    if(!gl.getProgramParameter(prN, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prN));
    for(const ad of ["uRes","uDpr","uView","uGrid","uBounds","uKal","uRenk","uGolK","tDoku","tYatak","uOlcek","uDokuBoy","uYat","uYatR"]) NU[ad] = gl.getUniformLocation(prN, ad);
    gl.useProgram(prN); gl.uniform1i(NU.tDoku, birimler.tDoku); gl.uniform1i(NU.tYatak, birimler.tYatak); gl.useProgram(pr);
    for(const ad of ["aP","aN","aW","aS","aK"]) NA[ad] = gl.getAttribLocation(prN, ad); }
  catch(e){ console.error(e); prN = null; }
  // v: Float32Array, nokta başına 7 sayı (boylam, enlem, normal x, y, yarı kalınlık, yan ±1, yatak değiştirme sınıfı 0-3); say: [ana, ana+öteki, hepsi]
  function nehirKur(v, say){ if(!prN) return false; nBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, nBuf);
    gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, buf); nSay = say; return true; }
  function nehirCiz(k, ayarla){ if(!prN || !nBuf) return; const n = nSay[k]; if(!n) return;
    gl.useProgram(prN); ayarla(NU);
    gl.bindBuffer(gl.ARRAY_BUFFER, nBuf);
    gl.disableVertexAttribArray(loc);
    const st = 28; [["aP", 2, 0], ["aN", 2, 8], ["aW", 1, 16], ["aS", 1, 20], ["aK", 1, 24]].forEach(([a, b, o]) => { if(NA[a] < 0) return;
      gl.enableVertexAttribArray(NA[a]); gl.vertexAttribPointer(NA[a], b, gl.FLOAT, false, st, o); });
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, n);
    gl.disable(gl.BLEND);
    ["aP","aN","aW","aS","aK"].forEach(a => { if(NA[a] >= 0) gl.disableVertexAttribArray(NA[a]); });
    gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.useProgram(pr); }
  return {gl, U, kur, bagla, paylas, sil, var: a => !!doku[a], enBuyuk: gl.getParameter(gl.MAX_TEXTURE_SIZE), ayr: ayr && !!pr2, ayrSeritCiz, ayrBagla,
    nehirKur, nehirCiz, nehirVar: () => !!prN && !!nBuf};
}

/* ================================================================ uygulama */
function baslat(J, resimler){
  const D = veriHazirla(J), {W, H, N, B} = D;
  D.dol = dolasimHazirla(D, resimler.dolasim, resimler.akinti);
  // yatak değiştirme (23 Aralık, sahibi: "Tehlike katmanında"; uretim/tehlike/yatak.py): alan değil nehir boyu; sınıf ve neden
  // su.json noktalarına yazılır (n.y: sınıf·16 + neden biti). Birleşik haritaya girmez. Nehirler değişip bu veri eski kalırsa kullanılmaz.
  { const Y = resimler.yatakJ, S = resimler.su;
    if(Y && Y.tehlike && S && S.nehirler && Y.n.length === S.nehirler.length && Y.n.every((k, i) => k.length === S.nehirler[i].q.length)){
      const sira = Object.fromEntries([...Y.kod].map((h, i) => [h, i]));
      S.nehirler.forEach((n, i) => { n.y = Uint8Array.from(Y.n[i], h => sira[h]); });
      (S.deltalar || []).forEach((d, i) => { d.y = sira[Y.delta[i]] || 0; }); D.yatakJ = Y; } }
  D.su = suHazirla(resimler.su);
  D.tk = tektHazirla(resimler.tekt, resimler.levha, resimler.blok, resimler.taban, (px, tw, th, K) => {
    // denizde levha rengi daha soluk: koyu deniz bulanık görünmesin
    const gx = Int32Array.from({length: tw}, (_, x) => { const g = Math.floor((K[0] + (x+0.5)*(K[2]-K[0])/tw - B[0])/(B[2]-B[0])*W); return g >= 0 && g < W ? g : -1; });
    for(let y=0;y<th;y++){ const gy = Math.floor((B[3] - (K[3] - (y+0.5)*(K[3]-K[1])/th))/(B[3]-B[1])*H), ic = gy >= 0 && gy < H;
      for(let x=0;x<tw;x++){ const q = 4*(y*tw + x) + 3; if(px[q]) px[q] = ic && gx[x] >= 0 && D.land[gy*W + gx[x]] ? 255 : 120; } } });
  // kabartma kaynaklari (kabartmaKur GL kurulurken cagrilir, once tanimli olmali)
  const canvas = $("#gl"), kaplama = $("#kaplama");
  let G = null;
  // doku telefonun en büyük doku boyunu aşarsa GL kapatılmaz, doku küçültülür (dokuSigdir)
  try { G = glKur(canvas); }
  catch(e){ console.error(e); G = null; }
  const yedek = G ? null : canvas.getContext("2d");
  // Android arka plandaki sekmenin GPU bagini koparabilir (context lost);
  // o zaman dokular gider ve harita siyah kalir. Geri gelince sayfa yeniden
  // kurulur: veri ve dokular onbellekte, acilis kisa.
  canvas.addEventListener("webglcontextlost", e => e.preventDefault());
  canvas.addEventListener("webglcontextrestored", () => location.reload());

  const palet = new Uint8Array(32*4);
  for(const [kod, ad] of Object.entries(D.KCODE)){ const c = hex(KPAL[ad] || D.J.data.koppen_colors[ad]);
    palet.set([c[0],c[1],c[2],255], (+kod)*4); }
  // gezegenin yaricapi veriden (eski veride yok: Dunyam'inki 6371)
  const YARICAP = D.J.data.radius_km || 6371, KM_DERECE = YARICAP*Math.PI/180;
  const kodNo = {}; for(const [kod, ad] of Object.entries(D.KCODE)) kodNo[ad] = +kod;

  let dokuBoy = [1, 1], derinBoy = [1, 1];       // GPU'ya yüklenen boy (kübik örnekleme ve sınıf seçimi için)
  if(G){
    // model okyanus hucrelerine de sinif yazar; piksel gorunumu karayi
    // "kod > 0" diye ayirdigi icin dokuda okyanus 0 olmali
    // L = kara sinif kodu, A = deniz dokusu icin kaba "derinlik" (kiyiya
    // uzakliktan; gercek batimetri degil, yalniz gorunus)
    const kopKara = new Uint8Array(N*2), dz = denizUzak(D);
    for(let i=0;i<N;i++){ if(D.land[i]) kopKara[2*i] = D.kop[i]; kopKara[2*i+1] = dz[i]; }
    G.kur("tKop", kopKara, W, H, "LA", false);
    G.kur("tPal", palet, 32, 1, "RGBA", false);
    { const d = dokuSigdir(cizilir(resimler.doku), G.enBuyuk); G.kur("tDoku", d, 0, 0, "RGB", true); dokuBoy = boyAl(d); }
    // sınıf kodu aynı dokudan, piksel merkezinde okunur (doğrusal süzgeç orada karıştırmaz); ayrı kopya ~54 MB GPU
    // belleğiydi. Yalnız doku küçültüldüyse ayrı, en yakın örneklenmiş kopya gerekir.
    if(dokuBoy[0] === resimler.doku.naturalWidth) G.paylas("tDokuN", "tDoku");
    else G.kur("tDokuN", dokuSigdir(cizilir(resimler.doku), G.enBuyuk, false), 0, 0, "RGB", false);
    G.kur("tYuk", dokuSigdir(cizilir(resimler.yukseklik), G.enBuyuk), 0, 0, "L", true);
    kabartmaKur();
    // WebGL1 her ornekleyicinin bir dokusu olmasini ister; alan dokulari
    // katman secilince dolar, o zamana kadar bos durur
    G.kur("tAlan", new Uint8Array(W*H), W, H, "L", true);
    G.kur("tLut", new Uint8Array(256*3), 256, 1, "RGB", true);
    G.kur("tKat", new Uint8Array(1), 1, 1, "L", false); G.kur("tKatPal", new Uint8Array(256*4), 256, 1, "RGBA", false);
    if(resimler.derinlik){ const d = dokuSigdir(cizilir(resimler.derinlik), G.enBuyuk); G.kur("tDerin", d, 0, 0, "RGB", true); derinBoy = boyAl(d); }
    else G.kur("tDerin", new Uint8Array(3), 1, 1, "RGB", false);
    // arazi ayrıntısı dokusu açılıştan sonra boşta yüklenir (ayrintiYukle); o zamana kadar boş
    G.kur("tAyr", new Uint8Array([128, 128, 0]), 1, 1, "RGB", false);
    if(D.su) nehirVeriKur(D.su);
    // suyun dokusu (uretim/su/su_doku.py): R nehir yatağı oyması, G göl kıyısına işaretli uzaklık, B göl derinliği; gelene kadar boş
    G.kur("tYatak", new Uint8Array(3), 1, 1, "RGB", false);
    resimYukle("data/su_doku.png", "bit").then(im => { G.kur("tYatak", dokuSigdir(cizilir(im), G.enBuyuk), 0, 0, "RGB", true); bitBirak(im); yatakYuklu = true; ciz(); }).catch(() => {});
  }
  // nehir üçgen şeridi (glKur.nehirCiz): kollar Catmull-Rom ile üçe bölünür (noktalar ~4 km aralıklı), normal harita
  // pikseli uzayında (ölçek tek düze olduğu için her yakınlıkta geçerli), birleşmede açıortay (en çok 2 kat).
  // Yarı kalınlık (css px, yakınlık katsayısı 1): 0,5 × (0,3 + 2,2 √(Q / 25.000)), 0,2-1,25 arası.
  function nehirVeriKur(S){
    const yk = q => 0.5 * Math.max(0.4, Math.min(2.5, 0.3 + 2.2 * Math.sqrt(Math.max(q, 0) / 25000)));
    const px = lo => (lo - B[0]) / (B[2] - B[0]) * W, py = la => (B[3] - la) / (B[3] - B[1]) * H;
    const ana = [], oteki = [], delta = [];
    for(const n of S.nehirler) (n.k === 1 && n.L >= 800 ? ana : oteki).push([n.p, n.q, n.y]);
    // kolun kalınlığı kendi debisinden (su.json qk: ana kolun çataldaki debisi / kol sayısı; eski veride delta debisinden)
    for(const d of S.deltalar || []) d.c.forEach((c, i) => { const m = c.length / 2, qq = d.qk ? d.qk[i] : d.q / Math.pow(d.c.length, 0.8);
      delta.push([c, new Float32Array(m).fill(qq), d.y ? new Uint8Array(m).fill(d.y) : null]); });
    let nk = 0; for(const g of [ana, oteki, delta]) for(const [p] of g){ const m = p.length / 2; if(m > 1) nk += 2*(3*(m - 1) + 1) + 2; }
    const v = new Float32Array(nk*7), say = []; let son = null, vn = 0;
    const ekle = (x, y, nx, ny, w, s_, k_) => { v[vn++] = x; v[vn++] = y; v[vn++] = nx; v[vn++] = ny; v[vn++] = w; v[vn++] = s_; v[vn++] = k_; };
    for(const grup of [ana, oteki, delta]){
      for(const [p, q, y] of grup){ const m = p.length / 2; if(m < 2) continue;
        // Catmull-Rom ile 3'e böl
        const L = [], Q = [];
        for(let i = 0; i < m - 1; i++){ const i0 = Math.max(0, i - 1), i3 = Math.min(m - 1, i + 2);
          for(let t = 0; t < 3; t++){ const u = t / 3, u2 = u * u, u3 = u2 * u;
            const f = (a0, a1, a2, a3) => 0.5 * ((2 * a1) + (-a0 + a2) * u + (2 * a0 - 5 * a1 + 4 * a2 - a3) * u2 + (-a0 + 3 * a1 - 3 * a2 + a3) * u3);
            L.push(f(p[2*i0], p[2*i], p[2*i+2], p[2*i3]), f(p[2*i0+1], p[2*i+1], p[2*i+3], p[2*i3+1])); Q.push(q[i] + (q[i+1] - q[i]) * u); } }
        L.push(p[2*m-2], p[2*m-1]); Q.push(q[m-1]);
        const k = L.length / 2, sf = i => y ? y[Math.round(i / 3)] >> 4 : 0, nx = new Float32Array(k), ny = new Float32Array(k);
        // parça normalleri (piksel uzayı)
        const sn = [];
        for(let i = 0; i < k - 1; i++){ const dx = px(L[2*i+2]) - px(L[2*i]), dy = py(L[2*i+3]) - py(L[2*i+1]), l = Math.hypot(dx, dy) || 1;
          sn.push([-dy / l, dx / l]); }
        for(let i = 0; i < k; i++){ const a = sn[Math.max(0, i - 1)], b = sn[Math.min(sn.length - 1, i)];
          let mx = a[0] + b[0], my = a[1] + b[1]; const l = Math.hypot(mx, my) || 1; mx /= l; my /= l;
          const c = Math.max(0.5, mx * b[0] + my * b[1]); nx[i] = mx / c; ny[i] = my / c; }
        // şeritler arası bozuk üçgenler
        if(son){ ekle(...son); ekle(L[0], L[1], nx[0], ny[0], yk(Q[0]), 1, sf(0)); }
        for(let i = 0; i < k; i++){ const w = yk(Q[i]); ekle(L[2*i], L[2*i+1], nx[i], ny[i], w, 1, sf(i)); ekle(L[2*i], L[2*i+1], nx[i], ny[i], w, -1, sf(i)); }
        son = [L[2*k-2], L[2*k-1], nx[k-1], ny[k-1], yk(Q[k-1]), -1, sf(k-1)]; }
      say.push(vn / 7); }
    G.nehirKur(v.subarray(0, vn), say); }
  let ayrIstendi = false, ayrYuklu = false, ayrDokuBoy = [1, 1], yatakYuklu = false;
  // göller haritanın içinde (GL) çizilirken Canvas'taki göl dolgusu çizilmez
  const golGL = () => !!G && yatakYuklu && ayar.su && katman !== "dolasim";
  function ayrintiYukle(){ if(!G || !G.ayr || ayrIstendi) return; ayrIstendi = true;
    resimYukle("data/ayrinti.png", "bit").then(im => { const d = dokuSigdir(cizilir(im), G.enBuyuk); G.kur("tAyr", d, 0, 0, "RGB", true);
      ayrDokuBoy = boyAl(d); bitBirak(im); ayrYuklu = true; ciz(); })
      .catch(() => { ayrIstendi = false; }); }
  // Ayrıntı: durunca görünmeyen tampona tam çözünürlükte, her karede bir şerit; bitince gösterilen tamponla yer
  // değiştirir. Şerit boyu kare süresine göre ayarlanır (ayrSeritBoy). Hareket sırasında hesaplanmaz; gösterilen
  // tampon hesaplandığı görünümle (gor) birlikte tutulur ve gölgelendiricide bugünkü görünüme taşınır.
  const ayrDur = {goster: -1, gosterGor: null, yap: 0, yapGor: null, satir: 0};
  let ayrSeritBoy = 32;
  const ayrGorAyni = a => !!a && a.ox === ox && a.oy === oy && a.olcek === olcek && a.w === canvas.width && a.h === canvas.height;
  // doku pikseli ekranda 1 -> 3 cihaz pikseline büyürken 0 -> 1
  function ayrT(){ if(!G || !G.ayr || !ayar.ayrinti || !ayar.kabartma || katman === "dolasim") return 0;
    const u = Math.min(1, Math.max(0, (olcek * dpr / D.doku.olcek - 1) / 2)); return u * u * (3 - 2 * u); }
  function ayrSeritGerek(){ return ayrYuklu && ayrT() > 0 && !harekette() && !ayrGorAyni(ayrDur.gosterGor); }
  // bir şerit; tampon bittiyse true (gösterilen değişti, harita yeniden çizilmeli)
  function ayrSerit(){
    const w = canvas.width, h = canvas.height, t0 = performance.now();
    if(!ayrGorAyni(ayrDur.yapGor)){ ayrDur.yap = ayrDur.goster === 0 ? 1 : 0; ayrDur.yapGor = {ox, oy, olcek, w, h}; ayrDur.satir = 0; }
    const y0 = ayrDur.satir, y1 = Math.min(h, y0 + Math.round(ayrSeritBoy));
    G.ayrSeritCiz(ayrDur.yap, w, h, y0, y1, U2 => { const gl = G.gl;
      gl.uniform2f(U2.uRes, w, h); gl.uniform1f(U2.uDpr, dpr); gl.uniform3f(U2.uView, ox, oy, olcek);
      gl.uniform2f(U2.uGrid, W, H); gl.uniform4f(U2.uBounds, B[0], B[1], B[2], B[3]); gl.uniform1f(U2.uYukUst, D.doku.yukseklik_ust || 5500);
      gl.uniform2f(U2.uAyrDokuBoy, ayrDokuBoy[0], ayrDokuBoy[1]); });
    ayrDur.satir = y1;
    // şerit boyu ölçülen süreye göre: hedef ~8 ms (karenin yarısı), telefonun hızına kendini ayarlar
    const dt = Math.max(0.5, performance.now() - t0);
    ayrSeritBoy = Math.max(8, Math.min(Math.ceil(h / 3), (y1 - y0) * Math.min(1.5, Math.max(0.4, 8 / dt))));
    if(y1 < h) return false;
    ayrDur.goster = ayrDur.yap; ayrDur.gosterGor = ayrDur.yapGor; ayrDur.yapGor = null; return true; }

  let katman = "iklim", donem = -1, izole = null, sec = null, gor = null;
  let olcek = 1, ox = 0, oy = 0, sigOlcek = 1, dpr = 1, kirli = true;

  const KUTU = (()=>{ let x0=W,x1=0,y0=H,y1=0; for(let i=0;i<N;i++) if(D.land[i]){ const x=i%W, y=(i/W)|0;
    if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y; } return {x0, y0, w:x1-x0+1, h:y1-y0+1}; })();
  // her satirdaki karanin bati/dogu ucu (karasiz satirlar en yakin karali
  // satirdan): pan siniri kutunun kosesindeki acik denize degil karaya baglanir
  const SATIR = (()=>{ const a = new Float64Array(H).fill(NaN), b = new Float64Array(H).fill(NaN);
    for(let i=0;i<N;i++) if(D.land[i]){ const x=i%W, y=(i/W)|0;
      if(isNaN(a[y]) || x < a[y]) a[y] = x; if(isNaN(b[y]) || x+1 > b[y]) b[y] = x+1; }
    for(let y=0, son=-1; y<H; y++){ if(!isNaN(a[y])) son=y; else if(son>=0){ a[y]=a[son]; b[y]=b[son]; } }
    for(let y=H-1, son=-1; y>=0; y--){ if(!isNaN(a[y])) son=y; else if(son>=0){ a[y]=a[son]; b[y]=b[son]; } }
    return {a, b}; })();

  // Haritanın serbest alanı: üstte başlık (HUD), altta kadran ve ay cetveli, açıksa ayrıntı
  // levhasının üst kenarı; yatayda ayrıntı sağda yan panel (yer.sag). Değerleri arayüz yazar.
  const yer = {ust: 0, alt: 0, sag: 0};
  // Haritanın kutusu her karede okunmaz (28 Aralık): okuma, o karede yazılan her şeyin düzenini yeniden kurduruyordu.
  // Bütün harita tuvalleri #harita ile aynı boyda; kutu yalnız pencere değişince (boyut, ResizeObserver) yenilenir.
  let kutuO = null;
  const kutuAl = () => { if(kutuO) return kutuO; const r = canvas.getBoundingClientRect(), k = {width: r.width, height: r.height}; if(r.width) kutuO = k; return k; };
  if(window.ResizeObserver) new ResizeObserver(() => { kutuO = null; ciz(); }).observe(canvas);
  function gorunen(){
    const r = kutuAl(), w = r.width - yer.sag;
    const ust = yer.ust || 60, alt = Math.max(ust + 80, (yer.alt || r.height) - 6);
    return {w, h: r.height, ust, alt};
  }
  function sigdir(){
    const g = gorunen(), vh = Math.max(80, g.alt - g.ust), pay = 0.94;
    olcek = Math.min(g.w/KUTU.w, vh/KUTU.h) * pay; sigOlcek = olcek;
    ox = g.w/2 - (KUTU.x0 + KUTU.w/2)*olcek; oy = g.ust + vh/2 - (KUTU.y0 + KUTU.h/2)*olcek;
    ciz();
  }
  function sinirla(){
    const g = gorunen();
    olcek = Math.max(sigOlcek*0.7, Math.min(sigOlcek*48, olcek));
    // Ekranin ortasi kara kutusundan en fazla gorunen alanin %35'i kadar
    // disari cikabilir. Once butun VERI kutusuna gore sinirlaniyordu; veride
    // karanin cevresinde 22 derecelik okyanus payi oldugu icin yakinken ekran
    // tamamen bos okyanusa (ya da verinin disina) kayabiliyordu (gece
    // denetimi, olculdu). Pay, kiyidaki secili hucrenin kartin ustune
    // kaydirilabilmesi icin (gorunurYap).
    // Yatay sinir, ekranin ortasindaki SATIRDA karanin bati/dogu ucuna gore:
    // dikdortgen kutu yetmedi, kosesi kiyidan uzak acik deniz (test yakaladi).
    const cx = g.w/2, cy = (g.ust + g.alt)/2, pw = 0.35*g.w, ph = 0.35*(g.alt - g.ust);
    oy = Math.min(cy + ph - KUTU.y0*olcek, Math.max(cy - ph - (KUTU.y0 + KUTU.h)*olcek, oy));
    const sy = Math.max(0, Math.min(H-1, Math.floor((cy - oy)/olcek)));
    ox = Math.min(cx + pw - SATIR.a[sy]*olcek, Math.max(cx - pw - SATIR.b[sy]*olcek, ox));
  }
  function boyut(){
    dpr = Math.min(window.devicePixelRatio || 1, 2); kutuO = null;
    const r = kutuAl();
    // boy değişmediyse tampon yeniden ayrılmaz (her atama tamponu siler ve yeniden ayırır)
    const w = Math.round(r.width*dpr), h = Math.round(r.height*dpr);
    if(canvas.width !== w || canvas.height !== h){ canvas.width = w; canvas.height = h; }
    ciz();
  }
  function ciz(){ kirli = true; }

  /* --- yedek (WebGL yok): hucre cozunurlugunde, piksel gorunumu --- */
  const yedekTuval = document.createElement("canvas");
  function yedekBoya(){
    yedekTuval.width = W; yedekTuval.height = H;
    const c2 = yedekTuval.getContext("2d"), img = c2.createImageData(W, H), px = img.data, dz = hex(OKYANUS_DERIN);
    for(let i=0;i<N;i++){ let c = dz;
      if(katman==="dolasim"){ const b = gor.a[i]; c = D.land[i] && dolZ()!=="hiz" ? [94,92,84] : [gor.lut[b*3], gor.lut[b*3+1], gor.lut[b*3+2]]; }
      else if(D.land[i]){ if(katman==="iklim"){ c = [palet[D.kop[i]*4], palet[D.kop[i]*4+1], palet[D.kop[i]*4+2]];
          // yalitilmis sinif: shader'daki gibi otekiler gri-koyu (gece denetimi:
          // yedekte yalitma hic yoktu, butun siniflar gorunuyordu)
          if(izole && D.kop[i] !== kodNo[izole]){ const g = 0.299*c[0] + 0.587*c[1] + 0.114*c[2];
            c = [g*0.38 + 33*0.62, g*0.38 + 41*0.62, g*0.38 + 46*0.62]; } }
        else { const b = gor.a[i]; c = [gor.lut[b*3], gor.lut[b*3+1], gor.lut[b*3+2]]; } }
      px[i*4]=c[0]; px[i*4+1]=c[1]; px[i*4+2]=c[2]; px[i*4+3]=255; }
    c2.putImageData(img, 0, 0);
  }

  // haritanın kendisi (GL ya da yedek); kare() ve geçiş fotoğrafı (fotoAl) çağırır
  function haritaCiz(){
      if(G){ const gl = G.gl, U = G.U;
        gl.viewport(0, 0, canvas.width, canvas.height);
        gl.uniform2f(U.uRes, canvas.width, canvas.height); gl.uniform1f(U.uDpr, dpr);
        gl.uniform3f(U.uView, ox, oy, olcek); gl.uniform2f(U.uGrid, W, H);
        gl.uniform4f(U.uBounds, B[0], B[1], B[2], B[3]);
        gl.uniform1f(U.uDerin, resimler.derinlik ? 1 : 0); gl.uniform2f(U.uDokuBoy, dokuBoy[0], dokuBoy[1]); gl.uniform2f(U.uDerinBoy, derinBoy[0], derinBoy[1]);
        gl.uniform1f(U.uYumusak, olcek * dpr / D.doku.olcek > 1.25 ? 1 : 0);   // doku pikseli > 1,25 cihaz pikseli
        { const t = ayrT(); if(t > 0) ayrintiYukle();
          gl.uniform1f(U.uAyrT, ayrYuklu ? t : 0); gl.uniform1f(U.uYukUst, D.doku.yukseklik_ust || 5500); gl.uniform2f(U.uAyrDokuBoy, ayrDokuBoy[0], ayrDokuBoy[1]);
          const gg = ayrDur.gosterGor, var_ = ayrYuklu && t > 0 && !!gg && gg.w === canvas.width && gg.h === canvas.height;
          gl.uniform1f(U.uAyrVar, var_ ? 1 : 0);
          if(var_){ gl.uniform3f(U.uAyrEski, gg.ox, gg.oy, gg.olcek); gl.uniform2f(U.uAyrBoy, gg.w, gg.h); G.ayrBagla(ayrDur.goster); } }
        gl.uniform1i(U.uMod, {iklim:0, arazi:2, dolasim:3}[katman] ?? 1);
        gl.uniform1f(U.uPiksel, ayar.piksel ? 1 : 0);
        gl.uniform1f(U.uKabartma, ayar.kabartma ? (katman==="arazi" || katman==="dolasim" ? 0.8 : 0.5) : 0);
        gl.uniform1f(U.uIzgara, ayar.izgara ? 1 : 0);
        gl.uniform1f(U.uYakin, Math.min(1, Math.max(0, (olcek/sigOlcek - 1.5)/3)));
        gl.uniform1f(U.uYatak, yatakYuklu && ayar.kabartma && katman !== "dolasim" ? 1 : 0);
        gl.uniform1f(U.uGol, golGL() ? goc && goc.V.kutu ? .3 : 1 : 0);   // göl hayvanının göçünde su, türün yerini örtmez
        gl.uniform1f(U.uIzole, izole ? kodNo[izole] : 0);
        gl.uniform1f(U.uOlcek, D.doku.olcek);
        gl.uniform1f(U.uZemin, dolZ()==="hiz" ? 1 : 0);
        const kk = katDoku(); gl.uniform1f(U.uKat, kk ? goc ? goc.V.deniz ? 3 : 2 : 1 : 0); if(kk){ gl.uniform4f(U.uKesit, kk[1][0], kk[1][1], kk[1][2], kk[1][3]); gl.uniform2f(U.uKatBoy, kk[2][0], kk[2][1]); }
        gl.drawArrays(gl.TRIANGLES, 0, 3);
        const yat = yatakGor();
        if(G.nehirVar() && (ayar.su || yat) && katman !== "dolasim" && !goc)
          G.nehirCiz(yat || ayar.suKol === "tum" ? 2 : 0, NU => { gl.uniform1f(NU.uYat, yat ? 1 : 0); if(yat) gl.uniform3fv(NU.uYatR, TH.tehlikeler.yatak.tonlar.flat().map(v => v/255));
            gl.uniform2f(NU.uRes, canvas.width, canvas.height); gl.uniform1f(NU.uDpr, dpr);
            gl.uniform3f(NU.uView, ox, oy, olcek); gl.uniform2f(NU.uGrid, W, H); gl.uniform4f(NU.uBounds, B[0], B[1], B[2], B[3]);
            gl.uniform1f(NU.uKal, Math.max(0.75, Math.min(1.5, 0.6 + 0.4 * Math.sqrt(olcek / sigOlcek))));
            gl.uniform1f(NU.uGolK, golGL() ? 1 : 0); gl.uniform1f(NU.uOlcek, D.doku ? D.doku.olcek : 1); gl.uniform2f(NU.uDokuBoy, dokuBoy[0], dokuBoy[1]);
            if(katman === "iklim") gl.uniform3f(NU.uRenk, 0.11, 0.27, 0.35); else gl.uniform3f(NU.uRenk, 0.50, 0.71, 0.78); });
      } else {
        const c = yedek; c.setTransform(1,0,0,1,0,0); c.fillStyle = OKYANUS_DERIN; c.fillRect(0,0,canvas.width,canvas.height);
        c.imageSmoothingEnabled = false; c.setTransform(dpr*olcek,0,0,dpr*olcek,dpr*ox,dpr*oy); c.drawImage(yedekTuval, 0, 0);
      }
  }
  let kareZ = 0;
  function kare(z){
    if(document.body.classList.contains("gokte")){ requestAnimationFrame(kare); return; }   // harita görünmüyor
    akisAdim(z, kareZ ? z - kareZ : 16.7); kareZ = z;
    if(kirli){ kirli = false; sinirla();
      haritaCiz();
      // tampon korunmuyor: büyüteç ve piksel istekleri çizimle aynı karede
      if(ince && secN) buyutecCiz(secN);
      while(pikselIstek.length){ const q = pikselIstek.shift(), px = new Uint8Array(4);
        if(G) G.gl.readPixels(Math.round(q.x*dpr), canvas.height - 1 - Math.round(q.y*dpr), 1, 1, G.gl.RGBA, G.gl.UNSIGNED_BYTE, px);
        else px.set(yedek.getImageData(Math.round(q.x*dpr), Math.round(q.y*dpr), 1, 1).data);
        q.ok([...px]); }
      ustCiz(suCiz, () => suCizilen);
      if(TK) ustCiz(tektCiz, () => tkCizilen);
      if(ULJ) ustCiz(ulasimCiz, () => ulCizilen);
      ustCiz(madenCiz, () => mdCizilen);
      olcCiz(); if(tut && tutAcik) tut.ciz();
      parcacik.gorunumDegisti();   // once: kaplama parcacik acikken akis cizgisi cizmesin
      kaplamaCiz();
      cerceveDegisti(); halkCiz();
    } else if(ayrSeritGerek()){ if(ayrSerit()){ haritaCiz(); if(ince && secN) buyutecCiz(secN); } }
    parcacik.adim();
    requestAnimationFrame(kare);
  }

  /* insanın on iki halkı: İnsan haritasında numaralar. Dokunuşu harita yakalar (birak → halkAl), kaydırma ve yakınlaştırma
     numaranın üstünden de başlar; numaraya dokununca halkın sayfası açılır. */
  // Numaralar yalnız Kişi ve Halklar'da; ilk tarım yerinin adı dokununca balonda (sahibi, 1 Ocak: etiket sürekli durmaz).
  const halkEl = $("#halklar"), halkVar = () => insanMod() && IN.HL.length > 0 && /^(kisi|halk)$/.test(insanOku()) && !olc && !tutAcik && !goc;
  function halkCiz(){ const v = halkVar(); halkEl.hidden = !v; if(!v) return;
    if(!halkEl.firstChild) halkEl.innerHTML = IN.HL.map(h => `<b>${h.n}</b>`).join("");
    IN.HL.forEach((h, i) => { halkEl.children[i].style.transform = `translate3d(${ekranX(h.m[0]).toFixed(1)}px,${ekranY(h.m[1]).toFixed(1)}px,0)`; }); }
  function halkAl(q){ if(!halkVar()) return null; let en = null, ed = 22;
    for(const h of IN.HL){ const d = Math.hypot(ekranX(h.m[0]) - q.x, ekranY(h.m[1]) - q.y); if(d < ed){ ed = d; en = h; } } return en; }

  // Dolasim kaplamasi (akis cizgileri) her karede bastan kurulup boyaniyordu;
  // Dolasim'da surukleme Iklim'in ~5 kati surdu (yazilim GPU'lu test
  // ortami, gece denetimi). Maliyet JS degil buyuk SVG'nin boyanmasi. Hareket
  // surerken son cizim oldugu gibi kaydirilip olceklenir; hareket bitince
  // (parmak kalkinca / tekerlek durunca) bir kez yeniden kurulur.
  let sonTeker = 0;
  const harekette = () => ptr.size > 0 || performance.now() - sonTeker < 150 || akis !== null;
  const enlemSvg = $("#enlem"), ruzgarKap = $("#ruzgar"); let enlemYazi = "", kirpma = "";
  function kaplamaCiz(){
    // enlem etiketleri ekranın soluna bağlı, yalnız dikeyde kayar: rüzgâr çizgileriyle aynı öğede durunca haritayla sağa
    // gidip durunca geri sıçrıyordu (29 Aralık)
    let s = "";
    if(ayar.izgara){ const g = gorunen();
      // etiket adimi cizgiyle ayni (shader: dpp < 0.03 ise 10°); yakinken
      // 30'un katlari ekrandan cikinca hic enlem etiketi kalmiyordu (gece denetimi)
      const adim = (B[2]-B[0])/W/olcek < 0.03 ? 10 : 30, enler = [];
      for(let la = Math.ceil(B[1]/adim)*adim; la <= B[3]; la += adim) enler.push(la);
      for(const la of enler){ const y = oy + (B[3]-la)/(B[3]-B[1])*H*olcek;
        if(y > g.ust + 10 && y < g.alt - 4) s += `<text x="10" y="${(y-4).toFixed(1)}">${la===0 ? "EKVATOR" : Math.abs(la)+"°"+(la>0?"K":"G")}</text>`; } }
    if(s !== enlemYazi) enlemSvg.innerHTML = enlemYazi = s;
    ruzgarKaydir();
    // seçim halkası SVG değil DOM öğesi (#halka): CSS ile dalga ve büyüme animasyonu (C)
  }

  const ekranX = lon => ox + (lon-B[0])/(B[2]-B[0])*W*olcek, ekranY = lat => oy + (B[3]-lat)/(B[3]-B[1])*H*olcek;
  /* --- su katmani: goller ve nehirler (Canvas2D) ---
     "Ana kollar": yalnız 1. kademe (büyük ve uzun ana kollar), her ölçekte;
     "Bütün kollar": dört kademenin hepsi (3 Aralık, sahibi). Çizgi noktalardan geçen
     Catmull-Rom eğrisi (kollar ana kola tam oturur), kalınlık debiyle
     akış yönünde artar. Önce koyu bir kılıf, üstünde su rengi: renkli
     iklim zemininde de seçilir. */
  const SU = D.su, suCv = $("#su"), suC = suCv.getContext("2d");
  // Su (3 Aralık): Gerçek Dünya'nın çizimiyle aynı (suCiz'deki not). 2 Aralık'taki deniz renkli,
  // debiyle kalınlaşan kollar sahibine göre fazla göze batıyordu.
  const rgb = (c, a=1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  // 3 Aralık (sahibi): "Ana kollar"da yalnız en ana kol (1. kademe) görünür, yakınlaşınca diğerleri
  // AÇILMAZ; "Bütün kollar"da her ölçekte dört kademenin hepsi. Önceki ölçeğe göre seyreltme kalktı.
  function suGorunurluk(k){ return ayar.suKol === "tum" || k === 1 ? 1 : 0; }
  const ANA_MIN_KM = 800;   // "Ana kollar": kısa 1. kademe kolları (yüksek debili ama kısa) çizilmez
  // Kaydirma/yakinlastirma surerken yeniden boyanmaz: son cizim CSS ile
  // kaydirilip olceklenir (Dolasim kaplamasi gibi); hareket bitince bir kez
  // cizilir. "Butun kollar"da boyama kare basina ~250 ms tutuyordu (bulut
  // makinesi, yazilim GPU, CPU x4); bekleyen hesap degil boyamaydi.
  let suCizilen = null, suSayac = {kollar: 0, kademe: []};
  /* Üst tuvaller hareket sürerken CSS ile kayar. Tuval ekrandan her yanda PX, PY kadar büyüktür: kaydırınca açılan kenar
     zaten çizilidir (29 Aralık, sahibi: "soldan sağa çekince sol tarafta o hareket oluyor"). Payın yarısı bitince hareket
     içinde yeniden çizilir; aralık son çizimin süresinin 4 katı (en çok 120 ms), yavaş çizilen katman kareyi tutmaz.
     ustKay true: kaydırmak yetti. Çizim boyunca ox, oy tuvalin köşesine göredir (ustBoy kaydırır, ustCiz geri alır). */
  let PX = 0, PY = 0, ustKaydi = false;
  function ustKay(cv, c){ const k = olcek/c.olcek, dx = ox - c.ox*k, dy = oy - c.oy*k, r = kutuAl();
    if(Math.min(PX*k - dx, dx + (r.width + PX)*k - r.width) < PX/2 || Math.min(PY*k - dy, dy + (r.height + PY)*k - r.height) < PY/2){
      if(kareZ - c.z >= Math.min(120, (c.sure || 0)*4)) return false; ciz(); }   // sırası gelmediyse sonraki karede yine bakılır
    cv.style.transform = `translate(${dx.toFixed(2)}px,${dy.toFixed(2)}px) scale(${k.toFixed(5)})`; return true; }
  function ustBoy(cv){ const r = kutuAl(); PX = Math.min(200, Math.round(r.width*0.35)); PY = Math.min(140, Math.round(r.height*0.14));
    const w = Math.round((r.width + 2*PX)*dpr), h = Math.round((r.height + 2*PY)*dpr);
    if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; Object.assign(cv.style, {left: -PX + "px", top: -PY + "px", width: r.width + 2*PX + "px", height: r.height + 2*PY + "px", transformOrigin: `${PX}px ${PY}px`}); }
    ox += PX; oy += PY; ustKaydi = true; return [w, h]; }
  function ustCiz(ciz_, al){ const t = performance.now(), once = al(), x = ox, y = oy;
    try{ ciz_(); } finally{ if(ustKaydi){ ox = x; oy = y; ustKaydi = false; } }
    const c = al(); if(c && c !== once){ c.z = kareZ; c.sure = performance.now() - t; } }
  function suCiz(){
    const imza = `${ayar.su}|${ayar.suKol}|${katman}`;
    if(suCizilen && suCizilen.imza === imza && harekette() && ustKay(suCv, suCizilen)) return;
    suCv.style.transform = ""; suCizilen = {ox, oy, olcek, imza};
    const [w, h] = ustBoy(suCv);
    suC.setTransform(1,0,0,1,0,0); suC.clearRect(0, 0, w, h);
    // Dolasim'da su cizilmez: ruzgar ve akinti okunurlugu; o sekmede
    // ayrica boyama maliyeti (yazilim GPU'da ~0.5 s) katmanin gecikmesine yol aciyordu
    if(!SU || !ayar.su || katman === "dolasim") return;
    suC.setTransform(dpr,0,0,dpr,0,0);
    const g = gorunen(), sx = (B[2]-B[0])/W, sy = (B[3]-B[1])/H;
    // gorunen alanin enlem/boylam kutusu (payli)
    const lo0 = B[0] + (-ox/olcek - 4)*sx, lo1 = B[0] + ((w/dpr - ox)/olcek + 4)*sx;
    const la1 = B[3] - (-oy/olcek - 4)*sy, la0 = B[3] - ((h/dpr - oy)/olcek + 4)*sy;
    const icinde = k => !(k[2] < lo0 || k[0] > lo1 || k[3] < la0 || k[1] > la1);
    const zf = Math.max(1, Math.min(3.2, Math.sqrt(olcek/sigOlcek)));
    const soluk = 1;
    // boylam/enlem -> ekran (dogrusal); cizgi kalinligi yol birimine cevrilir
    const kx = olcek/sx, ky = olcek/sy, birim = 1/Math.sqrt(kx*ky);
    suC.setTransform(dpr*kx, 0, 0, -dpr*ky, dpr*(ox - B[0]*kx), dpr*(oy + B[3]*ky));
    // 3 Aralık (sahibi, Gerçek Dünya ekran görüntüsüyle): "nehirler bu şekilde olsun… basit
    // çizgiler, çok abartmadan; gerçek dünya için kaynak olarak aldığın kaynağa bak". Gerçek
    // Dünya'nın çizimi (Natural Earth): her nehir tek kalınlıkta ince çizgi, kademeyle biraz
    // incelir; açık mavi-gri, Köppen'in renkli zemininde koyu; göl koyu dolgu, ince açık kıyı.
    // Debiyle boyunca kalınlaşma, delta çökel bulutu ve ana kipte delta çatalları kalktı.
    const kop = katman === "iklim";
    const zf2 = Math.max(0.75, Math.min(1.5, 0.6 + 0.4*Math.sqrt(olcek/sigOlcek)));
    // göller: uzakta küçükler çizilmez (ana kipte 1.000 km² altı; yakınlaşınca eşik iner)
    const golEsik = ayar.suKol === "tum" ? 0 : 1000/Math.max(1, olcek/sigOlcek);
    suC.fillStyle = "#1b3640"; suC.strokeStyle = "rgba(120,170,185,.55)"; suC.lineWidth = 0.8*birim;
    if(!golGL()) for(const L of SU.goller){ if(L.alan < golEsik || !icinde(L.kutu)) continue;
      suC.fill(L.yol, "evenodd"); suC.stroke(L.yol); }
    suC.lineCap = "round"; suC.lineJoin = "round";
    const cizilecek = [];
    for(const n of SU.nehirler){ const a = suGorunurluk(n.k); if(a > 0.02 && icinde(n.kutu) && (ayar.suKol === "tum" || n.L >= ANA_MIN_KM)) cizilecek.push([n, a]); }
    suSayac = {kollar: cizilecek.length, kademe: [...new Set(cizilecek.map(([n]) => n.k))].sort()};
    suC.strokeStyle = kop ? "rgba(20,60,80,.75)" : "rgba(126,178,196,.72)";
    if(!(G && G.nehirVar())) for(let k = 4; k >= 1; k--){
      suC.lineWidth = Math.max(0.45, 1.25 - (k - 1)*0.2)*zf2*birim;
      for(const [n] of cizilecek) if(n.k === k) for(const [, yol] of n.parcalar) suC.stroke(yol);
      if(ayar.suKol === "tum") for(const d of SU.deltalar) if(d.k === k && icinde(d.kutu)) for(const yol of d.yollar) suC.stroke(yol); }
    suC.globalAlpha = 1;
  }

  /* --- bitki örtüsü (Arazi > Bitki): bitki/bitki.py'nin biyom haritası.
     data/bitki.png paletli (renkler dosyada, ~0.044°); kabartma tuvalin
     kendi "multiply" birleştirmesiyle çarpılır, piksel döngüsü yok (eski
     yol ilk açılışta CPU x4'te ~0.9 s sürüyordu). Kartın değerleri
     data/bitki_veri.png'den (R = kod, G = alfa*200, B = en soğuk ay + 100),
     dokunulan nokta için tek piksel okunur. Kaydırırken CSS ile kayar. */
  // Kartın veri görselleri (ince ızgarada toplam ~8 MB, 5. aşama) açılışta değil ilk istekte yüklenir;
  // gelince açık kart yenilenir. Service worker kurulumda yine hepsini önbelleğe alır.
  const veriOnb = {};
  function veriGorsel(ad){ if(!ad) return null; let o = veriOnb[ad]; if(o) return o.im;
    o = veriOnb[ad] = {im: null};
    const geldi = im => { o.im = im; if(sec !== null) secimYenile(); };
    const eski = () => resimYukle(`data/${ad}.png`).then(im => isEkle((function*(){ pikselOku(im, 0, 0); geldi(im); })())).catch(() => { delete veriOnb[ad]; });
    if(isci) isci.ver(`data/${ad}.png`, "karo", sec !== null).then(k => geldi(karoResim(k)), eski); else eski();
    return null; }
  const BJ = resimler.bitkiJ, BI = BJ && resimler.bitki ? resimler.bitki : null;
  // iki harita (9 Aralık): biyom (varsayılan, data/bitki.png) ve örtü yapısı (data/bitki_yapi.png; ağaç, çalı, ot, çıplak)
  const bitkiYapi = () => ayar.bitkiMod === "yapi" && !!resimler.bitkiYapi && !!BJ.yapilar;
  const bitkiRes = () => bitkiYapi() ? resimler.bitkiYapi : BI;
  const bitkiSinif = () => bitkiYapi() ? BJ.yapilar : BJ.biyomlar;
  function bitkiSatiri(lon, lat){
    const BV = BI && veriGorsel("bitki_veri"); if(!BV) return "";
    const K = BJ.kesit, W2 = BV.naturalWidth, H2 = BV.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return "";
    // R = biyom + 32 × örtü yapısı (9 Aralık, bitki/yapi.py); eski veride yapı yok
    const p = pikselOku(BV, x, y), b = BJ.biyomlar[p[0] & 31], y5 = BJ.yapilar && BJ.yapilar[p[0] >> 5]; if(!b) return "";
    // nem oranı (gerçek / olası buharlaşma) önce sözle, sayı parantezde
    const a = p[1]/200, nem = a >= 0.75 ? "nem bol" : a >= 0.45 ? "nem orta" : a >= 0.2 ? "kurak" : "çok kurak";
    return kalem("Bitki örtüsü", b.ad, `<p>${b.ne}</p><p class="soluk">Dünya'da: ${b.ornek}.</p>`
      + (y5 ? `<p>Örtü yapısı: ${y5.ad.toLocaleLowerCase("tr-TR")}. ${y5.ne}</p>` : "")
      + `<p class="soluk">Neden: en soğuk ay ${eksi(p[2] - 100)} °C; ${nem} (gerçek buharlaşmanın olası buharlaşmaya oranı ${virgul(a.toFixed(2))}).</p>`, `rgb(${b.renk.join(",")})`);
  }


  /* --- toprak türleri (Arazi > Toprak): toprak/toprak.py'nin WRB sınıfları.
     Bitki örtüsüyle birebir aynı çizim yolu: data/toprak.png paletli, kabartma
     "multiply" ile çarpılır, kart data/toprak_veri.png'den (R = kod) okunur. */
  const TPJ = resimler.toprakJ, TP = TPJ && resimler.toprak ? resimler.toprak : null;
  function toprakSatiri(lon, lat){
    const TPV = TP && veriGorsel("toprak_veri"); if(!TPV) return "";
    const K = TPJ.kesit, W2 = TPV.naturalWidth, H2 = TPV.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return "";
    const p = pikselOku(TPV, x, y), t = TPJ.topraklar[p[0]]; if(!t) return "";
    return kalem("Toprak", t.ad, `<p>${t.ne}</p><p class="soluk">Dünya'da: ${t.ornek}.</p>`, `rgb(${t.renk.join(",")})`);
  }


  /* --- kaya (Yeryüzü > Kaya, 8 Aralık): gorunum/kaya_taslak.py'nin kaya illeri. Toprakla aynı çizim yolu, iki harita
     (sahibi: gevşek örtü "bölgenin asıl kimliği olan kayaları" gizliyordu): "Ana kaya" (varsayılan, data/kaya.png, örtüsüz)
     ve "Yüzey" (data/kaya_yuzey.png, gevşek çökel örtüsüyle). Paletli: 1-16 kaya grubu, 17-32 il sınırındaki koyu tonu.
     Kart ve balon data/kaya_veri.png'den (R = ana kaya + 1, G = il + 1, B = 255 örtülü). 9 Aralık: örtü türlere ayrıldı
     (kaya.json ortu_turleri; yüzey haritasında 33-39 tür, 40-46 sınır tonu; B = 200 + tür). */
  const KYJ = resimler.kayaJ, KY = KYJ && resimler.kaya ? resimler.kaya : null;
  const kayaYuzey = () => ayar.kayaMod === "yuzey" && !!resimler.kayaYuzey;
  const kayaRes = () => kayaYuzey() ? resimler.kayaYuzey : KY;
  const KY_ORTU = KYJ && Object.values(KYJ.gruplar).find(g => g.ad === "Çakıl, kum ve kil");
  // seçili haritanın payları (yüzey: pay, ana kaya: pay_ana; eski veride pay_ana yok)
  const KY_TUR = KYJ && KYJ.ortu_turleri;
  const kayaPaylar = () => {
    const o = Object.fromEntries(Object.entries(KYJ.gruplar).map(([c, g]) => [c, {...g, pay: kayaYuzey() || g.pay_ana === undefined ? g.pay : g.pay_ana}]));
    if(kayaYuzey() && KY_TUR){ for(const [c, g] of Object.entries(o)) if(g === o[c] && KYJ.gruplar[c] === KY_ORTU) delete o[c];
      for(const [c, t] of Object.entries(KY_TUR)) o["t" + c] = t; }
    return o; };
  function kayaOku(lon, lat){
    const V = KY && veriGorsel("kaya_veri"); if(!V) return null;
    const K = KYJ.kesit, W2 = V.naturalWidth, H2 = V.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return null;
    const p = pikselOku(V, x, y), ana = KYJ.gruplar[p[0]]; if(!ana) return null;
    const ortu = p[2] > 127 && ana !== KY_ORTU, tur = ortu && KY_TUR && p[2] > 200 && p[2] < 255 ? KY_TUR[p[2] - 200] : null, ot = tur || KY_ORTU;
    return {ana, ortu, ot, g: kayaYuzey() && ortu ? ot : ana, il: KYJ.iller[p[1]]}; }
  function kayaSatiri(lon, lat){
    const o = kayaOku(lon, lat); if(!o) return "";
    const {ana: g, il, ortu, ot} = o, ana = il && KYJ.gruplar[il.grup];
    const ik = il ? il.ikinci.map(k => KYJ.gruplar[k]).filter(Boolean).map(x => x.ad.toLocaleLowerCase("tr-TR")) : [];
    return kalem("Kaya", g.ad, `<p>${g.ne}</p><p class="soluk">Oluştuğu ortam: ${g.ortam}. Dünya'da: ${g.ornek}.</p>`
      + (ortu && ot ? `<p>Yüzeyde gevşek örtü: ${ot.ad.toLocaleLowerCase("tr-TR")}. ${ot.ne}</p>` : "")
      + (il ? `<p>${il.ad}: ${il.ne}.</p><p class="soluk">İlin ana kayası ${ana ? ana.ad.toLocaleLowerCase("tr-TR") : "—"}`
        + (ik.length ? `; içinde ${ik.join(", ")}` : "") + `.</p>` : ""), `rgb(${g.renk.join(",")})`);
  }


  /* --- maden (Yeryüzü > Maden, 17 Aralık; uretim/maden/maden.py, araştırma belge/arastirma/MADEN.md). Üç görünüm
     (sahibi: "İller | Yataklar | Damarlar"): maden illerinin alanı; yatak noktaları; damar tipi yatakların çizgileri.
     Yalnız güncel bilinen yataklar ("modern-17.yy ayrımına gerek yok"). İller bitki ve görünüm gibi: uzakta genelleştirilmiş
     harita (data/maden_genel.png), yakında ayrıntılı ve alacalı (data/maden.png); renkler ikisinde aynı. Yataklar ve
     Damarlar görünümünde zemin aynı doku, bütün aileler zemin rengine boyanmış paletle. Lejantta bir aileye dokununca
     haritada yalnız o kalır (iklim lejantı gibi): palet dokusu o aile dışındakileri zemin rengine çeker, nokta ve
     çizgiler de süzülür. Kart ve balon data/maden_veri.png'den (R = aile kodu). */
  const MDJ = resimler.madenJ, MD = MDJ && resimler.maden ? resimler.maden : null;
  let madenIzole = null;
  const madenMod = () => ["il", "yatak", "damar"].includes(ayar.madenMod) ? ayar.madenMod : "il";
  // palet rengi → aile kodu (tonlarıyla); zemin 0
  const MD_RENK = new Map();
  if(MDJ){ MD_RENK.set((MDJ.bos.renk[0] << 16) | (MDJ.bos.renk[1] << 8) | MDJ.bos.renk[2], 0);
    for(const [k, a] of Object.entries(MDJ.aileler)) for(const t of a.tonlar) MD_RENK.set((t[0] << 16) | (t[1] << 8) | t[2], +k); }
  const madenPalVar = {};
  // seçili görünüme göre palet anahtarı: İller ve süzgeç yoksa özgün palet
  function madenPal(key){
    const mod = madenMod(), dur = mod !== "il" ? "z" : madenIzole ? "i" + madenIzole : "";
    if(!dur) return "pal:" + key;
    const pk = "pal:" + key + "|" + dur;
    if(!madenPalVar[pk]){ const d = katDizi[key]; if(!d) return "pal:" + key;
      const p = d.pal.slice(), z = MDJ.bos.renk;
      for(let i = 1; i < 256; i++){ const f = MD_RENK.get((p[4*i] << 16) | (p[4*i+1] << 8) | p[4*i+2]);
        if(!f || (dur !== "z" && String(f) === madenIzole)) continue;
        p[4*i] = z[0]; p[4*i+1] = z[1]; p[4*i+2] = z[2]; }
      G.kur("tKatPal", p, 256, 1, "RGBA", false, pk); madenPalVar[pk] = true; }
    return pk; }
  const madenGorunur = k => !madenIzole || String(k) === madenIzole;
  // görünümün aileleri ve payları: İller alan payı (alan ağırlıklı), Yataklar ve Damarlar sayı
  function madenListe(){ const mod = madenMod();
    return Object.entries(MDJ.aileler).map(([k, a]) => [k, a, mod === "il" ? a.pay : mod === "yatak" ? a.yatak : a.damar])
      .filter(([, a, v]) => v > 0 && (mod !== "il" || a.alan)).sort((x, y) => y[2] - x[2]); }
  /* --- doğal tehlikeler (Yeryüzü > Tehlike, 19 Aralık; uretim/tehlike/tehlike.py, yöntem uretim/tehlike/README.md).
     Sahibinin kararları: hem birleşik hem tek tek ("İkisi de"); birleşikte en yüksek tehlike, renk hangi tehlike, ton
     sınıf; seçici iki satır: Birleşik | Yer | Su | Hava, altında grubun tehlikeleri. Her görünüm kendi paletli haritası
     (data/tehlike_<ad>.png), ilk gerektiğinde yüklenir; hazırlanırken yükseklik görünür. Kart ve balon
     data/tehlike_veri.png (üçer tehlike bir kanalda: a·36 + b·6 + c) ve tehlike_veri2.png'den (yangın). */
  const TH = resimler.tehlikeJ && resimler.tehlikeJ.tehlikeler ? resimler.tehlikeJ : null;
  const TH_SU = TH && TH.gruplar.find(x => x.k === "su");
  if(TH && D.yatakJ && TH_SU){ TH.tehlikeler.yatak = D.yatakJ.tehlike; TH_SU.tehlikeler.push("yatak"); }
  const yatakGor = () => katman === "arazi" && ayar.araziMod === "tehlike" && thMod() === "yatak";
  const thIm = {}, thSon = {};
  const TH_GRUP = TH ? Object.fromEntries(TH.gruplar.flatMap(g => g.tehlikeler.map(t => [t, g.k]))) : {};
  const thMod = () => TH && TH.tehlikeler[ayar.tehlikeMod] ? ayar.tehlikeMod : "birlesik";
  function thRes(ad){ if(!(ad in thIm)){ thIm[ad] = null;
      resimYukle(`data/tehlike_${ad}.png`, false).then(im => { thIm[ad] = im; katmanSec(katman); }).catch(() => {}); }
    return thIm[ad]; }
  // noktadaki sınıflar {deprem: 0-5, ...}; veri yüklenmediyse null
  function thOku(lon, lat){
    const V = TH && veriGorsel("tehlike_veri"), V2 = TH && veriGorsel("tehlike_veri2"); if(!V || !V2) return null;
    const K = TH.kesit, W2 = V.naturalWidth, H2 = V.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return null;
    const p = pikselOku(V, x, y), q = pikselOku(V2, x, y), u = v => [Math.floor(v/36), Math.floor(v/6) % 6, v % 6];
    const [a, b, c] = u(p[0]), [d, e, f] = u(p[1]), [g, h, i] = u(p[2]);
    if(!a) return null;     // deprem sınıfı karada en az 1: 0 deniz
    return {deprem: a, volkan: b, tsunami: c, heyelan: d, cig: e, taskin: f, sel: g, tropik: h, firtina: i, yangin: q[0]}; }
  // birleşik haritanın kuralı (19 Aralık, sahibi görselle "C"): yalnız yüksek ve çok yüksek, en yüksek sınıf, eşitlikte üreticinin sırası
  function thEnYuksek(o){ let en = null; const e = TH.birlesik.esik ?? 2;
    for(const k of TH.birlesik.sira) if(o[k] >= e && (!en || o[k] > o[en])) en = k;
    return en; }
  const thRenk = (k, c) => `rgb(${TH.tehlikeler[k].tonlar[c].join(",")})`;
  function tehlikeSatirlari(lon, lat){
    const o = TH && thOku(lon, lat); if(!o) return "";
    const l = TH.birlesik.sira.filter(k => o[k] >= 2).sort((a, b) => o[b] - o[a]);
    if(!l.length) return kalem("Doğal tehlike", "belirgin değil", `<p class="soluk">On tehlikenin hepsi çok düşük ya da yok.</p>`, `rgb(${TH.bos.join(",")})`);
    return l.map(k => { const t = TH.tehlikeler[k];
      return kalem(t.ad, TH.sinif_ad[o[k]], `<p>${t.ne}</p><p class="soluk">${t.kaynak} Sınıflar: ${t.olcut}.</p>`, thRenk(k, o[k])); }).join(""); }

  /* --- ulaşım (Yeryüzü > Ulaşım, 20 Aralık; uretim/ulasim/ulasim.py, yöntem uretim/ulasim/README.md). Sahibinin
     kararları (belge/arastirma/ULASIM.md §6.1): dört araç (yaya, atlı, yük kervanı, nehir ve yelkenli), aylık, yolsuz
     arazi; görünümler: sahibinin noktaları arasında rota (21 Aralık: bant yok, yalnız ayaklar; telefonda anlık, 1/8°
     ızgara, 16 yönlü komşuluk), geçilebilirlik (araç ve aya göre günlük yol) ve önceden hesaplanmış doğal koridorlar.
     Kenar süresi uretim/ulasim/kural.py Hucreler.graf ile aynı formül; data/ulasim.json "denetim" süreleri uygulama
     testinde bu hesapla karşılaştırılır. Çizim Canvas2D (#ulasim): süre haritası denizde de (yelkenli) görünür. */
  const ULJ = resimler.ulasimJ && resimler.ulasimJ.kurallar ? resimler.ulasimJ : null;
  const UL_ARAC = ULJ ? ULJ.kurallar.araclar : [], UL_GOR = [["sure", "Rota"], ["gecis", "Geçilebilirlik"], ["koridor", "Doğal koridorlar"]];
  const ulGor = () => UL_GOR.some(g => g[0] === ayar.ulasimGor) ? ayar.ulasimGor : "sure";
  const ulArac = () => UL_ARAC.includes(ayar.ulasimArac) ? ayar.ulasimArac : "yaya";
  const ulAy = () => Number.isInteger(ayar.ulasimAy) && ayar.ulasimAy >= 0 && ayar.ulasimAy < 12 ? ayar.ulasimAy : 3;
  const ulasimModu = () => !!ULJ && katman === "arazi" && ayar.araziMod === "ulasim";
  let UL = null, ulYuk = false, ulIs = null;
  // sahibinin noktaları (20 Aralık: "çizgiler benim koyduğum noktalardan teker teker hesaplansın"): her dokunuş bir nokta,
  // yol ardışık iki nokta arasında ayak ayak; süre bantları son noktadan. ulAyak: "a|b|araç|ay" -> {p, tur, km, gun}
  let ulNok = []; const ulAyak = new Map();
  const ulSon = () => ulNok.length ? ulNok[ulNok.length - 1] : null;
  const ulCv = $("#ulasim"), ulC = ulCv.getContext("2d");
  function ulDizi(im){ const c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight;
    const g = c.getContext("2d", {willReadFrequently: true}); g.drawImage(im, 0, 0); return g.getImageData(0, 0, c.width, c.height).data; }
  function ulYukle(){ if(ulYuk || !ULJ) return; ulYuk = true;
    Promise.all([...["ulasim_a", "ulasim_b", "ulasim_c", "ulasim_koridor"].map(a => resimYukle(`data/${a}.png`)),
      fetch("data/ulasim_nehir.json", {cache: "no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null)]).then(async ([a, b, c, k, NJ]) => {
      // adımlar ayrı işlerde: tek parça iken katmanın ilk açılışı CPU x4'te ~570 ms donuyordu (29 Aralık)
      const nefes = () => new Promise(r => setTimeout(r, 0));
      const Z = ULJ.izgara, w = Z.w, h = Z.h, n = w*h, pa = ulDizi(a), pb = ulDizi(b); await nefes(); const pc = ulDizi(c), pk = ulDizi(k), Bz = Z.bounds; await nefes();
      const U = {w, h, n, B: Bz, sinif: new Uint8Array(n), egim: new Float64Array(n), nyon: new Uint8Array(n), bit: new Uint32Array(n),
        bit2: new Uint16Array(n), nq: new Uint8Array(n), kor: new Uint8Array(n), lat: new Float64Array(h), lon: new Float64Array(w), hiz: {}};
      for(let i = 0; i < n; i++){ const q = 4*i; U.sinif[i] = pa[q]; U.egim[i] = pa[q+1]/255; U.nyon[i] = pa[q+2];
        U.bit[i] = (pb[q] << 16) | (pb[q+1] << 8) | pb[q+2]; U.bit2[i] = (pc[q] << 8) | pc[q+1]; U.nq[i] = pc[q+2]; U.kor[i] = pk[q]; }
      for(let y = 0; y < h; y++) U.lat[y] = Bz[3] - (y + 0.5)*(Bz[3]-Bz[1])/h;
      for(let x = 0; x < w; x++) U.lon[x] = Bz[0] + (x + 0.5)*(Bz[2]-Bz[0])/w;
      // rüzgâr ve akıntı: hücre başına en yakın blok (kural.py Hucreler.oku ile aynı)
      const R = D.R, Dl = R.dolasim; U.rb = new Int32Array(n); U.ab = new Int32Array(n);
      const sutun = (blok, son) => Int32Array.from({length: w}, (_, x) => Math.min(Math.max(Math.floor((U.lon[x]-Bz[0])/((Bz[2]-Bz[0])/R.w*blok)), 0), son)),
        bj = Dl && sutun(Dl.blok, Dl.w-1), aj = Dl && sutun(Dl.akinti_blok, Dl.akinti_w-1);
      if(Dl) for(let y = 0; y < h; y++){ const bi = Math.min(Math.max(Math.floor((Bz[3]-U.lat[y])/((Bz[3]-Bz[1])/R.h*Dl.blok)), 0), Dl.h-1),
          ai = Math.min(Math.max(Math.floor((Bz[3]-U.lat[y])/((Bz[3]-Bz[1])/R.h*Dl.akinti_blok)), 0), Dl.akinti_h-1);
        for(let x = 0; x < w; x++){ U.rb[y*w + x] = bi*Dl.w + bj[x]; U.ab[y*w + x] = ai*Dl.akinti_w + aj[x]; } }
      await nefes(); ulNehirKur(U, NJ); await nefes();
      // 16 yönlü komşuluk; kenar boyu ve yönü satıra bağlı (kural.kenarlar)
      const Y0 = [[0,1],[1,0],[1,1],[1,-1],[1,2],[2,1],[1,-2],[2,-1]]; U.yon = [...Y0, ...Y0.map(([a, b]) => [-a, -b])];
      U.ara = U.yon.map(([di, dj]) => Math.abs(di) + Math.abs(dj) !== 3 ? null
        : [[Math.abs(di) === 2 ? Math.sign(di) : 0, Math.abs(dj) === 2 ? Math.sign(dj) : 0], [Math.abs(di) === 1 ? di : Math.sign(di), Math.abs(dj) === 1 ? dj : Math.sign(dj)]]);
      const dla = (Bz[3]-Bz[1])/h*Math.PI/180, dlo = (Bz[2]-Bz[0])/w*Math.PI/180, RK = 6371.0;
      U.km = new Float64Array(h*16); U.yn = new Float64Array(h*16);
      for(let y = 0; y < h; y++) U.yon.forEach(([di, dj], k) => { const orta = (U.lat[y] - di*(Bz[3]-Bz[1])/h/2)*Math.PI/180;
        const ku = -di*dla*RK, dg = dj*dlo*RK*Math.cos(orta); U.km[y*16 + k] = Math.hypot(ku, dg);
        U.yn[y*16 + k] = ((Math.atan2(dg, ku) % (2*Math.PI)) + 2*Math.PI) % (2*Math.PI); });
      UL = U; katmanSec(katman); }).catch(e => { console.error(e); ulYuk = false; }); }
  // nehir ağı (data/ulasim_nehir.json, kural.Hucreler.nehir_kenar): nehir düğümü k, ızgara düğümlerinden sonra n + k.
  // Kol kenarı e akış yönünde a -> b; komşuluk kodu 2e (aşağı) ya da 2e + 1 (yukarı, b -> a).
  function ulNehirKur(U, NJ){ U.nR = 0; if(!NJ || !NJ.hucre) return;
    const R = NJ.hucre.length, E = NJ.a.length; U.nR = R; U.nh = Int32Array.from(NJ.hucre); U.rn = new Int32Array(U.n).fill(-1);
    for(let k = 0; k < R; k++) U.rn[U.nh[k]] = k;
    const ne = U.ne = {a: Int32Array.from(NJ.a), b: Int32Array.from(NJ.b), km: Float64Array.from(NJ.km, v => v/100), q: Float64Array.from(NJ.q),
      s: Float64Array.from(NJ.s, v => v/1e6), kol: Int32Array.from(NJ.kol), u0: Float64Array.from(NJ.u0, v => v/100), u1: Float64Array.from(NJ.u1, v => v/100), rejim: NJ.rejim, sure: {}};
    const bas = new Int32Array(R + 1); for(let e = 0; e < E; e++){ bas[ne.a[e] + 1]++; bas[ne.b[e] + 1]++; }
    for(let k = 0; k < R; k++) bas[k + 1] += bas[k];
    const yer = bas.slice(0, R), adj = new Int32Array(2*E);
    for(let e = 0; e < E; e++){ adj[yer[ne.a[e]]++] = 2*e; adj[yer[ne.b[e]]++] = 2*e + 1; }
    U.nbas = bas; U.nadj = adj;
    // hücrenin temsil kenarı (en büyük debili): ayrıntı kartında akış ve tekne hızı
    U.nTem = new Int32Array(R).fill(-1); for(let e = 0; e < E; e++) for(const k of [ne.a[e], ne.b[e]]) if(U.nTem[k] < 0 || ne.q[e] > ne.q[U.nTem[k]]) U.nTem[k] = e;
    // göl ve deniz bağları: nehir düğümünden ve su hücresinden
    U.bagN = Array.from({length: R}, () => []); U.bagW = new Map();
    for(const [k, w2, km, yn] of NJ.bag){ const b2 = [w2, km/100, yn/1000]; U.bagN[k].push(b2);
      if(!U.bagW.has(w2)) U.bagW.set(w2, []); U.bagW.get(w2).push([k, km/100, yn/1000]); } }
  // tekne yer hızı (m/s): v (v + işaret·u)² = K'nin kökü, ikiye bölmeyle (kural._yer_hizi ile aynı adımlar)
  function ulTekne(u, isaret, K){ let lo = isaret < 0 ? u : 0, hi = lo + 10;
    for(let k = 0; k < 60; k++){ const m = (lo + hi)/2, t = m + isaret*u, f = m*t*t - K; if(f < 0) lo = m; else hi = m; }
    return (lo + hi)/2; }
  // ayın nehir kenarı süreleri (gün): aşağı a -> b, yukarı b -> a; kapalıysa sonsuz. Akış hızı Manning, derinlik debiden.
  function ulNehirSure(ay){ const ne = UL.ne; if(ne.sure[ay]) return ne.sure[ay];
    const K = ULJ.kurallar, E = ne.a.length, asagi = new Float64Array(E).fill(Infinity), yukari = new Float64Array(E).fill(Infinity), akis = new Float64Array(E);
    const kmg = v => v*3.6*K.nehir_saat;
    for(let e = 0; e < E; e++){ const r = ne.rejim[ne.kol[e]], Qm = ne.q[e]*((r ? r[ay] : 100)/100);
      const Qx = Math.max(Qm, 1e-6), w = K.genis[0]*Math.pow(Qx, K.genis[1]), d = Math.pow(Qx*K.nehir_n/(w*Math.sqrt(Math.max(ne.s[e], K.nehir_egim_alt))), 0.6), u = Qx/(w*d); akis[e] = u;
      if(Qm < K.nehir_q || u > K.nehir_v_ust || !((UL.bit2[UL.nh[ne.a[e]]] >> ay) & 1) || !((UL.bit2[UL.nh[ne.b[e]]] >> ay) & 1)) continue;
      asagi[e] = ne.km[e]/kmg(ulTekne(u, -1, K.nehir_guc)); yukari[e] = ne.km[e]/kmg(ulTekne(u, 1, K.nehir_guc)); }
    return ne.sure[ay] = {asagi, yukari, akis}; }
  // kara hücresinin hızı, km/gün (kural.Hucreler.kara_hiz)
  function ulKaraHiz(arac, ay){ const ak = arac + "|" + ay; if(UL.hiz[ak]) return UL.hiz[ak];
    const K = ULJ.kurallar, k = K.kara[arac === "su" ? "yaya" : arac], O = K.ortu, S = K.sinif, f = new Float64Array(UL.n);
    const sk = arac === "su" ? (K.su_kara ?? 1) : 1;   // tekne kipinde karada tekne ve yük taşınır (kural.SU_KARA)
    const ft = S.map(s => s === "buz" ? k.buz : O[s] ?? 0);
    for(let i = 0; i < UL.n; i++){ const s = UL.sinif[i]; if(s < 2) continue;
      let v = ft[s]; if((UL.bit[i] >> ay) & 1) v *= K.islak; if((UL.bit[i] >> (12 + ay)) & 1) v *= k.kar;
      f[i] = k.kmh*sk*k.saat*v*UL.egim[i]; }
    return UL.hiz[ak] = f; }
  const ulMod = x => x - 2*Math.PI*Math.floor(x/(2*Math.PI));
  // yelkenli kenarı, gün (kural.deniz_sure): a, b uçların rüzgârı ve akıntısı ortalanır
  function ulDeniz(a, b, km, yon, ay){ const c = ULJ.kurallar.deniz, dol = D.dol; if(!dol) return Infinity;
    const uu = (dol.u[ay][UL.rb[a]] + dol.u[ay][UL.rb[b]])/2, vv = (dol.v[ay][UL.rb[a]] + dol.v[ay][UL.rb[b]])/2;
    const W0 = Math.min(Math.hypot(uu, vv), c.w_ust), te = Math.abs(ulMod(Math.atan2(uu, vv) + Math.PI - yon + Math.PI) - Math.PI), k = c.k;
    let hz = k[0] + k[1]*W0 + k[2]*W0*Math.cos(te) + k[3]*W0*Math.cos(2*te) + k[4]*W0*W0;
    if(dol.au){ const ia = UL.ab[a], ib = UL.ab[b], cu = ((dol.akDeniz[ia] ? dol.au[ay][ia] : 0) + (dol.akDeniz[ib] ? dol.au[ay][ib] : 0))/2,
        cv = ((dol.akDeniz[ia] ? dol.av[ay][ia] : 0) + (dol.akDeniz[ib] ? dol.av[ay][ib] : 0))/2;
      hz += (cu*Math.sin(yon) + cv*Math.cos(yon))*86.4; }
    return km/(Math.max(hz, c.hiz_alt)*(c.verim ?? 1)); }
  // en hızlı yol (Dijkstra, ikili yığın); her ~40.000 düğümde bir yol verir (dilimli iş kuyruğu)
  function* ulDijkstra(arac, ay, kaynak, bitti, hedef = -1){
    const U = UL, n = U.n, w = U.w, h = U.h, K = ULJ.kurallar, vk = ulKaraHiz(arac, ay), su = arac === "su";
    const binis = K.binis, nR = su ? U.nR : 0, NN = n + nR, ns = nR ? ulNehirSure(ay) : null, ne = U.ne;
    const kara = i => U.sinif[i] >= 2, acik = i => (U.bit2[i] >> ay) & 1;
    const gecer = i => U.sinif[i] >= 2 || (su && U.sinif[i] < 2 && ((U.bit2[i] >> ay) & 1));
    // oe: düğüme nehir kenarıyla gelindiyse kenar kodu (çizim kolun kendi eğrisini izler)
    const d = new Float64Array(NN).fill(Infinity), o = new Int32Array(NN).fill(-1), oe = new Int32Array(NN).fill(-1), bitmis = new Uint8Array(NN);
    let hk = new Float64Array(1 << 16), hd = new Int32Array(1 << 16), hn = 0;
    const it = (k, v) => { if(hn >= hk.length){ const a = new Float64Array(hk.length*2), b = new Int32Array(hk.length*2); a.set(hk); b.set(hd); hk = a; hd = b; }
      let i = hn++; while(i > 0){ const p = (i - 1) >> 1; if(hk[p] <= k) break; hk[i] = hk[p]; hd[i] = hd[p]; i = p; } hk[i] = k; hd[i] = v; };
    const al = () => { const v = hd[0], sk = hk[--hn], sd = hd[hn]; let i = 0;
      while(true){ let c = 2*i + 1; if(c >= hn) break; if(c + 1 < hn && hk[c+1] < hk[c]) c++; if(hk[c] >= sk) break; hk[i] = hk[c]; hd[i] = hd[c]; i = c; }
      hk[i] = sk; hd[i] = sd; return v; };
    const gev = (v, t, u, kod) => { if(t < d[v]){ d[v] = t; o[v] = u; oe[v] = kod; it(t, v); } };
    // nehir düğümü ile göl ya da deniz hücresi arasında: kısa suda yol, denize geçişte gemi değişimi (biniş)
    const bagS = (wc, km, yn) => (km ? ulDeniz(wc, wc, km, yn, ay) : 0) + (U.sinif[wc] === 0 ? binis : 0);
    d[kaynak] = 0; it(0, kaynak); let say = 0;
    while(hn){ const u = al(); if(bitmis[u]) continue; bitmis[u] = 1; if(u === hedef) break;
      const du = d[u];
      if(u >= n){ const k = u - n, c = U.nh[k];
        if(kara(c) && !bitmis[c]) gev(c, du, u, -1);       // iniş
        for(let j = U.nbas[k]; j < U.nbas[k + 1]; j++){ const kod = U.nadj[j], e = kod >> 1, yuk = kod & 1, v = n + (yuk ? ne.a[e] : ne.b[e]);
          if(!bitmis[v]){ const s = yuk ? ns.yukari[e] : ns.asagi[e]; if(s < Infinity) gev(v, du + s, u, kod); } }
        for(const [wc, km, yn] of U.bagN[k]) if(!bitmis[wc] && acik(wc)) gev(wc, du + bagS(wc, km, yn), u, -1);
        if(++say % 40000 === 0) yield;
        continue; }
      const y = (u / w) | 0, x = u - y*w, ku = kara(u);
      if(nR){ const k = U.rn[u];
        if(k >= 0 && ku && !bitmis[n + k]) gev(n + k, du + binis, u, -1);   // biniş
        if(!ku && acik(u)){ const L = U.bagW.get(u); if(L) for(const [k2, km, yn] of L) if(!bitmis[n + k2]) gev(n + k2, du + bagS(u, km, yn), u, -1); } }
      for(let k = 0; k < 16; k++){ const [di, dj] = U.yon[k], y2 = y + di, x2 = x + dj;
        if(y2 < 0 || y2 >= h || x2 < 0 || x2 >= w) continue; const v = y2*w + x2;
        if(bitmis[v] || !gecer(v)) continue;
        const ar = U.ara[k]; if(ar){ let ok = true;
          for(const [a, b] of ar){ const ya = y + a, xa = x + b; if(ya < 0 || ya >= h || xa < 0 || xa >= w || !gecer(ya*w + xa)){ ok = false; break; } }
          if(!ok) continue; }
        const km = U.km[y*16 + k], yn = U.yn[y*16 + k], kv = kara(v); let s;
        if(ku && kv) s = km/2*(1/vk[u] + 1/vk[v]);
        else if(!ku && !kv) s = ulDeniz(u, v, km, yn, ay);
        else if(ku) s = ulDeniz(v, v, km, yn, ay)/2 + km/2/vk[u] + binis;
        else s = ulDeniz(u, u, km, yn, ay)/2 + km/2/vk[v];
        gev(v, du + s, u, -1); }
      if(++say % 40000 === 0) yield; }
    bitti(d, o, oe); }
  const ulHucre = (lon, lat) => { if(!UL) return -1; const x = Math.floor((lon-UL.B[0])/(UL.B[2]-UL.B[0])*UL.w), y = Math.floor((UL.B[3]-lat)/(UL.B[3]-UL.B[1])*UL.h);
    return x < 0 || y < 0 || x >= UL.w || y >= UL.h ? -1 : y*UL.w + x; };
  const ulGecer = (i, arac, ay) => i >= 0 && (UL.sinif[i] >= 2 || (arac === "su" && UL.sinif[i] < 2 && ((UL.bit2[i] >> ay) & 1)));
  // süre haritası: başlangıç, araç ya da ay değişince yeniden
  const ulAyakAd = (a, b, arac, ay) => `${a}|${b}|${arac}|${ay}`;
  // nehir kenarının eğrisi: su.json kolunun u0..u1 arası (köşe sırası, kesirli), yukarı giderken ters
  function ulNehirEgri(kod){ const ne = UL.ne, e = kod >> 1, u0 = ne.u0[e], u1 = ne.u1[e], kol = SU && SU.kol ? SU.kol[ne.kol[e]] : null;
    if(!kol) return null; const P = kol.p, m = P.length/2, at = u => { const a = Math.min(Math.floor(u), m - 2), t = u - a;
      return [P[2*a] + t*(P[2*a+2] - P[2*a]), P[2*a+1] + t*(P[2*a+3] - P[2*a+1])]; };
    const r = [at(u0)]; for(let a = Math.floor(u0) + 1; a < u1; a++) r.push([P[2*a], P[2*a+1]]); r.push(at(u1));
    return kod & 1 ? r.reverse() : r; }
  // öncül zincirinden yol: p (lon, lat), tur[k] p[k-1] -> p[k] parçasının türü (kara, nehir, deniz), km, gun
  function ulZincir(d, o, hi, arac, ay, oe){ if(!(d[hi] < Infinity)) return {p: [], tur: [], km: 0, gun: Infinity};
    const nok = []; let x = hi, km = 0; while(x >= 0){ nok.push(x); x = o[x]; if(nok.length > UL.n + (UL.nR || 0)) break; }
    nok.reverse(); const n = UL.n, hcr = i => i < n ? i : UL.nh[i - n], yer = i => { const c = hcr(i); return [UL.lon[c % UL.w], UL.lat[(c / UL.w) | 0]]; };
    const uz = (a, b) => { const la = (a[1]+b[1])/2*Math.PI/180; return Math.hypot((b[1]-a[1])*Math.PI/180*6371, (b[0]-a[0])*Math.PI/180*6371*Math.cos(la)); };
    const p = [yer(nok[0])], tur = ["kara"], neden = {};
    // tekne kipinde kara adımının nedeni: adımın iki ucu açık nehir hücresiyse kestirme (kıvrımı kesmek); çevresinde (±3 hücre, ~40 km)
    // açık nehir varsa nehre varış; çevredeki nehirlerin hepsi bu ay kapalıysa en çok görülen kapanma nedeni; nehir yoksa varış
    const acikMi = c => { const k = UL.rn[c]; if(k < 0) return null; const e = UL.nTem[k]; return e < 0 ? null : ulNehirNeden(e, ay); };
    const nedenAl = (a, b) => { const na = acikMi(a), nb = acikMi(b);
      if(UL.rn[a] >= 0 && UL.rn[b] >= 0 && na === null && nb === null && UL.nTem[UL.rn[a]] >= 0 && UL.nTem[UL.rn[b]] >= 0) return "kestirme";
      const x0 = b % UL.w, y0 = (b / UL.w) | 0, say = {}; let var_ = false;
      for(let dy = -3; dy <= 3; dy++) for(let dx = -3; dx <= 3; dx++){ const x = x0 + dx, y = y0 + dy; if(x < 0 || y < 0 || x >= UL.w || y >= UL.h) continue;
        const c = y*UL.w + x, k = UL.rn[c]; if(k < 0 || UL.nTem[k] < 0) continue; const n2 = ulNehirNeden(UL.nTem[k], ay);
        if(n2 === null) return "ulasma"; var_ = true; say[n2] = (say[n2] || 0) + 1; }
      return var_ ? Object.entries(say).sort((p, q) => q[1] - p[1])[0][0] : "ulasma"; };
    for(let k = 1; k < nok.length; k++){ const a = nok[k-1], b = nok[k];
      if(a >= n && b >= n && oe && oe[b] >= 0){ km += UL.ne.km[oe[b] >> 1];
        const eg = ulNehirEgri(oe[b]) || [yer(b)]; for(const q of eg){ p.push(q); tur.push("nehir"); } continue; }
      const q = yer(b), son = p[p.length - 1]; if(q[0] === son[0] && q[1] === son[1]) continue;     // biniş, iniş
      const t = UL.sinif[hcr(a)] < 2 || UL.sinif[hcr(b)] < 2 ? "deniz" : "kara", dk = uz(son, q);
      if(t === "kara" && arac === "su" && UL.nR){ const nd = nedenAl(hcr(a), hcr(b)); neden[nd] = (neden[nd] || 0) + dk; }
      km += dk; p.push(q); tur.push(t); }
    return {p, tur, km, gun: d[hi], neden}; }
  function ulTazele(){ ulResim = null; ulCizilen = null; secimYenile(); hudYaz(); ulKartYaz(); if(!katmanLevha.hidden) katmanLevhaYaz(); aciklamaYaz(); ciz(); }
  function ulHesapla(){ if(!UL || !ulNok.length || ulGor() !== "sure") return;
    const arac = ulArac(), ay = ulAy(), tum = `${arac}|${ay}|` + ulNok.map(n => n.i).join(",");
    if(ulIs && ulIs.tum === tum) return;
    if(!ulNok.slice(1).some((n, k) => !ulAyak.has(ulAyakAd(ulNok[k].i, n.i, arac, ay)))) return;
    const nok = ulNok.slice(); let g = null; g = (function*(){
      for(let k = 0; k + 1 < nok.length; k++){ const a = nok[k].i, b = nok[k+1].i, ad = ulAyakAd(a, b, arac, ay); if(ulAyak.has(ad)) continue;
        if(!ulGecer(a, arac, ay) || !ulGecer(b, arac, ay)){ ulAyak.set(ad, {p: [], tur: [], km: 0, gun: Infinity}); continue; }
        let r = null; for(const it = ulDijkstra(arac, ay, a, (d, o, oe) => { r = ulZincir(d, o, b, arac, ay, oe); }, b); !it.next().done; ){ if(ulIs !== g) return; yield; }
        ulAyak.set(ad, r); }
      ulIs = null; ulTazele(); })();
    g.tum = tum; ulIs = g; isEkle(g, true); }
  // ayaklar (yol sırasıyla); hesaplanmamış ayak null
  const ulAyaklar = () => ulNok.slice(1).map((n, k) => ulAyak.get(ulAyakAd(ulNok[k].i, n.i, ulArac(), ulAy())) || null);
  // yeni nokta: önceki noktadan ayak hedefte duran aramayla
  function ulNoktaEkle(n){ const i = ulHucre(n.lon, n.lat); if(i < 0) return; const son = ulSon(); if(son && son.i === i) return;
    ulNok.push({i, lon: n.lon, lat: n.lat}); ulHesapla(); ulCizilen = null; }
  function ulSifirla(){ ulNok = []; ulAyak.clear(); ulIs = null; ulCizilen = null; ulResim = null; }
  // renkler: kadran şeridi (magma'nın ters yarısı), geçilebilirlik (yavaş kırmızı, hızlı yeşil-mavi)
  const UL_SURE = [[252,253,191],[254,224,139],[253,174,97],[244,109,67],[215,48,39],[165,15,21],[122,4,61],[73,0,106],[36,0,60]];
  const UL_HIZ_ESIK = [5, 10, 15, 20, 30, 45, 70, 120, 200], UL_HIZ = [[103,0,13],[203,24,29],[241,105,19],[253,174,107],[254,224,144],[199,233,180],[127,205,187],[65,182,196],[29,145,192],[34,94,168]];
  let ulResim = null, ulCizilen = null;
  function ulResimKur(){ const gor = ulGor(), arac = ulArac(), ay = ulAy(), imza = gor + "|" + arac + "|" + ay;
    if(ulResim && ulResim.imza === imza) return ulResim;
    const c = document.createElement("canvas"); c.width = UL.w; c.height = UL.h; const g = c.getContext("2d"), im = g.createImageData(UL.w, UL.h), p = im.data;
    // koridor (22 Aralık, sahibi görselle sorulan seçeneklerden "A: Bant, karartılmış zemin"): bütün kara karartılır, yoğunluk
    // magma rampasıyla (koyu mor, kırmızı, turuncu, açık sarı); önceki sarı-turuncu bant aynı tonlardaki araziyle karışıyordu
    if(gor === "koridor"){ for(let i = 0; i < UL.n; i++){ if(UL.sinif[i] < 2) continue; const t = Math.pow(UL.kor[i]/255, 0.6), c = ulMagma(t), q = 4*i;
        p[q] = c[0]; p[q+1] = c[1]; p[q+2] = c[2]; p[q+3] = Math.round(255*(0.62 + 0.36*t)); } }
    else if(gor === "gecis"){ const vk = ulKaraHiz(arac, ay);
      for(let i = 0; i < UL.n; i++){ let v; const q = 4*i;
        if(UL.sinif[i] >= 2) v = vk[i];
        else if(arac === "su" && ((UL.bit2[i] >> ay) & 1)){ const y = (i / UL.w) | 0; let s = 0; for(let k = 0; k < 16; k++) s += U_km1(y, k)/ulDeniz(i, i, U_km1(y, k), UL.yn[y*16 + k], ay); v = s/16; }
        else continue;
        let c2 = 0; while(c2 < UL_HIZ_ESIK.length && v >= UL_HIZ_ESIK[c2]) c2++; const r = UL_HIZ[c2];
        p[q] = r[0]; p[q+1] = r[1]; p[q+2] = r[2]; p[q+3] = UL.sinif[i] >= 2 ? 215 : 150; } }
    g.putImageData(im, 0, 0); return ulResim = {imza, c}; }
  const U_km1 = (y, k) => UL.km[y*16 + k];
  // magma (Smith ve van der Walt, matplotlib) sekiz durak; ilk durak zeminin koyu rengi
  const UL_MAGMA = [[11,17,22],[40,11,84],[101,21,110],[159,42,99],[212,72,66],[245,125,21],[250,193,39],[252,255,164]];
  const ulMagma = t => { const x = Math.min(0.9999, Math.max(0, t))*(UL_MAGMA.length - 1), a = Math.floor(x), f = x - a;
    return UL_MAGMA[a].map((c, j) => Math.round(c + f*(UL_MAGMA[a+1][j] - c))); };
  function ulasimCiz(){
    const acik = ulasimModu() && !!UL, imza = `${acik}|${ulGor()}|${ulArac()}|${ulAy()}|${ulNok.map(n => n.i).join(",")}|${ulAyaklar().filter(Boolean).length}`;
    if(ulCizilen && ulCizilen.imza === imza && harekette() && ustKay(ulCv, ulCizilen)) return;
    ulCv.style.transform = ""; ulCizilen = {ox, oy, olcek, imza};
    if(!acik){ if(!ulCv.hidden){ ulCv.width = ulCv.width; ulCv.hidden = true; } return; }
    ulCv.hidden = false;
    const [w, h] = ustBoy(ulCv);
    ulC.setTransform(1,0,0,1,0,0); ulC.clearRect(0, 0, w, h);
    const sx = (B[2]-B[0])/W, sy = (B[3]-B[1])/H, kx = olcek/sx, ky = olcek/sy;
    ulC.setTransform(dpr*kx, 0, 0, dpr*ky, dpr*(ox - B[0]*kx), dpr*(oy + B[3]*ky));
    const Rm = ulResimKur(); ulC.imageSmoothingEnabled = ulGor() === "koridor";   // koridor sürekli bir alan: yumuşak
    ulC.drawImage(Rm.c, UL.B[0], -UL.B[3], UL.B[2]-UL.B[0], UL.B[3]-UL.B[1]);
    ulC.setTransform(dpr, 0, 0, dpr, 0, 0);
    // tekne kipinde bu ay tekneye kapalı nehir kesimleri soluk (donuk, debi düşük, çağlayan)
    if(ulArac() === "su" && UL.nR){ const kap = ulKapali(ulAy()), gw = ulCv.width/dpr, gh = ulCv.height/dpr;
      ulC.lineCap = "butt"; ulC.lineJoin = "round"; ulC.beginPath();
      for(const g of kap){ let ic = false; const X = g.map(q => ekranX(q[0])), Y = g.map(q => ekranY(q[1]));
        for(let k = 0; k < X.length; k++) if(X[k] > -20 && X[k] < gw + 20 && Y[k] > -20 && Y[k] < gh + 20){ ic = true; break; }
        if(!ic) continue; ulC.moveTo(X[0], Y[0]); for(let k = 1; k < X.length; k++) ulC.lineTo(X[k], Y[k]); }
      // önce alttaki mavi nehri örten koyu kılıf, üstünde seyrek açık gri kesik çizgi
      ulC.strokeStyle = "rgba(78,72,62,.8)"; ulC.lineWidth = 3; ulC.stroke();
      ulC.strokeStyle = "rgba(205,210,214,.85)"; ulC.lineWidth = 1.3; ulC.setLineDash([2, 4]); ulC.stroke(); ulC.setLineDash([]); }
    if(ulGor() === "sure"){ ulC.lineCap = "round"; ulC.lineJoin = "round";
      const ayk = ulAyaklar().filter(y => y && y.p.length > 1);
      const ciz1 = (renk, gen, tur) => { ulC.strokeStyle = renk; ulC.lineWidth = gen; ulC.beginPath();
        for(const yol of ayk){ let acik2 = false;
          for(let k = 1; k < yol.p.length; k++){ if(tur && yol.tur[k] !== tur){ acik2 = false; continue; }
            if(!acik2){ ulC.moveTo(ekranX(yol.p[k-1][0]), ekranY(yol.p[k-1][1])); acik2 = true; }
            ulC.lineTo(ekranX(yol.p[k][0]), ekranY(yol.p[k][1])); } } ulC.stroke(); };
      if(ayk.length){ ciz1("rgba(11,17,22,.8)", 5.5); ciz1("#f6f1e7", 2.8, "kara"); ciz1("#5ad1ff", 2.8, "deniz"); ciz1("#3f8cff", 2.8, "nehir"); }
      // noktalar sırayla numaralı; son nokta (bantların kaynağı) büyük
      ulC.textAlign = "center"; ulC.textBaseline = "middle"; ulC.font = "600 9px system-ui, sans-serif";
      ulNok.forEach((n, k) => { const X = ekranX(n.lon), Y = ekranY(n.lat), son = k === ulNok.length - 1, r = son ? 7.5 : 6.5;
        ulC.fillStyle = son ? "#f6f1e7" : "#d9d2c3"; ulC.strokeStyle = "rgba(11,17,22,.85)"; ulC.lineWidth = 2;
        ulC.beginPath(); ulC.arc(X, Y, r, 0, 2*Math.PI); ulC.fill(); ulC.stroke();
        ulC.fillStyle = "#1b1f24"; ulC.fillText(String(k + 1), X, Y + 0.5); });
      const ay2 = ulAyaklar(); let top = 0; ulC.font = "600 11px system-ui, sans-serif"; ulC.textAlign = "left"; ulC.lineWidth = 3; ulC.strokeStyle = "rgba(11,17,22,.85)"; ulC.fillStyle = "#f6f1e7";
      ulNok.forEach((n, k) => { if(!k) return; const y = ay2[k-1]; if(!y) return; top += y.gun; const t = top < Infinity ? ulGun(top) : "yol yok";
        ulC.strokeText(t, ekranX(n.lon) + 11, ekranY(n.lat) + 0.5); ulC.fillText(t, ekranX(n.lon) + 11, ekranY(n.lat) + 0.5); }); } }
  const ulRota = () => ulasimModu() && !!UL && ulGor() === "sure";
  const ulKart = $("#ul-kart"), ulDeger = $("#ul-deger"), ulAlt = $("#ul-alt"), ulAracEl = $("#ul-arac");
  function ulKartYaz(){ const ac = ulasimModu() && !!UL && ulGor() !== "koridor" && !document.body.classList.contains("olcum");
    if(ulKart.hidden === ac){ ulKart.hidden = !ac; yerOlc(); } if(!ac) return;
    const K = ULJ.kurallar, ar = ulArac(), ay = AYLAR[ulAy()], kisa = {yaya: "Yaya", atli: "Atlı", kervan: "Kervan", su: "Tekne, gemi"};
    const h = K.araclar.map(a => `<button role="radio" data-ularac="${a}" aria-checked="${a === ar}" aria-label="${K.arac_ad[a]}">${kisa[a] || K.arac_ad[a]}</button>`).join("");
    if(ulAracEl.innerHTML !== h) ulAracEl.innerHTML = h;
    const dg = $("#ul-geri").parentNode; dg.hidden = ulGor() !== "sure";
    $("#ul-geri").disabled = $("#ul-temizle").disabled = !ulNok.length;
    if(ulGor() === "gecis"){ ulDeger.textContent = "Günlük yol"; ulAlt.textContent = `${ay} · bir yere dokunun, km/gün yazar`; return; }
    if(!ulNok.length){ ulDeger.textContent = "Başlangıca dokunun"; ulAlt.textContent = `${ay} · her dokunuş yeni nokta, noktaya yeniden dokunmak kaldırır`; return; }
    if(ulNok.length === 1){ ulDeger.textContent = ulGecer(ulNok[0].i, ar, ulAy()) ? "Başlangıç" : "Başlangıç bu araçla geçilmez";
      ulAlt.textContent = `${ay} · sonraki noktaya dokunun`; return; }
    const T = ulToplam();
    if(!T){ ulDeger.textContent = "Hesaplanıyor"; ulAlt.textContent = `${ay} · ${ulNok.length} nokta`; return; }
    ulDeger.textContent = T.gun < Infinity ? `${ulGun(T.gun)} · ${bin(Math.round(T.km/10)*10)} km` : "Ulaşılamaz";
    ulAlt.textContent = `${ay} · ${ulNok.length} nokta · ` + T.ayak.map((y, k) => `${k + 1}→${k + 2} ${y.gun < Infinity ? ulGun(y.gun) + ulNedenYaz(y) : "yol yok"}`).join(", "); }
  // tekne ayağında karada geçen yolun nedenleri: "(karada 120 km: nehir donuk 80, kestirme 40)"; 5 km altı yazılmaz
  function ulNedenYaz(y){ if(!y.neden) return ""; const g = Object.entries(y.neden).filter(([, v]) => v >= 5).sort((a, b) => b[1] - a[1]);
    if(!g.length) return ""; const top = g.reduce((t, [, v]) => t + v, 0);
    return ` (karada ${bin(Math.round(top))} km: ${g.map(([k, v]) => `${UL_NEDEN[k]} ${bin(Math.round(v))}`).join(" · ")})`; }
  ulAracEl.addEventListener("click", e => { const b = e.target.closest("[data-ularac]"); if(!b) return; ayar.ulasimArac = b.dataset.ularac; ayarYaz(); katmanSec("arazi"); });
  $("#ul-geri").addEventListener("click", () => { if(!ulNok.length) return; ulNok.pop(); ulCizilen = null; ulResim = null; if(ulNok.length) ulHesapla(); else ulSifirla(); ulTazele(); });
  $("#ul-temizle").addEventListener("click", () => { ulSifirla(); ulTazele(); });
  // haritaya kısa dokunuş (süre görünümünde): noktaya yakınsa kaldırır, değilse yeni nokta; dönüş çift dokunuşta geri almak için
  function ulRotaDokun(q){ const k = ulNok.findIndex(n => Math.hypot(ekranX(n.lon) - q.x, ekranY(n.lat) - q.y) < 22);
    if(k >= 0){ const n = ulNok.splice(k, 1)[0]; ulCizilen = null; ulResim = null; if(ulNok.length) ulHesapla(); else ulSifirla(); ulTazele(); return {sil: n, k}; }
    const n0 = ulNok.length; ulNoktaEkle(noktaAl(q.x, q.y)); ulTazele(); return ulNok.length > n0 ? {ekle: true} : null; }
  const ulGun = g => g < 1.5 ? `${virgul((g*24 < 10 ? (g*24).toFixed(1) : Math.round(g*24).toString()))} saat` : `${bin(Math.round(g))} gün`;
  // dokunuş: yeni nokta (ilk dokunuş başlangıç); yol noktadan noktaya
  function ulBasla(n){ if(ulHucre(n.lon, n.lat) < 0) return; ulSifirla(); ulNoktaEkle(n); hudYaz(); aciklamaYaz(); ciz(); }
  // toplam: bütün ayaklar hazırsa {gun, km, n}; bekleyen varsa null
  function ulToplam(){ const a = ulAyaklar(); if(a.some(y => !y)) return null;
    return {gun: a.reduce((t, y) => t + y.gun, 0), km: a.reduce((t, y) => t + y.km, 0), ayak: a}; }
  function ulasimOzet(n){ if(!ulasimModu()) return null;
    const arac = ULJ.kurallar.arac_ad[ulArac()], ay = AYLAR[ulAy()];
    if(!UL) return {renk: "#555", bas: "Ulaşım hazırlanıyor", alt: `${arac} · ${ay}`};
    const i = ulHucre(n.lon, n.lat); if(i < 0) return {renk: "#1d3544", bas: "Harita dışı", alt: arac};
    const S = ULJ.kurallar.sinif_ad[UL.sinif[i]];
    if(ulGor() === "koridor") return {renk: `rgb(${ulMagma(Math.max(0.35, Math.pow(UL.kor[i]/255, 0.6))).join(",")})`, bas: UL.kor[i] ? `Koridor yoğunluğu ${Math.round(UL.kor[i]/2.55)}/100` : "Koridor yok", alt: "yaya, yıl boyu · " + S};
    if(ulGor() === "gecis"){ if(UL.sinif[i] < 2) return {renk: "#1d3544", bas: UL.sinif[i] ? "Göl" : "Deniz", alt: arac === ULJ.kurallar.arac_ad.su ? `${ay} · yelkenli rüzgâra göre` : "karada yol yok"};
      const v = ulKaraHiz(ulArac(), ulAy())[i]; return {renk: "#888", bas: `${bin(Math.round(v))} km/gün`, alt: `${arac} · ${ay} · ${S}`}; }
    const k = ulNok.findIndex(p => p.i === i);
    if(!ulNok.length) return {renk: "#f6f1e7", bas: "Başlangıç seçin", alt: `${arac} · ${ay}`};
    if(k === 0) return {renk: "#f6f1e7", bas: "Başlangıç noktası", alt: `${arac} · ${ay}` + (ulGecer(i, ulArac(), ulAy()) ? "" : " · bu araçla geçilmez")};
    if(k < 0){ // nokta olmayan hücre (bantlardan süre)
      return {renk: "#f6f1e7", bas: "Rota için dokunun", alt: `${arac} · ${ay}`}; }
    const a = ulAyaklar().slice(0, k); if(a.some(y => !y)) return {renk: "#888", bas: "Süre hesaplanıyor", alt: `${arac} · ${ay} · ${k + 1}. nokta`};
    const gun = a.reduce((t, y) => t + y.gun, 0), km = a.reduce((t, y) => t + y.km, 0), son = a[a.length - 1];
    if(!(gun < Infinity)) return {renk: "#888", bas: "Ulaşılamaz", alt: `${arac} · ${ay} · ${k + 1}. nokta` + (son.gun < Infinity ? "" : `, ${k}. noktadan yol yok`)};
    return {renk: "#f6f1e7", bas: ulGun(gun), alt: `${arac} · ${ay} · ${k + 1}. nokta · ${bin(Math.round(km/10)*10)} km` + (k > 1 ? ` · son ayak ${ulGun(son.gun)}` : "")}; }
  // nehir kenarı bu ay kapalıysa nedeni ("debi", "cag", "donuk"), açıksa null (ulNehirSure ile aynı sıra)
  function ulNehirNeden(e, ay){ const S = ulNehirSure(ay); if(S.asagi[e] < Infinity) return null;
    const K = ULJ.kurallar, r = UL.ne.rejim[UL.ne.kol[e]], Qm = UL.ne.q[e]*((r ? r[ay] : 100)/100);
    return Qm < K.nehir_q ? "debi" : S.akis[e] > K.nehir_v_ust ? "cag" : "donuk"; }
  const UL_NEDEN = {donuk: "nehir donuk", debi: "debi düşük", cag: "çağlayan", kestirme: "kestirme", ulasma: "nehre ya da kıyıya varış"};
  // ayın kapalı nehir kesimleri (çizim için eğriler), ay başına bir kez
  function ulKapali(ay){ const ne = UL.ne; if(!ne || !SU || !SU.kol) return [];
    ne.kapali = ne.kapali || []; if(ne.kapali[ay]) return ne.kapali[ay];
    const S = ulNehirSure(ay), r = []; for(let e = 0; e < S.asagi.length; e++) if(!(S.asagi[e] < Infinity)){ const g = ulNehirEgri(2*e); if(g) r.push(g); }
    return ne.kapali[ay] = r; }
  // hücrede nehir varsa ayın akışı ve tekne hızı (en büyük debili kol kenarı)
  function ulNehirSatir(i, ay){ const k = UL.nR ? UL.rn[i] : -1; if(k < 0) return ""; const e = UL.nTem[k]; if(e < 0) return "";
    const S = ulNehirSure(ay), u = S.akis[e], km = UL.ne.km[e], r = UL.ne.rejim[UL.ne.kol[e]], Qm = UL.ne.q[e]*((r ? r[ay] : 100)/100);
    const ak = `akış ~${virgul(u.toFixed(1))} m/s, debi ~${bin(Math.round(Qm))} m³/s`;
    if(S.asagi[e] < Infinity) return `<p class="soluk">Nehir: ${ak}. Tekne akıntı yönünde ${bin(Math.round(km/S.asagi[e]))}, karşı yönde ${bin(Math.round(km/S.yukari[e]))} km/gün.</p>`;
    const neden = {debi: "debi düşük", cag: "akış çok hızlı (çağlayan)", donuk: "donuk"}[ulNehirNeden(e, ay)];
    return `<p class="soluk">Nehir: ${ak}. Bu ay tekneye kapalı (${neden}).</p>`; }
  function ulasimSatirlari(lon, lat){ if(!ULJ || !UL) return "";
    const i = ulHucre(lon, lat); if(i < 0) return "";
    const s = UL.sinif[i], K = ULJ.kurallar, ay = ulAy(), satir = [];
    if(s >= 2){ const hz = K.araclar.filter(a => a !== "su").map(a => `${K.arac_ad[a].toLocaleLowerCase("tr-TR")} ${bin(Math.round(ulKaraHiz(a, ay)[i]))}`).join(", ");
      satir.push(kalem("Ulaşım", K.sinif_ad[s], `<p>${AYLAR[ay]} ayında günlük yol (km): ${hz}.</p>`
        + ulNehirSatir(i, ay)
        + `<p class="soluk">Eğim çarpanı ${virgul(UL.egim[i].toFixed(2))}${(UL.bit[i] >> (12 + ay)) & 1 ? ", karlı ay" : ""}${(UL.bit[i] >> ay) & 1 ? ", yağışlı ay (çamur)" : ""}.</p>`
        + `<p><button type="button" class="dugme" data-ulbasla="1">Buradan başla</button></p>`, "#c9b98f")); }
    else satir.push(kalem("Ulaşım", s ? "Göl" : "Deniz", `<p>${(UL.bit2[i] >> ay) & 1 ? `${AYLAR[ay]} ayında açık su: yelkenli rüzgâr ve akıntıyla.` : `${AYLAR[ay]} ayında buzla kapalı.`}</p>`
        + `<p><button type="button" class="dugme" data-ulbasla="1">Buradan başla</button></p>`, "#1d3544"));
    return satir.join(""); }
  function madenOku(lon, lat){
    const V = MD && veriGorsel("maden_veri"); if(!V) return null;
    const K = MDJ.kesit, W2 = V.naturalWidth, H2 = V.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return null;
    const p = pikselOku(V, x, y); if(!p[0]) return null;
    return {a: MDJ.aileler[p[0]] || null, k: p[0], olas: p[1]/200}; }
  const kmUzak = (lon, lat, lo, la) => { const dx = (lo-lon)*111.2*Math.cos(lat*Math.PI/180), dy = (la-lat)*111.2; return Math.hypot(dx, dy); };
  function madenYakin(lon, lat, km){ let en = null, ed = km;
    for(const y of MDJ.yataklar){ const t = MDJ.turler[y[2]]; if(!madenGorunur(t.aile)) continue;
      const d = kmUzak(lon, lat, y[0], y[1]); if(d < ed){ ed = d; en = y; } }
    return en ? {y: en, t: MDJ.turler[en[2]], km: ed} : null; }
  function damarYakin(lon, lat, km){ let en = null, ed = km;
    for(const d of MDJ.damarlar){ const t = MDJ.turler[d[5]]; if(!madenGorunur(t.aile)) continue;
      const u = Math.max(0, kmUzak(lon, lat, d[0], d[1]) - d[3]/2); if(u < ed){ ed = u; en = d; } }
    return en ? {d: en, t: MDJ.turler[en[5]], km: ed} : null; }
  function madenSatiri(lon, lat){
    if(!MD) return ""; const o = madenOku(lon, lat), yk = madenYakin(lon, lat, 40), dm = damarYakin(lon, lat, 15); let h = "";
    if(o && o.a) h += kalem("Maden ili", o.a.ad, `<p>${o.a.ne}</p>`, `rgb(${o.a.renk.join(",")})`);
    if(yk){ const t = yk.t, a = MDJ.aileler[t.aile];
      h += kalem("Yakın yatak", `${t.ad} · ${MDJ.boy_ad[yk.y[3]]}`, `<p>${Math.round(yk.km)} km uzakta; ${t.metal}${t.mineral ? ` (${t.mineral})` : ""}.</p><p>${t.ne}</p>`
        + `<p class="soluk">Dünya'da benzeri: ${t.ornek}. Yatağın yeri ve boyu varsayım; olasılık haritasından çekildi.</p>`, `rgb(${a.renk.join(",")})`); }
    if(dm && (!yk || dm.t !== yk.t)){ const t = dm.t, a = MDJ.aileler[t.aile];
      h += kalem("Yakın damar", t.ad, `<p>${dm.km < 1 ? "Damar kuşağının üstünde" : Math.round(dm.km) + " km uzakta"}; ${virgul(dm.d[3].toFixed(1))} km uzunlukta, `
        + `${Math.round(dm.d[2])}° doğrultulu. ${t.metal}.</p><p class="soluk">Damarın yeri, doğrultusu ve uzunluğu varsayım: doğrultu yerel sıradağ ve kıvrım ekseninden.</p>`, `rgb(${a.renk.join(",")})`); }
    return h; }
  /* yatak noktaları ve damar çizgileri: ayrı Canvas2D (tektonik tuvali gibi; kaydırırken CSS ile kayar). Yakınlaştıkça
     ayrıntı artar: uzakta yalnız büyük yataklar ve uzun damarlar, yaklaştıkça küçükleri de. */
  const mdCv = $("#maden"), mdC = mdCv.getContext("2d");
  let mdCizilen = null;
  function madenCiz(){
    const mod = madenMod(), ac = !!MD && katman === "arazi" && ayar.araziMod === "maden" && mod !== "il", imza = `${ac}|${mod}|${madenIzole}`;
    if(mdCizilen && mdCizilen.imza === imza && harekette() && ustKay(mdCv, mdCizilen)) return;
    mdCv.style.transform = ""; mdCizilen = {ox, oy, olcek, imza};
    if(!ac){ if(!mdCv.hidden){ mdCv.width = mdCv.width; mdCv.hidden = true; } return; }
    mdCv.hidden = false;
    const [w, h] = ustBoy(mdCv);
    mdC.setTransform(dpr, 0, 0, dpr, 0, 0); mdC.clearRect(0, 0, w, h);
    const g = gorunen(), sx = (B[2]-B[0])/W, sy = (B[3]-B[1])/H, z = olcek/sigOlcek;   // z: açılış ölçeğine göre yakınlık
    const ekran = (lo, la) => [ox + (lo-B[0])/sx*olcek, oy + (B[3]-la)/sy*olcek];
    const renk = k => `rgb(${MDJ.aileler[k].renk.join(",")})`;
    if(mod === "yatak"){
      // en küçük boy: uzakta büyük ve dev, 2,5 katta orta da, 5 katta hepsi
      const enAz = z < 2.5 ? 3 : z < 5 ? 2 : 1, b = Math.min(1.8, Math.max(0.8, Math.sqrt(z/2.5)));
      for(let boy = enAz; boy <= 4; boy++) for(const y of MDJ.yataklar){ if(y[3] !== boy) continue;
        const t = MDJ.turler[y[2]]; if(!madenGorunur(t.aile)) continue;
        const [X, Y] = ekran(y[0], y[1]); if(X < -10 || Y < -10 || X > w/dpr + 10 || Y > h/dpr + 10) continue;
        mdC.beginPath(); mdC.arc(X, Y, (1.2 + 0.85*boy)*b, 0, 2*Math.PI);
        mdC.fillStyle = renk(t.aile); mdC.fill(); mdC.lineWidth = 0.9; mdC.strokeStyle = "rgba(11,17,22,.8)"; mdC.stroke(); }
      return; }
    // damarlar: ikinci dereceden eğri; uzunluk gerçek ölçekte (km), uzakta en az birkaç piksel; önce koyu kılıf, sonra renk
    const pxKm = olcek/sy/111.2, enAz = z < 2 ? 3 : z < 4 ? 2 : 1, kalin = Math.min(1.7, Math.max(0.7, 0.5 + z/10));
    const yollar = {};
    for(const d of MDJ.damarlar){ if(d[6] < enAz) continue; const t = MDJ.turler[d[5]]; if(!madenGorunur(t.aile)) continue;
      const [X, Y] = ekran(d[0], d[1]), L = Math.max(d[3]*pxKm, 2 + 1.5*d[6]);
      if(X < -L || Y < -L || X > w/dpr + L || Y > h/dpr + L) continue;
      const a = d[2]*Math.PI/180, ex = Math.cos(a), ey = -Math.sin(a), k = (yollar[t.aile + "|" + d[6]] ||= new Path2D());
      // hafif yay (kıvrım) ve üstünde küçük dalga: damar düz çizgi gibi durmasın; dalganın evresi damarın yerinden
      const ev = ((d[0]*97.13 + d[1]*41.7) % 1 + 1) % 1, fr = 1.5 + 2*ev, n = L < 12 ? 3 : 8;
      for(let i = 0; i <= n; i++){ const t = i/n - 0.5, sap = d[4]*L*(0.25 - t*t) + 0.035*L*Math.sin(2*Math.PI*(t*fr + ev))*(1 - 4*t*t);
        const px = X + ex*t*L - ey*sap, py = Y + ey*t*L + ex*sap; if(i) k.lineTo(px, py); else k.moveTo(px, py); } }
    mdC.lineCap = "round";
    for(const [anahtar, yol] of Object.entries(yollar)){ const [k, kl] = anahtar.split("|");
      mdC.strokeStyle = "rgba(11,17,22,.35)"; mdC.lineWidth = kalin*(0.5 + 0.35*kl) + 1.0; mdC.stroke(yol);
      mdC.strokeStyle = renk(k); mdC.lineWidth = kalin*(0.5 + 0.35*kl); mdC.stroke(yol); } }

  /* --- görünüm (Yeryüzü > Görünüm, 9 Aralık): gorunum/gorunum.py'nin ~60 görünüm türü (yer şekli, kaya ve yüzey çökeli,
     kayalık, bitki yapısı, iklim ve suyun bileşimi). Toprakla aynı çizim yolu: data/gorunum.png paletli, kart
     data/gorunum_veri.png'den (R = tür). */
  const GRJ = resimler.gorunumJ, GR = GRJ && resimler.gorunum ? resimler.gorunum : null;
  // ayrıntılı seçenek (10 Aralık, sahibi: "Görünüm katmanına bir de detaylı görüntü seçeneği ekleyelim"): her tür kendi
  // rengiyle (data/gorunum_tur.png, indeks = tür)
  const gorunumTur = () => ayar.gorunumMod === "tur" && !!GR && !!resimler.gorunumTur;
  const gorunumRes = () => gorunumTur() ? resimler.gorunumTur : GR;
  const gorunumKat = () => gorunumTur() ? "gorunum|t" : "gorunum";
  function gorunumOku(lon, lat){
    const V = GR && veriGorsel("gorunum_veri"); if(!V) return null;
    const K = GRJ.kesit, W2 = V.naturalWidth, H2 = V.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return null;
    // B: yüzey çökel türü (alt dört bit) + 16 × haritada görünen doğal örtü (gorunum.json "dogal", 1'den; eski veride 0)
    const p = pikselOku(V, x, y), t = GRJ.turler[p[0]], d = GRJ.dogal && GRJ.dogal[(p[2] >> 4) - 1];
    return t ? {...t, _g: p[1], _b: p[2] & 15, _d: d || null} : null; }
  // haritadaki rengin kendisi (portre; balon ve kartın renk kutusu haritayla aynı olsun, 9 Aralık)
  function gorunumRenk(lon, lat){ const p = katRenk(gorunumKat(), gorunumRes(), GRJ.kesit, {lon, lat}); return p && p[3] > 128 ? `rgb(${p[0]},${p[1]},${p[2]})` : null; }
  // "neden": türün bileşenleri (gorunum_veri G = yer şekli × 8 + örtü yapısı, B = yüzey çökel türü; 0 örtüsüzse ana kaya)
  const YS_AD = {1: "ova", 2: "plato", 3: "tepe", 4: "dağ"};
  function gorunumNeden(t, lon, lat){
    const ys = YS_AD[t._g >> 3], yp = BJ && BJ.yapilar && BJ.yapilar[t._g & 7];
    const ot = t._b && KYJ && KYJ.ortu_turleri && KYJ.ortu_turleri[t._b], ka = !ot && KY ? kayaOku(lon, lat) : null;
    const zemin = ot ? ot.ad.toLocaleLowerCase("tr-TR") : ka && ka.ana ? ka.ana.ad.toLocaleLowerCase("tr-TR") : "";
    return [ys && "yer şekli " + ys, yp && "örtü " + yp.ad.toLocaleLowerCase("tr-TR"), zemin && "zemin " + zemin].filter(Boolean).join(" · "); }
  function gorunumSatiri(lon, lat){
    const t = gorunumOku(lon, lat); if(!t) return "";
    const nd = gorunumNeden(t, lon, lat), rk = gorunumRenk(lon, lat) || `rgb(${t.renk.join(",")})`;
    // başlık haritada görünen örtü (renkle aynı), altında görünüm türü ve tarifi (9 Aralık, sahibi: "Görünüm katmanında
    // renkler ile tıklandığında çıkan şeyler birbirine uymuyor")
    return kalem("Görünüm", t._d && !gorunumTur() ? `${t._d.ad} · ${t.ad}` : t.ad, `<p>${t.ne}</p><p class="soluk">Dünya'da: ${t.ornek}.</p>`
      + (nd ? `<p class="soluk">Bileşenler: ${nd}.</p>` : ""), rk);
  }


  /* --- tarım (Arazi > Tarım, 5 Aralık): tarim/tarim.py ve tarim/ekin.py; 22 ekin, 16-17. yüzyıl tarımı. İki harita:
     en uygun ekin (data/tarim_ekin.png, paletli, indeks = ekin + 1) ve verimlilik puanı (data/tarim.png, indeks = puan
     + 1). Kart data/tarim_veri.png'den (yarım çözünürlük, dikey 5 bölüm; tarim.json "kodlar"): ilk üç ekin ve puanları,
     en uygunun beş etkeni, ekim zamanı, yılda ürün, nadas. İki su seçeneği: nehirle sulamalı (varsayılan), yalnız yağmur. */
  const TRJ = resimler.tarimJ, TR = TRJ && resimler.tarim ? resimler.tarim : null;
  const TR_EK = !!(TR && TRJ.ekinler && resimler.tarimEkin);
  // tarım sistemleri (10 Aralık, uretim/tarim/sistem.py; sahibi taslağa "Kabul, bahçe sınıfı çıksın"): varsayılan harita;
  // en uygun ekin ve verimlilik yan seçenek. Sistemler nehirle sulamalı ekin sıralamasından (su seçeneği yok)
  const TR_SI = !!(TR && TRJ.sistemler && resimler.tarimSistem);
  const trSis = () => TR_SI && ayar.tarimMod === "sistem";
  const trEkin = () => TR_EK && (ayar.tarimMod === "ekin" || (ayar.tarimMod === "sistem" && !TR_SI));
  const tarimRes = () => { if(trSis()) return [resimler.tarimSistem, "tarim_veri", "|s"];
    const yag = ayar.tarimSu === "yagmur" && resimler.tarimYagmur;
    const im = trEkin() ? (yag && resimler.tarimYagmurEkin || resimler.tarimEkin) : (yag ? resimler.tarimYagmur : TR);
    return [im, yag ? "tarim_yagmur_veri" : "tarim_veri", trEkin() ? "|e" : ""]; };
  // noktanın tarım sistemi (harita hangisi olursa olsun; kart için)
  const tarimSistemi = (lon, lat) => TR_SI ? renkSinif(TRJ.sistemler, "tarim|tarim_veri|s", resimler.tarimSistem, TRJ.kesit, {lon, lat}) : null;
  // ekin haritasının renkleri (balon renkten ekini bulur): ekinler + ekilmez + buz
  const TR_EKO = TR_EK ? Object.fromEntries([...TRJ.ekinler.map((e, i) => [i, e]), ["x", TRJ.ekilmez],
    ["b", {ad: TRJ.siniflar["7"] ? TRJ.siniflar["7"].ad : "Buz", renk: [232, 236, 240]}]]) : null;
  const URUN = {0: "ekin yetişmez", 1: "yılda bir ürün", 1.5: "yılda bir, kimi yıl iki ürün", 2: "yılda iki ürün",
    2.5: "yılda iki, kimi yıl üç ürün", 3: "yılda üç ürün"};
  const DEK = ["başında", "ortasında", "sonunda"];
  function trOku(lon, lat){
    const V = TR && veriGorsel(tarimRes()[1]); if(!V || !TRJ.ekinler) return null;
    const K = TRJ.kesit, W2 = V.naturalWidth, H2 = TRJ.yukseklik;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return null;
    const b = [0, 1, 2, 3, 4].map(i => pikselOku(V, x, y + i*H2));
    return {sinif: b[0][0] & 7, sulanan: (b[0][0] >> 3) & 1, zayif: (b[0][0] >> 4) & 7, puan: Math.round(b[0][1]/2.5),
      ekin: [b[0][2]-1, b[3][0]-1, b[3][1]-1], puanlar: [b[0][1], b[4][0], b[4][1]].map(v => Math.round(v/2.5)),
      etken: [b[1][0], b[1][1], b[1][2], b[2][0], b[2][1]].map(v => v/255), urun: b[2][2]/50, ekim: b[3][2], nadas: b[4][2]}; }
  function tarimSatiri(lon, lat){
    // kartın Tarım satırı tarım sistemiyle başlar (10 Aralık), sonra ekinler ve etkenler
    const s = tarimSistemi(lon, lat), sis = s ? `<p><b>${s.ad}.</b> ${s.ne} <span class="soluk">(${s.ornek})</span></p>` : "";
    return tarimSatiri0(lon, lat, (b, t, g, r) => kalem(b, s ? `${s.ad} · ${t}` : t, sis + g, r)); }
  function tarimSatiri0(lon, lat, K){
    const o = trOku(lon, lat); if(!o) return "";
    const c = TRJ.siniflar[o.sinif]; if(!c) return "";
    const rgb = r => `rgb(${r.join(",")})`;
    if(o.sinif === 7) return K("Tarım", c.ad, `<p>${c.ne}</p>`, c.renk && rgb(c.renk));
    const ek = o.ekin.map(k => TRJ.ekinler[k]);
    if(!ek[0] || o.puan < 10) return K("Tarım", TRJ.ekilmez.ad, `<p>${TRJ.ekilmez.ne}</p>`, rgb(TRJ.ekilmez.renk));
    const E = TRJ.etkenler, z = Math.min(o.zayif, E.length - 1);
    const liste = ek.map((e, i) => e && o.puanlar[i] >= 10 ? `<div class="etken ekin"><span><i class="ek-renk" style="background:${rgb(e.renk)}"></i>${e.ad}</span>`
      + `<i><b style="width:${o.puanlar[i]}%"></b></i><em>${o.puanlar[i]}</em></div>` : "").join("");
    const cubuk = E.map((e, i) => `<div class="etken${i === z && o.etken[i] < 0.9 ? " zayif" : ""}"><span>${e.ad}</span>`
      + `<i><b style="width:${Math.round(o.etken[i]*100)}%"></b></i><em>%${Math.round(o.etken[i]*100)}</em></div>`).join("");
    const ekim = o.ekim === 255 ? "çok yıllık bitki" : `${TRJ.aylar[Math.floor(o.ekim/3)].toLocaleLowerCase("tr-TR")} ayının ${DEK[o.ekim%3]} ekilir`;
    const ad1 = ek[0].ad.toLocaleLowerCase("tr-TR");
    return K("Tarım", `${ek[0].ad} · ${o.puan}/100`,
      `<p>En uygun ekinler (16-17. yüzyıl tarımıyla; sayı uygunluk, 100 en iyisi):</p>${liste}` + `<p class="soluk">Sıralama uygunluk, ekinin yaygınlığı ve yılda alınan ürünle yapılır.</p>`
      + `<p class="soluk">${c.ad} verimlilik; ${URUN[o.urun] || "yılda bir ürün"}; ${ad1}: ${ekim}.</p>`
      + `<p>${ek[0].ad} için etkenler:</p>${cubuk}`
      + (o.etken[z] < 0.9 ? `<p class="soluk">En zayıf halka: ${E[z].ad.toLocaleLowerCase("tr-TR")} (${E[z].ne}).</p>` : "")
      + (o.nadas ? `<p class="soluk">Geleneksel tarımda bu toprakta arazinin yaklaşık %${iyelik(o.nadas)} nadasta dinlenir.</p>` : "")
      + (o.sulanan ? `<p class="soluk">Nehir ya da göl kıyısında; sulama yapılabilir.</p>` : ""), rgb(ek[0].renk));
  }


  /* --- hayvanlar (Yaşam > Hayvanlar). İki okuma: Dünyam'ın kendi türlerinden aynı yerde kaçı yaşıyor (uretim/hayvan/tur.py,
     24 Aralık; "Tür zenginliği" tahmininin yerine geçti) ve topluluk (hayvan.py: biyom + dağ + sulak alan). Kart ve
     hayvan sayfaları hayvan.js'te. Topluluğun kart verisi data/hayvan_veri.png'nin R kanalı. */
  const HYJ = resimler.hayvanJ, HY = HYJ && resimler.hayvan ? resimler.hayvan : null;
  const HV = HY && resimler.turJ && resimler.hayvanTur && window.Hayvan ? window.Hayvan.kur(resimler.turJ, {kalem: (...a) => kalem(...a), kutular: a => kutular(a), tazele: () => secimYenile(), golde: (lon, lat) => golBul(lon, lat), tol: () => Math.max(.06, Math.min(.5, 8/olcek*(B[2]-B[0])/W)), iz: () => BJ ? window.Hayvan.iz(D.J.data.regions.global, BJ.biyomlar) : resimler.turJ.iz}) : null;
  // insan (insan.js): bugünkü yoğunluk haritası; kart verisi ilk istekte (insan_veri.png)
  const INJ = resimler.insanJ, IN = INJ && resimler.insan && window.Insan && window.Hayvan ? window.Insan.kur(INJ, {kalem: (...a) => kalem(...a), kutular: a => kutular(a),
    iz: () => BJ ? window.Hayvan.iz(D.J.data.regions.global, BJ.biyomlar) : INJ.iz,
    piksel: (ad, K, n) => { const im = veriGorsel(ad); if(!im) return undefined; const x = Math.floor((n.lon-K[0])/(K[2]-K[0])*im.naturalWidth), y = Math.floor((K[3]-n.lat)/(K[3]-K[1])*im.naturalHeight);
      return x < 0 || y < 0 || x >= im.naturalWidth || y >= im.naturalHeight ? null : pikselOku(im, x, y); }}, resimler.ilkTarimJ) : null;
  const insanMod = () => !!IN && katman === "arazi" && ayar.araziMod === "insan";
  // insanın dört görünümü (1 Ocak): kişi yoğunluğu, halkların yurdu, ilk tarım, orman kaybı; son üçünün haritası ilk açılışta yüklenir
  const INSAN_GOR = [["kisi", "Kişi"], ["halk", "Halklar"], ["tarim", "İlk tarım"], ["orman", "Orman kaybı"]], inIm = {};
  const insanOku = () => IN && IN.T && IN.T[ayar.insanOku] ? ayar.insanOku : "kisi", insanSinif = () => insanOku() === "kisi" ? INJ.siniflar : IN.T[insanOku()];
  function insanRes(ad){ if(ad === "kisi") return resimler.insan; if(!(ad in inIm)){ inIm[ad] = null; resimYukle(`data/insan_${ad}.png`, false).then(im => { inIm[ad] = im; ciz(); }).catch(() => { delete inIm[ad]; }); } return inIm[ad]; }
  const hayvanSayi = () => !!HV && ayar.hayvanOku !== "topluluk";
  const hayvanRes = () => hayvanSayi() ? resimler.hayvanTur : HY, hayvanAnahtar = () => hayvanSayi() ? "hayvan|s" : "hayvan|t";
  const hayvanSinif = () => hayvanSayi() ? HV.J.sayi : HYJ.topluluklar;

  /* Yaşam katmanı dokusu (C): etkin katmanın paletli haritası tek bir GL dokusuna yüklenir;
     kaydırma ve yakınlaştırma yalnız uniform değiştirir. Doku yalnız katman ya da seçenek
     değişince yeniden yüklenir (telefon belleği: tek doku, ~21 MB). */
  let katImza = null, goc = null;   // goc: açık göç haritası (hayvan.js)
  function katAyrinti(){
    if(katman !== "arazi") return null;
    const m = ayar.araziMod;
    if(m === "bitki" && BI) return [bitkiRes(), BJ.kesit, bitkiYapi() ? "bitki|y" : "bitki"];
    if(m === "toprak" && TP) return [TP, TPJ.kesit, "toprak"];
    if(m === "gorunum" && GR) return [gorunumRes(), GRJ.kesit, gorunumKat()];
    if(m === "kaya" && KY) return [kayaRes(), KYJ.kesit, "kaya|" + (kayaYuzey() ? "y" : "a")];
    if(m === "maden" && MD) return [MD, MDJ.kesit, "maden"];
    if(m === "tehlike" && TH){ const ad = thMod(), im = thRes(ad); return im ? [im, TH.kesit, "tehlike|" + ad] : null; }
    if(m === "tarim" && TR){ const r = tarimRes(); return [r[0], TRJ.kesit, "tarim|" + r[1] + r[2]]; }
    if(m === "hayvan" && HY) return [hayvanRes(), HYJ.kesit, hayvanAnahtar()];
    if(m === "insan" && IN){ const g = insanOku(), im = insanRes(g); return im ? [im, g === "kisi" ? INJ.kesit : IN.T.kesit, g === "kisi" ? "insan" : "insan|" + g] : null; }
    return null; }
  /* Uzak ölçek (9 Aralık; sahibi: "Çok karmaşık ve mide bulandırıcı gözüküyorlar", ilk çözümden sonra "Genelleştirme olayı
     aşırı fazla", seçtiği: uzakta "Bütün türler"): kıta ölçeğinde küçük benekleri komşuya katılmış, sınırları hafif
     yumuşatılmış genel harita (data/<harita>_genel.png, uretim/ortak/sade.py; sınıflar ve palet aynı); yakınlaşınca
     ayrıntılı harita. Lejant, balon ve kart her zaman ayrıntılı sınıftan (katAyrinti). Genel harita ilk gerektiğinde
     yüklenir; hazırlanırken ayrıntılı görünür. */
  const SD = resimler.sadeJ, GENEL_OLCEK = 2.5, genelIm = {};
  const uzak = () => !!SD && olcek < sigOlcek * GENEL_OLCEK;
  function genelAd(){ if(katman !== "arazi" || !SD) return null; const m = ayar.araziMod;
    const ad = m === "bitki" && BI ? (bitkiYapi() ? "bitki_yapi" : "bitki") : m === "toprak" && TP ? "toprak" : m === "gorunum" && GR ? "gorunum"
      : m === "kaya" && KY ? (kayaYuzey() ? "kaya_yuzey" : "kaya")
      : m === "maden" && MD ? "maden"
      : m === "tarim" && TR && trSis() ? "tarim_sistem"
      : m === "tarim" && TR && trEkin() ? (ayar.tarimSu === "yagmur" && resimler.tarimYagmur ? "tarim_yagmur_ekin" : "tarim_ekin")
      : m === "hayvan" && HY ? (hayvanSayi() ? "hayvan_tur" : "hayvan") : m === "insan" && IN && insanOku() === "kisi" ? "insan" : null;
    // maden'in genel haritası sade.py'den değil, kendi üreticisinden (aynı palet)
    return ad && (ad === "maden" || SD.haritalar.includes && SD.haritalar.includes(ad)) ? ad : null; }
  const genelUzak = () => uzak() ? genelAd() : null;
  function genelRes(ad){ if(!(ad in genelIm)){ genelIm[ad] = null;
      resimYukle(`data/${ad}_genel.png`, false).then(im => { genelIm[ad] = im; ciz(); }).catch(() => {}); }
    return genelIm[ad]; }
  function katKaynak(){ const k = katAyrinti(), ad = k && uzak() && genelAd(), im = ad && genelRes(ad); if(!im) return k;
    const key = "genel|" + ad; return katHazir(key, im) ? [im, k[1], key] : k; }
  /* Lejant süzgeci (17 Aralık; sahibi: "Lejant harita işini aynı bu dalda, bitki, tarım, hayvan, vb işe yarayacak
     katmanların hepsine uygula"): sınıflı arazi haritalarında lejanttaki bir sınıfa dokununca haritada yalnız o kalır,
     iklim lejantındaki gibi öbürleri koyu griye döner. Paletli dokunun renk tablosu değiştirilir (doku aynı kalır; uzak
     ve yakın haritada aynı). Kayada il sınırının koyu tonu (sınıf renginin 0,55 katı) da sınıfına bağlanır. Sürekli
     ölçekler (tarım verimliliği, görünümün doğal renk portresi) süzülmez. Maden kendi süzgecini kullanır (öbürleri
     zemine döner, nokta ve damarlar da süzülür). */
  let katIz = null;
  // süzülebilen harita: anahtar ve sınıfları; yoksa null
  function izMod(){ if(katman !== "arazi") return null; const m = ayar.araziMod;
    if(m === "bitki" && BI) return ["bitki|" + (bitkiYapi() ? "y" : "b"), bitkiSinif()];
    if(m === "toprak" && TP) return ["toprak", TPJ.topraklar];
    if(m === "kaya" && KY) return ["kaya|" + (kayaYuzey() ? "y" : "a"), kayaPaylar()];
    if(m === "gorunum" && GR && gorunumTur()) return ["gorunum|t", GRJ.turler];
    if(m === "tarim" && TR && trSis()) return ["tarim|s", TRJ.sistemler];
    if(m === "tarim" && TR && trEkin() && TR_EKO) return ["tarim|e|" + ayar.tarimSu, TR_EKO];
    if(m === "hayvan" && HY) return [hayvanAnahtar(), hayvanSinif()];
    if(m === "insan" && IN) return ["insan|" + insanOku(), insanSinif()];
    return null; }
  // etkin süzgeç: {k, t (sınıf), mod} ya da null
  function katIzAktif(){ if(!katIz) return null; const m = izMod(); if(!m || m[0] !== katIz.mod) return null;
    const t = m[1][katIz.k]; return t ? {...katIz, t} : null; }
  const palIz = {};
  function katPal(key){ const iz = katIzAktif(); if(!iz) return "pal:" + key;
    const pk = "pal:" + key + "|iz:" + iz.mod + ":" + iz.k; if(palIz[pk]) return pk;
    const d = katDizi[key]; if(!d) return "pal:" + key;
    const r = iz.t.renk, k1 = r.map(v => Math.floor(v*0.55)), p = d.pal.slice();
    for(let i = 1; i < 256; i++){ if(!p[4*i+3]) continue; const c = [p[4*i], p[4*i+1], p[4*i+2]];
      if((c[0] === r[0] && c[1] === r[1] && c[2] === r[2]) || (c[0] === k1[0] && c[1] === k1[1] && c[2] === k1[2])) continue;
      // iklim süzgeciyle aynı: parlaklık, koyu zemine %62 karışık
      const g = (0.299*c[0] + 0.587*c[1] + 0.114*c[2])/255;
      p[4*i] = Math.round(255*(g*0.38 + 0.13*0.62)); p[4*i+1] = Math.round(255*(g*0.38 + 0.16*0.62)); p[4*i+2] = Math.round(255*(g*0.38 + 0.18*0.62)); }
    G.kur("tKatPal", p, 256, 1, "RGBA", false, pk); palIz[pk] = true; return pk; }
  // lejant satırının süzgeç öznitelikleri
  const izOz = k => { const iz = katIzAktif(); if(!izMod()) return "";
    return ` data-katsinif="${k}" role="button" aria-pressed="${!!iz && iz.k === String(k)}"${iz && iz.k !== String(k) ? ' data-soluk=""' : ""}`; };
  // hazır değilse (açılıştan hemen sonra) öncelikle hazırlanır, o sırada yükseklik görünür
  function katDoku(){
    if(goc){ const an = "goc|" + goc.f; if(!G.var("kat:" + an)){ G.kur("tKat", goc.V.dizi(goc.f), goc.V.w, goc.V.h, "L", false, "kat:" + an); G.kur("tKatPal", goc.V.pal, 256, 1, "RGBA", false, "pal:goc"); katImza = null; }
      if(katImza !== an){ G.bagla("tKat", "kat:" + an); G.bagla("tKatPal", "pal:goc"); katImza = an; }
      return [null, goc.V.kesit, [goc.V.w, goc.V.h]]; }
    const k = katKaynak(); if(!G || !k) return null;
    const boy = katHazir(k[2], k[0]); if(!boy) return null;
    const pk = MD && katman === "arazi" && ayar.araziMod === "maden" ? madenPal(k[2]) : katPal(k[2]), imza = k[2] + "|" + pk;
    if(katImza !== imza){ G.bagla("tKat", "kat:" + k[2]); G.bagla("tKatPal", pk); katImza = imza; }
    return [k[0], k[1], boy]; }
  function hayvanSatiri(lon, lat){
    const HYV = HY && veriGorsel("hayvan_veri"); if(!HYV) return "";
    const K = HYJ.kesit, W2 = HYV.naturalWidth, H2 = HYV.naturalHeight;
    const x = Math.floor((lon-K[0])/(K[2]-K[0])*W2), y = Math.floor((K[3]-lat)/(K[3]-K[1])*H2);
    if(x < 0 || y < 0 || x >= W2 || y >= H2) return "";
    const p = pikselOku(HYV, x, y), t = HYJ.topluluklar[p[0]]; if(!t) return "";
    const en = HV ? HV.enYaygin(p[0]) : [];
    return (HV && !(katman === "arazi" && ayar.araziMod === "hayvan") ? HV.satir({lon, lat}) : "") + kalem("Hayvan topluluğu", t.kisa || t.ad, `<p>${t.ne}</p>`
      + (en.length ? `<p>En belirgin türleri: ${en.join(", ")}.</p>` : ""), `rgb(${t.renk.join(",")})`);
  }


  /* --- tektonik katman (Arazi > Levhalar): levha renkleri, sınırlar,
     volkan kuşakları. Su katmanı gibi Canvas2D; kaydırırken CSS ile kayar.
     Sınır renkleri yaygın levha haritası geleneği: yakınsak kırmızı (dişler
     üst levhanın tarafında), ıraksak yeşil (kıta yarığı kesik), dönüşüm
     turuncu. Yay volkanları: dalma hattına paralel, üst levhada 150-280 km
     içeride bir kuşak ve cephede üçgenler; sönmüşler gri. */
  const TK = D.tk, tkCv = $("#tekt"), tkC = tkCv.getContext("2d");
  const TK_RENK = {yak:"#e0563f", ira:"#3fbf8a", don:"#f0a23c", pas:"#9a9a9a"};
  const tkTur = s => /^(SUB|OCB|CCB)$/.test(s) ? "yak" : /^(OSR|CRB)$/.test(s) ? "ira" : /^(OTF|CTF)$/.test(s) ? "don" : "pas";
  const levhaModu = () => !!TK && katman === "arazi" && ayar.araziMod === "levha";
  // Levhalar görünümü: levhalar, kabuk blokları ya da okyanus tabanı yaşı (18 Aralık; sahibi: "isteğe bağlı katman olarak okyanus_tabani_yasi")
  const levhaMod = () => ayar.levhaMod === "blok" && TK && TK.blokTuval ? "blok" : ayar.levhaMod === "taban" && TK && TK.tabanTuval ? "taban" : "levha";
  let tkCizilen = null;
  // çizgi boyunca eşit aralıklı noktalar (derece uzayında), yön ile
  function boyunca(p, aralik, f){
    let kalan = aralik/2;
    for(let i=0;i<p.length/2-1;i++){ const x0 = p[2*i], y0 = p[2*i+1], dx = p[2*i+2]-x0, dy = p[2*i+3]-y0, L = Math.hypot(dx, dy);
      if(L === 0 || L > 20) continue;          // boylam dikişi
      let t = kalan;
      while(t <= L){ f(x0 + dx*t/L, y0 + dy*t/L, dx/L, dy/L); t += aralik; }
      kalan = t - L; } }
  function tektCiz(){
    const imza = `${levhaModu()}|${katman}|${levhaMod()}`;
    if(tkCizilen && tkCizilen.imza === imza && harekette() && ustKay(tkCv, tkCizilen)) return;
    tkCv.style.transform = ""; tkCizilen = {ox, oy, olcek, imza};
    // Kapalıyken tuval sıfırlanıp gizlenir (boyut yeniden atanır): tam tuval
    // clearRect, headless Chromium'da (GitHub testi) sonraki okumada eski
    // pikselleri döndürüyordu; gizli tuval birleştirmeye de girmez.
    if(!levhaModu()){ if(!tkCv.hidden){ tkCv.width = tkCv.width; tkCv.hidden = true; } return; }
    tkCv.hidden = false;
    const [w, h] = ustBoy(tkCv);
    tkC.setTransform(1,0,0,1,0,0); tkC.clearRect(0, 0, w, h);
    const g = gorunen(), sx = (B[2]-B[0])/W, sy = (B[3]-B[1])/H;
    const lo0 = B[0] + (-ox/olcek - 4)*sx, lo1 = B[0] + ((w/dpr - ox)/olcek + 4)*sx;
    const la1 = B[3] - (-oy/olcek - 4)*sy, la0 = B[3] - ((h/dpr - oy)/olcek + 4)*sy;
    const icinde = k => !(k[2] < lo0 || k[0] > lo1 || k[3] < la0 || k[1] > la1);
    const kx = olcek/sx, ky = olcek/sy, birim = 1/Math.sqrt(kx*ky);
    // levha renkleri: y ekseni -enlem (resim kuzeyden güneye)
    tkC.setTransform(dpr*kx, 0, 0, dpr*ky, dpr*(ox - B[0]*kx), dpr*(oy + B[3]*ky));
    const lm = levhaMod(), K = lm === "levha" ? TK.kesit : TK.blokKesit;
    tkC.globalAlpha = lm === "levha" ? 0.34 : lm === "blok" ? 0.78 : 0.72; tkC.imageSmoothingEnabled = false;
    tkC.drawImage((lm === "levha" ? TK.tuval : lm === "blok" ? TK.blokTuval : TK.tabanTuval)(), K[0], -K[3], K[2]-K[0], K[3]-K[1]); tkC.globalAlpha = 1;
    tkC.setTransform(dpr*kx, 0, 0, -dpr*ky, dpr*(ox - B[0]*kx), dpr*(oy + B[3]*ky));
    tkC.save(); tkC.beginPath(); tkC.rect(B[0], B[1], B[2]-B[0], B[3]-B[1]); tkC.clip();   // harita kutusunun dışı boş
    tkC.lineCap = "round"; tkC.lineJoin = "round";
    // volkan kuşakları (alan), sonra sınırlar, en üstte volkan üçgenleri
    for(const k of TK.kusaklar){ if(!icinde(k.kutu)) continue;
      tkC.fillStyle = k.sonuk ? "rgba(150,142,132,.28)" : "rgba(255,112,56,.26)"; tkC.fill(k.alanYol); }
    for(const s of TK.sinirlar){ if(!icinde(s.kutu)) continue;
      const tur = tkTur(s.s);
      tkC.strokeStyle = "rgba(11,17,22,.55)"; tkC.lineWidth = 3.4*birim; tkC.setLineDash([]); tkC.stroke(s.yol);
      tkC.strokeStyle = TK_RENK[tur]; tkC.lineWidth = 1.8*birim;
      tkC.setLineDash(s.s === "CRB" ? [5*birim, 3.5*birim] : []); tkC.stroke(s.yol); }
    tkC.setLineDash([]);
    // dişler: yakınsak sınırda üst levha tarafında üçgenler
    tkC.fillStyle = TK_RENK.yak;
    for(const s of TK.sinirlar){ if(!s.u || tkTur(s.s) !== "yak" || !icinde(s.kutu)) continue;
      const b = 4.2*birim, yol = new Path2D();
      boyunca(s.p, 16*birim, (x, y, tx, ty) => { const nx = -ty*s.u, ny = tx*s.u;
        yol.moveTo(x - tx*b*0.7, y - ty*b*0.7); yol.lineTo(x + nx*b*1.2, y + ny*b*1.2); yol.lineTo(x + tx*b*0.7, y + ty*b*0.7); yol.closePath(); });
      tkC.fill(yol); }
    // volkanlar: yay cephesinde ve yarıklarda üçgen (ekranda yukarı bakar)
    const ucgen = (yol, x, y, b) => { yol.moveTo(x - b, y - b*0.75); yol.lineTo(x + b, y - b*0.75); yol.lineTo(x, y + b); yol.closePath(); };
    for(const [liste, anahtar, aralik] of [[TK.kusaklar, "on", 30], [TK.yariklar, "p", 46]]){
      for(const k of liste){ if(!icinde(k.kutu)) continue;
        const yol = new Path2D(), b = 3.6*birim;
        boyunca(k[anahtar], aralik*birim, (x, y) => ucgen(yol, x, y, b));
        tkC.fillStyle = anahtar === "p" ? "#f2c14e" : k.sonuk ? "#8f887e" : "#ff6a3d";
        tkC.strokeStyle = "rgba(11,17,22,.7)"; tkC.lineWidth = 0.9*birim; tkC.fill(yol); tkC.stroke(yol); } }
    tkC.restore();
    // levha adları ve hızları: tohum noktasında, ekran uzayında (blok ve taban yaşı görünümünde yazılmaz)
    tkC.setTransform(dpr, 0, 0, dpr, 0, 0);
    if(lm !== "levha") return;
    tkC.font = `600 11px system-ui, sans-serif`; tkC.textAlign = "center"; tkC.textBaseline = "middle";
    for(const L of Object.values(TK.levhalar)){ const [la, lo] = L.tohum;
      const X = ox + (lo-B[0])/sx*olcek, Y = oy + (B[3]-la)/sy*olcek;
      if(X < -60 || X > w/dpr + 60 || Y - PY < g.ust + 20 || Y - PY > g.alt - 20 || la > B[3] - 1 || la < B[1] + 1 || lo < B[0] + 1 || lo > B[2] - 1) continue;
      const hiz = L.hiz ? `${virgul(L.hiz.toFixed(1))} cm/yıl` : "sabit";
      tkC.lineWidth = 3; tkC.strokeStyle = "rgba(11,17,22,.8)"; tkC.fillStyle = "#f1ece2";
      tkC.strokeText(L.ad, X, Y - 7); tkC.fillText(L.ad, X, Y - 7);
      tkC.font = `11px system-ui, sans-serif`; tkC.fillStyle = "#cfc8bb"; tkC.strokeText(hiz, X, Y + 7); tkC.fillText(hiz, X, Y + 7);
      tkC.font = `600 11px system-ui, sans-serif`;
      if(L.hiz){ const [ve, vn] = L.v, m = Math.hypot(ve, vn) || 1, ux = ve/m, uy = -vn/m, ax = X, ay = Y + 30, u = 6 + 1.5*Math.min(4, m);
        tkC.strokeStyle = "rgba(11,17,22,.8)"; tkC.lineWidth = 4; tkC.beginPath(); tkC.moveTo(ax - ux*u, ay - uy*u); tkC.lineTo(ax + ux*u, ay + uy*u); tkC.stroke();
        tkC.strokeStyle = "#f1ece2"; tkC.lineWidth = 1.6; tkC.beginPath(); tkC.moveTo(ax - ux*u, ay - uy*u); tkC.lineTo(ax + ux*u, ay + uy*u);
        tkC.moveTo(ax + ux*u - ux*5 - uy*4, ay + uy*u - uy*5 + ux*4); tkC.lineTo(ax + ux*u, ay + uy*u); tkC.lineTo(ax + ux*u - ux*5 + uy*4, ay + uy*u - uy*5 - ux*4); tkC.stroke(); } }
  }
  // kart: levha, en yakın sınır (~250 km içinde), volkan kuşağı
  function tektSatiri(lon, lat){
    if(!TK) return "";
    const out = [], cz = Math.cos(lat*Math.PI/180), km = (a, b) => Math.hypot((a-lon)*cz, b-lat)*111.2;
    const id = TK.levhaAt(lon, lat), L = TK.levhalar[id];
    const buyukBas = t => t[0].toLocaleUpperCase("tr-TR") + t.slice(1);
    if(L) out.push(kalem("Levha", L.ad, `<p>${buyukBas(L.tur)}. ${L.hiz ? `${buyukBas(L.yon)} doğru yılda ${virgul(L.hiz.toFixed(1))} cm hareket ediyor.` : "Sabit kabul edilir; öteki levhaların hızı buna göre ölçülür."}</p>`,
      LEVHA_RENK[id] && `rgb(${LEVHA_RENK[id].join(",")})`));
    const bk = TK.blokAt(lon, lat), bj = bk && TK.bloklar[bk];
    if(bj) out.push(kalem("Kabuk bloğu", bj.ad, `<p>${bj.dogum ? `İlk görünüşü ${bin(bj.dogum)} MYÖ` : ""}${bj.birlesme && bj.birlesme !== bj.dogum ? `; kıtaya katılışı ${bin(bj.birlesme)} MYÖ` : ""}${bj.dogum ? ". " : ""}Bugün ${bj.levha} üstünde.</p>`
      + `<p class="soluk">${bj.dayanak}</p>`, `rgb(${bj.renk.join(",")})`));
    const ty = TK.tabanAt(lon, lat);
    if(ty !== null && ty <= 253) out.push(kalem("Okyanus tabanı", `~${ty} milyon yıl`, `<p>Tabanın yaşı: sırttan uzaklık bölü yarı açılma hızı (sahibin paketi).</p>`, `rgb(${tabanRenk(ty).join(",")})`));
    else if(ty === 254) out.push(kalem("Okyanus tabanı", "batık kıta", `<p>Batık kıta kabuğu (Batı Platosu ya da Güney Kıtası); derinliği belirlenmedi.</p>`, `rgb(${BATIK_RENK.join(",")})`));
    let en = null, ed = 250;
    for(const s of TK.sinirlar){ const k = s.kutu; if(lon < k[0]-3 || lon > k[2]+3 || lat < k[1]-3 || lat > k[3]+3) continue;
      for(let i=0;i<s.p.length/2;i++){ const d = km(s.p[2*i], s.p[2*i+1]); if(d < ed){ ed = d; en = s; } } }
    // sınıf bu kesimin, not sınırın tamamının hareketi; ikisi farklı olabilir, ayrı yazılır
    if(en) out.push(kalem("Yakın sınır", `~${Math.max(10, Math.round(ed/10)*10)} km`, `<p>${en.ad}. Bu kesim: ${TK.siniflar[en.s] || en.s}.</p>`
      + (en.n ? `<p class="soluk">Sınırın genelinde ${en.n.replace(/^\[tasarım\]\s*/, "")}</p>` : "")));
    tkC.setTransform(1,0,0,1,0,0);
    const kus = TK.kusaklar.find(k => lon >= k.kutu[0] && lon <= k.kutu[2] && lat >= k.kutu[1] && lat <= k.kutu[3] && tkC.isPointInPath(k.alanYol, lon, lat));
    if(kus) out.push(kalem("Volkan", kus.sonuk ? "sönmüş kuşak" : "etkin kuşak", `<p>${kus.ad}. Bu kesimde levhalar yılda ~${virgul(kus.y.toFixed(1))} cm yaklaşıyor.</p>`));
    else { const yr = TK.yariklar.find(r => { for(let i=0;i<r.p.length/2;i++) if(km(r.p[2*i], r.p[2*i+1]) < 60) return true; return false; });
      if(yr) out.push(kalem("Volkan", "seyrek (yarık)", `<p>${yr.ad}. Yarık boyunca seyrek volkanlar.</p>`)); }
    return out.join("");
  }


  /* Hareketli ruzgar: Windy/earth.nullschool usulu parcaciklar. Her parcacik
     hucre koordinatinda durur, her karede bulundugu yerdeki ruzgar kadar
     ilerler ve kisa bir iz birakir; iz her karede biraz soner. Parcaciklar
     60-110 karelik omurden sonra gorunen alanda rastgele yeniden dogar.
     Canvas2D ve CPU: en fazla 2000 parcacik telefonda rahat; hesap yalniz Dolasim
     sekmesi acik ve anahtar aciksa, sayfa gorunurken (rAF) doner. Harita
     kaydirilinca izler silinir, yoksa eski yerlerinde bulasik kalirlar. */
  /* Akintilar. Akinti gosteriminde parcaciklar butun denizde yuzey akintisi alaninda akar
     (data/akinti.png: uret.py, akinti_alan.py; ruzgardan Stommel jiri ve Ekman suruklenmesi,
     elle cizilen akintilar ustune islenmis). Asagidaki yol yardimcilari ayrinti kartinda
     "hangi elle cizilmis akintinin icindesin" sorusu icin. */
  function akarMi(a){ return a.hiz_cm_s != null; }
  const akintiKip = () => ayar.akim === "akinti" && !!(D.dol && D.dol.au);
  // akinti.png acilista yuklenemediyse (zayif baglanti, eski onbellek) Akinti secilince yeniden dener;
  // olmazsa sessiz kalmaz, panelde soyler
  let akYukleniyor = null, akHata = false;
  function akintiGerekirseYukle(elle){
    if((akHata && !elle) || ayar.akim !== "akinti" || !D.dol || D.dol.au || akYukleniyor || !D.R.dolasim || !D.R.dolasim.akinti_ust) return;
    akYukleniyor = resimYukle("data/akinti.png?r=" + Date.now()).then(im => {
      resimler.akinti = im; D.dol = dolasimHazirla(D, resimler.dolasim, im); akHata = !D.dol.au;
    }).catch(() => { akHata = true; }).finally(() => { akYukleniyor = null; if(katman === "dolasim"){ aciklamaYaz(); ciz(); } }); }
  // (lon, lat) noktasinda akinti alani [u, v] m/s (ay: 0-11, 12 yil); veri yoksa null
  function akAlan(lon, lat, ay){ const k = D.dol; if(!k || !k.au) return null;
    const x = (lon-B[0])/(B[2]-B[0])*W - 0.5, y = (B[3]-lat)/(B[3]-B[1])*H - 0.5;
    return [dolOrnek(D, k.au[ay], x, y, k.akIz), dolOrnek(D, k.av[ay], x, y, k.akIz)]; }
  function akinYol(a){ if(a._yol) return a._yol;
    const p = a.yol, n = p.length, lo = [], la = [], S = 12;
    for(let i=0;i<n-1;i++){ const a0 = p[Math.max(0,i-1)], a1 = p[i], a2 = p[i+1], a3 = p[Math.min(n-1,i+2)],
        c1x = a1[0]+(a2[0]-a0[0])/6, c1y = a1[1]+(a2[1]-a0[1])/6, c2x = a2[0]-(a3[0]-a1[0])/6, c2y = a2[1]-(a3[1]-a1[1])/6;
      for(let k=0;k<S;k++){ const t = k/S, u = 1-t, w0 = u*u*u, w1 = 3*u*u*t, w2 = 3*u*t*t, w3 = t*t*t;
        lo.push(w0*a1[0]+w1*c1x+w2*c2x+w3*a2[0]); la.push(w0*a1[1]+w1*c1y+w2*c2y+w3*a2[1]); } }
    lo.push(p[n-1][0]); la.push(p[n-1][1]);
    const cum = [0]; for(let i=1;i<lo.length;i++){ const cs = Math.cos((la[i]+la[i-1])/2*Math.PI/180);
      cum.push(cum[i-1] + Math.hypot((lo[i]-lo[i-1])*cs, la[i]-la[i-1])*KM_DERECE); }
    return a._yol = {lo, la, cum, uz: cum[cum.length-1]};
  }
  // yolun s km'sindeki nokta, soluna off km ote
  function akinKonum(y, s, off){ const c = y.cum; let i = 0, j = c.length-1;
    while(j-i > 1){ const m = (i+j)>>1; if(c[m] <= s) i = m; else j = m; }
    const t = c[j] > c[i] ? Math.max(0, Math.min(1, (s-c[i])/(c[j]-c[i]))) : 0,
          la = y.la[i] + (y.la[j]-y.la[i])*t, lo = y.lo[i] + (y.lo[j]-y.lo[i])*t, cs = Math.max(0.05, Math.cos(la*Math.PI/180)),
          tx = (y.lo[j]-y.lo[i])*cs, ty = y.la[j]-y.la[i], tl = Math.hypot(tx, ty) || 1;
    return [lo - ty/tl*off/(KM_DERECE*cs), la + tx/tl*off/KM_DERECE]; }
  function akinTaper(a, poz){ const t = a.taper || [1, 1], x = Math.max(0, Math.min(1, poz))*(t.length-1), i = Math.min(t.length-2, x|0);
    return t[i] + (t[i+1]-t[i])*(x-i); }

  // (lon, lat) noktasina en yakin akinti: {d km, a, dx, dy (yol yonu), hz, hzEks cm/s}; yalniz: sadece akan akintilar
  function akinBul(lon, lat, yalniz){ const rad = Math.PI/180, c = Math.cos(lat*rad); let ak = null;
    for(const a of D.akintilar){ if(/genlik/i.test(a.ad) || (yalniz && !akarMi(a))) continue; for(let s = 0; s+1 < a.yol.length; s++){
      const [x1, y1] = a.yol[s], [x2, y2] = a.yol[s+1], dx = (x2-x1)*c, dy = y2-y1, px = (lon-x1)*c, py = lat-y1, L = dx*dx+dy*dy || 1e-9,
            t = Math.max(0, Math.min(1, (px*dx+py*dy)/L)), d = Math.hypot(px-t*dx, py-t*dy)*KM_DERECE;
      if(!ak || d < ak.d) ak = {d, a, dx, dy, hz: null, hzEks: null}; } }
    if(ak && akarMi(ak.a)){ const y = akinYol(ak.a); let en = 1e18, es = 0;   // yol boyunca en yakin konum
      for(let q=0;q<y.lo.length;q++){ const dd = Math.hypot((y.lo[q]-lon)*c, y.la[q]-lat); if(dd < en){ en = dd; es = y.cum[q]; } }
      ak.hzEks = ak.a.hiz_cm_s*akinTaper(ak.a, es/y.uz); ak.hz = ak.hzEks*Math.exp(-Math.pow(ak.d/ak.a.genislik_km, 2)); }
    return ak; }

  const parcacik = (() => {
    const cv = $("#parcacik"), c = cv.getContext("2d");
    let P = null, sayi = 0, calisiyor = false, son = null, yer0 = null, sonZaman = 0;
    const ac = () => katman==="dolasim" && D.dol && (akintiKip() || (ayar.akim !== "akinti" && ayar.parcacik));
    // yalniz gorunen haritada dogar (yatay duzende dokun altina harcanmasin)
    // akinti kipinde yalniz denizde dogar (karada akinti yok, parcacik bosa gider)
    // haritada cizilen ince kara maskesiyle (kaba izgaranin kiyi hucresi karaya tasar)
    const denizMi = (x, y) => { const gx = Math.min(W-1, Math.max(0, Math.round(x))), gy = Math.min(H-1, Math.max(0, Math.round(y)));
      return !D.land[gy*W + gx]; };
    function dogur(i){ const g = gorunen(), ak = akintiKip();
      for(let n=0;n<12;n++){ const sx = Math.random()*g.w, sy = g.ust + Math.random()*(g.alt-g.ust);
        P[i*4] = (sx-ox)/olcek - 0.5; P[i*4+1] = (sy-oy)/olcek - 0.5; if(!ak || denizMi(P[i*4], P[i*4+1])) break; }
      P[i*4+2] = 0; P[i*4+3] = 60 + Math.random()*50; }
    function kur(){ const r = cv.getBoundingClientRect();
      cv.width = Math.round(r.width*dpr); cv.height = Math.round(r.height*dpr);
      // dikeyde sayi eskisi gibi; yatayda yan dokun kapladigi pay dusulur
      sayi = Math.min(2000, Math.round(gorunen().w*r.height/300)); P = new Float32Array(sayi*4);
      for(let i=0;i<sayi;i++){ dogur(i); P[i*4+2] = Math.random()*P[i*4+3]; } c.clearRect(0, 0, cv.width, cv.height); }
    // Harita kayınca izler onunla kayar (29 Aralık); önceden her harekette silinip baştan doğuyordu. Ekrandan çıkan parçacık
    // karşı kenardan girer: yeni açılan yer hemen dolar.
    function kaydir(){ const k = olcek/yer0.olcek, dx = Math.round((ox - yer0.ox*k)*dpr), dy = Math.round((oy - yer0.oy*k)*dpr);
      c.globalCompositeOperation = "copy"; c.drawImage(cv, dx, dy, cv.width*k, cv.height*k); c.globalCompositeOperation = "source-over";
      yer0 = {ox: yer0.ox*k + dx/dpr, oy: yer0.oy*k + dy/dpr, olcek};   // yuvarlama artığı sonraki kareye kalır
      const g = gorunen(), h = g.alt - g.ust, ak = akintiKip(), sar = (v, n) => ((v % n) + n) % n;
      for(let i=0;i<sayi;i++){ const j = i*4, sx = ox + (P[j]+0.5)*olcek, sy = oy + (P[j+1]+0.5)*olcek;
        if(sx >= 0 && sx <= g.w && sy >= g.ust && sy <= g.alt) continue;
        P[j] = (sar(sx, g.w) - ox)/olcek - 0.5; P[j+1] = (g.ust + sar(sy - g.ust, h) - oy)/olcek - 0.5;
        if(ak && !denizMi(P[j], P[j+1])) dogur(i); } }
    return {
      get calisiyor(){ return calisiyor; },
      gorunumDegisti(){ const g = ac();
        if(!g){ if(calisiyor){ calisiyor = false; c.clearRect(0, 0, cv.width, cv.height); cv.hidden = true; } return; }
        const imza = `${canvas.width},${canvas.height},${donem},${ayar.akim}`;
        if(!calisiyor){ calisiyor = true; cv.hidden = false; sonZaman = 0; kur(); }
        else if(imza !== son){ if(cv.width !== canvas.width || cv.height !== canvas.height) kur(); else c.clearRect(0, 0, cv.width, cv.height);
          for(let i=0;i<sayi;i++) dogur(i); }
        else if(yer0.ox !== ox || yer0.oy !== oy || yer0.olcek !== olcek){ kaydir(); return; }
        son = imza; yer0 = {ox, oy, olcek}; },
      adim(){ if(!calisiyor) return;
        // Hiz ve iz uzunlugu 60 Hz'lik kareye gore tanimli; 90/120 Hz ekranda
        // parcaciklar 1.5-2 kat hizli akip izleri kisaliyordu (gece denetimi).
        // Adim gecen sureyle olceklenir; arka plandan donuste sicrama olmasin
        // diye 3 kareyle sinirli.
        const simdi = performance.now(), f = sonZaman ? Math.min(3, Math.max(0.25, (simdi - sonZaman)/16.67)) : 1; sonZaman = simdi;
        // akinti: ayni parcaciklar akinti alaninda; hiz carpani ruzgarin ~13 kati (Gercek Dunya 20; hizli kiyi akintilari ekrandan firlamasin)
        const ak = akintiKip(), m = donem<0 ? 12 : donem, U = ak ? D.dol.au[m] : D.dol.u[m], V = ak ? D.dol.av[m] : D.dol.v[m],
              ust = ak ? 0.6 : D.dol.ruzgar_ust, k = (ak ? 5 : 0.38)*f/olcek, iz = ak ? D.dol.akIz : null;
        // eski izleri sondur (hedef-icinde: yalniz alfa azalir, renk karismaz)
        c.globalCompositeOperation = "destination-in"; c.fillStyle = `rgba(0,0,0,${Math.pow(0.86, f).toFixed(3)})`; c.fillRect(0, 0, cv.width, cv.height);
        c.globalCompositeOperation = "source-over"; c.lineWidth = 1.1*dpr; c.lineCap = "round";
        const kova = [[], [], []];   // hiza gore uc parlaklik; ayni stille toplu cizim hizli
        for(let i=0;i<sayi;i++){ const j = i*4, x = P[j], y = P[j+1];
          if((P[j+2] += f) > P[j+3] || x < 0 || y < 0 || x > W-1 || y > H-1){ dogur(i); continue; }
          if(ak){   // akinti: hizli akintida uzun adim kirik cizgi yapmasin; 3 alt adim, orta nokta (RK2) ile egriyi izler
            let px = x, py = y, h = 0; const kk = k/3;
            for(let a=0;a<3;a++){ const u0 = dolOrnek(D, U, px, py, iz), v0 = dolOrnek(D, V, px, py, iz),
                mx = px + u0*kk/2, my = py - v0*kk/2, u1 = dolOrnek(D, U, mx, my, iz), v1 = dolOrnek(D, V, mx, my, iz),
                qx = px + u1*kk, qy = py - v1*kk; h = Math.hypot(u1, v1);
              kova[h < ust*0.25 ? 0 : h < ust*0.5 ? 1 : 2].push(ox + (px+0.5)*olcek, oy + (py+0.5)*olcek, ox + (qx+0.5)*olcek, oy + (qy+0.5)*olcek);
              px = qx; py = qy; }
            if(h < 0.005 || !denizMi(px, py)){ dogur(i); continue; }   // karaya ya da durgun suya varan yeniden dogar
            P[j] = px; P[j+1] = py; continue; }
          const u = dolOrnek(D, U, x, y), v = dolOrnek(D, V, x, y), h = Math.hypot(u, v);
          const nx = x + u*k, ny = y - v*k;   // ekranda ~0.38 px/kare her m/s icin
          kova[h < ust*0.25 ? 0 : h < ust*0.5 ? 1 : 2].push(ox + (x+0.5)*olcek, oy + (y+0.5)*olcek, ox + (nx+0.5)*olcek, oy + (ny+0.5)*olcek);
          P[j] = nx; P[j+1] = ny; }
        const g = gorunen();
        kova.forEach((a, t) => { c.strokeStyle = `rgba(${ak ? "150,214,236" : "240,236,226"},${[0.4, 0.62, 0.85][t]})`; c.beginPath();
          for(let q=0;q<a.length;q+=4){ if(a[q+1] < g.ust || a[q+1] > g.alt) continue;
            c.moveTo(a[q]*dpr, a[q+1]*dpr); c.lineTo(a[q+2]*dpr, a[q+3]*dpr); }
          c.stroke(); });
      },
    };
  })();

  /* Ruzgar: akis cizgileri. Esit aralikli tohumlardan akis yonunde ileri-geri izlenir; bir cizgi baskasina ~d px
     yaklasinca durur (Jobard-Lefer'in sade hali), boylece cizgiler ust uste binmez ve alani esit doldurur. Hiz, cizginin
     kalinligi ve parlakligiyla okunur; yon, ucundaki kucuk okla.
     Çizgiler haritaya bağlıdır (29 Aralık): bir ölçekte bir kez izlenir, kaydırırken öğe CSS ile taşınır ve yalnız yeni
     açılan alana çizgi eklenir; duranlar yerinde kalır. Önceden ekranın köşesinden dizilip parmak durunca baştan
     kuruluyordu: açılan kenar boş kalıyor, sonra bütün çizgiler yer değiştiriyordu. */
  let rz = null;   // {anahtar, ox, oy: kuruluş anı; cizgiler: [{p: noktalar, k: kademe, d: yol, x0, y0, x1, y1}], kap: dolu alan, grup}
  function ruzgarKaydir(){
    if(!(katman === "dolasim" && D.dol && ayar.akim !== "akinti" && !ayar.parcacik)){ if(rz){ rz = null; kaplama.innerHTML = ""; } return; }
    const r = kutuAl(), g = gorunen(), vb = `0 0 ${r.width} ${r.height}`; if(kaplama.getAttribute("viewBox") !== vb) kaplama.setAttribute("viewBox", vb);
    const kr = `inset(${Math.round(g.ust)}px 0 ${Math.max(0, Math.round(r.height - g.alt))}px)`; if(kr !== kirpma) ruzgarKap.style.clipPath = kirpma = kr;
    if(!rz || rz.donem !== donem || rz.olcek !== olcek && !harekette()){ rz = {donem, olcek, ox, oy, cizgiler: [], kap: null, grup: 0}; kaplama.innerHTML = ""; }
    const k = olcek/rz.olcek, dx = ox - rz.ox*k, dy = oy - rz.oy*k;
    kaplama.style.transform = `translate(${dx.toFixed(2)}px,${dy.toFixed(2)}px) scale(${k.toFixed(5)})`;
    if(k !== 1) return;   // yakınlaşırken ölçeklenir, durunca yeni ölçekte kurulur
    // ekran, çizgilerin kendi düzleminde; payın üçte ikisi bitince yeni alan doldurulur
    const e = [-dx, g.ust - dy, r.width - dx, g.alt - dy], K = rz.kap, m = 50;
    if(K && e[0] - m >= K[0] && e[1] - m >= K[1] && e[2] + m <= K[2] && e[3] + m <= K[3]) return;
    const P = 150, Q = 100;
    if(rz.grup > 12){   // uzun kaydırma: ekrandan uzak çizgiler bırakılır, kalanlar tek öğede toplanır (görünen değişmez)
      rz.cizgiler = rz.cizgiler.filter(c => c.x1 > e[0] - 2*P && c.x0 < e[2] + 2*P && c.y1 > e[1] - 2*Q && c.y0 < e[3] + 2*Q);
      kaplama.innerHTML = ruzgarYol(rz.cizgiler); rz.grup = 1; }
    rz.kap = [e[0] - P, e[1] - Q, e[2] + P, e[3] + Q];
    const yeni = ruzgarIzle(rz.kap, K); if(!yeni.length) return;
    rz.cizgiler.push(...yeni); rz.grup++; kaplama.insertAdjacentHTML("beforeend", ruzgarYol(yeni)); }
  // [x0, y0, x1, y1] alanında boş kalan yerlere yeni çizgiler; E: zaten dolu alan, orada tohum denenmez
  function ruzgarIzle(A, E){
    const m = donem<0 ? 12 : donem, U = D.dol.u[m], V = D.dol.v[m], ust = D.dol.ruzgar_ust, ROX = rz.ox, ROY = rz.oy;
    const hiz = (x, y) => { const hx = (x-ROX)/olcek - 0.5, hy = (y-ROY)/olcek - 0.5;
      if(hx < 0 || hy < 0 || hx > W-1 || hy > H-1) return null;
      return [dolOrnek(D, U, hx, hy), -dolOrnek(D, V, hx, hy)]; };   // ekranda y asagi
    // doluluk ızgarası çizginin boyu kadar geniş: çizgi alanın kenarında kesilmez
    const d = 15, ADIM = 2.5, EN = 90, x0 = A[0] - EN - d, y0 = A[1] - EN - d, gw = Math.ceil((A[2]-A[0]+2*(EN+d))/d)+1, gh = Math.ceil((A[3]-A[1]+2*(EN+d))/d)+1;
    const dolu = new Uint32Array(gw*gh);
    const bos = (x, y, sahip) => { const cx = Math.floor((x-x0)/d), cy = Math.floor((y-y0)/d);
      for(let j=-1;j<=1;j++) for(let i=-1;i<=1;i++){ const k = (cy+j)*gw + cx+i;
        if(cy+j<0 || cx+i<0 || cy+j>=gh || cx+i>=gw) continue;
        if(dolu[k] && dolu[k] !== sahip){ const dx = x0 + (cx+i+0.5)*d - x, dy = y0 + (cy+j+0.5)*d - y; if(dx*dx+dy*dy < d*d*0.55) return false; } }
      return true; };
    const isle = (yol, sahip) => { for(const [x, y] of yol){ const cx = Math.floor((x-x0)/d), cy = Math.floor((y-y0)/d); if(cx >= 0 && cy >= 0 && cx < gw && cy < gh) dolu[cy*gw + cx] = sahip; } };
    let no = 1; for(const c of rz.cizgiler) if(c.x1 > x0 && c.x0 < x0 + gw*d && c.y1 > y0 && c.y0 < y0 + gh*d) isle(c.p, ++no);
    const yeni = [], a13 = d*1.3;
    // tohumlar rz düzleminin sabit ızgarasında: alan nereden açılırsa açılsın aynı yerler denenir
    for(let j = Math.ceil(A[1]/a13); j*a13 < A[3]; j++) for(let i = Math.ceil(A[0]/a13) - 1; i*a13 < A[2]; i++){
      const sx = (i + (j & 1)*0.46)*a13, sy = j*a13;
      if(E && sx > E[0] && sx < E[2] && sy > E[1] && sy < E[3]) continue;
      if(!bos(sx, sy, 0) || !hiz(sx, sy)) continue;
      const sahip = ++no, iz = yon => { const p = []; let x = sx, y = sy;
        for(let k=0;k<EN/ADIM;k++){ const w = hiz(x, y); if(!w) break; const h = Math.hypot(w[0], w[1]); if(h < 0.2) break;
          const nx = x + yon*w[0]/h*ADIM, ny = y + yon*w[1]/h*ADIM;
          if(!bos(nx, ny, sahip)) break; p.push([nx, ny, h]); x = nx; y = ny; }
        return p; };
      const geri = iz(-1).reverse(), ileri = iz(1), yol = [...geri, [sx, sy, 0], ...ileri];
      if(yol.length*ADIM < 14) continue;
      isle(yol, sahip);
      let hs = 0, n = 0; for(const q of yol) if(q[2]){ hs += q[2]; n++; } const hh = n ? hs/n : 0;
      let dd = `M${yol[0][0].toFixed(1)},${yol[0][1].toFixed(1)}`; for(let k=1;k<yol.length;k+=2) dd += `L${yol[k][0].toFixed(1)},${yol[k][1].toFixed(1)}`;
      // ucta ok: son iki noktanin yonunde
      const a = yol[yol.length-1], b = yol[Math.max(0, yol.length-3)], ax = a[0]-b[0], ay = a[1]-b[1], al = Math.hypot(ax, ay) || 1;
      const ux = ax/al*4.5, uy = ay/al*4.5;
      dd += `M${(a[0]-ux-uy*0.7).toFixed(1)},${(a[1]-uy+ux*0.7).toFixed(1)}L${a[0].toFixed(1)},${a[1].toFixed(1)}L${(a[0]-ux+uy*0.7).toFixed(1)},${(a[1]-uy-ux*0.7).toFixed(1)}`;
      const X = yol.map(q => q[0]), Y = yol.map(q => q[1]);
      yeni.push({p: yol, k: Math.min(3, Math.floor(hh/ust*5)), d: dd, x0: Math.min(...X), x1: Math.max(...X), y0: Math.min(...Y), y1: Math.max(...Y)});
    }
    return yeni; }
  function ruzgarYol(cizgiler){ let out = "";
    for(let k=0;k<4;k++){ const dd = cizgiler.filter(c => c.k === k).map(c => c.d).join(""); if(!dd) continue;   // hiza gore 4 kalinlik
      out += `<path d="${dd}" fill="none" stroke="#0b1116" stroke-opacity=".45" stroke-width="${(2.6+k*0.5).toFixed(1)}" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path class="ruzgar" d="${dd}" fill="none" stroke="#ebe6dc" stroke-opacity="${(0.55+k*0.13).toFixed(2)}" stroke-width="${(0.9+k*0.35).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round"/>`; }
    return out; }

  /* ================================================================ C arayüzü
     Yerleşim: harita bütün ekran. Üstte başlık (katman adı, alt satır, küçük lejant şeridi),
     altta kadran (katmanlar tek satırda, kamera kipi seçicisi gibi kaydırılır ya da dokunulur)
     ve aylık katmanlarda ay cetveli. Kenarlarda yalnız saydam karartma; panel yok.
     Dokununca noktada halka ve yanında çağrı balonu: o noktada AÇIK KATMANIN değeri.
     Balona dokununca ayrıntı levhası (yarı / tam), harita noktayı levhanın üstünde tutar.
     Halka sürüklenir (büyüteç), uzun basış da açar. Katman seçenekleri ve tam lejant
     başlığa dokununca, ayarlar sağ üstteki düğmeden. Bütün geçişler transform ile. */
  const KATMANLAR = [
    {g:"iklim", t:"Köppen", ad:"İklim sınıfları", k:"iklim", not:"Köppen-Geiger sınıflaması; paylar kara alanına göre."},
    {g:"iklim", t:"Sıcaklık", ad:"Sıcaklık", k:"sicaklik", not:"Aylık ya da yıllık ortalama; gündüz ve gece de seçilebilir. Renk ölçeği sabit, Gerçek Dünya ile aynı."},
    {g:"iklim", t:"Yağış", ad:"Yağış", k:"yagis", not:"Aylık ya da yıllık toplam. Renk ölçeği sabit, Gerçek Dünya ile aynı."},
    {g:"iklim", t:"Kar", ad:"Kar", k:"kar", not:"Yıl görünümünde kar örtüsünün yerde kaldığı ay sayısı; ay görünümünde o ayın ortasında yerdeki kar."},
    {g:"iklim", t:"Rüzgâr", ad:"Rüzgâr ve akıntılar", k:"dolasim", var:!!D.dol, not:"Yüzey rüzgârı ve okyanus akıntıları. Zemin rengi deniz sıcaklığını ya da rüzgâr hızını gösterir; akıntılar rüzgârdan hesaplanır, elle çizilen sıcak ve soğuk akıntılar üstüne işlenir."},
    {g:"yeryuzu", t:"Yükseklik", ad:"Yükseklik", k:"arazi", am:"yukseklik", not:"Metre cinsinden. Kabartma gölgesi ayarlardan açılıp kapanır."},
    {g:"yeryuzu", t:"Levhalar", ad:"Levhalar", k:"arazi", am:"levha", var:!!D.tk, not:"Tektonik levhalar, sınırları ve volkan kuşakları; kabuk blokları, okyanus tabanı yaşı ve zaman çubuğuyla geçmiş."},
    {g:"yeryuzu", t:"Görünüm", ad:"Görünüm", k:"arazi", am:"gorunum", var:!!GR, not:"Yer şekli, kaya, yüzey çökeli, kayalık, bitki yapısı, iklim ve suyun bileşimi: ~60 görünüm türü, her biri Dünya'dan bir örnekle."},
    {g:"yeryuzu", t:"Kaya", ad:"Kaya", k:"arazi", am:"kaya", var:!!KY, not:"Ana kaya: tektonik hikâyeden kaya illeri (koyu çizgi il sınırı) ve içlerindeki kaya grupları; Yüzey seçeneğinde ovaları ve havzaları örten gevşek çökel de. Taslak; hikâyeden kurallarla."},
    {g:"yeryuzu", t:"Maden", ad:"Maden yatakları", k:"arazi", am:"maden", var:!!MD, not:"Maden illeri, yataklar ve damarlar: kaya, tektonik, iklim ve sudan gezegen çapında kurallarla; bugün bilinen bütün yatak türleri. Yatakların ve damarların yeri varsayım."},
    {g:"yeryuzu", t:"Tehlike", ad:"Doğal tehlikeler", k:"arazi", am:"tehlike", var:!!TH, not:"Deprem, volkan, tsunami, heyelan, çığ, nehir taşkını, ani sel, nehrin yatak değiştirmesi, tropik fırtına, fırtına ve orman yangını: tektonik, iklim, kaya ve sudan gezegen çapında kurallarla, kurallar gerçek Dünya'da ayarlı. Birleşik haritada her yerin en yüksek tehlikesi."},
    {g:"yasam", t:"Bitki", ad:"Bitki örtüsü", k:"arazi", am:"bitki", var:!!BI, not:"İklime göre beklenen doğal bitki örtüsü (BIOME1 eşikleri)."},
    {g:"yasam", t:"Toprak", ad:"Toprak", k:"arazi", am:"toprak", var:!!TP, not:"İklime ve araziye göre WRB toprak türleri."},
    {g:"yasam", t:"Tarım", ad:"Tarım", k:"arazi", am:"tarim", var:!!TR, not:"16-17. yüzyıl tarımıyla en uygun ekin (22 ekin) ya da verimlilik puanı; ısı, su, ıslaklık, toprak ve araziden."},
    {g:"yasam", t:"Hayvan", ad:"Hayvanlar", k:"arazi", am:"hayvan", var:!!HY, not:"Bu dünya için tasarlanan hayvanlardan aynı yerde kaçı yaşıyor; ya da hayvan toplulukları."},
    {g:"insan", t:"İnsan", ad:"İnsan", k:"arazi", am:"insan", var:!!IN, not:"Tarımdan önce insanın yaşadığı yerler, on iki halkın yurdu, ilk tarım yerleri ve yayılması, açılan orman (2.000 yıl öncesine kadar)."},
    {g:"insan", t:"Ulaşım", ad:"Ulaşım", k:"arazi", am:"ulasim", var:!!ULJ, not:"Yolsuz arazide yaya, atlı, yük kervanı, nehir teknesi ve yelkenliyle yolculuk süresi, aya göre: koyduğunuz noktalar arasında en hızlı rota, geçilebilirlik ve doğal koridorlar. Hızlar gerçek Dünya'da ayarlı (yelkenli CLIWOC seyir defterleriyle)."},
  ].filter(c => c.var !== false);
  const simdiki = () => KATMANLAR.find(c => c.k === katman && (!c.am || c.am === (ayar.araziMod || "yukseklik"))) || KATMANLAR[0];
  const aylik = k => k === "sicaklik" || k === "yagis" || k === "kar" || k === "dolasim";
  const kucukSerit = renkler => `linear-gradient(90deg,${renkler.map((c, i) => `${c} ${(i/renkler.length*100).toFixed(1)}% ${((i+1)/renkler.length*100).toFixed(1)}%`).join(",")})`;
  // tarım puanı -> renk (tarim.py rampa_paleti: indeks = puan + 1, duraklar arası doğrusal)
  const TR_PAL = TRJ && TRJ.rampa ? Array.from({length: 101}, (_, p) => { const r = TRJ.rampa; let k = 0;
    while(k < r.length - 2 && r[k+1][0] < p) k++; const [v0, c0] = r[k], [v1, c1] = r[k+1], t = Math.max(0, Math.min(1, (p - v0)/((v1 - v0) || 1)));
    return c0.map((c, i) => c + (c1[i] - c)*t); }) : [];
  const jsonRenk = o => Object.values(o || {}).filter(x => x.pay >= 0.01).sort((a, b) => b.pay - a.pay).map(x => `rgb(${x.renk.join(",")})`);

  /* --- görünüm önbelleği: aynı katman/ay/seçenek ikinci kez hesaplanmaz (ay taraması anında) --- */
  const gorOnb = new Map();
  const gorAnahtar = (k, d) => `${k}|${d}|${ayar.bant}|${k === "sicaklik" ? ayar.sicMod : ""}|${k === "dolasim" ? dolZ() : ""}`;
  function gorAl(k, d){ const a = gorAnahtar(k, d); let g = gorOnb.get(a);
    if(!g){ g = gorunumKur(D, k, d, ayar.bant); gorOnb.set(a, g); if(gorOnb.size > 60) gorOnb.delete(gorOnb.keys().next().value); }
    return g; }

  /* --- dilimli iş kuyruğu: büyük görselleri GPU'ya hazırlamak ana iş parçacığını en çok ~10 ms
     tutar, sonra dokunmaya yol verir (setTimeout 0). Öncelikli iş başa eklenir. --- */
  const isler2 = []; let isZ = null;
  // parmak ekrandayken, harita kayarken ve hemen sonrasında önceliksiz hazırlık bekler
  let sonHareket = 0; const mesgul = () => { if(harekette()) sonHareket = performance.now(); return performance.now() - sonHareket < 300; };
  function isEkle(gen, on){ gen.on = !!on; on ? isler2.unshift(gen) : isler2.push(gen); if(!isZ) isZ = setTimeout(isDon, 0); }
  function isDon(){ isZ = null; if(document.body.classList.contains("gokte")){ isZ = setTimeout(isDon, 400); return; }   // gök açıkken bekler: takılma yapıyordu
    const t0 = performance.now(); if(t0 < sakin){ isZ = setTimeout(isDon, sakin - t0); return; }   // ayrıntı levhası kayarken bekler
    if(isler2.length && !isler2[0].on && mesgul()){ isZ = setTimeout(isDon, 150); return; }
    while(isler2.length && performance.now() - t0 < 10){ let r; try{ r = isler2[0].next(); }catch(e){ console.error(e); r = {done: true}; } if(r.done) isler2.shift(); }
    if(isler2.length) isZ = setTimeout(isDon, 0); }
  // Görseli 8 bitlik diziye çevirir: tur "kat" = renk -> sınıf indeksi + palet (saydam 0), "kar" = R kanalı.
  // Görselden GL dokusu yüklemek (renk profili kapalı) tarayıcıyı her seferinde görseli yeniden
  // çözmeye zorluyordu: geçiş başına ~250-300 ms (CPU x4, ölçüldü). Dizi bir kez çıkarılır, doku GPU'da kalır.
  const diziBoy = (im, tur) => { const w = im.naturalWidth, h = im.naturalHeight, f = tur === "doku" || tur === "yuk" ? 1 : Math.min(1, (G ? G.enBuyuk : 4096)/Math.max(w, h)); return [Math.floor(w*f), Math.floor(h*f)]; };
  // işçide hazırlar; ana işe yalnız dokunun GPU'ya yüklenmesi kalır (o da sırayla). İşçi yoksa ya da düşerse indeksle.
  function dizile(im, tur, bitti, on, ad){ const eski = () => { const g = indeksle(im, tur, bitti); g.ad = ad; isEkle(g, on); };
    if(!isci || !im.src) return eski(); const [w, h] = diziBoy(im, tur);
    const b = im.bit; im.bit = null;   // çözülmüş kopya varsa işçiye devredilir: ikinci kez çözülmez
    isci.ver(im.src, tur, on, w, h, b || im.blob).then(r => { const g = (function*(){ bitti(r.v, r.pal, r.w, r.h); })(); g.ad = ad; isEkle(g, on || katOn === ad); }, eski); }
  let katOn = null;
  function* indeksle(im, tur, bitti){
    const [w, h] = diziBoy(im, tur), cv = document.createElement("canvas"); cv.width = w; cv.height = h;
    const c = cv.getContext("2d", {willReadFrequently: true}); c.imageSmoothingEnabled = false; c.drawImage(im, 0, 0, w, h); yield;
    const out = new Uint8Array(w*h), pal = new Uint8Array(256*4), harita = new Map(); let n = 1;
    for(let y = 0; y < h; y += 48){ const hh = Math.min(48, h - y), d = c.getImageData(0, y, w, hh).data;
      if(tur === "kar" || tur === "yuk") for(let i = 0, o = y*w; i < d.length; i += 4, o++) out[o] = d[i];
      else if(tur === "doku") for(let i = 0, o = y*w; i < d.length; i += 4, o++) out[o] = Math.min(d[i+2], 127) | (d[i] >= 128 ? 128 : 0);
      else for(let i = 0, o = y*w; i < d.length; i += 4, o++){ if(d[i+3] < 128) continue;
        const a = (d[i] << 16) | (d[i+1] << 8) | d[i+2]; let k = harita.get(a);
        if(k === undefined){ k = n < 256 ? n++ : 255; harita.set(a, k); if(k < 255 || n === 256) pal.set([d[i], d[i+1], d[i+2], 255], k*4); }
        out[o] = k; }
      yield; }
    cv.width = cv.height = 0; bitti(out, pal, w, h); }
  // Yaşam katmanı dokusu: hazırsa boyu, değilse hazırlamayı (öncelikli) başlatır ve null
  const katBoy = {}, katIs = {}, katDizi = {};
  // Dokunuşta büyük görselden piksel okumak (ilk okuma ve tarayıcının çözüm önbelleğinden düşünce)
  // CPU x4'te ~600 ms sürüyordu: ince doku ve yükseklik açılışta dilim dilim diziye çıkarılır.
  let dokuKod = null, yukDizi = null, derDizi = null;
  function katHazir(ad, im, on = true){ if(katBoy[ad]) return katBoy[ad]; if(!G || !im) return null;
    if(!katIs[ad]){ katIs[ad] = true; if(on) katOn = ad; dizile(im, "kat", (v, pal, w, h) => {
      G.kur("tKat", v, w, h, "L", false, "kat:" + ad); G.kur("tKatPal", pal, 256, 1, "RGBA", false, "pal:" + ad);
      katBoy[ad] = [w, h]; katDizi[ad] = {v, pal, w, h}; katImza = null; ciz(); }, on, ad); }
    else if(on){ katOn = ad; if(isci) isci.one(im.src); const i = isler2.findIndex(g => g.ad === ad); if(i >= 0) isler2[i].on = true; if(i > 0) isler2.unshift(isler2.splice(i, 1)[0]); }
    return null; }

  /* --- ince alan dokuları (doku.py): kar ve (7 Aralık'tan beri) yağış; ay başına bir GPU dokusu, en çok dört;
     bir sonraki ay önceden hazırlanır (oynatma takılmasın). Bayt kodlaması hücre alanıyla aynı, renk tablosu
     değişmez. Hazır değilse hücre alanı görünür, gelince yenilenir. Yağışın dizisi balon değeri için saklanır. --- */
  const karAd = (d, tur = "kar") => d < 0 ? tur + "_yil" : tur + "_" + String(d + 1).padStart(2, "0");
  const karSira = [], karIs = {}, alanDizi = {};
  let alanBagli = null;
  function karHazirla(d, on, tur = "kar"){ if(!G || !D.doku || !D.doku[tur]) return;
    const ad = karAd(d, tur), anahtar = tur + ":" + ad; if(G.var(anahtar) || karIs[ad]) return;
    karIs[ad] = true;
    resimYukle(`data/${ad}.png`, false).then(im => dizile(im, "kar", (v, _, w, h) => {
      G.kur("tAlan", v, w, h, "L", true, anahtar); karIs[ad] = false; karSira.push(anahtar);
      if(tur === "yagis"){ alanDizi[ad] = {v, w, h}; const ks = Object.keys(alanDizi); if(ks.length > 4) delete alanDizi[ks[0]]; }
      while(karSira.length > 4){ const e = karSira.shift(); if(e === alanBagli) karSira.push(e); else G.sil(e); }
      if(alanBagli) G.bagla("tAlan", alanBagli);
      if(katman === tur && karAd(donem, tur) === ad) katmanSec(tur); }, on, ad)).catch(() => { karIs[ad] = false; }); }
  function karDoku(d, tur = "kar"){ if(!G || !D.doku || !D.doku[tur]) return null;
    const a = tur + ":" + karAd(d, tur); karHazirla(d, true, tur); if(d >= 0) karHazirla((d + 1) % 12, false, tur);
    return G.var(a) ? a : null; }
  // ince yağış (mm) noktada; doku yüklenmediyse null (balon hücre değerine düşer)
  function inceYagis(n, d){ const z = alanDizi[karAd(d, "yagis")]; if(!z || !n) return null;
    const x = Math.floor((n.lon - B[0])/(B[2] - B[0])*z.w), y = Math.floor((B[3] - n.lat)/(B[3] - B[1])*z.h);
    if(x < 0 || y < 0 || x >= z.w || y >= z.h) return null; const b = z.v[y*z.w + x];
    return b ? kodCoz(d < 0 ? D.pyil : D.Pk, b) : null; }

  /* --- katman ve ay --- */
  let sonAlanAnahtar = null;
  function katmanSec(k, d, gecis = 0){
    if(gecis) fotoAl(gecis);
    katman = k; if(d !== undefined) donem = d;
    if(!aylik(k)) donem = -1;
    if(k !== "iklim") izole = null;
    if(k !== "arazi" || ayar.araziMod !== "maden") madenIzole = null;
    if(katIz){ const m = izMod(); if(!m || m[0] !== katIz.mod) katIz = null; }
    if(k !== "iklim"){ gor = gorAl(k, donem);
      if(G){ const kd = k === "kar" || k === "yagis" ? karDoku(donem, k) : null, ak = kd || gorAnahtar(k, donem);
        if(ak !== sonAlanAnahtar){
          if(kd) G.bagla("tAlan", kd); else G.kur("tAlan", gor.a, W, H, "L", true);
          alanBagli = kd || "tAlan";
          G.kur("tLut", gor.lut, 256, 1, "RGB", true); sonAlanAnahtar = ak; } } }
    if(!G) yedekBoya();
    const c = simdiki(); ayar.sonKatman = c.t; ayarYaz();
    // Veri görselini katman açılınca getir: çağrı balonu beklemesin
    if(k === "arazi"){ veriGorsel({bitki: "bitki_veri", toprak: "toprak_veri", kaya: "kaya_veri", maden: "maden_veri", gorunum: "gorunum_veri", tarim: TR && tarimRes()[1], hayvan: "hayvan_veri", insan: IN && (insanOku() === "kisi" ? "insan_veri" : "insan_tarim_veri"), tehlike: TH && "tehlike_veri"}[ayar.araziMod]);
      if(ayar.araziMod === "tehlike" && TH) veriGorsel("tehlike_veri2");
      if(ulasimModu()){ ulYukle(); ulHesapla(); }
      katDoku(); }
    kadranYaz(); hudYaz(); zamanYaz();
    if(!katmanLevha.hidden) katmanLevhaYaz();
    if(sec !== null) secimYenile();
    ciz();
  }

  /* --- kadran: katmanlar tek satırda; ortadaki seçili. Dokunmak anında seçer; kaydırınca
     durduğu yerdeki katman açılır (kaydırma tarayıcının, kesintisiz). --- */
  const kadran = $("#kadran");
  const KSERIT = {iklim: kucukSerit(Object.values(GRUP_RENK)), sicaklik: cssRampa(RAMPA.sicaklik), yagis: cssRampa(RAMPA.yagis),
    kar: cssRampa(RAMPA.kar), dolasim: cssRampa(RAMPA.ruzgar), yukseklik: `linear-gradient(90deg,${ARAZI_DURAK.map(d => d[1]).join(",")})`,
    levha: kucukSerit(Object.values(LEVHA_RENK).slice(0, 6).map(c => `rgb(${c.join(",")})`)),
    bitki: BJ && kucukSerit(jsonRenk(BJ.biyomlar).slice(0, 8)), toprak: TPJ && kucukSerit(jsonRenk(TPJ.topraklar).slice(0, 8)),
    kaya: KYJ && kucukSerit(jsonRenk(kayaPaylar()).slice(0, 8)),
    tehlike: TH && kucukSerit(TH.birlesik.sira.map(k => `rgb(${TH.tehlikeler[k].renk.join(",")})`)),
    maden: MDJ && kucukSerit(Object.values(MDJ.aileler).slice(0, 8).map(a => `rgb(${a.renk.join(",")})`)),
    gorunum: GRJ && kucukSerit(jsonRenk(GRJ.turler).slice(0, 8)),
    tarim: TRJ && TRJ.rampa && `linear-gradient(90deg,${TRJ.rampa.map(([v, c]) => `rgb(${c.join(",")}) ${v}%`).join(",")})`,
    hayvan: HV ? kucukSerit(Object.values(HV.J.sayi).map(z => `rgb(${z.renk.join(",")})`)) : HYJ && kucukSerit(jsonRenk(HYJ.topluluklar).slice(0, 8)),
    insan: IN && kucukSerit(Object.values(INJ.siniflar).map(z => `rgb(${z.renk.join(",")})`)),
    ulasim: ULJ && kucukSerit(UL_SURE.map(c => `rgb(${c.join(",")})`))};
  kadran.innerHTML = KATMANLAR.map((c, i) => (i && KATMANLAR[i-1].g !== c.g ? `<span class="ayrac" aria-hidden="true"></span>` : "")
    + `<button role="tab" data-c="${i}" aria-selected="false" style="--serit:${KSERIT[c.am || c.k] || "#fff"}">${c.t}</button>`).join("");
  const kDugme = [...kadran.querySelectorAll("button[data-c]")];
  function kadranYaz(){ const s = simdiki();
    for(const b of kDugme) b.setAttribute("aria-selected", String(KATMANLAR[+b.dataset.c] === s)); }
  // Düğmeyle başlayan yumuşak kaydırma sürerken ortadaki öğe ara katmanlardan geçer: o arada
  // "durunca aç" çalışmasın (yavaş karede ara katmana dönüyordu, test yakaladı). Parmak değince biter.
  let otoHedef = null, otoSon = 0;
  function kadranOrtala(anim){ const b = kDugme.find(x => x.getAttribute("aria-selected") === "true"); if(!b) return;
    if(anim){ otoHedef = b; otoSon = performance.now() + 900; }
    kadran.scrollTo({left: b.offsetLeft + b.offsetWidth/2 - kadran.clientWidth/2, behavior: anim ? "smooth" : "instant"}); }
  function katmanAc(c){ if(c.am){ ayar.araziMod = c.am; } katmanSec(c.k, undefined, 280); }
  let elle = false;       // kadran parmakla ya da tekerlekle kaydırıldı mı (dur yalnız o zaman katman açar)
  kadran.addEventListener("click", e => { const b = e.target.closest("button[data-c]"); if(!b) return;
    elle = false;          // dokunuş seçimdir, kaydırma değil
    const c = KATMANLAR[+b.dataset.c]; if(c !== simdiki()) katmanAc(c); kadranOrtala(true); });
  { // kaydırma: ortadaki öğe canlı vurgulanır; durunca açılır
    let zz = 0, kare_ = 0;
    const ortadaki = () => { const m = kadran.scrollLeft + kadran.clientWidth/2;
      return kDugme.reduce((a, b) => Math.abs(b.offsetLeft + b.offsetWidth/2 - m) < Math.abs(a.offsetLeft + a.offsetWidth/2 - m) ? b : a); };
    const dur = () => { const b = ortadaki();
      // Yalnız elle (parmak, tekerlek) yapılan kaydırma katman açar. Kadranın kendi kaydırması (dokunulan katmana
      // ortalama, yön tuşları, ekran dönmesi) yarıda kalınca ortadakini açıp dokunuşu geri alıyordu: katmana dokunup
      // hemen başlığa basınca levha açılıyor, kayma bitmiyor, önceki katman geri geliyordu (5 Aralık; testte ara sıra)
      if(!elle){ otoHedef = null; return; }
      if(otoHedef){ if(b !== otoHedef && performance.now() < otoSon){ zz = setTimeout(dur, 120); return; } otoHedef = null; }
      elle = false;
      const c = KATMANLAR[+b.dataset.c]; if(c !== simdiki()) katmanAc(c); };
    for(const t of ["pointerdown", "touchstart", "wheel"]) kadran.addEventListener(t, () => { otoHedef = null; elle = true; }, {passive: true});
    kadran.addEventListener("scroll", () => {
      if(!kare_) kare_ = requestAnimationFrame(() => { kare_ = 0; const b = ortadaki(); for(const x of kDugme) x.classList.toggle("orta", x === b); });
      clearTimeout(zz); zz = setTimeout(dur, 110); }, {passive: true});
    if("onscrollend" in window) kadran.addEventListener("scrollend", () => { clearTimeout(zz); dur(); }); }

  /* --- başlık (HUD): katman adı, alt satır, küçük lejant şeridi --- */
  const SIC_AD = {ort: "", gunduz: "gündüz · ", gece: "gece · "};
  function hudYaz(){
    if(goc){ $("#hud-ad").textContent = goc.V.t.ad; $("#hud-alt").textContent = goc.V.zaman(goc.f); return; }
    const c = simdiki(), m = ayar.araziMod, ha = $("#hud-ad");
    if(ha.textContent !== c.ad){ ha.textContent = c.ad; const hk = $("#hud-katman"); hk.classList.remove("yeni"); void hk.offsetWidth; hk.classList.add("yeni"); }
    const ay = donem < 0 ? null : AYLAR[donem];
    $("#hud-alt").textContent = {
      iklim: izole ? `yalnız ${izole} · ${D.KNAME[izole] || ""}` : "Köppen-Geiger",
      sicaklik: (gunlukAl(D) ? SIC_AD[ayar.sicMod] || "" : "") + (ay || "yıllık ortalama"),
      yagis: ay || "yıllık toplam",
      kar: ay ? `${ay} ortasında yerdeki kar` : "kar örtülü ay sayısı",
      dolasim: (ayar.akim === "akinti" ? "akıntı" : dolZ() === "hiz" ? "rüzgâr hızı" : "rüzgâr · deniz sıcaklığı") + " · " + (ay || "yıllık"),
      arazi: m === "levha" ? ({levha: "sınırlar ve volkanlar", blok: "kabuk blokları", taban: "okyanus tabanı yaşı"})[levhaMod()] : m === "bitki" ? (bitkiYapi() ? "örtü yapısı · ağaç, çalı, ot" : "iklime göre doğal örtü") : m === "toprak" ? "WRB toprak türleri" : m === "gorunum" ? (gorunumTur() ? "görünüm türleri · her tür kendi renginde" : "yer şekli, kaya, bitki ve iklimin bileşimi") : m === "kaya" ? (kayaYuzey() ? "yüzey · gevşek örtüyle" : "ana kaya · iller")
        : m === "maden" ? (madenIzole && MDJ ? "yalnız " + MDJ.aileler[madenIzole].ad.toLocaleLowerCase("tr-TR") + " · " : "") + ({il: "maden illeri", yatak: "yataklar", damar: "damar tipi yataklar"})[madenMod()]
        : m === "ulasim" && ULJ && ulGor() === "koridor" ? "yaya · yıl boyu · en ucuz yolların geçtiği bantlar"
        : m === "ulasim" && ULJ ? ULJ.kurallar.arac_ad[ulArac()].replace(/ \(.*\)/, "").toLocaleLowerCase("tr-TR") + " · " + AYLAR[ulAy()].toLocaleLowerCase("tr-TR") + " · " + ({sure: ulNok.length ? `${ulNok.length} nokta` : "başlangıç için dokunun", gecis: "günlük yol", koridor: "yaya, yıl boyu"})[ulGor()]
        : m === "tehlike" && TH ? (thMod() === "birlesik" ? "en yüksek tehlike · renk türü, ton sınıfı" : TH.tehlikeler[thMod()].ad.toLocaleLowerCase("tr-TR") + (thMod() === "yatak" ? " · nehir boyunca" : " · çok düşükten çok yükseğe"))
        : m === "tarim" ? trSis() ? "16-17. yüzyıl tarım sistemleri" : (trEkin() ? "en uygun ekin · " : "verimlilik · ") + (ayar.tarimSu === "yagmur" && resimler.tarimYagmur ? "yalnız yağmur" : "nehirle sulamalı")
        : m === "hayvan" ? (hayvanSayi() ? "bugün aynı yerde kaç tür yaşıyor" : "topluluklar") : m === "insan" ? ({kisi: "tarımdan önce 100 km²'de kaç kişi yaşıyordu", halk: "on iki halkın yurdu", tarim: "tarım kaç yıl önce başladı", orman: "2.000 yıl önce ormanın açılan payı"})[insanOku()] : "metre"}[katman];
    { const iz = katIzAktif(); if(iz) $("#hud-alt").textContent = "yalnız " + (iz.t.kisa || iz.t.ad).replace(/ \(.*\)/, "").toLocaleLowerCase("tr-TR") + " · " + $("#hud-alt").textContent; }
    // küçük lejant: sürekli ölçekte şerit ve iki uç, sınıflıda en geniş sınıfların payı kadar dilimler
    const sr = $("#hud-olcek i"), sol = $("#hud-olcek .sol"), sag = $("#hud-olcek .sag");
    let serit = "", u0 = "", u1 = "";
    const dilim = liste => { let x = 0; return `linear-gradient(90deg,${liste.map(([r, p]) => { const a = x; x += p; return `${r} ${(a*100).toFixed(1)}% ${(x*100).toFixed(1)}%`; }).join(",")})`; };
    const pay = o => { const l = Object.values(o).filter(v => v.pay > 0).sort((a, b) => b.pay - a.pay), t = l.reduce((s, v) => s + v.pay, 0);
      return [dilim(l.map(v => [`rgb(${v.renk.join(",")})`, v.pay/t])), l[0]]; };
    if(katman === "iklim"){ const g = Object.keys(GRUP).filter(k => grupPay[k]); serit = dilim(g.map(k => [GRUP_RENK[k], grupPay[k]]));
      u0 = `${Object.keys(paylar).length} sınıf`; u1 = "kara alanı"; }
    else if(katman === "arazi" && m === "levha"){ serit = KSERIT.levha; u0 = `${Object.keys(D.tk.levhalar).length} levha`; }
    else if(katman === "arazi" && m === "bitki" && BJ){ const [s, b] = pay(bitkiSinif()); serit = s; u0 = b.ad.replace(/ \(.*\)/, ""); u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "kaya" && KYJ){ const [s, b] = pay(kayaPaylar()); serit = s; u0 = b.ad; u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "maden" && MDJ){ const l = madenListe(), t = l.reduce((x, v) => x + v[2], 0);
      if(l.length){ serit = dilim(l.map(([, a, v]) => [`rgb(${a.renk.join(",")})`, v/t])); u0 = l[0][1].ad;
        u1 = madenMod() === "il" ? "%" + virgul((l[0][2]*100).toFixed(1)) : `${l[0][2]} ${madenMod() === "yatak" ? "yatak" : "damar"}`; } }
    else if(katman === "arazi" && m === "ulasim" && ULJ){ const g = ulGor();
      if(g === "koridor"){ serit = "linear-gradient(90deg,#280b54,#9f2a63,#f57d15,#fcffa4)"; u0 = "seyrek"; u1 = "yoğun"; }
      else if(g === "gecis"){ serit = kucukSerit(UL_HIZ.map(c => `rgb(${c.join(",")})`)); u0 = "yavaş"; u1 = "hızlı"; }
      else { serit = ulArac() === "su" ? "linear-gradient(90deg,#f6f1e7 0 34%,#3f8cff 34% 67%,#5ad1ff 67%)" : "#f6f1e7"; u0 = "rota: kara"; u1 = ulArac() === "su" ? "nehir, deniz" : ""; } }
    else if(katman === "arazi" && m === "tehlike" && TH && thMod() === "birlesik"){
      const l = TH.birlesik.sira.map(k => [k, TH.birlesik.pay[k]]).filter(v => v[1] > 0).sort((a, b) => b[1] - a[1]);
      const t = l.reduce((x, v) => x + v[1], 0) + TH.birlesik.yok;
      serit = dilim([...l.map(([k, v]) => [`rgb(${TH.tehlikeler[k].renk.join(",")})`, v/t]), [`rgb(${TH.bos.join(",")})`, TH.birlesik.yok/t]]);
      u0 = TH.tehlikeler[l[0][0]].kisa; u1 = yuzde(l[0][1]); }
    else if(katman === "arazi" && m === "tehlike" && TH){ const t = TH.tehlikeler[thMod()];
      serit = kucukSerit(t.tonlar.slice(1).map(c => `rgb(${c.join(",")})`)); u0 = "çok düşük"; u1 = "çok yüksek";
      if(thMod() === "yatak"){ serit = kucukSerit(t.tonlar.map(c => `rgb(${c.join(",")})`)); u0 = "kararlı"; } }
    else if(katman === "arazi" && m === "gorunum" && GRJ){ const [s, b] = pay(gorunumTur() ? GRJ.turler : GRJ.dogal || GRJ.turler); serit = s; u0 = b.ad; u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "toprak" && TPJ){ const [s, b] = pay(TPJ.topraklar); serit = s; u0 = b.ad; u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "hayvan" && HYJ && !hayvanSayi()){ const [s, b] = pay(HYJ.topluluklar); serit = s; u0 = b.kisa || b.ad; u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "hayvan" && HYJ){ serit = kucukSerit(Object.values(HV.J.sayi).map(z => `rgb(${z.renk.join(",")})`)); u0 = "hiç"; u1 = "14+"; }
    else if(insanMod() && insanOku() !== "kisi"){ const g = insanOku(); serit = kucukSerit(Object.values(insanSinif()).slice(g === "halk" ? 0 : g === "tarim" ? 2 : 1).map(z => `rgb(${z.renk.join(",")})`)); [u0, u1] = {halk: ["1", "12"], tarim: ["8.600", "2.000 yıl"], orman: ["%0", "%15"]}[g]; }
    else if(insanMod()){ serit = KSERIT.insan; u0 = "yok"; u1 = "15+ kişi"; }
    else if(katman === "arazi" && m === "tarim" && TRJ && trSis()){ const [s, b] = pay(TRJ.sistemler); serit = s; u0 = b.ad; u1 = "%" + Math.round(b.pay*100); }
    else if(katman === "arazi" && m === "tarim" && TRJ && trEkin()){ const yag = ayar.tarimSu === "yagmur" && resimler.tarimYagmur, pk = yag ? "pay_yagmur" : "pay";
      const l = TRJ.ekinler.filter(e => e[pk] > 0).sort((a, b) => b[pk] - a[pk]), t = l.reduce((s, e) => s + e[pk], 0);
      serit = dilim(l.map(e => [`rgb(${e.renk.join(",")})`, e[pk]/t])); u0 = l[0] ? l[0].ad : ""; u1 = l[0] ? "%" + Math.round(l[0][pk]*100) : ""; }
    else if(katman === "arazi" && m === "tarim" && TRJ){ serit = KSERIT.tarim; u0 = "0"; u1 = "100 puan"; }
    else if(gor && gor.olcek){ const o = gor.olcek; serit = o.serit; u0 = o.etiket[0].t; u1 = `${o.etiket[o.etiket.length-1].t} ${o.birim}`; }
    sr.style.background = serit; sol.textContent = u0; sag.textContent = u1;
  }

  /* --- ay cetveli: aylık katmanlarda. Parmak cetvelde gezinince ay anında değişir; oynat
     düğmesi ayları sırayla döndürür (görünümler önbellekte, kar dokusu bir ay önceden). --- */
  const cetvel = $("#cetvel"), oynat = $("#oynat"), zaman = $("#zaman");
  cetvel.innerHTML = `<button data-d="-1">Yıl</button>` + AY_HARF.map((h, m) => `<button data-d="${m}" aria-label="${AYLAR[m]}">${h}</button>`).join("");
  const cDugme = [...cetvel.children];
  const imlec = document.createElement("i"); imlec.className = "imlec"; cetvel.prepend(imlec);
  // ulaşımda cetvel ulaşımın ayını gösterir ve seçer ("Yıl" yok; doğal koridor yıl boyu, cetvelsiz)
  const ulCetvel = () => ulasimModu() && ulGor() !== "koridor";
  function zamanYaz(){ const u = ulCetvel(), a = aylik(katman) || u, d0 = u ? ulAy() : donem;
    cetvel.classList.toggle("ul", u);
    if(zaman.hidden === a){ zaman.hidden = !a; yerOlc(); }
    for(const b of cDugme) b.setAttribute("aria-checked", String(+b.dataset.d === d0));
    if(a){ const b = cDugme.find(x => +x.dataset.d === d0); if(b) imlec.style.transform = `translateX(${b.offsetLeft}px) scaleX(${b.offsetWidth/100})`; }
    if(ULJ) ulKartYaz(); }
  let cetTut = null;
  const cetSec = e => { const b = document.elementFromPoint(e.clientX, Math.min(Math.max(e.clientY, cetvel.getBoundingClientRect().top + 4), cetvel.getBoundingClientRect().bottom - 4));
    if(!b || b.parentNode !== cetvel || !b.dataset.d) return;
    if(ulCetvel()){ const m = +b.dataset.d; if(m >= 0 && m !== ulAy()){ ayar.ulasimAy = m; ayarYaz(); katmanSec("arazi"); } return; }
    if(+b.dataset.d !== donem) katmanSec(katman, +b.dataset.d, e.type === "pointerdown" ? 160 : 0); };
  cetvel.addEventListener("pointerdown", e => { oynatDur(); cetTut = e.pointerId; try{ cetvel.setPointerCapture(e.pointerId); }catch(_){} cetSec(e); });
  cetvel.addEventListener("pointermove", e => { if(cetTut === e.pointerId) cetSec(e); });
  for(const t of ["pointerup", "pointercancel"]) cetvel.addEventListener(t, () => { cetTut = null; });
  let oynatZ = null;
  function oynatDur(){ clearInterval(oynatZ); oynatZ = null; oynat.setAttribute("aria-pressed", "false"); }
  oynat.addEventListener("click", () => { if(oynatZ) return oynatDur();
    oynat.setAttribute("aria-pressed", "true");
    const ileri = () => { if(ulCetvel()){ ayar.ulasimAy = (ulAy() + 1) % 12; ayarYaz(); return katmanSec("arazi"); }
      if(!aylik(katman)) return oynatDur(); katmanSec(katman, donem < 0 ? 0 : (donem + 1) % 12, 700); };
    ileri(); oynatZ = setInterval(ileri, 1000); });

  /* --- tam lejant ve katman seçenekleri: başlığa dokununca alttan açılan levha --- */
  const paylar = (()=>{ const c={}; let t=0;
    for(let i=0;i<N;i++){ if(!D.land[i]) continue; const w=D.agirlik[(i/W)|0], k=D.KCODE[String(D.kop[i])];
      t+=w; if(k) c[k]=(c[k]||0)+w; }
    for(const k in c) c[k]/=t; return c; })();
  const grupPay = {}; for(const k in paylar) grupPay[k[0]] = (grupPay[k[0]]||0) + paylar[k];
  /* Lejant (10 Aralık, KATMAN_TASARIMI 7. aşama; Patterson ve Kelso 2004: kutular çerçevesiz ve haritadaki renge yakın,
     sınıflar aileleriyle): aynı ailedeki sınıflar bir başlık altında, ailenin toplam payıyla; tek üyeli aile başlıksız.
     Aileler yalnız sunuş (sınıf kodlarının grubu); renkler üreticilerden. */
  const LEJ_AILE = {
    bitki: [["Tropik orman", [1, 2]], ["Savan ve kuru orman", [3, 16]], ["Ilıman orman", [4, 5, 6]], ["Kuzey ormanı", [7, 8]],
      ["Maki ve çalılık", [9, 10, 17]], ["Bozkır", [11]], ["Tundra", [12]], ["Çöl", [13, 14]], ["Buz", [15]]],
    toprak: [["Yıkanmış tropik topraklar", [1, 2, 3]], ["Ilıman orman toprakları", [4, 5, 19]], ["Kara topraklar", [7, 8, 16]],
      ["Kurak topraklar", [10, 13, 17]], ["Kuzey ve donmuş topraklar", [6, 9, 15]], ["Sığ ve taşlı topraklar", [11, 18]],
      ["Islak ve organik topraklar", [14, 20, 21]], ["Volkanik toprak", [12]]],
    kaya: [["Kristalin kayalar", [1, 2, 3, 4]], ["Kireçtaşı ve mermer", [6, 7]], ["Tortul kayalar", [5, 8, 9, 10]],
      ["Volkanik ve bazik kayalar", [11, 12, 13, 14, 15]], ["Gevşek çökel", [16, "t1", "t2", "t3", "t4", "t5", "t6", "t7"]]],
    hayvan: [["Orman toplulukları", [1, 3, 6]], ["Açık alan toplulukları", [2, 4, 5]], ["Kurak, soğuk ve dağ", [7, 8, 9]], ["Su ve buz", [10, 11]]],
    tarim: [["Tarla tarımı", [1, 2, 3, 4, 5, 6]], ["Sürü ve av", [7, 8]], ["Tarım yok", [9]]]};
  const yuzde = p => p >= 0.0095 ? "%" + Math.round(p*100) : "%" + virgul((p*100).toFixed(1));
  function lejantAile(o, aileler, esik = 0.003){
    const sat = (k, t, ic) => `<span class="lj-s${ic ? " ic" : ""}"${izOz(k)}><i style="background:rgb(${t.renk.join(",")})"></i>${t.kisa || t.ad} <b>${yuzde(t.pay)}</b></span>`;
    const kul = new Set(); let h = "";
    for(const [ad, uy] of aileler){
      const l = uy.map(k => [String(k), o[k]]).filter(([, t]) => t && t.pay >= esik).sort((a, b) => b[1].pay - a[1].pay);
      l.forEach(([k]) => kul.add(k)); if(!l.length) continue;
      if(l.length === 1) { h += `<div class="lj-a">${sat(l[0][0], l[0][1])}</div>`; continue; }
      const top = l.reduce((x, [, t]) => x + t.pay, 0);
      h += `<div class="lj-a"><div class="lj-b"><i style="background:linear-gradient(90deg,${l.map(([, t]) => `rgb(${t.renk.join(",")})`).join(",")})"></i>${ad} <b>${yuzde(top)}</b></div>`
        + l.map(([k, t]) => sat(k, t, true)).join("") + `</div>`; }
    const kalan = Object.entries(o).filter(([k, t]) => !kul.has(k) && t && t.renk && t.pay >= esik).sort((a, b) => b[1].pay - a[1].pay);
    h += kalan.map(([k, t]) => `<div class="lj-a">${sat(k, t)}</div>`).join("");
    return `<div class="lj">${h}</div>`; }
  /* --- tektonik geçmiş (Levhalar lejantı): zaman çubuğu (18 Aralık; sahibi: "Zaman çubuğu için gecmis/gecmis.geojson (91 yaş)").
     Veri data/tektonik_gecmis.json (tektonik/uygulama.py), ilk açılışta yüklenir. Bütün küreyi değil geri kurgunun kapladığı
     çerçeveyi (boylam -112..70, enlem -78..72) eşdikdörtgen çizer; bloklar renkleriyle, sırtlar sarı, hendekler turuncu,
     okyanus adları yazı. Kaydırıcı yaşlar arasında adım adım gider (aralar boş: 0-400 MYÖ 5-10 My, sonra seyrek). */
  const TG_CER = [-112, -78, 70, 72];
  let TG = null, tgYuk = null, tgI = null, tgZaman = null;
  function tgYukle(){
    if(!tgYuk) tgYuk = fetch("data/tektonik_gecmis.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).then(j => {
      if(!j) return; const coz = k => { const a = new Float32Array(k.length); let x = 0, y = 0;
        for(let i=0;i<k.length;i+=2){ x += k[i]; y += k[i+1]; a[i] = x/10; a[i+1] = y/10; } return a; };
      TG = {...j, kare: j.kare.map(f => ({b: f.b.map(([id, h]) => [id, h.map(coz)]), o: f.o, s: f.s.map(coz), h: f.h.map(coz)}))};
      if(tgI === null) tgI = TG.yaslar.length - 1;
      tgGuncelle(); }).catch(() => null);
    return tgYuk; }
  function tgHtml(){
    return `<div class="tk-gecmis"><h4>Geçmiş</h4><div class="tg-ust"><b id="tg-yas">…</b><span id="tg-donem"></span>`
      + `<button class="canli" id="tg-oynat" aria-pressed="${!!tgZaman}">${tgZaman ? "Durdur" : "Oynat"}</button></div>`
      + `<canvas id="tg-cv" aria-label="Kıtanın geçmişteki konumu"></canvas>`
      + `<input type="range" id="tg-kay" min="0" max="${TG ? TG.yaslar.length-1 : 90}" step="1" value="${tgI ?? 90}" aria-label="Yaş, milyon yıl önce">`
      + `<div class="tg-uc"><span>3400 MYÖ</span><span>bugün</span></div><div id="tg-metin"></div></div>`; }
  function tgBagla(){ tgYukle(); tgGuncelle(); }
  function tgDonem(y){ return TG.donemler.find(d => y <= d.a[0] && y >= d.a[1]) || null; }
  function tgGuncelle(){
    const cv = $("#tg-cv"); if(!cv) return;
    if(!TG){ $("#tg-yas").textContent = "yükleniyor"; return; }
    const kay = $("#tg-kay"); kay.max = TG.yaslar.length - 1; kay.value = tgI;
    const ki = TG.yaslar.length - 1 - tgI, y = TG.yaslar[ki], d = tgDonem(y);      // kaydırıcı solda en yaşlı, sağda bugün
    $("#tg-yas").textContent = y ? `${bin(y)} MYÖ` : "Bugün";
    $("#tg-donem").textContent = d ? d.ad : "";
    const olay = d ? d.olay.filter(o => o[0] === y) : [];
    $("#tg-metin").innerHTML = (olay.length ? olay.map(o => `<p><b>${o[1]}</b>. ${o[2]}</p>`).join("") : "")
      + (d ? `<details><summary>${d.ad} (${bin(d.a[0])}-${virgul(d.a[1])} MYÖ)</summary><p>${d.ozet}</p></details>` : "")
      + (y > 400 ? `<p class="soluk">400 MYÖ'den eski konumlar şematik.</p>` : "");
    tgCiz(cv, TG.kare[ki]); }
  function tgCiz(cv, f){
    const r = cv.getBoundingClientRect(), w = Math.round(r.width*dpr), h = Math.round(r.width*(TG_CER[3]-TG_CER[1])/(TG_CER[2]-TG_CER[0])*dpr);
    if(!w) return;
    if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; cv.style.height = (h/dpr) + "px"; }
    const c = cv.getContext("2d"), kx = w/(TG_CER[2]-TG_CER[0]), ky = h/(TG_CER[3]-TG_CER[1]);
    c.setTransform(1,0,0,1,0,0); c.fillStyle = "#14283a"; c.fillRect(0, 0, w, h);
    c.strokeStyle = "rgba(255,255,255,.07)"; c.lineWidth = 1;
    for(let la=-60; la<=60; la+=30){ const Y = (TG_CER[3]-la)*ky; c.beginPath(); c.moveTo(0, Y); c.lineTo(w, Y); c.stroke(); }
    for(let lo=-90; lo<=60; lo+=30){ const X = (lo-TG_CER[0])*kx; c.beginPath(); c.moveTo(X, 0); c.lineTo(X, h); c.stroke(); }
    c.setTransform(kx, 0, 0, -ky, -TG_CER[0]*kx, TG_CER[3]*ky);
    const yol = a => { const p = new Path2D(); p.moveTo(a[0], a[1]); for(let i=2;i<a.length;i+=2) p.lineTo(a[i], a[i+1]); return p; };
    for(const [id, halkalar] of f.b){ const b = TK.bloklar[id], p = new Path2D();
      for(const a of halkalar){ p.moveTo(a[0], a[1]); for(let i=2;i<a.length;i+=2) p.lineTo(a[i], a[i+1]); p.closePath(); }
      c.fillStyle = b ? `rgb(${b.renk.join(",")})` : "#9a8f7c"; c.fill(p, "evenodd");
      c.strokeStyle = "rgba(10,14,18,.55)"; c.lineWidth = 0.7/kx; c.stroke(p); }
    c.lineCap = "round"; c.lineJoin = "round";
    for(const [liste, renk] of [[f.s, "#f2d04e"], [f.h, "#f08a3c"]]){ c.strokeStyle = renk; c.lineWidth = 1.8/kx; for(const a of liste) c.stroke(yol(a)); }
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.font = "600 10px system-ui, sans-serif"; c.textAlign = "center"; c.textBaseline = "middle";
    for(const [ad, lo, la] of f.o){ const X = (lo-TG_CER[0])*kx/dpr, Y = (TG_CER[3]-la)*ky/dpr;
      c.lineWidth = 3; c.strokeStyle = "rgba(10,14,18,.8)"; c.strokeText(ad, X, Y); c.fillStyle = "#dfe8ef"; c.fillText(ad, X, Y); } }
  function tgOynat(){
    if(tgZaman){ clearInterval(tgZaman); tgZaman = null; }
    else { if(!TG) return; if(tgI >= TG.yaslar.length - 1) tgI = 0;
      tgZaman = setInterval(() => { if(!TG || !$("#tg-cv")){ clearInterval(tgZaman); tgZaman = null; return; }
        tgI = Math.min(TG.yaslar.length - 1, tgI + 1); tgGuncelle();
        if(tgI >= TG.yaslar.length - 1){ clearInterval(tgZaman); tgZaman = null; const b = $("#tg-oynat"); if(b){ b.textContent = "Oynat"; b.setAttribute("aria-pressed", "false"); } } }, 650); }
    const b = $("#tg-oynat"); if(b){ b.textContent = tgZaman ? "Durdur" : "Oynat"; b.setAttribute("aria-pressed", String(!!tgZaman)); } }
  $("#aciklama").addEventListener("input", e => { if(e.target.id !== "tg-kay" || !TG) return;
    tgI = +e.target.value; if(tgZaman){ clearInterval(tgZaman); tgZaman = null; const b = $("#tg-oynat"); if(b){ b.textContent = "Oynat"; b.setAttribute("aria-pressed", "false"); } } tgGuncelle(); });
  $("#aciklama").addEventListener("click", e => { if(e.target.closest("#tg-oynat")) tgOynat(); });

  function aciklamaYaz(){ aciklamaYaz0();
    const iz = katIzAktif(), el = $("#aciklama"), ilk = iz && el.querySelector(".lj, .bk-not");
    if(ilk) ilk.insertAdjacentHTML("beforebegin", `<div class="izole"><span><b>${(iz.t.kisa || iz.t.ad).replace(/ \(.*\)/, "")}</b>`
      + ((v => v != null ? ` · ${yuzde(v)}` : "")(iz.mod === "tarim|e|yagmur" && iz.t.pay_yagmur != null ? iz.t.pay_yagmur : iz.t.pay)) + `</span><button data-katsinif="">Hepsi</button></div>`); }
  function aciklamaYaz0(){
    const el = $("#aciklama");
    if(katman==="iklim"){
      if(izole){ el.innerHTML = `<div class="izole"><span><b>${izole}</b> · ${D.KNAME[izole]||""} · %${virgul((paylar[izole]*100).toFixed(1))}</span><button id="izole-kaldir">Hepsi</button></div>`;
        $("#izole-kaldir").onclick = () => { izole=null; listeYaz(); aciklamaYaz(); hudYaz(); if(!G) yedekBoya(); ciz(); }; return; }
      const g = Object.keys(GRUP).filter(g=>grupPay[g]);
      el.innerHTML = `<div class="gruplar"><span class="cubuk">${g.map(k=>`<i style="width:${grupPay[k]*100}%;background:${GRUP_RENK[k]}"></i>`).join("")}</span></div>`
        + `<div class="gruplar-etiket">${g.map(k=>`<span>${GRUP[k]} <b>%${Math.round(grupPay[k]*100)}</b></span>`).join("")}</div>`
        + `<p class="not">Bir sınıfa dokununca haritada yalnız o kalır.</p>`;
      return;
    }
    const o = gor.olcek;
    const dolAk = ayar.akim === "akinti";
    if(katman === "dolasim" && dolAk) akintiGerekirseYukle();
    const dolNot = katman==="dolasim" ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Gösterim">`
      + `<button role="radio" data-akim="ruzgar" aria-checked="${!dolAk}">Rüzgâr</button>`
      + `<button role="radio" data-akim="akinti" aria-checked="${dolAk}">Akıntı</button></div></div>`
      + (dolAk ? "" : `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Zemin">`
        + `<button role="radio" data-zemin="sst" aria-checked="${ayar.dolZemin!=="hiz"}">Deniz sıcaklığı</button>`
        + `<button role="radio" data-zemin="hiz" aria-checked="${ayar.dolZemin==="hiz"}">Rüzgâr hızı</button></div>`
        + `<button class="canli" id="parcacik-ac" aria-pressed="${ayar.parcacik}">Hareketli</button></div>`)
      + (dolAk && !(D.dol && D.dol.au) ? `<p class="not">${akHata || !(D.R.dolasim && D.R.dolasim.akinti_ust) ? "Akıntı verisi yüklenemedi (data/akinti.png). Bağlantıyı denetleyip sayfayı yenile." : "Akıntı verisi yükleniyor…"}</p>` : "")
      + `<div class="dol-not">${dolAk ? `<span><i class="ok-akinti"></i>yüzey akıntısı</span>` : `<span><i class="ok-ruzgar"></i>rüzgâr</span>`}</div>` : "";
    // sicaklik: ortalama / gunduz / gece (gunlukHazirla); tepe ve dip yalniz kartta (2 Aralik)
    const sicNot = katman==="sicaklik" && gunlukAl(D) ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Sıcaklık türü">`
      + [["ort","Ortalama"],["gunduz","Gündüz"],["gece","Gece"]].map(([k,t]) =>
        `<button role="radio" data-sicmod="${k}" aria-checked="${ayar.sicMod===k}">${t}</button>`).join("") + `</div></div>` : "";
    const araziSec = "";      // arazi görünümleri artık bölüm çiplerinde (#cipler)
    if(katman==="arazi" && BI && ayar.araziMod==="bitki"){
      const yp = bitkiYapi();
      const sec = resimler.bitkiYapi && BJ.yapilar ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Bitki haritası">`
        + [["biyom","Biyom"],["yapi","Örtü yapısı"]].map(([k, t]) => `<button role="radio" data-bitkimod="${k}" aria-checked="${yp ? k==="yapi" : k==="biyom"}">${t}</button>`).join("") + `</div></div>` : "";
      if(!yp){ el.innerHTML = araziSec + sec + lejantAile(BJ.biyomlar, LEJ_AILE.bitki); return; }
      const liste = Object.entries(bitkiSinif()).filter(([, b]) => b.pay >= 0.005).sort((a, b) => b[1].pay - a[1].pay);
      el.innerHTML = araziSec + sec + `<div class="bk-not">` + liste.map(([k, b]) =>
        `<span${izOz(k)}><i style="background:rgb(${b.renk.join(",")})"></i>${b.ad.replace(/ \(.*\)/, "")} <b>%${Math.round(b.pay*100)}</b></span>`).join("") + `</div>`
        + (yp ? `<p class="soluk" style="margin:6px 0 0;font-size:12px">Örtü yapısı: biyomun ağaç, çalı ve ot dengesi; eşikler gerçek Dünya'da ayarlı (Ramankutty ve Foley 1999).</p>` : "");
      return; }
    if(katman==="arazi" && TR && ayar.araziMod==="tarim"){
      const yag = ayar.tarimSu === "yagmur" && resimler.tarimYagmur, pk = yag ? "pay_yagmur" : "pay";
      const sec_ = trSis() ? "sistem" : trEkin() ? "ekin" : "puan";
      const suSec = (TR_EK ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Harita">`
        + [...(TR_SI ? [["sistem","Tarım sistemi"]] : []), ["ekin","En uygun ekin"],["puan","Verimlilik"]].map(([k, t]) =>
          `<button role="radio" data-tarimmod="${k}" aria-checked="${k===sec_}">${t}</button>`).join("") + `</div></div>` : "")
        + (resimler.tarimYagmur && !trSis() ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Su">`
        + [["sulamali","Nehirle sulamalı"],["yagmur","Yalnız yağmur"]].map(([k, t]) =>
          `<button role="radio" data-tarimsu="${k}" aria-checked="${yag ? k==="yagmur" : k==="sulamali"}">${t}</button>`).join("") + `</div></div>` : "");
      if(trSis()){
        el.innerHTML = araziSec + suSec + lejantAile(TRJ.sistemler, LEJ_AILE.tarim) + `<p class="soluk" style="margin:6px 0 0;font-size:12px">Ekin modelinin ilk üç ekininden, verimlilikten ve sulamadan; ekilmeyen yerler bitki örtüsünden. Dokununca kartta en uygun ekinler.</p>`;
        return; }
      if(trEkin()){
        const liste = TRJ.ekinler.filter(e => e[pk] >= 0.003).sort((a, b) => b[pk] - a[pk]);
        el.innerHTML = araziSec + suSec + `<div class="bk-not" style="grid-auto-flow:row;grid-template-rows:none;grid-template-columns:repeat(3,minmax(0,1fr));overflow:hidden">`
          + liste.map(e => `<span${izOz(TRJ.ekinler.indexOf(e))}><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${Math.round(e[pk]*100)}</b></span>`).join("") + `</div>`;
        return; }
      // sürekli puan (2 Aralık, 5. aşama): rampa şeridi, sınıf eşikleri üstünde, payları altında
      if(TRJ.rampa){
        const ser = `linear-gradient(to right, ${TRJ.rampa.map(([v, c]) => `rgb(${c.join(",")}) ${v}%`).join(", ")})`;
        const es = Object.values(TRJ.siniflar).filter(c => c.alt != null);
        el.innerHTML = araziSec + suSec + `<div class="olcek"><div class="serit" style="background:${ser}"></div><div class="etiketler">`
          + es.map(c => `<span style="left:${c.alt}%">${c.alt}</span>`).join("") + `<span style="left:100%">100 <span class="birim">puan</span></span></div></div>`
          + `<div class="tr-pay">` + es.filter(c => c[pk] >= 0.005).map(c => `<span>${c.ad} <b>%${Math.round(c[pk]*100)}</b></span>`).join("") + `</div>`;
        etiketCakismasi(); return; }
      el.innerHTML = araziSec + suSec + `<div class="bk-not">` + Object.entries(TRJ.siniflar).filter(([, c]) => c[pk] >= 0.005).map(([, c]) =>
        `<span><i style="background:rgb(${c.renk.join(",")})"></i>${c.ad} <b>%${Math.round(c[pk]*100)}</b></span>`).join("") + `</div>`;
      return; }
    if(katman==="arazi" && HY && ayar.araziMod==="hayvan"){
      const zen = hayvanSayi(), sec = HV ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Hayvan okuması">`
        + [["sayi","Kaç tür"],["topluluk","Topluluklar"]].map(([k, t]) =>
          `<button role="radio" data-hayvanoku="${k}" aria-checked="${zen === (k === "sayi")}">${t}</button>`).join("") + `</div></div>` : "", hep = HV ? `<button class="hv-dm ince" data-hvdizin>Bütün hayvanlar</button>` : "";
      el.innerHTML = araziSec + sec + (!zen ? lejantAile(HYJ.topluluklar, LEJ_AILE.hayvan) : `<div class="bk-not">` + Object.entries(HV.J.sayi).map(([k, c]) =>
        `<span${izOz(k)}><i style="background:rgb(${c.renk.join(",")})"></i>${c.ad} <b>${yuzde(c.pay)}</b></span>`).join("") + `</div>`) + (HV ? HV.eskiNot() : "") + hep;
      return; }
    if(insanMod()){ const g = insanOku(), sec = IN.T ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="İnsan okuması">` + INSAN_GOR.map(([k, t]) => `<button role="radio" data-insanoku="${k}" aria-checked="${g === k}">${t}</button>`).join("") + `</div></div>` : "";
      el.innerHTML = araziSec + sec + `<div class="bk-not">` + Object.entries(insanSinif()).map(([k, c]) => `<span${izOz(k)}><i style="background:rgb(${c.renk.join(",")})"></i>${c.ad} <b>${yuzde(c.pay)}</b></span>`).join("")
        + `</div><p class="hv-not">${{kisi: "Tarımdan önce 100 km²'ye düşen kişi", halk: "Renk en yakın halk merkezini gösterir; aralarında keskin sınır yok", tarim: "Kaç yıl önce tarla ya da sürüyle geçinmeye başlandı", orman: "2.000 yıl önce tarla ve otlağa açılan orman"}[g]}; yüzdeler karanın payı.</p>` + (g === "kisi" ? IN.eskiNot() : IN.eskiT()) + `<button class="hv-dm ince" data-hv="insan">İnsan sayfası</button>` + (IN.T ? `<button class="hv-dm ince" data-hv="ilktarim">İlk tarım sayfası</button>` : ""); return; }
    if(katman==="arazi" && ULJ && ayar.araziMod==="ulasim"){
      const K = ULJ.kurallar, g = ulGor(), ar = ulArac(), ay = ulAy();
      const grp = (ad, l, ozn) => `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="${ad}">` + l.map(([k, t, on]) => `<button role="radio" ${ozn}="${k}" aria-checked="${on}">${t}</button>`).join("") + `</div></div>`;
      const sec = grp("Ulaşım görünümü", UL_GOR.map(([k, t]) => [k, t, k === g]), "data-ulgor")
;
      const sat = (renk, ad) => `<span class="lj-s"><i style="background:${renk}"></i>${ad}</span>`;
      let ic = "", not = "";
      if(g === "sure"){
        ic = sat("#f6f1e7", "Yol: kara") + (ar === "su" ? sat("#3f8cff", "Yol: nehir") + sat("#5ad1ff", "Yol: deniz, göl") + sat("repeating-linear-gradient(90deg,#cdd2d6 0 2px,#4e483e 2px 6px)", "Nehir bu ay kapalı") : "");
        const T = ulToplam(), yer = n => `${virgul(Math.abs(n.lat).toFixed(2))}°${n.lat >= 0 ? "K" : "G"} ${virgul(Math.abs(n.lon).toFixed(2))}°${n.lon >= 0 ? "D" : "B"}`;
        not = (ulNok.length ? (ulNok.length === 1 ? `Başlangıç ${yer(ulNok[0])}. ` : `${ulNok.length} nokta` + (T ? `, toplam ${T.gun < Infinity ? ulGun(T.gun) + ", " + bin(Math.round(T.km/10)*10) + " km" : "ulaşılamaz"} (ayaklar: ${T.ayak.map(y => y.gun < Infinity ? ulGun(y.gun) : "yol yok").join(", ")}). ` : ", hesaplanıyor. "))
            + `Her dokunuş yeni nokta; yol noktadan noktaya ayrı ayrı hesaplanır, noktaların yanında oraya varış süresi. Bir noktaya yeniden dokunmak onu kaldırır; geri al ve temizle alttaki kartta. `
          : "Haritaya dokunun: o nokta başlangıç olur; sonraki her dokunuş yeni nokta, yol noktadan noktaya hesaplanır. Araç alttaki kartta, ay cetvelde. ")
          + `Günde ${K.kara.yaya.saat} saat yol (kara), yelkenli gece gündüz. ${ar === "su" ? `Karada tekne ve yük taşınır: yayanın ${K.su_kara ? "üçte biri" : "hızı"} (rota nehirde kalır, karaya yalnız nehre varmak ya da kapalı kesimi aşmak için çıkar; kartta karadaki yolun nedeni yazar). Tekneye ya da gemiye binmek ${K.binis} gün (nehirden denize geçişte gemi değişimi de). Tekne nehrin kendi kolunu izler; hızı akış hızından (debi ve yatak eğimi): akıntı yönünde hızlı, karşı yönde çekme yolunda yavaş, akışı ${virgul(K.nehir_v_ust.toFixed(0))} m/s'yi aşan kesim ve debisi ${K.nehir_q} m³/s altı ay kapalı. Göllerde de yelkenli.` : ""}`
; }
      else if(g === "gecis"){ const e = UL_HIZ_ESIK;
        ic = UL_HIZ.map((c, k) => sat(`rgb(${c.join(",")})`, k === 0 ? `${e[0]} km/gün altı` : k === UL_HIZ.length - 1 ? `${e[k-1]}+ km/gün` : `${e[k-1]}-${e[k]}`)).join("");
        not = `Yolsuz arazide günlük yol: araç hızı × örtü (açık arazi, orman, çıplak kaya, kum, bataklık, buz) × eğim × yağışlı ve karlı ay. ${ar === "su" ? "Denizde 16 yönün ortalama yelkenli hızı. " : ""}Örtü payları (kara): ` + Object.entries(ULJ.sinif_pay).map(([k, v]) => `${K.sinif_ad[K.sinif.indexOf(k)].replace(/ \(.*\)/, "").toLocaleLowerCase("tr-TR")} ${yuzde(v)}`).join(", ") + "."; }
      else { ic = sat("#fff7c8", "Yoğun koridor") + sat("#ffa046", "Seyrek");
        not = `Karada ${ULJ.koridor.kaynak} rastgele nokta, ${bin(ULJ.koridor.km)} km'den yakın her çift (${bin(ULJ.koridor.cift)} çift) için en ucuz koridor: en hızlı yoldan en çok %${Math.round(ULJ.koridor.pay*100)} uzun süren yollar. Yaya, Ocak, Nisan, Temmuz, Ekim ortalaması. Gerçek yolların yeri değil, yolların toplanmaya yatkın olduğu yerler (geçitler, kıstaklar, açık ovalar).`; }
      el.innerHTML = araziSec + sec + `<div class="bk-not">${ic}</div><p class="soluk" style="margin:6px 0 0;font-size:12px">${not}</p>`;
      return; }
    if(katman==="arazi" && TH && ayar.araziMod==="tehlike"){
      const ad = thMod(), grup = ad === "birlesik" ? "birlesik" : TH_GRUP[ad], g = TH.gruplar.find(x => x.k === grup);
      const sec = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Tehlike grubu">`
        + [["birlesik", "Birleşik"], ...TH.gruplar.map(x => [x.k, x.ad])].map(([k, t]) => `<button role="radio" data-thgrup="${k}" aria-checked="${grup===k}">${t}</button>`).join("") + `</div></div>`
        + (g ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Tehlike">`
          + g.tehlikeler.map(k => `<button role="radio" data-thmod="${k}" aria-checked="${ad===k}">${TH.tehlikeler[k].kisa}</button>`).join("") + `</div></div>` : "");
      const sat = (renk, ad, p) => `<span class="lj-s"><i style="background:${renk}"></i>${ad} <b>${yuzde(p)}</b></span>`;
      let ic, not;
      if(ad === "birlesik"){
        const l = TH.birlesik.sira.filter(k => TH.birlesik.pay[k] >= 0.0005).sort((a, b) => TH.birlesik.pay[b] - TH.birlesik.pay[a]);
        ic = l.map(k => sat(`rgb(${TH.tehlikeler[k].renk.join(",")})`, TH.tehlikeler[k].kisa, TH.birlesik.pay[k])).join("")
          + sat(`rgb(${TH.bos.join(",")})`, "Yüksek değil", TH.birlesik.yok);
        not = "Yalnız yüksek ve çok yüksek tehlike boyanır; renk tehlikeyi, koyuluk sınıfı (yüksek, çok yüksek) gösterir. Bir yerde birden çoğu varsa en yüksek sınıflı; eşit sınıfta deprem, tsunami, volkan, tropik fırtına, taşkın, sel, heyelan, çığ, yangın, fırtına sırası. Düşük ve orta tehlikeler tek tek görünümlerde (yukarıdaki gruplar) ve ayrıntı kartında. Paylar kara alanına göre.";
      } else if(ad === "yatak"){ const t = TH.tehlikeler[ad];
        ic = [3, 2, 1, 0].map(c => sat(thRenk(ad, c), t.sinif_ad[c], t.pay[c])).join("");
        not = `${t.ne} ${t.kaynak} Paylar nehir boyuna göre. Sınıflar: ${t.olcut}. Birleşik haritaya girmez.`;
      } else { const t = TH.tehlikeler[ad];
        ic = [5, 4, 3, 2, 1, 0].filter(c => t.pay[c] > 0).map(c => sat(thRenk(ad, c), TH.sinif_ad[c].replace(/^./, h => h.toLocaleUpperCase("tr-TR")), t.pay[c])).join("");
        // deprem: fay izleri (20 Aralık, sahibi görselle "D"); çizgi, alan payı yok
        if(t.cizgi) ic += t.cizgi.map(c => `<span class="lj-s"><i style="background:rgb(${c.renk.join(",")});height:3px;align-self:center"></i>${c.ad}</span>`).join("");
        not = `${t.ne} ${t.kaynak} Sınıflar: ${t.olcut}.` + (ad === "tsunami" ? ` Okyanus kıyısının ${yuzde(1 - t.kiyi_pay[0])}'ı tsunami tehlikesinde.` : "");
      }
      el.innerHTML = araziSec + sec + `<div class="bk-not">${ic}</div><p class="soluk" style="margin:6px 0 0;font-size:12px">${not}</p>`;
      return; }
    if(katman==="arazi" && MD && ayar.araziMod==="maden"){
      const mod = madenMod();
      const sec = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Maden görünümü">`
        + [["il","İller"],["yatak","Yataklar"],["damar","Damarlar"]].map(([k, t]) => `<button role="radio" data-madenmod="${k}" aria-checked="${mod===k}">${t}</button>`).join("") + `</div></div>`;
      const l = madenListe(), deger = v => mod === "il" ? yuzde(v) : String(v);
      const iz = madenIzole && MDJ.aileler[madenIzole];
      el.innerHTML = araziSec + sec
        + (iz ? `<div class="izole"><span><b>${iz.ad}</b> · ${deger(mod === "il" ? iz.pay : mod === "yatak" ? iz.yatak : iz.damar)}</span><button data-madenaile="">Hepsi</button></div>` : "")
        + `<div class="md-liste">` + l.map(([k, a, v]) => `<button class="satir md" data-madenaile="${k}" aria-pressed="${madenIzole===k}">`
          + `<i style="background:rgb(${a.renk.join(",")})${mod === "yatak" ? ";border-radius:50%" : mod === "damar" ? ";height:3px;border-radius:2px" : ""}"></i>`
          + `<span class="ad">${a.ad}</span><span class="pay">${deger(v)}</span></button>`).join("") + `</div>`
        + `<p class="soluk" style="margin:6px 0 0;font-size:12px">Bir aileye dokununca haritada yalnız o kalır. `
        + ({il: "Maden illeri: kaya, tektonik, iklim ve sudan kurallarla; paylar kara alanına göre. Yaklaştıkça ayrıntı artar.",
            yatak: "Yataklar: büyüklük göreli boy; uzakta yalnız büyükler, yaklaştıkça küçükleri de. Yerleri varsayım.",
            damar: "Damar tipi yataklar (altın, epitermal altın-gümüş, kalay-tungsten, pegmatit): doğrultuları sıradağ ve kıvrım eksenine göre; uzakta yalnız uzun damarlar. Yerleri varsayım."})[mod] + `</p>`;
      return; }
    if(katman==="arazi" && KY && ayar.araziMod==="kaya"){
      const yz = kayaYuzey();
      const sec = resimler.kayaYuzey ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Kaya haritası">`
        + [["ana","Ana kaya"],["yuzey","Yüzey"]].map(([k, t]) => `<button role="radio" data-kayamod="${k}" aria-checked="${yz ? k==="yuzey" : k==="ana"}">${t}</button>`).join("") + `</div></div>` : "";
      el.innerHTML = araziSec + sec + lejantAile(kayaPaylar(), LEJ_AILE.kaya)
        + `<p class="soluk" style="margin:6px 0 0;font-size:12px">Koyu çizgi: kaya ili sınırı. ${Object.keys(KYJ.iller).length} il, tektonik hikâyeden. `
        + (yz ? "Yüzey: ovaları, havza tabanlarını ve çölleri örten gevşek çökel de çizilir, kökenine göre (nehir, rüzgâr, buzul, yamaç, tuzla)." : "Ana kaya: gevşek örtünün altındaki kaya; örtü Yüzey seçeneğinde.") + `</p>`;
      return; }
    if(katman==="arazi" && GR && ayar.araziMod==="gorunum"){
      // doğal lejant (9 Aralık, uretim/gorunum/dogal.py): harita örtülerin karışımıyla boyanır; ana renkler ve payları.
      // Türler (~60) kartta ve aşağıdaki açılır listede
      const tl = Object.values(GRJ.turler).filter(t => t.pay >= 0.0005).sort((a, b) => b.pay - a.pay);
      const sec = resimler.gorunumTur ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Görünüm haritası">`
        + [["dogal","Doğal renk"],["tur","Türler"]].map(([k, t]) => `<button role="radio" data-gorunummod="${k}" aria-checked="${gorunumTur() ? k==="tur" : k==="dogal"}">${t}</button>`).join("") + `</div></div>` : "";
      if(gorunumTur()){
        el.innerHTML = araziSec + sec + lejantAile(GRJ.turler, [], 0.0005)
          + `<p class="soluk" style="margin:6px 0 0;font-size:12px">${tl.length} görünüm türü, her biri kendi renginde. Dokununca kartta tarifi ve Dünya'dan bir örnek.</p>`;
        return; }
      if(GRJ.dogal){ const d = GRJ.dogal.filter(t => t.pay >= 0.005);
        el.innerHTML = araziSec + sec + `<div class="bk-not" style="grid-auto-flow:row;grid-template-rows:none;grid-template-columns:repeat(2,minmax(0,1fr));overflow:hidden">`
          + d.map(t => `<span><i style="background:rgb(${t.renk.join(",")})"></i>${t.ad} <b>%${Math.round(t.pay*100)}</b></span>`).join("")
          + `</div><p class="soluk" style="margin:6px 0 0;font-size:12px">Renk, ağaç, ot, çalı ve çıplak zeminin karışımı; geçişler doğadaki gibi yumuşak. Dokununca kartta görünüm türü (${tl.length} tür), tarifi ve Dünya'dan bir örnek.</p>`;
        return; }
      // eski veri: ~60 tür, iki sütunda, kaydırılabilir kutuda (en geniş üstte)
      const liste = Object.entries(GRJ.turler).filter(([, t]) => t.pay >= 0.0005).sort((a, b) => b[1].pay - a[1].pay);
      el.innerHTML = araziSec + `<div class="bk-not" style="grid-auto-flow:row;grid-template-rows:none;grid-template-columns:repeat(2,minmax(0,1fr));max-height:38vh;overflow-y:auto">`
        + liste.map(([, t]) => `<span><i style="background:rgb(${t.renk.join(",")})"></i>${t.ad} <b>%${virgul((t.pay*100).toFixed(1))}</b></span>`).join("")
        + `</div><p class="soluk" style="margin:6px 0 0;font-size:12px">${liste.length} tür, kaydırılır. Dokununca kartta türün tarifi ve Dünya'dan bir örnek.</p>`;
      return; }
    if(katman==="arazi" && TP && ayar.araziMod==="toprak"){
      el.innerHTML = araziSec + lejantAile(TPJ.topraklar, LEJ_AILE.toprak);
      return; }
    if(katman==="arazi" && TK && ayar.araziMod==="levha"){
      const lm = levhaMod(), secenek = [["levha","Levhalar"]].concat(TK.blokTuval ? [["blok","Bloklar"]] : [], TK.tabanTuval ? [["taban","Taban yaşı"]] : []);
      const sec = secenek.length > 1 ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Levha görünümü">`
        + secenek.map(([k, t]) => `<button role="radio" data-levhamod="${k}" aria-checked="${lm===k}">${t}</button>`).join("") + `</div></div>` : "";
      const sinir = `<div class="tk-not"><span><i class="yak"></i>yakınsak</span><span><i class="ira"></i>ıraksak</span>`
        + `<span><i class="don"></i>dönüşüm</span><span><b class="vk"></b>etkin volkan</span></div>`;
      let ic = sinir;
      if(lm === "blok"){ const l = Object.entries(TK.bloklar).filter(([, b]) => b.pay > 0).sort((a, b) => (b[1].dogum || 0) - (a[1].dogum || 0));
        ic = `<div class="md-liste">` + l.map(([k, b]) => `<div class="satir md"><i style="background:rgb(${b.renk.join(",")})"></i><span class="ad">${b.ad}</span>`
          + `<span class="pay">${b.dogum ? bin(b.dogum) : "—"}</span></div>`).join("") + `</div>`
          + `<p class="soluk" style="margin:6px 0 0;font-size:12px">Sağdaki sayı bloğun ilk göründüğü yaş (milyon yıl önce). Sınırlar sahibin paketinden; 400 MYÖ'den eski konumlar şematik.</p>`; }
      if(lm === "taban") ic = `<div class="olcek"><div class="serit" style="background:linear-gradient(90deg,${TABAN_RAMPA.map(([v, r]) => `rgb(${r.join(",")}) ${(v/230*100).toFixed(1)}%`).join(",")})"></div>`
        + `<div class="etiketler"><span style="left:0">0</span><span style="left:${50/230*100}%">50</span><span style="left:${120/230*100}%">120</span><span style="left:100%">230 <span class="birim">milyon yıl</span></span></div></div>`
        + `<div class="tk-not"><span><i style="background:rgb(${BATIK_RENK.join(",")});height:10px;width:14px"></i>batık kıta</span></div>`
        + `<p class="soluk" style="margin:2px 0 0;font-size:12px">Sırtta sıfır, uzaklaştıkça yaşlanır (sırttan uzaklık bölü yarı açılma hızı). Kıta kabuğu ve sahanlık boş.</p>`;
      el.innerHTML = araziSec + sec + ic + tgHtml();
      tgBagla();
      return; }
    el.innerHTML = araziSec + dolNot + sicNot + `<div class="olcek"><div class="serit" style="background:${o.serit}"></div><div class="etiketler">`
      + o.etiket.map((e,k)=>`<span style="left:${e.x*100}%">${e.t}${k===o.etiket.length-1?` <span class="birim">${o.birim}</span>`:""}</span>`).join("")
      + `</div></div>`;
    etiketCakismasi();
  }
  // Yuzdelik olcekte degerler uclarda birbirine yakin duser; dar ekranda bir
  // ara etiket komsusunun ustune biniyordu ("1.1645.610 mm/yil", 360 px,
  // gece denetimi). Komsusuyla cakisan ara etiket gizlenir, uclar kalir.
  function etiketCakismasi(){
    const sp = [...document.querySelectorAll("#aciklama .etiketler>span")];
    for(const e of sp) e.style.visibility = "";
    for(let i=sp.length-2;i>=1;i--){ const r = sp[i].getBoundingClientRect(), sag = sp[i+1];
      if(sag.style.visibility !== "hidden" && r.right > sag.getBoundingClientRect().left - 6) sp[i].style.visibility = "hidden"; }
    for(let i=1;i<sp.length-1;i++){ if(sp[i].style.visibility === "hidden") continue;
      const r = sp[i].getBoundingClientRect(), sol = sp.slice(0, i).reverse().find(e => e.style.visibility !== "hidden");
      if(sol && sol.getBoundingClientRect().right > r.left - 6) sp[i].style.visibility = "hidden"; }
  }
  addEventListener("resize", () => etiketCakismasi());

  $("#aciklama").addEventListener("click", e => {
    const z = e.target.closest("[data-zemin]"), p = e.target.closest("#parcacik-ac"), sm = e.target.closest("[data-sicmod]"), am = e.target.closest("[data-arazimod]"), ts = e.target.closest("[data-tarimsu]"), hm = e.target.closest("[data-hayvanoku]");
    if(e.target.closest("[data-hvdizin]")) return hvAc("*");
    if(e.target.closest("[data-hv=insan]")) return hvAc("insan"); if(e.target.closest("[data-hv=ilktarim]")) return hvAc("ilktarim");
    const io = e.target.closest("[data-insanoku]"); if(io){ ayar.insanOku = io.dataset.insanoku; ayarYaz(); katmanSec("arazi"); }
    if(hm){ ayar.hayvanOku = hm.dataset.hayvanoku; ayarYaz(); katmanSec("arazi"); }
    const bm = e.target.closest("[data-bitkimod]");
    if(bm){ ayar.bitkiMod = bm.dataset.bitkimod; ayarYaz(); katmanSec("arazi"); }
    const gm = e.target.closest("[data-gorunummod]");
    if(gm){ ayar.gorunumMod = gm.dataset.gorunummod; ayarYaz(); katmanSec("arazi"); }
    const lv = e.target.closest("[data-levhamod]");
    if(lv){ ayar.levhaMod = lv.dataset.levhamod; ayarYaz(); katmanSec("arazi"); }
    const tg = e.target.closest("[data-thgrup]");
    if(tg && TH){ const k = tg.dataset.thgrup, g = TH.gruplar.find(x => x.k === k);
      ayar.tehlikeMod = g ? thSon[k] || g.tehlikeler[0] : "birlesik"; ayarYaz(); katmanSec("arazi"); }
    const tt = e.target.closest("[data-thmod]");
    if(tt && TH){ ayar.tehlikeMod = tt.dataset.thmod; thSon[TH_GRUP[tt.dataset.thmod]] = tt.dataset.thmod; ayarYaz(); katmanSec("arazi"); }
    const ug = e.target.closest("[data-ulgor]"), ua = e.target.closest("[data-ularac]"), uy = e.target.closest("[data-ulay]"), us = e.target.closest("[data-ulsifirla]");
    if(ug){ ayar.ulasimGor = ug.dataset.ulgor; ayarYaz(); katmanSec("arazi"); }
    if(ua){ ayar.ulasimArac = ua.dataset.ularac; ayarYaz(); katmanSec("arazi"); }
    if(uy){ ayar.ulasimAy = +uy.dataset.ulay; ayarYaz(); katmanSec("arazi"); }
    if(us){ ulSifirla(); katmanSec("arazi"); }
    if(e.target.closest("[data-ulgeri]")){ ulNok.pop(); ulCizilen = null; ulResim = null; if(ulNok.length) ulHesapla(); else ulSifirla(); katmanSec("arazi"); }
    const mm = e.target.closest("[data-madenmod]");
    if(mm){ ayar.madenMod = mm.dataset.madenmod; ayarYaz(); katmanSec("arazi"); }
    const ks = e.target.closest("[data-katsinif]");
    if(ks){ const k = ks.dataset.katsinif, m = izMod();
      katIz = !k || !m || (katIz && katIz.mod === m[0] && katIz.k === k) ? null : {mod: m[0], k}; katmanSec("arazi"); }
    const ma = e.target.closest("[data-madenaile]");
    if(ma){ const k = ma.dataset.madenaile; madenIzole = !k || madenIzole === k ? null : k; katmanSec("arazi"); }
    const km = e.target.closest("[data-kayamod]");
    if(km){ ayar.kayaMod = km.dataset.kayamod; ayarYaz(); katmanSec("arazi"); }
    if(ts){ ayar.tarimSu = ts.dataset.tarimsu; ayarYaz(); katmanSec("arazi"); }
    const tm = e.target.closest("[data-tarimmod]");
    if(tm){ ayar.tarimMod = tm.dataset.tarimmod; ayarYaz(); katmanSec("arazi"); }
    if(am){ ayar.araziMod = am.dataset.arazimod; ayarYaz(); katmanSec("arazi"); ciz(); }
    if(sm){ ayar.sicMod = sm.dataset.sicmod; ayarYaz(); katmanSec("sicaklik"); }
    if(z){ ayar.dolZemin = z.dataset.zemin; ayarYaz(); katmanSec("dolasim"); }
    const ak = e.target.closest("[data-akim]");
    if(ak){ ayar.akim = ak.dataset.akim; ayarYaz(); katmanSec("dolasim"); aciklamaYaz(); akintiGerekirseYukle(true); }
    if(p){ ayar.parcacik = !ayar.parcacik; ayarYaz(); aciklamaYaz(); ciz(); }
  });

  function listeYaz(){
    const aile = {}; for(const k of Object.keys(paylar).sort((a,b)=>paylar[b]-paylar[a])) (aile[k[0]] = aile[k[0]]||[]).push(k);
    $("#sinif-listesi").innerHTML = Object.keys(GRUP).filter(g=>aile[g]).map(g =>
      `<div class="grup"><h4>${GRUP[g]}<span>%${virgul((grupPay[g]*100).toFixed(1))}</span></h4>` + aile[g].map(k =>
        `<button class="satir" data-sinif="${k}" aria-pressed="${izole===k}"><i style="background:${KPAL[k]}"></i>`
        + `<span class="kod">${k}</span><span class="ad">${D.KNAME[k]||k}<small>${KREF[k]||""}</small></span>`
        + `<span class="pay">%${virgul((paylar[k]*100).toFixed(paylar[k]<0.01?2:1))}</span></button>`).join("") + `</div>`).join("");
  }
  $("#sinif-listesi").addEventListener("click", e => { const b = e.target.closest("[data-sinif]"); if(!b) return;
    izole = izole===b.dataset.sinif ? null : b.dataset.sinif; listeYaz(); katmanSec("iklim"); });


  const katmanLevha = $("#katman-levha");
  function katmanLevhaYaz(){ const c = simdiki();
    $("#kl-baslik").textContent = c.ad; $("#kl-not").textContent = c.not || "";
    aciklamaYaz();
    const sl = $("#sinif-listesi"); sl.hidden = katman !== "iklim"; if(katman === "iklim") listeYaz(); }
  $("#hud-katman").addEventListener("click", () => { if(goc) return; if(!katmanLevha.hidden) return levhaKapat(katmanLevha); katmanLevhaYaz(); levhaAc(katmanLevha); });

  /* --- levhalar (katman, ayarlar): alttan kayar, harita üstte canlı kalır; perde yok.
     Aşağı çekince ya da haritaya dokununca kapanır. --- */
  const levhalar = [katmanLevha, $("#ayar-levha")];
  function levhaAc(el){ for(const l of levhalar) if(l !== el && !l.hidden) levhaKapat(l, false);
    if(dDurak) detayKapat(false);
    el.hidden = false; el.classList.remove("acik"); el.getBoundingClientRect(); el.classList.add("acik"); yerOlc(); gecmisIt(); }
  function levhaKapat(el, anim = true){ if(el.hidden) return;
    el.classList.remove("acik"); el.style.transform = "";
    if(!anim){ el.hidden = true; yerOlc(); return; }
    setTimeout(() => { if(!el.classList.contains("acik")){ el.hidden = true; yerOlc(); } }, 200); }
  const acikLevha = () => levhalar.find(l => !l.hidden && l.classList.contains("acik"));
  for(const l of levhalar){
    l.querySelector("[data-kapat]").addEventListener("click", () => levhaKapat(l));
    let bas = null;
    l.addEventListener("pointerdown", e => { if(!e.target.closest(".tutamak, header") || e.target.closest("button")) return;
      bas = {y: e.clientY, t: performance.now()}; try{ l.setPointerCapture(e.pointerId); }catch(_){} l.style.transition = "none"; });
    l.addEventListener("pointermove", e => { if(!bas) return; const dy = Math.max(0, e.clientY - bas.y); l.style.transform = `translateY(${dy}px)`; });
    const birak = e => { if(!bas) return; const dy = e.clientY - bas.y, v = dy/Math.max(16, performance.now() - bas.t); bas = null;
      l.style.transition = ""; if(dy > 90 || v > 0.5) levhaKapat(l); else l.style.transform = ""; };
    l.addEventListener("pointerup", birak); l.addEventListener("pointercancel", birak); }
  $("#ayar-ac").addEventListener("click", () => { const a = $("#ayar-levha"); if(!a.hidden) return levhaKapat(a); levhaAc(a); });

  // iki kabartma kaynagi: editor gorseli ya da gri tonlu yukseklik haritasi.
  // Gri doku eski veride yoksa secenek kapali kalir.
  // uc kabartma kaynagi: birlesik (varsayilan), editor gorseli, gri yukseklik
  // haritasi. Veride olmayanin dugmesi gizlenir, secim olana duser.
  // açılışta yalnız seçili kaynak iner (resimler.kabartma), öteki ikisi seçilince
  function kabartmaKur(){ if(!G) return bitBirak(resimler.kabartma); const im = resimler.kabartma, k = cizilir(im); G.kur("tKab", k, 0, 0, "L", true);
    // uzak ölçeğin genelleştirilmiş kabartması (Patterson ve Kelso: küçük ölçekte ayrıntı rengi kirletir): altıda bir boy
    const cv = document.createElement("canvas"); cv.width = Math.max(1, Math.round(im.naturalWidth/6)); cv.height = Math.max(1, Math.round(im.naturalHeight/6));
    const c = cv.getContext("2d"); c.imageSmoothingQuality = "high"; c.drawImage(k, 0, 0, cv.width, cv.height);
    G.kur("tKabG", cv, 0, 0, "L", true); bitBirak(im); }
  const kaynakDugme = [...document.querySelectorAll("#kabartma-kaynak button")];
  // golge kapaliyken kaynak secimi etkisiz: soluk ve dokunulmaz (gece denetimi)
  function kaynakYaz(){ for(const b of kaynakDugme){ b.setAttribute("aria-checked", String(b.dataset.kaynak===ayar.kabartmaKaynak)); b.disabled = !ayar.kabartma; }
    $("#kabartma-kaynak").classList.toggle("pasif", !ayar.kabartma); }
  for(const b of kaynakDugme) b.addEventListener("click", () => {
    const k = b.dataset.kaynak; if(k === ayar.kabartmaKaynak) return; ayar.kabartmaKaynak = k; ayarYaz(); kaynakYaz();
    resimYukle(KABARTMA[k], "bit").then(im => { if(ayar.kabartmaKaynak !== k) return bitBirak(im); resimler.kabartma = im; kabartmaKur(); ciz(); })
      .catch(() => bildir("Kabartma yüklenemedi")); });
  kaynakYaz();
  const suKolDugme = [...document.querySelectorAll("#su-kollar button")];
  function suKolYaz(){ for(const b of suKolDugme){ b.setAttribute("aria-checked", String(b.dataset.sukol===ayar.suKol)); b.disabled = !ayar.su; }
    $("#su-kollar").classList.toggle("pasif", !ayar.su); }
  for(const b of suKolDugme) b.addEventListener("click", () => { ayar.suKol = b.dataset.sukol; ayarYaz(); suKolYaz(); ciz(); });
  if(!D.su){ $("#ay-su").closest("label").hidden = true; $("#su-kollar").hidden = true; }
  suKolYaz();
  for(const [id, k] of [["ay-kabartma","kabartma"],["ay-bant","bant"],["ay-su","su"],["ay-ayrinti","ayrinti"]]){
    const el = $("#"+id); el.checked = ayar[k];
    el.addEventListener("change", () => { ayar[k] = el.checked; ayarYaz(); kaynakYaz(); suKolYaz(); katmanSec(katman); });
  }
  // künye metinleri uret.py'den yerelleşmiş gelir (ondalık virgül, binlik nokta)
  $("#kunye").innerHTML = D.J.facts.map(([b,v])=>`<dt>${b}</dt><dd>${v}</dd>`).join("")
    + `<dt>Hücre boyutu</dt><dd>${virgul(((B[2]-B[0])/W).toFixed(2))}°</dd>`;
  const gecen = D.R.sanity.filter(c=>c.gecti).length;
  $("#tutarlilik-say").textContent = `${gecen}/${D.R.sanity.length}`;
  $("#tutarlilik").innerHTML = D.R.sanity.map(c=>`<div class="denetim${c.gecti?"":" dustu"}"><span>${c.ad}<small>${virgul(c.aciklama).replace(/(^|[\s(])-(?=\d)/g, "$1\u2212")}</small></span></div>`).join("");
  $("#surum").textContent = `Veri sürümü ${D.J.surum} · üretim ${tarih(D.J.uretim)} · kabartma kaynağı: ${D.doku.kabartma}`;


  /* --- ince secim (2 Aralik, arayuz yenileme 3. asama; sahibi secti) ---
     Kisa dokunus noktanin kendisini secer (hucreyi degil): kart gorunen ince dokunun
     o pikselinden okur (Koppen sinifi ve yukseklik ~0,033°), sicaklik o yukseklige
     indirilir (lapse, uret.py'den), yagis hucreden. Secilen yerde halka ve altinda
     gorunur bir tutamak cikar; tutamak surukulunce parmak noktayi ortmez ve
     buyutec acilir (Shift, Vogel & Baudisch 2007). Uzun basis (~300 ms) ayni
     buyuteci parmagin altindaki nokta icin acar; gizli hareket tek yol degil
     (NN/g). Birakinca secim kesinlesir, kart yenilenir. */
  let secN = null, ince = null, uzunZ = 0;
  const TUT_ARA = 38, BUY = 132, BUY_K = 3;
  const buyEl = $("#buyutec"), buyCv = buyEl.querySelector("canvas"), buyC = buyCv.getContext("2d"), buyYazi = buyEl.querySelector("span");
  const noktaAl = (x, y) => ({lon: B[0] + (x - ox)/olcek*(B[2]-B[0])/W, lat: B[3] - (y - oy)/olcek*(B[3]-B[1])/H});
  const hucreAl = n => { const x = Math.floor((n.lon-B[0])/(B[2]-B[0])*W), y = Math.floor((B[3]-n.lat)/(B[3]-B[1])*H);
    return (x<0 || y<0 || x>=W || y>=H) ? null : y*W + x; };
  const hucreMerkez = i => ({lon: B[0] + ((i%W) + 0.5)*(B[2]-B[0])/W, lat: D.enlem((i/W)|0)});
  const LAPSE = D.J.data.lapse_k_per_km, DENIZ_M = D.J.data.deniz_seviyesi_m || 0;
  // ince dokunun pikseli: Koppen kodu (doku.png B), kara orani (R), yukseklik (yukseklik.png, karekok olcek)
  function inceBilgi(n){
    const R = resimler.doku, Y = resimler.yukseklik; if(!R || !n) return null;
    const px = Math.floor((n.lon-B[0])/(B[2]-B[0])*R.naturalWidth), py = Math.floor((B[3]-n.lat)/(B[3]-B[1])*R.naturalHeight);
    if(px < 0 || py < 0 || px >= R.naturalWidth || py >= R.naturalHeight) return null;
    // C: açılışta çıkarılan dizilerden (doku: B = Köppen kodu, bit 7 = kara; yükseklik: gri)
    if(dokuKod){ const v = dokuKod[py*R.naturalWidth + px]; let m = null;
      if(Y && D.doku && D.doku.yukseklik_ust){ const yv = yukDizi ? yukDizi[Math.floor(py*Y.naturalHeight/R.naturalHeight)*Y.naturalWidth + Math.floor(px*Y.naturalWidth/R.naturalWidth)]
          : pikselOku(Y, Math.floor(px*Y.naturalWidth/R.naturalWidth), Math.floor(py*Y.naturalHeight/R.naturalHeight))[0];
        m = (yv/255)*(yv/255)*D.doku.yukseklik_ust; }
      return {kod: v & 127 ? D.KCODE[String(v & 127)] || null : null, kara: !!(v & 128), m}; }
    const d = pikselOku(R, px, py);
    let m = null;
    if(Y && D.doku && D.doku.yukseklik_ust){ const v = pikselOku(Y, Math.floor(px*Y.naturalWidth/R.naturalWidth), Math.floor(py*Y.naturalHeight/R.naturalHeight))[0]/255;
      m = v*v*D.doku.yukseklik_ust; }
    return {kod: d[2] ? D.KCODE[String(d[2])] || null : null, kara: d[0] >= 128, m}; }
  function buyutecCiz(n){
    const x = ekranX(n.lon), y = ekranY(n.lat), S = BUY, kaynak = S/BUY_K;
    // kutu (buyutec + alttaki ~30 px etiket) noktanin ustunde; uzun basista parmak da noktada, aralik buyuk
    let bx = x - S/2, by = y - S - 30 - 52;
    if(by < 8) by = y + 64;
    bx = Math.max(8, Math.min(innerWidth - S - 8, bx));
    buyEl.hidden = false; buyEl.style.transform = `translate(${bx.toFixed(1)}px,${by.toFixed(1)}px)`;
    const p = Math.round(S*dpr); if(buyCv.width !== p){ buyCv.width = p; buyCv.height = p; }
    buyC.setTransform(1, 0, 0, 1, 0, 0); buyC.imageSmoothingEnabled = false;
    buyC.fillStyle = OKYANUS_DERIN; buyC.fillRect(0, 0, p, p);
    const sx = (x - kaynak/2)*dpr, sy = (y - kaynak/2)*dpr, sw = kaynak*dpr;
    buyC.drawImage(canvas, sx, sy, sw, sw, 0, 0, p, p);
    for(const id of ["#su", "#tekt"]){ const c = $(id); if(!c.hidden && c.width) buyC.drawImage(c, sx, sy, sw, sw, 0, 0, p, p); }
    // arti isareti ve ince dokunun bir pikseli (ekranda en az 7 px)
    const ip = Math.max(7, olcek/(D.doku ? D.doku.olcek : 1)*BUY_K)*dpr, o = p/2;
    buyC.strokeStyle = "rgba(0,0,0,.75)"; buyC.lineWidth = 3*dpr; buyC.strokeRect(o - ip/2, o - ip/2, ip, ip);
    buyC.strokeStyle = "#fff"; buyC.lineWidth = 1.4*dpr; buyC.strokeRect(o - ip/2, o - ip/2, ip, ip);
    buyC.beginPath(); for(const [a, b, c, d] of [[0, o, o - ip/2 - 3*dpr, o], [o + ip/2 + 3*dpr, o, p, o], [o, 0, o, o - ip/2 - 3*dpr], [o, o + ip/2 + 3*dpr, o, p]]){ buyC.moveTo(a, b); buyC.lineTo(c, d); }
    buyC.strokeStyle = "rgba(255,255,255,.85)"; buyC.lineWidth = 1*dpr; buyC.stroke();
    const b = inceBilgi(n), koord = virgul(`${Math.abs(n.lat).toFixed(3)}°${n.lat>=0?"K":"G"} ${Math.abs(n.lon).toFixed(3)}°${n.lon>=0?"D":"B"}`);
    buyYazi.textContent = `${b && b.kara ? (b.kod || "kara") + (b.m != null ? ` · ${Math.round(b.m).toLocaleString("tr-TR")} m` : "") : "deniz"} · ${koord}`;
  }
  function inceGuncelle(x, y){ const g = gorunen();
    secN = noktaAl(Math.max(0, Math.min(g.w, x)), Math.max(g.ust, Math.min(g.alt, y)));
    const i = hucreAl(secN); if(i === null) return;
    sec = i; cagriYaz(); ciz(); }
  function inceBitir(){
    ince = null; buyEl.hidden = true;
    const i = secN ? hucreAl(secN) : null;
    if(i === null){ secimKapat(); return; }
    sec_(i, secN); }


  /* --- çağrı balonu: noktada açık katmanın değeri; dokununca ayrıntı --- */
  const cagri = $("#cagri"), cagriB = cagri.querySelector("b"), cagriS = cagri.querySelector(".c-alt"), cagriI = cagri.querySelector("i");
  let cagriBoy = [0, 0];
  const r0 = v => eksi(Math.round(v)), bin = v => eksi(Math.round(v).toLocaleString("tr-TR")), r1 = v => eksi(Math.round(v*10)/10).replace(".", ",");
  // renk -> sınıf: paletli katman haritasının pikseli (kodu veri görseli gelmeden de okunur)
  function katRenk(ad, im, K, n){ const A = katDizi[ad], w = A ? A.w : im && im.naturalWidth, h = A ? A.h : im && im.naturalHeight; if(!w) return null;
    const x = Math.floor((n.lon-K[0])/(K[2]-K[0])*w), y = Math.floor((K[3]-n.lat)/(K[3]-K[1])*h);
    if(x < 0 || y < 0 || x >= w || y >= h) return null;
    if(A){ const k = A.v[y*w + x]; return k ? [A.pal[k*4], A.pal[k*4+1], A.pal[k*4+2], 255] : [0, 0, 0, 0]; }
    return pikselOku(im, x, y); }
  function renkSinif(o, ad, im, K, n){ if(!o) return null;
    const p = katRenk(ad, im, K, n); if(!p || p[3] < 128) return null;
    let en = null, ed = 1e9; for(const v of Object.values(o)){ if(!v.renk) continue; const d = Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]); if(d < ed){ ed = d; en = v; } }
    return ed < 24 ? en : null; }
  // noktanın iklimi: hücreden, sıcaklık dokunulan pikselin yüksekliğine indirilmiş (kartYaz ile aynı hesap)
  function noktaIklim(i, n){ const j = D.karaSira[i], inc = inceBilgi(n);
    const kod = inc && inc.kara && inc.kod ? inc.kod : D.KCODE[String(D.kop[i])];
    const zH = Math.max(D.elev[i] - DENIZ_M, 0), zI = inc && inc.kara && inc.m != null ? inc.m : zH, dT = LAPSE ? -LAPSE*(zI - zH)/1000 : 0;
    const T = D.tAy.map(a => a[j] + dT), P = D.pAy.map(a => a[j]);
    return {j, kod, zH, zI, dT, T, P, ort: T.reduce((a, b) => a + b, 0)/12, top: P.reduce((a, b) => a + b, 0), kara: !inc || inc.kara}; }
  function noktaOzet(){
    const i = sec, n = secN || hucreMerkez(i);
    if(ulasimModu()){ const u = ulasimOzet(n); if(u) return u; }
    if(!D.land[i]){ let alt = "";
      if(HV && katman === "arazi" && ayar.araziMod === "hayvan" && hayvanSayi()){ const o = HV.denizde(n), l = o && o.l;
        return {renk: "#1d3544", bas: !l ? "Hayvanlar" : l.length ? `${l.length} hayvan` : "Hayvan yok", alt: !l ? "yükleniyor" : l.length > 1 ? "aynı yerde yaşıyor" : l.length ? l[0].ad : "tasarlanan türlerden", dizi: l && HV.dizi(l)}; }
      if(D.dol){ const x = i%W, y = (i/W)|0, m = donem < 0 ? 12 : donem, T = dolOrnek(D, D.dol.sst[m], x, y), hz = dolOrnek(D, D.dol.hiz[m], x, y);
        alt = `su ${r1(T)}° · rüzgâr ${r1(hz)} m/s (${beaufort(hz)} bofor)`; }
      return {renk: "#1d3544", bas: "Deniz", alt: alt || (donem < 0 ? "yıllık" : AYLAR[donem])}; }
    const I = noktaIklim(i, n), ad = D.KNAME[I.kod] || I.kod, iklim = `${I.kod} · ${r0(I.ort)}° · ${bin(I.top)} mm`;
    const m = ayar.araziMod, ay = donem < 0 ? null : donem;
    if(katman === "iklim") return {renk: KPAL[I.kod], bas: ad, alt: iklim};
    if(katman === "sicaklik"){ let v = ay === null ? I.ort : I.T[ay], tur = "ortalama";
      const g = gunlukAl(D); if(g && (ayar.sicMod === "gunduz" || ayar.sicMod === "gece")){ tur = ayar.sicMod === "gunduz" ? "gündüz" : "gece";
        v = (ay === null ? AYLAR.reduce((s, _, k) => s + g.ay(I.j, k)[ayar.sicMod], 0)/12 : g.ay(I.j, ay)[ayar.sicMod]) + I.dT; }
      return {renk: KPAL[I.kod], bas: `${r1(v)} °C`, alt: `${tur === "ortalama" ? "" : tur + " · "}${ay === null ? "yıllık ortalama" : AYLAR[ay]} · ${I.kod}`}; }
    if(katman === "yagis"){ const iv = inceYagis(n, donem);
      return {renk: KPAL[I.kod], bas: ay === null ? `${bin(iv ?? I.top)} mm/yıl` : `${bin(iv ?? I.P[ay])} mm`, alt: `${ay === null ? "yıllık toplam" : AYLAR[ay]} · ${I.kod}`}; }
    if(katman === "kar"){ const K = karHesapla(I.T.map(t => [t]), I.P.map(p => [p]), 1);
      const bas = ay === null ? (K.kalici[0] ? "Kalıcı kar (buzul)" : K.ortu[0] ? `${K.ortu[0]} ay kar örtüsü` : K.yagar[0] ? "Kar tutunmaz" : "Kar yok")
        : (K.swe[ay][0] >= ORTU_ESIK ? `${bin(K.swe[ay][0])} mm su (kar)` : "Yerde kar yok");
      return {renk: KPAL[I.kod], bas, alt: `${ay === null ? "yıllık" : AYLAR[ay] + " ortası"} · ${I.kod}`}; }
    if(katman === "dolasim" && D.dol && ayar.akim === "akinti"){ const mm = ay === null ? 12 : ay, f = akAlan(n.lon, n.lat, mm);
      if(!f || D.land[i]) return {renk: KPAL[I.kod], bas: "Karada akıntı yok", alt: `${ay === null ? "yıllık" : AYLAR[ay]} · ${I.kod}`};
      const hz = Math.hypot(f[0], f[1]), yon = YONE[Math.round(((Math.atan2(f[0], f[1])*180/Math.PI) + 360) % 360 / 45) % 8];
      return {renk: "#1d3544", bas: `${Math.round(hz*100)} cm/s akıntı`, alt: `${yon} · ${ay === null ? "yıllık ortalama" : AYLAR[ay]}`}; }
    if(katman === "dolasim" && D.dol){ const x = i%W, y = (i/W)|0, mm = ay === null ? 12 : ay, hz = dolOrnek(D, D.dol.hiz[mm], x, y);
      return {renk: KPAL[I.kod], bas: `${r1(hz)} m/s · ${beaufort(hz)} bofor`, alt: `${ay === null ? "yıllık ortalama" : AYLAR[ay]} rüzgâr · ${I.kod}`}; }
    if(m === "levha" && TK && levhaMod() === "blok"){ const b = TK.bloklar[TK.blokAt(n.lon, n.lat)];
      if(b) return {renk: `rgb(${b.renk.join(",")})`, bas: b.ad, alt: b.dogum ? `${bin(b.dogum)} MYÖ'den beri` : iklim}; }
    if(m === "levha" && TK && levhaMod() === "taban"){ const t = TK.tabanAt(n.lon, n.lat);
      if(t !== null && t <= 254) return {renk: `rgb(${tabanRenk(t).join(",")})`, bas: t === 254 ? "Batık kıta" : `${t} milyon yıllık taban`, alt: "okyanus tabanı yaşı"}; }
    if(m === "levha" && TK){ const L = TK.levhalar[TK.levhaAt(n.lon, n.lat)];
      return {renk: L ? `rgb(${(LEVHA_RENK[TK.levhaAt(n.lon, n.lat)] || [128,128,128]).join(",")})` : "#888", bas: L ? L.ad : "Levha yok", alt: L && L.hiz ? `${L.yon} · yılda ${virgul(L.hiz.toFixed(1))} cm` : iklim}; }
    if(m === "bitki" && BI){ const b = renkSinif(bitkiSinif(), katAyrinti()[2], bitkiRes(), BJ.kesit, n); if(b) return {renk: `rgb(${b.renk.join(",")})`, bas: b.ad, alt: iklim}; }
    if(m === "kaya" && KY){ const o = kayaOku(n.lon, n.lat);
      if(o) return {renk: `rgb(${o.g.renk.join(",")})`, bas: o.g.ad,
        alt: o.ortu && kayaYuzey() ? `altında ${o.ana.ad.toLocaleLowerCase("tr-TR")}` : o.il ? o.il.ad + (o.ortu ? " · üstü örtülü" : "") : iklim};
      const t = renkSinif(kayaPaylar(), katAyrinti()[2], kayaRes(), KYJ.kesit, n); if(t) return {renk: `rgb(${t.renk.join(",")})`, bas: t.ad, alt: iklim}; }
    if(yatakGor()){ const y = nehirBul(n.lon, n.lat);
      return y && y.n.y ? {renk: thRenk("yatak", y.n.y[y.i] >> 4), bas: `Nehir yatağı: ${TH.tehlikeler.yatak.sinif_ad[y.n.y[y.i] >> 4].toLocaleLowerCase("tr-TR")}`, alt: yatakNeden(y.n.y[y.i])}
                        : {renk: `rgb(${TH.bos.join(",")})`, bas: "Burada nehir yok", alt: iklim}; }
    if(m === "tehlike" && TH){ const o = thOku(n.lon, n.lat), ad = thMod();
      if(o && ad === "birlesik"){ const k = thEnYuksek(o);
        return k ? {renk: `rgb(${(TH.birlesik.tonlar ? TH.birlesik.tonlar[k][o[k] - TH.birlesik.esik] : TH.tehlikeler[k].renk).join(",")})`, bas: `${TH.tehlikeler[k].ad}: ${TH.sinif_ad[o[k]]}`, alt: "en yüksek tehlike"}
                 : {renk: `rgb(${TH.bos.join(",")})`, bas: "Yüksek tehlike yok", alt: iklim}; }
      if(o) return {renk: thRenk(ad, o[ad]), bas: `${TH.tehlikeler[ad].ad}: ${TH.sinif_ad[o[ad]]}`, alt: iklim}; }
    if(m === "maden" && MD){ const mod = madenMod();
      if(mod === "yatak"){ const yk = madenYakin(n.lon, n.lat, 25);
        if(yk) return {renk: `rgb(${MDJ.aileler[yk.t.aile].renk.join(",")})`, bas: yk.t.ad, alt: `${Math.round(yk.km)} km · ${MDJ.boy_ad[yk.y[3]]} yatak`}; }
      if(mod === "damar"){ const dm = damarYakin(n.lon, n.lat, 15);
        if(dm) return {renk: `rgb(${MDJ.aileler[dm.t.aile].renk.join(",")})`, bas: dm.t.ad, alt: `${dm.km < 1 ? "damar kuşağı" : Math.round(dm.km) + " km"} · ${virgul(dm.d[3].toFixed(1))} km uzunluk`}; }
      const o = madenOku(n.lon, n.lat), a = o && o.a && madenGorunur(o.k) ? o.a : null;
      if(o && mod === "il") return {renk: a ? `rgb(${a.renk.join(",")})` : `rgb(${MDJ.bos.renk.join(",")})`, bas: a ? a.ad : MDJ.bos.ad, alt: iklim};
      if(mod !== "il") return {renk: `rgb(${MDJ.bos.renk.join(",")})`, bas: mod === "yatak" ? "Yakında yatak yok" : "Yakında damar yok", alt: a ? a.ad : iklim}; }
    if(m === "gorunum" && GR){ const t = gorunumOku(n.lon, n.lat); if(t) return {renk: gorunumRenk(n.lon, n.lat) || `rgb(${t.renk.join(",")})`,
      bas: t._d && !gorunumTur() ? t._d.ad : t.ad, alt: t._d && !gorunumTur() ? t.ad : t.ornek.split(",")[0] + " gibi"}; }
    if(m === "toprak" && TP){ const t = renkSinif(TPJ.topraklar, "toprak", TP, TPJ.kesit, n); if(t) return {renk: `rgb(${t.renk.join(",")})`, bas: t.ad, alt: iklim}; }
    if(m === "hayvan" && HY){ const su = HV && HV.golde(n); if(su && hayvanSayi() && (su.l.length || su.g)) return {renk: "#2a5a78", bas: su.l.length ? `${su.l.length} hayvan` : "Hayvan yok", alt: su.l.length === 1 ? su.l[0].ad : su.l.length ? "bu gölde yaşıyor" : "bu gölde tasarlanan türlerden", dizi: HV.dizi(su.l)};
      const l = HV && HV.burada(n), t = renkSinif(hayvanSinif(), hayvanAnahtar(), hayvanRes(), HYJ.kesit, n);
      if(hayvanSayi()) return {renk: t ? `rgb(${t.renk.join(",")})` : "#888", bas: !l ? "Hayvanlar" : l.length ? `${l.length} hayvan` : "Hayvan yok", alt: !l ? "yükleniyor" : l.length > 1 ? "aynı yerde yaşıyor" : l.length ? l[0].ad : "tasarlanan türlerden", dizi: l && HV.dizi(l)};
      if(t) return {renk: `rgb(${t.renk.join(",")})`, bas: t.ad, alt: l && l.length ? `${l.length} tür yaşıyor` : iklim}; }
    if(m === "insan" && IN){ const g = insanOku(), ka = g !== "kisi" && katAyrinti(), t = ka && renkSinif(insanSinif(), ka[2], ka[0], ka[1], n), o = g === "kisi" ? IN.ozet(n) : IN.ozetT(g, n, t && `rgb(${t.renk.join(",")})`); if(o) return o; }
    if(m === "tarim" && TR && trSis()){ const t = renkSinif(TRJ.sistemler, katAyrinti()[2], tarimRes()[0], TRJ.kesit, n);
      if(t){ const o = trOku(n.lon, n.lat), ek = o && o.puan >= 10 && TRJ.ekinler[o.ekin[0]];
        return {renk: `rgb(${t.renk.join(",")})`, bas: t.ad, alt: ek ? `en uygun ekin ${ek.ad.toLocaleLowerCase("tr-TR")}` : t.ornek.split(",")[0] + " gibi"}; } }
    if(m === "tarim" && TR && trEkin()){ const e = renkSinif(TR_EKO, katAyrinti()[2], tarimRes()[0], TRJ.kesit, n);
      if(e){ const o = TRJ.ekinler.includes(e) && trOku(n.lon, n.lat);
        return {renk: `rgb(${e.renk.join(",")})`, bas: o && o.puan >= 10 ? `${e.ad} · ${o.puan}/100` : e.ad, alt: TRJ.ekinler.includes(e) ? "en uygun ekin" : iklim}; } }
    if(m === "tarim" && TR){ const ad = katAyrinti()[2], p = katRenk(ad, tarimRes()[0], TRJ.kesit, n);
      if(p && p[3] >= 128){ const buz = Math.abs(p[0]-232) + Math.abs(p[1]-236) + Math.abs(p[2]-240) < 12;
        if(buz) return {renk: "rgb(232,236,240)", bas: TRJ.siniflar["7"] ? TRJ.siniflar["7"].ad : "Buz", alt: iklim};
        let puan = 0, ed = 1e9; TR_PAL.forEach((c, k) => { const d = Math.abs(c[0]-p[0]) + Math.abs(c[1]-p[1]) + Math.abs(c[2]-p[2]); if(d < ed){ ed = d; puan = k; } });
        // sayı zaten sınıfı söylüyor: yanına sınıf adı değil, o puanı veren en uygun ekin (5 Aralık, sahibi)
        const o = puan >= 10 && trOku(n.lon, n.lat), ek = o && TRJ.ekinler && TRJ.ekinler[o.ekin[0]];
        return {renk: `rgb(${p[0]},${p[1]},${p[2]})`, bas: `${ek ? ek.ad + " · " : ""}${puan}/100`, alt: ek ? "en uygun ekin" : iklim}; } }
    if(katman === "arazi") return {renk: KPAL[I.kod], bas: `${bin(I.zI)} m`, alt: `${ad} · ${I.kod}`};
    return {renk: KPAL[I.kod], bas: ad, alt: iklim};
  }
  const halka = $("#halka");
  function cagriYaz(yeni){
    if(sec === null){ cagri.hidden = true; halka.hidden = true; return; }
    if(yeni){ for(const e of [cagri, halka]){ e.classList.remove("yeni"); void e.offsetWidth; e.classList.add("yeni"); } }
    halka.hidden = false; halka.classList.toggle("ince", !!ince);
    const v = noktaOzet(); cagriI.style.background = v.renk || "#888"; cagriB.textContent = v.bas; cagriS.textContent = v.alt;
    cagriI.hidden = !!v.dizi; { const z = $("#hv-dizi"); if(z.innerHTML !== (v.dizi || "")) z.innerHTML = v.dizi || ""; z.hidden = !v.dizi; }
    cagri.hidden = false; cagriBoy = [cagri.offsetWidth, cagri.offsetHeight]; cagriYerlestir(); hazirla(); }
  // her çizimde: balon noktaya oturur (yalnız transform; düzen hesabı yok)
  function cagriYerlestir(){
    if(sec === null) return;
    const n = secN || hucreMerkez(sec), x = ekranX(n.lon), y = ekranY(n.lat), g = gorunen(), [w, h] = cagriBoy;
    halka.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`;
    let cy = y - 20 - h, asagi = false;
    if(cy < g.ust){ cy = y + 20; asagi = true; }
    const cx = Math.max(10, Math.min(g.w - w - 10, x - w/2));
    const gizli = !!dDurak || x < -4 || x > g.w + 4 || y < g.ust - 30 || y > g.alt + 10;
    cagri.classList.toggle("gizli", gizli); cagri.classList.toggle("asagi", asagi);
    cagri.style.setProperty("--kx", Math.max(10, Math.min(w - 10, x - cx)).toFixed(1) + "px");
    cagri.style.transform = `translate3d(${cx.toFixed(1)}px,${cy.toFixed(1)}px,0)`; }
  cagri.addEventListener("click", e => { if(e.target.closest(".c-kapat")) return secimKapat(); detayAc(); });
  document.addEventListener("click", e => { if(!e.target.closest("[data-ulbasla]") || !secN) return; ulBasla(secN); });

  /* --- seçim --- */
  function sec_(i, n){ sec = i; secN = n; cagriYaz(true); if(dDurak){ hvYol = []; detayYaz(); detayIc.classList.remove("tazele"); void detayIc.offsetWidth; detayIc.classList.add("tazele"); } gecmisIt(); ciz(); }
  function secimYenile(){ if(sec === null) return; cagriYaz(); if(!dDurak || hvYol.length) return;
    const kalan = sakin - performance.now(); clearTimeout(yenileZ);   // levha kayarken yeniden yazılmaz, sonuna bırakılır
    if(kalan > 0) yenileZ = setTimeout(secimYenile, kalan + 20); else detayYaz(); }
  function secimKapat(){ sec = null; secN = null; cagri.hidden = true; halka.hidden = true; if(dDurak) detayKapat(); ciz(); }

  /* Ozet cumlesi: kartin sayilarindan kurallarla, sinif basina elle yazilmaz
     (Weather Spark'in "sicak mevsim su aylar arasi" kalibi). Mevsim adlari goreli:
     yaz = en sicak ay, kis = en soguk ay (yarikureden bagimsiz). Esikler aylik
     ortalama sicaklik uzerinden; kuruluk Gaussen olcutu (yagis < 2 x sicaklik),
     klimagramin "su acigi" golgesiyle ayni. */
  // Kısa özet (3 Aralık, sahibi: "çok kalabalık"): iki kısa cümle; sayılar kutularda ve grafikte.
  function iklimCumlesi(T, P){
    const sicak = T.indexOf(Math.max(...T)), soguk = T.indexOf(Math.min(...T));
    const yazT = T[sicak], kisT = T[soguk], top = P.reduce((a, b) => a + b, 0);
    const yazS = yazT >= 28 ? "çok sıcak" : yazT >= 22 ? "sıcak" : yazT >= 16 ? "ılık" : yazT >= 10 ? "serin" : "soğuk";
    const kisS = kisT >= 18 ? null : kisT >= 10 ? "ılık" : kisT >= 3 ? "serin" : kisT >= -3 ? "soğuk" : kisT >= -15 ? "sert" : "çok sert";
    const c1 = kisS === null ? (yazT - kisT < 4 ? "Yıl boyu sıcak." : `Yıl boyu sıcak; en serin ay ${AYLAR[soguk]}.`)
      : yazS === kisS ? `Yıl boyu ${yazS}.` : `Yazları ${yazS}, kışları ${kisS}.`;
    // Gaussen: yalnız 0 °C üstündeki aylar; donan ay az yağışla da kurak sayılmaz
    const kurak = T.map((t, m) => t > 0 && P[m] < 2*t), nk = kurak.filter(Boolean).length;
    let enI = 0, enT = -1;
    for(let m=0;m<12;m++){ let t = 0; for(let k=0;k<4;k++) t += P[(m+k)%12]; if(t > enT){ enT = t; enI = m; } }
    const pay = top > 0 ? enT/top : 0, parca = [];
    if(nk === 12) parca.push("yıl boyu kurak");
    else {
      if(top < 250) parca.push("çok az yağış alır");
      if(pay >= 0.55) parca.push(`yağışın %${iyelik(pay*100)} ${AYLAR[enI]} ile ${AYLAR[(enI+3)%12]} arasında düşer`);
      else if(!nk) parca.push("yağış yıla dağılır");
      if(nk && nk < 12) parca.push(`${aySirasi(kurak)} kurak geçer`); }
    const c2 = parca.join("; ");
    return `${c1} ${c2[0].toLocaleUpperCase("tr-TR") + c2.slice(1)}.`;
  }



  // "Temmuz: gündüz 33°, gece 22° · her yıl ~41° / ~18° · 30 yılda bir ~46°"
  // yillikta: yilin en sicak gunu ve en soguk gecesi (ayi ile)
  // gece ile gündüz: fark satırda, ay ayrıntısı ve 30 yılın uçları açılınca
  function gunSatiri(gun){
    if(!gun) return "";
    const r = v => eksi(Math.round(v)) + "°";
    const s = gun.reduce((a, o, m) => o.tepe > gun[a].tepe ? m : a, 0), c = gun.reduce((a, o, m) => o.dip < gun[a].dip ? m : a, 0);
    const fark = gun.reduce((t, o) => t + (o.gunduz - o.gece)/12, 0);
    const ay = donem >= 0 ? `<p>${AY_DE[donem]} gündüz ${r(gun[donem].gunduz)}, gece ${r(gun[donem].gece)}. Ayın tipik en yüksek sıcaklığı ${r(gun[donem].tepe)}, en düşüğü ${r(gun[donem].dip)}.</p>` : "";
    return kalem("Gece-gündüz farkı", `~${Math.round(fark)}°`, ay + `<p>Otuz yılda bir görülen en yüksek sıcaklık ${r(gun[s].rekS)} (${AYLAR[s]}), en düşük ${r(gun[c].rekC)} (${AYLAR[c]}).</p>`
      + `<p class="soluk">Değerler aylık iklimden istatistiksel olarak tahmin edildi.</p>`);
  }

  // "Göl: tatlı, taşar · 10.066 km², en derin 248 m" ya da
  // "Nehir: burada ~450 m³/s · ana kol, 2.690 km, ağızda 20.250 m³/s".
  // Nehir: noktaya en yakın kol (ekranda ~10 px ya da bir hücre içinde);
  // görünmeyen kademeler de sayılır, kart her zaman bilgi verir.
  // dokunulan göl: çokgenin içi, yoksa parmak payı (8 piksel, en çok yarım derece) içindeki en yakın kıyı. m: kutu merkezi (hayvan.js gölü bununla tanır)
  function golBul(lon, lat){ if(!SU) return null; suC.setTransform(1,0,0,1,0,0); const t = Math.min(.5, 8/olcek*(B[2]-B[0])/W), cz = Math.cos(lat*Math.PI/180); let en = null, ed = t*t;
    for(const L of SU.goller){ const k = L.kutu; if(lon < k[0]-t/cz || lon > k[2]+t/cz || lat < k[1]-t || lat > k[3]+t) continue;
      if(suC.isPointInPath(L.yol, lon, lat, "evenodd")){ en = L; break; }
      for(const p of L.c) for(let i = 0; i < p.length; i += 2){ const dx = (p[i]-lon)*cz, dy = p[i+1]-lat, d = dx*dx + dy*dy; if(d < ed){ ed = d; en = L; } } }
    return en && {L: en, m: [(en.kutu[0] + en.kutu[2])/2, (en.kutu[1] + en.kutu[3])/2]}; }
  function nehirBul(lon, lat){ if(!SU) return null;
    const sx = (B[2]-B[0])/W, tol = Math.max(0.6*sx, 10/olcek*sx), cz = Math.cos(lat*Math.PI/180);
    let en = null, ed = tol*tol;
    for(const n of SU.nehirler){ const k = n.kutu;
      if(lon < k[0]-tol || lon > k[2]+tol || lat < k[1]-tol || lat > k[3]+tol) continue;
      for(let i=0;i<n.p.length/2;i++){ const dx = (n.p[2*i]-lon)*cz, dy = n.p[2*i+1]-lat, d = dx*dx + dy*dy;
        if(d < ed || (en && d === ed && n.Q > en.n.Q)){ ed = d; en = {n, i, q: n.q[i]}; } } }
    return en; }
  // yatak değiştirme: sınıfı belirleyen etkenler (yatak.py neden bitleri; kararlıda etkenin düşük olması)
  function yatakNeden(y){ const c = y >> 4, ad = c ? ["çamuru çok", "geniş düz ovada", "dağ eteğinde, eğimi yüksek", "ağza yakın"] : ["çamuru az", "ovası dar", "dağ eteğinden uzak, eğimi az", "ağızdan uzak"];
    return ad.filter((_, i) => y & (1 << i)).join(", ") || (c ? "etkenlerin hepsi orta düzeyde" : "belirgin bir etken yok"); }
  function yatakSatiri(en){ if(!TH || !TH.tehlikeler.yatak || !en.n.y) return ""; const y = en.n.y[en.i], c = y >> 4;
    return kalem("Yatak", TH.tehlikeler.yatak.sinif_ad[c].toLocaleLowerCase("tr-TR") + (c ? " değişme riski" : ""), `<p>${["Yatağını değiştirmesi beklenmez", "Yatağını seyrek değiştirir", "Taşkınlarda yatağını değiştirebilir", "Yatağını değiştirmeye çok yatkın"][c]}: ${yatakNeden(y)}.</p>`, thRenk("yatak", c)); }
  const KADEME_AD = ["", "büyük ana kol", "ana kol", "yan kol", "küçük kol"];
  function suSatiri(lon, lat){
    if(!SU || !ayar.su) return "";
    const bin = n => Math.round(n).toLocaleString("tr-TR");
    suC.setTransform(1,0,0,1,0,0);
    for(const L of SU.goller){ const k = L.kutu;
      if(lon < k[0] || lon > k[2] || lat < k[1] || lat > k[3] || !suC.isPointInPath(L.yol, lon, lat, "evenodd")) continue;
      return kalem("Göl", `${L.tuz ? "tuzlu" : "tatlı"} · ${bin(L.alan)} km²`, `<p>${L.tuz ? "Kapalı havzada tuzlu göl." : "Fazla suyunu dışarı akıtan tatlı su gölü."} En derin yeri ${bin(L.derin)} m; yüzeyi ${bin(L.sev)} m yükseklikte.</p>`
        + `${L.koken && L.koken !== "havza" ? `<p class="soluk">Kökeni: ${L.koken}.</p>` : ""}`, "#2a5a78"); }
    let delta = "";
    { let en = null, ed = 1e9;
      for(const d of SU.deltalar){ const km = Math.hypot((d.agiz[1]-lon)*Math.cos(lat*Math.PI/180), d.agiz[0]-lat)*111.2;
        if(km < d.r*1.1 && km < ed){ ed = km; en = d; } }
      if(en) delta = kalem("Delta", en.tur, `<p>${en.hedef === "göl" ? "Göle" : "Denize"} dökülür; yılda ~${bin(en.Qs)} milyon ton çökel taşır.</p>`, "#8c7f5a"); }
    const en = nehirBul(lon, lat);
    if(!en) return delta;
    const yuv = v => v >= 1000 ? Math.round(v/100)*100 : v >= 100 ? Math.round(v/10)*10 : Math.round(v);
    return kalem("Nehir", `~${bin(yuv(en.q))} m³/s`, `<p>${KADEME_AD[en.n.k][0].toLocaleUpperCase("tr-TR") + KADEME_AD[en.n.k].slice(1)}; ${bin(en.n.L)} km uzunluğunda`
      + `${en.n.Q > en.q*1.05 ? `, aşağı ucundaki debisi ${bin(yuv(en.n.Q))} m³/s` : ""}.</p>` + rejimSatiri(en.n), "#2a5a78") + yatakSatiri(en) + delta;
  }

  // aylık akış rejimi (su/rejim.py): kolun aşağı ucunda 12 ay, yıllık ortalamanın yüzdesi.
  // Küçük çubuklar; seçili ay vurgulu. "Akış: en çok Eylül (×2.3), en az Nisan (×0.25)"
  function rejimSatiri(n){
    const r = n.r; if(!r || r.length !== 12) return "";
    const enc = r.indexOf(Math.max(...r)), ena = r.indexOf(Math.min(...r)), ust = Math.max(...r, 1);
    const cubuk = r.map((v, m) => `<i style="height:${Math.max(1, Math.round(v/ust*22))}px"${m === donem ? ' class="s"' : ""}></i>`).join("");
    const tur = r[ena] < 5 ? " Kurak ayda kurur." : r[enc]/Math.max(r[ena], 1) < 2.5 ? " Akış yıl içinde düzenli." : "";
    return `<div class="rejim">${cubuk}</div><p class="soluk">Akış en çok ${AY_DE[enc]}, en az ${AY_DE[ena]}.${tur}</p>`;
  }

  // "Kar: Kasım–Mart yağar · örtü 4 ay, en çok Şubat'ta 120 mm su"
  function karSatiri(K, j){
    const yag = ayAraligi(K.yagar[j]);
    if(!yag && !K.ortu[j]) return kalem("Kar", "yok");
    const sw = K.swe.map(a=>a[j]), en = sw.indexOf(Math.max(...sw));
    const deger = K.kalici[j] ? "kalıcı (buzul)" : K.ortu[j] ? (K.ortu[j] === 12 ? "bütün yıl yerde" : `${K.ortu[j]} ay yerde`) : "yağar ama tutmaz";
    return kalem("Kar", deger, `<p>${yag ? (yag === "bütün yıl" ? "Kar yıl boyu yağabilir." : `Kar yağan aylar: ${yag}.`) : "Kar seyrek yağar."}`
      + `${K.ortu[j] && !K.kalici[j] && K.ortu[j] < 12 ? ` Kar örtüsünün yerde olduğu aylar: ${ayAraligi(K.ortuAy[j])}.` : ""}`
      + `${K.ortu[j] && !K.kalici[j] ? ` En kalın olduğu ay ${AYLAR[en]} (${Math.round(sw[en])} mm su).` : ""}</p>`);
  }


  // Ayrıntı (3 Aralık, sahibi: "hâlâ çok kalabalık ve zor anlaşılır"): ilk ekranda kısa özet, dört
  // büyük sayı ve klimagram; konular tek satır (ad · değer), açıklama ve teknik ayrıntı satıra
  // dokununca açılır (aşamalı gösterim; NN/g, mobilde ikincil içeriği ertelemek).
  const kalem = (ad, deger, ic, renk) => {
    const bas = `<i class="nokta"${renk ? ` style="background:${renk}"` : ""}></i><span class="k-ad">${ad}</span><span class="k-deger">${deger}</span>`;
    return ic ? `<details class="kalem"><summary>${bas}</summary><div class="kalem-ic">${ic}</div></details>` : `<div class="kalem">${bas}</div>`; };
  const bol = (b, ic) => ic ? `<section class="d-bolum"><h4>${b}</h4>${ic}</section>` : "";
  const kutular = a => `<div class="d-sayilar">${a.map(([v, t]) => `<div><em>${v}</em><span>${t}</span></div>`).join("")}</div>`;
  function karaDetay(){
    const i = sec, n = secN && hucreAl(secN) === i ? secN : hucreMerkez(i), lat = n.lat, lon = n.lon;
    const konum = virgul(`${Math.abs(lat).toFixed(2)}°${lat>=0?"K":"G"} ${Math.abs(lon).toFixed(2)}°${lon>=0?"D":"B"}`);
    const I = noktaIklim(i, n), {T, P, dT, zH, zI, j} = I, ad = I.kod;
    const gun = gunlukAl(D) ? AYLAR.map((_, m) => { const o = gunlukAl(D).ay(j, m);
      return {...o, gunduz: o.gunduz + dT, gece: o.gece + dT, tepe: o.tepe + dT, dip: o.dip + dT, rekS: o.rekS + dT, rekC: o.rekC + dT}; }) : null;
    const K1 = karHesapla(T.map(t => [t]), P.map(p => [p]), 1);   // kar bu noktanın sıcaklığıyla
    const ay3 = m => AYLAR[m].slice(0, 3);
    let sayi;
    if(gun){ const s = gun.reduce((a, o, m) => o.tepe > gun[a].tepe ? m : a, 0), c = gun.reduce((a, o, m) => o.dip < gun[a].dip ? m : a, 0);
      sayi = [[`${r0(I.ort)}°`, "yıllık ortalama"], [bin(I.top), "mm yıllık yağış"], [`${r0(gun[s].tepe)}°`, `en sıcak gün · ${ay3(s)}`], [`${r0(gun[c].dip)}°`, `en soğuk gece · ${ay3(c)}`]]; }
    else { const s = T.indexOf(Math.max(...T)), c = T.indexOf(Math.min(...T));
      sayi = [[`${r0(I.ort)}°`, "yıllık ortalama"], [bin(I.top), "mm yıllık yağış"], [`${r0(T[s])}°`, `en sıcak ay · ${ay3(s)}`], [`${r0(T[c])}°`, `en soğuk ay · ${ay3(c)}`]]; }
    const notlar = (Math.abs(zI - zH) >= 20 && LAPSE ? `Sıcaklıklar bu noktanın yüksekliğine göre hesaplandı (hücre ortalaması ${bin(zH)} m). ` : "")
      + `Yağış ${virgul(((B[2]-B[0])/W).toFixed(2))} derecelik iklim hücresinin değeridir.`;
    return `<header class="d-bas"><i style="background:${KPAL[ad]||"#888"}"></i><div><h3>${D.KNAME[ad]||"Kara"}</h3>`
      + `<p><b>${ad||""}</b> ${bin(zI)} m · ${konum}</p></div></header>`
      + (HV && ayar.araziMod === "hayvan" && katman === "arazi" ? HV.yer({lon, lat}) : "") + (insanMod() ? insanOku() === "kisi" ? IN.yer({lon, lat}) : IN.yerT({lon, lat}) : "") + `<p class="d-cumle">${iklimCumlesi(T, P)}</p>` + (KREF[ad] ? `<p class="d-ref">Dünya'da benzeri: ${KREF[ad]}.</p>` : "")
      + kutular(sayi)
      + bol("İklim", klimKutu(klimV = {T, P, gun, kar: K1.kar.map(a=>a[0]), ortuAy: K1.ortuAy[0]}, klimAy = donem) + karSatiri(K1, 0) + gunSatiri(gun))
      + bol("Yeryüzü", gorunumSatiri(lon, lat) + kalem("Yükseklik", `${bin(zI)} m`) + tektSatiri(lon, lat) + kayaSatiri(lon, lat) + madenSatiri(lon, lat))
      + bol("Doğal tehlikeler", tehlikeSatirlari(lon, lat))
      + bol("Ulaşım", ulasimModu() ? ulasimSatirlari(lon, lat) : "")
      + bol("Yaşam", bitkiSatiri(lon, lat) + toprakSatiri(lon, lat) + tarimSatiri(lon, lat) + hayvanSatiri(lon, lat) + (IN && !insanMod() ? IN.satir({lon, lat}) : ""))
      + bol("Su", suSatiri(lon, lat))
      + `<p class="d-not">${notlar}</p>`;
  }
  // Dolasim sekmesinde okyanusa dokununca: deniz yuzeyi sicakligi ve ruzgar
  // Denize dokununca (her sekmede): denizcilik icin motorun verdigi ne varsa.
  // Derinlik, gelgit ve dalga verisi YOK; gosterilmez. Tropikal firtina satiri
  // bir kosul esigidir (deniz suyu >= 26,5 °C ve enlem 5-30°), motor siklon
  // cozmez.
  function denizDetay(){
    const i = sec, x = i%W, y = (i/W)|0, lat = D.enlem(y), lon = B[0] + (x+0.5)*(B[2]-B[0])/W;
    const konum = virgul(`${Math.abs(lat).toFixed(1)}°${lat>=0?"K":"G"} ${Math.abs(lon).toFixed(1)}°${lon>=0?"D":"B"}`);
    const r1 = v => eksi(Math.round(v*10)/10).replace(".", ","), rad = Math.PI/180;
    // en yakin kara: buyuk daire uzakligi ve yonu (gece denetimi: "acik deniz"
    // her okyanus hucresine yaziliyordu)
    const k = D.yakin[i], kx = k%W, kyy = (k/W)|0;
    const klat = D.enlem(kyy)*rad, klon = (B[0] + (kx+0.5)*(B[2]-B[0])/W)*rad, la1 = lat*rad, lo1 = lon*rad;
    const km = YARICAP*Math.acos(Math.min(1, Math.sin(la1)*Math.sin(klat) + Math.cos(la1)*Math.cos(klat)*Math.cos(lo1-klon)));
    const kmYaz = v => (v < 200 ? Math.round(v/10)*10 : Math.round(v/50)*50).toLocaleString("tr-TR");
    const karaYon = YONDE[Math.round(((Math.atan2(Math.sin(klon-lo1)*Math.cos(klat), Math.cos(la1)*Math.sin(klat) - Math.sin(la1)*Math.cos(klat)*Math.cos(klon-lo1))/rad) + 360) % 360 / 45) % 8];
    const karaSinif = D.KCODE[String(D.kop[k])], kiyi = km < 30 ? "Kıyıya yakın" : `Kıyıya ~${kmYaz(km)} km`;
    const satirlar = [], hvN = secN || {lon, lat}, hvK = HV && ayar.araziMod === "hayvan" && katman === "arazi";
    let sayilar = null, serit = "";
    if(D.dol){
      const m = donem<0 ? 12 : donem;
      const T = D.dol.sst.slice(0,12).map(a=>dolOrnek(D, a, x, y));
      const U = AYLAR.map((_, a) => dolOrnek(D, D.dol.u[a], x, y)), V = AYLAR.map((_, a) => dolOrnek(D, D.dol.v[a], x, y));
      const HZ = AYLAR.map((_, a) => dolOrnek(D, D.dol.hiz[a], x, y));
      const hiz = dolOrnek(D, D.dol.hiz[m], x, y), u = dolOrnek(D, D.dol.u[m], x, y), v = dolOrnek(D, D.dol.v[m], x, y);
      const bf = beaufort(hiz);
      sayilar = [[`${r1(donem<0 ? T.reduce((p,c)=>p+c,0)/12 : T[donem])}°`, donem<0 ? "yıllık su sıcaklığı" : `${AYLAR[donem]} su sıcaklığı`],
        [`${eksi(Math.round(Math.min(...T)))} / ${eksi(Math.round(Math.max(...T)))}°`, "en düşük / en yüksek"], [r1(hiz), "m/s rüzgâr"], [String(bf), "bofor"]];
      // yon: aylik vektor hizin yarisindan kucukse tek bir yon yok (gece denetimi)
      const yon = (a, uu, vv) => Math.hypot(uu, vv) >= 0.5*a ? nereden(uu, vv) : null;
      const buYon = yon(hiz, u, v);
      const sert = HZ.indexOf(Math.max(...HZ)), sakin = HZ.indexOf(Math.min(...HZ));
      // 12 ay: okun yonu ruzgarin gittigi yon, sayi Beaufort
      serit = `<div class="k-serit">` + AYLAR.map((a, j) => { const tek = yon(HZ[j], U[j], V[j]);
        const aci = Math.atan2(U[j], V[j])/rad;
        return `<div${j===donem ? ' class="sec"' : ""}><span>${a[0]}</span><i style="${tek ? `transform:rotate(${aci.toFixed(0)}deg)` : "opacity:.35"}">${tek ? "↑" : "·"}</i><b>${beaufort(HZ[j])}</b></div>`; }).join("") + `</div>`;
      satirlar.push(kalem("Rüzgâr", buYon ? `${buYon}, ${BFT_AD[bf]}` : `değişken, ${BFT_AD[bf]}`,
        `${serit}<p class="soluk">Oklar rüzgârın estiği yönü, sayılar bofor ölçeğini gösterir. Rüzgâr en sert ${AY_DE[sert]} (${r1(HZ[sert])} m/s), en sakin ${AY_DE[sakin]} (${r1(HZ[sakin])} m/s).</p>`));
      // buz: motor okyanusu donma noktasinda kelepceler
      const buz = T.map(t => t <= -1.5);
      satirlar.push(kalem("Deniz buzu", buz.some(Boolean) ? `${aySirasi(buz)}` : "yok"));
      const tf = T.map(t => t >= 26.5 && Math.abs(lat) >= 5 && Math.abs(lat) <= 30);
      if(tf.some(Boolean)) satirlar.push(kalem("Tropikal fırtına", aySirasi(tf), `<p class="soluk">Koşul: su en az 26,5 °C ve enlem 5 ile 30 derece arasında. Model fırtınaları tek tek hesaplamaz; yalnız koşulun sağlandığı ayları gösterir.</p>`));
    }
    // akinti: yola en yakin nokta; genisligin yarisi icindeyse "icinde"
    // ("Ic Deniz - mevsimsel genlik" bir akinti degil, mevsimsel sicaklik ayari)
    const ak = akinBul(lon, lat), mAk = donem < 0 ? 12 : donem, fa = akAlan(lon, lat, mAk),
          hz = fa ? Math.hypot(fa[0], fa[1])*100 : null,
          faYon = fa ? YONE[Math.round(((Math.atan2(fa[0], fa[1])/rad) + 360) % 360 / 45) % 8] : "";
    if(ak && ak.d < ak.a.genislik_km){
      const ad = ak.a.ad.includes(" - ") ? ak.a.ad.split(" - ").slice(1).join(" - ") : ak.a.ad;
      const akYon = YONE[Math.round(((Math.atan2(ak.dx, ak.dy)/rad) + 360) % 360 / 45) % 8];
      satirlar.push(kalem("Akıntı", `${ak.a.anomali >= 0 ? "sıcak" : "soğuk"}, ${ak.d < ak.a.genislik_km/2 ? "içinde" : `~${kmYaz(ak.d)} km uzakta`}${hz !== null ? ` · ~${Math.round(hz)} cm/s` : ""}`,
        `<p>${ad} ${akYon} akar; suyu çevresinden ${r1(Math.abs(ak.a.anomali))} °C daha ${ak.a.anomali >= 0 ? "sıcak" : "soğuk"}.${hz !== null ? ` Bu noktada yüzey akıntısı ~${Math.round(hz)} cm/s, ${faYon} akar.` : ""}</p>`, ak.a.anomali >= 0 ? "#e39a63" : "#86b9d8"));
    } else satirlar.push(kalem("Akıntı", hz !== null ? `~${Math.round(hz)} cm/s, ${faYon}` : "yok",
        hz !== null ? `<p>Rüzgârın sürdüğü yüzey akıntısı (${donem < 0 ? "yıllık ortalama" : AYLAR[donem]}); elle çizilmiş bir akıntının içinde değil.</p>` : ""));
    if(D.pyil.a[i]) satirlar.push(kalem("Yağış", `${Math.round(kodCoz(D.pyil, D.pyil.a[i])).toLocaleString("tr-TR")} mm/yıl`));
    satirlar.push(kalem("En yakın kara", km < 30 ? "hemen yanında" : `~${kmYaz(km)} km ${karaYon}`, `<p>İklimi: ${D.KNAME[karaSinif] || karaSinif} (${karaSinif}).</p>`, KPAL[karaSinif]));
    return `<header class="d-bas"><i style="background:#1d3544"></i><div><h3>Deniz</h3><p>${kiyi} · ${konum}</p></div></header>`
      + (hvK ? HV.denizYer(hvN) : "") + (sayilar ? kutular(sayilar) : "")
      + bol("Deniz", satirlar.join("")) + (HV && !hvK ? bol("Yaşam", HV.denizSatir(hvN)) : "")
      + bol("Yeryüzü", tektSatiri(lon, lat))
      + `<p class="d-not">Derinlik, gelgit ve dalga verisi yok.</p>`;
  }



  /* --- ayrıntı levhası: yarı (haritanın üst ~%44'ü açık) ve tam. Sürükleme transform ile;
     yarıdayken içerik kaymaz, levha kayar; tamda içerik kayar, tutamaktan aşağı çekilir.
     Yatay kısa ekranda sağda yan panel. --- */
  const detay = $("#detay"), detayIc = $("#detay-ic");
  let dDurak = null, dY = 0;
  /* Takılmasız açılış (28 Aralık): içerik balona basılınca değil, balon göründükten sonra boşta yazılır; levha
     ekranın altında düzenlenmiş ve boyanmış bekler (.hazir). Basınca kalan iş yalnız kaymadır. Ölçü (CPU x4):
     basıştan ilk kareye 90-170 ms donma vardı, kayma sırasında görsel çözümü 270 ms daha ekliyordu.
     sakin: kayma bitene kadar iş kuyruğu ve kart yenilemesi bekler. */
  const KAYMA = 420; let sakin = 0, yenileZ = 0, hazirZ = 0, hazirK = null;
  const hazirAnahtar = () => [sec, secN && secN.lon, secN && secN.lat, katman, donem, JSON.stringify(ayar)].join("|");
  function hazirla(){ hazirK = null; clearTimeout(hazirZ); if(dDurak) return; hazirZ = setTimeout(hazirYaz, 360); }
  function hazirYaz(){ if(sec === null || dDurak) return;
    if(performance.now() < sakin || mesgul()){ hazirZ = setTimeout(hazirYaz, 120); return; }
    hvYol = []; detayYaz(); detay.inert = true; detay.classList.add("hazir"); }
  function detayGoster(){ clearTimeout(hazirZ); detay.hidden = false; detay.inert = false; }
  function detayGizle(){ detay.hidden = true; detay.inert = true; }
  const yanEkran = () => matchMedia("(orientation:landscape) and (max-height:520px)").matches;
  const dYari = () => Math.round(innerHeight*0.56);
  function dKonum(y, anim){ dY = y; detay.style.transition = anim ? "" : "none"; detay.style.transform = `translate3d(0,${y.toFixed(1)}px,0)`; }
  // hayvan sayfaları (hayvan.js) ayrıntı levhasında üst üste açılır: "*" bütün hayvanlar, yoksa türün kimliği
  let hvYol = [];
  function hvYaz(){ const s = hvYol[hvYol.length-1]; $("#detay-olc").hidden = !!s; if(!s) return false; hazirK = null; detayIc.innerHTML = s.ad === "*" ? HV.dizin() : s.ad === "insan" ? IN.sayfa() : s.ad === "ilktarim" ? IN.tarimSayfa() : /^merkez-/.test(s.ad) ? IN.merkezSayfa(s.ad.slice(7)) : /^halk-/.test(s.ad) ? IN.halk(+s.ad.slice(5)) : HV.tur(s.ad);
    if(s.ara || s.suz){ $("#hv-ara").value = s.ara || ""; if(s.suz) for(const b of detayIc.querySelectorAll("[data-hvsuz]")) b.setAttribute("aria-checked", String(b.dataset.hvsuz === s.suz)); HV.suz(detayIc); }
    if(s.ad !== "*" && !/^(insan|ilktarim)$|^(halk|merkez)-/.test(s.ad)) HV.kucukHarita(detayIc, s.ad); detayIc.scrollTop = s.ust || 0; return true; }
  let hvUst = 0;
  const hvSakla = () => { const s = hvYol[hvYol.length-1], a = $("#hv-ara"); if(!s) hvUst = detayIc.scrollTop; else { s.ust = detayIc.scrollTop; if(a){ s.ara = a.value; s.suz = detayIc.querySelector('[data-hvsuz][aria-checked="true"]').dataset.hvsuz; } } };
  function hvAc(ad){ const l = acikLevha(); if(l) levhaKapat(l, false);
    if(dDurak) hvSakla(); hvYol.push({ad}); const yeni = !dDurak; if(yeni){ detayGoster(); if(!yanEkran()) dKonum(detay.offsetHeight + 40, false); }
    hvYaz(); if(yeni){ detay.getBoundingClientRect(); sakin = performance.now() + KAYMA; } detayDurak("tam"); cagriYerlestir(); gecmisIt(); }
  function hvGeri(){ hvYol.pop(); if(hvYol.length) hvYaz(); else if(sec === null) detayKapat(); else { detayYaz(); detayIc.scrollTop = hvUst; } }
  function detayYaz(){ if(hvYaz()) return; hazirK = hazirAnahtar(); const ust = detayIc.scrollTop;
    detayIc.innerHTML = D.land[sec] ? karaDetay() : denizDetay();
    (detayIc.querySelector(".hv-yer") || detayIc.querySelector(".d-bas")).insertAdjacentHTML("afterend", `<button class="gok-buradan"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>Buradan göğe bak<small>üç ay, gece ve gündüz</small></button><button class="gok-buradan tut-buradan"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="13.6" cy="10.6" r="6"/></svg>Tutulma yolları<small>gölge haritada</small></button>`);
    detayIc.scrollTop = ust; }
  function detayDurak(d, anim = true){
    dDurak = d; detay.dataset.durak = d;
    if(yanEkran()){ detay.style.transform = ""; yerOlc(); return; }
    dKonum(d === "tam" ? 0 : detay.offsetHeight - dYari(), anim);
    if(d !== "tam") detayIc.scrollTop = 0;
    yerOlc(); }
  function detayAc(){ if(sec === null) return; hvYol = [];
    for(const l of levhalar) if(!l.hidden) levhaKapat(l, false);
    const yeni = !dDurak; detayGoster();
    if(yeni && !yanEkran()) dKonum(detay.offsetHeight + 40, false);
    if(!yeni || hazirK !== hazirAnahtar()) detayYaz();
    if(yeni){ $("#detay-olc").hidden = false; detay.getBoundingClientRect(); sakin = performance.now() + KAYMA; }
    detayDurak("yari"); cagriYerlestir(); noktayiGoster(yeni ? KAYMA : 220); gecmisIt(); }
  function detayKapat(anim = true){ if(!dDurak) return; dDurak = null; hvYol = []; delete detay.dataset.durak;
    if(yanEkran() || !anim) detayGizle(); else { dKonum(detay.offsetHeight + 40, true); sakin = performance.now() + KAYMA; setTimeout(() => { if(!dDurak) detayGizle(); }, KAYMA); }
    yerOlc(); cagriYerlestir(); hazirla(); }
  $("#detay-kapat").addEventListener("click", () => detayKapat());
  { let bas = null, tasindi = false, sonY = 0, sonT = 0, hiz = 0;
    detay.addEventListener("pointerdown", e => { if(yanEkran() || e.target.closest("button, .klim-svg, summary")) return;
      if(dDurak === "tam" && !e.target.closest(".tutamak, .d-bas")) return;
      bas = {y: e.clientY, y0: dY}; tasindi = false; sonY = e.clientY; sonT = performance.now(); hiz = 0; });
    detay.addEventListener("pointermove", e => { if(!bas) return; const dy = e.clientY - bas.y;
      if(!tasindi && Math.abs(dy) > 6){ tasindi = true; try{ detay.setPointerCapture(e.pointerId); }catch(_){} }
      if(!tasindi) return;
      const t = performance.now(); hiz = (e.clientY - sonY)/Math.max(8, t - sonT); sonY = e.clientY; sonT = t;
      const y = bas.y0 + dy; dKonum(y < 0 ? y/4 : y, false); });
    const birak = () => { if(!bas) return; bas = null;
      if(!tasindi){ return; }
      const H = detay.offsetHeight, yari = H - dYari(), hedefler = [[0, "tam"], [yari, "yari"], [H, "kapat"]];
      let d = hedefler.reduce((a, b) => Math.abs(b[0] - dY) < Math.abs(a[0] - dY) ? b : a)[1];
      if(hiz > 0.5) d = dDurak === "tam" && dY < yari ? "yari" : "kapat"; else if(hiz < -0.5) d = "tam";
      d === "kapat" ? detayKapat() : detayDurak(d); };
    detay.addEventListener("pointerup", birak); detay.addEventListener("pointercancel", birak);
    detay.querySelector(".tutamak").addEventListener("click", () => { if(!tasindi) detayDurak(dDurak === "tam" ? "yari" : "tam"); }); }

  /* Klimagramda ay secimi: parmak grafigin ustunde yatay kaydirilinca ya da bir aya
     dokununca o ayin degerleri ustte yazar. Yalniz kartin icinde; haritanin ayi
     degismez (katman yillik olabilir). touch-action pan-y: dikey kaydirma kartin. */
  let klimV = null, klimAy = -1, klimTut = null;
  function klimSec(e){ const kutu = detayIc.querySelector(".klim-svg"); if(!kutu || !klimV) return;
    const r = kutu.getBoundingClientRect(), k = r.width/KLIM.w, x = (e.clientX - r.left)/k;
    const m = Math.max(0, Math.min(11, Math.floor((x - KLIM.sol)/((KLIM.w - KLIM.sol - KLIM.sag)/12))));
    if(m === klimAy) return; klimAy = m;
    kutu.innerHTML = klimagram(klimV, m); detayIc.querySelector(".klim-oku").innerHTML = klimOku(klimV, m); }
  detayIc.addEventListener("pointerdown", e => { if(!e.target.closest(".klim-svg")) return; klimTut = e.pointerId;
    try{ e.target.closest(".klim-svg").setPointerCapture(e.pointerId); }catch(_){} klimSec(e); });
  detayIc.addEventListener("pointermove", e => { if(klimTut === e.pointerId) klimSec(e); });
  for(const t of ["pointerup", "pointercancel"]) detayIc.addEventListener(t, e => { if(klimTut === e.pointerId) klimTut = null; });


  /* --- geçiş: katman ya da ay değişirken eski görüntü üstte kalıp sönümlenir (çapraz geçiş).
     Fotoğraf çizimle aynı görevde alınır (tampon korunmuyor). Ay oynatmada aylar akarak geçer. --- */
  const gecisCv = $("#gecis"), gecisC = gecisCv.getContext("2d"); let gecisZ = 0;
  const azHareket = matchMedia("(prefers-reduced-motion: reduce)");
  function fotoAl(sure){ if(azHareket.matches || kirli && !gecisCv.hidden) return;
    if(gecisCv.width !== canvas.width || gecisCv.height !== canvas.height){ gecisCv.width = canvas.width; gecisCv.height = canvas.height; }
    sinirla(); haritaCiz(); gecisC.clearRect(0, 0, gecisCv.width, gecisCv.height); gecisC.drawImage(canvas, 0, 0);
    gecisCv.style.transition = "none"; gecisCv.style.opacity = "1"; gecisCv.hidden = false;
    requestAnimationFrame(() => requestAnimationFrame(() => { gecisCv.style.transition = `opacity ${sure}ms cubic-bezier(.4,0,.2,1)`; gecisCv.style.opacity = "0"; }));
    clearTimeout(gecisZ); gecisZ = setTimeout(() => { gecisCv.hidden = true; }, sure + 80); }

  /* --- serbest alan: başlığın altı, kadranın (ya da açık levhanın) üstü --- */
  function yerOlc(){
    // yatayda başlık yalnız sol üst köşeyi örter: harita bütün yüksekliği kullanır
    yer.ust = yanEkran() ? $("#hud-ad").getBoundingClientRect().bottom * 0.5 : $("#hud").getBoundingClientRect().bottom + 4;
    let alt = $("#alt").getBoundingClientRect().top;
    const l = acikLevha(); if(l) alt = Math.min(alt, innerHeight - l.offsetHeight);
    yer.sag = 0;
    if(dDurak){ if(yanEkran()) yer.sag = detay.offsetWidth; else alt = Math.min(alt, innerHeight - (dDurak === "tam" ? detay.offsetHeight : dYari())); }
    yer.alt = alt;
    document.documentElement.style.setProperty("--alt-h", (innerHeight - $("#alt").getBoundingClientRect().top) + "px");
    ciz(); }

  /* --- atalet ve geçiş: kaydırma parmak kalkınca yavaşlayarak sürer (zaman sabiti 325 ms);
     çift dokunma, kıtaya dönme ve noktayı gösterme kısa bir geçişle (220 ms, yavaşlayan). --- */
  let akis = null;
  // Süre ekranın kare saatinden (z) alınır, o anki saatten değil: kare içindeki gecikme adımı kısaltıp uzatıyor, harita
  // sekiyordu; bırakınca ilk adım da yarım kalıyordu (29 Aralık, sahibi: "geride kalıyor sonra geliyor gibi")
  function akisAdim(z, dz){
    if(!akis) return;
    if(akis.tur === "atalet"){ const dt = Math.min(40, dz);
      const k = Math.exp(-dt/325); ox += akis.vx*dt; oy += akis.vy*dt; akis.vx *= k; akis.vy *= k;
      const ox0 = ox, oy0 = oy; sinirla(); if(Math.abs(ox - ox0) > 0.5) akis.vx = 0; if(Math.abs(oy - oy0) > 0.5) akis.vy = 0;
      if(Math.hypot(akis.vx, akis.vy) < 0.02) akis = null; ciz(); return; }
    if(akis.t0 === null) akis.t0 = z - Math.min(40, dz);
    const u = Math.min(1, (z - akis.t0)/akis.sure), e = 1 - Math.pow(1 - u, 3);
    olcek = akis.o0*Math.pow(akis.o1/akis.o0, e); ox = akis.x0 + (akis.x1 - akis.x0)*e; oy = akis.y0 + (akis.y1 - akis.y0)*e;
    if(akis.p){ const k = olcek/akis.o0; ox = akis.p.x - (akis.p.x - akis.x0)*k; oy = akis.p.y - (akis.p.y - akis.y0)*k; }
    if(u >= 1) akis = null; ciz(); }
  function gec(x1, y1, o1, p, sure = 220){ akis = {tur: "gecis", t0: null, sure, x0: ox, y0: oy, o0: olcek, x1, y1, o1, p}; ciz(); }
  function yakinlasGecis(px, py, f){ const o1 = Math.max(sigOlcek*0.7, Math.min(sigOlcek*48, olcek*f)); gec(0, 0, o1, {x: px, y: py}); }
  function kitayaDon(){ const k = {ox, oy, olcek}; sigdir(); const h = {ox, oy, olcek}; ox = k.ox; oy = k.oy; olcek = k.olcek; gec(h.ox, h.oy, h.olcek); }
  // seçili nokta serbest alanın dışında kaldıysa ortasına kaydır
  function noktayiGoster(sure){ if(sec === null) return; const n = secN || hucreMerkez(sec), g = gorunen(), x = ekranX(n.lon), y = ekranY(n.lat);
    const pay = 40; if(x > pay && x < g.w - pay && y > g.ust + pay + cagriBoy[1] && y < g.alt - pay) return;
    gec(ox + (g.w/2 - x), oy + ((g.ust + g.alt)/2 - y), olcek, null, sure); }
  // her çizimden sonra: balon, kıtaya dön düğmesi
  const ortala = $("#ortala"); let ortalaGor = false;
  function cerceveDegisti(){ cagriYerlestir();
    const g = gorunen(), cx = ox + (KUTU.x0 + KUTU.w/2)*olcek, cy = oy + (KUTU.y0 + KUTU.h/2)*olcek;
    const uzak = Math.abs(Math.log(olcek/sigOlcek)) > 0.35 || Math.abs(cx - g.w/2) > g.w*0.3 || Math.abs(cy - (g.ust + g.alt)/2) > (g.alt - g.ust)*0.3;
    if(uzak !== ortalaGor){ ortalaGor = uzak; ortala.classList.toggle("gorunur", uzak); } }
  ortala.addEventListener("click", kitayaDon);

  /* --- ölçüm (4 Aralık, sahibi: "ölçüm aracı koyalım… alan ve mesafe"; "önerdiğin gibi yap") ---
     Ölçüm bir kip: cetvel düğmesi (sağ üst) ya da ayrıntı kartında "Buradan ölç" açar. Kipte
     dokunuş nokta koyar (Fulcrum'un yolu), nokta sürüklenince taşınır ve büyüteç açılır (ince seçimle
     aynı büyüteç), uzun basış parmağın altına nokta koyup büyüteçle sürükletir; çift dokunuş yine
     yakınlaştırır. İlk noktaya dokununca (3+ nokta) alan kapanır. Kaydırma ve iki parmak aynı.
     Hesap küre üstünde: harita eşit dereceli (60°K'de bir derece boylam ekvatordakinin yarısı), ekrandan
     ölçmek %50'ye varan hata verirdi. Mesafe büyük daire, yarıçap verideki radius_km; alan büyük daire
     kenarlı küresel çokgen, yelpaze üçgenlerinin işaretli fazlası (Van Oosterom ve Strackee 1983;
     Dünyam küre sayıldığı için kesin). Parçalar ekranda büyük daire yayı olarak çizilir.
     Kart atlasa özgü: yolda yükseklik profili (denizde derinlik) ve Köppen şeridi, alanda kara payı, ilk üç
     sınıf, yağış, sıcaklık, en yüksek nokta; Türkiye ile karşılaştırma. */
  const RKM = D.J.data.radius_km || 6371, RAD = Math.PI/180;
  const olcSvg = $("#olc"), olcKart = $("#olc-kart"), olcAc = $("#olc-ac");
  let olc = null, olcSur = null, olcHesapZ = 0;
  let tut = null, tutAcik = false;   // tutulma yolu kipi (aşağıda)
  const vek = n => { const a = n.lat*RAD, b = n.lon*RAD; return [Math.cos(a)*Math.cos(b), Math.cos(a)*Math.sin(b), Math.sin(a)]; };
  const vNok = v => ({lat: Math.asin(Math.max(-1, Math.min(1, v[2])))/RAD, lon: Math.atan2(v[1], v[0])/RAD});
  const vIc = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
  const vCap = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const vAci = (a, b) => Math.atan2(Math.hypot(...vCap(a, b)), vIc(a, b));
  const kmArasi = (p, q) => vAci(vek(p), vek(q))*RKM;
  function yay(p, q, adim = 0.5){   // büyük daire üstünde noktalar (derece adım)
    const a = vek(p), b = vek(q), w = vAci(a, b), n = Math.max(1, Math.ceil(w/RAD/adim)), s = Math.sin(w), out = [];
    for(let i=0;i<=n;i++){ const t = i/n; if(s < 1e-9){ out.push(p); continue; }
      const k1 = Math.sin((1-t)*w)/s, k2 = Math.sin(t*w)/s;
      out.push(vNok([a[0]*k1 + b[0]*k2, a[1]*k1 + b[1]*k2, a[2]*k1 + b[2]*k2])); }
    return out; }
  function kureAlan(N){ const v = N.map(vek); let E = 0;
    for(let i=1;i<v.length-1;i++){ const a = v[0], b = v[i], c = v[i+1];
      E += 2*Math.atan2(vIc(a, vCap(b, c)), 1 + vIc(a, b) + vIc(b, c) + vIc(c, a)); }
    return Math.abs(E)*RKM*RKM; }
  const kenarlar = () => { const n = olc.n, k = []; for(let i=0;i<n.length-1;i++) k.push([n[i], n[i+1]]); if(olc.kapali && n.length > 2) k.push([n[n.length-1], n[0]]); return k; };
  const kmYaz = v => v < 10 ? `${r1(v)} km` : `${bin(v)} km`;
  const TR_KM2 = 783562, IST_ANK_KM = 351;   // Türkiye yüzölçümü; İstanbul-Ankara kuş uçuşu (büyük daire)

  function olcCiz(){
    // SVG öğesinde "hidden" özelliği yok (yalnız HTML'de): öznitelikle
    if(!olc){ if(!olcSvg.hasAttribute("hidden")){ olcSvg.setAttribute("hidden", ""); olcSvg.innerHTML = ""; } return; }
    olcSvg.removeAttribute("hidden");
    const xy = n => `${ekranX(n.lon).toFixed(1)},${ekranY(n.lat).toFixed(1)}`;
    let d = "", ic = "", yazi = "";
    for(const [p, q] of kenarlar()){ const y = yay(p, q); d += "M" + y.map(xy).join("L"); }
    if(olc.kapali && olc.n.length > 2){ const t = []; for(const [p, q] of kenarlar()) t.push(...yay(p, q)); ic = `<path class="ic" d="M${t.map(xy).join("L")}Z"/>`; }
    const k = kenarlar();
    if(k.length <= 14) for(const [p, q] of k){ const x1 = ekranX(p.lon), y1 = ekranY(p.lat), x2 = ekranX(q.lon), y2 = ekranY(q.lat);
      if(Math.hypot(x2-x1, y2-y1) > 70){ const t = vek(p).map((v, i) => v + vek(q)[i]), L = Math.hypot(...t) || 1, o = vNok(t.map(v => v/L));
        yazi += `<text x="${ekranX(o.lon).toFixed(1)}" y="${(ekranY(o.lat) - 7).toFixed(1)}">${kmYaz(kmArasi(p, q))}</text>`; } }
    const daire = olc.n.map((n, i) => `<circle class="${i === 0 && !olc.kapali && olc.n.length > 2 ? "ilk" : ""}" cx="${ekranX(n.lon).toFixed(1)}" cy="${ekranY(n.lat).toFixed(1)}" r="${olcSur && olcSur.i === i ? 8 : 6.5}"/>`).join("");
    olcSvg.innerHTML = ic + (d ? `<path class="golge" d="${d}"/><path class="yol" d="${d}"/>` : "") + yazi + daire;
    if(olcSur && olc.n[olcSur.i]) buyutecCiz(olc.n[olcSur.i]);
  }

  // örnekleme: noktada yükseklik (karada ince yükseklik, denizde derinlik eksi), Köppen kodu, kara mı
  function derinlikOku(n){ const im = resimler.derinlik; if(!im) return null;
    const x = Math.floor((n.lon-B[0])/(B[2]-B[0])*im.naturalWidth), y = Math.floor((B[3]-n.lat)/(B[3]-B[1])*im.naturalHeight);
    if(x < 0 || y < 0 || x >= im.naturalWidth || y >= im.naturalHeight) return null;
    const v = (derDizi ? derDizi[y*im.naturalWidth + x] : pikselOku(im, x, y)[0])/255; return -v*v*7000; }
  function ornek(n){ const b = inceBilgi(n); if(!b) return {kara: false, m: null, kod: null};
    return {kara: b.kara, kod: b.kara ? b.kod : null, m: b.kara ? b.m : derinlikOku(n)}; }

  function yolOzet(){ const k = kenarlar(), top = k.reduce((s, [p, q]) => s + kmArasi(p, q), 0);
    if(top <= 0) return "";
    const N = 140, S = [];
    // yol boyunca eşit aralıklı örnekler
    let kalan = 0; const adim = top/N;
    for(const [p, q] of k){ const L = kmArasi(p, q), a = vek(p), b = vek(q), w = L/RKM, s = Math.sin(w);
      for(let d = kalan; d <= L + 1e-9; d += adim){ const t = L ? d/L : 0, k1 = s < 1e-9 ? 1-t : Math.sin((1-t)*w)/s, k2 = s < 1e-9 ? t : Math.sin(t*w)/s;
        S.push(ornek(vNok([a[0]*k1+b[0]*k2, a[1]*k1+b[1]*k2, a[2]*k1+b[2]*k2]))); }
      kalan = (kalan - L) % adim; if(kalan < 0) kalan += adim; }
    const m = S.map(o => o.m == null ? 0 : o.m), kara = S.filter(o => o.kara).length/S.length;
    let enY = -1e9, cik = 0, inis = 0; S.forEach((o, i) => { if(o.kara && o.m > enY) enY = o.m;
      if(i && o.kara && S[i-1].kara){ const dz = o.m - S[i-1].m; if(dz > 0) cik += dz; else inis -= dz; } });
    const lo = Math.min(0, ...m), hi = Math.max(100, ...m), W2 = 300, H2 = 84, x = i => (i/(m.length-1)*W2).toFixed(1), y = v => (H2 - 4 - (v - lo)/(hi - lo)*(H2 - 10)).toFixed(1);
    const yer = `M0,${y(0)}H${W2}`;
    const prof = `<svg viewBox="0 0 ${W2} ${H2}" preserveAspectRatio="none"><path d="${yer}" stroke="rgba(255,255,255,.18)" stroke-width="1" fill="none"/>`
      + `<path d="M0,${H2}L${m.map((v, i) => `${x(i)},${y(v)}`).join("L")}L${W2},${H2}Z" fill="rgba(140,165,120,.55)"/>`
      + `<path d="M${m.map((v, i) => `${x(i)},${y(v)}`).join("L")}" stroke="#e6e8e8" stroke-width="1.4" fill="none" vector-effect="non-scaling-stroke"/></svg>`;
    const serit = `<div class="serit">${S.map(o => `<i style="flex:1;background:${o.kara ? (KPAL[o.kod] || "#777") : "#1b3640"}"></i>`).join("")}</div>`;
    const kat = top/IST_ANK_KM;
    return prof + serit + `<div class="satir2"><span>${kara > 0 ? `en yüksek ${bin(enY)} m` : "tamamı deniz"}</span>`
      + (cik > 0 ? `<span>çıkış ${bin(cik)} m · iniş ${bin(inis)} m</span>` : "") + `<span>kara %${r0(kara*100)}</span></div>`
      + `<p class="not">Profil karada yükseklik, denizde derinlik; şerit Köppen sınıfı. ${kat >= 0.2 && kat < 40 ? `İstanbul-Ankara kuş uçuşunun (351 km) ${r1(kat)} katı.` : ""}</p>`; }

  function alanOzet(A){ const n = olc.n; let la0 = 90, la1 = -90, lo0 = 180, lo1 = -180;
    for(const p of n){ la0 = Math.min(la0, p.lat); la1 = Math.max(la1, p.lat); lo0 = Math.min(lo0, p.lon); lo1 = Math.max(lo1, p.lon); }
    // kutuda düzenli ızgara (~900 örnek), içerde mi: enlem-boylam düzleminde ışın (kenarlar yoğunlaştırılmış)
    const halka = []; for(const [p, q] of kenarlar()) halka.push(...yay(p, q, 0.25));
    const icinde = (x, y) => { let c = false; for(let i=0, j=halka.length-1; i<halka.length; j=i++){ const a = halka[i], b = halka[j];
      if((a.lat > y) !== (b.lat > y) && x < (b.lon-a.lon)*(y-a.lat)/(b.lat-a.lat) + a.lon) c = !c; } return c; };
    const nx = 36, ny = 26, say = {}; let w = 0, wk = 0, wp = 0, wt = 0, wkI = 0, enY = -1e9;
    for(let iy=0; iy<ny; iy++) for(let ix=0; ix<nx; ix++){
      const p = {lon: lo0 + (ix+0.5)/nx*(lo1-lo0), lat: la0 + (iy+0.5)/ny*(la1-la0)}; if(!icinde(p.lon, p.lat)) continue;
      const a = Math.cos(p.lat*RAD); w += a; const o = ornek(p); if(!o.kara) continue;
      wk += a; if(o.kod) say[o.kod] = (say[o.kod] || 0) + a; if(o.m != null && o.m > enY) enY = o.m;
      const i = hucreAl(p); if(i !== null && D.karaSira[i] !== undefined && D.karaSira[i] >= 0){ const c = noktaIklim(i, p); wp += c.top*a; wt += c.ort*a; wkI += a; } }
    if(!w) return "";
    const ilk = Object.entries(say).sort((a, b) => b[1] - a[1]).slice(0, 3);
    const tr = A/TR_KM2;
    return `<div class="satir2"><span>kara %${r0(wk/w*100)}</span>${ilk.map(([k, v]) => `<span><i style="background:${KPAL[k] || "#888"}"></i>${k} %${r0(v/wk*100)}</span>`).join("")}</div>`
      + (wkI ? `<div class="satir2"><span>yağış ${bin(wp/wkI)} mm/yıl</span><span>ortalama ${r1(wt/wkI)} °C</span>${enY > -1e8 ? `<span>en yüksek ${bin(enY)} m</span>` : ""}</div>` : "")
      + `<p class="not">Türkiye'nin (783.562 km²) ${tr >= 0.1 ? r1(tr) : virgul(tr.toFixed(3))} katı. Paylar kara alanına göre.</p>`; }

  function olcKartYaz(){ if(!olc) return;
    const n = olc.n, k = kenarlar(), top = k.reduce((s, [p, q]) => s + kmArasi(p, q), 0), sek = $("#olc-sekil");
    $("#olc-geri").disabled = !n.length; $("#olc-temizle").disabled = !n.length;
    sek.hidden = n.length < 3; sek.textContent = olc.kapali ? "Yola çevir" : "Alanı kapat";
    const deg = $("#olc-deger"), alt = $("#olc-alt"), ic = $("#olc-ic");
    if(n.length < 2){ deg.textContent = n.length ? "1 nokta" : "Ölçüm";
      alt.textContent = "Haritaya dokunarak nokta koy. Noktayı sürükle (büyüteç açılır); ilk noktaya dokununca alan kapanır."; ic.innerHTML = ""; return; }
    if(olc.kapali){ const A = kureAlan(n); deg.textContent = `${bin(A)} km²`; alt.textContent = `çevre ${kmYaz(top)} · ${n.length} köşe`; }
    else { deg.textContent = kmYaz(top); alt.textContent = `${n.length} nokta · büyük daire üstünde`; }
    clearTimeout(olcHesapZ);
    olcHesapZ = setTimeout(() => { if(!olc) return; ic.innerHTML = olc.kapali ? alanOzet(kureAlan(olc.n)) : yolOzet(); }, olcSur ? 400 : 60); }

  function olcBasla(ilk){ gocBitir(false); tutBitir(); if(sec !== null) secimKapat(); if(dDurak) detayKapat();
    const l = acikLevha(); if(l) levhaKapat(l);
    olc = {n: ilk ? [ilk] : [], kapali: false}; olcSur = null;
    document.body.classList.add("olcum"); olcAc.setAttribute("aria-pressed", "true"); olcKart.hidden = false;
    olcKartYaz(); ciz(); gecmisIt(); }
  function olcBitir(){ olc = null; olcSur = null; buyEl.hidden = true; document.body.classList.remove("olcum");
    olcAc.setAttribute("aria-pressed", "false"); olcKart.hidden = true; ciz(); }
  olcAc.addEventListener("click", () => olc ? olcBitir() : olcBasla(null));
  $("#olc-kapat").addEventListener("click", olcBitir);
  $("#olc-geri").addEventListener("click", () => { if(!olc) return; if(olc.kapali) olc.kapali = false; else olc.n.pop(); olcKartYaz(); ciz(); });
  $("#olc-temizle").addEventListener("click", () => { if(!olc) return; olc.n = []; olc.kapali = false; olcKartYaz(); ciz(); });
  $("#olc-sekil").addEventListener("click", () => { if(!olc || olc.n.length < 3) return; olc.kapali = !olc.kapali; olcKartYaz(); ciz(); });
  $("#detay-olc").addEventListener("click", e => { e.stopPropagation(); const n = secN || (sec !== null ? hucreMerkez(sec) : null); olcBasla(n); });
  // haritada noktaya en yakın köşe (ekranda 24 px içinde)
  const olcKose = q => { if(!olc) return -1; let en = -1, ed = 24;
    olc.n.forEach((n, i) => { const d = Math.hypot(ekranX(n.lon) - q.x, ekranY(n.lat) - q.y); if(d < ed){ ed = d; en = i; } }); return en; };
  function olcDokun(q){   // kısa dokunuş: ilk köşe kapatır, başka köşe bir şey yapmaz, boş yer nokta ekler
    const i = olcKose(q);
    let ne = false;
    if(i === 0 && olc.n.length > 2 && !olc.kapali){ olc.kapali = true; ne = "kapat"; }
    else if(i < 0){ olc.n.push(noktaAl(q.x, q.y)); ne = "ekle"; }
    if(ne){ olcKartYaz(); ciz(); } return ne; }

  /* --- dokunma: tek parmak kaydır (atalet), iki parmak yakınlaştır, dokun = nokta seç,
     çift dokun = yakınlaş, halkayı sürükle ya da uzun bas = ince seçim (büyüteç) --- */
  const ptr = new Map(); let g0 = null, dokun = null, sonDokun = null, izler = [];
  const harita = $("#harita");
  const yerel = e => ({x: e.clientX, y: e.clientY});   // #harita ekranın tamamı (position:fixed;inset:0)
  function hareketBasla(){ const p = [...ptr.values()]; g0 = {ox, oy, olcek, p:p.map(q=>({...q}))};
    if(p.length>=2){ g0.orta = {x:(p[0].x+p[1].x)/2, y:(p[0].y+p[1].y)/2}; g0.d = Math.hypot(p[0].x-p[1].x, p[0].y-p[1].y)||1; } }
  function yakinlas(px, py, f){ const once = olcek; olcek *= f; sinirla(); const k = olcek/once;
    ox = px-(px-ox)*k; oy = py-(py-oy)*k; ciz(); }
  harita.addEventListener("pointerdown", e => { try{ harita.setPointerCapture(e.pointerId); }catch(_){}
    akis = null; ptr.set(e.pointerId, yerel(e)); hareketBasla(); izler = [{...yerel(e), t: e.timeStamp}];
    dokun = ptr.size===1 ? {...yerel(e), t:performance.now()} : null;
    clearTimeout(uzunZ); if(ince && ince.tur === "uzun"){ ince = null; buyEl.hidden = true; }
    // ölçüm: köşeye dokunup sürükleme (harita kaymaz, büyüteç); uzun basış parmağın altına köşe koyar
    if(olc && dokun){ const q = yerel(e), i = olcKose(q);
      if(i >= 0){ olcSur = {i, id: e.pointerId, dx: ekranX(olc.n[i].lon) - q.x, dy: ekranY(olc.n[i].lat) - q.y, x: q.x, y: q.y, t: performance.now(), oynadi: false, eski: {...olc.n[i]}}; dokun = null; return; }
      const id = e.pointerId;
      uzunZ = setTimeout(() => { if(!dokun || ptr.size !== 1 || !olc) return; dokun = null;
        if(navigator.vibrate) try{ navigator.vibrate(8); }catch(_){}
        olc.n.push(noktaAl(q.x, q.y)); olcSur = {i: olc.n.length - 1, id, dx: 0, dy: 0}; olcKartYaz(); ciz(); }, 300);
      return; }
    // halkaya dokunup sürükleme: seçimi ince ayarla (harita kaymaz)
    if(dokun && sec !== null && !dDurak){ const n = secN || hucreMerkez(sec), q = yerel(e);
      if(Math.hypot(q.x - ekranX(n.lon), q.y - ekranY(n.lat)) < 26){ ince = {tur: "halka", id: e.pointerId, dx: ekranX(n.lon) - q.x, dy: ekranY(n.lat) - q.y}; dokun = null; return; } }
    if(dokun && !tutAcik && !goc){ const q0 = {x: dokun.x, y: dokun.y}, id = e.pointerId;
      uzunZ = setTimeout(() => { if(!dokun || ptr.size !== 1) return; dokun = null; ince = {tur: "uzun", id, dx: 0, dy: 0};
        if(navigator.vibrate) try{ navigator.vibrate(8); }catch(_){}
        inceGuncelle(q0.x, q0.y); }, 300); } });
  harita.addEventListener("pointermove", e => { if(!ptr.has(e.pointerId)) return; const q = yerel(e); ptr.set(e.pointerId, q);
    if(ince && ince.id === e.pointerId){ inceGuncelle(q.x + ince.dx, q.y + ince.dy); return; }
    if(olcSur && olcSur.id === e.pointerId && olc){ if(!olcSur.oynadi && Math.hypot(q.x - olcSur.x, q.y - olcSur.y) < 6) return;
      olcSur.oynadi = true; olc.n[olcSur.i] = noktaAl(q.x + olcSur.dx, q.y + olcSur.dy); olcKartYaz(); ciz(); return; }
    const p = [...ptr.values()];
    if(dokun && Math.hypot(p[0].x-dokun.x, p[0].y-dokun.y) > 8){ dokun = null; clearTimeout(uzunZ); }
    if(p.length===1 && g0.p.length===1){ ox = g0.ox+(p[0].x-g0.p[0].x); oy = g0.oy+(p[0].y-g0.p[0].y); ciz();
      // sınıra dayanınca fazlası unutulur: geri çekince harita hemen gelir
      const x0 = ox, y0 = oy; sinirla(); g0.ox += ox - x0; g0.oy += oy - y0;
      const t = e.timeStamp; izler.push({...q, t}); while(izler.length > 2 && t - izler[0].t > 70) izler.shift(); }
    else if(p.length>=2 && g0.orta){ const orta = {x:(p[0].x+p[1].x)/2, y:(p[0].y+p[1].y)/2}, d = Math.hypot(p[0].x-p[1].x, p[0].y-p[1].y);
      olcek = g0.olcek*d/g0.d; sinirla(); const k = olcek/g0.olcek;
      ox = orta.x-(g0.orta.x-g0.ox)*k; oy = orta.y-(g0.orta.y-g0.oy)*k; ciz(); izler = []; } });
  function birak(e){ if(!ptr.has(e.pointerId)) return; const q = ptr.get(e.pointerId), tek = ptr.size === 1; ptr.delete(e.pointerId); ciz();
    clearTimeout(uzunZ);
    if(ince && ince.id === e.pointerId){ inceBitir(); dokun = null; hareketBasla(); return; }
    if(olcSur && olcSur.id === e.pointerId){ const o = olcSur; olcSur = null; buyEl.hidden = true;
      // köşeye kısa dokunuş: ilk köşe alanı kapatır (sürükleme değil)
      if(!o.oynadi && e.type === "pointerup" && performance.now() - o.t < 350 && o.i === 0 && olc.n.length > 2 && !olc.kapali) olc.kapali = true;
      olcKartYaz(); ciz(); dokun = null; hareketBasla(); return; }
    if(dokun && e.type==="pointerup" && performance.now()-dokun.t < 350){ const now = performance.now();
      const l = acikLevha();
      if(l){ levhaKapat(l); sonDokun = null; }       // açık levha: ilk dokunuş yalnız kapatır
      else if(olc){
        if(sonDokun && now-sonDokun.t < 300 && Math.hypot(q.x-sonDokun.x, q.y-sonDokun.y) < 30){
          // çift dokunma: ilk dokunuşun eklediği nokta geri alınır, yakınlaşır
          if(sonDokun.olcNe === "ekle") olc.n.pop(); else if(sonDokun.olcNe === "kapat") olc.kapali = false;
          olcKartYaz(); yakinlasGecis(q.x, q.y, 2); sonDokun = null; }
        else sonDokun = {...q, t: now, olcNe: olcDokun(q)}; }
      else if(ulRota()){
        if(sonDokun && now-sonDokun.t < 300 && Math.hypot(q.x-sonDokun.x, q.y-sonDokun.y) < 30){
          // çift dokunma: ilk dokunuşun eklediği ya da kaldırdığı nokta geri, yakınlaşır
          const u = sonDokun.ul; if(u && u.ekle){ ulNok.pop(); ulCizilen = null; if(ulNok.length) ulHesapla(); else ulSifirla(); }
          else if(u && u.sil){ ulNok.splice(u.k, 0, u.sil); ulCizilen = null; ulHesapla(); }
          ulTazele(); yakinlasGecis(q.x, q.y, 2); sonDokun = null; }
        else { if(sec !== null) secimKapat(); sonDokun = {...q, t: now, ul: ulRotaDokun(q)}; } }
      else if(sonDokun && now-sonDokun.t < 300 && Math.hypot(q.x-sonDokun.x, q.y-sonDokun.y) < 30){
        // çift dokunma: ilk dokunuşun seçimi geri alınır, nokta etrafında yakınlaşır
        const o = sonDokun.once; sec = o.sec; secN = o.secN; secimYenile(); if(sec === null) cagri.hidden = true;
        yakinlasGecis(q.x, q.y, 2); sonDokun = null; }
      else if(halkAl(q)){ const h = halkAl(q); sonDokun = null; if(!dDurak && sec !== null) secimKapat(); hvAc("halk-" + h.n); }   // kart kapalıysa seçim kalkar: geri haritaya döner
      else { sonDokun = {...q, t:now, once:{sec, secN}};
        const n = noktaAl(q.x, q.y), i = hucreAl(n);
        if(goc) ; else if(tutAcik) tut.nokta(n); else if(i === null) secimKapat(); else { sec_(i, n); if(dDurak) noktayiGoster(); } } }
    else if(tek && izler.length >= 2 && e.type === "pointerup"){
      // atalet: son ~90 ms'nin hızı
      const a = izler[0], b = izler[izler.length-1], dt = b.t - a.t;
      if(dt > 10 && e.timeStamp - b.t < 60){ const vx = (b.x - a.x)/dt, vy = (b.y - a.y)/dt;
        if(Math.hypot(vx, vy) > 0.15) akis = {tur: "atalet", vx, vy}; } }
    dokun = null; izler = []; hareketBasla(); }
  harita.addEventListener("pointerup", birak); harita.addEventListener("pointercancel", birak);
  harita.addEventListener("wheel", e => { e.preventDefault(); akis = null; sonTeker = performance.now(); const q = yerel(e);
    yakinlas(q.x, q.y, Math.exp(-e.deltaY*(e.deltaMode===1 ? 16 : e.deltaMode===2 ? 400 : 1)*0.0015));
    clearTimeout(harita.tekerSon); harita.tekerSon = setTimeout(ciz, 170); }, {passive:false});

  /* --- gök kipi (23 Aralık): kendi dosyasında (gok.js), ilk açılışta yüklenir. Seçili noktadan, yoksa ekranın ortasından bakar. --- */
  const gokAcik = () => !!(window.Gok && window.Gok.acik()), gokDugme = $("#gok-ac");
  let gokYuk = null;
  const betik = ad => new Promise((ok, hata) => { const e = document.createElement("script"); e.src = ad; e.onload = ok; e.onerror = () => hata(Error(ad)); document.head.appendChild(e); });
  // düğmedeki ay: göğe son bakılan andaki büyük ay evresi
  function gokSimge(){ let e = {pay: .3, buyuyor: true}; try{ e = JSON.parse(localStorage.getItem("gok-evre")) || e; }catch(_){}
    const k = 2*e.pay - 1, r = 8.5; gokDugme.querySelector("path").setAttribute("d", `M12 ${12-r}A${r} ${r} 0 0 1 12 ${12+r}A${(Math.abs(k)*r).toFixed(2)} ${r} 0 0 ${k > 0 ? 1 : 0} 12 ${12-r}Z`); gokDugme.querySelector("path").setAttribute("transform", e.buyuyor ? "" : "rotate(180 12 12)"); }
  // kart açılınca ya da düğmeye basılır basılmaz arkada hazırlanır
  const gokHazirla = () => { if(!gokYuk) gokYuk = betik("gok_hesap.js").then(() => betik("gok.js")).then(() => window.Gok.hazirla()); return gokYuk; };
  async function gokAc(an){ const g = gorunen(), m = an && an.t !== undefined ? an : secN || noktaAl(g.w/2, (g.ust + g.alt)/2), lat = Math.max(-89, Math.min(89, m.lat)), lon = ((m.lon + 540) % 360) - 180, i = hucreAl({lat, lon});
    try { await gokHazirla();
      const l = acikLevha(); if(l) levhaKapat(l); akis = null;
      await window.Gok.ac({lat, lon, t: m.t, tur: m.tur, harita: (z, n, tur) => { window.Gok.kapat(); tutAc(z, n, tur); }, kara: i !== null && !!D.land[i], sinir: B, ust: D.doku && D.doku.yukseklik_ust}, e => { try{ localStorage.setItem("gok-evre", JSON.stringify(e)); }catch(_){} gokSimge(); ciz(); }); gecmisIt(); }
    catch(e){ console.error(e); gokYuk = null; bildir("Gök açılamadı: " + e.message); } }
  gokSimge(); gokDugme.addEventListener("click", () => gokAc()); gokDugme.addEventListener("pointerdown", () => gokHazirla().catch(() => { gokYuk = null; }));
  new MutationObserver(() => { if(!gokYuk && detayIc.childElementCount) setTimeout(() => gokHazirla().catch(() => { gokYuk = null; }), 600); }).observe(detayIc, {childList: true});
  detayIc.addEventListener("click", e => { const b = e.target.closest(".gok-buradan"); if(b) b.classList.contains("tut-buradan") ? tutAc() : gokAc(); });

  /* --- tutulma yolu (23 Aralık): tutulma.js, ilk kullanımda yüklenir. Kipte dokunuş bakılan yeri değiştirir. --- */
  const tutSvg = $("#tut"), tutKart = $("#tut-kart");
  async function tutAc(t, n, tur){ const p = n || secN || (sec !== null ? hucreMerkez(sec) : null), tamAn = t !== undefined;
    try { await gokHazirla(); if(!tut){ await betik("tutulma.js");
        tut = window.Tutulma.kur(window.Gok.hesap(), B, {svg: tutSvg, kart: tutKart, ciz, bildir, acik: () => tutAcik, gorunen: () => ({...gorunen(), alt: tutKart.offsetTop}), karaMi: n => { const i = hucreAl(n); return i !== null && !!D.land[i]; }, kapat: tutBitir,
          donusum: () => { const a = W*olcek/(B[2]-B[0]), b = H*olcek/(B[3]-B[1]); return {a, b, e: ox - B[0]*a, f: oy + B[3]*b}; },
          sigdir: () => { yer.alt = tutKart.getBoundingClientRect().top; yer.sag = 0; const g = {...gorunen(), w: canvas.clientWidth}, o1 = Math.max(sigOlcek*0.7, Math.min(g.w/KUTU.w, (g.alt - g.ust)/KUTU.h)*0.97);
            gec(g.w/2 - (KUTU.x0 + KUTU.w/2)*o1, (g.ust + g.alt)/2 - (KUTU.y0 + KUTU.h/2)*o1, o1); },
          goge: (q, z, tur) => gokAc({...q, t: z, tur})}); } }
    catch(e){ console.error(e); gokYuk = null; bildir("Tutulma yolu açılamadı: " + e.message); return; }
    if(olc) olcBitir(); if(sec !== null) secimKapat(); if(dDurak) detayKapat(); const l = acikLevha(); if(l) levhaKapat(l);
    if(!tamAn){ t = 0; try{ t = +localStorage.getItem("gok-an") || 0; }catch(_){} }
    tutAcik = true; document.body.classList.add("olcum", "tutulma"); tutKart.hidden = false; tutSvg.removeAttribute("hidden"); tut.ac(t, p, tamAn, tur); gecmisIt(); }
  function tutBitir(){ if(!tutAcik) return; tutAcik = false; tut.kapat(); tutSvg.setAttribute("hidden", ""); tutKart.hidden = true; document.body.classList.remove("olcum", "tutulma"); yerOlc(); ciz(); }

  /* --- göç haritası (24 Aralık): bir hayvanın 17 dönemi ve bugünü. Dönem dokusu ilk gösterildiğinde kurulur, kip kapanınca
     silinir. Kipte dokunuş bir yer seçmez; kapatınca hayvanın sayfasına dönülür. --- */
  const gocKart = $("#goc-kart"); let gocZ = null;
  detayIc.addEventListener("click", e => { if(!HV) return; const g = e.target.closest("[data-hvgoc]"), h = e.target.closest("[data-hv]"), z = e.target.closest("[data-hvsuz]"), r = e.target.closest("[data-hvgor]");
    if(r) return HV.gorsel(r);
    const ih = e.target.closest("[data-insanharita]");
    if(ih){ ayar.araziMod = "insan"; const q = ih.dataset.insanharita; ayar.insanOku = /^\d/.test(q) ? "halk" : /^merkez-/.test(q) ? "tarim" : q || "kisi"; if(sec !== null) secimKapat(); if(dDurak) detayKapat(); katmanSec("arazi");
      // bir halkın sayfasından: numarası görünen alanın ortasına gelir
      const h = /^merkez-/.test(q) ? IN.T.merkezler.find(x => x.id === q.slice(7)) : IN.HL.find(x => String(x.n) === q); if(h){ const g = gorunen(), o = Math.max(olcek, sigOlcek*2); gec(g.w/2 - (h.m[0]-B[0])/(B[2]-B[0])*W*o, (g.ust + g.alt)/2 - (B[3]-h.m[1])/(B[3]-B[1])*H*o, o);
        if(h.id) sec_(Math.floor((B[3]-h.m[1])/(B[3]-B[1])*H)*W + Math.floor((h.m[0]-B[0])/(B[2]-B[0])*W), {lon: h.m[0], lat: h.m[1]}); }   // merkez: adı balonda
      return; }
    if(g) gocAc(g.dataset.hvgoc, g.dataset.hvf); else if(h) hvAc(h.dataset.hv); else if(e.target.closest("[data-hvgeri]")) hvGeri();
    else if(z){ for(const b of detayIc.querySelectorAll("[data-hvsuz]")) b.setAttribute("aria-checked", String(b === z)); HV.suz(detayIc); } });
  detayIc.addEventListener("input", e => { if(e.target.id === "hv-ara") HV.suz(detayIc); });
  detayIc.addEventListener("keydown", e => { if(e.key === "Enter" && e.target.matches("figure[data-hv], li[data-hvgoc]")) e.target.click(); });
  async function gocAc(id, f){ if(!G) return bildir("Bu cihazda göç haritası çizilemiyor.");
    let V; try { V = await HV.goc(id); } catch(e){ console.error(e); return bildir("Göç verisi okunamadı. İlk açılışta internet gerekir."); }
    const once = {k: katman, d: donem, am: ayar.araziMod, yol: hvYol.map(s => ({...s})), sec, secN};
    if(olc) olcBitir(); tutBitir(); oynatDur(); if(sec !== null) secimKapat(); if(dDurak) detayKapat();
    goc = {V, f: f === undefined ? V.ilk : +f, once}; ayar.araziMod = "hayvan"; katmanSec("arazi");
    gocKart.innerHTML = HV.gocKart(V.t); gocKart.hidden = false; document.body.classList.add("olcum", "goc"); gocYaz(); gecmisIt();
    yer.alt = gocKart.getBoundingClientRect().top; yer.sag = 0; const g = {...gorunen(), w: canvas.clientWidth};
    // göl türünün yeri ülke ölçeğinde nokta kalır: harita türün göllerine yaklaşır (en az 8 derece)
    const kp = V.kutu ? (k => { const px = W/(B[2]-B[0]), py = H/(B[3]-B[1]), w = Math.max((k[2]-k[0])*1.15, 8)*px, h = Math.max((k[3]-k[1])*1.15, 8)*py; return {w, h, x0: ((k[0]+k[2])/2 - B[0])*px - w/2, y0: (B[3] - (k[1]+k[3])/2)*py - h/2}; })(V.kutu) : KUTU;
    const o1 = Math.max(sigOlcek*0.7, Math.min(g.w/kp.w, (g.alt - g.ust)/kp.h)*0.97); gec(g.w/2 - (kp.x0 + kp.w/2)*o1, (g.ust + g.alt)/2 - (kp.y0 + kp.h/2)*o1, o1); }
  function gocYaz(){ for(const b of gocKart.querySelectorAll("[data-gocf]")) b.setAttribute("aria-checked", String(+b.dataset.gocf === goc.f));
    $("#goc-yazi").textContent = goc.V.yazi(goc.f); $("#goc-olay").textContent = goc.V.olay(goc.f); hudYaz(); ciz(); }
  // dönem değişince eski harita yenisinin üstünde sönümlenir
  function gocGit(f){ if(f === goc.f) return; fotoAl(500); goc.f = f; gocYaz(); }
  function gocDur(){ clearInterval(gocZ); gocZ = null; const b = $("#goc-oynat"); if(b) b.setAttribute("aria-pressed", "false"); }
  function gocBitir(don = true){ if(!goc) return; gocDur(); const o = goc.once; goc = null; katImza = null; for(let f = 0; f <= HV.J.zaman.length; f++) G.sil("kat:goc|" + f);
    gocKart.hidden = true; document.body.classList.remove("olcum", "goc"); ayar.araziMod = o.am; katmanSec(o.k, o.d); yerOlc();
    if(don){ if(o.sec !== null){ sec = o.sec; secN = o.secN; cagriYaz(); } hvYol = o.yol.slice(0, -1); hvAc(o.yol[o.yol.length-1].ad); } ciz(); }
  gocKart.addEventListener("click", e => { if(!goc) return; const b = e.target.closest("[data-gocf]");
    if(e.target.closest("#goc-kapat")) return gocBitir();
    if(b){ gocDur(); gocGit(+b.dataset.gocf); }
    else if(e.target.closest("#goc-oynat")){ if(gocZ) return gocDur(); $("#goc-oynat").setAttribute("aria-pressed", "true"); gocGit(goc.f >= HV.J.zaman.length ? 0 : goc.f + 1);
      gocZ = setInterval(() => { if(goc.f >= HV.J.zaman.length) return gocDur(); gocGit(goc.f + 1); if(goc.f >= HV.J.zaman.length) gocDur(); }, 1500); } });

  /* --- geri tuşu: önce levha, sonra ayrıntı, sonra seçim kapanır --- */
  let itildi = false;
  function gecmisIt(){ if(!itildi){ history.pushState({atlasUst: 1}, ""); itildi = true; } }
  addEventListener("popstate", () => { itildi = false;
    if(gokAcik()){ window.Gok.geri(); gecmisIt(); return; }
    const l = acikLevha();
    if(l) levhaKapat(l); else if(dDurak && hvYol.length) hvGeri(); else if(dDurak) detayKapat(); else if(goc) gocBitir(); else if(tutAcik) tutBitir(); else if(olc) olcBitir(); else if(sec !== null) secimKapat();
    if(acikLevha() || dDurak || goc || tutAcik || olc || sec !== null) gecmisIt(); });
  addEventListener("keydown", e => {
    if(e.target.closest && e.target.closest("input, textarea")) return;
    if(gokAcik()){ if(e.key === "Escape") window.Gok.geri(); return; }
    const g = gorunen(), cx = g.w/2, cy = (g.ust + g.alt)/2, adim = 60;
    if(e.key === "Escape"){ const l = acikLevha(); if(l) levhaKapat(l); else if(dDurak && hvYol.length) hvGeri(); else if(dDurak) detayKapat(); else if(goc) gocBitir(); else if(tutAcik) tutBitir(); else if(olc) olcBitir(); else if(sec !== null) secimKapat(); }
    else if(e.key === "+" || e.key === "=") yakinlasGecis(cx, cy, 1.4);
    else if(e.key === "-") yakinlasGecis(cx, cy, 1/1.4);
    else if(e.key === "0") kitayaDon();
    else if(e.key === "ArrowLeft" && e.shiftKey || e.key === "[") { const i = KATMANLAR.indexOf(simdiki()); if(i > 0){ katmanAc(KATMANLAR[i-1]); kadranOrtala(true); } }
    else if(e.key === "ArrowRight" && e.shiftKey || e.key === "]") { const i = KATMANLAR.indexOf(simdiki()); if(i < KATMANLAR.length-1){ katmanAc(KATMANLAR[i+1]); kadranOrtala(true); } }
    else if(e.key.startsWith("Arrow")){ const d = {ArrowLeft:[adim,0], ArrowRight:[-adim,0], ArrowUp:[0,adim], ArrowDown:[0,-adim]}[e.key];
      gec(ox + d[0], oy + d[1], olcek, null, 140); }
    else return;
    e.preventDefault(); });
  addEventListener("resize", () => { boyut(); yerOlc(); if(dDurak) detayDurak(dDurak, false); sigdir(); kadranOrtala(false); });

  /* --- açılış --- */
  const pikselIstek = [];
  { const s = KATMANLAR.find(c => c.t === ayar.sonKatman); if(s && s.am) ayar.araziMod = s.am; katmanSec(s ? s.k : "iklim"); }
  boyut(); yerOlc(); sigdir(); kadranOrtala(false); requestAnimationFrame(kare);
  $("#yukleniyor").classList.add("bitti"); setTimeout(() => { $("#yukleniyor").hidden = true; }, 400);
  // boşta ısınma: ilk açılışları anlık yapan hesaplar sırayla, her biri ayrı boşta adımında
  { const isle = (ad, im) => () => im && katHazir(ad, im, false);
    dizile(resimler.doku, "doku", v => { dokuKod = v; }, true);
    if(resimler.yukseklik) dizile(resimler.yukseklik, "yuk", v => { yukDizi = v; }, true);
    if(resimler.derinlik) dizile(resimler.derinlik, "yuk", v => { derDizi = v; });
    const isler = [() => karAl(D), () => gunlukAl(D), () => gorAl("sicaklik", -1), () => gorAl("yagis", -1), () => gorAl("arazi", -1),
      () => gorAl("kar", -1), () => D.dol && gorAl("dolasim", -1), () => karHazirla(-1, false), () => D.tk && D.tk.tuval(), () => D.tk && D.tk.blokTuval && D.tk.blokTuval(), () => D.tk && D.tk.tabanTuval && D.tk.tabanTuval(),
      isle("bitki", BI), isle("bitki|y", resimler.bitkiYapi), isle("toprak", TP), isle("gorunum", GR), isle("gorunum|t", resimler.gorunumTur), isle("kaya|a", KY), isle("kaya|y", resimler.kayaYuzey), isle("maden", MD), isle("tarim|tarim_veri", TR), isle("hayvan|t", HY),
      isle("tarim|tarim_yagmur_veri", resimler.tarimYagmur), isle("hayvan|s", HV && resimler.hayvanTur), isle("insan", IN && resimler.insan), () => HV && HV.hazirla().catch(() => {}), () => HV && HV.dHazirla().catch(() => {}),
      isle("tarim|tarim_veri|s", resimler.tarimSistem), isle("tarim|tarim_veri|e", resimler.tarimEkin), isle("tarim|tarim_yagmur_veri|e", resimler.tarimYagmurEkin),

      ...[0,1,2,3,4,5,6,7,8,9,10,11].flatMap(m => [() => gorAl("sicaklik", m), () => gorAl("yagis", m)]),
      () => veriGorsel("bitki_veri"), () => veriGorsel("toprak_veri"), () => GR && veriGorsel("gorunum_veri"), () => KY && veriGorsel("kaya_veri"), () => MD && veriGorsel("maden_veri"), () => TH && veriGorsel("tehlike_veri"), () => TH && veriGorsel("tehlike_veri2"), () => TR && veriGorsel(tarimRes()[1]), () => veriGorsel("hayvan_veri"), () => IN && veriGorsel("insan_veri")];
    const bosta = window.requestIdleCallback || (f => setTimeout(() => f({timeRemaining: () => 8}), 60));
    const adim = dl => { while(isler.length && !mesgul() && dl.timeRemaining() > 4){ try{ isler.shift()(); }catch(_){} } if(isler.length) mesgul() ? setTimeout(() => bosta(adim), 200) : bosta(adim); };
    setTimeout(() => bosta(adim), 600); }
  window.__atlas = {D, veri: veriGorsel, kat: ad => katDizi[ad], isciVar: !!isci, durum: () => ({katman, donem, ox, oy, olcek, kayiyor: harekette(), sec, webgl: !!G, izole, detay: dDurak, araziMod: ayar.araziMod, uzak: uzak(), genel: genelUzak()}),
    piksel: (x, y) => new Promise(ok => { pikselIstek.push({x, y, ok}); ciz(); }), su: () => suSayac,
    // ulaşım denetimi: aynı Dijkstra, dilimsiz; data/ulasim.json denetim süreleriyle karşılaştırılır
    ulasim: {hazir: () => !!UL,
      sure: (arac, ay, kaynak, hedefler) => { let r = null; const g = ulDijkstra(arac, ay, kaynak, d => { r = hedefler.map(h => d[h]); }); while(!g.next().done); return r; },
      nokta: i => [UL.lon[i % UL.w], UL.lat[(i / UL.w) | 0]], sinif: (lon, lat) => { const i = ulHucre(lon, lat); return i < 0 ? -1 : UL.sinif[i]; }, cizgi: () => !ulCv.hidden, noktalar: () => ulNok.length, hucre: (lon, lat) => ulHucre(lon, lat), toplam: () => { const T = ulToplam(); return T && {gun: T.gun, km: T.km, ayak: T.ayak.map(y => y.gun), neden: T.ayak.map(y => y.neden)}; },
      kapali: ay => ulKapali(ay).length,
      ayak: (arac, ay, a, b) => { let r = null; const g = ulDijkstra(arac, ay, a, (d, o, oe) => { r = ulZincir(d, o, b, arac, ay, oe); }, b); while(!g.next().done); return r && r.gun; },
      rota: (arac, ay, a, b) => { let r = null; const g = ulDijkstra(arac, ay, a, (d, o, oe) => { r = ulZincir(d, o, b, arac, ay, oe); }, b); while(!g.next().done); return r; }}};
}

/* Klimagram (2 Aralik, arayuz yenileme 2. asama; sahibi B'yi secti): iki panel,
   ortak ay ekseni. Ustte sicaklik (cizgi aylik ortalama, bant gece ile gunduz),
   altta yagis cubuklari (beyaz kisim o ay yagan kar), ay adlarinin altinda kar
   ortusu seridi. Iki eksen tek alana bindirilmez: cift eksen okunmayi zorlastirir
   (Schwabish, PolicyViz 2022); Weather Spark da sicaklik ve yagisi ayirir.
   Kuraklik Walter-Lieth/Gaussen olcutuyle (yagis < 2 x sicaklik, yalniz 0 °C ustu
   aylar) iki paneli birden kesen "su acigi" golgesi; Koppen'in "kurak mevsim"
   tanimindan farkli oldugu icin adi bilerek baska (sahibi secti). Secili ay:
   kartta grafigin ustunde degerleri yazar (klimOku). V = {T, P, gun, kar, ortuAy}. */
const KLIM = {w: 360, sol: 34, sag: 8, tUst: 6, tH: 118, ara: 30, pH: 80};
const suAcigi = (T, P) => T.map((t, m) => t > 0 && P[m] < 2*t);
function klimagram(V, secili){
  const {T, P, gun, kar, ortuAy} = V, {w, sol, sag, tUst, tH, ara, pH} = KLIM, iw = w - sol - sag, bw = iw/12;
  const X = i => sol + (i + 0.5)*bw, f = v => v.toFixed(1);
  const tA = gun ? Math.min(...gun.map(o => o.gece)) : Math.min(...T), tU = gun ? Math.max(...gun.map(o => o.gunduz)) : Math.max(...T);
  let t0 = Math.floor((tA - 2)/10)*10, t1 = Math.ceil((tU + 2)/10)*10; if(t1 - t0 < 20) t1 = t0 + 20;
  const Yt = t => tUst + (t1 - t)/(t1 - t0)*tH;
  const pTep = tUst + tH + ara, pm = [20, 50, 100, 150, 200, 300, 400, 500, 750, 1000].find(x => x >= Math.max(...P)) || Math.ceil(Math.max(...P)/500)*500;
  const Yp = p => pTep + (1 - p/pm)*pH, alt = pTep + pH, h = alt + 30;
  let s = `<svg class="klimagram" viewBox="0 0 ${w} ${h}" role="img" aria-label="Aylık sıcaklık ve yağış">`;
  // su acigi: iki paneli birden kesen golge
  suAcigi(T, P).forEach((k, m) => { if(k) s += `<rect class="k-sa" x="${f(sol + m*bw)}" y="${tUst}" width="${f(bw)}" height="${alt - tUst}"/>`; });
  for(let t = t0; t <= t1; t += 10)
    s += `<line x1="${sol}" x2="${w-sag}" y1="${f(Yt(t))}" y2="${f(Yt(t))}" class="${t === 0 ? "k-sifir" : "k-iz"}"/><text x="${sol-5}" y="${f(Yt(t)+3.5)}" text-anchor="end" class="k-te">${eksi(t)}°</text>`;
  for(const p of [0, pm/2, pm])
    s += `<line x1="${sol}" x2="${w-sag}" y1="${f(Yp(p))}" y2="${f(Yp(p))}" class="k-iz"/><text x="${sol-5}" y="${f(Yp(p)+3.5)}" text-anchor="end" class="k-pe">${p}</text>`;
  s += `<text x="${sol}" y="${pTep - 8}" class="k-pe">yağış, mm</text>`;
  // yagis ve kar
  P.forEach((p, m) => { const y = Yp(p), x = X(m) - bw*0.32;
    s += `<rect x="${f(x)}" y="${f(y)}" width="${f(bw*0.64)}" height="${f(Math.max(0.8, alt - y))}" class="${m === secili ? "k-ys" : "k-y"}"/>`;
    const k = kar ? Math.min(kar[m], p) : 0;
    if(k >= 1) s += `<rect x="${f(x)}" y="${f(y)}" width="${f(bw*0.64)}" height="${f(Math.max(1.2, k/pm*pH))}" class="k-k"/>`; });
  // sicaklik bandi ve cizgisi
  if(gun) s += `<polygon class="k-bant" points="${[...gun.map((o, m) => `${f(X(m))},${f(Yt(o.gunduz))}`), ...gun.map((o, m) => `${f(X(m))},${f(Yt(o.gece))}`).reverse()].join(" ")}"/>`;
  s += `<polyline class="k-t" points="${T.map((t, m) => `${f(X(m))},${f(Yt(t))}`).join(" ")}"/>`;
  T.forEach((t, m) => { s += m === secili ? `<circle cx="${f(X(m))}" cy="${f(Yt(t))}" r="4.5" class="k-tn-s"/>` : `<circle cx="${f(X(m))}" cy="${f(Yt(t))}" r="2.2" class="k-tn"/>`; });
  if(secili >= 0) s += `<line x1="${f(X(secili))}" x2="${f(X(secili))}" y1="${tUst}" y2="${alt}" class="k-kilavuz"/>`;
  // ay adlari ve kar ortusu seridi
  AYLAR.forEach((a, m) => { s += `<text x="${f(X(m))}" y="${alt + 14}" text-anchor="middle" class="${m === secili ? "k-ay-s" : "k-ay"}">${a.slice(0, 3)}</text>`;
    if(ortuAy >> m & 1) s += `<rect x="${f(sol + m*bw + 1)}" y="${alt + 21}" width="${f(bw - 2)}" height="4" class="k-ortu"/>`; });
  return s + `</svg>`;
}
// grafigin ustundeki okuma satiri: secili ay ya da yil
function klimOku(V, m){
  const {T, P, gun, kar} = V, r = v => eksi(Math.round(v)), mm = v => Math.round(v).toLocaleString("tr-TR");
  if(m < 0){ const ort = T.reduce((a, b) => a + b, 0)/12;
    return `<b>Yıl</b><span>ortalama <em class="t">${r(ort)}°</em> · <em class="p">${mm(P.reduce((a, b) => a + b, 0))} mm</em> <small>· ay seçmek için dokun</small></span>`; }
  const k = kar ? Math.min(kar[m], P[m]) : 0, sa = suAcigi(T, P)[m];
  return `<b>${AYLAR[m]}</b><span><em class="t">${r(T[m])}°</em>${gun ? ` <small>gündüz ${r(gun[m].gunduz)}° · gece ${r(gun[m].gece)}°</small>` : ""}`
    + ` · <em class="p">${mm(P[m])} mm</em>${k >= 1 ? ` <small>(${mm(k)} mm kar)</small>` : ""}${sa ? ` <small class="sa">· su açığı</small>` : ""}</span>`;
}
// kart icin: okuma satiri + grafik + aciklama; .klim kutusu kalici, ici ay secilince yenilenir
function klimKutu(V, secili){
  // lejantta yalnız grafikte gerçekten olan öğeler (kar, örtü, su açığı her yerde yok)
  const kar = V.kar && V.kar.some((k, m) => Math.min(k, V.P[m]) >= 1), ortu = !!V.ortuAy, sa = suAcigi(V.T, V.P).some(Boolean);
  return `<div class="klim"><div class="klim-oku">${klimOku(V, secili)}</div><div class="klim-svg">${klimagram(V, secili)}</div>`
    + `<div class="klim-not"><span><i class="t"></i>sıcaklık</span>${V.gun ? `<span><i class="bant"></i>gece-gündüz</span>` : ""}`
    + `<span><i class="y"></i>yağış</span>${kar ? `<span><i class="k"></i>kar</span>` : ""}${ortu ? `<span><i class="o"></i>kar örtüsü</span>` : ""}${sa ? `<span><i class="sa"></i>su açığı</span>` : ""}</div></div>`;
}

/* ---- acilis ve guncelleme ---- */
// taze: service worker onbellege dusmesin. Dusunce "Guncellemeleri denetle"
// cevrimdisiyken de "Guncel" diyordu (gece denetimi).
async function veriCek(taze){
  const r = await fetch("data/atlas.json", {cache:"no-cache", headers: taze ? {"X-Taze": "1"} : {}});
  if(!r.ok) throw new Error("data/atlas.json okunamadı ("+r.status+")");
  return r.json();
}
async function acilis(){
  let J, resimler;
  try {
    // hepsi aynı anda istenir (önce atlas.json beklenip ötekiler ondan sonra isteniyordu)
    const [atlasJ, doku, yukseklik, kabartma, dolasim, su, tekt, levha, blok, taban, bitkiJ, bitki, bitkiVeri, toprakJ, toprak, toprakVeri, tarimJ, tarim, tarimVeri, tarimYagmur, tarimYagmurVeri, hayvanJ, hayvan, hayvanTur, hayvanVeri, derinlik, tarimEkin, tarimYagmurEkin, kayaJ, kaya, kayaYuzey, bitkiYapi, gorunumJ, gorunum, sadeJ, tarimSistem, gorunumTur, akintiRes, madenJ, maden, tehlikeJ, ulasimJ, yatakJ, turJ, insanJ, insan, ilkTarimJ] = await Promise.all([veriCek(),
      ...["data/doku.png","data/yukseklik.png",KABARTMA[ayar.kabartmaKaynak]].map(y => resimYukle(y, "bit")),
      resimYukle("data/dolasim.png").catch(() => null),
      // su katmani istege bagli: dosya yoksa ya da bozuksa harita yine acilir
      fetch("data/su.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      // tektonik katman da istege bagli (tektonik/uygulama.py)
      fetch("data/tektonik.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/levha.png", false).catch(() => null),
      // kabuk blokları ve okyanus tabanı yaşı (18 Aralık, son tektonik paket)
      resimYukle("data/blok.png", false).catch(() => null), resimYukle("data/taban_yasi.png", false).catch(() => null),
      // bitki örtüsü de isteğe bağlı (bitki/bitki.py)
      fetch("data/bitki.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/bitki.png", false).catch(() => null),
      null /* bitki_veri: ilk istekte (veriGorsel) */,
      // toprak türleri de isteğe bağlı (toprak/toprak.py)
      fetch("data/toprak.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/toprak.png", false).catch(() => null),
      null /* toprak_veri: ilk istekte (veriGorsel) */,
      // tarımsal verimlilik de isteğe bağlı (tarim/tarim.py)
      fetch("data/tarim.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/tarim.png", false).catch(() => null),
      null /* tarim_veri: ilk istekte (veriGorsel) */,
      resimYukle("data/tarim_yagmur.png", false).catch(() => null),
      null /* tarim_yagmur_veri: ilk istekte (veriGorsel) */,
      // hayvanlar da isteğe bağlı (hayvan/hayvan.py)
      fetch("data/hayvan.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/hayvan.png", false).catch(() => null),
      resimYukle("data/hayvan_tur.png", false).catch(() => null),
      null /* hayvan_veri: ilk istekte (veriGorsel) */,
      // deniz derinliği de isteğe bağlı (tektonik/derinlik.py); yoksa düz derin deniz
      resimYukle("data/derinlik.png", "bit").catch(() => null),
      // en uygun ekin haritaları (tarim/tarim.py, 5 Aralık)
      resimYukle("data/tarim_ekin.png", false).catch(() => null), resimYukle("data/tarim_yagmur_ekin.png", false).catch(() => null),
      // kaya illeri de isteğe bağlı (gorunum/kaya_taslak.py, 8 Aralık); kaya_veri ilk istekte (veriGorsel)
      fetch("data/kaya.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/kaya.png", false).catch(() => null), resimYukle("data/kaya_yuzey.png", false).catch(() => null),
      // örtü yapısı (bitki/yapi.py, 9 Aralık)
      resimYukle("data/bitki_yapi.png", false).catch(() => null),
      // görünüm türleri (gorunum/gorunum.py, 9 Aralık); gorunum_veri ilk istekte (veriGorsel)
      fetch("data/gorunum.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/gorunum.png", false).catch(() => null),
      // uzak ölçeğin genel haritaları (uretim/ortak/sade.py); görseller ilk gerektiğinde (genelRes)
      fetch("data/sade.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/tarim_sistem.png", false).catch(() => null),
      // görünüm türleri ayrıntılı harita (10 Aralık)
      resimYukle("data/gorunum_tur.png", false).catch(() => null),
      // yuzey akintisi alani (16 Aralik; eski veride yok)
      resimYukle("data/akinti.png").catch(() => null),
      // maden yatakları (uretim/maden/maden.py, 17 Aralık); maden_veri ilk istekte, genel haritalar ilk gerektiğinde
      fetch("data/maden.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      resimYukle("data/maden.png", false).catch(() => null),
      // doğal tehlikeler (uretim/tehlike/tehlike.py, 19 Aralık); haritalar ve kart verisi ilk gerektiğinde
      fetch("data/tehlike.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      // ulaşım (uretim/ulasim/ulasim.py, 20 Aralık); hücre görselleri ilk gerektiğinde
      fetch("data/ulasim.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      fetch("data/tehlike_yatak.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      // Dünyam'ın kendi hayvanları (uretim/hayvan/tur.py, 24 Aralık); yerler ve büyük resimler ilk gerektiğinde
      fetch("data/tur.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null),
      // insan (uretim/insan/insan.py, 28 Aralık); insan_veri ilk istekte
      fetch("data/insan.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null), resimYukle("data/insan.png", false).catch(() => null),
      // ilk tarım (uretim/insan/ilk_tarim.py, 1 Ocak); haritaları ilk gerektiğinde
      fetch("data/ilk_tarim.json", {cache:"no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null)]);
    J = atlasJ; resimler = {doku, yukseklik, kabartma, dolasim, su, tekt, levha, blok, taban, bitkiJ, bitki, bitkiVeri, toprakJ, toprak, toprakVeri, tarimJ, tarim, tarimVeri, tarimYagmur, tarimYagmurVeri, hayvanJ, hayvan, hayvanTur, hayvanVeri, derinlik, tarimEkin, tarimYagmurEkin, kayaJ, kaya, kayaYuzey, bitkiYapi, gorunumJ, gorunum, sadeJ, tarimSistem, gorunumTur, akinti: akintiRes, madenJ, maden, tehlikeJ, ulasimJ, yatakJ, turJ, insanJ, insan, ilkTarimJ};
  } catch(e){ $("#yukleniyor").innerHTML = `<span>Atlas yüklenemedi<br><small style="text-transform:none;letter-spacing:0">${e.message}. İlk açılış için internet bağlantısı gerekir; sonra çevrimdışı da açılır.</small></span>`; return; }
  try { const once = localStorage.getItem("veri-surum");
    if(once && once!==J.surum) setTimeout(()=>bildir("Yeni veri yüklendi: "+tarih(J.uretim)), 600);
    localStorage.setItem("veri-surum", J.surum); } catch(_){}
  try { baslat(J, resimler); }
  catch(e){ console.error(e); $("#yukleniyor").innerHTML = `<span>Atlas açılamadı<br><small style="text-transform:none;letter-spacing:0">${e.message}</small></span>`; }
}

if("serviceWorker" in navigator){
  // Yalniz ESKI bir service worker'in yerine yenisi gecince yenile. Ilk
  // kurulumda da controllerchange atesleniyor (clients.claim) ve olay anında
  // controller dolu oldugu icin eski kontrol ilk acilisi da yeniliyordu:
  // sayfa iki kez yukleniyordu (gece denetimi).
  let yenilendi = false;
  const oncekiDenetci = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener("controllerchange", () => {
    if(yenilendi || !oncekiDenetci) return; yenilendi = true; location.reload(); });
  navigator.serviceWorker.register("sw.js", {updateViaCache:"none"}).then(r=>r.update()).catch(()=>{});
}
document.addEventListener("click", async e => {
  if(e.target.id !== "guncelle") return;
  // service worker guncellemesi beklenmez: cevrimdisiyken uzun asili kalip
  // eski "Guncel" bildirimini ekranda birakiyordu (gece denetimi)
  navigator.serviceWorker?.getRegistration().then(r => r?.update()).catch(() => {});
  bildir("Denetleniyor…");
  try { const J = await veriCek(true);
    // karsilastirma ekrandaki veriyle: yerel kayit engelliyse (gizli sekme)
    // yeni veri "Guncel" diye geciliyordu (gece denetimi). veri-surum burada
    // yazilmaz: acilis farki gorup "Yeni veri yuklendi" desin.
    let once = window.__atlas?.D?.J?.surum ?? null; if(!once) try{ once = localStorage.getItem("veri-surum"); }catch(_){}
    if(once && once!==J.surum) location.reload();
    else bildir("Uygulama güncel (veri "+J.surum+")");
  } catch(err){
    // cevrimiciyken istek dusuyorsa en olasi sebep Cloudflare Access oturumunun
    // dolmasi (giris sayfasina yonlendirme CORS'ta duser); cozum yeniden acmak
    bildir(navigator.onLine === false ? "İnternet yok; önbellekteki sürüm açık"
      : "Sunucuya ulaşılamadı. Oturum dolmuş olabilir; uygulamayı kapatıp yeniden aç.", 5000); }
});
acilis();
