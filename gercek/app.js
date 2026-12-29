/* Dünya Atlası: gerçek Dünya, Dünyam uygulamasının görünümünde. Arayüz 3 Aralık'tan beri Dünyam'ın
   C tasarımı (kadran, başlık, ay cetveli, çağrı balonu, ayrıntı kartı, levhalar; ../style.css);
   sahibi: "arayüz güncellemesini ona da uygula".
   Veri gercek/veri/ altında, gercek/uret/ betikleri üretir (README.md).
   Harita eşit dereceli döşemelerden çizilir: seviye z'de dünya 1024*2^z
   piksel, döşeme 512 piksel. Katmanların en ince seviyeleri: Köppen z5
   (~1.2 km, Beck vd. 2023 1 km), zemin ve kabartma karada z5 (ETOPO 2022 30″), denizde z4 (~2.4 km),
   sıcaklık-yağış-kar z3 (~4.9 km, WorldClim 2.1). Rüzgâr, akıntı, deniz
   sıcaklığı ve buz tek parça dünya ızgaraları (1° ve 0.5°). */
"use strict";
const $ = s => document.querySelector(s);
const AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"];
const AY_HARF = ["O","Ş","M","N","M","H","T","A","E","E","K","A"];
const RAMPA = {
  sicaklik:["#2b3a6e","#34599a","#4c84ae","#83aec0","#c3d3cb","#e3d4a3","#e0ab67","#cf7c46","#b0503a","#852d33"],
  ruzgar:["#28345a","#2c5f86","#2f8a93","#5aa77f","#a2b865","#d7b957","#dc8b47","#c75a44","#99405d"],
  kar:["#3e5572","#56718f","#7892ad","#a0b6c9","#c9d6e1","#eef2f5"],
  yagis:["#5f5139","#86724a","#a3955a","#8aa86a","#5d9f79","#3f8d83","#2f7489","#2b5a86","#2d4478","#2a3163"],
};
const ARAZI_DURAK = [[0,"#3c6446"],[200,"#557a4a"],[500,"#7d8a52"],[900,"#9c9160"],[1500,"#a3815c"],
                     [2500,"#8a6a55"],[3500,"#827a74"],[4500,"#aeb0b0"],[6000,"#e6e8e8"]];
// Beck'in sınıf adları (uret.LEG ile aynı Türkçe)
const KNAME = {Af:"Tropikal, yağmur ormanı",Am:"Tropikal, muson",Aw:"Tropikal, savan",BWh:"Kurak, çöl, sıcak",
  BWk:"Kurak, çöl, soğuk",BSh:"Kurak, bozkır, sıcak",BSk:"Kurak, bozkır, soğuk",Csa:"Ilıman, kurak yaz, sıcak yaz",
  Csb:"Ilıman, kurak yaz, ılık yaz",Csc:"Ilıman, kurak yaz, serin yaz",Cwa:"Ilıman, kurak kış, sıcak yaz",
  Cwb:"Ilıman, kurak kış, ılık yaz",Cwc:"Ilıman, kurak kış, serin yaz",Cfa:"Ilıman, her mevsim yağışlı, sıcak yaz",
  Cfb:"Ilıman, her mevsim yağışlı, ılık yaz",Cfc:"Ilıman, her mevsim yağışlı, serin yaz",Dsa:"Soğuk, kurak yaz, sıcak yaz",
  Dsb:"Soğuk, kurak yaz, ılık yaz",Dsc:"Soğuk, kurak yaz, serin yaz",Dsd:"Soğuk, kurak yaz, çok soğuk kış",
  Dwa:"Soğuk, kurak kış, sıcak yaz",Dwb:"Soğuk, kurak kış, ılık yaz",Dwc:"Soğuk, kurak kış, serin yaz",
  Dwd:"Soğuk, kurak kış, çok soğuk kış",Dfa:"Soğuk, her mevsim yağışlı, sıcak yaz",Dfb:"Soğuk, her mevsim yağışlı, ılık yaz",
  Dfc:"Soğuk, her mevsim yağışlı, serin yaz",Dfd:"Soğuk, her mevsim yağışlı, çok soğuk kış",ET:"Kutup, tundra",EF:"Kutup, buzul"};
const GRUP = {A:"Tropikal", B:"Kurak", C:"Ilıman", D:"Soğuk", E:"Kutup"};
const GRUP_RENK = {A:"#0078ff", B:"#ffdc64", C:"#64ff50", D:"#37c8ff", E:"#b2b2b2"};
const PUSULA = ["kuzeyden","kuzeydoğudan","doğudan","güneydoğudan","güneyden","güneybatıdan","batıdan","kuzeybatıdan"];
const YONE = ["kuzeye","kuzeydoğuya","doğuya","güneydoğuya","güneye","güneybatıya","batıya","kuzeybatıya"];
const BFT = [0.5, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7];
const KATMANLAR = {
  iklim: [["kop","Köppen"],["sicaklik","Sıcaklık"],["yagis","Yağış"],["kar","Kar"],["dolasim","Rüzgâr, akıntı"]],
  yeryuzu: [["yukseklik","Yükseklik"],["levha","Levhalar"],["gorunum","Görünüm"],["kaya","Kaya"],["toprak","Toprak"],["tarim","Tarım"],["tarimg","Tarım alanı"],["gaez","GAEZ"],["bitki","Bitki"],["hayvan","Hayvanlar"],["ulasim","Ulaşım"]],
};
const ALTBASLIK = {kop:"İklim sınıfları, Köppen-Geiger", sicaklik:"Sıcaklık", yagis:"Yağış", kar:"Kar örtüsü",
  dolasim:"Rüzgâr, akıntı ve deniz sıcaklığı", yukseklik:"Yükseklik ve deniz tabanı", ulasim:"Ulaşım", levha:"Levhalar ve volkanlar", gorunum:"Görünüm türleri", kaya:"Kaya türleri", toprak:"Toprak türleri", tarim:"Tarım", tarimg:"Tarım alanı (gözlem)", gaez:"GAEZ uygunluk", bitki:"Bitki örtüsü", hayvan:"Hayvanlar"};
const DEG = Math.PI/180, R_KM = 6371.0;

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
const eksi = v => String(v).replace("-", "−");
const virgul = s => String(s).replace(/(\d)\.(\d)/g, "$1,$2");
const nereden = (u, v) => PUSULA[Math.round(((Math.atan2(-u, -v)*180/Math.PI) + 360) % 360 / 45) % 8];
const yone = (u, v) => YONE[Math.round(((Math.atan2(u, v)*180/Math.PI) + 360) % 360 / 45) % 8];
const bofor = h => { let b = 0; while(b < BFT.length && h >= BFT[b]) b++; return b; };

/* ---- durum ---- */
const S = {g:"iklim", katman:"kop", son:{iklim:"kop", yeryuzu:"yukseklik"}, ay:-1, kabartma:true, su:true, buz:true, ad:true,
  sinir:false, piksel:false, izole:null, akim:"ruzgar", tarimSu:"sulamali", tarimMod:"ekin", yasamKay:"gozlem", hayvanMod:"topluluk", bitkiMod:"biyom", kayaMod:"ana", ulGor:"sure", ulArac:"yaya", ulAy:3};
try { const k = JSON.parse(localStorage.getItem("gercek-ayar") || "{}"); for(const a of ["kabartma","su","buz","sinir","ad","tarimSu","tarimMod","yasamKay","hayvanMod","bitkiMod","kayaMod","ulGor","ulArac","ulAy"]) if(a in k) S[a] = k[a]; } catch(e){}
// "piksel" eski arayüzün anahtarıydı (C arayüzünde yok); kayıtlı değeri okunmaz, açık kalınca renk kare kare büyüyordu
const kaydet = () => { try { localStorage.setItem("gercek-ayar", JSON.stringify({kabartma:S.kabartma, su:S.su, buz:S.buz, sinir:S.sinir, ad:S.ad, tarimSu:S.tarimSu, tarimMod:S.tarimMod, yasamKay:S.yasamKay, hayvanMod:S.hayvanMod, bitkiMod:S.bitkiMod, kayaMod:S.kayaMod, ulGor:S.ulGor, ulArac:S.ulArac, ulAy:S.ulAy})); } catch(e){} };
let D = null;                    // dizin, kop.json, iklim.json, deniz_hava.json
const V = {k: 3, ox: 0, oy: 0};  // ekran = (boylam+180)*k + ox, (90-enlem)*k + oy (CSS piksel)
let dpr = Math.min(window.devicePixelRatio || 1, 2.5);
const zc = $("#zemin"), zx = zc.getContext("2d");
const cc = $("#cizgi"), cx = cc.getContext("2d");
const pc = $("#parcacik"), px = pc.getContext("2d");

/* ---- döşemeler ---- */
const TOPLAM_ONBELLEK = 420;
const onbellek = new Map();      // anahtar -> {img, durum: 0 yükleniyor, 1 hazır, -1 yok}
function var_(kat, z, x, y){ const d = D.dizin[kat]; if(!d) return false; const s = d.set || (d.set = {});
  const k = s[z] || (s[z] = new Set(d.var[z] || [])); return k.has(x + "_" + y); }
function doseme(kat, z, x, y){
  const a = kat + "/" + z + "/" + x + "_" + y; let o = onbellek.get(a);
  if(o){ onbellek.delete(a); onbellek.set(a, o); return o; }
  if(!var_(kat, z, x, y)){ o = {durum:-1}; onbellek.set(a, o); return o; }
  o = {durum:0, img:new Image()};
  o.img.decoding = "async";
  o.img.onload = () => { o.durum = 1; cizIste(); };
  o.img.onerror = () => { o.durum = -1; };
  o.img.src = `veri/${a}.${D.dizin[kat].uzanti}`;
  onbellek.set(a, o);
  if(onbellek.size > TOPLAM_ONBELLEK){ for(const [k, v] of onbellek){ if(onbellek.size <= TOPLAM_ONBELLEK*0.8) break; if(v.durum !== 0)onbellek.delete(k); } }
  return o;
}
const dosemeSoz = (kat, z, x, y) => new Promise(r => { const o = doseme(kat, z, x, y);
  if(o.durum === 1) return r(o.img); if(o.durum === -1) return r(null);
  o.img.addEventListener("load", () => r(o.img), {once:true}); o.img.addEventListener("error", () => r(null), {once:true}); });

/* ---- görünüm ---- */
// serbest alan (C tasarımı, Dünyam ile aynı): başlığın altı, kadranın ya da açık levhanın üstü; yerOlc yazar
const yer = {ust: 0, alt: 0, sag: 0};
// ekran boyu saklanır: innerWidth okumak bekleyen yerleşimi zorla hesaplatır, kare başına onlarca kez okunuyordu (29 Aralık)
let EW = innerWidth, EH = innerHeight; const ekranOku = () => { EW = innerWidth; EH = innerHeight; };
addEventListener("resize", ekranOku);
function gorunen(){ return {w: EW - yer.sag, h: yer.alt || EH, ust: yer.ust || 70}; }
function boyutla(){ ekranOku(); dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  // boy değişmediyse tuval yeniden ayrılmaz
  for(const c of [zc, cc, pc]){ const w = Math.round(EW*dpr), h = Math.round(EH*dpr); if(c.width !== w || c.height !== h){ c.width = w; c.height = h; } }
  sinirla(); cizIste(); }
function sigdirDegerleri(){ const g = gorunen(), ust = g.ust, k = Math.min(g.w/360, (g.h - ust)/150);
  return {k, ox: (g.w - 360*k)/2, oy: ust + ((g.h - ust) - 150*k)/2 - 6*k}; }
function sigdir(){ Object.assign(V, sigdirDegerleri()); sinirla(); cizIste(); }
function sinirla(){ const g = gorunen();
  const kmin = Math.min(g.w/360, g.h/180) * 0.9; V.k = Math.max(kmin, Math.min(V.k, 2600));
  const W = 360*V.k, H = 180*V.k;
  V.ox = W < g.w ? Math.max(Math.min(V.ox, g.w - W*0.25), -W*0.75 + g.w*0.25) : Math.min(g.w*0.5, Math.max(V.ox, g.w*0.5 - W));
  V.oy = Math.min(g.h*0.5, Math.max(V.oy, g.h*0.5 - H)); }
const ekranDen = (sx, sy) => [(sx - V.ox)/V.k - 180, 90 - (sy - V.oy)/V.k];
const ekranA = (lon, lat) => [(lon + 180)*V.k + V.ox, (90 - lat)*V.k + V.oy];

/* ---- renklendirme (sıcaklık, yağış, kar) ---- */
// Renklendirilmiş döşemeler (her biri 512² tuval, 1 MB): en eski kullanılan silinir. Önce hiç silinmiyordu: temizlik ham
// döşemenin adıyla arıyordu, buradaki ad başka; ay oynatıp gezdikçe bellek sınırsız büyüyordu (29 Aralık).
const renkli = new Map(), RENKLI_EN_COK = 160;
const renkliAl = a => { const c = renkli.get(a); if(c !== undefined){ renkli.delete(a); renkli.set(a, c); } return c; };
const renkliKoy = (a, c) => { renkli.set(a, c); if(renkli.size > RENKLI_EN_COK) renkli.delete(renkli.keys().next().value); return c; };
const TLUT = new Uint8ClampedArray(256*3), PLUT = new Uint8ClampedArray(256*3);
// Renk ölçekleri Dünyam uygulamasıyla aynı (6 Aralık; app.js OLCEK): sıcaklık ayda −30…30, yılda −20…30 °C; yağış karekök,
// ayda 0-300, yılda 0-3000 mm. Uçlar kelepçelenir (Sibirya kışı, Sahra yazı).
for(let v=1; v<256; v++){ const T = v/2 - 60, c = rampa(RAMPA.sicaklik, (T + 30)/60); TLUT.set(c, v*3);
  const P = ((v - 1)/5.68)**2, d = rampa(RAMPA.yagis, Math.sqrt(P/300)); PLUT.set(d, v*3); }
const tuval512 = (() => { const c = document.createElement("canvas"); c.width = c.height = 512; return c.getContext("2d", {willReadFrequently:true}); })();
function pikseller(img){ tuval512.clearRect(0, 0, 512, 512); tuval512.drawImage(img, 0, 0); return tuval512.getImageData(0, 0, 512, 512).data; }
let renkliButce = 1; const RENK_BUTCE = 1;
const YLUT = (() => { const tab = d => { const a = new Uint8ClampedArray(3*1025); for(let i=0;i<=1024;i++) a.set(rampa(d, i/1024), 3*i); return a; };
  return {t: tab(RAMPA.sicaklik), p: tab(RAMPA.yagis)}; })();
const abgr = (r, g, b) => (255 << 24 | b << 16 | g << 8 | r) >>> 0;
const tab32 = (a, bosIlk) => { const o = new Uint32Array(a.length/3); for(let i=bosIlk ? 1 : 0;i<o.length;i++) o[i] = abgr(a[3*i], a[3*i+1], a[3*i+2]); return o; };
const T32 = tab32(TLUT, true), P32 = tab32(PLUT, true), TY32 = tab32(YLUT.t), PY32 = tab32(YLUT.p);   // 0 = veri yok, saydam
const K2 = Float64Array.from({length: 256}, (_, v) => ((v - 1)/5.68)**2);                             // yağış kodu -> mm
const KAR32 = (() => { const uc = new Uint8ClampedArray(3), r = c => { uc.set(c); return abgr(uc[0], uc[1], uc[2]); };
  const yil = new Uint32Array(4096), ay = [...Array(13).keys()].map(n => r(n ? rampa(RAMPA.kar, n/12) : [52, 58, 62]));
  for(let b=0;b<4096;b++){ let n = 0; for(let m=0;m<12;m++) n += b >> m & 1; yil[b] = ay[n]; }
  return {yil, var: r([232, 238, 243]), buzul: r([238, 242, 245])}; })();
function renkliDoseme(katman, z, x, y){
  const ay = S.ay, anahtar = `${katman}|${ay}|${z}/${x}_${y}`;
  { const c = renkliAl(anahtar); if(c !== undefined) return c; }
  // kare başına en çok RENK_BUTCE döşeme renklendirilir; kalanı sonraki karelere (o sırada kaba seviye görünür)
  // iki parmakla yakınlaşırken hiç renklendirilmez: bir döşeme kareyi ~100 ms tutuyordu (CPU x4)
  if(renkliButce <= 0 || dokunus.size > 1){ cizIste(); return null; }
  let gerek;
  if(katman === "kar") gerek = ["kar"];
  else { const on = katman === "sicaklik" ? "t" : "p"; gerek = ay < 0 ? [0,1,2,3].map(q => on + q) : [on + ((ay/3)|0)]; }
  const imgs = gerek.map(k => doseme(k, z, x, y));
  if(imgs.some(o => o.durum === 0)) return null;
  if(imgs.some(o => o.durum === -1))return renkliKoy(anahtar, false);
  renkliButce--;
  const src = imgs.map(o => pikseller(o.img));
  const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d");
  // renkler hazır 32 bitlik tablolardan (küçük uçlu ABGR); piksel başına yalnız tablo okuması
  const out = g.createImageData(512, 512), o = new Uint32Array(out.data.buffer), n = 512*512, A = src[0];
  if(katman === "kar"){
    for(let i=0; i<n; i++){ const j = 4*i, fl = A[j+2]; if(!(fl & 1)) continue;
      const bits = A[j] | ((A[j+1] & 15) << 8);
      o[i] = fl & 2 ? KAR32.buzul : ay < 0 ? KAR32.yil[bits] : (bits >> ay & 1) ? KAR32.var : KAR32.yil[0]; } }
  else if(ay >= 0){ const L = katman === "sicaklik" ? T32 : P32, q = ay % 3; for(let i=0; i<n; i++) o[i] = L[A[4*i + q]]; }
  else { const [a0, a1, a2, a3] = src, sic = katman === "sicaklik", L = sic ? TY32 : PY32;
    for(let i=0; i<n; i++){ const j = 4*i; if(!A[j]) continue;
      if(sic){ const s = a0[j]+a0[j+1]+a0[j+2]+a1[j]+a1[j+1]+a1[j+2]+a2[j]+a2[j+1]+a2[j+2]+a3[j]+a3[j+1]+a3[j+2];   // 12 ayın toplamı, 0,5 °C adımlı
        o[i] = L[Math.max(0, Math.min(1024, Math.round((s/24 - 40)/50*1024)))]; }
      else { const s = K2[a0[j]]+K2[a0[j+1]]+K2[a0[j+2]]+K2[a1[j]]+K2[a1[j+1]]+K2[a1[j+2]]+K2[a2[j]]+K2[a2[j+1]]+K2[a2[j+2]]+K2[a3[j]]+K2[a3[j+1]]+K2[a3[j+2]];
        o[i] = L[Math.min(1024, Math.round(Math.sqrt(s/3000)*1024))]; } } }
  g.putImageData(out, 0, 0); return renkliKoy(anahtar, c);
}
function izoleDoseme(z, x, y){
  const anahtar = `kopiz|${S.izole}|${z}/${x}_${y}`;
  { const c = renkliAl(anahtar); if(c !== undefined) return c; }
  const o = doseme("kop", z, x, y); if(o.durum !== 1) return null;
  const s = pikseller(o.img), c = document.createElement("canvas"); c.width = c.height = 512;
  const g = c.getContext("2d"), out = g.createImageData(512, 512), d = out.data, hedef = hex(KPAL[S.izole]);
  for(let i=0;i<512*512;i++){ const j = 4*i; if(!s[j+3]) continue;
    const es = s[j] === hedef[0] && s[j+1] === hedef[1] && s[j+2] === hedef[2];
    if(es){ d[j] = s[j]; d[j+1] = s[j+1]; d[j+2] = s[j+2]; d[j+3] = 255; } else { d[j] = 58; d[j+1] = 64; d[j+2] = 68; d[j+3] = 255; } }
  g.putImageData(out, 0, 0); return renkliKoy(anahtar, c);
}
let KPAL = {};

/* ---- deniz ve hava ızgaraları ---- */
const IZ = {};
const izSoz = {};   // aynı anda gelen istekler tek yüklemeyi bekler
function izgaraYukle(ad){ return IZ[ad] ? Promise.resolve(IZ[ad]) : izSoz[ad] || (izSoz[ad] = izgaraOku(ad).finally(() => { delete izSoz[ad]; })); }
async function izgaraOku(ad){ const a = `veri/${ad}.png`; let img;
  try{ img = await createImageBitmap(await (await fetch(a)).blob(), {colorSpaceConversion: "none"}); }   // ana işi tutmadan çözülür
  catch(_){ img = new Image(); img.src = a; await img.decode(); }
  const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
  const g = c.getContext("2d", {willReadFrequently:true}); g.drawImage(img, 0, 0);
  return IZ[ad] = {w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data}; }
function ruzgarAl(lon, lat, ay){ const r = IZ.ruzgar; if(!r) return null; const b = D.dh.ruzgar;
  const x = (lon + 180)/360*b.w - 0.5, y = (90 - lat)/180*b.h - 0.5; return cift(r, x, y, ay, b.h, b.ofset, b.olcek, true); }
function akintiAl(lon, lat, ay){ const r = IZ.akinti; if(!r) return null; const b = D.dh.akinti;
  if(lat > b.kuzey || lat < b.guney) return null;
  const x = (lon + 180)/360*b.w - 0.5, y = (b.kuzey - lat)/(b.kuzey - b.guney)*b.h - 0.5; return cift(r, x, y, ay, b.h, b.ofset, b.olcek, false); }
function cift(r, x, y, ay, h, ofset, olcek, sarmal){   // çift doğrusal (u, v); veri yoksa null
  const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, W = r.w, d = r.d; let u = 0, v = 0, w = 0;
  for(let k=0;k<4;k++){ const dx = k & 1, dy = k >> 1, a = (dx ? fx : 1-fx)*(dy ? fy : 1-fy), yi = Math.max(0, Math.min(h-1, y0 + dy)), xi = (((x0 + dx) % W) + W) % W, j = 4*((ay*h + yi)*W + xi);
    if(!d[j+2]) continue; u += a*(d[j]/olcek - ofset); v += a*(d[j+1]/olcek - ofset); w += a; }
  return w > 0.25 ? [u/w, v/w] : null; }
function denizAl(lon, lat, ay){ const r = IZ.deniz; if(!r) return null; const b = D.dh.deniz;
  const xi = Math.min(b.w-1, Math.floor((lon + 180)/360*b.w)), yi = Math.min(b.h-1, Math.floor((90 - lat)/180*b.h));
  const j = 4*((ay*b.h + yi)*b.w + xi); if(!r.d[j+2]) return null;
  return {sst: r.d[j]/b.sst.olcek - b.sst.ofset, buz: r.d[j+1]/b.buz_olcek}; }
const sstTuval = new Map();
function sstAy(ay){ if(sstTuval.has(ay)) return sstTuval.get(ay); const r = IZ.deniz; if(!r) return null; const b = D.dh.deniz;
  const c = document.createElement("canvas"); c.width = b.w; c.height = b.h; const g = c.getContext("2d"); const out = g.createImageData(b.w, b.h);
  const aylar = ay < 0 ? [...Array(12).keys()] : [ay];
  for(let i=0;i<b.w*b.h;i++){ let s = 0, n = 0, buz = 0;
    for(const m of aylar){ const j = 4*(m*b.w*b.h + i); if(!r.d[j+2]) continue; s += r.d[j]/b.sst.olcek - b.sst.ofset; buz += r.d[j+1]/b.buz_olcek; n++; }
    if(!n) continue; s /= n; buz /= n;
    const u = 3*Math.round(Math.max(0, Math.min(1, (s + 2)/34))*1024), f = buz > 15 ? Math.min(1, (buz - 15)/60) : 0, q = 4*i, L = YLUT.t, o = out.data;
    o[q] = L[u]*(1-f) + 226*f; o[q+1] = L[u+1]*(1-f) + 234*f; o[q+2] = L[u+2]*(1-f) + 240*f; o[q+3] = 255; }
  g.putImageData(out, 0, 0); sstTuval.set(ay, c); return c; }

/* ---- vektörler ---- */
const VEK = {};
async function vektorYukle(ad){ if(VEK[ad]) return VEK[ad];
  const j = await (await fetch(`veri/${ad}.json`, {priority: "low"})).json();
  const olc = j.olcek || 100; delete j.olcek;
  const coz = p => { const a = new Float32Array(p.length); let x = 0, y = 0;
    for(let i=0;i<p.length;i+=2){ x += p[i]; y += p[i+1]; a[i] = x/olc; a[i+1] = y/olc; } return a; };
  const kut = a => { let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; for(let i=0;i<a.length;i+=2){ x0=Math.min(x0,a[i]); x1=Math.max(x1,a[i]); y0=Math.min(y0,a[i+1]); y1=Math.max(y1,a[i+1]); } return [x0,y0,x1,y1]; };
  for(const k in j) j[k] = j[k].map(o => { const p = coz(o.p); return {...o, p, kutu: kut(p)}; });
  cizIste(); return VEK[ad] = j; }
// Nehirler debiyle (11 Aralık; gercek/uret/nehir_debi.py, HydroRIVERS): Dünyam'ın su.json biçimi. Kalınlık Dünyam'daki gibi
// debinin kökünden (tabanK); kol kalınlığı değişen parçalara bölünür, her kademe ve kalınlık için bir Path2D derece uzayında
// (y = -enlem) bir kez kurulur, çizimde yalnız dönüşüm değişir.
let NEH = null;
const nehTaban = q => Math.max(0.35, 0.25 + 1.7*Math.pow(Math.max(q, 0)/20000, 0.75));
async function nehirYukle(){ if(NEH) return NEH;
  // 12 Aralık: kol başına noktalar (derece) ve her parçanın kalınlık sınıfı; yol her karede ekran koordinatında, yalnız
  // görünen kollardan ve ekranda 1,5 pikselden yakın ardışık noktalar atlanarak kurulur. Önce derece uzayında bir kez kurulan
  // büyük Path2D'ler her karede ölçekli dönüşümle çiziliyordu: GPU'lu tuvalde (telefonda olduğu gibi; testte SwiftShader)
  // tek bir kare ~30 s kilitleniyordu, yol her karede baştan parçalanıyordu.
  const j = await (await fetch("veri/nehir.json", {priority: "low"})).json(), out = [];
  for(const n of j.nehirler){ let x = 0, y = 0; const m = n.p.length/2, X = new Float32Array(m), Y = new Float32Array(m), G = new Uint8Array(m);
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for(let i=0;i<m;i++){ x += n.p[2*i]; y += n.p[2*i+1]; X[i] = x/100; Y[i] = y/100;
      G[i] = Math.round(nehTaban(Math.pow(10, n.q[Math.min(i+1, m-1)]/10))*6);
      x0 = Math.min(x0, X[i]); x1 = Math.max(x1, X[i]); y0 = Math.min(y0, Y[i]); y1 = Math.max(y1, Y[i]); }
    out.push({k: n.k, X, Y, G, kutu: [x0, y0, x1, y1]}); }
  NEH = out; cizIste(); return NEH; }
// ekranda bir CSS pikselinden yakın ardışık noktalar atlanır (28 Aralık): buz ve göl çokgenleri uzakta kareyi 200 ms tutuyordu (CPU x4)
function yolCiz(g, p, kapat){ const kd = V.k*dpr, od = V.ox*dpr, pd = V.oy*dpr, son = p.length - 2; let sx = (p[0]+180)*kd + od, sy = (90-p[1])*kd + pd; g.moveTo(sx, sy);
  for(let i=2;i<p.length;i+=2){ const x = (p[i]+180)*kd + od, y = (90-p[i+1])*kd + pd; if(i < son && Math.abs(x - sx) + Math.abs(y - sy) < dpr) continue;
    g.lineTo(x, y); sx = x; sy = y; } if(kapat) g.closePath(); }

/* ---- çizim ---- */
let istek = 0, sonGorunum = "", sonHareket = 0, yumusakZ = 0;
const HAREKET_MS = 180;
function cizIste(){ if(!istek) istek = requestAnimationFrame(() => { istek = 0; ciz(); }); }
function seviye(ust){ return Math.max(0, Math.min(ust, Math.ceil(Math.log2(V.k*dpr/(1024/360)) - 0.15))); }
// seyrek: en ince seviyede döşeme yalnız karada; olmayan yerde kaba seviye büyütülür
function dosemeleriCiz(kat, ust, al, seyrek, hx = zx){ const z = seviye(ust), n = 2**z, dd = 180/n, g = gorunen();
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(EW, EH);
  const x0 = Math.max(0, Math.floor((l0+180)/dd)), x1 = Math.min(2*n-1, Math.floor((l1+180)/dd));
  const y0 = Math.max(0, Math.floor((90-a1)/dd)), y1 = Math.min(n-1, Math.floor((90-a0)/dd));
  const boy = dd*V.k*dpr;
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){
    const sx = Math.floor(((x*dd)*V.k + V.ox)*dpr), sy = Math.floor(((y*dd)*V.k + V.oy)*dpr);
    const ex = Math.floor((((x+1)*dd)*V.k + V.ox)*dpr), ey = Math.floor((((y+1)*dd)*V.k + V.oy)*dpr);
    let c = al(z, x, y);
    if(c){ hx.drawImage(c, sx, sy, ex - sx, ey - sy); continue; }
    if(c === false && !seyrek) continue;
    // henüz yok: daha kaba seviyeden ilgili parça
    for(let zz=z-1; zz>=0; zz--){ const f = 2**(z-zz), px_ = Math.floor(x/f), py_ = Math.floor(y/f);
      const cc_ = al(zz, px_, py_, true); if(cc_ === false) break; if(!cc_) continue;
      const s = 512/f; hx.drawImage(cc_, (x%f)*s, (y%f)*s, s, s, sx, sy, ex - sx, ey - sy); break; } }
  return z;
}
/* ---- Yakın ölçekte gerçek yükseklik gölgesi (5 Aralık; sahibi: "gerçek dünyaya da gerçek dünya verileri ile olan bir
   versiyonunu yap"). Kendi gölge döşemelerimiz z5'te (ETOPO 2022 30″, ~1,2 km) bitiyor; en yakın ölçekte bir pikselleri
   telefonda ~55-85 ekran pikseline büyüyordu. Ötesinde ekrandaki yükseklik döşemeleri canlı okunur: Mapzen Terrain Tiles
   (AWS Open Data; kara SRTM ~30 m, kutuplarda GMTED/ArcticDEM, deniz ETOPO1), Terrarium kodu (m = R·256 + G + B/256 − 32768),
   Web Mercator 256 px. Gölge zemin.py boya() ile aynı formül (dört yönlü ışık, ölçeğe göre abartı); eşit dereceli haritaya
   enlem şeritleriyle yerleştirilir. İnmemiş ya da internetsiz yerde ETOPO gölgesi kalır. Görüntülenen döşemelerin konumu
   AWS'ye gider (yer araması Nominatim'e gittiği gibi). Atıf: github.com/tilezen/joerd/blob/master/docs/attribution.md */
const ARAZI_ADRES = (z, x, y) => `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x}/${y}.png`;
// araziDos: inmiş (durum 1: c gölge, r renk) ya da düşmüş (-1) döşemeler, LRU; araziYol: yoldaki istekler.
// 160 döşeme × iki 256² tuval ≈ 84 MB üst sınır
const araziDos = new Map(), araziYol = new Map(); const ARAZI_EN_COK = 160, ARAZI_ES = 6;
let araziIste = [], araziGor = "", araziZaman = 0, araziSonT = 0, araziAralik = 0, araziBekle = 120;
const golgeTuval = document.createElement("canvas"), golgeX = golgeTuval.getContext("2d");
// gereken seviye kendi gölge döşemelerimizin üstünde mi
const araziGerek = () => S.kabartma && S.katman !== "dolasim" && Math.ceil(Math.log2(V.k*dpr/(1024/360)) - 0.15) > D.dizin.golge.ust;
// Mercator seviyesi: döşeme pikseli ~1,4 cihaz pikseli (6..12; SRTM ~z12'de doğal çözünürlükte)
const araziZ = () => Math.max(6, Math.min(12, Math.ceil(Math.log2(V.k*dpr*360/256) - 0.5)));
const mercY = (lat, n) => (1 - Math.log(Math.tan(lat*DEG) + 1/Math.cos(lat*DEG))/Math.PI)/2*n;
const mercLat = (y, n) => Math.atan(Math.sinh(Math.PI*(1 - 2*y/n)))/DEG;
function araziKoy(a, o){ araziDos.delete(a); araziDos.set(a, o);
  while(araziDos.size > ARAZI_EN_COK){ const k = araziDos.keys().next().value, e = araziDos.get(k); araziDos.delete(k);
    for(const t of [e.c, e.r]) if(t && t.close) t.close(); } }                // ImageBitmap belleği hemen bırakılır
/* İstek düzeni (5 Aralık; sahibi: "bazen zoom yapınca yükseltmiyor normal kalıyor, geriden yavaşça yapmak gerekiyor").
   Eskiden her karede ekrandaki bütün döşemeler isteniyordu: hızlı bir yakınlaşma z6'dan z12'ye her ara seviyenin
   döşemelerini istiyordu (ölçüldü: tek hareket ~300-400 istek), tarayıcı sunucuya aynı anda ~6 istek açtığından son
   görünümün döşemeleri bayat isteklerin arkasında saniyelerce bekliyordu. Şimdi: istek listesi yalnız son görünüm,
   ortadan dışa; görünüm değişirken yeni istek açılmaz, 120 ms (seyrek karede kare aralığının 2,5 katı) durunca listede olmayan yoldaki istekler kesilir
   (src = ""), aynı anda en çok 6 istek. */
function araziPompa(){ const ist = new Set(araziIste);
  for(const [a, y] of araziYol) if(!ist.has(a)){ y.iptal(); araziYol.delete(a); }
  for(const a of araziIste){ if(araziYol.size >= ARAZI_ES) break; if(!araziDos.has(a) && !araziYol.has(a)) araziBaslat(a); } }
function araziBitti(a, o){ araziYol.delete(a); araziKoy(a, o);
  if(o.durum === -1) setTimeout(() => { if(araziDos.get(a) === o) araziDos.delete(a); }, 30000);     // 30 s sonra yeniden denenebilir
  if(araziImza() === araziGor && performance.now() - araziSonT >= araziBekle) araziPompa();   // görünüm duruyorsa boşalan yuvaya sıradaki istek hemen
  araziCizIste(); }
const araziImza = () => `${V.k},${V.ox},${V.oy},${EW},${EH}`;
// gelen döşemeler en çok 150 ms'de bir çizdirir (her döşemede bütün harita yeniden çiziliyordu); sıradaki isteği
// araziCiz açar. Görünüm değişiyorsa çizim zaten her karede, bu bekleme bir şey geciktirmez
let araziCizZaman = 0, araziSonCiz = 0;
function araziCizIste(){ if(araziCizZaman) return;
  araziCizZaman = setTimeout(() => { araziCizZaman = 0; araziSonCiz = performance.now(); cizIste(); }, Math.max(0, 150 - (performance.now() - araziSonCiz))); }
function araziBaslat(a){ const [z, x, y] = a.split("/").map(Number);
  if(araziIsci){ araziYol.set(a, {iptal: () => { araziIsciBek.delete(a); araziIsci.postMessage({iptal: a}); }});
    araziIsciBek.set(a, d => araziBitti(a, d.hata ? {durum: -1} : {durum: 1, c: d.c, r: d.r}));
    araziIsci.postMessage({id: a, url: ARAZI_ADRES(z, x, y), z, y}); return; }
  const im = new Image(); im.crossOrigin = "anonymous";
  araziYol.set(a, {iptal: () => { im.onload = im.onerror = null; im.src = ""; }});
  im.onload = () => { let o; try { o = araziGolge(im, z, y); o.durum = 1; } catch(e){ o = {durum: -1}; } araziBitti(a, o); };
  im.onerror = () => araziBitti(a, {durum: -1});
  im.src = ARAZI_ADRES(z, x, y); }
/* zemin.py boya(): yönlü ışık (315 %50, 270 %20, 0 %20, 225 %10; yükseklik açısı 45°), 128 nötr; deniz tabanı zayıf (%35).
   Renk (Yükseklik katmanı, yalnız z11-12): ARAZI_DURAK rampası, yalnız karada. Kara/su ayrımı düzlük: SRTM'de su
   yüzeyleri tamamen düz (3×3 komşulukta fark 2 cm'den az), z11-12'de deniz de düz (0 m, derinlik verisi yok), deniz
   altı kara (Flevoland, Hazar çöküntüsü) pürüzlü (ölçüldü). z6-10'da denizde ETOPO1 derinliği var ve ara değer izleri
   kıyı açığında +19 m'ye çıkıyor (Finike körfezi, 10/598/401), karayı güvenle ayırmak olmuyor: orada renk kendi
   zeminimizden. Su saydam, kıyı şeridi hariç (aşağıda) */
let araziRampa = null;
function araziHesap(p, z, ty, rampa){
  const N = 256, h = new Float32Array(N*N);
  for(let i=0;i<N*N;i++) h[i] = p[4*i]*256 + p[4*i+1] + p[4*i+2]/256 - 32768;
  const boya_ = z >= 11, o = new Uint8ClampedArray(4*N*N), ro = boya_ ? new Uint8ClampedArray(4*N*N) : null;
  const n = 2**z, D_ = Math.PI/180, sa = Math.SQRT1_2, ca = Math.SQRT1_2, kara = new Uint8Array(N*N);
  // dört ışığın ağırlıklı toplamı normale göre doğrusal: Σw(sa + ca(nx·sin + ny·cos))/nn = (sa + ca(nx·A + ny·B))/nn
  let A = 0, B = 0; for(const [az, w] of [[315, .5], [270, .2], [0, .2], [225, .1]]){ A += w*Math.sin(az*D_); B += w*Math.cos(az*D_); }
  for(let r=0;r<N;r++){
    const lat = mercLat(ty + (r + 0.5)/N, n), m = 40075016.686*Math.cos(lat*D_)/(N*n);   // piksel, metre (Mercator yerel ölçeği)
    // abartı zemin.py'deki gibi ölçekle azalır, ama en az 1: formül 1-2 km'lik pikseller için; 60 m'de ~0,2 verip dağları düzlüyordu
    const zEs = Math.log2(39135.8/Math.max(m, 1)), abart = Math.max(1, Math.min(2, 2*2**((4 - zEs)*0.6)));
    const r0 = Math.max(0, r-1), r1 = Math.min(N-1, r+1), fy = abart/((r1 - r0)*m);
    for(let q=0;q<N;q++){ const q0 = Math.max(0, q-1), q1 = Math.min(N-1, q+1), i = r*N+q;
      const ny = (h[r1*N+q] - h[r0*N+q])*fy, nx = -(h[r*N+q1] - h[r*N+q0])*abart/((q1 - q0)*m);
      let v = ((sa + ca*(nx*A + ny*B))/Math.sqrt(nx*nx + ny*ny + 1) - sa)*260; if(h[i] <= 0) v *= 0.35;
      const k = 4*i; o[k] = o[k+1] = o[k+2] = 128 + v; o[k+3] = 255; } }
  if(!boya_) return [o, null];
  // "düz" (3×3 komşulukta fark < 2 cm), ayrılabilir: önce satırda, sonra sütunda en büyük/en küçük
  const ust = new Float32Array(N*N), alt = new Float32Array(N*N);
  for(let r=0;r<N;r++) for(let q=0;q<N;q++){ const i = r*N+q, a = h[i], b = h[r*N+Math.max(0, q-1)], c = h[r*N+Math.min(N-1, q+1)];
    ust[i] = Math.max(a, b, c); alt[i] = Math.min(a, b, c); }
  for(let r=0;r<N;r++) for(let q=0;q<N;q++){ const i = r*N+q, u = r > 0 ? i-N : i, d = r < N-1 ? i+N : i;
    if(Math.max(ust[i], ust[u], ust[d]) - Math.min(alt[i], alt[u], alt[d]) < 0.02) kara[i] = 1; }   // şimdilik "düz" işareti
  // su = düz maskenin 5×5 açılımı (aşındır, genişlet): polder tarlası gibi küçük düz parçalar kara kalır, göl ve deniz biçimini korur
  const sur = (a, az_) => { const b = new Uint8Array(N*N), t = new Uint8Array(N*N);
    for(let r=0;r<N;r++) for(let q=0;q<N;q++){ let v = az_; for(let d=-2; d<=2; d++){ const x_ = a[r*N+Math.max(0, Math.min(N-1, q+d))]; if(x_ !== az_){ v = x_; break; } } t[r*N+q] = v; }
    for(let r=0;r<N;r++) for(let q=0;q<N;q++){ let v = az_; for(let d=-2; d<=2; d++){ const x_ = t[Math.max(0, Math.min(N-1, r+d))*N+q]; if(x_ !== az_){ v = x_; break; } } b[r*N+q] = v; }
    return b; };
  const su = sur(sur(kara, 1), 0);
  for(let i=0;i<N*N;i++){ kara[i] = su[i] ? 0 : 1; if(kara[i]){ const j = 3*Math.max(0, Math.min(6000, Math.round(h[i]))), k = 4*i;
    ro[k] = rampa[j]; ro[k+1] = rampa[j+1]; ro[k+2] = rampa[j+2]; ro[k+3] = 255; } }
  // su: kıyıdan ~3 km içinde zemin.py'nin sığ deniz rengi + kıyı köpüğü (6 km'de söner), dışa doğru saydamlaşıp kendi
  // derinlik renkli zeminimize karışır; yoksa 1,2 km'lik zeminin kara rengi denize bulanık bir şerit olarak taşıyordu
  const uz = new Float32Array(N*N).fill(1e9), D2 = Math.SQRT2;            // karaya uzaklık, piksel (iki geçişli pah)
  for(let i=0;i<N*N;i++) if(kara[i]) uz[i] = 0;
  for(let r=0;r<N;r++) for(let q=0;q<N;q++){ const i = r*N+q; let v = uz[i];
    if(q > 0) v = Math.min(v, uz[i-1] + 1); if(r > 0){ v = Math.min(v, uz[i-N] + 1); if(q > 0) v = Math.min(v, uz[i-N-1] + D2); if(q < N-1) v = Math.min(v, uz[i-N+1] + D2); } uz[i] = v; }
  for(let r=N-1;r>=0;r--) for(let q=N-1;q>=0;q--){ const i = r*N+q; let v = uz[i];
    if(q < N-1) v = Math.min(v, uz[i+1] + 1); if(r < N-1){ v = Math.min(v, uz[i+N] + 1); if(q < N-1) v = Math.min(v, uz[i+N+1] + D2); if(q > 0) v = Math.min(v, uz[i+N-1] + D2); } uz[i] = v; }
  const SIG = [0.135, 0.300, 0.320], KOP = [0.07, 0.12, 0.13];
  for(let r=0;r<N;r++){ const lat = mercLat(ty + (r + 0.5)/N, n), km = 40075.016686*Math.cos(lat*D_)/(N*n), e = Math.min(1, Math.abs(lat)/60);
    const t0 = [0.90, 1.07, 1.05].map((v, i) => v*(1 - e) + [1.03, 0.98, 0.95][i]*e);
    for(let q=0;q<N;q++){ const i = r*N+q; if(kara[i]) continue; const d = uz[i]*km; if(d >= 3) continue;
      const kp = Math.max(0, 1 - d/6), al = 1 - d/3, k = 4*i;
      for(let j=0;j<3;j++) ro[k+j] = (SIG[j]*t0[j] + KOP[j]*kp)*255;
      ro[k+3] = 255*al*al*(3 - 2*al); } }
  return [o, ro]; }
// ana iş parçacığı yolu (Worker ya da OffscreenCanvas yoksa)
function araziGolge(im, z, ty){
  const N = 256, c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d", {willReadFrequently: true});
  g.drawImage(im, 0, 0); const [o, ro] = araziHesap(g.getImageData(0, 0, N, N).data, z, ty, araziRampaAl());
  g.putImageData(new ImageData(o, N, N), 0, 0); if(!ro) return {c, r: null};
  const rc = document.createElement("canvas"); rc.width = rc.height = N; rc.getContext("2d").putImageData(new ImageData(ro, N, N), 0, 0);
  return {c, r: rc}; }
const araziRampaAl = () => araziRampa || (araziRampa = Uint8Array.from({length: 3*6001}, (_, i) => Math.round(araziRenk(Math.floor(i/3))[i%3])));
/* Worker (5 Aralık ölçümü: ana iş parçacığında döşeme başına 5-16 ms, CPU 4 kat yavaşken 40-46 ms; bir görünüm ~50
   döşeme, kaydırma takılıyordu). İndirme, PNG çözme ve hesap Worker'da; geriye ImageBitmap gelir. Worker kodu bu
   dosyadaki fonksiyonların kendi kaynağından kurulur (ayrı dosya, yayın listesi ve önbellek değişmez). */
let araziIsci = null;
try { if(typeof Worker === "function" && typeof OffscreenCanvas === "function" && typeof createImageBitmap === "function"){
  const kod = `const DEG = Math.PI/180, mercLat = ${mercLat.toString()};\n${araziHesap.toString()}\nlet rampa = null; const kes = new Map();
onmessage = async e => { const d = e.data; if(d.rampa){ rampa = d.rampa; return; }
  if(d.iptal){ const a = kes.get(d.iptal); if(a){ a.abort(); kes.delete(d.iptal); } return; }
  const ac = new AbortController(); kes.set(d.id, ac);
  try { const y = await fetch(d.url, {signal: ac.signal, mode: "cors"}); if(!y.ok) throw new Error(y.status);
    const bm = await createImageBitmap(await y.blob()), cv = new OffscreenCanvas(256, 256), g = cv.getContext("2d", {willReadFrequently: true});
    g.drawImage(bm, 0, 0); bm.close(); const [o, ro] = araziHesap(g.getImageData(0, 0, 256, 256).data, d.z, d.y, rampa);
    g.putImageData(new ImageData(o, 256, 256), 0, 0); const c = cv.transferToImageBitmap(); let r = null;
    if(ro){ g.putImageData(new ImageData(ro, 256, 256), 0, 0); r = cv.transferToImageBitmap(); }
    kes.delete(d.id); postMessage({id: d.id, c, r}, r ? [c, r] : [c]); }
  catch(err){ kes.delete(d.id); if(!ac.signal.aborted) postMessage({id: d.id, hata: String(err)}); } };`;
  araziIsci = new Worker(URL.createObjectURL(new Blob([kod], {type: "text/javascript"})));
  araziIsci.postMessage({rampa: araziRampaAl()});
  araziIsci.onmessage = e => { const d = e.data, b = araziIsciBek.get(d.id); if(!b) return; araziIsciBek.delete(d.id); b(d); };
  araziIsci.onerror = () => { araziIsci = null; };               // kurulamadıysa ana iş parçacığı yolu
} } catch(e){ araziIsci = null; }
const araziIsciBek = new Map();
// ekrandaki Mercator döşemeleri (en çok ~90; fazlaysa bir seviye kaba)
function araziGorunen(){ let z = araziZ();
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(EW, EH);
  const kes = v => Math.max(-85.05, Math.min(85.05, v));
  let n, x0, x1, y0, y1;
  for(;;){ n = 2**z; x0 = Math.max(0, Math.floor((l0+180)/360*n)); x1 = Math.min(n-1, Math.floor((l1+180)/360*n));
    y0 = Math.max(0, Math.floor(mercY(kes(a1), n))); y1 = Math.min(n-1, Math.floor(mercY(kes(a0), n)));
    if((x1-x0+1)*(y1-y0+1) <= 90 || z <= 6) break; z--; }
  return {z, n, x0, x1, y0, y1}; }
function araziHazir(){ if(!araziGerek()) return true; const {z, x0, x1, y0, y1} = araziGorunen();
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){ const o = araziDos.get(`${z}/${x}/${y}`); if(!o || o.durum !== 1) return false; }
  return true; }
// bir döşemeyi (ya da üst seviyedeki atasının ilgili parçasını) eşit dereceli haritaya enlem şeritleriyle çizer
function araziParca(hx, tuval, sx, sy, sb, z, x, y){ const n = 2**z, serit = z >= 9 ? 2 : z >= 7 ? 4 : 8;
  const lo0 = x/n*360 - 180, lo1 = (x+1)/n*360 - 180;
  for(let s=0;s<serit;s++){
    const [px0, py0] = ekranA(lo0, mercLat(y + s/serit, n)), [px1, py1] = ekranA(lo1, mercLat(y + (s+1)/serit, n));
    const X0 = Math.floor(px0*dpr), Y0 = Math.floor(py0*dpr), X1 = Math.ceil(px1*dpr), Y1 = Math.ceil(py1*dpr);
    hx.drawImage(tuval, sx, sy + s*sb/serit, sb, sb/serit, X0, Y0, X1 - X0, Y1 - Y0); } }
// ne: "c" gölge, "r" renk. Hazır olmayan döşemenin yerine elde olan en yakın ata büyütülür; istek listesini de kurar
function araziCiz(hx, ne = "c"){ const {z, x0, x1, y0, y1} = araziGorunen();
  const liste = [], cx_ = (x0 + x1)/2, cy_ = (y0 + y1)/2;
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){ const a = `${z}/${x}/${y}`, o = araziDos.get(a);
    if(o && o.durum === 1){ araziDos.delete(a); araziDos.set(a, o); if(o[ne]) araziParca(hx, o[ne], 0, 0, 256, z, x, y); continue; }
    if(!o) liste.push([(x - cx_)**2 + (y - cy_)**2, a]);
    for(let d=1; z-d >= 6; d++){ const f = 2**d, p = araziDos.get(`${z-d}/${x>>d}/${y>>d}`);
      if(p && p.durum === 1){ const sb = 256/f; if(p[ne]) araziParca(hx, p[ne], (x%f)*sb, (y%f)*sb, sb, z, x, y); break; } } }
  if(ne !== "c") return;
  araziIste = liste.sort((a, b) => a[0] - b[0]).map(v => v[1]);
  // Görünüm son değişiminden beri "araziBekle" kadar durduysa istek açılır. Eskiden aynı görünümde ikinci bir çizim (aynı
  // karede hareketin çizimi ve gelen döşemenin istediği çizim) beklemeden açıyordu: hızlı yakınlaşma ara seviyelerin
  // döşemelerini yine istiyordu (CI'da tek harekette 88-117, yerelde 36-156 istek). Bekleme kare aralığına da uyar: kareler
  // seyrekse (yavaş telefon, yazılımsal GPU) hareket içindeki aralığın 2,5 katı; 1 s'den uzun duraklama yeni harekettir.
  const gor = araziImza(), t = performance.now();
  if(gor === araziGor){ if(t - araziSonT >= araziBekle){ clearTimeout(araziZaman); araziPompa(); } return; }
  const d = t - araziSonT; araziAralik = d < 1000 ? 0.5*araziAralik + 0.5*d : 0; araziSonT = t;
  araziGor = gor; araziBekle = Math.max(120, 2.5*araziAralik);
  clearTimeout(araziZaman); araziZaman = setTimeout(araziPompa, araziBekle); }
const hamAl = kat => (z, x, y, eski) => { const o = doseme(kat, z, x, y); return o.durum === 1 ? o.img : o.durum === -1 ? false : null; };
function ciz(){ renkliButce = RENK_BUTCE;
  const W = zc.width, H = zc.height;
  zx.setTransform(1, 0, 0, 1, 0, 0); zx.globalCompositeOperation = "source-over"; zx.globalAlpha = 1;
  zx.fillStyle = "#0b141a"; zx.fillRect(0, 0, W, H);
  // Hareket sırasında yumuşatma yok (12 Aralık, sahibi: "piksellik kapalı olduğu zaman aşırı donuyor, pikselliği açınca kullanılabilir
  // oluyor"): döşemeler her karede ~0,55-1,1 kat ölçeklenir; yumuşatarak ölçeklemek kareyi CPU x4'te 94 ms'den 162-181 ms'ye
  // çıkarıyordu (zemin, katman ve gölge döşemeleri). Görünüm son HAREKET_MS içinde değiştiyse kare en yakın pikselle çizilir;
  // durunca bir kez yumuşak çizilir. Piksellik ayarı açıksa her zaman en yakın piksel.
  const imza = V.k + "," + V.ox + "," + V.oy, simdi = performance.now();
  if(imza !== sonGorunum){ sonGorunum = imza; sonHareket = simdi; }
  const hareket = simdi - sonHareket < HAREKET_MS;
  if(hareket){ clearTimeout(yumusakZ); yumusakZ = setTimeout(cizIste, HAREKET_MS + 20); }
  const yumusak = !S.piksel && !hareket;
  zx.imageSmoothingEnabled = yumusak; zx.imageSmoothingQuality = "high";
  const zz = dosemeleriCiz("zemin", D.dizin.zemin.ust, hamAl("zemin"), true);
  let zKat = zz;
  const k = S.katman;
  // Yükseklik katmanı yakında: renk de gerçek yükseklikten (kendi zeminimiz ~1,2 km, renk vadileri tutmuyordu)
  if(k === "yukseklik" && araziGerek()) araziCiz(zx, "r");
  if(k === "kop") zKat = dosemeleriCiz("kop", D.dizin.kop.ust, S.izole ? (z, x, y) => { const o = doseme("kop", z, x, y); if(o.durum === -1) return false; return izoleDoseme(z, x, y); } : hamAl("kop"));
  else if(k === "sicaklik" || k === "yagis" || k === "kar") zKat = dosemeleriCiz(k === "kar" ? "kar" : (k === "sicaklik" ? "t0" : "p0"), 3, (z, x, y) => renkliDoseme(k, z, x, y));
  else if(k === "tarim"){ const a = tarimKat(); zKat = dosemeleriCiz(a, D.dizin[a].ust, hamAl(a)); }
  else if(k === "gaez") zKat = dosemeleriCiz(S.tarimSu === "yagmur" ? "gz" : "gzi", D.dizin.gz.ust, hamAl(S.tarimSu === "yagmur" ? "gz" : "gzi"));
  else if(k === "tarimg") zKat = dosemeleriCiz("tg", D.dizin.tg.ust, hamAl("tg"));
  else if(k === "gorunum" && GO()) zKat = dosemeleriCiz("gt", D.dizin.gt.ust, hamAl("gt"));
  else if(k === "kaya" && KY()){ const a = yuzeyAcik() ? "kyu" : "ky"; zKat = dosemeleriCiz(a, D.dizin[a].ust, hamAl(a)); }
  else if(k === "levha" && LV.j){ const c = levhaTuval(); if(c){ zx.save(); zx.globalAlpha = 0.42; zx.imageSmoothingEnabled = false;
      const [a, b] = ekranA(-180, 90); zx.drawImage(c, a*dpr, b*dpr, 360*V.k*dpr, 180*V.k*dpr); zx.restore(); } }
  else if(k === "toprak" && TP()){ const a = toprakKat(); zKat = dosemeleriCiz(a, D.dizin[a].ust, hamAl(a)); }
  else if((k === "bitki" || k === "hayvan") && YS()){ const a = yasamKat(); zKat = dosemeleriCiz(a, D.dizin[a].ust, hamAl(a)); }
  else if(k === "dolasim"){ zx.fillStyle = "rgba(11,17,22,.45)"; zx.fillRect(0, 0, W, H);
    const s = sstAy(S.ay); if(s){ zx.imageSmoothingEnabled = yumusak;
      const [a, b] = ekranA(-180, 90); zx.drawImage(s, a*dpr, b*dpr, 360*V.k*dpr, 180*V.k*dpr); }
    zx.globalCompositeOperation = "destination-over"; zx.fillStyle = "#0b141a"; zx.fillRect(0, 0, W, H); zx.globalCompositeOperation = "source-over";
    // kara üstte koyu zemin: deniz sıcaklığı yalnız denizde
    zx.globalAlpha = 0.85; dosemeleriCiz("kop", 2, (z, x, y) => karaMaske(z, x, y)); zx.globalAlpha = 1; }
  if(S.kabartma){
    if(araziGerek()){
      // yakında: önce kendi gölgemiz (alt kat), üstüne gerçek yükseklik döşemelerinin gölgesi; birlikte tek seferde karışır
      if(golgeTuval.width !== W || golgeTuval.height !== H){ golgeTuval.width = W; golgeTuval.height = H; }
      golgeX.setTransform(1, 0, 0, 1, 0, 0); golgeX.globalCompositeOperation = "source-over"; golgeX.globalAlpha = 1;
      golgeX.fillStyle = "#808080"; golgeX.fillRect(0, 0, W, H); golgeX.imageSmoothingEnabled = !hareket; golgeX.imageSmoothingQuality = "high";
      dosemeleriCiz("golge", D.dizin.golge.ust, hamAl("golge"), true, golgeX); araziCiz(golgeX);
      // soft-light kanalı 0 ya da 255 olan renge dokunmaz (Köppen'in saf sarısı, moru): renkli katmanlarda hard-light,
      // 128 yine nötr, gölge yarısı çarpar, ışık yarısı açar; yükseklik rampası yumuşak renkli, orada soft-light yeter
      if(k === "yukseklik"){ zx.globalCompositeOperation = "soft-light"; zx.globalAlpha = 1; }
      else { zx.globalCompositeOperation = "hard-light"; zx.globalAlpha = 0.5; }
      zx.drawImage(golgeTuval, 0, 0);
    } else { zx.globalCompositeOperation = "soft-light"; zx.globalAlpha = k === "yukseklik" ? 1 : 0.9;
      dosemeleriCiz("golge", D.dizin.golge.ust, hamAl("golge"), true); }
    zx.globalCompositeOperation = "source-over"; zx.globalAlpha = 1; }
  if(k === "ulasim") ulZeminCiz(zx, yumusak);
  cizgiCiz(); olcCiz(); olcekCubugu(); if(!hareket) cozunurlukYaz(Math.max(zz, zKat)); cerceveDegisti();
}
function karaMaske(z, x, y){ const a = `karam|${z}/${x}_${y}`; { const c = renkliAl(a); if(c !== undefined) return c; }
  const o = doseme("kop", z, x, y); if(o.durum === -1) return false; if(o.durum !== 1) return null;
  const s = pikseller(o.img), c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d"), out = g.createImageData(512, 512);
  { const o = new Uint32Array(out.data.buffer), r = abgr(30, 36, 40); for(let i=0;i<512*512;i++) if(s[4*i+3]) o[i] = r; }
  g.putImageData(out, 0, 0); return renkliKoy(a, c); }

function cizgiCiz(){ const g = cx; g.setTransform(1,0,0,1,0,0); g.clearRect(0, 0, cc.width, cc.height);
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(EW, EH);
  const gor = b => !(b[2] < l0 || b[0] > l1 || b[3] < a0 || b[1] > a1);
  const kmpx = 111.32/V.k;                       // ekranda bir CSS pikselin km'si (ekvator)
  if(S.buz && VEK.buz && (S.katman === "kar" || S.katman === "kop" || S.katman === "yukseklik")){
    g.fillStyle = S.katman === "kop" ? "rgba(236,242,246,.0)" : "rgba(236,242,246,.55)";
    if(S.katman !== "kop"){ g.beginPath(); for(const o of VEK.buz.buz) if(gor(o.kutu)) yolCiz(g, o.p, false);   /* dolguda yol kendiliğinden kapanır; closePath 2.779 çokgende kare başına ~30 ms'ydi (CPU x4) */ g.fill("evenodd"); } }
  if(S.su && VEK.su){
    const enKademe = kmpx > 25 ? 2 : kmpx > 12 ? 3 : kmpx > 5 ? 4 : kmpx > 2 ? 6 : kmpx > 1 ? 8 : 12;   // atlaslardaki gibi: uzakta yalnız ana nehirler
    g.fillStyle = "#1b3640"; g.strokeStyle = "rgba(120,170,185,.55)"; g.lineWidth = dpr*0.8;
    g.beginPath(); for(const o of VEK.su.goller) if(o.k <= enKademe + 1 && gor(o.kutu)) yolCiz(g, o.p, true); g.fill("evenodd"); g.stroke();
    g.lineJoin = g.lineCap = "round";
    if(NEH){ const enK = kmpx > 25 ? 1 : kmpx > 12 ? 2 : kmpx > 5 ? 3 : 4, b = Math.min(1, 0.45 + V.k/40), kd = V.k*dpr, od = V.ox*dpr, pd = V.oy*dpr;
      const yollar = new Map(), esik = 1.5*dpr;
      for(const n of NEH){ const u = n.kutu; if(n.k > enK || u[2] < l0 || u[0] > l1 || u[3] < a0 || u[1] > a1) continue;
        const X = n.X, Y = n.Y, G = n.G, m = X.length; let yol = null, gen = -1, sx = 0, sy = 0;
        for(let i=0;i<m;i++){ const px_ = (X[i] + 180)*kd + od, py_ = (90 - Y[i])*kd + pd, gi = G[Math.max(0, i-1)];
          if(gi !== gen){ if(!yollar.has(gi)) yollar.set(gi, new Path2D()); yol = yollar.get(gi); yol.moveTo(i ? sx : px_, i ? sy : py_); gen = gi;
            if(!i){ sx = px_; sy = py_; continue; } }
          if(i < m - 1 && Math.abs(px_ - sx) + Math.abs(py_ - sy) < esik) continue;
          yol.lineTo(px_, py_); sx = px_; sy = py_; } }
      g.strokeStyle = S.katman === "kop" ? "rgba(20,60,80,.8)" : "rgba(120,170,190,.78)";
      for(const [gi, yol] of yollar){ g.lineWidth = gi/6*b*1.25*dpr; g.stroke(yol); } }
    else for(let kd=0; kd<=enKademe; kd++){ g.beginPath(); let var2 = false;
      for(const o of VEK.su.nehirler) if(o.k === kd && gor(o.kutu)){ yolCiz(g, o.p, false); var2 = true; }
      if(!var2) continue;
      g.strokeStyle = S.katman === "kop" ? "rgba(20,60,80,.75)" : "rgba(112,158,176,.62)";
      g.lineWidth = dpr*Math.max(0.4, 1.1 - kd*0.1)*Math.min(1, 0.35 + V.k/40); g.stroke(); } }
  if(S.katman === "levha" && LV.j) levhaCiz(g, gor);
  if(ulModu()) ulCiz(g, gor, kmpx > 25 ? 1 : kmpx > 12 ? 2 : kmpx > 5 ? 3 : 4);
  const idari = S.sinir ? idariCiz(g, gor) : [];
  if(S.sinir && VEK.sinir){
    // koyu tema haritalarındaki gibi renksiz (CARTO Dark Matter, Esri koyu gri, OpenFreeMap dark): ülke düz ve en
    // kalın, il kesik, ilçe ince kesik ve soluk; ayrım renkle değil kalınlık ve kesikle. Renkli zeminde okunsun diye
    // gri yerine yarı saydam beyaz, altında ince koyu kenar (karlı, açık zeminde de görünür)
    const yakin = Math.min(1, Math.max(0, (V.k - 2)/12));
    g.save(); g.lineJoin = g.lineCap = "round";
    const yol = t => { g.beginPath(); for(const o of VEK.sinir.sinir) if(o.t === t && gor(o.kutu)) yolCiz(g, o.p, false); };
    yol(0); g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = dpr*(1.8 + 0.8*yakin); g.stroke();
    g.strokeStyle = `rgba(255,255,255,${0.65 + 0.2*yakin})`; g.lineWidth = dpr*(0.8 + 0.6*yakin); g.stroke();
    yol(1); g.setLineDash([4*dpr, 3*dpr]); g.strokeStyle = "rgba(255,255,255,.6)"; g.lineWidth = dpr*(0.8 + 0.4*yakin); g.stroke();
    g.restore(); }
  etiketKutu = ulKutu();
  if(S.ad && ETIKET) etiketCiz(g, l0, l1, a0, a1);
  if(S.ad) idariAdCiz(g, idari);
  if(ulRota()) ulNokCiz(g);
  // seçim halkası DOM öğesi (#halka); aranan yerin adı halkanın yanında
  if(isaret && aranan && aranan.lon === isaret[0] && aranan.lat === isaret[1]){ const [a, b] = ekranA(isaret[0], isaret[1]); yaziCiz(g, aranan.ad, a*dpr + 18*dpr, b*dpr + 4*dpr, 13, "#ffffff", 600); }
}
/* ---- yer adları ---- */
let ETIKET = null, aranan = null;
let YAZI_AILE = null;
function yaziCiz(g, s, x, y, boy, renk, kalin = 500){ YAZI_AILE ??= (getComputedStyle(document.documentElement).getPropertyValue("--sans").trim() || "sans-serif");
  g.font = `${kalin} ${boy*dpr}px ${YAZI_AILE}`;
  g.lineJoin = "round"; g.lineWidth = 3*dpr; g.strokeStyle = "rgba(8,12,15,.82)"; g.strokeText(s, x, y); g.fillStyle = renk; g.fillText(s, x, y); }
function etiketCiz(g, l0, l1, a0, a1){
  // Natural Earth MIN_ZOOM web haritası yakınlaştırma düzeyidir; bizim ölçeğimizden eşdeğeri
  const zd = Math.log2(V.k*360/256) + 0.6, gg = gorunen(), kutular = etiketKutu;
  g.textBaseline = "alphabetic"; let n = 0;
  for(const [ad, x, y, mz, bas] of ETIKET){ if(mz > zd) continue;
    const lon = x/100, lat = y/100; if(lon < l0 || lon > l1 || lat < a0 || lat > a1) continue;
    const [sx, sy] = ekranA(lon, lat), boy = bas ? 12.5 : mz < zd - 2 ? 12 : 11;
    if(sy < gg.ust + 8 || sy > gg.h - 6 || sx > gg.w - 20 || (aranan && aranan.ad === ad)) continue;   // başlığın ve panelin altına yazma
    g.font = `${bas ? 600 : 500} ${boy*dpr}px sans-serif`; const w = g.measureText(ad).width/dpr + 8;
    const k = [sx - 8, sy - boy - 6, sx + w + 6, sy + 8];   // aralarında boşluk kalsın
    if(kutular.some(b => !(k[2] < b[0] || k[0] > b[2] || k[3] < b[1] || k[1] > b[3]))) continue;
    kutular.push(k);
    g.fillStyle = "rgba(8,12,15,.8)"; g.fillRect(sx*dpr - 2.5*dpr, sy*dpr - 2.5*dpr, 5*dpr, 5*dpr);
    g.fillStyle = bas ? "#f3e6c8" : "#e8e4da"; g.fillRect(sx*dpr - 1.5*dpr, sy*dpr - 1.5*dpr, 3*dpr, 3*dpr);
    yaziCiz(g, ad, sx*dpr + (ulRota() && ulNok.some(n => Math.abs(n.lon - lon) + Math.abs(n.lat - lat) < 14/V.k) ? 11 : 5)*dpr, sy*dpr + 4*dpr, boy, bas ? "#f3e6c8" : "#e8e4da", bas ? 600 : 500);
    if(++n > 260) break; } }

/* ---- idari sınırlar (il, ilçe) ---- */
let IDARI = null, etiketKutu = [];
const idariOnbellek = new Map();
const IDARI_K = {1: 9, 2: 55};                     // bu ölçekten (V.k) yakında çizilir
function idariDoseme(kad, x, y){ const a = kad + "/" + x + "_" + y; let o = idariOnbellek.get(a); if(o) return o;
  o = {hazir:false, f:[], c:[]}; idariOnbellek.set(a, o);
  if(!IDARI[kad].set.has(x + "_" + y)){ o.hazir = true; o.soz = Promise.resolve(o); return o; }
  o.soz = fetch(`veri/idari/${a}.json`, {priority: "low"}).then(r => r.json()).then(d => { const s = 1/d.q, sc = 1/d.o;
    o.c = d.c.map(h => { const p = new Float32Array(h.length); let x = 0, y = 0, b = [180, 90, -180, -90];
      for(let i=0;i<h.length;i+=2){ x += h[i]; y += h[i+1]; p[i] = x*sc; p[i+1] = y*sc;
        if(p[i] < b[0]) b[0] = p[i]; if(p[i] > b[2]) b[2] = p[i]; if(p[i+1] < b[1]) b[1] = p[i+1]; if(p[i+1] > b[3]) b[3] = p[i+1]; }
      return {p, b}; });
    o.f = d.f.map(([ad, ulke, lp, hs]) => { let b = [180, 90, -180, -90];
      const rs = hs.map(h => { const p = new Float32Array(h.length); let x = 0, y = 0;
        for(let i=0;i<h.length;i+=2){ x += h[i]; y += h[i+1]; p[i] = x*s; p[i+1] = y*s;
          if(p[i] < b[0]) b[0] = p[i]; if(p[i] > b[2]) b[2] = p[i]; if(p[i+1] < b[1]) b[1] = p[i+1]; if(p[i+1] > b[3]) b[3] = p[i+1]; }
        return p; });
      return {ad, ulke, lp, rs, b, an: ad + "|" + lp[0] + "|" + lp[1]}; });
    o.hazir = true; cizIste(); return o; }).catch(() => { o.hazir = true; return o; });
  return o; }
function icinde(f, lon, lat){ if(lon < f.b[0] || lon > f.b[2] || lat < f.b[1] || lat > f.b[3]) return false;
  let ic = false;
  for(const p of f.rs){ const n = p.length/2;
    for(let i=0, j=n-1; i<n; j=i++){ const xi = p[2*i], yi = p[2*i+1], xj = p[2*j], yj = p[2*j+1];
      if((yi > lat) !== (yj > lat) && lon < (xj - xi)*(lat - yi)/(yj - yi) + xi) ic = !ic; } }
  return ic; }
async function idariBul(lon, lat){ if(!IDARI) return [];
  return Promise.all([2, 1].map(async kad => { const n = 2**IDARI[kad].z, dd = 180/n, x = Math.floor((lon+180)/dd), y = Math.floor((90-lat)/dd);
    const d = await idariDoseme(kad, Math.min(2*n-1, x), Math.min(n-1, y)).soz;
    return d.f.find(f => icinde(f, lon, lat)) || null; })); }   // [ilçe, il]
function idariCiz(g, gor){ if(!IDARI) return [];
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(EW, EH), cizilen = [];
  for(const kad of [1, 2]){ if(V.k < IDARI_K[kad]) continue;
    const n = 2**IDARI[kad].z, dd = 180/n, gorulen = new Set();
    const x0 = Math.max(0, Math.floor((l0+180)/dd)), x1 = Math.min(2*n-1, Math.floor((l1+180)/dd));
    const y0 = Math.max(0, Math.floor((90-a1)/dd)), y1 = Math.min(n-1, Math.floor((90-a0)/dd));
    const ka = kad === 1 ? Math.min(1, (V.k - IDARI_K[1])/6 + 0.4) : Math.min(1, (V.k - IDARI_K[2])/40 + 0.35);
    g.save(); g.setLineDash(kad === 1 ? [6*dpr, 4*dpr] : [2*dpr, 3*dpr]);
    g.strokeStyle = kad === 1 ? `rgba(255,255,255,${0.6*ka})` : `rgba(255,255,255,${0.38*ka})`;
    g.lineWidth = dpr*(kad === 1 ? 1.0 : 0.7); g.beginPath();
    for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){ const d = idariDoseme(kad, x, y);
      for(const l of d.c) if(gor(l.b)) yolCiz(g, l.p, false);                 // iç sınırlar (kıyı ve ülke sınırı yok)
      for(const f of d.f){ if(gorulen.has(f.an) || !gor(f.b)) continue; gorulen.add(f.an); cizilen.push([kad, f]); } }
    g.stroke(); g.restore(); }
  return cizilen; }
function idariAdCiz(g, cizilen){ const gg = gorunen();
  // il adları uzakta, ilçe adları yakında; şehir adlarıyla çakışan atlanır
  const ilce = V.k >= IDARI_K[2] + 45;
  for(const [kad, f] of cizilen){ if(kad === 1 && ilce && V.k > 160) continue; if(kad === 2 && !ilce) continue;
    const [sx, sy] = ekranA(f.lp[0], f.lp[1]); if(sy < gg.ust + 8 || sy > gg.h - 6 || sx < 4 || sx > gg.w - 20) continue;
    const alan = (f.b[2] - f.b[0])*(f.b[3] - f.b[1])*V.k*V.k; if(alan < (kad === 1 ? 2500 : 1800)) continue;   // ekranda küçük birime yazma
    const s = kad === 1 ? f.ad.toLocaleUpperCase("tr") : f.ad, boy = kad === 1 ? 10.5 : 10.5;
    g.font = `${kad === 1 ? 600 : 500} ${boy*dpr}px sans-serif`; if(kad === 1) g.letterSpacing = 1.2*dpr + "px";
    const w = g.measureText(s).width/dpr, k = [sx - w/2 - 6, sy - boy - 4, sx + w/2 + 6, sy + 6];
    if(etiketKutu.some(b => !(k[2] < b[0] || k[0] > b[2] || k[3] < b[1] || k[1] > b[3]))){ g.letterSpacing = "0px"; continue; }
    etiketKutu.push(k); g.textAlign = "center";
    yaziCiz(g, s, sx*dpr, sy*dpr, boy, kad === 1 ? "#dedad2" : "#c4c0b8", kad === 1 ? 600 : 500);
    g.textAlign = "start"; g.letterSpacing = "0px"; } }

/* ---- arama ---- */
let YER = null;
const katla = s => s.replace(/ı/g, "i").replace(/İ/g, "i").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
async function yerYukle(){ if(YER) return YER;
  const d = await fetch("veri/yerler.json").then(r => r.json());
  d.ad = d.y.map(e => katla(e[0])); d.anahtar = d.y.map(e => e[6] ? katla(e[6]) : "");
  return YER = d; }
function yerAra(q){ const d = YER, k = katla(q); if(!k) return [];
  const sonuc = [];
  for(let i=0;i<d.y.length;i++){ const a = d.ad[i]; let p = 0;
    if(a === k) p = 4; else if(a.startsWith(k)) p = 3; else if(a.includes(" " + k) || a.includes("-" + k)) p = 2;
    else { const n = d.anahtar[i]; if(n){ if(("|" + n + "|").includes("|" + k + "|")) p = 2.5; else if(("|" + n).includes("|" + k)) p = 1.5; else if(n.includes(" " + k)) p = 1; } }
    if(p) sonuc.push([p*100 + d.y[i][4], i]); }
  return sonuc.sort((a, b) => b[0] - a[0]).slice(0, 40).map(s => s[1]); }
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function aramaYaz(){ const q = $("#ara-kutu").value.trim(), el = $("#ara-sonuc"), osm = $("#ara-osm");
  $("#osm-sonuc").innerHTML = ""; $("#osm-not").hidden = true;
  osm.hidden = q.length < 2; osm.textContent = `OpenStreetMap'te ara: “${q}”`;
  $("#ara-not").hidden = !!q;
  if(!YER || !q){ el.innerHTML = ""; return; }
  const s = yerAra(q);
  el.innerHTML = s.length ? s.map(i => { const e = YER.y[i], ulke = YER.ulke[e[5]], tip = YER.tip[e[3]];
    const ek = e[6] && e[3] > 1 ? e[6].split("|").find(x => / m$/.test(x)) : "";
    return `<button class="yer" role="option" data-i="${i}">${esc(e[0])}<small>${tip}${ek ? " · " + ek : ""}${ulke ? " · " + esc(ulke) : ""} · ${konumYaz(e[1]/100, e[2]/100)}</small></button>`; }).join("")
    : `<p class="not">Çevrimdışı dizinde bulunamadı.</p>`;
  el.querySelectorAll(".yer").forEach(b => b.onclick = () => { const e = YER.y[+b.dataset.i];
    yereGit(e[0], e[1]/100, e[2]/100, e[7] ? e[7].map(v => v/100) : null, YER.tip[e[3]]); }); }
let osmSon = 0; const osmOnbellek = new Map();
async function osmAra(){ const q = $("#ara-kutu").value.trim(); if(q.length < 2) return;
  const el = $("#osm-sonuc");
  let s = osmOnbellek.get(q);
  if(!s){ const bekle = osmSon + 1100 - Date.now(); if(bekle > 0) await new Promise(r => setTimeout(r, bekle));   // Nominatim: saniyede en çok 1 istek
    osmSon = Date.now(); el.innerHTML = `<p class="not">OpenStreetMap'te aranıyor…</p>`;
    try { const u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=10&accept-language=tr&q=" + encodeURIComponent(q);
      s = await fetch(u, {headers:{"Accept":"application/json"}}).then(r => { if(!r.ok) throw new Error(r.status); return r.json(); });
      osmOnbellek.set(q, s); }
    catch(e){ el.innerHTML = `<p class="not">OpenStreetMap'e ulaşılamadı (${esc(e.message)}). İnternet yoksa yalnız çevrimdışı dizin çalışır.</p>`; return; } }
  if($("#ara-kutu").value.trim() !== q) return;
  $("#osm-not").hidden = false;
  el.innerHTML = s.length ? s.map((o, i) => `<button class="yer" role="option" data-i="${i}">${esc(o.name || o.display_name.split(",")[0])}<small>${esc(o.display_name)}</small></button>`).join("")
    : `<p class="not">OpenStreetMap'te de bulunamadı.</p>`;
  el.querySelectorAll(".yer").forEach(b => b.onclick = () => { const o = s[+b.dataset.i], bb = o.boundingbox.map(Number);
    yereGit(o.name || o.display_name.split(",")[0], +o.lon, +o.lat, [bb[2], bb[0], bb[3], bb[1]], o.addresstype || o.type); }); }
function yereGit(ad, lon, lat, kutu, tip){
  levhaKapat($("#ara-levha"), false);
  const g = gorunen(), ust = 80, alt = 20;
  let k;
  if(kutu && (kutu[2] - kutu[0] > 0.02 || kutu[3] - kutu[1] > 0.02)){
    const gw = Math.max(0.05, kutu[2] - kutu[0]), gh = Math.max(0.05, kutu[3] - kutu[1]);
    k = Math.min((g.w - 40)/gw, (g.h - ust - alt - 260)/gh); }
  else k = /doruk|peak|volcano/.test(tip) ? 260 : /şehir|başkent|city|town/.test(tip) ? 160 : 400;
  k = Math.max(4, Math.min(k, 600));
  const hedef = {k, lon, lat}, bas = {k: V.k, lon: ekranDen(g.w/2, g.h/2)[0], lat: ekranDen(g.w/2, g.h/2)[1]}, t0 = performance.now(), sure = 700;
  aranan = {ad, lon, lat}; secimKapat();
  const adim = now => { let t = Math.min(1, (now - t0)/sure); t = t < .5 ? 2*t*t : 1 - (-2*t + 2)**2/2;
    V.k = Math.exp(Math.log(bas.k) + (Math.log(hedef.k) - Math.log(bas.k))*t);
    const clon = bas.lon + (hedef.lon - bas.lon)*t, clat = bas.lat + (hedef.lat - bas.lat)*t;
    const gg = gorunen(); V.ox = gg.w/2 - (clon + 180)*V.k; V.oy = (gg.h - 260)/2 + 40 - (90 - clat)*V.k; sinirla(); cizIste();
    if(t < 1) requestAnimationFrame(adim);
    else { aranan = {ad, lon, lat}; noktaSec(lon, lat, true); } };
  requestAnimationFrame(adim); }
$("#ara-ac").onclick = () => { levhaAc($("#ara-levha")); yerYukle().then(aramaYaz); setTimeout(() => $("#ara-kutu").focus(), 60); };
$("#ara-kutu").addEventListener("input", aramaYaz);
$("#ara-form").onsubmit = e => { e.preventDefault(); osmAra(); };
$("#ara-osm").onclick = osmAra;

let olcekSon = [];   // yalnız değişince yazılır
function olcekCubugu(){ const g = gorunen(); const [, lat] = ekranDen(g.w/2, g.h/2);
  const kmPx = 111.32*Math.cos(Math.min(85, Math.abs(lat))*DEG)/V.k; const hedef = kmPx*110;
  const adim = [1,2,5,10,20,50,100,200,500,1000,2000,5000].find(a => a >= hedef*0.5) || 5000;
  const en = Math.round(adim/kmPx*2)/2; if(en === olcekSon[0] && adim === olcekSon[1]) return; olcekSon = [en, adim];
  const el = $("#olcekcubugu"); el.querySelector("i").style.width = en + "px"; el.querySelector("span").textContent = adim.toLocaleString("tr-TR") + " km"; }
function cozunurlukYaz(z){ const g = gorunen(); const [, lat] = ekranDen(g.w/2, g.h/2);
  const km = 180/(512*2**z)*111.32, kmc = km*Math.cos(Math.min(85, Math.abs(lat))*DEG);
  $("#cozunurluk-not").textContent = `Şu an çizilen en ince seviye z${z}: bir piksel ekvatorda ${virgul(km.toFixed(km < 10 ? 1 : 0))} km, ekran ortasının enleminde ${virgul(kmc.toFixed(1))} × ${virgul(km.toFixed(1))} km (${(km*kmc).toLocaleString("tr-TR", {maximumFractionDigits: km*kmc < 10 ? 1 : 0})} km²). En ince seviyeler: Köppen z5 (~1,2 km), zemin, kabartma ve yükseklik z5 karada (~1,2 km; denizde z4, ~2,4 km), sıcaklık, yağış ve kar z3 (~4,9 km).`; }

/* ---- parçacıklar (rüzgâr, akıntı) ---- */
let parc = [], animasyon = 0, parcYer = null;
function parcacikBaslat(){ parcYer = {k: V.k, ox: V.ox, oy: V.oy}; cancelAnimationFrame(animasyon); px.setTransform(1,0,0,1,0,0); px.clearRect(0, 0, pc.width, pc.height);
  if(S.katman !== "dolasim") return; const n = Math.round(Math.min(2600, innerWidth*innerHeight/220));
  parc = Array.from({length:n}, () => yeniParcacik());
  const adim = () => { animasyon = requestAnimationFrame(adim); parcacikAdim(); }; adim(); }
function yeniParcacik(){ const g = gorunen(); const [lon, lat] = ekranDen(Math.random()*g.w, Math.random()*g.h); return {lon, lat, yas: Math.random()*80}; }
function parcacikAdim(){ const g = px; g.setTransform(1,0,0,1,0,0);
  g.globalCompositeOperation = "destination-in"; g.fillStyle = "rgba(0,0,0,.9)"; g.fillRect(0, 0, pc.width, pc.height);
  g.globalCompositeOperation = "source-over";
  const ay = S.ay < 0 ? new Date().getMonth() : S.ay, akinti = S.akim === "akinti";
  const hiz = akinti ? 0.9 : 0.045;                  // derece/kare, m/s başına (ekranda okunur hız)
  g.lineWidth = 1.1*dpr; g.strokeStyle = akinti ? "rgba(150,214,236,.85)" : "rgba(240,236,226,.8)"; g.beginPath();
  for(const p of parc){ const f = akinti ? akintiAl(p.lon, p.lat, ay) : ruzgarAl(p.lon, p.lat, ay);
    p.yas--; if(!f || p.yas < 0 || Math.abs(p.lat) > 85){ Object.assign(p, yeniParcacik(), {yas: 40 + Math.random()*60}); continue; }
    const [a, b] = ekranA(p.lon, p.lat); const c = Math.max(0.15, Math.cos(p.lat*DEG));
    const olc = hiz*Math.min(1, 3/V.k)*(akinti ? 1 : 1);
    p.lon += f[0]*olc/c; p.lat += f[1]*olc;
    const [a2, b2] = ekranA(p.lon, p.lat); g.moveTo(a*dpr, b*dpr); g.lineTo(a2*dpr, b2*dpr); }
  g.stroke(); }

/* ---- etkileşim (C tasarımı, Dünyam ile aynı): tek parmak kaydır (atalet), iki parmak yakınlaştır,
   dokun = nokta seç (beklemeden; çift dokunma seçimi geri alıp yakınlaştırır), halkayı sürükle = noktayı taşı ---- */
const dokunus = new Map(); let surukle = null, isaret = null, tiklama = null, akis = null, izler = [], halkaTut = null;
const azHareket = matchMedia("(prefers-reduced-motion: reduce)");
// süre ekranın kare saatinden: o anki saat adımı kısaltıp uzatıyor, harita sekiyordu (29 Aralık)
function hareketDongu(z){ if(!akis) return; const dz = akis.z ? z - akis.z : 16.7; akis.z = z;
  if(akis.tur === "atalet"){ const dt = Math.min(40, dz), k = Math.exp(-dt/325);
    V.ox += akis.vx*dt; V.oy += akis.vy*dt; akis.vx *= k; akis.vy *= k; const o = [V.ox, V.oy]; sinirla();
    if(Math.abs(V.ox - o[0]) > 0.5) akis.vx = 0; if(Math.abs(V.oy - o[1]) > 0.5) akis.vy = 0;
    if(Math.hypot(akis.vx, akis.vy) < 0.02) akis = null; }
  else { if(akis.t0 === null) akis.t0 = z - dz; const u = Math.min(1, (z - akis.t0)/akis.sure), e = 1 - Math.pow(1 - u, 3);
    V.k = akis.k0*Math.pow(akis.k1/akis.k0, e);
    if(akis.p){ const r = V.k/akis.k0; V.ox = akis.p.x - (akis.p.x - akis.x0)*r; V.oy = akis.p.y - (akis.p.y - akis.y0)*r; }
    else { V.ox = akis.x0 + (akis.x1 - akis.x0)*e; V.oy = akis.y0 + (akis.y1 - akis.y0)*e; }
    sinirla(); if(u >= 1) akis = null; }
  cizIste(); parcSifirla(); if(akis) requestAnimationFrame(hareketDongu); }
function gec(hedef, p, sure = 220){ akis = {tur: "gecis", t0: null, sure, k0: V.k, x0: V.ox, y0: V.oy, k1: hedef.k ?? V.k, x1: hedef.ox ?? V.ox, y1: hedef.oy ?? V.oy, p};
  if(azHareket.matches) akis.sure = 1; requestAnimationFrame(hareketDongu); }
function dunyayaDon(){ const h = sigdirDegerleri(); gec(h); }
zc.addEventListener("pointerdown", e => { try{ zc.setPointerCapture(e.pointerId); }catch(_){} akis = null; dokunus.set(e.pointerId, [e.clientX, e.clientY]);
  if(dokunus.size === 1){ surukle = {x: e.clientX, y: e.clientY, ox: V.ox, oy: V.oy, t: performance.now()}; izler = [{x: e.clientX, y: e.clientY, t: e.timeStamp}];
    // ölçüm: köşeyi sürükle (büyüteç), uzun basış parmağın altına köşe koyar
    if(olc){ const i = olcKose(e.clientX, e.clientY), [a, b] = i >= 0 ? ekranA(olc.n[i].lon, olc.n[i].lat) : [0, 0];
      if(i >= 0){ olcSur = {i, id: e.pointerId, dx: a - e.clientX, dy: b - e.clientY, x: e.clientX, y: e.clientY, t: performance.now(), oynadi: false}; surukle = null; return; }
      const id = e.pointerId, x0 = e.clientX, y0 = e.clientY; clearTimeout(olcUzun);
      olcUzun = setTimeout(() => { if(!surukle || dokunus.size !== 1 || !olc) return;
        const q = dokunus.get(id); if(!q || Math.hypot(q[0] - x0, q[1] - y0) > 8) return;
        if(navigator.vibrate) try{ navigator.vibrate(8); }catch(_){}
        olc.n.push(olcNokta(x0, y0)); olcSur = {i: olc.n.length - 1, id, dx: 0, dy: 0, x: x0, y: y0, t: 0, oynadi: true}; surukle = null; olcKartYaz(); cizIste(); }, 300);
      return; }
    if(isaret && !dDurak){ const [a, b] = ekranA(isaret[0], isaret[1]);
      if(Math.hypot(e.clientX - a, e.clientY - b) < 26){ halkaTut = {id: e.pointerId, dx: a - e.clientX, dy: b - e.clientY}; surukle = null; halka.classList.add("ince"); } } }
  else { surukle = null; halkaTut = null; } });
zc.addEventListener("pointermove", e => { if(!dokunus.has(e.pointerId)) return; const once = dokunus.get(e.pointerId); dokunus.set(e.pointerId, [e.clientX, e.clientY]);
  if(olcSur && olcSur.id === e.pointerId && olc){ if(!olcSur.oynadi && Math.hypot(e.clientX - olcSur.x, e.clientY - olcSur.y) < 6) return;
    olcSur.oynadi = true; olc.n[olcSur.i] = olcNokta(e.clientX + olcSur.dx, e.clientY + olcSur.dy); olcKartYaz(); cizIste(); return; }
  if(olc && surukle && Math.hypot(e.clientX - surukle.x, e.clientY - surukle.y) > 8) clearTimeout(olcUzun);
  if(halkaTut && halkaTut.id === e.pointerId){ isaret = ekranDen(e.clientX + halkaTut.dx, e.clientY + halkaTut.dy); cagriYerlestir();
    clearTimeout(halkaTut.z); halkaTut.z = setTimeout(() => noktaOku(false), 60); return; }
  if(dokunus.size === 2){ const [a, b] = [...dokunus.values()]; const eski = [...dokunus.entries()].map(([id, v]) => id === e.pointerId ? once : v);
    const d0 = Math.hypot(eski[0][0]-eski[1][0], eski[0][1]-eski[1][1]), d1 = Math.hypot(a[0]-b[0], a[1]-b[1]);
    const mx = (a[0]+b[0])/2, my = (a[1]+b[1])/2, mx0 = (eski[0][0]+eski[1][0])/2, my0 = (eski[0][1]+eski[1][1])/2;
    if(d0 > 0) yakinlas(d1/d0, mx0, my0, mx - mx0, my - my0); izler = []; return; }
  if(surukle){ V.ox = surukle.ox + e.clientX - surukle.x; V.oy = surukle.oy + e.clientY - surukle.y;
    const x0 = V.ox, y0 = V.oy; sinirla(); surukle.ox += V.ox - x0; surukle.oy += V.oy - y0; cizIste(); parcSifirla();
    const t = e.timeStamp; izler.push({x: e.clientX, y: e.clientY, t}); while(izler.length > 2 && t - izler[0].t > 70) izler.shift(); } });
const birak = e => { if(!dokunus.has(e.pointerId)) return; dokunus.delete(e.pointerId); clearTimeout(olcUzun);
  if(olcSur && olcSur.id === e.pointerId){ const o = olcSur; olcSur = null; buyEl.hidden = true;
    if(!o.oynadi && e.type === "pointerup" && performance.now() - o.t < 350 && o.i === 0 && olc && olc.n.length > 2 && !olc.kapali) olc.kapali = true;
    olcKartYaz(); cizIste(); surukle = null; izler = []; return; }
  if(halkaTut && halkaTut.id === e.pointerId){ clearTimeout(halkaTut.z); halkaTut = null; halka.classList.remove("ince"); noktaSec(isaret[0], isaret[1]); return; }
  if(surukle && dokunus.size === 0){ const d = Math.hypot(e.clientX - surukle.x, e.clientY - surukle.y), simdi = performance.now();
    if(d < 8 && simdi - surukle.t < 400 && e.type === "pointerup"){
      const l = acikLevha();
      if(l){ levhaKapat(l); tiklama = null; }
      else if(olc){
        if(tiklama && simdi - tiklama.t < 300 && Math.hypot(e.clientX - tiklama.x, e.clientY - tiklama.y) < 30){
          if(tiklama.olcNe === "ekle") olc.n.pop(); else if(tiklama.olcNe === "kapat") olc.kapali = false;
          olcKartYaz(); gec({k: Math.min(2600, V.k*2)}, {x: e.clientX, y: e.clientY}); tiklama = null; }
        else tiklama = {t: simdi, x: e.clientX, y: e.clientY, olcNe: olcDokun(e.clientX, e.clientY)}; }
      else if(tiklama && simdi - tiklama.t < 300 && Math.hypot(e.clientX - tiklama.x, e.clientY - tiklama.y) < 30){
        // çift dokunma: ilk dokunuşun seçimi geri alınır, yakınlaşılır
        if("ul" in tiklama) ulGeriAl(tiklama.ul); else if(tiklama.once) noktaSec(tiklama.once[0], tiklama.once[1]); else secimKapat();
        gec({k: Math.min(2600, V.k*2)}, {x: e.clientX, y: e.clientY}); tiklama = null; }
      else if(ulRota()){ if(isaret) secimKapat(); tiklama = {t: simdi, x: e.clientX, y: e.clientY, ul: ulDokun(e.clientX, e.clientY)}; }
      else { tiklama = {t: simdi, x: e.clientX, y: e.clientY, once: isaret && [...isaret]};
        const [lon, lat] = ekranDen(e.clientX, e.clientY);
        if(lat > 90 || lat < -90) secimKapat(); else noktaSec(lon, lat); } }
    else if(izler.length >= 2 && e.type === "pointerup"){ const a = izler[0], b = izler[izler.length-1], dt = b.t - a.t;
      if(dt > 10 && e.timeStamp - b.t < 60){ const vx = (b.x - a.x)/dt, vy = (b.y - a.y)/dt;
        if(Math.hypot(vx, vy) > 0.15 && !azHareket.matches){ akis = {tur: "atalet", vx, vy}; requestAnimationFrame(hareketDongu); } } } }
  surukle = null; izler = []; };
zc.addEventListener("pointerup", birak); zc.addEventListener("pointercancel", birak);
zc.addEventListener("wheel", e => { e.preventDefault(); akis = null; yakinlas(Math.exp(-e.deltaY*0.0015), e.clientX, e.clientY, 0, 0); }, {passive:false});
function yakinlas(f, mx, my, dx, dy){ const k0 = V.k; V.k = Math.max(0.5, Math.min(2600, V.k*f)); const r = V.k/k0;
  V.ox = mx - (mx - V.ox)*r + dx; V.oy = my - (my - V.oy)*r + dy; sinirla(); cizIste(); parcSifirla(); }
// Harita kayınca izler onunla kayar, ekrandan çıkan parçacık karşı kenardan girer (29 Aralık); önceden silinip 80 ms sonra
// baştan doğuyordu, kaydırırken rüzgâr ve akıntı kayboluyordu
function parcSifirla(){ if(S.katman !== "dolasim" || !parcYer) return; const k = V.k/parcYer.k, dx = Math.round((V.ox - parcYer.ox*k)*dpr), dy = Math.round((V.oy - parcYer.oy*k)*dpr);
  px.setTransform(1,0,0,1,0,0); px.globalCompositeOperation = "copy"; px.drawImage(pc, dx, dy, pc.width*k, pc.height*k); px.globalCompositeOperation = "source-over";
  parcYer = {k: V.k, ox: parcYer.ox*k + dx/dpr, oy: parcYer.oy*k + dy/dpr};
  const g = gorunen(), sar = (v, n) => ((v % n) + n) % n;
  for(const p of parc){ const [x, y] = ekranA(p.lon, p.lat); if(x >= 0 && y >= 0 && x <= g.w && y <= g.h) continue;
    [p.lon, p.lat] = ekranDen(sar(x, g.w), sar(y, g.h)); } }

/* ---- nokta verisi (döşemelerden, async) ---- */
// Basınca ~20 döşeme okunur; art arda okumak ana işi 60-175 ms tutuyordu (CPU x4). Çözüm ayrı iş parçacığında (decode),
// okumalar sırayla ve ~8 ms'de bir ekrana yol vererek.
let okuSoz = Promise.resolve(), okuT = 0;
const cozOnb = new Map();   // son 48 döşemenin çözülmüş kopyası (~1 MB'lık); çözülemezse görselin kendisi okunur
function coz(img){ const a = img.src; let s = cozOnb.get(a); if(s){ cozOnb.delete(a); cozOnb.set(a, s); return s; }
  s = !window.createImageBitmap || !a ? Promise.resolve(img) : fetch(a).then(r => r.ok ? r.blob() : Promise.reject()).then(b => createImageBitmap(b, {colorSpaceConversion: "none"})).catch(() => img);
  cozOnb.set(a, s); if(cozOnb.size > 48) cozOnb.delete(cozOnb.keys().next().value); return s; }
function sirayla(img, is){ const c = coz(img), s = okuSoz.then(() => c).then(async () => { if(performance.now() - okuT > 8){ await new Promise(r => setTimeout(r, 0)); okuT = performance.now(); } return is(await c); });
  okuSoz = s.catch(() => {}); return s; }
async function pikselOku(kat, lon, lat, zIst){ const d = D.dizin[kat]; if(!d) return null; const z = Math.min(zIst ?? d.ust, d.ust), n = 2**z, dd = 180/n;
  const x = Math.floor((lon+180)/dd), y = Math.floor((90-lat)/dd); if(x < 0 || y < 0 || x >= 2*n || y >= n) return null;
  const img = await dosemeSoz(kat, z, x, y); if(!img) return null;
  const ix = Math.min(511, Math.floor(((lon+180)/dd - x)*512)), iy = Math.min(511, Math.floor(((90-lat)/dd - y)*512));
  return sirayla(img, k => { tuval512.clearRect(0, 0, 1, 1); tuval512.drawImage(k, ix, iy, 1, 1, 0, 0, 1, 1); return tuval512.getImageData(0, 0, 1, 1).data; }); }
const konumYaz = (lon, lat) => virgul(`${Math.abs(lat).toFixed(2)}°${lat >= 0 ? "K" : "G"} ${Math.abs(lon).toFixed(2)}°${lon >= 0 ? "D" : "B"}`);
// Seçilen noktanın verisi, aşamalı (3 Aralık, sahibi: "bir yere basınca birkaç saniye bilgi gelmiyor").
// Yavaş ağda gecikme bant genişliğidir: bir nokta 8 iklim döşemesi (~250 KB), idari sınırlar 2 MB'a varan JSON,
// deniz görselleri 1-1,5 MB. Bu yüzden en küçük veri önce gelir ve balon hemen çıkar:
//   1. yükseklik ve Köppen sınıfı (~40 KB): balon ve "kısmi" kart;  2. sıcaklık, yağış, kar (8 döşeme, paralel);
//   3. yer adı (ayrı, sonradan): balon ve açık kart yenilenir.  Aşama değişince ilk(o) çağrılır.
async function noktaVeri(lon, lat, ilk){
  const oku = k => pikselOku(k, lon, lat);
  // önce yalnız yükseklik ve sınıf istenir: hepsini aynı anda istemek en küçük dosyayı kuyruğun sonuna atıyordu
  const kopSoz = oku("kop"), sozler = {kop: kopSoz};
  if(S.katman === "tarim" || S.katman === "tarimg" || S.katman === "gaez"){ sozler.tev = teOku(lon, lat); sozler.tara = oku("tara"); }
  if(S.katman === "tarimg") sozler.tgv = oku("tgv");
  if(S.katman === "gaez") sozler.gzv = oku("gzv");       // Tarım açıkken balon bunlarsız çıkamaz
  if(YS() && (S.katman === "bitki" || S.katman === "hayvan")) sozler.yasam = yasamOku(lon, lat);
  if(KY()) sozler.ky = oku("ky");
  if(TP()){ sozler.sg = oku("sg"); sozler.sm = oku("sm"); }
  if(YT()){ sozler.og = oku("og"); sozler.om = oku("om"); }
  if(YZ()) sozler.kyu = oku("kyu");
  if(GO()) sozler.gt = oku("gt");
  if(S.katman === "levha") await levhaYukle();
  let yk = await oku("yuk"); if(!yk || !(yk[2] & 128)) yk = await pikselOku("yuk", lon, lat, 2);   // ince seviye yalnız karada
  const o = {lv: levhaBilgi(lon, lat), lon, lat, yuk: yk ? (yk[0]*256 + yk[1] - D.zemin.yuk_ofset) : null, kara: yk ? !!(yk[2] & 128) && !(yk[2] & 64) : false, gol: yk ? !!(yk[2] & 64) : false};
  if(o.kara){
    const kp = await kopSoz; for(const k of ["kar","t0","t1","t2","t3","p0","p1","p2","p3"]) sozler[k] = oku(k);
    if(kp && kp[3]) for(const [k, c] of Object.entries(KPAL)){ const h = hex(c); if(h[0] === kp[0] && h[1] === kp[1] && h[2] === kp[2]){ o.kod = k; break; } }
    if(S.katman === "tarim" || S.katman === "tarimg" || S.katman === "gaez") await tarimOku(o, sozler);
    if(sozler.yasam) o.ya = await sozler.yasam;
    if(sozler.ky) o.ky = kayaSinif(await sozler.ky.catch(() => null));
    if(sozler.gt) o.go = gorunumSinif(await sozler.gt.catch(() => null));
    if(sozler.kyu) o.yz = yuzeySinif(await sozler.kyu.catch(() => null));
    if(sozler.og){ o.ytg = yapiSinif(await sozler.og.catch(() => null)); o.ytm = yapiSinif(await sozler.om.catch(() => null)); }
    if(sozler.sg){ o.tpg = toprakSinif(await sozler.sg.catch(() => null)); o.tpm = toprakSinif(await sozler.sm.catch(() => null)); }
    o.kismi = true; if(ilk) ilk(o);
    if(!sozler.yasam && YS()) sozler.yasam = yasamOku(lon, lat);
    const tp = await Promise.all(["t0","t1","t2","t3","p0","p1","p2","p3"].map(k => sozler[k])), T = [], P = []; let veri = true;
    for(let q=0;q<4;q++) for(let c=0;c<3;c++){ const t = tp[q], p = tp[4+q]; if(!t || !t[3] || !t[c]){ veri = false; break; } T.push(t[c]/2 - 60); P.push(((p[c]-1)/5.68)**2); }
    if(veri){ o.T = T; o.P = P; const kr = await sozler.kar;
      o.ortu = kr ? (kr[0] | ((kr[1] & 15) << 8)) : 0; o.kalici = kr ? !!(kr[2] & 2) : false; }
    if(!o.tarOk) await tarimOku(o, sozler);
    if(sozler.yasam) o.ya = await sozler.yasam;
    o.kismi = false;
    // yer adı en sonda: iki büyük dosya, balonu beklemez
    o.yerSoz = idariBul(lon, lat).catch(() => []).then(([ilce, il]) => { o.yer = [ilce && ilce.ad, il && il.ad, (il || ilce) && (il || ilce).ulke].filter((v, i, a) => v && a.indexOf(v) === i); return o.yer; }); }
  else { Object.values(sozler).forEach(v => v.catch(() => {})); o.kismi = true; if(ilk) ilk(o);
    await Promise.all(["deniz","ruzgar"].map(izgaraYukle)); o.kismi = false;
    o.yerSoz = izgaraYukle("akinti").catch(() => {}); }          // akıntı satırı kartta; balon için gerekmez
  if(o.kara && S.katman === "dolasim") await Promise.all(["deniz","akinti","ruzgar"].map(izgaraYukle));
  return o; }

// Tarım (5 Aralık, ekin modeli; gercek/uret/tarim_ekin.py): harita te/tey (en uygun ekin) ya da tep/tepy (puan), z0-z3;
// kart tev/tevy (z3, 512 x 2560, dikey 5 bölüm; Dünyam'ın tarim_veri.png'siyle aynı kodlama). Toprak türü tara (z4, G = tür + 1).
const TE = () => !!(D && D.te && D.dizin.te);
const trEkin = () => TE() && S.tarimMod !== "puan";
function tarimKat(){ const y = S.tarimSu === "yagmur"; return (trEkin() ? "te" : "tep") + (y ? "y" : ""); }
async function bolumOku(kat, lon, lat, nb){ const d = D.dizin[kat]; if(!d) return null; const z = d.ust, n = 2**z, dd = 180/n;
  const x = Math.floor((lon+180)/dd), y = Math.floor((90-lat)/dd); if(x < 0 || y < 0 || x >= 2*n || y >= n) return null;
  const img = await dosemeSoz(kat, z, x, y); if(!img) return null;
  const ix = Math.min(511, Math.floor(((lon+180)/dd - x)*512)), iy = Math.min(511, Math.floor(((90-lat)/dd - y)*512));
  return sirayla(img, k => { tuval512.clearRect(0, 0, 1, nb); for(let i = 0; i < nb; i++) tuval512.drawImage(k, ix, iy + i*512, 1, 1, 0, i, 1, 1);
    const v = tuval512.getImageData(0, 0, 1, nb).data; return [...Array(nb).keys()].map(i => v.slice(4*i, 4*i + 4)); }); }
const teCoz = b => !b || !(b[0][0] & 7) ? null : {sinif: b[0][0] & 7, sulanan: (b[0][0] >> 3) & 1, zayif: (b[0][0] >> 4) & 7, puan: Math.round(b[0][1]/2.5),
  ekin: [b[0][2]-1, b[3][0]-1, b[3][1]-1], puanlar: [b[0][1], b[4][0], b[4][1]].map(v => Math.round(v/2.5)),
  etken: [b[1][0], b[1][1], b[1][2], b[2][0], b[2][1]].map(v => v/255), urun: b[2][2]/50, ekim: b[3][2], nadas: b[4][2]};
// iki su seçeneği birlikte okunur: seçenek değişince kart yeniden yazılır, yeni istek gerekmez
async function teOku(lon, lat){ if(!TE()) return null;
  const [s_, y] = await Promise.all(["tev", "tevy"].map(k => bolumOku(k, lon, lat, 5).catch(() => null)));
  return {s: teCoz(s_), y: teCoz(y)}; }
async function tarimOku(o, sozler){
  const [ta, te] = await Promise.all([sozler.tara || pikselOku("tara", o.lon, o.lat), sozler.tev || teOku(o.lon, o.lat)]);
  sozler.tara = ta; sozler.tev = te;
  const tg = await (sozler.tgv || pikselOku("tgv", o.lon, o.lat)); sozler.tgv = tg; if(tg && tg[1] === 255) o.tgPay = tg[0];
  const gv = await (sozler.gzv || pikselOku("gzv", o.lon, o.lat)); sozler.gzv = gv;       // GAEZ: R yağmurla, G sulamalı, B en uygun ekin (4+4 bit)
  if(gv) o.gz = {r: Math.round(gv[0]/2.55), i: Math.round(gv[1]/2.55), kr: gv[2] >> 4, ki: gv[2] & 15};
  if(ta && ta[1] > 0) o.topId = ta[1] - 1;
  if(te) o.te = te;
  o.tarOk = true; }
function tarimRenk(p){ const R_ = D.tarim.rampa, j = Math.max(1, R_.findIndex(([v]) => v >= p)), [v0, c0] = R_[j-1], [v1, c1] = R_[j], u = Math.min(1, Math.max(0, (p - v0)/(v1 - v0)));
  return `rgb(${c0.map((x, i) => Math.round(x + (c1[i] - x)*u)).join(",")})`; }
function gaezHesap(o){ const g = o.gz; if(!g) return null; const yag = S.tarimSu === "yagmur", E = D.gaez.ekinler;
  return {si: yag ? g.r : g.i, ekin: E[(yag ? g.kr : g.ki) - 1] || "", r: g.r, i: g.i, kr: E[g.kr - 1] || "", ki: E[g.ki - 1] || ""}; }
function rampaTg(p){ const R_ = D.tg.durak, j = Math.max(1, R_.findIndex(([v]) => v >= p)), [v0, c0] = R_[j-1], [v1, c1] = R_[j], u = Math.min(1, Math.max(0, (p - v0)/(v1 - v0)));
  return `rgb(${c0.map((x, i) => Math.round(x + (c1[i] - x)*u)).join(",")})`; }
// seçili su seçeneğinin ekin verisi; ad: en uygun ekin, "Ekilmez" ya da "Buz"
function tarimHesap(o){ const T = D.te, v = T && o.te && (S.tarimSu === "yagmur" ? o.te.y : o.te.s); if(!v) return null;
  const buz = v.sinif === 7 || o.kod === "EF", ek = v.ekin.map(k => T.ekinler[k]), sinif = T.siniflar[String(buz ? 7 : v.sinif)], ekilir = !buz && !!ek[0] && v.puan >= 10;
  const rgb = r => `rgb(${r.join(",")})`;
  return {...v, buz, ek, sinif, ekilir, ad: buz ? sinif.ad : ekilir ? ek[0].ad : T.ekilmez.ad,
    renk: buz ? "rgb(232,236,240)" : trEkin() ? rgb(ekilir ? ek[0].renk : T.ekilmez.renk) : tarimRenk(v.puan)}; }
const tarimKisa = h => h.buz ? "buz" : h.ekilir ? `${h.ad} · ${h.puan}/100` : "ekilmez";

// Kaya türleri (8 Aralık; gercek/uret/kaya_gozlem.py): GLiM (Hartmann ve Moosdorf 2012) birinci düzey sınıfları, z0-z3 paletli
// ky; sınıf döşemenin renginden okunur (renkler ayrık). Ad standardı Dünyam'la aynı: başlıkta kaya adı, ortam ayrı.
const KY = () => !!(D && D.ky && D.dizin.ky);
function kayaSinif(p){ if(!p || !p[3] || !KY()) return null;
  for(const [c, v] of Object.entries(D.ky.siniflar)) if(Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]) < 6) return {c, ...v};
  return null; }
// Yüzey çökeli (11 Aralık; gercek/uret/yuzey_gozlem.py): Kaya'nın "Yüzey" seçeneği, Dünyam'daki gibi; kyu z0-z3 paletli,
// GLiM'in pekişmemiş çökeli (su) GUM'un türüyle (21-27), geri kalanı ana kaya.
const YZ = () => !!(D && D.yz && D.dizin.kyu);
const yuzeyAcik = () => S.kayaMod === "yuzey" && YZ();
function yuzeySinif(p){ if(!p || !p[3] || !YZ()) return null;
  for(const [c, v] of Object.entries(D.yz.turler)) if(Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]) < 6) return {c, ...v};
  return null; }
function yuzeySatiri(o){ const y = o.yz; if(!y) return "";
  return kalem("Yüzey çökeli", y.ad, `<p>${y.ne}</p><p class="soluk">Gevşek örtünün yeri GLiM'den, türü GUM v1.0'dan (Börker vd. 2018, 0,5°).</p>`, rgbA(y.renk)); }
function kayaSatiri(o){ const k = o.ky; if(!k) return yuzeySatiri(o);
  return kalem("Kaya", k.ad, `<p>${k.ne}</p><p class="soluk">Oluştuğu ortam: ${k.ortam}. Örnek: ${k.ornek}.</p>`
    + (k.dunyam ? `<p class="soluk">Dünyam'daki karşılığı: ${k.dunyam}.</p>` : "") + `<p class="soluk">GLiM, ortalama ölçek 1:3,75 milyon.</p>`, rgbA(k.renk)) + yuzeySatiri(o); }
/* ---- Levhalar (11 Aralık; gercek/uret/levha.py): Bird 2003 PB2002 (52 levha, sınır türü ve göreli hız) ve Smithsonian
   Holosen volkanları. Renkler ve çizim Dünyam'ın Levhalar katmanıyla aynı: yakınsak kırmızı, ıraksak yeşil, dönüşüm turuncu,
   kıta yarığı kesik; dalma-batmada dişler üst levha tarafında. ---- */
const LV = {j: null, kim: null, tuval: null, yukleniyor: false};
const LV_RENK = {yak: "#e0563f", ira: "#3fbf8a", don: "#f0a23c"};
const lvTur = s => /^(SUB|OCB|CCB)$/.test(s) ? "yak" : /^(OSR|CRB)$/.test(s) ? "ira" : "don";
const LV_PAL = [[201,166,107],[217,140,95],[181,138,216],[224,192,96],[111,179,160],[224,122,138],[143,191,90],[91,143,214],[79,176,198],[122,127,208],[76,120,168],[154,184,200],[138,160,184]];
async function levhaYukle(){ if(LV.j || LV.yukleniyor) return; LV.yukleniyor = true;
  try { const [j, im] = await Promise.all([fetch("veri/levha.json").then(r => r.json()), new Promise((ok, ret) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ret; i.src = "veri/levha.png"; })]);
    const coz = p => { const a = new Float32Array(p.length); let x = 0, y = 0; for(let i=0;i<p.length;i+=2){ x += p[i]; y += p[i+1]; a[i] = x/100; a[i+1] = y/100; } return a; };
    const kut = a => { let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; for(let i=0;i<a.length;i+=2){ x0=Math.min(x0,a[i]); x1=Math.max(x1,a[i]); y0=Math.min(y0,a[i+1]); y1=Math.max(y1,a[i+1]); } return [x0,y0,x1,y1]; };
    j.sinirlar = j.sinirlar.map(s => { const p = coz(s.p); return {...s, p, kutu: kut(p)}; });
    const c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight; const g = c.getContext("2d", {willReadFrequently: true});
    g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height), kim = new Uint8Array(c.width*c.height);
    // komşu levhalar ayrı renk alsın: sıra numarasına göre 13 renkli palet (Dünyam'ın levha renkleri)
    for(let i=0;i<kim.length;i++){ const k = d.data[4*i]; kim[i] = k; const r = LV_PAL[(k*7) % LV_PAL.length]; d.data.set([r[0], r[1], r[2], 255], 4*i); }
    g.putImageData(d, 0, 0);
    Object.assign(LV, {j, kim, tuval: c, w: c.width, h: c.height}); cizIste();
    if(secO){ cagriYaz(noktaOzet(secO)); if(dDurak) detayYaz(); } }
  catch(e){ console.error(e); } finally { LV.yukleniyor = false; } }
function levhaTuval(){ return LV.tuval; }
function levhaAt(lon, lat){ if(!LV.kim) return null; const x = Math.floor((lon + 180)/360*LV.w) % LV.w, y = Math.min(LV.h - 1, Math.max(0, Math.floor((90 - lat)/180*LV.h)));
  const k = LV.kim[y*LV.w + x]; return k ? LV.j.levhalar[k - 1] : null; }
function boyuncaLv(p, aralik, f){ let kalan = aralik/2;
  for(let i=0;i<p.length/2-1;i++){ const x0 = p[2*i], y0 = p[2*i+1], dx = p[2*i+2]-x0, dy = p[2*i+3]-y0, L = Math.hypot(dx, dy);
    if(L === 0 || L > 20) continue; let t = kalan;
    while(t <= L){ f(x0 + dx*t/L, y0 + dy*t/L, dx/L, dy/L); t += aralik; } kalan = t - L; } }
function levhaCiz(g, gor){ const J = LV.j, d = dpr, b = 1/V.k;      // b: bir CSS pikselin derecesi
  g.save(); g.lineJoin = g.lineCap = "round";
  for(const [tur, renk] of Object.entries(LV_RENK)) for(const kes of [false, true]){
    g.beginPath(); let var2 = false;
    for(const s of J.sinirlar) if(lvTur(s.s) === tur && (s.s === "CRB") === kes && gor(s.kutu)){ yolCiz(g, s.p, false); var2 = true; }
    if(!var2) continue;
    g.setLineDash([]); g.strokeStyle = "rgba(11,17,22,.55)"; g.lineWidth = 3.4*d; g.stroke();
    g.setLineDash(kes ? [5*d, 3.5*d] : []); g.strokeStyle = renk; g.lineWidth = 1.8*d; g.stroke(); }
  g.setLineDash([]);
  // dişler: dalma-batmada üst levha tarafında (ekran y'si aşağı, enlem yukarı: normal ekranda çevrilir)
  g.fillStyle = LV_RENK.yak; g.beginPath();
  for(const s of J.sinirlar){ if(!s.u || !gor(s.kutu)) continue;
    boyuncaLv(s.p, 16*b, (x, y, tx, ty) => { const nx = -ty*s.u, ny = tx*s.u, k = 4.2*b, [X, Y] = ekranA(x, y), e = V.k*d;
      const p = (ax, ay) => [X*d + ax*e, Y*d - ay*e];
      const a1 = p(-tx*k*0.7, -ty*k*0.7), a2 = p(nx*k*1.2, ny*k*1.2), a3 = p(tx*k*0.7, ty*k*0.7);
      g.moveTo(a1[0], a1[1]); g.lineTo(a2[0], a2[1]); g.lineTo(a3[0], a3[1]); g.closePath(); }); }
  g.fill();
  // volkanlar: son patlaması 1900 ve sonrası parlak, daha eski Holosen soluk; uzakta küçük
  const vb = Math.max(1.6, Math.min(4.2, 1.2 + V.k/6))*d, [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(EW, EH);
  for(const yeni of [false, true]){ g.beginPath();
    for(const v of J.volkanlar){ if((v[4] !== null && v[4] >= 1900) !== yeni || v[0] < l0 || v[0] > l1 || v[1] < a0 || v[1] > a1) continue;
      const [X, Y] = ekranA(v[0], v[1]); g.moveTo(X*d - vb, Y*d + vb*0.75); g.lineTo(X*d + vb, Y*d + vb*0.75); g.lineTo(X*d, Y*d - vb); g.closePath(); }
    g.fillStyle = yeni ? "#ff6a3d" : "#a79c8e"; g.strokeStyle = "rgba(11,17,22,.75)"; g.lineWidth = 0.8*d; g.fill(); g.stroke(); }
  // levha adları: en iç noktada, alanı ekranda okunacak kadar büyükse
  for(const L of J.levhalar){ const [la, lo] = L.yer, [X, Y] = ekranA(lo, la), gg = gorunen();
    if(X < 30 || X > gg.w - 30 || Y < gg.ust + 14 || Y > gg.h - 14) continue;
    if(Math.sqrt(L.alan)*V.k < 4) continue;
    g.textAlign = "center"; yaziCiz(g, L.ad, X*d, Y*d, 12, "#f1ece2", 600); }
  g.textAlign = "start"; g.restore(); }
// nokta: levha, en yakın sınır (~300 km), en yakın volkan (~60 km)
function levhaBilgi(lon, lat){ if(!LV.j) return null; const L = levhaAt(lon, lat); if(!L) return null;
  const cz = Math.cos(lat*Math.PI/180), km = (x, y) => Math.hypot((x - lon)*cz, y - lat)*111.2;
  let s0 = null, d0 = 300;
  for(const s of LV.j.sinirlar){ const k = s.kutu; if(lon < k[0] - 4 || lon > k[2] + 4 || lat < k[1] - 3 || lat > k[3] + 3) continue;
    for(let i=0;i<s.p.length;i+=2){ const d = km(s.p[i], s.p[i+1]); if(d < d0){ d0 = d; s0 = s; } } }
  let v0 = null, dv = 60; for(const v of LV.j.volkanlar){ if(Math.abs(v[1] - lat) > 1 || Math.abs(v[0] - lon) > 1.5/Math.max(cz, 0.2)) continue; const d = km(v[0], v[1]); if(d < dv){ dv = d; v0 = v; } }
  return {L, s: s0, sd: d0, v: v0, vd: dv}; }
const yilYaz = y => y === null ? "bilinmiyor" : y < 0 ? `MÖ ${Math.round(-y).toLocaleString("tr-TR")}` : String(y);
function levhaSatiri(o){ const b = o.lv; if(!b) return "";
  let h = kalem("Levha", `${b.L.ad} Levhası`, `<p>Alanı ${virgul(String(b.L.alan))} milyon km² (PB2002, Bird 2003).</p>`);
  if(b.s){ const s = b.s, sn = LV.j.siniflar[s.s], ob = s.l.filter(a => a !== b.L.ad)[0] || s.l[1];
    h += kalem("En yakın sınır", `${sn}, ${bin(b.sd)} km`, `<p>${s.l.join(" / ")}; göreli hız yılda ${virgul(String(Math.round(s.v)/10))} cm.`
      + (s.ust ? ` Üstteki levha ${s.ust}; ${s.l.find(a => a !== s.ust)} onun altına dalıyor.` : "") + `</p>`, LV_RENK[lvTur(s.s)]); }
  if(b.v) h += kalem("Volkan", `${b.v[2]}, ${bin(b.vd)} km`, `<p>${b.v[3] || "volkan"}${b.v[5] ? `, ${b.v[5]}` : ""}. Son patlama: ${yilYaz(b.v[4])}.</p><p class="soluk">Smithsonian GVP, Holosen volkanları.</p>`, b.v[4] !== null && b.v[4] >= 1900 ? "#ff6a3d" : "#a79c8e");
  return h; }
function levhaOzet(o){ const b = o.lv; if(!b) return null;
  const alt = b.v && b.vd < 25 ? `volkan: ${b.v[2]}` : b.s ? `${LV.j.siniflar[b.s.s]}, ${bin(b.sd)} km` : "levha içi";
  return {renk: rgbA(LV_PAL[((LV.j.levhalar.indexOf(b.L) + 1)*7) % LV_PAL.length]), bas: `${b.L.ad} Levhası`, alt}; }
function levhaLejant(){ const J = LV.j; if(!J) return `<p class="not">Yükleniyor…</p>`;
  const top = Object.values(J.tur_km).reduce((a, v) => a + v, 0), sira = ["SUB","OCB","CCB","OSR","CRB","OTF","CTF"];
  return `<div class="bk-not yasam-pay">` + sira.map(c => `<span><i style="background:${LV_RENK[lvTur(c)]}"></i>${J.siniflar[c]} <b>%${Math.round(J.tur_km[c]/top*100)}</b><em>${bin(J.tur_km[c])} km</em></span>`).join("")
    + `<span><i style="background:#ff6a3d"></i>volkan, son patlama 1900 ve sonrası</span><span><i style="background:#a79c8e"></i>volkan, daha eski (Holosen)</span></div>`
    + `<p class="not">Paylar sınır uzunluğuna göre. Kırmızı yakınsak (dişler üstteki levha tarafında), yeşil ıraksak (kıta yarığı kesik), turuncu dönüşüm fayı. ${J.levhalar.length} levha, ${J.volkanlar.length} Holosen volkanı. Dünyam'ın Levhalar katmanı aynı Bird türlerini kullanır.</p>`
    + `<p class="not">Kaynak: ${J.kaynak}.</p>`; }
// Görünüm türleri (12 Aralık; gercek/uret/gorunum_gercek.py): Dünyam'ın Görünüm kuralları (uretim/gorunum/gorunum.py turle) gerçek
// girdilerle; gt z0-z3 paletli, renkler Dünyam'ın "Türler" haritasıyla aynı, tür döşemenin renginden.
const GO = () => !!(D && D.go && D.dizin.gt);
function gorunumSinif(p){ if(!p || !p[3] || !GO()) return null;
  for(const [c, v] of Object.entries(D.go.turler)) if(Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]) < 4) return {c, ...v};
  return null; }
function gorunumSatiri(o){ const g = o.go; if(!g) return "";
  return kalem("Görünüm", g.ad, `<p>${g.ne}</p><p class="soluk">Dünya'da örnek: ${g.ornek}.</p><p class="soluk">Dünyam'ın görünüm kuralları gerçek girdilerle (yer şekli, kaya, yüzey çökeli, örtü yapısı, iklim, su).</p>`, rgbA(g.renk)); }
function gorunumPay(){ return Object.entries(D.go.turler).map(([c, v]) => ({c, ...v})).filter(v => v.pay >= 0.001 || v.dpay >= 0.001).sort((a, b) => b.pay - a.pay); }
function gorunumSerit(){ const L = gorunumPay(), top = L.reduce((a, e) => a + e.pay, 0); let x = 0;
  return `linear-gradient(90deg,${L.map(e => { const a = x; x += e.pay/top*100; return `rgb(${e.renk.join(",")}) ${a.toFixed(1)}% ${x.toFixed(1)}%`; }).join(",")})`; }
function gorunumLejant(){ const L = gorunumPay(), y = v => virgul(String(Math.round(v*1000)/10));
  return `<div class="bk-not yasam-pay">` + L.map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${y(e.pay)}</b><em>Dünyam %${y(e.dpay)}</em></span>`).join("") + `</div>`
    + `<p class="not">Dünyam'ın görünüm türleri ve kuralları, girdiler gerçek: yer şekli ETOPO'dan (Hammond), ana kaya GLiM, yüzey çökeli GUM, örtü yapısı ve biyom Ramankutty ve Foley, iklim WorldClim, sulak alan RESOLVE, nehir HydroRIVERS, volkan Smithsonian. İki girdi vekil: buzul izi (dağda bugünkü en sıcak ay − 6 °C < 2 °C) ve delta (büyük nehrin ağzında debiden yarıçap); son buzul çağı buzu kaba kutularla.</p>`
    + `<p class="not">Paylar bütün kara alanına göre (alan ağırlıklı), ~4,9 km. Antarktika ve Grönland "Buz örtüsü".</p>`; }
// Bitki örtü yapısı (11 Aralık; gercek/uret/yapi_gozlem.py): Bitki katmanının "Örtü yapısı" seçeneği, Dünyam'daki gibi.
// og gözlem (Ramankutty ve Foley 1999'dan yedi sınıf), om model (Dünyam'ın yapı kuralları, WorldClim 10'), z0-z3 paletli.
const YT = () => !!(D && D.yt && D.dizin.og && D.dizin.om);
const yapiAcik = () => S.katman === "bitki" && S.bitkiMod === "yapi" && YT();
function yapiSinif(p){ if(!p || !p[3] || !YT()) return null;
  for(const [c, v] of Object.entries(D.yt.siniflar)) if(Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]) < 6) return {c, ...v};
  return null; }
function yapiOzet(o){ const mod = S.yasamKay === "model", a = mod ? o.ytm : o.ytg, b = mod ? o.ytg : o.ytm; if(!a) return null;
  return {renk: rgbA(a.renk), bas: a.ad, alt: b ? (b.ad === a.ad ? "model ve gözlem aynı" : `${mod ? "Gözlem" : "Model"}: ${b.ad}`) : (mod ? "model" : "gözlem")}; }
function yapiSatiri(o){ const g = o.ytg, m = o.ytm; if(!g && !m) return ""; const a = g || m;
  return kalem("Örtü yapısı", a.ad, (a.ne ? `<p>${a.ne}</p>` : "") + `<p class="soluk">Gözlem: Ramankutty ve Foley 1999'un sınıfından.</p>`
    + (m && g ? `<p>${m.ad === g.ad ? "Model de aynı yapıyı buluyor." : `Model (Dünyam'ın yapı kuralları, WorldClim iklimiyle): <b>${m.ad}</b>.`}</p>` : ""), rgbA(a.renk)); }
// Toprak türleri (11 Aralık; gercek/uret/toprak_gozlem.py): gözlem sg (SoilGrids 2.0, Dünyam'ın 21 türüne çevrilmiş) ya da
// model sm (Dünyam'ın toprak tablosu, WorldClim 10'), z0-z3 paletli; tür döşemenin renginden. Gözlem/model seçimi Bitki ve
// Hayvanlar'la ortak (yasamKay).
const TP = () => !!(D && D.tp && D.dizin.sg && D.dizin.sm);
const toprakKat = () => S.yasamKay === "model" ? "sm" : "sg";
function toprakSinif(p){ if(!p || !p[3] || !TP()) return null;
  for(const [c, v] of Object.entries(D.tp.siniflar)) if(Math.abs(v.renk[0]-p[0]) + Math.abs(v.renk[1]-p[1]) + Math.abs(v.renk[2]-p[2]) < 6) return {c, ...v};
  return null; }
function toprakPay(){ const mod = S.yasamKay === "model";
  return Object.entries(D.tp.siniflar).map(([c, v]) => ({c, ...v, p: mod ? v.mpay : v.pay})).filter(v => v.p >= 0.001).sort((a, b) => b.p - a.p); }
function toprakSerit(){ const L = toprakPay(), top = L.reduce((a, e) => a + e.p, 0); let x = 0;
  return `linear-gradient(90deg,${L.map(e => { const a = x; x += e.p/top*100; return `rgb(${e.renk.join(",")}) ${a.toFixed(1)}% ${x.toFixed(1)}%`; }).join(",")})`; }
function toprakLejant(){ const mod = S.yasamKay === "model", T = D.tp, L = toprakPay(), n = v => Math.round(v*100);
  return `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Kaynak">`
      + [["gozlem", "Gözlem"], ["model", "Model"]].map(([a, t]) => `<button role="radio" data-yasamkay="${a}" aria-checked="${mod ? a === "model" : a === "gozlem"}">${t}</button>`).join("") + `</div></div>`
    + `<div class="bk-not yasam-pay">` + L.map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${n(e.p)}</b><em>${mod ? "gözlem" : "model"} %${n(mod ? e.pay : e.mpay)} · Dünyam %${n(e.dpay)}</em></span>`).join("") + `</div>`
    + `<p class="not">Paylar bütün kara alanına göre (alan ağırlıklı); Antarktika ve Grönland buzu "Buz ve çıplak kaya". Model ile gözlem aynı türde: buz dışı karanın %${n(T.uyum)}'i; tablo bir yarıkürede kurulup ötekinde sınanınca %${n(T.uyum_bolge_disi[0])} ve %${n(T.uyum_bolge_disi[1])}.</p>`
    + `<p class="not">${mod ? "Model: Dünyam'ın toprak tablosu (biyom, nem oranı, en soğuk ay, rölyef, gevşek örtü), WorldClim 10′ (~18 km) iklimiyle. Nehir boyu Fluvisol'ü, volkan Andosol'ü ve kireçtaşı rendzinası Dünyam'da kendi katmanlarından gelir; burada uygulanmadı." : `Gözlem: ${T.kaynak}; 30 WRB grubu Dünyam'ın 21 türüne çevrildi (ör. Nitisol ve Plinthosol Ferralsol, Phaeozem Chernozem, Stagnosol ve Planosol Gleysol sayıldı).`}</p>`; }
function toprakOzet(o){ const mod = S.yasamKay === "model", a = mod ? o.tpm : o.tpg, b = mod ? o.tpg : o.tpm; if(!a) return null;
  return {renk: rgbA(a.renk), bas: a.ad, alt: b ? (b.ad === a.ad ? `${mod ? "gözlem" : "model"} de aynı` : `${mod ? "Gözlem" : "Model"}: ${b.ad}`) : (mod ? "model" : "SoilGrids 2.0")}; }
// paylar buzsuz karaya göre; buz (14) bütün karaya göre, ayrı tutulur
function kayaPay(){ if(yuzeyAcik()){ const Y = D.yz.turler, gl = Object.entries(D.ky.siniflar).filter(([c, v]) => v.glim !== "su" && v.glim !== "ig").map(([c, v]) => ({c, ...v, pay: v.pay}));
    return Object.entries(Y).map(([c, v]) => ({c, ...v})).concat(gl).filter(v => v.pay >= 0.001).sort((a, b) => b.pay - a.pay); }
  return Object.entries(D.ky.siniflar).map(([c, v]) => ({c, ...v})).filter(v => v.pay >= 0.001 && v.glim !== "ig").sort((a, b) => b.pay - a.pay); }
function kayaSerit(){ const L = kayaPay(), top = L.reduce((a, e) => a + e.pay, 0); let x = 0;
  return `linear-gradient(90deg,${L.map(e => { const a = x; x += e.pay/top*100; return `rgb(${e.renk.join(",")}) ${a.toFixed(1)}% ${x.toFixed(1)}%`; }).join(",")})`; }
function kayaLejant(){ const L = kayaPay(), yz = yuzeyAcik();
  return (YZ() ? `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Harita">` + [["ana", "Ana kaya"], ["yuzey", "Yüzey"]].map(([a, t]) => `<button role="radio" data-kayamod="${a}" aria-checked="${yz === (a === "yuzey")}">${t}</button>`).join("") + `</div></div>` : "")
    + (yz ? `<div class="bk-not yasam-pay">` + Object.values(D.yz.turler).sort((a, b) => b.pay - a.pay).map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${Math.round(e.pay*1000)/10}</b><em>Dünyam %${Math.round(e.dpay*1000)/10}</em></span>`).join("") + `</div>`
      + `<p class="not">Gevşek örtü buz dışı karanın %${Math.round(D.yz.gevsek*100)}'i (GLiM'in pekişmemiş çökel sınıfı); türü GUM v1.0'dan (Börker vd. 2018), 0,5° (~55 km) ızgarada, bu yüzden tür sınırları kaba. Geri kalan yerlerde ana kaya. Paylar buz dışı karaya göre.</p>` : "")
    + (yz ? "" : `<div class="bk-not yasam-pay">` + L.map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${Math.round(e.pay*100)}</b>`
      + (e.dpay !== undefined ? `<em>Dünyam %${Math.round(e.dpay*100)}</em>` : "") + `</span>`).join("") + `</div>`)
    + (yz ? "" : `<p class="not">Paylar buzsuz kara alanına göre (alan ağırlıklı); buz ve kar bütün karanın %${Math.round(Object.values(D.ky.siniflar).find(v => v.glim === "ig").pay*100)}'i. Dünyam payı: kaya taslağının 15 grubu en yakın GLiM sınıfına toplanarak (${D.ky.dunyam_not}).</p>`)
    + `<p class="not">Kaynak: GLiM, ${D.ky.kaynak}. Birinci düzey sınıflar; ad kayanın adı, oluştuğu ortam kartta.</p>`; }

// Bitki ve hayvanlar (8 Aralık; gercek/uret/yasam_gozlem.py, yasam_model.py, yasam_kiyas.py). Gözlem: Ramankutty ve Foley 1999
// (bitki, Dünyam biyomlarına çevrilmiş), RESOLVE 2017 (topluluk), Jenkins vd. 2013 (tür sayısı). Model: Dünyam'ın kuralları
// WorldClim ve ETOPO ile. Kart verisi z3: yg (R biyom, G RF sınıfı, B RESOLVE biyomu), ev (R, G ekobölge + 1; B bileşik indeks
// × 250), zgv (R memeli, G kurbağa, B kuş / 3; 255 yok), ym (R biyom, G topluluk, B zenginlik × 250).
const YS = () => !!(D && D.yg && D.dizin.bg && D.dizin.bm);
function yasamKat(){ const m = S.yasamKay === "model" ? "m" : "g"; if(yapiAcik()) return "o" + m; return (S.katman === "bitki" ? "b" : S.hayvanMod === "zengin" ? "z" : "h") + m; }
async function yasamOku(lon, lat){ const [g, e, v, m] = await Promise.all(["yg", "ev", "zgv", "ym"].map(k => pikselOku(k, lon, lat).catch(() => null)));
  if(!g && !m) return null;
  const y = {};
  if(g && g[0]) Object.assign(y, {bg: g[0], rf: g[1], rbio: g[2]});
  if(e && (e[0] || e[1])) Object.assign(y, {eko: e[0]*256 + e[1] - 1, ri: e[2]/250});
  if(v && v[0] !== 255) Object.assign(y, {mem: v[0], kurb: v[1] === 255 ? null : v[1], kus: v[2] === 255 ? null : v[2]*3});
  if(m && m[0]) Object.assign(y, {bm: m[0], hm: m[1], rm: m[2]/250});
  return y; }
// gözlem 0,2 adımla, model kendi eşikleriyle (18 Aralık'tan beri gözlenen paylara ayarlı; yasam_model.json zengin_esik)
const zSinif = (r, e = D.yg.zengin_esik) => r === undefined || r === null ? null : 1 + e.filter(t => r >= t).length;
// gözlem ve modelin sınıfları ad ve renkleriyle
function yasamBil(y, kod){ const Y = D.yg, B = Y.biyomlar, T = Y.topluluklar, Zn = Y.zengin;
  const buzG = kod === "EF", hg = buzG ? 11 : y.rbio ? Y.topluluk.esle[y.rbio] : null;
  const zg = buzG ? 6 : y.ri !== undefined && y.mem !== undefined ? zSinif(y.ri) : null, zm = y.hm === 11 ? 6 : y.rm !== undefined ? zSinif(y.rm, (D.ym && D.ym.zengin_esik) || D.yg.zengin_esik) : null;
  return {bg: B[y.bg], bm: B[y.bm], hg: T[hg], hm: T[y.hm], zg: Zn[zg], zm: Zn[zm], hgk: hg, zgk: zg, zmk: zm}; }
const rgbA = r => `rgb(${r.join(",")})`;
function yasamOzet(o){ const y = o.ya, b = yasamBil(y, o.kod), mod = S.yasamKay === "model", diger = mod ? "Gözlem" : "Model";
  const ayni = (a, c) => a && c && a.ad === c.ad;
  if(S.katman === "bitki"){ const [a, c] = mod ? [b.bm, b.bg] : [b.bg, b.bm]; if(!a) return null;
    return {renk: rgbA(a.renk), bas: a.ad, alt: c ? (ayni(a, c) ? "model ve gözlem aynı" : `${diger}: ${c.ad}`) : mod ? "model" : "gözlem"}; }
  if(S.hayvanMod !== "zengin"){ const [a, c] = mod ? [b.hm, b.hg] : [b.hg, b.hm]; if(!a) return null;
    return {renk: rgbA(a.renk), bas: a.ad, alt: c ? (ayni(a, c) ? "model ve gözlem aynı" : `${diger}: ${c.kisa || c.ad}`) : mod ? "model" : "gözlem"}; }
  if(mod){ if(!b.zm) return null; return {renk: rgbA(b.zm.renk), bas: b.zmk === 6 ? b.zm.ad : `${b.zm.ad} · ${r2(y.rm)}`, alt: b.zg ? `Gözlem: ${b.zg.ad.toLocaleLowerCase("tr-TR")}` : "model"}; }
  if(!b.zg) return null;
  if(b.zgk === 6) return {renk: rgbA(b.zg.renk), bas: b.zg.ad, alt: "gözlem"};
  return {renk: rgbA(b.zg.renk), bas: `${y.mem} memeli · ~${y.kus ?? 0} kuş`, alt: `${y.kurb ?? 0} kurbağa · model: ${b.zm ? b.zm.ad.toLocaleLowerCase("tr-TR") : "yok"}`}; }
const r2 = v => (Math.round(v*100)/100).toLocaleString("tr-TR", {minimumFractionDigits: 2});

/* ---- çağrı balonu ve halka (C) ---- */
const cagri = $("#cagri"), halka = $("#halka"); let secO = null, cagriBoy = [0, 0], okuSira = 0;
const r0 = v => eksi(Math.round(v)), r1 = v => eksi((Math.round(v*10)/10).toLocaleString("tr-TR")), bin = v => eksi(Math.round(v).toLocaleString("tr-TR"));
function noktaOzet(o){
  const ay = S.ay < 0 ? null : S.ay, k = S.katman, mAy = ay === null ? new Date().getMonth() : ay;
  if(k === "ulasim") return ulOzet(o);
  if(k === "gaez" && o.kara){ const g = gaezHesap(o), h = tarimHesap(o);
    if(g) return {renk: tarimRenk(g.si), bas: `${g.si}/100${g.ekin ? " · " + g.ekin : ""}`, alt: h ? `Tarım modeli: ${tarimKisa(h)}` : "GAEZ uygunluk"};
    return {renk: "#888", bas: "Veri yok", alt: "GAEZ"}; }
  if(k === "tarimg" && o.kara){ const h = tarimHesap(o), m = h ? tarimKisa(h) : "";
    if(o.tgPay !== undefined) return {renk: rampaTg(o.tgPay), bas: `%${o.tgPay} tarım alanı`, alt: m ? `Model: ${m}` : (o.yer && o.yer.length ? o.yer.slice(0, 2).join(", ") : "gözlem, 2019")};
    return {renk: "#888", bas: "Kapsam dışı", alt: "Veri 70°K ile 60°G arasında"}; }
  if(k === "bitki" && yapiAcik() && o.kara){ const v = yapiOzet(o); if(v) return v; }
  if((k === "bitki" || k === "hayvan") && o.kara && o.ya && YS()){ const v = yasamOzet(o); if(v) return v; }
  if(k === "kaya" && o.kara && yuzeyAcik() && o.yz) return {renk: rgbA(o.yz.renk), bas: o.yz.ad, alt: "yüzey çökeli · GUM"};
  if(k === "kaya" && o.kara && o.ky) return {renk: rgbA(o.ky.renk), bas: o.ky.ad, alt: o.ky.ortam.split(":")[0]};
  if(k === "gorunum" && o.kara && o.go) return {renk: rgbA(o.go.renk), bas: o.go.ad, alt: `${o.go.ornek.split(",")[0]} gibi`};
  if(k === "levha" && o.lv && !o.kismi){ const v = levhaOzet(o); if(v) return v; }
  if(k === "toprak" && o.kara && TP()){ const v = toprakOzet(o); if(v) return v; }
  if(k === "tarim" && o.kara){ const h = tarimHesap(o);
    // sayı sınıfı zaten söyler: yanında sınıf adı değil ekin (sahibi, Dünyam'da 5 Aralık)
    if(h) return {renk: h.renk, bas: h.buz ? h.sinif.ad : h.ekilir ? `${h.ad} · ${h.puan}/100` : trEkin() ? h.ad : `${h.puan}/100`,
      alt: h.ekilir ? "en uygun ekin" : o.yer && o.yer.length ? o.yer.slice(0, 2).join(", ") : [o.kod, o.yuk !== null ? `${bin(o.yuk)} m` : ""].filter(Boolean).join(" · ")}; }
  if(o.kismi){ const m = o.yuk !== null ? `${bin(o.yuk)} m` : konumYaz(o.lon, o.lat);       // ilk aşama: yükseklik ve sınıf
    if(o.kara) return {renk: KPAL[o.kod] || "#888", bas: k === "yukseklik" || !o.kod ? m : (KNAME[o.kod] || "Kara"), alt: k === "yukseklik" || !o.kod ? "yükleniyor…" : `${o.kod} · ${m}`};
    return {renk: "#1d3544", bas: o.gol ? "Göl" : "Deniz", alt: o.yuk !== null && o.yuk < 0 ? `${bin(-o.yuk)} m derin` : konumYaz(o.lon, o.lat)}; }
  if(o.kara && o.T){ const ort = o.T.reduce((a, b) => a + b, 0)/12, top = o.P.reduce((a, b) => a + b, 0), ad = o.kod, iklim = [ad, `${r0(ort)}°`, `${bin(top)} mm`].filter(Boolean).join(" · ");
    const renk = KPAL[ad] || "#888";
    if(k === "sicaklik") return {renk, bas: `${r1(ay === null ? ort : o.T[ay])} °C`, alt: [ay === null ? "yıllık ortalama" : `${AYLAR[ay]} ortalaması`, ad].filter(Boolean).join(" · ")};
    if(k === "yagis") return {renk, bas: ay === null ? `${bin(top)} mm/yıl` : `${bin(o.P[ay])} mm`, alt: [ay === null ? "yıllık toplam" : AYLAR[ay], ad].filter(Boolean).join(" · ")};
    if(k === "kar"){ const n = [...Array(12).keys()].filter(m => o.ortu >> m & 1).length;
      return {renk, bas: o.kalici ? "Kalıcı kar (buzul)" : ay === null ? (n ? `${n} ay kar örtüsü` : "Kar örtüsü yok") : (o.ortu >> ay & 1 ? `${AYLAR[ay]} ortasında yerde kar var` : "Yerde kar yok"), alt: iklim}; }
    if(k === "dolasim"){ const rz = ruzgarAl(o.lon, o.lat, mAy); if(rz){ const hz = Math.hypot(...rz); return {renk, bas: `${r1(hz)} m/s · ${bofor(hz)} bofor`, alt: `${nereden(rz[0], rz[1])} · ${AYLAR[mAy]}`}; } }
    if(k === "yukseklik" && o.yuk !== null) return {renk, bas: `${bin(o.yuk)} m`, alt: o.yer && o.yer.length ? o.yer.join(", ") : iklim};
    return {renk, bas: KNAME[ad] || "Kara", alt: o.yer && o.yer.length ? o.yer.slice(0, 2).join(", ") : iklim}; }
  const ad = o.gol ? "Göl" : o.kara ? "Kara" : "Deniz", dz = !o.kara ? denizAl(o.lon, o.lat, mAy) : null;
  if(k === "yukseklik" && o.yuk !== null) return {renk: "#1d3544", bas: o.yuk < 0 ? `${bin(-o.yuk)} m derin` : `${bin(o.yuk)} m`, alt: ad};
  if(k === "dolasim"){ const f = S.akim === "akinti" ? akintiAl(o.lon, o.lat, mAy) : ruzgarAl(o.lon, o.lat, mAy);
    if(f){ const hz = Math.hypot(...f); return {renk: "#1d3544", bas: S.akim === "akinti" ? `${Math.round(hz*100)} cm/s akıntı` : `${r1(hz)} m/s · ${bofor(hz)} bofor`, alt: `${S.akim === "akinti" ? yone(f[0], f[1]) : nereden(f[0], f[1])} · ${AYLAR[mAy]}`}; } }
  return {renk: "#1d3544", bas: ad, alt: dz ? `su ${r1(dz.sst)}° · ${AYLAR[mAy]}` : konumYaz(o.lon, o.lat)}; }
function cagriYaz(v, yeni){
  if(!isaret){ cagri.hidden = true; halka.hidden = true; return; }
  if(yeni) for(const e of [cagri, halka]){ e.classList.remove("yeni"); void e.offsetWidth; e.classList.add("yeni"); }
  cagri.querySelector("i").style.background = v.renk; cagri.querySelector("b").textContent = v.bas; cagri.querySelector(".c-alt").textContent = v.alt;
  cagri.hidden = false; halka.hidden = false; cagriBoy = [cagri.offsetWidth, cagri.offsetHeight]; cagriYerlestir(); hazirla(); }
function cagriYerlestir(){ if(!isaret) return; const [x, y] = ekranA(isaret[0], isaret[1]), g = gorunen(), [w, h] = cagriBoy;
  halka.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`;
  let cy = y - 20 - h, asagi = false; if(cy < g.ust){ cy = y + 20; asagi = true; }
  const cx_ = Math.max(10, Math.min(g.w - w - 10, x - w/2));
  cagri.classList.toggle("gizli", !!dDurak || x < -4 || x > g.w + 4 || y < g.ust - 30 || y > g.h + 10); cagri.classList.toggle("asagi", asagi);
  cagri.style.setProperty("--kx", Math.max(10, Math.min(w - 10, x - cx_)).toFixed(1) + "px");
  cagri.style.transform = `translate3d(${cx_.toFixed(1)}px,${cy.toFixed(1)}px,0)`; }
function cerceveDegisti(){ cagriYerlestir();
  const h = sigdirDegerleri(), uzak = Math.abs(Math.log(V.k/h.k)) > 0.35 || Math.abs(V.ox - h.ox) > EW*0.3 || Math.abs(V.oy - h.oy) > EH*0.25;
  $("#ortala").classList.toggle("gorunur", uzak); }
// seçilen noktanın verisi; aynı anda gelen eski yanıtlar atılır
let acBekle = -1;   // balona veri tamamlanmadan basıldıysa o okumanın sırası: kart veri gelince açılır (29 Aralık; basış yok sayılıyordu)
async function noktaOku(ayrintiAc){ const s = ++okuSira, [lon, lat] = isaret;
  const o = await noktaVeri(lon, lat, ilk => { if(s === okuSira && isaret){ secO = ilk; cagriYaz(noktaOzet(ilk)); } });   // balon ilk aşamada çıkar
  if(s !== okuSira || !isaret) return; secO = o; cagriYaz(noktaOzet(o)); if(dDurak) detayYaz(); if(ayrintiAc || acBekle === s) detayAc();
  // yer adı sonradan gelir: balon ve açıksa kart yenilenir (seçim bu arada değiştiyse atılır)
  o.yerSoz.then(() => { if(s !== okuSira || secO !== o) return; cagriYaz(noktaOzet(o)); if(dDurak) detayYaz(); }); }
function noktaSec(lon, lat, ayrintiAc){ isaret = [lon, lat]; aranan = aranan && aranan.lon === lon && aranan.lat === lat ? aranan : null;
  cagriYaz({renk: "#555", bas: "…", alt: konumYaz(lon, lat)}, true); gecmisIt(); cizIste(); return noktaOku(ayrintiAc); }
function secimKapat(){ isaret = null; secO = null; okuSira++; cagri.hidden = true; halka.hidden = true; if(dDurak) detayKapat(); cizIste(); }

/* ---- ölçüm (4 Aralık; Dünyam'daki araçla aynı: dokun ve sürükle, büyüteç, küre üstünde hesap) ----
   Mesafe büyük daire, alan büyük daire kenarlı küresel çokgen (Van Oosterom ve Strackee 1983) Dünya'nın
   ortalama yarıçapıyla (6.371 km); WGS84 elipsoidine göre hata %0,5'in altında. Kartta yolda yükseklik
   profili (ETOPO; denizde derinlik) ve Köppen şeridi, alanda kara payı, ilk üç Köppen sınıfı, yağış,
   sıcaklık (WorldClim), en yüksek nokta. Döşemeler kaba seviyeden okunur (yükseklik z2 ~10 km, iklim z2). */
const RKM = 6371, RAD = Math.PI/180;
const olcSvg = $("#olc"), olcKart = $("#olc-kart"), olcAc = $("#olc-ac"), buyEl = $("#buyutec"), buyCv = buyEl.querySelector("canvas"), buyC = buyCv.getContext("2d"), buyYazi = buyEl.querySelector("span");
let olc = null, olcSur = null, olcHesapZ = 0, olcSira = 0, olcUzun = 0;
const vek = n => { const a = n.lat*RAD, b = n.lon*RAD; return [Math.cos(a)*Math.cos(b), Math.cos(a)*Math.sin(b), Math.sin(a)]; };
const vNok = v => ({lat: Math.asin(Math.max(-1, Math.min(1, v[2])))/RAD, lon: Math.atan2(v[1], v[0])/RAD});
const vIc = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
const vCap = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const vAci = (a, b) => Math.atan2(Math.hypot(...vCap(a, b)), vIc(a, b));
const kmArasi = (p, q) => vAci(vek(p), vek(q))*RKM;
function yay(p, q, adim = 0.5){ const a = vek(p), b = vek(q), w = vAci(a, b), n = Math.max(1, Math.ceil(w/RAD/adim)), s = Math.sin(w), out = [];
  for(let i=0;i<=n;i++){ const t = i/n; if(s < 1e-9){ out.push(p); continue; } const k1 = Math.sin((1-t)*w)/s, k2 = Math.sin(t*w)/s;
    out.push(vNok([a[0]*k1 + b[0]*k2, a[1]*k1 + b[1]*k2, a[2]*k1 + b[2]*k2])); }
  // boylam sürekli kalsın (180°'yi geçen yay ekranda kopmasın)
  for(let i=1;i<out.length;i++){ while(out[i].lon - out[i-1].lon > 180) out[i].lon -= 360; while(out[i].lon - out[i-1].lon < -180) out[i].lon += 360; }
  return out; }
function kureAlan(N){ const v = N.map(vek); let E = 0;
  for(let i=1;i<v.length-1;i++){ const a = v[0], b = v[i], c = v[i+1]; E += 2*Math.atan2(vIc(a, vCap(b, c)), 1 + vIc(a, b) + vIc(b, c) + vIc(c, a)); }
  return Math.abs(E)*RKM*RKM; }
const kenarlar = () => { const n = olc.n, k = []; for(let i=0;i<n.length-1;i++) k.push([n[i], n[i+1]]); if(olc.kapali && n.length > 2) k.push([n[n.length-1], n[0]]); return k; };
const kmYaz = v => v < 10 ? `${r1(v)} km` : `${bin(v)} km`;
const TR_KM2 = 783562, IST_ANK_KM = 351;
function olcCiz(){
  if(!olc){ if(!olcSvg.hasAttribute("hidden")){ olcSvg.setAttribute("hidden", ""); olcSvg.innerHTML = ""; } return; }
  olcSvg.removeAttribute("hidden");
  const xy = n => { const [x, y] = ekranA(n.lon, n.lat); return `${x.toFixed(1)},${y.toFixed(1)}`; };
  let d = "", ic = "", yazi = "";
  for(const [p, q] of kenarlar()) d += "M" + yay(p, q).map(xy).join("L");
  if(olc.kapali && olc.n.length > 2){ const t = []; for(const [p, q] of kenarlar()) t.push(...yay(p, q)); ic = `<path class="ic" d="M${t.map(xy).join("L")}Z"/>`; }
  const k = kenarlar();
  if(k.length <= 14) for(const [p, q] of k){ const [x1, y1] = ekranA(p.lon, p.lat), [x2, y2] = ekranA(q.lon, q.lat);
    if(Math.hypot(x2-x1, y2-y1) > 70){ const t = vek(p).map((v, i) => v + vek(q)[i]), L = Math.hypot(...t) || 1, o = vNok(t.map(v => v/L)), [x, y] = ekranA(o.lon, o.lat);
      yazi += `<text x="${x.toFixed(1)}" y="${(y - 7).toFixed(1)}">${kmYaz(kmArasi(p, q))}</text>`; } }
  const daire = olc.n.map((n, i) => { const [x, y] = ekranA(n.lon, n.lat);
    return `<circle class="${i === 0 && !olc.kapali && olc.n.length > 2 ? "ilk" : ""}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${olcSur && olcSur.i === i ? 8 : 6.5}"/>`; }).join("");
  olcSvg.innerHTML = ic + (d ? `<path class="golge" d="${d}"/><path class="yol" d="${d}"/>` : "") + yazi + daire;
  if(olcSur && olc.n[olcSur.i]) buyutecCiz(olc.n[olcSur.i]); }
function buyutecCiz(n){ const [x, y] = ekranA(n.lon, n.lat), S_ = 132, K = 3, kaynak = S_/K;
  let bx = x - S_/2, by = y - S_ - 82; if(by < 8) by = y + 64; bx = Math.max(8, Math.min(innerWidth - S_ - 8, bx));
  buyEl.hidden = false; buyEl.style.transform = `translate(${bx.toFixed(1)}px,${by.toFixed(1)}px)`;
  const p = Math.round(S_*dpr); if(buyCv.width !== p){ buyCv.width = p; buyCv.height = p; }
  buyC.setTransform(1, 0, 0, 1, 0, 0); buyC.imageSmoothingEnabled = false; buyC.fillStyle = "#0b141a"; buyC.fillRect(0, 0, p, p);
  const sx = (x - kaynak/2)*dpr, sy = (y - kaynak/2)*dpr, sw = kaynak*dpr;
  buyC.drawImage(zc, sx, sy, sw, sw, 0, 0, p, p); buyC.drawImage(cc, sx, sy, sw, sw, 0, 0, p, p);
  const o = p/2, a = 7*dpr; buyC.strokeStyle = "rgba(0,0,0,.75)"; buyC.lineWidth = 3*dpr; buyC.strokeRect(o - a, o - a, 2*a, 2*a);
  buyC.strokeStyle = "#fff"; buyC.lineWidth = 1.4*dpr; buyC.strokeRect(o - a, o - a, 2*a, 2*a);
  buyYazi.textContent = konumYaz(n.lon, n.lat); }
// örnek: yükseklik (z2; denizde derinlik eksi), kara, Köppen kodu (z3 renginden), istenirse yıllık sıcaklık ve yağış (z2)
async function olcOrnek(lon, lat, iklim){
  const yk = await pikselOku("yuk", lon, lat, 2); if(!yk) return {kara: false, m: null};
  const o = {kara: !!(yk[2] & 128) && !(yk[2] & 64), m: yk[0]*256 + yk[1] - D.zemin.yuk_ofset};
  if(o.kara){ const kp = await pikselOku("kop", lon, lat, 3);
    if(kp && kp[3]) for(const [k, c] of Object.entries(KPAL)){ const h = hex(c); if(h[0] === kp[0] && h[1] === kp[1] && h[2] === kp[2]){ o.kod = k; break; } }
    if(iklim){ const tp = await Promise.all(["t0","t1","t2","t3","p0","p1","p2","p3"].map(k => pikselOku(k, lon, lat, 2))); let T = 0, P = 0, ok = true;
      for(let q=0;q<4;q++) for(let c=0;c<3;c++){ const t = tp[q], p = tp[4+q]; if(!t || !t[3] || !t[c]){ ok = false; break; } T += t[c]/2 - 60; P += ((p[c]-1)/5.68)**2; }
      if(ok){ o.T = T/12; o.P = P; } } }
  return o; }
async function yolOzet(){ const k = kenarlar(), top = k.reduce((s, [p, q]) => s + kmArasi(p, q), 0); if(top <= 0) return "";
  const N = 120, adim = top/N, yer = []; let kalan = 0;
  for(const [p, q] of k){ const L = kmArasi(p, q), a = vek(p), b = vek(q), w = L/RKM, s = Math.sin(w);
    for(let d = kalan; d <= L + 1e-9; d += adim){ const t = L ? d/L : 0, k1 = s < 1e-9 ? 1-t : Math.sin((1-t)*w)/s, k2 = s < 1e-9 ? t : Math.sin(t*w)/s;
      yer.push(vNok([a[0]*k1+b[0]*k2, a[1]*k1+b[1]*k2, a[2]*k1+b[2]*k2])); }
    kalan = (kalan - L) % adim; if(kalan < 0) kalan += adim; }
  const S_ = await Promise.all(yer.map(n => olcOrnek(n.lon, n.lat, false)));
  const m = S_.map(o => o.m == null ? 0 : o.m), kara = S_.filter(o => o.kara).length/S_.length;
  let enY = -1e9, cik = 0, inis = 0; S_.forEach((o, i) => { if(o.kara && o.m > enY) enY = o.m;
    if(i && o.kara && S_[i-1].kara){ const dz = o.m - S_[i-1].m; if(dz > 0) cik += dz; else inis -= dz; } });
  const lo = Math.min(0, ...m), hi = Math.max(100, ...m), W2 = 300, H2 = 84, x = i => (i/(m.length-1)*W2).toFixed(1), y = v => (H2 - 4 - (v - lo)/(hi - lo)*(H2 - 10)).toFixed(1);
  const prof = `<svg viewBox="0 0 ${W2} ${H2}" preserveAspectRatio="none"><path d="M0,${y(0)}H${W2}" stroke="rgba(255,255,255,.18)" stroke-width="1" fill="none"/>`
    + `<path d="M0,${H2}L${m.map((v, i) => `${x(i)},${y(v)}`).join("L")}L${W2},${H2}Z" fill="rgba(140,165,120,.55)"/>`
    + `<path d="M${m.map((v, i) => `${x(i)},${y(v)}`).join("L")}" stroke="#e6e8e8" stroke-width="1.4" fill="none" vector-effect="non-scaling-stroke"/></svg>`;
  const serit = `<div class="serit">${S_.map(o => `<i style="flex:1;background:${o.kara ? (KPAL[o.kod] || "#777") : "#1b3640"}"></i>`).join("")}</div>`;
  const kat = top/IST_ANK_KM;
  return prof + serit + `<div class="satir2"><span>${kara > 0 ? `en yüksek ${bin(enY)} m` : "tamamı deniz"}</span>`
    + (cik > 0 ? `<span>çıkış ${bin(cik)} m · iniş ${bin(inis)} m</span>` : "") + `<span>kara %${r0(kara*100)}</span></div>`
    + `<p class="not">Profil karada yükseklik, denizde derinlik (ETOPO, ~10 km); şerit Köppen sınıfı. ${kat >= 0.2 && kat < 40 ? `İstanbul-Ankara kuş uçuşunun (351 km) ${r1(kat)} katı.` : ""}</p>`; }
async function alanOzet(A){ const n = olc.n; let la0 = 90, la1 = -90, lo0 = 1e9, lo1 = -1e9;
  const halka = []; for(const [p, q] of kenarlar()) halka.push(...yay(p, q, 0.25));
  for(const p of halka){ la0 = Math.min(la0, p.lat); la1 = Math.max(la1, p.lat); lo0 = Math.min(lo0, p.lon); lo1 = Math.max(lo1, p.lon); }
  void n;
  const icinde = (x, y) => { let c = false; for(let i=0, j=halka.length-1; i<halka.length; j=i++){ const a = halka[i], b = halka[j];
    if((a.lat > y) !== (b.lat > y) && x < (b.lon-a.lon)*(y-a.lat)/(b.lat-a.lat) + a.lon) c = !c; } return c; };
  const nx = 24, ny = 18, yer = [];
  for(let iy=0; iy<ny; iy++) for(let ix=0; ix<nx; ix++){ const p = {lon: lo0 + (ix+0.5)/nx*(lo1-lo0), lat: la0 + (iy+0.5)/ny*(la1-la0)}; if(icinde(p.lon, p.lat)) yer.push(p); }
  if(!yer.length) return "";
  const S_ = await Promise.all(yer.map(p => olcOrnek(((p.lon + 540) % 360) - 180, p.lat, true)));
  let w = 0, wk = 0, wi = 0, T = 0, P = 0, enY = -1e9; const say = {};
  S_.forEach((o, i) => { const a = Math.cos(yer[i].lat*RAD); w += a; if(!o.kara) return; wk += a; if(o.kod) say[o.kod] = (say[o.kod] || 0) + a;
    if(o.m > enY) enY = o.m; if(o.T != null){ wi += a; T += o.T*a; P += o.P*a; } });
  const ilk = Object.entries(say).sort((a, b) => b[1] - a[1]).slice(0, 3), tr = A/TR_KM2;
  return `<div class="satir2"><span>kara %${r0(wk/w*100)}</span>${ilk.map(([k, v]) => `<span><i style="background:${KPAL[k] || "#888"}"></i>${k} %${r0(v/wk*100)}</span>`).join("")}</div>`
    + (wi ? `<div class="satir2"><span>yağış ${bin(P/wi)} mm/yıl</span><span>ortalama ${r1(T/wi)} °C</span>${enY > -1e8 ? `<span>en yüksek ${bin(enY)} m</span>` : ""}</div>` : "")
    + `<p class="not">Türkiye'nin (783.562 km²) ${tr >= 0.1 ? r1(tr) : virgul(tr.toFixed(3))} katı. Paylar kara alanına göre (~430 örnek).</p>`; }
function olcKartYaz(){ if(!olc) return;
  const n = olc.n, k = kenarlar(), top = k.reduce((s, [p, q]) => s + kmArasi(p, q), 0), sek = $("#olc-sekil");
  $("#olc-geri").disabled = !n.length; $("#olc-temizle").disabled = !n.length;
  sek.hidden = n.length < 3; sek.textContent = olc.kapali ? "Yola çevir" : "Alanı kapat";
  const deg = $("#olc-deger"), alt = $("#olc-alt"), ic = $("#olc-ic");
  if(n.length < 2){ deg.textContent = n.length ? "1 nokta" : "Ölçüm"; alt.textContent = "Haritaya dokunarak nokta koy. Noktayı sürükle (büyüteç açılır); ilk noktaya dokununca alan kapanır."; ic.innerHTML = ""; return; }
  if(olc.kapali){ deg.textContent = `${bin(kureAlan(n))} km²`; alt.textContent = `çevre ${kmYaz(top)} · ${n.length} köşe`; }
  else { deg.textContent = kmYaz(top); alt.textContent = `${n.length} nokta · büyük daire üstünde`; }
  clearTimeout(olcHesapZ); const sira = ++olcSira;
  olcHesapZ = setTimeout(async () => { if(!olc) return; const h = olc.kapali ? await alanOzet(kureAlan(olc.n)) : await yolOzet();
    if(olc && sira === olcSira) ic.innerHTML = h; }, olcSur ? 500 : 80); }
function olcBasla(ilk){ if(isaret) secimKapat(); if(dDurak) detayKapat(); const l = acikLevha(); if(l) levhaKapat(l);
  olc = {n: ilk ? [ilk] : [], kapali: false}; olcSur = null;
  document.body.classList.add("olcum"); olcAc.setAttribute("aria-pressed", "true"); olcKart.hidden = false; olcKartYaz(); cizIste(); gecmisIt(); }
function olcBitir(){ olc = null; olcSur = null; buyEl.hidden = true; document.body.classList.remove("olcum");
  olcAc.setAttribute("aria-pressed", "false"); olcKart.hidden = true; cizIste(); }
olcAc.addEventListener("click", () => olc ? olcBitir() : olcBasla(null));
$("#olc-kapat").addEventListener("click", olcBitir);
$("#olc-geri").addEventListener("click", () => { if(!olc) return; if(olc.kapali) olc.kapali = false; else olc.n.pop(); olcKartYaz(); cizIste(); });
$("#olc-temizle").addEventListener("click", () => { if(!olc) return; olc.n = []; olc.kapali = false; olcKartYaz(); cizIste(); });
$("#olc-sekil").addEventListener("click", () => { if(!olc || olc.n.length < 3) return; olc.kapali = !olc.kapali; olcKartYaz(); cizIste(); });
$("#detay-olc").addEventListener("click", e => { e.stopPropagation(); olcBasla(isaret ? {lon: isaret[0], lat: isaret[1]} : null); });
const olcKose = (x, y) => { if(!olc) return -1; let en = -1, ed = 24;
  olc.n.forEach((n, i) => { const [a, b] = ekranA(n.lon, n.lat), d = Math.hypot(a - x, b - y); if(d < ed){ ed = d; en = i; } }); return en; };
const olcNokta = (x, y) => { const [lon, lat] = ekranDen(x, y); return {lon: ((lon + 540) % 360) - 180, lat: Math.max(-89.9, Math.min(89.9, lat))}; };
function olcDokun(x, y){ const i = olcKose(x, y); let ne = false;
  if(i === 0 && olc.n.length > 2 && !olc.kapali){ olc.kapali = true; ne = "kapat"; }
  else if(i < 0){ if(Math.abs(ekranDen(x, y)[1]) > 90) return false; olc.n.push(olcNokta(x, y)); ne = "ekle"; }   // haritanın dışı değil
  if(ne){ olcKartYaz(); cizIste(); } return ne; }

cagri.addEventListener("click", e => { if(e.target.closest(".c-kapat")) return secimKapat(); if(secO && !secO.kismi) detayAc(); else acBekle = okuSira; });

/* ---- ayrıntı içeriği (Dünyam ile aynı düzen: kısa özet, dört sayı, klimagram, tek satırlık konular) ---- */
const kalem = (ad, deger, ic, renk) => {
  const b = `<i class="nokta"${renk ? ` style="background:${renk}"` : ""}></i><span class="k-ad">${ad}</span><span class="k-deger">${deger}</span>`;
  return ic ? `<details class="kalem"><summary>${b}</summary><div class="kalem-ic">${ic}</div></details>` : `<div class="kalem">${b}</div>`; };
const bol = (b, ic) => ic ? `<section class="d-bolum"><h4>${b}</h4>${ic}</section>` : "";
const kutular = a => `<div class="d-sayilar">${a.map(([v, t]) => `<div><em>${v}</em><span>${t}</span></div>`).join("")}</div>`;
let klimV = null, klimAy = -1, klimTut = null;
function karaDetay(o){
  const {T, P} = o, ad = o.kod, ort = T.reduce((a, b) => a + b, 0)/12, top = P.reduce((a, b) => a + b, 0);
  const s = T.indexOf(Math.max(...T)), c = T.indexOf(Math.min(...T)), ay3 = m => AYLAR[m].slice(0, 3);
  const n = [...Array(12).keys()].filter(m => o.ortu >> m & 1);
  const kar = o.kalici ? kalem("Kar", "kalıcı (buzul)") : n.length ? kalem("Kar örtüsü", n.length === 12 ? "bütün yıl" : `${n.length} ay`,
    (n.length < 12 ? `<p>Kar örtüsünün yerde olduğu aylar: ${ayAraligi(o.ortu)}.</p>` : "")
    + `<p class="soluk">Ölçüm değil; aylık sıcaklık ve yağıştan Dünyam'ın kar modeliyle hesaplandı.</p>`) : kalem("Kar örtüsü", "yok");
  return `<header class="d-bas"><i style="background:${KPAL[ad] || "#888"}"></i><div><h3>${KNAME[ad] || "Kara"}</h3><p>${ad ? `<b>${ad}</b> ` : ""}${o.yuk !== null ? bin(o.yuk) + " m · " : ""}${konumYaz(o.lon, o.lat)}</p></div></header>`
    + `<p class="d-cumle">${iklimCumlesi(T, P)}</p>` + (o.yer && o.yer.length ? `<p class="d-ref">${o.yer.map(esc).join(", ")}</p>` : "")
    + kutular([[`${r0(ort)}°`, "yıllık ortalama"], [bin(top), "mm yıllık yağış"], [`${r0(T[s])}°`, `en sıcak ay · ${ay3(s)}`], [`${r0(T[c])}°`, `en soğuk ay · ${ay3(c)}`]])
    + bol("İklim", klimKutu(klimV = {T, P, gun: null, kar: null, ortuAy: o.ortu}, klimAy = S.ay) + kar)
    + bol("Ulaşım", ulSatirlari(o))
    + bol("Yeryüzü", (o.yuk !== null ? kalem("Yükseklik", `${bin(o.yuk)} m`) : "") + gorunumSatiri(o) + levhaSatiri(o) + kayaSatiri(o))
    + bol("Yaşam", bitkiSatiri(o) + yapiSatiri(o) + hayvanSatiri(o) + zenginSatiri(o) + toprakSatiri(o) + tarimSatiri(o) + gaezSatiri(o) + tarimGozlemSatiri(o))
    + `<p class="d-not">Sınıf: Beck vd., 1991-2020 (1 km). İklim: WorldClim, 1970-2000 (~4,6 km). Dönemler farklı olduğundan sınıf ile grafik her zaman örtüşmeyebilir.</p>`; }
// gözlem ve model yan yana; satırın değeri gözlem (gerçek Dünya), model karşılaştırma için
function bitkiSatiri(o){ if(!o.ya || !YS()) return ""; const y = o.ya, b = yasamBil(y, o.kod), Y = D.yg; if(!b.bg && !b.bm) return "";
  const a = b.bg || b.bm, ayni = b.bg && b.bm && b.bg.ad === b.bm.ad;
  return kalem("Bitki örtüsü", a.ad, `<p>${a.ne}</p><p class="soluk">Dünya'da örnek: ${a.ornek}.</p>`
    + (y.rf ? `<p class="soluk">Gözlem (Ramankutty ve Foley 1999, potansiyel doğal örtü): ${Y.bitki.rf[y.rf]}.</p>` : "")
    + (b.bm ? `<p>${ayni ? "Model de aynı biyomu buluyor." : `Model (Dünyam'ın bitki kuralları, WorldClim iklimiyle): <b>${b.bm.ad}</b>.`}</p>` : "")
    + `<p class="soluk">Potansiyel örtü: insan etkisi olmasaydı. Tarımın yoğun olduğu yerlerde gözlem verisi de bir modelle (BIOME3) doldurulmuş.</p>`, rgbA(a.renk)); }
function hayvanSatiri(o){ if(!o.ya || !YS()) return ""; const y = o.ya, b = yasamBil(y, o.kod), Y = D.yg; if(!b.hg && !b.hm) return "";
  const a = b.hg || b.hm, ayni = b.hg && b.hm && b.hg.ad === b.hm.ad, eko = y.eko >= 0 ? Y.topluluk.ekobolgeler[y.eko] : null;
  return kalem("Hayvan topluluğu", a.ad, `<p>${a.ne}</p><p class="soluk">Tipik hayvanlar: ${a.hayvanlar}. Örnek: ${a.ornek}.</p>`
    + (eko ? `<p class="soluk">Ekobölge (RESOLVE 2017): ${esc(eko[0])}; ${Y.topluluk.resolve[eko[1]] || ""}.</p>` : "")
    + (b.hm ? `<p>${ayni ? "Model de aynı topluluğu buluyor." : `Model (Dünyam'ın kuralı: biyom, dağ, sulak alan): <b>${b.hm.ad}</b>.`}</p>` : ""), rgbA(a.renk)); }
function zenginSatiri(o){ if(!o.ya || !YS()) return ""; const y = o.ya, b = yasamBil(y, o.kod); if(!b.zg && !b.zm) return "";
  const sayi = b.zg && b.zgk !== 6 ? `${y.mem} memeli, ~${y.kus ?? 0} kuş, ${y.kurb ?? 0} kurbağa` : "";
  return kalem("Tür zenginliği", sayi ? `${y.mem + (y.kus ?? 0) + (y.kurb ?? 0)} tür` : (b.zg || b.zm).ad,
    (sayi ? `<p>~10 km'lik hücrede yaşayan tür sayısı: ${sayi} (Jenkins vd. 2013, BiodiversityMapping.org; kuş sayısı 3'lük adımla saklandı).</p>`
      + `<p class="soluk">Üç grubun dünyadaki en yüksek değerlere göre ortalaması: ${r2(y.ri)}, ${b.zg.ad.toLocaleLowerCase("tr-TR")}.</p>` : "")
    + (b.zm ? `<p>Model (su-enerji dengesi, arazi çeşitliliği, sulak alan): ${b.zmk === 6 ? b.zm.ad : `${r2(y.rm)}, ${b.zm.ad.toLocaleLowerCase("tr-TR")}`}.</p>` : "")
    + `<p class="soluk">İki ölçek aynı değil: modelin sınıfları kendi indeksinin eşikleri. Karşılaştırma sıraya bakar (Spearman ${virgul(String(D.yk ? D.yk.zenginlik_spearman : ""))}).</p>`,
    rgbA((b.zg || b.zm).renk)); }
function toprakSatiri(o){ const t = o.topId !== undefined && D.tarim.topraklar[o.topId], g = o.tpg, m = o.tpm;
  if(g) return kalem("Toprak", g.ad, `<p>${g.ne}</p><p class="soluk">Dünya'da örnek: ${g.ornek}.</p>`
    + `<p class="soluk">Gözlem: SoilGrids 2.0${t ? `, en olası WRB sınıfı ${t.ad}` : ""} (Dünyam'ın türlerine çevrildi).</p>`
    + (m ? `<p>${m.ad === g.ad ? "Model de aynı türü buluyor." : `Model (Dünyam'ın toprak tablosu, WorldClim iklimiyle): <b>${m.ad}</b>.`}</p>` : ""), rgbA(g.renk));
  if(!t) return "";
  return kalem("Toprak", t.ad, `<p>${t.ne}</p><p class="soluk">SoilGrids 2.0, en olası WRB sınıfı.</p>`); }
const URUN = {0: "ekin yetişmez", 1: "yılda bir ürün", 1.5: "yılda bir, kimi yıl iki ürün", 2: "yılda iki ürün",
  2.5: "yılda iki, kimi yıl üç ürün", 3: "yılda üç ürün"};
const DEK = ["başında", "ortasında", "sonunda"];
// Dünyam'ın tarimSatiri'yle aynı: ilk üç ekin, en uygunun beş etkeni, ekim zamanı, yılda ürün, nadas
function tarimSatiri(o){ const h = tarimHesap(o); if(!h) return ""; const T = D.te, rgb = r => `rgb(${r.join(",")})`;
  if(h.buz) return kalem("Tarım", h.sinif.ad, `<p>${h.sinif.ne}</p>`, h.renk);
  if(!h.ekilir) return kalem("Tarım", T.ekilmez.ad, `<p>${T.ekilmez.ne}</p>`, rgb(T.ekilmez.renk));
  const E = T.etkenler, z = Math.min(h.zayif, E.length - 1);
  const liste = h.ek.map((e, i) => e && h.puanlar[i] >= 10 ? `<div class="etken ekin"><span><i class="ek-renk" style="background:${rgb(e.renk)}"></i>${e.ad}</span>`
    + `<i><b style="width:${h.puanlar[i]}%"></b></i><em>${h.puanlar[i]}</em></div>` : "").join("");
  const cubuk = E.map((e, i) => `<div class="etken${i === z && h.etken[i] < 0.9 ? " zayif" : ""}"><span>${e.ad}</span>`
    + `<i><b style="width:${Math.round(h.etken[i]*100)}%"></b></i><em>%${Math.round(h.etken[i]*100)}</em></div>`).join("");
  const ekim = h.ekim === 255 ? "çok yıllık bitki" : `${T.aylar[Math.floor(h.ekim/3)].toLocaleLowerCase("tr-TR")} ayının ${DEK[h.ekim%3]} ekilir`;
  return kalem("Tarım", `${h.ad} · ${h.puan}/100`,
    `<p>En uygun ekinler (16-17. yüzyıl tarımıyla; sayı uygunluk, 100 en iyisi):</p>${liste}` + `<p class="soluk">Sıralama uygunluk, ekinin yaygınlığı ve yılda alınan ürünle yapılır.</p>`
    + `<p class="soluk">${h.sinif.ad} verimlilik; ${URUN[h.urun] || "yılda bir ürün"}; ${h.ad.toLocaleLowerCase("tr-TR")}: ${ekim}.</p>`
    + `<p>${h.ad} için etkenler:</p>${cubuk}`
    + (h.etken[z] < 0.9 ? `<p class="soluk">En zayıf halka: ${E[z].ad.toLocaleLowerCase("tr-TR")} (${E[z].ne}).</p>` : "")
    + (h.nadas ? `<p class="soluk">Geleneksel tarımda bu toprakta arazinin yaklaşık %${iyelik(h.nadas)} nadasta dinlenir.</p>` : "")
    + (h.sulanan ? `<p class="soluk">Nehir ya da göl kıyısında; sulama yapılabilir.</p>` : "")
    + `<p class="soluk">Doğal elverişlilik; bugünkü arazi kullanımı ya da gerçek verim değil. Dünyam'daki ekin modeli, WorldClim iklimiyle.</p>`, rgb(h.ek[0].renk)); }
// FAO ve IIASA GAEZ v4: en uygun ekinin uygunluk indeksi, iki su varyantı, modelle fark
function gaezSatiri(o){ const g = gaezHesap(o); if(!g) return ""; const h = tarimHesap(o);
  const fark = h && !h.buz ? g.si - h.puan : null;
  const yorum = fark === null ? "" : Math.abs(fark) < 15 ? "Tarım modelimizle uyumlu." : fark > 0 ? "GAEZ bizim modelden daha elverişli buluyor (yüksek girdi: gübre, makine, ıslah tohum; sulamalıda her yer sulanabilir)." : "GAEZ bizim modelden daha az elverişli buluyor.";
  return kalem("GAEZ uygunluk", `${g.si}/100${g.ekin ? " · " + g.ekin : ""}`, `<p>En uygun ekin ${S.tarimSu === "yagmur" ? "yağmurla" : "sulamalı"}: ${g.ekin || "yok"}, uygunluk ${g.si}/100.</p>`
    + `<p class="soluk">Yağmurla ${g.r}/100${g.kr ? " (" + g.kr + ")" : ""}; sulamalı ${g.i}/100${g.ki ? " (" + g.ki + ")" : ""}.</p>`
    + (h ? `<p class="soluk">Tarım modelimiz (16-17. yüzyıl): ${tarimKisa(h)}. ${yorum}</p>` : "")
    + `<p class="soluk">FAO ve IIASA GAEZ v4, 15 ana ekin, 1981-2010, yüksek girdi, ~9 km.</p>`, tarimRenk(g.si)); }
// gözlenen tarım alanı ile modelin doğal elverişliliği yan yana (sahibi: "karşılaştırmak için")
function tarimGozlemSatiri(o){ if(o.tgPay === undefined) return ""; const h = tarimHesap(o), p = o.tgPay;
  let yorum = "";
  if(h && !h.buz){ if(h.puan >= 60 && p < 5) yorum = "Doğal elverişlilik yüksek ama burada tarım yok; orman, kent, otlak ya da koruma alanı olabilir.";
    else if(h.puan < 20 && p >= 30) yorum = "Doğal elverişlilik düşük ama yoğun tarım var; sulama, yoğun girdi ya da modelin kaçırdığı bir toprak olabilir.";
    else if(h.puan >= 60 && p >= 30) yorum = "Model ve gözlem uyumlu: elverişli ve yoğun işleniyor."; }
  return kalem("Tarım alanı (gözlem)", `%${p}`, `<p>2019 uydu haritasında bu ~3 km'lik pikselin %${p}'i tarım alanı.</p>`
    + (h ? `<p class="soluk">Modelin doğal elverişliliği: ${tarimKisa(h)}.${yorum ? " " + yorum : ""}</p>` : "")
    + `<p class="soluk">Potapov vd. 2021. Otlak, meyve bahçesi ve kaydırmalı tarım sayılmaz.</p>`, rampaTg(p)); }
function denizDetay(o){
  const ay = S.ay < 0 ? new Date().getMonth() : S.ay, ad = o.gol ? "Göl" : o.kara ? "Kara" : "Deniz";
  const dz = [...Array(12).keys()].map(m => denizAl(o.lon, o.lat, m)), rz = ruzgarAl(o.lon, o.lat, ay), ak = akintiAl(o.lon, o.lat, ay);
  let sayi = "", satir = [];
  if(dz.some(Boolean)){ const s = dz.map(x => x ? x.sst : null), g = s.filter(v => v !== null), mx = Math.max(...g), mn = Math.min(...g);
    const buz = dz.map((x, m) => x && x.buz > 15);
    sayi = kutular([[`${r0(g.reduce((a, b) => a + b, 0)/g.length)}°`, "yıllık su sıcaklığı"], [`${r0(mx)}°`, `en sıcak ay · ${AYLAR[s.indexOf(mx)].slice(0, 3)}`],
      [`${r0(mn)}°`, `en soğuk ay · ${AYLAR[s.indexOf(mn)].slice(0, 3)}`], [String(buz.filter(Boolean).length), "buzlu ay"]]);
    satir.push(kalem("Su sıcaklığı", `${r1(s[ay] ?? g[0])}° · ${AYLAR[ay]}`, `<div class="k-serit">${dz.map((x, m) => `<div${m === S.ay ? ' class="sec"' : ""}><span>${AY_HARF[m]}</span><i>${x ? eksi(Math.round(x.sst)) : "–"}</i></div>`).join("")}</div>`));
    satir.push(kalem("Deniz buzu", buz.some(Boolean) ? ayAraligi(buz.reduce((a, b, m) => a | (b ? 1 << m : 0), 0)) : "yok")); }
  if(rz){ const hz = Math.hypot(...rz); satir.push(kalem("Rüzgâr", `${nereden(rz[0], rz[1])}, ${r1(hz)} m/s`, `<p>${AY_DE[ay]} rüzgârın kuvveti ${bofor(hz)} bofor.</p>`)); }
  if(ak){ const hz = Math.hypot(...ak); satir.push(kalem("Akıntı", `${yone(ak[0], ak[1])}, ${Math.round(hz*100)} cm/s`)); }
  return `<header class="d-bas"><i style="background:#1d3544"></i><div><h3>${ad}</h3><p>${o.yuk !== null ? (o.yuk < 0 ? `Derinlik ${bin(-o.yuk)} m · ` : `${bin(o.yuk)} m · `) : ""}${konumYaz(o.lon, o.lat)}</p></div></header>`
    + sayi + bol("Ulaşım", ulSatirlari(o)) + bol(ad, satir.join("")) + `<p class="d-not">Su: NOAA OISST 1991-2020. Akıntı: GDP şamandıraları. Rüzgâr: NCEP 1991-2020.</p>`; }

/* ---- klimagram (Dünyam'ın iki panelli klimagramı; gece-gündüz bandı ve kar bu veride yok) ---- */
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

// Dünyam'dan (app.js): ay aralığı, Türkçe iyelik ve ay zamanı, kısa iklim cümlesi
function ayAraligi(mask){
  if(!mask) return null; if(mask === 0xfff) return "bütün yıl";
  const var_ = m => (mask >> ((m+12)%12)) & 1, par = [];
  for(let m=0;m<12;m++) if(var_(m) && !var_(m-1)){ let e = m; while(var_(e+1)) e++; par.push([m, e%12, e-m+1]); }
  par.sort((a,b)=>b[2]-a[2]);
  return ayListesi(par.map(([a,b,u]) => u===1 ? AYLAR[a] : AYLAR[a]+"–"+AYLAR[b]));
}
// "Mart, Haziran ve Ağustos–Eylül"
const ayListesi = a => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " ve " + a[a.length-1];
function aySirasi(b){ if(b.every(Boolean)) return "yıl boyu";
  const bas = b.findIndex(v => !v), ara = [];
  for(let k=1;k<=12;k++){ const j = (bas+k)%12; if(b[j] && !b[(j+11)%12]) ara.push([j, j]); else if(b[j]) ara[ara.length-1][1] = j; }
  return ayListesi(ara.map(([a, z]) => a===z ? AYLAR[a] : `${AYLAR[a]}–${AYLAR[z]}`)); }

function iyelik(n){ n = Math.round(n); const b = n % 10, o = Math.floor(n/10) % 10;
  const ek = n % 100 === 0 && n ? "ü" : b ? ["", "i", "si", "ü", "ü", "i", "sı", "si", "i", "u"][b] : ["", "u", "si", "u", "ı", "si", "ı", "i", "i", "ı"][o];
  return `${n}'${ek}`; }
const AY_DE = ["Ocak'ta","Şubat'ta","Mart'ta","Nisan'da","Mayıs'ta","Haziran'da","Temmuz'da","Ağustos'ta","Eylül'de","Ekim'de","Kasım'da","Aralık'ta"];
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


/* ---- ayrıntı levhası (yarı / tam; yatayda sağda) ---- */
const detay = $("#detay"), detayIc = $("#detay-ic");
let dDurak = null, dY = 0;
const yanEkran = () => matchMedia("(orientation:landscape) and (max-height:520px)").matches;
const dYari = () => Math.round(innerHeight*0.56);
function dKonum(y, anim){ dY = y; detay.style.transition = anim ? "" : "none"; detay.style.transform = `translate3d(0,${y.toFixed(1)}px,0)`; }
// Takılmasız açılış (28 Aralık, Dünyam'daki düzen): içerik balon göründükten sonra boşta yazılır, levha ekranın
// altında hazır bekler; sakin: kayma bitene kadar kart yeniden yazılmaz.
const KAYMA = 420; let sakin = 0, yenileZ = 0, hazirZ = 0, hazirO = null;
function hazirla(){ hazirO = null; clearTimeout(hazirZ); if(!dDurak) hazirZ = setTimeout(hazirYaz, 160); }
function hazirYaz(){ if(!secO || secO.kismi || dDurak) return;
  if(dokunus.size || akis || performance.now() < sakin){ hazirZ = setTimeout(hazirYaz, 120); return; }
  detayYaz(); detay.inert = true; detay.classList.add("hazir"); }
function detayGoster(){ clearTimeout(hazirZ); detay.hidden = false; detay.inert = false; }
function detayGizle(){ detay.hidden = true; detay.inert = true; }
function detayYaz(){ if(!secO) return; clearTimeout(yenileZ);
  const kalan = sakin - performance.now(); if(dDurak && kalan > 0){ yenileZ = setTimeout(() => { if(dDurak) detayYaz(); }, kalan + 20); return; }
  hazirO = secO; const ust = detayIc.scrollTop; detayIc.innerHTML = secO.kara && secO.T ? karaDetay(secO) : denizDetay(secO);
  detayIc.querySelector(".d-bas").insertAdjacentHTML("afterend", `<button class="bak-buradan"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 18l6-10 4 6 2.5-3.5L21 18z"/><circle cx="17" cy="6" r="1.8"/></svg>Buradan bak<small>uydu görüntüsü, gök, fotoğraf</small></button>`); detayIc.scrollTop = ust; }
// Buradan bak (bak.js): ilk basışta yüklenir
let bakSoz = null; const betik = a => new Promise((r, j) => { const s = document.createElement("script"); s.src = a; s.onload = r; s.onerror = () => { s.remove(); j(Error(a)); }; document.head.appendChild(s); });
async function bakAc(){ const o = secO; if(!o) return; try { await (bakSoz || (bakSoz = betik("bak_hesap.js").then(() => betik("bak.js")))); }catch(e){ bakSoz = null; return; }
  gecmisIt(); window.Bak.ac({lat: o.lat, lon: o.lon, ad: o.yer && o.yer.length ? o.yer[0] : "", dizin: D.dizin.yuk, ofset: D.zemin.yuk_ofset, yerler: yerYukle}); }
detayIc.addEventListener("click", e => { if(e.target.closest(".bak-buradan")) bakAc();
  if(e.target.closest("[data-ulbasla]") && UL && secO){ const {lon, lat} = secO; ulNok = []; ulNoktaEkle(lon, lat); secimKapat(); ulSec({ulGor: "sure"}); } });
function detayDurak(d, anim = true){ dDurak = d; detay.dataset.durak = d;
  if(yanEkran()){ detay.style.transform = ""; yerOlc(); return; }
  dKonum(d === "tam" ? 0 : detay.offsetHeight - dYari(), anim); if(d !== "tam") detayIc.scrollTop = 0; yerOlc(); }
function detayAc(){ if(!secO || secO.kismi) return; for(const l of levhalar) if(!l.hidden) levhaKapat(l, false);
  const yeni = !dDurak; detayGoster(); if(yeni && !yanEkran()) dKonum(detay.offsetHeight + 40, false);
  if(!yeni || hazirO !== secO) detayYaz();
  if(yeni){ detay.getBoundingClientRect(); sakin = performance.now() + KAYMA; }
  detayDurak("yari"); cagriYerlestir(); noktayiGoster(yeni ? KAYMA : 220); gecmisIt(); }
function detayKapat(anim = true){ if(!dDurak) return; dDurak = null; delete detay.dataset.durak;
  if(yanEkran() || !anim) detayGizle(); else { dKonum(detay.offsetHeight + 40, true); sakin = performance.now() + KAYMA; setTimeout(() => { if(!dDurak) detayGizle(); }, KAYMA); }
  yerOlc(); cagriYerlestir(); hazirla(); }
$("#detay-kapat").addEventListener("click", () => detayKapat());
{ let bas = null, tasindi = false, sonY = 0, sonT = 0, hiz = 0;
  detay.addEventListener("pointerdown", e => { if(yanEkran() || e.target.closest("button, .klim-svg, summary, a")) return;
    if(dDurak === "tam" && !e.target.closest(".tutamak, .d-bas")) return;
    bas = {y: e.clientY, y0: dY}; tasindi = false; sonY = e.clientY; sonT = performance.now(); hiz = 0; });
  detay.addEventListener("pointermove", e => { if(!bas) return; const dy = e.clientY - bas.y;
    if(!tasindi && Math.abs(dy) > 6){ tasindi = true; try{ detay.setPointerCapture(e.pointerId); }catch(_){} }
    if(!tasindi) return; const t = performance.now(); hiz = (e.clientY - sonY)/Math.max(8, t - sonT); sonY = e.clientY; sonT = t;
    const y = bas.y0 + dy; dKonum(y < 0 ? y/4 : y, false); });
  const bitir = () => { if(!bas) return; bas = null; if(!tasindi) return;
    const H = detay.offsetHeight, yari = H - dYari(), hd = [[0, "tam"], [yari, "yari"], [H, "kapat"]];
    let d = hd.reduce((a, b) => Math.abs(b[0] - dY) < Math.abs(a[0] - dY) ? b : a)[1];
    if(hiz > 0.5) d = dDurak === "tam" && dY < yari ? "yari" : "kapat"; else if(hiz < -0.5) d = "tam";
    d === "kapat" ? detayKapat() : detayDurak(d); };
  detay.addEventListener("pointerup", bitir); detay.addEventListener("pointercancel", bitir);
  detay.querySelector(".tutamak").addEventListener("click", () => { if(!tasindi) detayDurak(dDurak === "tam" ? "yari" : "tam"); }); }
function noktayiGoster(sure){ if(!isaret) return; const g = gorunen(), [x, y] = ekranA(isaret[0], isaret[1]), pay = 40;
  if(x > pay && x < g.w - pay && y > g.ust + pay + cagriBoy[1] && y < g.h - pay) return;
  gec({ox: V.ox + (g.w/2 - x), oy: V.oy + ((g.ust + g.h)/2 - y)}, null, sure); }

{ const klimSec = e => { const kutu = detayIc.querySelector(".klim-svg"); if(!kutu || !klimV) return;
    const r = kutu.getBoundingClientRect(), k = r.width/KLIM.w, x = (e.clientX - r.left)/k;
    const m = Math.max(0, Math.min(11, Math.floor((x - KLIM.sol)/((KLIM.w - KLIM.sol - KLIM.sag)/12)))); if(m === klimAy) return; klimAy = m;
    kutu.innerHTML = klimagram(klimV, m); detayIc.querySelector(".klim-oku").innerHTML = klimOku(klimV, m); };
  detayIc.addEventListener("pointerdown", e => { if(!e.target.closest(".klim-svg")) return; klimTut = e.pointerId; try{ e.target.closest(".klim-svg").setPointerCapture(e.pointerId); }catch(_){} klimSec(e); });
  detayIc.addEventListener("pointermove", e => { if(klimTut === e.pointerId) klimSec(e); });
  for(const t of ["pointerup", "pointercancel"]) detayIc.addEventListener(t, e => { if(klimTut === e.pointerId) klimTut = null; }); }

/* ---- serbest alan ---- */
function yerOlc(){
  yer.ust = yanEkran() ? 40 : $("#hud").getBoundingClientRect().bottom + 4;
  let alt = $("#alt").getBoundingClientRect().top; const l = acikLevha(); if(l) alt = Math.min(alt, innerHeight - l.offsetHeight);
  yer.sag = 0; if(dDurak){ if(yanEkran()) yer.sag = detay.offsetWidth; else alt = Math.min(alt, innerHeight - (dDurak === "tam" ? detay.offsetHeight : dYari())); }
  yer.alt = alt; document.documentElement.style.setProperty("--alt-h", (innerHeight - $("#alt").getBoundingClientRect().top) + "px");
  cizIste(); }

/* ---- levhalar: katman, arama, ayarlar ---- */
const levhalar = [$("#katman-levha"), $("#ara-levha"), $("#ayar-levha")];
function levhaAc(el){ for(const l of levhalar) if(l !== el && !l.hidden) levhaKapat(l, false); if(dDurak) detayKapat(false);
  el.hidden = false; el.classList.remove("acik"); el.getBoundingClientRect(); el.classList.add("acik"); yerOlc(); gecmisIt(); }
function levhaKapat(el, anim = true){ if(el.hidden) return; el.classList.remove("acik"); el.style.transform = "";
  if(el.id === "ara-levha") $("#ara-kutu").blur();
  if(!anim){ el.hidden = true; yerOlc(); return; } setTimeout(() => { if(!el.classList.contains("acik")){ el.hidden = true; yerOlc(); } }, 200); }
const acikLevha = () => levhalar.find(l => !l.hidden && l.classList.contains("acik"));
for(const l of levhalar){ l.querySelector("[data-kapat]").addEventListener("click", () => levhaKapat(l));
  let bas = null;
  l.addEventListener("pointerdown", e => { if(!e.target.closest(".tutamak, header") || e.target.closest("button")) return;
    bas = {y: e.clientY, t: performance.now()}; try{ l.setPointerCapture(e.pointerId); }catch(_){} l.style.transition = "none"; });
  l.addEventListener("pointermove", e => { if(!bas) return; l.style.transform = `translateY(${Math.max(0, e.clientY - bas.y)}px)`; });
  const b = e => { if(!bas) return; const dy = e.clientY - bas.y, v = dy/Math.max(16, performance.now() - bas.t); bas = null;
    l.style.transition = ""; if(dy > 90 || v > 0.5) levhaKapat(l); else l.style.transform = ""; };
  l.addEventListener("pointerup", b); l.addEventListener("pointercancel", b); }
$("#ayar-ac").onclick = () => { const a = $("#ayar-levha"); a.hidden ? levhaAc(a) : levhaKapat(a); };
$("#hud-katman").onclick = () => { const a = $("#katman-levha"); if(!a.hidden) return levhaKapat(a); katmanLevhaYaz(); levhaAc(a); };

/* ---- ulaşım (29 Aralık; sahibi: "Ulaşım katmanını gerçek dünyaya da ekle") ----
   Görünüm, araçlar, kart ve dokunuşlar Dünyam'ınki (uygulama/app.js ulasim bölümü). Hesap ulasim.js'te; rota ayrı iş
   parçacığında (Worker), harita donmaz. Hücre verisi katman ilk açılınca iner. */
const UL_GOR = [["sure", "Rota"], ["gecis", "Geçilebilirlik"], ["koridor", "Doğal koridorlar"]], UL_KISA = {yaya: "Yaya", atli: "Atlı", kervan: "Kervan", su: "Tekne, gemi"};
const UL_NEDEN = {donuk: "nehir donuk", debi: "debi düşük", cag: "çağlayan", kestirme: "kestirme", ulasma: "nehre ya da kıyıya varış"};
const UL_SURE = [[252,253,191],[254,224,139],[253,174,97],[244,109,67],[215,48,39],[165,15,21],[122,4,61],[73,0,106]];
const UL_HIZ_ESIK = [5, 10, 15, 20, 30, 45, 70, 120, 200], UL_HIZ = [[103,0,13],[203,24,29],[241,105,19],[253,174,107],[254,224,144],[199,233,180],[127,205,187],[65,182,196],[29,145,192],[34,94,168]];
const UL_MAGMA = [[11,17,22],[40,11,84],[101,21,110],[159,42,99],[212,72,66],[245,125,21],[250,193,39],[252,255,164]];
const ulMagma = t => { const x = Math.min(0.9999, Math.max(0, t))*(UL_MAGMA.length - 1), a = Math.floor(x), f = x - a; return UL_MAGMA[a].map((c, j) => Math.round(c + f*(UL_MAGMA[a+1][j] - c))); };
let UL = null, ULJ = null, ulSoz = null, ulIsci = null, ulIsNo = 0, ulIsAd = null, ulNok = [], ulResim = null;
const ulAyak = new Map();        // "a|b|araç|ay" -> {adim, km, gun, neden}
const ulModu = () => S.katman === "ulasim", ulRota = () => ulModu() && !!UL && S.ulGor === "sure";
async function ulPiksel(yol){ let img; try{ img = await createImageBitmap(await (await fetch(yol)).blob(), {colorSpaceConversion: "none"}); } catch(_){ img = new Image(); img.src = yol; await img.decode(); }
  const c = document.createElement("canvas"); c.width = img.width; c.height = img.height; const g = c.getContext("2d", {willReadFrequently: true}); g.drawImage(img, 0, 0); return g.getImageData(0, 0, c.width, c.height).data; }
function ulYukle(){ return ulSoz ||= (async () => {
  await new Promise((r, h) => { const s = document.createElement("script"); s.src = "ulasim.js"; s.onload = r; s.onerror = () => h(new Error("ulasim.js")); document.head.append(s); });
  ulIsci = new Worker("ulasim.js"); let J, U;
  // hazırlık iş parçacığında; orada tuval yoksa (eski tarayıcı) ana işte
  const h = await new Promise(r => { ulIsci.onmessage = e => r(e.data); ulIsci.onerror = () => r({});
    ulIsci.postMessage({yukle: {taban: new URL("veri/", location.href).href, dh: D.dh}}); });
  if(h.U){ J = h.J; U = h.U; }
  else { const js = a => fetch(`veri/${a}.json`).then(r => { if(!r.ok) throw new Error(a); return r.json(); }); let NJ, a, b, c, rz, ak;
    [J, NJ, a, b, c, rz, ak] = await Promise.all([js("ulasim"), js("ulasim_nehir"), ...["ulasim_a", "ulasim_b", "ulasim_c", "ruzgar", "akinti"].map(x => ulPiksel(`veri/${x}.png`))]);
    U = Ulasim.hucreler({J, NJ, a, b, c, ruzgar: rz, akinti: ak, dh: D.dh}); ulIsci.postMessage({kur: U}); U = Ulasim.kur(U); }
  ulIsci.onmessage = e => { const m = e.data; if(!m.ad) return; ulAyak.set(m.ad, m.y); ulAyak.sonMs = m.ms; ulAyak.sonSay = m.say; if(m.is === ulIsNo) ulIsAd = null; ulHesapla(); ulTazele(); };
  ulIsci.onerror = e => { console.error("ulaşım hesabı:", e.message); ulIsAd = null; };
  ULJ = J; UL = U; ulTazele(); })().catch(e => { console.error(e); ulIsci?.terminate(); ulSoz = null; }); }
function ulTazele(){ if(!ulModu()) return; hudYaz(); ulKartYaz(); if(!$("#katman-levha").hidden) katmanLevhaYaz(); cizIste(); if(secO) cagriYaz(noktaOzet(secO)); }
const ulAd = (a, b) => `${a}|${b}|${S.ulArac}|${S.ulAy}`;
const ulAyaklar = () => ulNok.slice(1).map((n, k) => ulAyak.get(ulAd(ulNok[k].i, n.i)) || null);
// sıradaki eksik ayak iş parçacığına; araç, ay ya da nokta değişince süren hesap bırakılır
function ulHesapla(){ if(!ulRota()) return; const k = ulAyaklar().indexOf(null); if(k < 0){ if(ulIsAd){ ulIsAd = null; ulIsci.postMessage({birak: ++ulIsNo}); } return; }
  const a = ulNok[k].i, b = ulNok[k+1].i, ad = ulAd(a, b); if(ad === ulIsAd) return; ulIsAd = ad; ulIsci.postMessage({is: ++ulIsNo, ad, arac: S.ulArac, ay: S.ulAy, a, b}); }
const ulGun = g => g < 1.5 ? `${virgul(g*24 < 10 ? (g*24).toFixed(1) : String(Math.round(g*24)))} saat` : `${bin(g)} gün`;
function ulToplam(){ const a = ulAyaklar(); if(a.some(y => !y)) return null; return {gun: a.reduce((t, y) => t + y.gun, 0), km: a.reduce((t, y) => t + y.km, 0), ayak: a}; }
function ulNoktaEkle(lon, lat){ const i = Ulasim.hucre(UL, lon, lat); if(i < 0 || (ulNok.length && ulNok[ulNok.length-1].i === i)) return false; ulNok.push({i, lon, lat}); ulHesapla(); return true; }
// haritaya kısa dokunuş: noktaya yakınsa kaldırır, değilse yeni nokta; dönüş çift dokunuşta geri almak için
function ulDokun(x, y){ const k = ulNok.findIndex(n => { const [a, b] = ekranA(n.lon, n.lat); return Math.hypot(a - x, b - y) < 22; }); let r = null;
  if(k >= 0){ r = {sil: ulNok.splice(k, 1)[0], k}; ulHesapla(); } else if(ulNoktaEkle(...ekranDen(x, y))) r = {ekle: true};
  ulTazele(); return r; }
function ulGeriAl(u){ if(!u) return; if(u.ekle) ulNok.pop(); else ulNok.splice(u.k, 0, u.sil); ulHesapla(); ulTazele(); }
function ulNedenYaz(y){ const g = Object.entries(y.neden || {}).filter(([, v]) => v >= 5).sort((a, b) => b[1] - a[1]); if(!g.length) return "";
  return ` (karada ${bin(g.reduce((t, [, v]) => t + v, 0))} km: ${g.map(([k, v]) => `${UL_NEDEN[k]} ${bin(v)}`).join(" · ")})`; }
// kartın boyu içeriğiyle değişir: harita düğmeleri ve ölçek çubuğu üstüne göre yerleşir
let ulBoy = 0;
function ulKartYaz(){ ulKartDoldur(); const b = $("#ul-kart").offsetHeight; if(b !== ulBoy){ ulBoy = b; yerOlc(); } }
function ulKartDoldur(){ const kart = $("#ul-kart"), ac = ulModu() && S.ulGor !== "koridor"; if(kart.hidden === ac) kart.hidden = !ac; if(!ac) return;
  const h = Object.entries(UL_KISA).map(([a, t]) => `<button role="radio" data-ularac="${a}" aria-checked="${a === S.ulArac}">${t}</button>`).join(""), el = $("#ul-arac"); if(el.innerHTML !== h) el.innerHTML = h;
  const ay = AYLAR[S.ulAy], yaz = (a, b) => { $("#ul-deger").textContent = a; $("#ul-alt").textContent = b; };
  $("#ul-geri").parentNode.hidden = S.ulGor !== "sure"; $("#ul-geri").disabled = $("#ul-temizle").disabled = !ulNok.length;
  if(!UL) return yaz("Hazırlanıyor", "Dünya ızgarası iniyor");
  if(S.ulGor === "gecis") return yaz("Günlük yol", `${ay} · bir yere dokunun, km/gün yazar`);
  if(!ulNok.length) return yaz("Başlangıca dokunun", `${ay} · her dokunuş yeni nokta, noktaya yeniden dokunmak kaldırır`);
  if(ulNok.length === 1) return yaz(Ulasim.gecer(UL, ulNok[0].i, S.ulArac, S.ulAy) ? "Başlangıç" : "Başlangıç bu araçla geçilmez", `${ay} · sonraki noktaya dokunun`);
  const T = ulToplam(); if(!T) return yaz("Hesaplanıyor", `${ay} · ${ulNok.length} nokta`);
  yaz(T.gun < Infinity ? `${ulGun(T.gun)} · ${bin(Math.round(T.km/10)*10)} km` : "Ulaşılamaz",
    `${ay} · ${ulNok.length} nokta · ` + T.ayak.map((y, k) => `${k + 1}→${k + 2} ${y.gun < Infinity ? ulGun(y.gun) + ulNedenYaz(y) : "yol yok"}`).join(", ")); }
$("#ul-arac").addEventListener("click", e => { const b = e.target.closest("[data-ularac]"); if(b) ulSec({ulArac: b.dataset.ularac}); });
$("#ul-geri").addEventListener("click", () => { ulNok.pop(); ulHesapla(); ulTazele(); });
$("#ul-temizle").addEventListener("click", () => { ulNok = []; ulAyak.clear(); ulHesapla(); ulTazele(); });
function ulSec(d){ Object.assign(S, d); kaydet(); if(d.ulGor && isaret) secimKapat(); arayuz(); }
// günlük yol, km (geçilebilirlik): karada hücrenin hızı, açık suda 16 yönün ortalama yelkenli hızı; geçilmezse null
function ulGunluk(i, vk){ if(UL.sinif[i] >= 2 && !(S.ulArac === "su" && UL.bogaz[i])) return vk[i];
  if(!Ulasim.gecer(UL, i, S.ulArac, S.ulAy)) return null; const y = (i/UL.w)|0; let s = 0; for(let k = 0; k < 16; k++) s += Ulasim.denizHiz(UL, i, i, UL.sy[y*16 + k], UL.cy[y*16 + k], S.ulAy); return s/16; }
function ulResimKur(){ const imza = `${S.ulGor}|${S.ulArac}|${S.ulAy}`; if(ulResim && ulResim.imza === imza) return ulResim.c;
  const {w, h, n} = UL, c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"), im = g.createImageData(w, h), p = im.data;
  if(S.ulGor === "koridor"){ const T = Array.from({length: 256}, (_, k) => { const t = Math.pow(k/255, 0.6); return [...ulMagma(t), Math.round(255*(0.62 + 0.36*t))]; });
    for(let i = 0; i < n; i++) if(UL.sinif[i] >= 2){ const r = T[UL.kor[i]], q = 4*i; p[q] = r[0]; p[q+1] = r[1]; p[q+2] = r[2]; p[q+3] = r[3]; } }
  else { const vk = Ulasim.karaHiz(UL, S.ulArac, S.ulAy), su = S.ulArac === "su", blok = new Float32Array(Math.ceil(w/4)*Math.ceil(h/4)), bw = Math.ceil(w/4);   // rüzgâr ve akıntı 0,5°: blok başına bir hesap
    for(let i = 0; i < n; i++){ const y = (i/w)|0, x = i - y*w, kara = UL.sinif[i] >= 2; let v;
      if(kara) v = vk[i]; else { if(!su || !((UL.bit2[i] >> S.ulAy) & 1)) continue; const b = (y >> 2)*bw + (x >> 2); v = blok[b] || (blok[b] = ulGunluk(i, vk)); }
      let k = 0; while(k < UL_HIZ_ESIK.length && v >= UL_HIZ_ESIK[k]) k++; const r = UL_HIZ[k], q = 4*i; p[q] = r[0]; p[q+1] = r[1]; p[q+2] = r[2]; p[q+3] = kara ? 215 : 150; } }
  g.putImageData(im, 0, 0); ulResim = {imza, c}; return c; }
// zemin tuvaline: geçilebilirlik ve koridor alanı
function ulZeminCiz(g, yumusak){ if(!UL || S.ulGor === "sure") return; const c = ulResimKur(), [a, b] = ekranA(UL.B[0], UL.B[3]);
  g.save(); g.imageSmoothingEnabled = yumusak && S.ulGor === "koridor"; g.drawImage(c, a*dpr, b*dpr, (UL.B[2]-UL.B[0])*V.k*dpr, (UL.B[3]-UL.B[1])*V.k*dpr); g.restore(); }
// ayın kapalı nehir kesimleri: kol boyunca ardışık kapalı kenarlar birleşik [kol, u0, u1]
function ulKapali(ay){ const ne = UL.ne; if(ne.kapali[ay]) return ne.kapali[ay]; const t = Ulasim.nehirSure(UL, ay).asagi, r = []; let s = null;
  ne.sira ||= Int32Array.from({length: ne.a.length}, (_, k) => k).sort((a, b) => ne.kol[a] - ne.kol[b] || ne.u0[a] - ne.u0[b]);
  for(const e of ne.sira){ if(t[e] < Infinity){ s = null; continue; } if(s && s[0] === ne.kol[e] && ne.u0[e] - s[2] < 0.02) s[2] = ne.u1[e]; else r.push(s = [ne.kol[e], ne.u0[e], ne.u1[e]]); }
  return ne.kapali[ay] = r; }
const ulKolAt = (n, u) => { const a = Math.max(0, Math.min(Math.floor(u), n.X.length - 2)), t = u - a; return [n.X[a] + t*(n.X[a+1] - n.X[a]), n.Y[a] + t*(n.Y[a+1] - n.Y[a])]; };
function ulKolParca(n, u0, u1){ const r = [ulKolAt(n, u0)]; for(let a = Math.floor(u0) + 1; a < u1; a++) r.push([n.X[a], n.Y[a]]); r.push(ulKolAt(n, u1)); return r; }
// yolun çizgisi: nehir adımı kolun kendi eğrisiyle; [lon, lat, tür]. Ayak başına bir kez
function ulCizgi(y){ if(y.cizgi || !NEH) return y.cizgi || y.adim; const r = [];
  for(const [lo, la, t, kod] of y.adim){ if(kod < 0){ r.push([lo, la, t]); continue; }
    const e = kod >> 1, eg = ulKolParca(NEH[UL.ne.kol[e]], UL.ne.u0[e], UL.ne.u1[e]); if(kod & 1) eg.reverse(); for(const q of eg) r.push([q[0], q[1], 1]); }
  return y.cizgi = r; }
function ulCiz(g, gor, enK){ if(!UL) return; g.save(); g.lineJoin = "round";
  if(S.ulArac === "su" && S.ulGor !== "koridor" && NEH){ g.lineCap = "butt"; g.beginPath(); const esik = 1.5*dpr;
    for(const [kol, u0, u1] of ulKapali(S.ulAy)){ const n = NEH[kol]; if(n.k > Math.max(1, enK - 1) || !gor(n.kutu)) continue; let sx = 1e9, sy = 1e9; const m = Math.ceil(u1);
      for(let a = Math.floor(u0); a <= m; a++){ const [lo, la] = ulKolAt(n, a <= u0 ? u0 : a >= u1 ? u1 : a), [ex, ey] = ekranA(lo, la), x = ex*dpr, y = ey*dpr;
        if(sx === 1e9) g.moveTo(x, y); else if(a < m && Math.abs(x - sx) + Math.abs(y - sy) < esik) continue; else g.lineTo(x, y); sx = x; sy = y; } }
    const kal = Math.min(1, 0.4 + V.k/30);
    g.strokeStyle = "rgba(78,72,62,.8)"; g.lineWidth = 3*dpr*kal; g.stroke(); g.strokeStyle = "rgba(205,210,214,.85)"; g.lineWidth = 1.3*dpr*kal; g.setLineDash([2*dpr, 4*dpr]); g.stroke(); g.setLineDash([]); }
  if(S.ulGor === "sure" && ulNok.length){ g.lineCap = "round"; const ay = ulAyaklar(), yol = ay.filter(y => y && y.adim.length > 1).map(ulCizgi);
    const cz = (renk, gen, tur) => { g.strokeStyle = renk; g.lineWidth = gen*dpr; g.beginPath();
      for(const p of yol){ let ac = false; for(let k = 1; k < p.length; k++){ if(tur !== undefined && p[k][2] !== tur){ ac = false; continue; }
          let x0 = p[k-1][0], x1 = p[k][0]; const kes = Math.abs(x1 - x0) > 180;      // 180° boylamı: çizgi haritanın iki kenarında sürer
          if(!ac || kes){ const [a, b] = ekranA(x0, p[k-1][1]); g.moveTo(a*dpr, b*dpr); ac = true; }
          if(kes){ const yo = Math.sign(x0), [a, b] = ekranA(180*yo, p[k][1]), [c] = ekranA(-180*yo, 0); g.lineTo(a*dpr, b*dpr); g.moveTo(c*dpr, b*dpr); }
          const [a, b] = ekranA(x1, p[k][1]); g.lineTo(a*dpr, b*dpr); } } g.stroke(); };
    if(yol.length){ cz("rgba(11,17,22,.8)", 5.5); cz("#f6f1e7", 2.8, 0); cz("#5ad1ff", 2.8, 2); cz("#3f8cff", 2.8, 1); }
  }
  g.restore(); }
// noktalar ve üstlerindeki toplam süre, şehir adlarından sonra; süre yazısının yeri adlara kapatılır
function ulSureler(){ const ay = ulAyaklar(); let top = 0; return ulNok.map((n, k) => { if(!k || top === null) return ""; const y = ay[k-1]; if(!y){ top = null; return ""; } top += y.gun; return top < Infinity ? ulGun(top) : "yol yok"; }); }
function ulKutu(){ if(!ulRota()) return []; return ulSureler().flatMap((t, k) => { if(!t) return []; const [x, y] = ekranA(ulNok[k].lon, ulNok[k].lat), w = t.length*3.4 + 4; return [[x - w, y - 28, x + w, y - 9]]; }); }
function ulNokCiz(g){ const su = ulSureler(); g.save(); g.textBaseline = "middle"; g.textAlign = "center";
  ulNok.forEach((n, k) => { const [ex, ey] = ekranA(n.lon, n.lat), x = ex*dpr, y = ey*dpr, son = k === ulNok.length - 1;
    g.fillStyle = son ? "#f6f1e7" : "#d9d2c3"; g.strokeStyle = "rgba(11,17,22,.85)"; g.lineWidth = 2*dpr; g.beginPath(); g.arc(x, y, (son ? 7.5 : 6.5)*dpr, 0, 2*Math.PI); g.fill(); g.stroke();
    g.font = `600 ${9*dpr}px system-ui, sans-serif`; g.fillStyle = "#1b1f24"; g.fillText(String(k + 1), x, y + 0.5*dpr);
    if(su[k]) yaziCiz(g, su[k], x, y - 18*dpr, 12, "#f6f1e7", 650); });
  g.restore(); }
function ulOzet(o){ const ar = UL_KISA[S.ulArac], ay = AYLAR[S.ulAy]; if(!UL) return {renk: "#555", bas: "Ulaşım hazırlanıyor", alt: `${ar} · ${ay}`};
  const i = Ulasim.hucre(UL, o.lon, o.lat); if(i < 0) return {renk: "#1d3544", bas: "Izgara dışı", alt: "Ulaşım 60°G ile 84°K arasında"};
  const ad = ULJ.kurallar.sinif_ad[UL.sinif[i]].replace(/ \(.*\)/, "");
  if(S.ulGor === "koridor") return {renk: `rgb(${ulMagma(Math.max(0.35, Math.pow(UL.kor[i]/255, 0.6))).join(",")})`, bas: UL.kor[i] ? `Koridor yoğunluğu ${Math.round(UL.kor[i]/2.55)}/100` : "Koridor yok", alt: "yaya, yıl boyu · " + ad};
  if(S.ulGor === "gecis"){ const v = ulGunluk(i, Ulasim.karaHiz(UL, S.ulArac, S.ulAy)); return {renk: UL.sinif[i] < 2 ? "#1d3544" : "#888", bas: v === null ? (S.ulArac === "su" ? `${ad}, buzla kapalı` : ad) : `${bin(v)} km/gün`, alt: `${ar} · ${ay} · ${ad}`}; }
  return {renk: "#f6f1e7", bas: "Rota için dokunun", alt: `${ar} · ${ay}`}; }
function ulSatirlari(o){ if(!ulModu() || !UL) return ""; const i = Ulasim.hucre(UL, o.lon, o.lat); if(i < 0) return "";
  const s = UL.sinif[i], K = ULJ.kurallar, ay = S.ulAy, dug = `<p><button type="button" class="dugme" data-ulbasla="1">Buradan başla</button></p>`;
  if(s < 2) return kalem("Ulaşım", s ? "Göl" : "Deniz", `<p>${(UL.bit2[i] >> ay) & 1 ? `${AYLAR[ay]} ayında açık su: yelkenli rüzgâr ve akıntıyla.` : `${AYLAR[ay]} ayında buzla kapalı.`}</p>${dug}`);
  const hz = ["yaya", "atli", "kervan"].map(a => `${UL_KISA[a].toLocaleLowerCase("tr-TR")} ${bin(Ulasim.karaHiz(UL, a, ay)[i])}`).join(", "); let nh = "";
  const e = UL.rn[i] < 0 ? -1 : UL.nTem[UL.rn[i]];
  if(e >= 0){ const T = Ulasim.nehirSure(UL, ay), nd = Ulasim.nehirNeden(UL, e, ay), km = UL.ne.km[e]; nh = `<p class="soluk">Nehir: akış ~${virgul(T.akis[e].toFixed(1))} m/s, debi ~${bin(Ulasim.ayDebi(UL, e, ay))} m³/s. `
    + (nd ? `Bu ay tekneye kapalı (${{debi: "debi düşük", cag: "akış çok hızlı (çağlayan)", donuk: "donuk"}[nd]}).</p>` : `Tekne akıntı yönünde ${bin(km/T.asagi[e])}, karşı yönde ${bin(km/T.yukari[e])} km/gün.</p>`); }
  return kalem("Ulaşım", K.sinif_ad[s], `<p>${AYLAR[ay]} ayında günlük yol (km): ${hz}.</p>${nh}<p class="soluk">Eğim çarpanı ${virgul((UL.egim[i]/255).toFixed(2))}${(UL.bit[i] >> (12 + ay)) & 1 ? ", karlı ay" : ""}${(UL.bit[i] >> ay) & 1 ? ", yağışlı ay (çamur)" : ""}${UL.bogaz[i] ? "; dar boğaz, yürüyen kayıkla geçer" : ""}.</p>${dug}`); }
function ulLejant(){ const sat = (r, a) => `<span class="lj-s"><i style="background:${r}"></i>${a}</span>`, g = S.ulGor; let ic = "", not = "Ulaşım verisi iniyor.";
  const sec = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Ulaşım görünümü">` + UL_GOR.map(([k, t]) => `<button role="radio" data-ulgor="${k}" aria-checked="${k === g}">${t}</button>`).join("") + `</div></div>`;
  if(ULJ){ const K = ULJ.kurallar, su = S.ulArac === "su";
    if(g === "sure"){ ic = sat("#f6f1e7", "Yol: kara") + (su ? sat("#3f8cff", "Yol: nehir") + sat("#5ad1ff", "Yol: deniz, göl") + sat("repeating-linear-gradient(90deg,#cdd2d6 0 2px,#4e483e 2px 6px)", "Nehir bu ay kapalı") : "");
      not = `Her dokunuş yeni nokta; yol noktadan noktaya ayrı hesaplanır, noktaya yeniden dokunmak onu kaldırır. Günde ${K.kara.yaya.saat} saat yol (kara), yelkenli gece gündüz. Yol, köprü, liman ve kanal yok; örtü insan etkisinden önceki doğal örtü, nehirler barajsız. `
        + (su ? `Karada tekne ve yük taşınır: yayanın üçte biri. Tekneye ya da gemiye binmek ${K.binis} gün. Tekne nehrin kendi kolunu izler; akışı ${K.nehir_v_ust} m/s'yi aşan kesim ve debisi ${K.nehir_q} m³/s altındaki ay kapalı.` : "Dar boğazlar (İstanbul, Çanakkale) kayıkla geçilir sayılır."); }
    else if(g === "gecis"){ const e = UL_HIZ_ESIK; ic = UL_HIZ.map((c, k) => sat(`rgb(${c.join(",")})`, k === 0 ? `${e[0]} km/gün altı` : k === UL_HIZ.length - 1 ? `${e[k-1]}+ km/gün` : `${e[k-1]}-${e[k]}`)).join("");
      not = `Yolsuz arazide günlük yol: araç hızı × örtü × eğim × yağışlı ve karlı ay. ${su ? "Denizde 16 yönün ortalama yelkenli hızı. " : ""}Örtü payları (kara, Antarktika dışı): ` + Object.entries(ULJ.sinif_pay).map(([k, v]) => `${K.sinif_ad[K.sinif.indexOf(k)].replace(/ \(.*\)/, "").toLocaleLowerCase("tr-TR")} %${virgul(String(Math.round(v*1000)/10))}`).join(", ") + "."; }
    else { ic = sat("#fff7c8", "Yoğun koridor") + sat("#ffa046", "Seyrek"); const k = ULJ.koridor;
      not = `Karada ${bin(k.kaynak)} rastgele nokta, ${bin(k.km)} km'den yakın her çift (${bin(k.cift)} çift) için en hızlı yoldan en çok %${Math.round(k.pay*100)} uzun süren yollar; arasında ${k.su_km} km'den geniş su olan çift sayılmaz. Yaya, Ocak, Nisan, Temmuz, Ekim ortalaması. Gerçek yolların yeri değil, yolların toplanmaya yatkın olduğu yerler.`; } }
  return sec + `<div class="bk-not">${ic}</div><p class="not">${not}</p>`; }

/* ---- katmanlar: kadran, başlık, ay cetveli ---- */
const KAT = [
  {k:"kop", t:"Köppen", ad:"İklim sınıfları", not:"Köppen-Geiger sınıflaması (Beck vd. 2023, 1991-2020); paylar kara alanına göre."},
  {k:"sicaklik", t:"Sıcaklık", ad:"Sıcaklık", not:"Aylık ya da yıllık ortalama (WorldClim 2.1, 1970-2000)."},
  {k:"yagis", t:"Yağış", ad:"Yağış", not:"Aylık ya da yıllık toplam (WorldClim 2.1, 1970-2000)."},
  {k:"kar", t:"Kar", ad:"Kar örtüsü", not:"Ölçüm değil; aylık sıcaklık ve yağıştan Dünyam'ın kar modeliyle hesaplandı."},
  {k:"dolasim", t:"Rüzgâr", ad:"Rüzgâr ve akıntılar", not:"Rüzgâr: NCEP. Akıntı: GDP şamandıraları. Deniz sıcaklığı ve buz: OISST."},
  {k:"yukseklik", t:"Yükseklik", ad:"Yükseklik", not:"ETOPO 2022: karada yükseklik, denizde derinlik (karada ~1,2 km çözünürlük)."},
  {k:"levha", t:"Levhalar", ad:"Levhalar", not:"Tektonik levhalar, sınır türleri ve Holosen volkanları: Bird 2003 (PB2002, 52 levha) ve Smithsonian GVP. Dünyam'daki Levhalar katmanıyla karşılaştırmak için."},
  {k:"gorunum", t:"Görünüm", ad:"Görünüm", not:"Yer şekli, kaya, yüzey çökeli, örtü yapısı, iklim ve suyun bileşimi: Dünyam'ın ~70 görünüm türü ve kuralları gerçek Dünya'nın verisiyle. Dünyam'daki Görünüm katmanıyla karşılaştırmak için."},
  {k:"kaya", t:"Kaya", ad:"Kaya", not:"Yüzeydeki ana kaya: GLiM küresel kaya haritası (Hartmann ve Moosdorf 2012), birinci düzey 14 sınıf; Yüzey seçeneğinde gevşek örtünün türü (GUM, Börker vd. 2018). Dünyam'daki Kaya katmanıyla karşılaştırmak için."},
  {k:"toprak", t:"Toprak", ad:"Toprak", not:"Toprak türleri: gözlem (SoilGrids 2.0, Dünyam'ın 21 türüne çevrildi) ya da Dünyam'ın toprak modeli WorldClim iklimiyle. Dünyam'daki Toprak katmanıyla karşılaştırmak için."},
  {k:"tarim", t:"Tarım", ad:"Tarım", not:"22 ekinin 16-17. yüzyıl tarımıyla uygunluğu (Dünyam'daki ekin modeli): en uygun ekin ya da verimlilik puanı. Doğal elverişlilik; bugünkü arazi kullanımı değil."},
  {k:"tarimg", t:"Tarım alanı", ad:"Tarım alanı", not:"Gözlem, model değil: 2019'da uydu görüntülerinden haritalanan tarım alanı payı (Potapov vd. 2021, 3 km). Tarım katmanının doğal elverişliliğiyle karşılaştırmak için."},
  {k:"gaez", t:"GAEZ", ad:"GAEZ uygunluk", not:"FAO ve IIASA'nın GAEZ v4 modeli: 15 ana ekinden en uygunun uygunluk indeksi (0-100), 1981-2010 iklimi, yüksek girdi. Tarım katmanıyla karşılaştırmak için."},
  {k:"bitki", t:"Bitki", ad:"Bitki örtüsü", not:"Potansiyel doğal bitki örtüsü: gözlem (Ramankutty ve Foley 1999, Dünyam'ın biyomlarına çevrildi) ya da Dünyam'ın bitki modeli (BIOME1 kuralları) WorldClim iklimiyle; Örtü yapısı seçeneğinde Dünyam'daki gibi yedi yapı sınıfı. Karşılaştırmak için."},
  {k:"hayvan", t:"Hayvanlar", ad:"Hayvanlar", not:"Hayvan toplulukları (gözlem: RESOLVE Ekobölgeleri 2017) ve tür zenginliği (gözlem: Jenkins vd. 2013, memeli, kuş, kurbağa); model: Dünyam'ın hayvan kuralları WorldClim ve ETOPO ile."},
  {k:"ulasim", t:"Ulaşım", ad:"Ulaşım", not:"Yolsuz arazide yaya, atlı, yük kervanı, nehir teknesi ve yelkenliyle yolculuk süresi, aya göre: koyduğunuz noktalar arasında en hızlı rota, geçilebilirlik ve doğal koridorlar. Dünyam'daki Ulaşım katmanının kuralları gerçek Dünya'nın verisiyle; ızgara 1/8° (~14 km)."}];
const aylik = k => ["sicaklik","yagis","kar","dolasim"].includes(k) || (k === "ulasim" && S.ulGor !== "koridor");
const kadran = $("#kadran");
const KSERIT = {kop: `linear-gradient(90deg,${Object.values(GRUP_RENK).join(",")})`, sicaklik: `linear-gradient(90deg,${RAMPA.sicaklik.join(",")})`,
  yagis: `linear-gradient(90deg,${RAMPA.yagis.join(",")})`, kar: `linear-gradient(90deg,${RAMPA.kar.join(",")})`, dolasim: `linear-gradient(90deg,${RAMPA.sicaklik.join(",")})`,
  yukseklik: `linear-gradient(90deg,${ARAZI_DURAK.map(d => d[1]).join(",")})`,
  tarim: "linear-gradient(90deg,rgb(68,1,84),rgb(59,82,139),rgb(33,145,140),rgb(94,201,98),rgb(253,231,37))",
  gaez: "linear-gradient(90deg,rgb(68,1,84),rgb(59,82,139),rgb(33,145,140),rgb(94,201,98),rgb(253,231,37))",
  tarimg: "linear-gradient(90deg,rgb(52,58,62) 0%,rgb(240,232,190) 6%,rgb(226,196,120) 20%,rgb(204,150,64) 45%,rgb(160,96,32) 75%,rgb(96,48,14))",
  gorunum: "linear-gradient(90deg,rgb(40,125,70),rgb(100,150,60),rgb(210,196,120),rgb(225,195,145),rgb(150,168,165),rgb(236,242,248))",
  levha: `linear-gradient(90deg,${LV_PAL.slice(0, 6).map(c => `rgb(${c.join(",")})`).join(",")})`,
  toprak: "linear-gradient(90deg,rgb(206,171,67),rgb(215,150,150),rgb(204,138,82),rgb(227,209,181),rgb(196,144,63),rgb(209,209,209))",
  kaya: "linear-gradient(90deg,rgb(215,195,130),rgb(180,170,120),rgb(190,100,140),rgb(200,214,222),rgb(90,200,220),rgb(224,80,80),rgb(110,80,120))",
  ulasim: `linear-gradient(90deg,${UL_SURE.map(c => `rgb(${c.join(",")})`).join(",")})`,
  bitki: "linear-gradient(90deg,rgb(22,92,48),rgb(176,170,62),rgb(120,170,70),rgb(40,84,78),rgb(208,200,138),rgb(232,206,146))",
  hayvan: "linear-gradient(90deg,rgb(30,110,70),rgb(196,170,80),rgb(92,150,90),rgb(52,96,92),rgb(214,196,120),rgb(222,190,140))"};
kadran.innerHTML = KAT.map((c, i) => (c.k === "yukseklik" || c.k === "ulasim" ? `<span class="ayrac" aria-hidden="true"></span>` : "")
  + `<button role="tab" data-i="${i}" aria-selected="false" style="--serit:${KSERIT[c.k]}">${c.t}</button>`).join("");
const kDugme = [...kadran.querySelectorAll("button")];
let otoHedef = null, otoSon = 0;
function kadranOrtala(anim){ const b = kDugme.find(x => x.getAttribute("aria-selected") === "true"); if(!b) return;
  if(anim){ otoHedef = b; otoSon = performance.now() + 900; }
  kadran.scrollTo({left: b.offsetLeft + b.offsetWidth/2 - kadran.clientWidth/2, behavior: anim ? "smooth" : "instant"}); }
function katmanSec(k, gecis = 0){ if(k === S.katman) return; if(gecis) fotoAl(gecis); S.katman = k; S.g = ["yukseklik", "levha", "gorunum", "kaya", "toprak", "tarim", "tarimg", "gaez", "bitki", "hayvan", "ulasim"].includes(k) ? "yeryuzu" : "iklim"; arayuz(); }
kadran.addEventListener("click", e => { const b = e.target.closest("button[data-i]"); if(!b) return; katmanSec(KAT[+b.dataset.i].k, 260); kadranOrtala(true); });
{ let zz = 0, kr = 0;
  const ortadaki = () => { const m = kadran.scrollLeft + kadran.clientWidth/2;
    return kDugme.reduce((a, b) => Math.abs(b.offsetLeft + b.offsetWidth/2 - m) < Math.abs(a.offsetLeft + a.offsetWidth/2 - m) ? b : a); };
  // Kaydırmadan katman seçimi YALNIZ kullanıcının kendi kaydırmasında (dokunma, tekerlek): tıklama ve uygulamanın ortalaması
  // seçimi değiştirmez (12 Aralık; önce süre dolunca ortadaki seçiliyordu, yavaş cihazda ve yüklü testte tıklanan katmanın
  // komşusu kalıyordu: Tarım yerine Toprak, Levhalar yerine Kaya)
  let elle = false;
  const dur = () => { if(!elle) return; otoHedef = null; katmanSec(KAT[+ortadaki().dataset.i].k, 260); };
  kadran.addEventListener("scroll", () => { if(!kr) kr = requestAnimationFrame(() => { kr = 0; const b = ortadaki(); for(const x of kDugme) x.classList.toggle("orta", x === b); });
    if(elle){ clearTimeout(zz); zz = setTimeout(dur, 110); } }, {passive: true});
  if("onscrollend" in window) kadran.addEventListener("scrollend", () => { if(elle){ clearTimeout(zz); dur(); } });
  for(const t of ["pointerdown", "touchstart", "wheel"]) kadran.addEventListener(t, () => { otoHedef = null; elle = true; }, {passive: true});
  // dokunup bırakmak (tıklama) kaydırma değildir: tıklama kendi katmanını seçer
  kadran.addEventListener("click", () => { elle = false; clearTimeout(zz); }, true); }
// ay cetveli ve oynat
const cetvel = $("#cetvel"), oynat = $("#oynat");
cetvel.innerHTML = `<i class="imlec"></i><button data-d="-1">Yıl</button>` + AY_HARF.map((h, m) => `<button data-d="${m}" aria-label="${AYLAR[m]}">${h}</button>`).join("");
const cDugme = [...cetvel.querySelectorAll("button")], imlec = cetvel.querySelector(".imlec");
function ayDegis(m, gecis = 0){ if(ulModu()){ if(m >= 0 && m !== S.ulAy) ulSec({ulAy: m}); return; } if(m === S.ay) return; if(gecis) fotoAl(gecis); S.ay = m; arayuz(); }
let cetTut = null;
const cetSec = e => { const r = cetvel.getBoundingClientRect(), b = document.elementFromPoint(e.clientX, Math.min(Math.max(e.clientY, r.top + 4), r.bottom - 4));
  if(b && b.parentNode === cetvel && b.dataset.d) ayDegis(+b.dataset.d, e.type === "pointerdown" ? 160 : 0); };
cetvel.addEventListener("pointerdown", e => { oynatDur(); cetTut = e.pointerId; try{ cetvel.setPointerCapture(e.pointerId); }catch(_){} cetSec(e); });
cetvel.addEventListener("pointermove", e => { if(cetTut === e.pointerId) cetSec(e); });
for(const t of ["pointerup", "pointercancel"]) cetvel.addEventListener(t, () => { cetTut = null; });
let oynatZ = null;
function oynatDur(){ clearInterval(oynatZ); oynatZ = null; oynat.setAttribute("aria-pressed", "false"); }
oynat.onclick = () => { if(oynatZ) return oynatDur(); oynat.setAttribute("aria-pressed", "true");
  const ileri = () => { if(!aylik(S.katman)) return oynatDur(); if(ulModu()){ if(S.ulGor !== "sure" || ulToplam()) ayDegis((S.ulAy + 1) % 12); return; } ayDegis(S.ay < 0 ? 0 : (S.ay + 1) % 12, 700); };
  ileri(); oynatZ = setInterval(ileri, 1200); };
// geçiş: eski görüntü üstte kalıp söner (Canvas2D tuvali her an okunur)
const gecisCv = $("#gecis"), gecisC = gecisCv.getContext("2d"); let gecisZ = 0;
function fotoAl(sure){ if(azHareket.matches) return;
  if(gecisCv.width !== zc.width || gecisCv.height !== zc.height){ gecisCv.width = zc.width; gecisCv.height = zc.height; }
  gecisC.clearRect(0, 0, gecisCv.width, gecisCv.height); gecisC.drawImage(zc, 0, 0); gecisC.drawImage(cc, 0, 0);
  gecisCv.style.transition = "none"; gecisCv.style.opacity = "1"; gecisCv.hidden = false;
  requestAnimationFrame(() => requestAnimationFrame(() => { gecisCv.style.transition = `opacity ${sure}ms cubic-bezier(.4,0,.2,1)`; gecisCv.style.opacity = "0"; }));
  clearTimeout(gecisZ); gecisZ = setTimeout(() => { gecisCv.hidden = true; }, sure + 80); }

/* ---- lejant (katman levhasında) ve başlık ---- */
function olcekHtml(dur, etiket, birim){ return `<div class="olcek"><div class="serit" style="background:linear-gradient(to right,${dur.join(",")})"></div>`
  + `<div class="etiketler">${etiket.map(([t, s]) => `<span style="left:${t*100}%">${s}</span>`).join("")}</div>${birim ? `<p class="not">${birim[0].toLocaleUpperCase("tr-TR") + birim.slice(1)}</p>` : ""}</div>`; }
function aciklamaYaz(){ const el = $("#aciklama"), k = S.katman, yil = S.ay < 0;
  if(k === "kop"){ const pay = D.kop.pay, g = {A:0,B:0,C:0,D:0,E:0}; for(const [a, v] of Object.entries(pay)) g[a[0]] += v;
    el.innerHTML = (S.izole ? `<div class="izole"><span>Yalnız <b>${S.izole}</b>: ${KNAME[S.izole]} (%${virgul(pay[S.izole].toFixed(1))})</span><button id="izole-kapat">Hepsi</button></div>` : "")
      + `<div class="gruplar"><span class="cubuk">${Object.entries(g).map(([a, v]) => `<i style="width:${v}%;background:${GRUP_RENK[a]}"></i>`).join("")}</span></div>`
      + `<div class="gruplar-etiket">${Object.entries(g).map(([a, v]) => `<span>${GRUP[a]} <b>%${Math.round(v)}</b></span>`).join("")}</div>`
      + `<p class="not">Bir sınıfa dokununca haritada yalnız o kalır.</p>`;
    const ik = $("#izole-kapat"); if(ik) ik.onclick = () => { S.izole = null; arayuz(); sinifListesi(); }; }
  else if(k === "sicaklik") el.innerHTML = yil ? olcekHtml(RAMPA.sicaklik, [[0,"−20°"],[.4,"0°"],[.8,"20°"],[1,"30°"]], "yıllık ortalama")
    : olcekHtml(RAMPA.sicaklik, [[0,"−30°"],[.25,"−15°"],[.5,"0°"],[.75,"15°"],[1,"30°"]], AYLAR[S.ay] + " ortalaması");
  else if(k === "yagis") el.innerHTML = yil ? olcekHtml(RAMPA.yagis, [[0,"0"],[Math.sqrt(250/3000),"250"],[Math.sqrt(1000/3000),"1000"],[1,"3000 mm"]], "yıllık toplam")
    : olcekHtml(RAMPA.yagis, [[0,"0"],[Math.sqrt(25/300),"25"],[Math.sqrt(100/300),"100"],[1,"300 mm"]], AYLAR[S.ay] + " toplamı");
  else if(k === "kar") el.innerHTML = yil ? olcekHtml(["#343a3e", ...RAMPA.kar], [[0,"karsız"],[.5,"6 ay"],[1,"12 ay"]], "kar örtülü ay sayısı")
    : `<div class="dol-not"><span><i style="background:#e8eef3;height:8px"></i>${AYLAR[S.ay]} ortasında kar örtüsü</span><span><i style="background:#343a3e;height:8px"></i>örtü yok</span></div>`;
  else if(k === "dolasim") el.innerHTML = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup"><button role="radio" data-akim="ruzgar" aria-checked="${S.akim === "ruzgar"}">Rüzgâr</button><button role="radio" data-akim="akinti" aria-checked="${S.akim === "akinti"}">Akıntı</button></div></div>`
    + olcekHtml(RAMPA.sicaklik, [[0,"−2°"],[.5,"15°"],[1,"32°"]], "Deniz yüzeyi sıcaklığı; beyaz alanlar deniz buzu." + (yil ? " Zemin yıllık ortalama, parçacıklar içinde bulunulan ayın rüzgârı." : ""));
  else if(k === "yukseklik") el.innerHTML = olcekHtml(ARAZI_DURAK.map(d => d[1]), [[0,"0"],[.25,"500"],[.5,"1500"],[.75,"3500"],[1,"6000 m"]], "")
    + olcekHtml(["#224d52","#0f252f","#070f16"], [[0,"0"],[.5,"~400"],[1,"6000 m"]], "deniz derinliği");
  else if(k === "tarim"){ const T = D.te, yag = S.tarimSu === "yagmur", pk = yag ? "pay_yagmur" : "pay", es = Object.values(T.siniflar).filter(c => c.alt != null);
    const secim = (ad, d) => `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="${ad}">` + d.join("") + `</div></div>`;
    el.innerHTML = secim("Harita", [["ekin", "En uygun ekin"], ["puan", "Verimlilik"]].map(([a, t]) => `<button role="radio" data-tarimmod="${a}" aria-checked="${trEkin() ? a === "ekin" : a === "puan"}">${t}</button>`))
      + secim("Su", [["sulamali", "Nehirle sulamalı"], ["yagmur", "Yalnız yağmur"]].map(([a, t]) => `<button role="radio" data-tarimsu="${a}" aria-checked="${yag ? a === "yagmur" : a === "sulamali"}">${t}</button>`))
      + (trEkin() ? `<div class="bk-not" style="grid-template-columns:repeat(3,minmax(0,1fr))!important">`
        + T.ekinler.filter(e => e[pk] >= 0.003).sort((a, b) => b[pk] - a[pk]).concat([{...T.ekilmez, [pk]: T.siniflar["1"][pk]}])
          .map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.ad} <b>%${Math.round(e[pk]*100)}</b></span>`).join("") + `</div>`
        : olcekHtml(T.rampa.map(([v, c]) => `rgb(${c.join(",")}) ${v}%`), es.map(c => [c.alt/100, c.alt]).concat([[1, "100 puan"]]), "")
          + `<div class="tr-pay">` + es.filter(c => c[pk] >= 0.005).map(c => `<span>${c.ad} <b>%${Math.round(c[pk]*100)}</b></span>`).join("") + `</div>`)
      + `<p class="not">Paylar bütün kara alanına göre; Antarktika ve Grönland'ın buzu da kara sayılır (%${Math.round(T.siniflar["7"][pk]*100)}). Ekilmez: hiçbir ekin 10 puana ulaşmıyor.</p>`; }
  if(k === "gaez"){ const yag = S.tarimSu === "yagmur";
    el.innerHTML = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Su">`
      + [["sulamali", "Sulamalı"], ["yagmur", "Yağmurla"]].map(([a, t]) => `<button role="radio" data-tarimsu="${a}" aria-checked="${yag ? a === "yagmur" : a === "sulamali"}">${t}</button>`).join("") + `</div></div>`
      + olcekHtml(D.tarim.rampa.map(([v, c]) => `rgb(${c.join(",")}) ${v}%`), [[0, "0"], [.25, "25"], [.5, "50"], [.75, "75"], [1, "100 uygunluk"]], "")
      + `<p class="not">Her hücrede 15 ana ekinin en yüksek uygunluk indeksi (buğday, arpa, mısır, pirinç, sorgum, inci darı, soya, patates, manyok, şeker kamışı, şeker pancarı, pamuk, ayçiçeği, yerfıstığı, kolza). Sulamalıda GAEZ her yeri sulanabilir sayar; bizim Tarım katmanı yalnız nehir ve göl kıyısını.</p>`
      + `<p class="not">Ortalama (kara, alan ağırlıklı): ${yag ? "yağmurla" : "sulamalı"} ${virgul(String(yag ? D.gaez.ortalama : D.gaez.ortalama_sulamali))}.</p>`; }
  if(k === "tarimg") el.innerHTML = olcekHtml(D.tg.durak.map(([v, c]) => `rgb(${c.join(",")}) ${v}%`), [[0, "0"], [.1, "10"], [.3, "30"], [.6, "60"], [1, "100 %"]], "Pikselin tarım alanı payı, 2019. Gri: tarım alanı yok; kapsam 70°K ile 60°G arası.")
    + `<p class="not">Haritadaki ortalama (kapsamdaki kara, alan ağırlıklı) %${virgul(String(D.tg.ortalama))}.</p>`;
  if((k === "bitki" || k === "hayvan") && YS()) el.innerHTML = yasamLejant();
  if(k === "kaya" && KY()) el.innerHTML = kayaLejant();
  if(k === "toprak" && TP()) el.innerHTML = toprakLejant();
  if(k === "ulasim"){ el.innerHTML = ulLejant(); el.querySelectorAll("[data-ulgor]").forEach(b => b.onclick = () => ulSec({ulGor: b.dataset.ulgor})); }
  if(k === "levha") el.innerHTML = levhaLejant();
  if(k === "gorunum" && GO()) el.innerHTML = gorunumLejant();
  el.querySelectorAll("[data-yasamkay], [data-hayvanmod], [data-bitkimod], [data-kayamod]").forEach(b => b.onclick = () => { if(b.dataset.yasamkay) S.yasamKay = b.dataset.yasamkay; else if(b.dataset.bitkimod) S.bitkiMod = b.dataset.bitkimod; else if(b.dataset.kayamod) S.kayaMod = b.dataset.kayamod; else S.hayvanMod = b.dataset.hayvanmod;
    kaydet(); aciklamaYaz(); hudYaz(); cizIste(); if(secO){ cagriYaz(noktaOzet(secO)); if(dDurak) detayYaz(); } });
  el.querySelectorAll("[data-akim]").forEach(b => b.onclick = () => { S.akim = b.dataset.akim; aciklamaYaz(); parcacikBaslat(); if(secO) cagriYaz(noktaOzet(secO)); });
  el.querySelectorAll("[data-tarimmod]").forEach(b => b.onclick = () => { S.tarimMod = b.dataset.tarimmod; kaydet(); aciklamaYaz(); hudYaz(); cizIste(); if(secO){ cagriYaz(noktaOzet(secO)); if(dDurak) detayYaz(); } });
  el.querySelectorAll("[data-tarimsu]").forEach(b => b.onclick = () => { S.tarimSu = b.dataset.tarimsu; kaydet(); aciklamaYaz(); hudYaz(); cizIste(); if(secO){ cagriYaz(noktaOzet(secO)); if(dDurak) detayYaz(); } }); }
// sınıflar gözlem ve model payıyla (kara alanı, alan ağırlıklı); seçili kaynağın payına göre sıralı
function yasamPay(){ const Y = D.yg, M = D.ym, zen = S.katman === "hayvan" && S.hayvanMod === "zengin";
  if(yapiAcik()){ const mod = S.yasamKay === "model";
    return Object.entries(D.yt.siniflar).map(([c, v]) => ({c, ...v, g: v.pay, m: v.mpay})).sort((a, b) => mod ? b.m - a.m : b.g - a.g); }
  const anah = S.katman === "bitki" ? "bitki" : zen ? "zenginlik" : "topluluk", tab = S.katman === "bitki" ? Y.biyomlar : zen ? Y.zengin : Y.topluluklar;
  const g = Y[anah].paylar || {}, m = (M && M[anah]) || {}, mod = S.yasamKay === "model";
  return Object.entries(tab).map(([c, v]) => ({c, ...v, g: g[c] || 0, m: m[c] || 0})).filter(v => v.g >= 0.001 || v.m >= 0.001)
    .sort((a, b) => zen ? a.c - b.c : (mod ? b.m - a.m : b.g - a.g)); }
function yasamSerit(){ const L = yasamPay(), mod = S.yasamKay === "model", top = L.reduce((a, e) => a + (mod ? e.m : e.g), 0); let x = 0;
  return `linear-gradient(90deg,${L.map(e => { const a = x; x += (mod ? e.m : e.g)/top*100; return `rgb(${e.renk.join(",")}) ${a.toFixed(1)}% ${x.toFixed(1)}%`; }).join(",")})`; }
function yasamLejant(){ const mod = S.yasamKay === "model", yk = D.yk, zen = S.katman === "hayvan" && S.hayvanMod === "zengin";
  const secim = (ad, d) => `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="${ad}">` + d.join("") + `</div></div>`;
  let h = (S.katman === "bitki" && YT() ? secim("Harita", [["biyom", "Biyom"], ["yapi", "Örtü yapısı"]].map(([a, t]) => `<button role="radio" data-bitkimod="${a}" aria-checked="${(S.bitkiMod === "yapi") === (a === "yapi")}">${t}</button>`)) : "")
    + (S.katman === "hayvan" ? secim("Harita", [["topluluk", "Topluluklar"], ["zengin", "Tür zenginliği"]].map(([a, t]) => `<button role="radio" data-hayvanmod="${a}" aria-checked="${(S.hayvanMod === "zengin") === (a === "zengin")}">${t}</button>`)) : "")
    + secim("Kaynak", [["gozlem", "Gözlem"], ["model", "Model"]].map(([a, t]) => `<button role="radio" data-yasamkay="${a}" aria-checked="${mod === (a === "model")}">${t}</button>`));
  h += `<div class="bk-not yasam-pay">` + yasamPay().map(e => `<span><i style="background:rgb(${e.renk.join(",")})"></i>${e.kisa || e.ad} <b>%${Math.round((mod ? e.m : e.g)*100)}</b><em>${mod ? "gözlem" : "model"} %${Math.round((mod ? e.g : e.m)*100)}</em></span>`).join("") + `</div>`;
  if(yapiAcik()){ const n = v => Math.round(v*100);
    return h + `<p class="not">Model ile gözlem aynı yapıda: buz dışı karanın %${n(D.yt.uyum)}'i. Paylar bütün kara alanına göre; Antarktika ve Grönland buzu "Çıplak".</p>`
      + `<p class="not">${mod ? "Model: Dünyam'ın yapı kuralları (biyom, nem oranı, büyüme mevsimi; eşikler gerçek Dünya'da ayarlı), WorldClim 10′ (~18 km). Dünyam'daki yer düzeltmeleri (bakı, çukur, kaya, nehir vadisi) burada yok." : "Gözlem: Ramankutty ve Foley 1999'un 15 sınıfı yedi yapıya (ormanlar kapalı orman, ağaçlık savan açık ağaçlık, çöl seyrek bitki, kutup çölü ve kaya çıplak)."}</p>`; }
  if(yk){ const n = v => virgul(String(v));
    h += S.katman === "bitki" ? `<p class="not">Model ile gözlem aynı biyomda: buzsuz karanın %${n(yk.biyom)}'i (kappa ${n(yk.biyom_kappa)}); geniş gruplarda %${n(yk.biyom_genis)}, orman, açık alan, çöl ve tundra ayrımında %${n(yk.orman_acik)}.</p>`
      : zen ? `<p class="not">Modelin zenginliği ile gözlenen tür sayısının sıra korelasyonu (Spearman) ${n(yk.zenginlik_spearman)} (~5 km), ${n(yk.zenginlik_spearman_blok)} (~1,4°). Ölçekler aynı değil: gözlem 0,2 adımla, modelin eşikleri gözlenen sınıf paylarına ayarlı (0,30 / 0,77 / 0,82 / 0,92).</p>`
      : `<p class="not">Model ile gözlem aynı toplulukta: buzsuz karanın %${n(yk.topluluk)}'i (kappa ${n(yk.topluluk_kappa)}). Dağ ve sulak alan dışında model %${n(yk.model_resolve)}; iki gözlem (RF bitki örtüsünden ve RESOLVE) kendi aralarında %${n(yk.rf_resolve)}.</p>`; }
  h += `<p class="not">${zen ? (mod ? "Model: su-enerji dengesi (gerçek buharlaşma, sıcaklık), arazi çeşitliliği ve sulak alandan 0-1 indeks." : "Gözlem: memeli, kuş (deniz kuşu yok) ve kurbağa tür sayılarının dünyadaki en yüksek değerlere bölünüp ortalaması (0-1), ~10 km.") : mod ? "Model: Dünyam'daki kurallar, WorldClim iklimi ve ETOPO arazisiyle; kendi Köppen sınıfıyla." : S.katman === "bitki" ? "Gözlem: insan etkisi olmasaydı bulunacak örtü; uydu verisinden, tarımın yoğun olduğu yerlerde bir modelle (BIOME3) doldurulmuş." : "Gözlem: RESOLVE ekobölgelerinin biyomu Dünyam'ın topluluklarına çevrildi (dağ otlağı dağ, sel basan otlak ve mangrov sulak alan)."}</p>`;
  return h; }
function katmanLevhaYaz(){ const c = KAT.find(x => x.k === S.katman); $("#kl-baslik").textContent = c.ad; $("#kl-not").textContent = c.not;
  aciklamaYaz(); $("#sinif-listesi").hidden = S.katman !== "kop"; }
// küçük lejant şeridi: ekinler payları kadar (en büyükten), sonra ekilmez
function ekinSerit(){ const T = D.te, L = T.ekinler.filter(e => e.pay >= 0.003).sort((a, b) => b.pay - a.pay).concat([{...T.ekilmez, pay: T.siniflar["1"].pay}]);
  const top = L.reduce((a, e) => a + e.pay, 0); let x = 0;
  return `linear-gradient(90deg,${L.map(e => { const a = x; x += e.pay/top*100; return `rgb(${e.renk.join(",")}) ${a.toFixed(1)}% ${x.toFixed(1)}%`; }).join(",")})`; }
function hudYaz(){ const c = KAT.find(x => x.k === S.katman), ay = S.ay < 0 ? null : AYLAR[S.ay], ha = $("#hud-ad");
  if(ha.textContent !== c.ad){ ha.textContent = c.ad; const hk = $("#hud-katman"); hk.classList.remove("yeni"); void hk.offsetWidth; hk.classList.add("yeni"); }
  $("#hud-alt").textContent = {kop: S.izole ? `yalnız ${S.izole} · ${KNAME[S.izole]}` : "Köppen-Geiger, gerçek Dünya", sicaklik: ay || "yıllık ortalama", yagis: ay || "yıllık toplam",
    kar: ay ? `${ay} ortasında` : "kar örtülü ay sayısı", dolasim: (S.akim === "akinti" ? "akıntı" : "rüzgâr") + " · " + (ay || "yıllık"), yukseklik: "metre · deniz derinliği", ulasim: S.ulGor === "koridor" ? "yaya · yıl boyu · en ucuz yolların geçtiği bantlar" : `${UL_KISA[S.ulArac].toLocaleLowerCase("tr-TR")} · ${AYLAR[S.ulAy].toLocaleLowerCase("tr-TR")} · ` + (!UL ? "hazırlanıyor" : S.ulGor === "gecis" ? "günlük yol" : ulNok.length ? `${ulNok.length} nokta` : "başlangıç için dokunun"), levha: "Bird 2003 · Smithsonian GVP", gorunum: "görünüm türleri · Dünyam'ın kuralları", kaya: yuzeyAcik() ? "yüzey çökeli · GUM ve GLiM" : "GLiM · Hartmann ve Moosdorf 2012", toprak: S.yasamKay === "model" ? "model · Dünyam'ın toprak tablosu" : "gözlem · SoilGrids 2.0", tarim: (trEkin() ? "en uygun ekin · " : "verimlilik · ") + (S.tarimSu === "yagmur" ? "yalnız yağmur" : "nehirle sulamalı"), tarimg: "gözlem · 2019", gaez: "FAO ve IIASA · " + (S.tarimSu === "yagmur" ? "yağmurla" : "sulamalı"),
    bitki: (yapiAcik() ? "örtü yapısı · " : "") + (S.yasamKay === "model" ? "model · Dünyam'ın kuralları" : "gözlem · Ramankutty ve Foley"), hayvan: (S.hayvanMod === "zengin" ? "tür zenginliği · " : "topluluklar · ") + (S.yasamKay === "model" ? "model" : "gözlem")}[S.katman];
  const serit = $("#hud-olcek i"), sol = $("#hud-olcek .sol"), sag = $("#hud-olcek .sag");
  const d = {kop: [KSERIT.kop, `${Object.keys(D.kop.pay).length} sınıf`, "kara alanı"],
    sicaklik: [KSERIT.sicaklik, ay ? "−30°" : "−20°", "30 °C"], yagis: [KSERIT.yagis, "0", ay ? "300 mm" : "3000 mm"],
    kar: [`linear-gradient(90deg,#343a3e,${RAMPA.kar.join(",")})`, "karsız", "12 ay"], dolasim: [KSERIT.dolasim, "−2°", "32 °C"], yukseklik: [KSERIT.yukseklik, "0", "6000 m"], ulasim: S.ulGor === "gecis" ? [`linear-gradient(90deg,${UL_HIZ.map(c => `rgb(${c.join(",")})`).join(",")})`, "yavaş", "hızlı"] : S.ulGor === "koridor" ? [`linear-gradient(90deg,${UL_MAGMA.map(c => `rgb(${c.join(",")})`).join(",")})`, "seyrek", "yoğun"] : ["linear-gradient(90deg,#f6f1e7 0 33%,#3f8cff 33% 66%,#5ad1ff 66%)", "kara", "nehir, deniz"], gorunum: GO() ? [gorunumSerit(), `${gorunumPay().filter(e => e.pay >= 0.001).length} tür`, "kara alanı"] : [KSERIT.gorunum, "", ""], levha: [KSERIT.levha, LV.j ? `${LV.j.levhalar.length} levha` : "", LV.j ? `${LV.j.volkanlar.length} volkan` : ""], kaya: KY() ? [kayaSerit(), kayaPay()[0].ad, `%${Math.round(kayaPay()[0].pay*100)}`] : [KSERIT.kaya, "", ""], toprak: TP() ? [toprakSerit(), `${toprakPay().length} tür`, "kara alanı"] : [KSERIT.toprak, "", ""], tarim: trEkin() ? [ekinSerit(), `${D.te.ekinler.filter(e => e.pay >= 0.003).length} ekin`, "kara alanı"] : [KSERIT.tarim, "0", "100 puan"], tarimg: [KSERIT.tarimg, "%0", "%100 tarım alanı"], gaez: [KSERIT.gaez, "0", "100 uygunluk"],
    bitki: YS() ? [yasamSerit(), `${yasamPay().length} ${yapiAcik() ? "yapı" : "biyom"}`, "kara alanı"] : [KSERIT.bitki, "", ""],
    hayvan: YS() ? (S.hayvanMod === "zengin" ? [yasamSerit(), "çok düşük", "çok yüksek"] : [yasamSerit(), `${yasamPay().length} topluluk`, "kara alanı"]) : [KSERIT.hayvan, "", ""]}[S.katman];
  serit.style.background = d[0]; sol.textContent = d[1]; sag.textContent = d[2]; }
function arayuz(){
  for(const b of kDugme) b.setAttribute("aria-selected", String(KAT[+b.dataset.i].k === S.katman));
  const a = aylik(S.katman), z = $("#zaman"); if(z.hidden === a){ z.hidden = !a; yerOlc(); }
  const d0 = ulModu() ? S.ulAy : S.ay; cetvel.classList.toggle("ul", ulModu());
  for(const b of cDugme) b.setAttribute("aria-checked", String(+b.dataset.d === d0));
  if(a){ const b = cDugme.find(x => +x.dataset.d === d0); if(b) imlec.style.transform = `translateX(${b.offsetLeft}px) scaleX(${b.offsetWidth/100})`; }
  if(ulModu()){ if(UL) ulHesapla(); else ulYukle(); } ulKartYaz();
  hudYaz(); if(!$("#katman-levha").hidden) katmanLevhaYaz();
  if(S.katman === "levha" && !LV.j) levhaYukle().then(() => { hudYaz(); if(!$("#katman-levha").hidden) katmanLevhaYaz(); });
  try { localStorage.setItem("gercek-son", S.katman); } catch(_){}
  if(S.katman === "dolasim") Promise.all(["deniz","akinti","ruzgar"].map(izgaraYukle)).then(() => { sstTuval.clear(); cizIste(); parcacikBaslat(); });
  else parcacikBaslat();
  cizIste();
  if(isaret && secO){ if(S.katman === "dolasim" && !IZ.ruzgar) noktaOku(); else { cagriYaz(noktaOzet(secO)); if(dDurak) detayYaz(); } } }
for(const [id, a] of [["#ay-kabartma","kabartma"],["#ay-su","su"],["#ay-buz","buz"],["#ay-sinir","sinir"],["#ay-piksel","piksel"],["#ay-ad","ad"]]){
  const el = $(id); el.checked = S[a]; el.onchange = () => { S[a] = el.checked; kaydet(); if(a === "sinir" && S.sinir) vektorYukle("sinir"); cizIste(); }; }
function sinifListesi(){ const pay = D.kop.pay; let h = "";
  for(const g of "ABCDE"){ const kod = Object.keys(pay).filter(k => k[0] === g && pay[k] > 0); const top = kod.reduce((a, k) => a + pay[k], 0);
    h += `<div class="grup"><h4>${GRUP[g]}<span>%${virgul(top.toFixed(1))}</span></h4>`;
    for(const k of kod) h += `<button class="satir" data-sinif="${k}" aria-pressed="${S.izole === k}"><i style="background:${KPAL[k]}"></i><span class="kod">${k}</span><span class="ad">${KNAME[k]}</span><span class="pay">%${virgul(pay[k].toFixed(1))}</span></button>`;
    h += `</div>`; }
  $("#sinif-listesi").innerHTML = h;
  $("#sinif-listesi").querySelectorAll(".satir").forEach(b => b.onclick = () => { S.izole = S.izole === b.dataset.sinif ? null : b.dataset.sinif;
    S.katman = "kop"; arayuz(); sinifListesi(); aciklamaYaz(); }); }
function kaynaklarYaz(){ const k = [
  ["Köppen-Geiger sınıfları", "Beck vd. 2023, Scientific Data 10, 724; 1991-2020, 1 km", "https://www.nature.com/articles/s41597-023-02549-6"],
  ["Yükseklik ve deniz tabanı", "ETOPO 2022, 60 yay saniyesi, yüzey yüksekliği (NOAA NCEI)", "https://www.ncei.noaa.gov/products/etopo-global-relief-model"],
  ["Yakın ölçekte kabartma", "Mapzen Terrain Tiles, AWS Open Data (internetten, yakınlaşınca): SRTM, GMTED2010 ve 3DEP (USGS), ETOPO1 (NOAA), ArcticDEM (DigitalGlobe, NSF), EU-DEM (Produced using Copernicus data), Kanada CDEM, Avusturya DGM, Birleşik Krallık Environment Agency ve diğerleri", "https://github.com/tilezen/joerd/blob/master/docs/attribution.md"],
  ["Buradan bak: uydu görüntüsü", "Sentinel-2 cloudless 2024, EOX IT Services GmbH (değiştirilmiş Copernicus Sentinel verisi 2024 içerir), 10 m, CC BY-NC-SA 4.0; yer seçilince internetten. Kendi anahtarını girersen Esri World Imagery (Esri, Vantor, Earthstar Geographics, GIS User Community). Yükseklik: Mapzen Terrain Tiles", "https://cloudless.eox.at"],
  ["Buradan bak: fotoğraflar", "Wikimedia Commons; her fotoğrafın çekeni ve lisansı altında yazar", "https://commons.wikimedia.org/"],
  ["Buradan bak: gök ve saat", "Güneş ve Ay: Meeus, Astronomical Algorithms; yıldızlar: HYG Database (CC BY-SA 4.0); takımyıldız çizgileri: d3-celestial (BSD 3); saat dilimleri: timezone-boundary-builder, © OpenStreetMap katkıcıları (ODbL)", "https://github.com/astronexus/HYG-Database"],
  ["Aylık sıcaklık ve yağış", "WorldClim 2.1, 1970-2000, 2,5 yay dakikası (Fick ve Hijmans 2017)", "https://www.worldclim.org/data/worldclim21.html"],
  ["Tarım", "Isı ve su: WorldClim 2.1 (Oudin vd. 2005 potansiyel buharlaşması, toprak kovası); arazi: ETOPO 2022; nehir ve göl: Natural Earth. Dünyam'daki Tarım katmanıyla aynı dört etken ve birleşim", null],
  ["GAEZ uygunluk", "FAO ve IIASA, GAEZ v4 ekin uygunluk indeksi (Fischer vd. 2021), 15 ekinden en uygunu, 1981-2010, yüksek girdi, 5 yay dakikası", "https://gaez.fao.org/"],
  ["Tarım alanı (gözlem)", "Potapov vd. 2021, Nature Food 2: küresel tarım alanı haritası, 30 m uydu verisinden 3 km'ye özetlenmiş, 2019 (GLAD, Maryland Üniversitesi, CC BY 4.0)", "https://glad.umd.edu/dataset/croplands"],
  ["Bitki örtüsü (gözlem)", "Ramankutty ve Foley 1999, Global Biogeochemical Cycles 13: potansiyel doğal bitki örtüsü, 5 yay dakikası (SAGE, Wisconsin Üniversitesi); tarım alanı %50'yi geçen hücreler BIOME3 modeliyle doldurulmuş", "https://doi.org/10.1029/1999GB900046"],
  ["Hayvan toplulukları (gözlem)", "Dinerstein vd. 2017, BioScience 67: RESOLVE Ekobölgeleri 2017, 846 ekobölge, 14 biyom (CC BY 4.0)", "https://ecoregions.appspot.com/"],
  ["Tür zenginliği (gözlem)", "Jenkins, Pimm ve Joppa 2013, PNAS 110; BiodiversityMapping.org: memeli (2018), üreyen kuş (v7, deniz kuşu yok), kurbağa (2017), 10 km", "https://biodiversitymapping.org/"],
  ["Bitki ve hayvan modeli", "Dünyam'ın kuralları (BIOME1, Prentice vd. 1992 eşikleri; su-enerji dengesi, Hawkins vd. 2003) WorldClim 2.1 ve ETOPO 2022 ile; nehir ve göl Natural Earth", null],
  ["Levhalar", "Bird 2003, Geochemistry, Geophysics, Geosystems 4, 1027: PB2002 levha sınırları modeli, 52 levha, sınır türü ve göreli hız (GeoJSON: fraxen/tectonicplates)", "https://doi.org/10.1029/2001GC000252"],
  ["Volkanlar", "Smithsonian Institution Global Volcanism Program, Volcanoes of the World 5: Holosen volkanları", "https://volcano.si.edu/"],
  ["Kaya türleri", "Hartmann ve Moosdorf 2012, Geochemistry, Geophysics, Geosystems 13: GLiM küresel kaya haritası (Global Lithological Map), 1.235.400 çokgen, ortalama ölçek 1:3,75 milyon; birinci düzey sınıflar", "https://doi.org/10.1594/PANGAEA.788537"],
  ["Yüzey çökelleri", "Börker, Hartmann, Amann ve Romero-Mujalli 2018, GUM v1.0 küresel pekişmemiş çökel haritası, 0,5° ızgara sürümü (PANGAEA)", "https://doi.org/10.1594/PANGAEA.884822"],
  ["Toprak türleri", "SoilGrids 2.0, WRB en olası sınıf, 250 m (Poggio vd. 2021, CC BY 4.0); Toprak katmanında Dünyam'ın 21 türüne çevrildi; Tarım'daki tarımsal sıra seçimdir. Model: Dünyam'ın toprak tablosu WorldClim 2.1 10′ ile", "https://soilgrids.org/"],
  ["Kar örtüsü", "WorldClim aylık sıcaklık ve yağıştan, Dünyam'ın kar modeliyle (kar payı −2 ile +4 °C arasında doğrusal; erime ayda °C başına 75 mm)", null],
  ["Ulaşım", "Kurallar Dünyam'ınki (kara: Tobler 1993, Pozzi ve Robinson; yelkenli: CLIWOC 2.1 seyir defterleri). Nehirlerin aylık payı: GRUN v1, akım ölçümlerinden aylık akış, 1902-2014 (Ghiggi vd. 2019, CC BY 4.0); debi ve ağ HydroRIVERS", "https://doi.org/10.6084/m9.figshare.9228176"],
  ["Rüzgâr", "NCEP/NCAR Reanalysis 1, 10 m rüzgârı, 1991-2020 aylık uzun dönem ortalaması (NOAA PSL)", "https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.derived.html"],
  ["Okyanus akıntıları", "NOAA Küresel Sürüklenen Şamandıra Programı, aylık iklimsel ortalama (Laurindo, Mariano ve Lumpkin 2017)", "https://www.aoml.noaa.gov/phod/gdp/"],
  ["Deniz yüzeyi sıcaklığı ve buz", "NOAA OISST v2.1, 1991-2020 aylık uzun dönem ortalaması", "https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html"],
  ["Nehirler", "HydroRIVERS v1.0 (Lehner ve Grill 2013, HydroSHEDS): ortalama debisi 50 m³/s'yi geçen kollar, kalınlık debiyle (Dünyam'daki kural)", "https://www.hydrosheds.org/products/hydrorivers"],
  ["Kara, göller, buzullar, sınırlar", "Natural Earth 1:10 milyon (kamu malı)", "https://www.naturalearthdata.com/"],
  ["Yer adları ve çevrimdışı arama", "Natural Earth yerleşim ve coğrafi adları (Türkçe adlarıyla); GeoNames, nüfusu 15 binden büyük yerleşimler (CC BY 4.0)", "https://www.geonames.org/"],
  ["İl ve ilçe sınırları", "İller: Natural Earth 10m admin-1 (kamu malı); ilçeler: geoBoundaries CGAZ ADM2 (Runfola vd. 2020, CC BY 4.0)", "https://www.geoboundaries.org/"],
  ["Çevrimiçi arama", "OpenStreetMap Nominatim; veri © OpenStreetMap katkıcıları (ODbL)", "https://www.openstreetmap.org/copyright"]];
  $("#kaynaklar").innerHTML = k.map(([a, b, u]) => `<p><b>${a}</b>${b}${u ? ` · <a href="${u}" target="_blank" rel="noopener">kaynak</a>` : ""}</p>`).join(""); }
$("#ortala").onclick = dunyayaDon;

/* ---- geri tuşu ve klavye ---- */
let itildi = false;
function gecmisIt(){ if(!itildi){ history.pushState({atlasUst: 1}, ""); itildi = true; } }
addEventListener("popstate", () => { itildi = false; if(window.Bak && window.Bak.geri()){ gecmisIt(); return; } const l = acikLevha();
  if(l) levhaKapat(l); else if(dDurak) detayKapat(); else if(olc) olcBitir(); else if(isaret) secimKapat();
  if(acikLevha() || dDurak || olc || isaret) gecmisIt(); });
addEventListener("keydown", e => { if(e.target.closest && e.target.closest("input, textarea")) return;
  if(e.key === "Escape"){ const l = acikLevha(); if(l) levhaKapat(l); else if(dDurak) detayKapat(); else if(olc) olcBitir(); else if(isaret) secimKapat(); }
  else if(e.key === "0") dunyayaDon();
  else if(e.key === "+" || e.key === "=") gec({k: Math.min(2600, V.k*1.4)}, {x: innerWidth/2, y: innerHeight/2});
  else if(e.key === "-") gec({k: Math.max(0.5, V.k/1.4)}, {x: innerWidth/2, y: innerHeight/2}); });

async function baslat(){
  const [dizin, kop, zemin, iklim, dh, tarim, tg, gaez] = await Promise.all(["dizin","kop","zemin","iklim","deniz_hava","tarim","tarim_gozlem","gaez"].map(a => fetch(`veri/${a}.json`).then(r => r.json())));
  const te = await fetch("veri/tarim_ekin.json").then(r => r.ok ? r.json() : null).catch(() => null);
  const [yg, ym, yk, ky, tp, yt, yz, go] = await Promise.all(["yasam_gozlem", "yasam_model", "yasam_kiyas", "kaya_gozlem", "toprak_gozlem", "yapi_gozlem", "yuzey_gozlem", "gorunum_gercek"].map(a => fetch(`veri/${a}.json`).then(r => r.ok ? r.json() : null).catch(() => null)));
  D = {dizin, kop, zemin, iklim, dh, tarim, tg, gaez, te, yg, ym, yk, ky, tp, yt, yz, go};
  kop.adlar.forEach((a, i) => { if(i) KPAL[a] = "#" + kop.renkler[i].map(v => v.toString(16).padStart(2, "0")).join(""); });
  try { const s = localStorage.getItem("gercek-son"); if(KAT.some(c => c.k === s)) S.katman = s; } catch(_){}
  kaynaklarYaz(); sinifListesi();
  // Boy değişince görünüm korunur (12 Aralık): ekranın ortasındaki nokta ve yakınlık aynı kalır. Önce dünya yeniden sığdırılıyordu;
  // telefonda arama kutusunun klavyesi açılıp kapanınca (Android pencereyi küçültür) aranan yere giden harita dünyaya geri zıplıyordu.
  // Dünya zaten sığdırılmışsa (yakınlaşılmamışsa) yine sığdırılır (döndürme).
  let sonBoy = [innerWidth, innerHeight];
  addEventListener("resize", () => { const [w0, h0] = sonBoy, sigmis = Math.abs(V.k - sigdirDegerleri().k) < 0.05*V.k;
    const [lon, lat] = ekranDen(w0/2, h0/2); sonBoy = [innerWidth, innerHeight];
    boyutla(); yerOlc(); if(dDurak) detayDurak(dDurak, false);
    if(sigmis && !isaret) sigdir(); else { V.ox = innerWidth/2 - (lon + 180)*V.k; V.oy = innerHeight/2 - (90 - lat)*V.k; sinirla(); cizIste(); }
    kadranOrtala(false); });
  boyutla(); yerOlc(); sigdir(); arayuz(); kadranOrtala(false);
  $("#yukleniyor").classList.add("bitti"); setTimeout(() => { $("#yukleniyor").hidden = true; }, 400);
  vektorYukle("su"); vektorYukle("buz"); nehirYukle().catch(e => console.error(e)); if(S.sinir) vektorYukle("sinir");
  fetch("veri/idari.json").then(r => r.json()).then(d => { for(const k of ["1","2"]) d[k].set = new Set(d[k].var); IDARI = d; cizIste(); });
  fetch("veri/etiket.json", {priority: "low"}).then(r => r.json()).then(e => { ETIKET = e.sort((a, b) => (a[3] - 1.5*a[4]) - (b[3] - 1.5*b[4])); cizIste(); });   // başkentler önce
  window.__gercek = {V, S, ciz, ul: {hazir: () => !!UL, U: () => UL, nok: () => ulNok, ayak: () => ulAyaklar(), toplam: () => ulToplam(), son: () => [ulAyak.sonMs, ulAyak.sonSay], ekle: (lo, la) => { ulNoktaEkle(lo, la); ulTazele(); }, sec: ulSec}, durum: () => ({katman: S.katman, ay: S.ay, isaret, detay: dDurak, k: V.k, nehir: NEH ? NEH.length : 0,
    arazi: {gerek: araziGerek(), z: araziZ(), hazir: araziHazir(), dos: [...araziDos.values()].reduce((o, d) => (o[d.durum] = (o[d.durum] || 0) + 1, o), {}), yol: araziYol.size}})};
}
baslat().catch(e => { $("#yukleniyor").innerHTML = `<span>Yüklenemedi: ${e.message}</span>`; });
