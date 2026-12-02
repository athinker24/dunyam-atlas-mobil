/* Dünya Atlası: gerçek Dünya, Dünyam uygulamasının görünümünde.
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
  Cwb:"Ilıman, kurak kış, ılık yaz",Cwc:"Ilıman, kurak kış, serin yaz",Cfa:"Ilıman, kuraksız, sıcak yaz",
  Cfb:"Ilıman, kuraksız, ılık yaz",Cfc:"Ilıman, kuraksız, serin yaz",Dsa:"Soğuk, kurak yaz, sıcak yaz",
  Dsb:"Soğuk, kurak yaz, ılık yaz",Dsc:"Soğuk, kurak yaz, serin yaz",Dsd:"Soğuk, kurak yaz, çok soğuk kış",
  Dwa:"Soğuk, kurak kış, sıcak yaz",Dwb:"Soğuk, kurak kış, ılık yaz",Dwc:"Soğuk, kurak kış, serin yaz",
  Dwd:"Soğuk, kurak kış, çok soğuk kış",Dfa:"Soğuk, kuraksız, sıcak yaz",Dfb:"Soğuk, kuraksız, ılık yaz",
  Dfc:"Soğuk, kuraksız, serin yaz",Dfd:"Soğuk, kuraksız, çok soğuk kış",ET:"Kutup, tundra",EF:"Kutup, buzul"};
const GRUP = {A:"Tropikal", B:"Kurak", C:"Ilıman", D:"Soğuk", E:"Kutup"};
const GRUP_RENK = {A:"#0078ff", B:"#ffdc64", C:"#64ff50", D:"#37c8ff", E:"#b2b2b2"};
const PUSULA = ["kuzeyden","kuzeydoğudan","doğudan","güneydoğudan","güneyden","güneybatıdan","batıdan","kuzeybatıdan"];
const YONE = ["kuzeye","kuzeydoğuya","doğuya","güneydoğuya","güneye","güneybatıya","batıya","kuzeybatıya"];
const BFT = [0.5, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7];
const KATMANLAR = {
  iklim: [["kop","Köppen"],["sicaklik","Sıcaklık"],["yagis","Yağış"],["kar","Kar"],["dolasim","Rüzgâr, akıntı"]],
  yeryuzu: [["yukseklik","Yükseklik"]],
  yasam: [["yasam","Yaşanabilirlik"]],
};
const ALTBASLIK = {kop:"İklim sınıfları, Köppen-Geiger", sicaklik:"Sıcaklık", yagis:"Yağış", kar:"Kar örtüsü",
  dolasim:"Rüzgâr, akıntı ve deniz sıcaklığı", yukseklik:"Yükseklik ve deniz tabanı", yasam:"Yaşanabilirlik, Dünyam'ın on bir etkenli puanı"};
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
const S = {g:"iklim", katman:"kop", son:{iklim:"kop", yeryuzu:"yukseklik", yasam:"yasam"}, ay:-1, yasamKiyi:"genis", kabartma:true, su:true, buz:true, ad:true,
  sinir:false, piksel:false, izole:null, akim:"ruzgar"};
try { const k = JSON.parse(localStorage.getItem("gercek-ayar") || "{}"); for(const a of ["kabartma","su","buz","sinir","piksel","ad","yasamKiyi"]) if(a in k) S[a] = k[a]; } catch(e){}
const kaydet = () => { try { localStorage.setItem("gercek-ayar", JSON.stringify({kabartma:S.kabartma, su:S.su, buz:S.buz, sinir:S.sinir, piksel:S.piksel, ad:S.ad, yasamKiyi:S.yasamKiyi})); } catch(e){} };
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
  if(onbellek.size > TOPLAM_ONBELLEK){ for(const [k, v] of onbellek){ if(onbellek.size <= TOPLAM_ONBELLEK*0.8) break; if(v.durum !== 0){ onbellek.delete(k); renkli.delete(k); } } }
  return o;
}
const dosemeSoz = (kat, z, x, y) => new Promise(r => { const o = doseme(kat, z, x, y);
  if(o.durum === 1) return r(o.img); if(o.durum === -1) return r(null);
  o.img.addEventListener("load", () => r(o.img), {once:true}); o.img.addEventListener("error", () => r(null), {once:true}); });

/* ---- görünüm ---- */
function gorunen(){ const dok = $("#dok").getBoundingClientRect();
  const yan = dok.top < 50; return {w: yan ? innerWidth - dok.width : innerWidth, h: yan ? innerHeight : dok.top}; }
function boyutla(){ dpr = Math.min(window.devicePixelRatio || 1, 2.5);
  for(const c of [zc, cc, pc]){ c.width = Math.round(innerWidth*dpr); c.height = Math.round(innerHeight*dpr); }
  document.documentElement.style.setProperty("--dok-h", ($("#dok").offsetHeight) + "px");
  sinirla(); cizIste(); }
function sigdir(){ const g = gorunen(); const ust = 70;
  V.k = Math.min(g.w/360, (g.h-ust)/150); V.ox = (g.w - 360*V.k)/2; V.oy = ust + ((g.h-ust) - 150*V.k)/2 - 6*V.k; sinirla(); cizIste(); }
function sinirla(){ const g = gorunen();
  const kmin = Math.min(g.w/360, g.h/180) * 0.9; V.k = Math.max(kmin, Math.min(V.k, 2600));
  const W = 360*V.k, H = 180*V.k;
  V.ox = W < g.w ? Math.max(Math.min(V.ox, g.w - W*0.25), -W*0.75 + g.w*0.25) : Math.min(g.w*0.5, Math.max(V.ox, g.w*0.5 - W));
  V.oy = Math.min(g.h*0.5, Math.max(V.oy, g.h*0.5 - H)); }
const ekranDen = (sx, sy) => [(sx - V.ox)/V.k - 180, 90 - (sy - V.oy)/V.k];
const ekranA = (lon, lat) => [(lon + 180)*V.k + V.ox, (90 - lat)*V.k + V.oy];

/* ---- renklendirme (sıcaklık, yağış, kar) ---- */
const renkli = new Map();
const TLUT = new Uint8ClampedArray(256*3), PLUT = new Uint8ClampedArray(256*3);
for(let v=1; v<256; v++){ const T = v/2 - 60, c = rampa(RAMPA.sicaklik, (T + 40)/80); TLUT.set(c, v*3);
  const P = ((v - 1)/5.68)**2, d = rampa(RAMPA.yagis, Math.sqrt(P/500)); PLUT.set(d, v*3); }
const tuval512 = (() => { const c = document.createElement("canvas"); c.width = c.height = 512; return c.getContext("2d", {willReadFrequently:true}); })();
function pikseller(img){ tuval512.clearRect(0, 0, 512, 512); tuval512.drawImage(img, 0, 0); return tuval512.getImageData(0, 0, 512, 512).data; }
function renkliDoseme(katman, z, x, y){
  const ay = S.ay, anahtar = `${katman}|${ay}|${z}/${x}_${y}`;
  if(renkli.has(anahtar)) return renkli.get(anahtar);
  let gerek;
  if(katman === "kar") gerek = ["kar"];
  else { const on = katman === "sicaklik" ? "t" : "p"; gerek = ay < 0 ? [0,1,2,3].map(q => on + q) : [on + ((ay/3)|0)]; }
  const imgs = gerek.map(k => doseme(k, z, x, y));
  if(imgs.some(o => o.durum === 0)) return null;
  if(imgs.some(o => o.durum === -1)){ renkli.set(anahtar, false); return false; }
  const src = imgs.map(o => pikseller(o.img));
  const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d");
  const out = g.createImageData(512, 512), o = out.data;
  for(let i=0, n=512*512; i<n; i++){ const j = 4*i;
    if(katman === "kar"){ const fl = src[0][j+2]; if(!(fl & 1)) continue;
      const bits = src[0][j] | ((src[0][j+1] & 15) << 8);
      let col;
      if(fl & 2) col = [238, 242, 245];
      else if(ay < 0){ let n = 0; for(let m=0;m<12;m++) if(bits >> m & 1) n++; col = n ? rampa(RAMPA.kar, n/12) : [52, 58, 62]; }
      else col = (bits >> ay & 1) ? [232, 238, 243] : [52, 58, 62];
      o[j] = col[0]; o[j+1] = col[1]; o[j+2] = col[2]; o[j+3] = 255; continue; }
    if(ay >= 0){ const v = src[0][j + ay%3]; if(!v) continue;
      const L = katman === "sicaklik" ? TLUT : PLUT; o[j] = L[v*3]; o[j+1] = L[v*3+1]; o[j+2] = L[v*3+2]; o[j+3] = 255; continue; }
    if(!src[0][j]) continue;
    let s = 0;
    if(katman === "sicaklik"){ for(let q=0;q<4;q++) for(let k=0;k<3;k++) s += src[q][j+k]/2 - 60; s /= 12;
      const col = rampa(RAMPA.sicaklik, (s + 30)/60); o[j] = col[0]; o[j+1] = col[1]; o[j+2] = col[2]; }
    else { for(let q=0;q<4;q++) for(let k=0;k<3;k++){ const v = src[q][j+k]; s += ((v-1)/5.68)**2; }
      const col = rampa(RAMPA.yagis, Math.sqrt(s/4000)); o[j] = col[0]; o[j+1] = col[1]; o[j+2] = col[2]; }
    o[j+3] = 255; }
  g.putImageData(out, 0, 0); renkli.set(anahtar, c); return c;
}
function izoleDoseme(z, x, y){
  const anahtar = `kopiz|${S.izole}|${z}/${x}_${y}`;
  if(renkli.has(anahtar)) return renkli.get(anahtar);
  const o = doseme("kop", z, x, y); if(o.durum !== 1) return null;
  const s = pikseller(o.img), c = document.createElement("canvas"); c.width = c.height = 512;
  const g = c.getContext("2d"), out = g.createImageData(512, 512), d = out.data, hedef = hex(KPAL[S.izole]);
  for(let i=0;i<512*512;i++){ const j = 4*i; if(!s[j+3]) continue;
    const es = s[j] === hedef[0] && s[j+1] === hedef[1] && s[j+2] === hedef[2];
    if(es){ d[j] = s[j]; d[j+1] = s[j+1]; d[j+2] = s[j+2]; d[j+3] = 255; } else { d[j] = 58; d[j+1] = 64; d[j+2] = 68; d[j+3] = 255; } }
  g.putImageData(out, 0, 0); renkli.set(anahtar, c); return c;
}
let KPAL = {};

/* ---- deniz ve hava ızgaraları ---- */
const IZ = {};
async function izgaraYukle(ad){ if(IZ[ad]) return IZ[ad];
  const img = new Image(); img.src = `veri/${ad}.png`; await img.decode();
  const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
  const g = c.getContext("2d", {willReadFrequently:true}); g.drawImage(img, 0, 0);
  return IZ[ad] = {w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data}; }
function ruzgarAl(lon, lat, ay){ const r = IZ.ruzgar; if(!r) return null; const b = D.dh.ruzgar;
  const x = (lon + 180)/360*b.w - 0.5, y = (90 - lat)/180*b.h - 0.5; return cift(r, x, y, ay, b.h, b.ofset, b.olcek, true); }
function akintiAl(lon, lat, ay){ const r = IZ.akinti; if(!r) return null; const b = D.dh.akinti;
  if(lat > b.kuzey || lat < b.guney) return null;
  const x = (lon + 180)/360*b.w - 0.5, y = (b.kuzey - lat)/(b.kuzey - b.guney)*b.h - 0.5; return cift(r, x, y, ay, b.h, b.ofset, b.olcek, false); }
function cift(r, x, y, ay, h, ofset, olcek, sarmal){   // çift doğrusal (u, v); veri yoksa null
  const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0; let u = 0, v = 0, w = 0;
  for(const [dx, dy, a] of [[0,0,(1-fx)*(1-fy)],[1,0,fx*(1-fy)],[0,1,(1-fx)*fy],[1,1,fx*fy]]){
    let xi = x0 + dx; const yi = Math.max(0, Math.min(h-1, y0 + dy));
    xi = ((xi % r.w) + r.w) % r.w; const j = 4*((ay*h + yi)*r.w + xi);
    if(!r.d[j+2]) continue; u += a*(r.d[j]/olcek - ofset); v += a*(r.d[j+1]/olcek - ofset); w += a; }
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
    let c3 = rampa(RAMPA.sicaklik, (s + 2)/34);
    if(buz > 15){ const f = Math.min(1, (buz - 15)/60); c3 = c3.map((v, k) => v*(1-f) + [226,234,240][k]*f); }
    out.data.set([c3[0], c3[1], c3[2], 255], 4*i); }
  g.putImageData(out, 0, 0); sstTuval.set(ay, c); return c; }

/* ---- vektörler ---- */
const VEK = {};
async function vektorYukle(ad){ if(VEK[ad]) return VEK[ad];
  const j = await (await fetch(`veri/${ad}.json`)).json();
  const olc = j.olcek || 100; delete j.olcek;
  const coz = p => { const a = new Float32Array(p.length); let x = 0, y = 0;
    for(let i=0;i<p.length;i+=2){ x += p[i]; y += p[i+1]; a[i] = x/olc; a[i+1] = y/olc; } return a; };
  const kut = a => { let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; for(let i=0;i<a.length;i+=2){ x0=Math.min(x0,a[i]); x1=Math.max(x1,a[i]); y0=Math.min(y0,a[i+1]); y1=Math.max(y1,a[i+1]); } return [x0,y0,x1,y1]; };
  for(const k in j) j[k] = j[k].map(o => { const p = coz(o.p); return {...o, p, kutu: kut(p)}; });
  cizIste(); return VEK[ad] = j; }
function yolCiz(g, p, kapat){ g.moveTo((p[0]+180)*V.k*dpr + V.ox*dpr, (90-p[1])*V.k*dpr + V.oy*dpr);
  for(let i=2;i<p.length;i+=2) g.lineTo((p[i]+180)*V.k*dpr + V.ox*dpr, (90-p[i+1])*V.k*dpr + V.oy*dpr); if(kapat) g.closePath(); }

/* ---- çizim ---- */
let istek = 0;
function cizIste(){ if(!istek) istek = requestAnimationFrame(() => { istek = 0; ciz(); }); }
function seviye(ust){ return Math.max(0, Math.min(ust, Math.ceil(Math.log2(V.k*dpr/(1024/360)) - 0.15))); }
// seyrek: en ince seviyede döşeme yalnız karada; olmayan yerde kaba seviye büyütülür
function dosemeleriCiz(kat, ust, al, seyrek){ const z = seviye(ust), n = 2**z, dd = 180/n, g = gorunen();
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(innerWidth, innerHeight);
  const x0 = Math.max(0, Math.floor((l0+180)/dd)), x1 = Math.min(2*n-1, Math.floor((l1+180)/dd));
  const y0 = Math.max(0, Math.floor((90-a1)/dd)), y1 = Math.min(n-1, Math.floor((90-a0)/dd));
  const boy = dd*V.k*dpr;
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){
    const sx = Math.floor(((x*dd)*V.k + V.ox)*dpr), sy = Math.floor(((y*dd)*V.k + V.oy)*dpr);
    const ex = Math.floor((((x+1)*dd)*V.k + V.ox)*dpr), ey = Math.floor((((y+1)*dd)*V.k + V.oy)*dpr);
    let c = al(z, x, y);
    if(c){ zx.drawImage(c, sx, sy, ex - sx, ey - sy); continue; }
    if(c === false && !seyrek) continue;
    // henüz yok: daha kaba seviyeden ilgili parça
    for(let zz=z-1; zz>=0; zz--){ const f = 2**(z-zz), px_ = Math.floor(x/f), py_ = Math.floor(y/f);
      const cc_ = al(zz, px_, py_, true); if(cc_ === false) break; if(!cc_) continue;
      const s = 512/f; zx.drawImage(cc_, (x%f)*s, (y%f)*s, s, s, sx, sy, ex - sx, ey - sy); break; } }
  return z;
}
const hamAl = kat => (z, x, y, eski) => { const o = doseme(kat, z, x, y); return o.durum === 1 ? o.img : o.durum === -1 ? false : null; };
function ciz(){
  const W = zc.width, H = zc.height;
  zx.setTransform(1, 0, 0, 1, 0, 0); zx.globalCompositeOperation = "source-over"; zx.globalAlpha = 1;
  zx.fillStyle = "#0b141a"; zx.fillRect(0, 0, W, H);
  zx.imageSmoothingEnabled = !S.piksel; zx.imageSmoothingQuality = "high";
  const zz = dosemeleriCiz("zemin", D.dizin.zemin.ust, hamAl("zemin"), true);
  let zKat = zz;
  const k = S.katman;
  if(k === "yasam" && D.yasam) zKat = dosemeleriCiz(yasamKat(), D.yasam.ust, hamAl(yasamKat()));
  if(k === "kop") zKat = dosemeleriCiz("kop", D.dizin.kop.ust, S.izole ? (z, x, y) => { const o = doseme("kop", z, x, y); if(o.durum === -1) return false; return izoleDoseme(z, x, y); } : hamAl("kop"));
  else if(k === "sicaklik" || k === "yagis" || k === "kar") zKat = dosemeleriCiz(k === "kar" ? "kar" : (k === "sicaklik" ? "t0" : "p0"), 3, (z, x, y) => renkliDoseme(k, z, x, y));
  else if(k === "dolasim"){ zx.fillStyle = "rgba(11,17,22,.45)"; zx.fillRect(0, 0, W, H);
    const s = sstAy(S.ay); if(s){ zx.imageSmoothingEnabled = !S.piksel;
      const [a, b] = ekranA(-180, 90); zx.drawImage(s, a*dpr, b*dpr, 360*V.k*dpr, 180*V.k*dpr); }
    zx.globalCompositeOperation = "destination-over"; zx.fillStyle = "#0b141a"; zx.fillRect(0, 0, W, H); zx.globalCompositeOperation = "source-over";
    // kara üstte koyu zemin: deniz sıcaklığı yalnız denizde
    zx.globalAlpha = 0.85; dosemeleriCiz("kop", 2, (z, x, y) => karaMaske(z, x, y)); zx.globalAlpha = 1; }
  if(S.kabartma){ zx.globalCompositeOperation = "soft-light"; zx.globalAlpha = k === "yukseklik" ? 1 : 0.9;
    dosemeleriCiz("golge", D.dizin.golge.ust, hamAl("golge"), true); zx.globalCompositeOperation = "source-over"; zx.globalAlpha = 1; }
  cizgiCiz(); olcekCubugu(); cozunurlukYaz(Math.max(zz, zKat));
}
function karaMaske(z, x, y){ const a = `karam|${z}/${x}_${y}`; if(renkli.has(a)) return renkli.get(a);
  const o = doseme("kop", z, x, y); if(o.durum === -1) return false; if(o.durum !== 1) return null;
  const s = pikseller(o.img), c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d"), out = g.createImageData(512, 512);
  for(let i=0;i<512*512;i++) if(s[4*i+3]) out.data.set([30, 36, 40, 255], 4*i);
  g.putImageData(out, 0, 0); renkli.set(a, c); return c; }

function cizgiCiz(){ const g = cx; g.setTransform(1,0,0,1,0,0); g.clearRect(0, 0, cc.width, cc.height);
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(innerWidth, innerHeight);
  const gor = b => !(b[2] < l0 || b[0] > l1 || b[3] < a0 || b[1] > a1);
  const kmpx = 111.32/V.k;                       // ekranda bir CSS pikselin km'si (ekvator)
  if(S.buz && VEK.buz && (S.katman === "kar" || S.katman === "kop" || S.katman === "yukseklik" || S.katman === "yasam")){
    g.fillStyle = S.katman === "kop" ? "rgba(236,242,246,.0)" : "rgba(236,242,246,.55)";
    if(S.katman !== "kop"){ g.beginPath(); for(const o of VEK.buz.buz) if(gor(o.kutu)) yolCiz(g, o.p, true); g.fill("evenodd"); } }
  if(S.su && VEK.su){
    const enKademe = kmpx > 25 ? 3 : kmpx > 12 ? 5 : kmpx > 5 ? 7 : kmpx > 2 ? 9 : 12;
    g.fillStyle = "#1b3640"; g.strokeStyle = "rgba(120,170,185,.55)"; g.lineWidth = dpr*0.8;
    g.beginPath(); for(const o of VEK.su.goller) if(o.k <= enKademe + 1 && gor(o.kutu)) yolCiz(g, o.p, true); g.fill("evenodd"); g.stroke();
    g.lineJoin = g.lineCap = "round";
    for(let kd=0; kd<=enKademe; kd++){ g.beginPath(); let var2 = false;
      for(const o of VEK.su.nehirler) if(o.k === kd && gor(o.kutu)){ yolCiz(g, o.p, false); var2 = true; }
      if(!var2) continue;
      g.strokeStyle = S.katman === "kop" ? "rgba(20,60,80,.75)" : "rgba(126,178,196,.8)";
      g.lineWidth = dpr*Math.max(0.5, 1.9 - kd*0.15)*Math.min(1, 0.35 + V.k/40); g.stroke(); } }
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
  etiketKutu = [];
  if(S.ad && ETIKET) etiketCiz(g, l0, l1, a0, a1);
  if(S.ad) idariAdCiz(g, idari);
  if(isaret){ const [a, b] = ekranA(isaret[0], isaret[1]); g.strokeStyle = "#d2a45c"; g.lineWidth = 2*dpr;
    g.beginPath(); g.arc(a*dpr, b*dpr, 7*dpr, 0, 2*Math.PI); g.stroke();
    if(aranan && aranan.lon === isaret[0] && aranan.lat === isaret[1]) yaziCiz(g, aranan.ad, a*dpr + 11*dpr, b*dpr + 4*dpr, 13, "#f0d8a8", 600); }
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
    if(sy < 96 || sy > gg.h - 6 || sx > gg.w - 20 || (aranan && aranan.ad === ad)) continue;   // başlığın ve panelin altına yazma
    g.font = `${bas ? 600 : 500} ${boy*dpr}px sans-serif`; const w = g.measureText(ad).width/dpr + 8;
    const k = [sx - 8, sy - boy - 6, sx + w + 6, sy + 8];   // aralarında boşluk kalsın
    if(kutular.some(b => !(k[2] < b[0] || k[0] > b[2] || k[3] < b[1] || k[1] > b[3]))) continue;
    kutular.push(k);
    g.fillStyle = "rgba(8,12,15,.8)"; g.fillRect(sx*dpr - 2.5*dpr, sy*dpr - 2.5*dpr, 5*dpr, 5*dpr);
    g.fillStyle = bas ? "#f3e6c8" : "#e8e4da"; g.fillRect(sx*dpr - 1.5*dpr, sy*dpr - 1.5*dpr, 3*dpr, 3*dpr);
    yaziCiz(g, ad, sx*dpr + 5*dpr, sy*dpr + 4*dpr, boy, bas ? "#f3e6c8" : "#e8e4da", bas ? 600 : 500);
    if(++n > 260) break; } }

/* ---- idari sınırlar (il, ilçe) ---- */
let IDARI = null, etiketKutu = [];
const idariOnbellek = new Map();
const IDARI_K = {1: 9, 2: 55};                     // bu ölçekten (V.k) yakında çizilir
function idariDoseme(kad, x, y){ const a = kad + "/" + x + "_" + y; let o = idariOnbellek.get(a); if(o) return o;
  o = {hazir:false, f:[], c:[]}; idariOnbellek.set(a, o);
  if(!IDARI[kad].set.has(x + "_" + y)){ o.hazir = true; o.soz = Promise.resolve(o); return o; }
  o.soz = fetch(`veri/idari/${a}.json`).then(r => r.json()).then(d => { const s = 1/d.q, sc = 1/d.o;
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
  const sonuc = [];
  for(const kad of [2, 1]){ const n = 2**IDARI[kad].z, dd = 180/n, x = Math.floor((lon+180)/dd), y = Math.floor((90-lat)/dd);
    const d = await idariDoseme(kad, Math.min(2*n-1, x), Math.min(n-1, y)).soz;
    const f = d.f.find(f => icinde(f, lon, lat)); sonuc.push(f || null); }
  return sonuc; }   // [ilçe, il]
function idariCiz(g, gor){ if(!IDARI) return [];
  const [l0, a1] = ekranDen(0, 0), [l1, a0] = ekranDen(innerWidth, innerHeight), cizilen = [];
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
    const [sx, sy] = ekranA(f.lp[0], f.lp[1]); if(sy < 96 || sy > gg.h - 6 || sx < 4 || sx > gg.w - 20) continue;
    const alan = (f.b[2] - f.b[0])*(f.b[3] - f.b[1])*V.k*V.k; if(alan < (kad === 1 ? 2500 : 1800)) continue;   // ekranda küçük birime yazma
    const s = kad === 1 ? f.ad.toLocaleUpperCase("tr") : f.ad, boy = kad === 1 ? 10.5 : 10.5;
    g.font = `${kad === 1 ? 600 : 500} ${boy*dpr}px sans-serif`; if(kad === 1) g.letterSpacing = 1.2*dpr + "px";
    const w = g.measureText(s).width/dpr, k = [sx - w/2 - 6, sy - boy - 4, sx + w/2 + 6, sy + 6];
    if(etiketKutu.some(b => !(k[2] < b[0] || k[0] > b[2] || k[3] < b[1] || k[1] > b[3]))){ g.letterSpacing = "0px"; continue; }
    etiketKutu.push(k); g.textAlign = "center";
    yaziCiz(g, s, sx*dpr, sy*dpr, boy, kad === 1 ? "#dedad2" : "#c4c0b8", kad === 1 ? 600 : 500);
    g.textAlign = "start"; g.letterSpacing = "0px"; } }

/* ---- yaşanabilirlik (gercek/uret/yasanabilirlik.py: Dünyam'ın modeli, gerçek veriyle) ---- */
const yasamKat = () => S.yasamKiyi === "dar" ? "yasamd" : "yasam";
async function yasamSatiri(lon, lat){ if(!D.yasam) return "";
  const on = S.yasamKiyi === "dar" ? "yvd" : "yv", kz = D.yasam.kart_z;
  const px = await Promise.all([0, 1, 2, 3, 4].map(i => pikselOku(on + i, lon, lat, kz)));
  const pp = D.dizin[S.yasamKiyi === "dar" ? "ypd" : "yp"] ? await pikselOku(S.yasamKiyi === "dar" ? "ypd" : "yp", lon, lat, D.yasam.puan_z) : null;
  if(pp && pp[3]){ if(!pp[0]) return ""; px[0] = [pp[0], pp[1], px[0] ? px[0][2] : 0, 255]; }   // sınıf ve puan haritanın seviyesinden
  if(!px[0] || !px[0][3] || !px[1]) return "";
  const kod = px[0][0] & 15, c = D.yasam.siniflar[kod]; if(!c) return "";
  if(kod === 7) return `<div class="k-bk"><b>Yaşanabilirlik</b> ${c.ad} · ${c.ne}</div>`;
  const f = [px[0][2]/250]; for(let i=1;i<=3;i++) f.push(px[i][0]/250, px[i][1]/250, px[i][2]/250); f.push(px[4][0]/250);   // etkenler × 250 (1/50 adım)
  const E = D.yasam.etkenler, yuz = v => "%" + Math.round(v*100), puan = Math.round(px[0][1]/2.5);
  const sirali = E.map((e, i) => ({ad:e.ad, v:f[i]})).sort((a, b) => a.v - b.v);
  const zayif = sirali.filter(e => e.v < 0.75), iyi = sirali.filter(e => e.v >= 0.75);
  return `<div class="k-bk"><b>Yaşanabilirlik</b> ${c.ad} · ${puan}/100 <small>${c.ne}</small></div>`
    + (zayif.length ? `<div class="k-bk"><b>Zayıf yönler</b> ${zayif.map(e => `${e.ad} ${yuz(e.v)}`).join(" · ")}</div>` : "")
    + (iyi.length ? `<div class="k-bk"><b>İyi yönler</b> ${iyi.map(e => `${e.ad} ${yuz(e.v)}`).join(" · ")}${(px[0][0] >> 4) & 1 ? " · nehir ya da göl kıyısı: su erişimi var" : ""}</div>` : ""); }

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
    : `<p class="not">Dizinde yok.</p>`;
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
  $("#sayfa-ara").hidden = true; $("#ara-kutu").blur();
  const g = gorunen(), ust = 80, alt = 20;
  let k;
  if(kutu && (kutu[2] - kutu[0] > 0.02 || kutu[3] - kutu[1] > 0.02)){
    const gw = Math.max(0.05, kutu[2] - kutu[0]), gh = Math.max(0.05, kutu[3] - kutu[1]);
    k = Math.min((g.w - 40)/gw, (g.h - ust - alt - 260)/gh); }
  else k = /doruk|peak|volcano/.test(tip) ? 260 : /şehir|başkent|city|town/.test(tip) ? 160 : 400;
  k = Math.max(4, Math.min(k, 600));
  const hedef = {k, lon, lat}, bas = {k: V.k, lon: ekranDen(g.w/2, g.h/2)[0], lat: ekranDen(g.w/2, g.h/2)[1]}, t0 = performance.now(), sure = 700;
  aranan = {ad, lon, lat}; isaret = null; $("#kart").hidden = true;
  const adim = now => { let t = Math.min(1, (now - t0)/sure); t = t < .5 ? 2*t*t : 1 - (-2*t + 2)**2/2;
    V.k = Math.exp(Math.log(bas.k) + (Math.log(hedef.k) - Math.log(bas.k))*t);
    const clon = bas.lon + (hedef.lon - bas.lon)*t, clat = bas.lat + (hedef.lat - bas.lat)*t;
    const gg = gorunen(); V.ox = gg.w/2 - (clon + 180)*V.k; V.oy = (gg.h - 260)/2 + 40 - (90 - clat)*V.k; sinirla(); cizIste();
    if(t < 1) requestAnimationFrame(adim);
    else { const [x, y] = ekranA(lon, lat); kartAc(x, y).then(() => { aranan = {ad, lon: isaret[0], lat: isaret[1]}; cizIste(); }); } };
  requestAnimationFrame(adim); }
$("#ara-ac").onclick = () => { sayfaAc("#sayfa-ara"); yerYukle().then(aramaYaz); setTimeout(() => $("#ara-kutu").focus(), 50); };
$("#ara-kutu").addEventListener("input", aramaYaz);
$("#ara-form").onsubmit = e => { e.preventDefault(); osmAra(); };
$("#ara-osm").onclick = osmAra;

function olcekCubugu(){ const g = gorunen(); const [, lat] = ekranDen(g.w/2, g.h/2);
  const kmPx = 111.32*Math.cos(lat*DEG)/V.k; const hedef = kmPx*110;
  const adim = [1,2,5,10,20,50,100,200,500,1000,2000,5000].find(a => a >= hedef*0.5) || 5000;
  const el = $("#olcekcubugu"); el.querySelector("i").style.width = (adim/kmPx) + "px";
  el.querySelector("span").textContent = adim.toLocaleString("tr-TR") + " km"; }
function cozunurlukYaz(z){ const g = gorunen(); const [, lat] = ekranDen(g.w/2, g.h/2);
  const km = 180/(512*2**z)*111.32, kmc = km*Math.cos(lat*DEG);
  $("#cozunurluk-not").textContent = `Şu an çizilen en ince seviye z${z}: bir piksel ekvatorda ${virgul(km.toFixed(km < 10 ? 1 : 0))} km, ekran ortasının enleminde ${virgul(kmc.toFixed(1))} × ${virgul(km.toFixed(1))} km (${virgul((km*kmc).toFixed(km*kmc < 10 ? 1 : 0))} km²). En ince seviyeler: Köppen z5 (~1,2 km), zemin, kabartma ve yükseklik z5 karada (~1,2 km; denizde z4, ~2,4 km), sıcaklık, yağış ve kar z3 (~4,9 km).`; }

/* ---- parçacıklar (rüzgâr, akıntı) ---- */
let parc = [], animasyon = 0;
function parcacikBaslat(){ cancelAnimationFrame(animasyon); px.setTransform(1,0,0,1,0,0); px.clearRect(0, 0, pc.width, pc.height);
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

/* ---- etkileşim ---- */
const dokunus = new Map(); let surukle = null, isaret = null, tiklama = null;
zc.addEventListener("pointerdown", e => { zc.setPointerCapture(e.pointerId); dokunus.set(e.pointerId, [e.clientX, e.clientY]);
  if(dokunus.size === 1){ surukle = {x: e.clientX, y: e.clientY, ox: V.ox, oy: V.oy, t: Date.now(), hareket: 0}; }
  else surukle = null; });
zc.addEventListener("pointermove", e => { if(!dokunus.has(e.pointerId)) return; const once = dokunus.get(e.pointerId); dokunus.set(e.pointerId, [e.clientX, e.clientY]);
  if(dokunus.size === 2){ const [a, b] = [...dokunus.values()]; const eski = [...dokunus.entries()].map(([id, v]) => id === e.pointerId ? once : v);
    const d0 = Math.hypot(eski[0][0]-eski[1][0], eski[0][1]-eski[1][1]), d1 = Math.hypot(a[0]-b[0], a[1]-b[1]);
    const mx = (a[0]+b[0])/2, my = (a[1]+b[1])/2, mx0 = (eski[0][0]+eski[1][0])/2, my0 = (eski[0][1]+eski[1][1])/2;
    if(d0 > 0) yakinlas(d1/d0, mx0, my0, mx - mx0, my - my0); return; }
  if(surukle){ surukle.hareket += Math.abs(e.movementX || 0) + Math.abs(e.movementY || 0);
    V.ox = surukle.ox + e.clientX - surukle.x; V.oy = surukle.oy + e.clientY - surukle.y; sinirla(); cizIste(); parcSifirla(); } });
const birak = e => { if(!dokunus.has(e.pointerId)) return; dokunus.delete(e.pointerId);
  if(surukle && dokunus.size === 0){ const d = Math.hypot(e.clientX - surukle.x, e.clientY - surukle.y);
    if(d < 6 && Date.now() - surukle.t < 400){ const simdi = Date.now();
      if(tiklama && simdi - tiklama.t < 300 && Math.hypot(e.clientX - tiklama.x, e.clientY - tiklama.y) < 30){ clearTimeout(tiklama.zaman); tiklama = null; yakinlas(2, e.clientX, e.clientY, 0, 0); }
      else { const x = e.clientX, y = e.clientY; tiklama = {t: simdi, x, y, zaman: setTimeout(() => { tiklama = null; kartAc(x, y); }, 260)}; } } }
  surukle = null; };
zc.addEventListener("pointerup", birak); zc.addEventListener("pointercancel", birak);
zc.addEventListener("wheel", e => { e.preventDefault(); yakinlas(Math.exp(-e.deltaY*0.0015), e.clientX, e.clientY, 0, 0); }, {passive:false});
function yakinlas(f, mx, my, dx, dy){ const k0 = V.k; V.k = Math.max(0.5, Math.min(2600, V.k*f)); const r = V.k/k0;
  V.ox = mx - (mx - V.ox)*r + dx; V.oy = my - (my - V.oy)*r + dy; sinirla(); cizIste(); parcSifirla(); }
let parcZaman = 0;
function parcSifirla(){ if(S.katman !== "dolasim") return; px.setTransform(1,0,0,1,0,0); px.clearRect(0, 0, pc.width, pc.height);
  clearTimeout(parcZaman); parcZaman = setTimeout(() => { for(const p of parc) Object.assign(p, yeniParcacik()); }, 80); }

/* ---- kart ---- */
async function pikselOku(kat, lon, lat, zIst){ const d = D.dizin[kat]; if(!d) return null; const z = Math.min(zIst ?? d.ust, d.ust), n = 2**z, dd = 180/n;
  const x = Math.floor((lon+180)/dd), y = Math.floor((90-lat)/dd); if(x < 0 || y < 0 || x >= 2*n || y >= n) return null;
  const img = await dosemeSoz(kat, z, x, y); if(!img) return null;
  const ix = Math.min(511, Math.floor(((lon+180)/dd - x)*512)), iy = Math.min(511, Math.floor(((90-lat)/dd - y)*512));
  tuval512.clearRect(0, 0, 1, 1); tuval512.drawImage(img, ix, iy, 1, 1, 0, 0, 1, 1); return tuval512.getImageData(0, 0, 1, 1).data; }
const konumYaz = (lon, lat) => virgul(`${Math.abs(lat).toFixed(2)}°${lat >= 0 ? "K" : "G"} ${Math.abs(lon).toFixed(2)}°${lon >= 0 ? "D" : "B"}`);
async function kartAc(sx, sy){ const [lon, lat] = ekranDen(sx, sy); if(lat > 90 || lat < -90 || lon < -180 || lon > 180) return;
  isaret = [lon, lat]; cizIste(); const el = $("#kart-icerik"); $("#kart").hidden = false; el.innerHTML = `<div class="k-satir">${konumYaz(lon, lat)}</div>`;
  let yk = await pikselOku("yuk", lon, lat); if(!yk || !(yk[2] & 128)) yk = await pikselOku("yuk", lon, lat, 2);   // ince seviye yalnız karada
  const yuk = yk ? (yk[0]*256 + yk[1] - D.zemin.yuk_ofset) : null;
  const kara = yk ? (yk[2] & 128) && !(yk[2] & 64) : false, gol = yk ? !!(yk[2] & 64) : false;
  const tp = await Promise.all(["t0","t1","t2","t3","p0","p1","p2","p3"].map(k => pikselOku(k, lon, lat)));
  const T = [], P = []; let veri = true;
  for(let q=0;q<4;q++) for(let c=0;c<3;c++){ const t = tp[q], p = tp[4+q]; if(!t || !t[3] || !t[c]){ veri = false; break; } T.push(t[c]/2 - 60); P.push(((p[c]-1)/5.68)**2); }
  if(isaret[0] !== lon || isaret[1] !== lat) return;
  if(kara && veri){ const kp = await pikselOku("kop", lon, lat); let ad = null;
    if(kp && kp[3]) for(const [k, c] of Object.entries(KPAL)){ const h = hex(c); if(h[0] === kp[0] && h[1] === kp[1] && h[2] === kp[2]){ ad = k; break; } }
    const kr = await pikselOku("kar", lon, lat); const ortu = kr ? (kr[0] | ((kr[1] & 15) << 8)) : 0, kalici = kr ? !!(kr[2] & 2) : false;
    const yil = T.reduce((a, b) => a + b, 0)/12, pyil = P.reduce((a, b) => a + b, 0), sicak = T.indexOf(Math.max(...T)), soguk = T.indexOf(Math.min(...T)), r = v => eksi(Math.round(v));
    const [ilce, il] = await idariBul(lon, lat);
    const yasamH = S.katman === "yasam" ? await yasamSatiri(lon, lat) : "";
    const yerAdi = [ilce && ilce.ad, il && il.ad, (il || ilce) && (il || ilce).ulke].filter((v, i, a) => v && a.indexOf(v) === i);
    if(isaret[0] !== lon || isaret[1] !== lat) return;
    let kar = ""; const n = [...Array(12).keys()].filter(m => ortu >> m & 1);
    if(kalici) kar = `<div class="k-satir"><b>Kar:</b> kalıcı (hiç erimiyor, buzul)</div>`;
    else if(n.length) kar = `<div class="k-satir"><b>Kar örtüsü:</b> ${n.length} ay (${n.map(m => AYLAR[m].slice(0,3)).join(", ")})</div>`;
    el.innerHTML = `<div class="k-ust"><i style="background:${KPAL[ad] || "#888"}"></i><div><h3>${KNAME[ad] || "—"}</h3>`
      + `<small><b>${ad || ""}</b>${konumYaz(lon, lat)}${yuk !== null ? " · " + Math.round(yuk).toLocaleString("tr-TR") + " m" : ""}</small></div></div>`
      + `<div class="k-sayilar"><div><em>${r(yil)}°</em><span>ortalama</span></div><div><em>${r(T[sicak])}°</em><span>${AYLAR[sicak]}</span></div>`
      + `<div><em>${r(T[soguk])}°</em><span>${AYLAR[soguk]}</span></div><div><em>${Math.round(pyil).toLocaleString("tr-TR")}</em><span>mm/yıl</span></div></div>`
      + (yerAdi.length ? `<div class="k-satir"><b>Yer:</b> ${yerAdi.map(esc).join(", ")}</div>` : "")
      + yasamH + klimagram(T, P, S.ay, ortu) + kar
      + `<div class="k-alt"><span>Sınıf: Beck vd. 1991-2020 (1 km)</span><span>İklim: WorldClim 1970-2000 (4,6 km)</span></div>`;
    return; }
  // deniz (ya da veri dışı kara: buz örtüsü)
  await Promise.all(["deniz","akinti","ruzgar"].map(izgaraYukle));
  const ay = S.ay < 0 ? new Date().getMonth() : S.ay;
  const dz = [...Array(12).keys()].map(m => denizAl(lon, lat, m)); const ak = akintiAl(lon, lat, ay), rz = ruzgarAl(lon, lat, ay);
  let h = `<div class="k-ust"><i style="background:${gol ? "#1b3640" : "#11232c"}"></i><div><h3 class="k-deniz">${gol ? "Göl" : kara ? "Kara" : "Deniz"}</h3><small>${konumYaz(lon, lat)}${yuk !== null ? " · " + (yuk < 0 ? "derinlik " + Math.round(-yuk).toLocaleString("tr-TR") + " m" : Math.round(yuk).toLocaleString("tr-TR") + " m") : ""}</small></div></div>`;
  if(dz.some(Boolean)){ const s = dz.map(o => o ? o.sst : null), gecerli = s.filter(v => v !== null);
    const mx = Math.max(...gecerli), mn = Math.min(...gecerli), buzAy = dz.map((o, m) => o && o.buz > 15 ? m : -1).filter(m => m >= 0);
    h += `<div class="k-sayilar"><div><em>${eksi(Math.round(gecerli.reduce((a,b)=>a+b,0)/gecerli.length))}°</em><span>su ort.</span></div><div><em>${eksi(Math.round(mx))}°</em><span>${AYLAR[s.indexOf(mx)]}</span></div><div><em>${eksi(Math.round(mn))}°</em><span>${AYLAR[s.indexOf(mn)]}</span></div><div><em>${buzAy.length}</em><span>buzlu ay</span></div></div>`;
    h += `<div class="k-serit">${dz.map((o, m) => `<div${m === S.ay ? ' class="sec"' : ""}>${AY_HARF[m]}<i>${o ? eksi(Math.round(o.sst)) : "–"}</i></div>`).join("")}</div>`; }
  if(rz){ const hz = Math.hypot(...rz); h += `<div class="k-satir"><b>Rüzgâr (${AYLAR[ay]}):</b> ${nereden(rz[0], rz[1])} ${virgul(hz.toFixed(1))} m/s, Beaufort ${bofor(hz)}</div>`; }
  if(ak){ const hz = Math.hypot(...ak); h += `<div class="k-satir"><b>Akıntı (${AYLAR[ay]}):</b> ${yone(ak[0], ak[1])} ${virgul((hz*100).toFixed(0))} cm/s</div>`; }
  h += `<div class="k-alt"><span>Su: OISST 1991-2020</span><span>Akıntı: GDP şamandıraları</span></div>`;
  if(isaret[0] === lon && isaret[1] === lat) el.innerHTML = h;
}
function klimagram(T, P, secili, ortuAy = 0){
  const w = 330, h = 92, sol = 28, sag = 34, ust = 6, alt = 16, iw = w-sol-sag, ih = h-ust-alt;
  const guzel = v => { for(const x of [10,20,25,50,100,150,200,250,300,400,500,750,1000,1500,2000,3000]) if(v <= x) return x; return Math.ceil(v/1000)*1000; };
  const pm = guzel(Math.max(40, ...P)), t0 = Math.floor((Math.min(...T)-1)/5)*5, t1 = Math.ceil((Math.max(...T)+1)/5)*5;
  const X = i => sol + (i+0.5)*iw/12, Yt = t => ust + (t1-t)/(t1-t0)*ih, bw = iw/12*0.58;
  let s = `<svg class="klimagram" viewBox="0 0 ${w} ${h}" role="img" aria-label="Aylık sıcaklık ve yağış">`;
  for(const t of [t0, t1]) s += `<line x1="${sol}" x2="${w-sag}" y1="${Yt(t)}" y2="${Yt(t)}" stroke="rgba(214,205,186,.10)"/>`;
  if(t0 < 0 && t1 > 0) s += `<line x1="${sol}" x2="${w-sag}" y1="${Yt(0)}" y2="${Yt(0)}" stroke="rgba(214,205,186,.28)" stroke-dasharray="2 3"/>`;
  P.forEach((p,i) => { const bh = p/pm*ih;
    s += `<rect x="${(X(i)-bw/2).toFixed(1)}" y="${(ust+ih-bh).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(bh,0.5).toFixed(1)}" fill="#3f7f8c" fill-opacity="${i===secili?1:.72}"${i===secili?' stroke="#d2a45c" stroke-width="1.2"':""}/>`; });
  for(let i=0;i<12;i++) if(ortuAy>>i & 1) s += `<rect x="${(X(i)-iw/24).toFixed(1)}" y="${ust+ih+1}" width="${(iw/12).toFixed(1)}" height="2" fill="#e8eef3" fill-opacity=".7"/>`;
  s += `<polyline fill="none" stroke="#d2a45c" stroke-width="1.7" stroke-linejoin="round" points="${T.map((t,i)=>`${X(i).toFixed(1)},${Yt(t).toFixed(1)}`).join(" ")}"/>`;
  T.forEach((t,i) => { s += `<circle cx="${X(i).toFixed(1)}" cy="${Yt(t).toFixed(1)}" r="${i===secili?3:1.8}" fill="#d2a45c"/>`; });
  s += `<text x="${sol-5}" y="${Yt(t1)+3}" text-anchor="end">${eksi(t1)}°</text><text x="${sol-5}" y="${Yt(t0)+3}" text-anchor="end">${eksi(t0)}°</text>`;
  s += `<text x="${w-sag+5}" y="${ust+3}">${pm}</text><text x="${w-sag+5}" y="${ust+ih+3}">0</text>`;
  AY_HARF.forEach((a,i) => { s += `<text x="${X(i).toFixed(1)}" y="${h-4}" text-anchor="middle"${i===secili?' style="fill:#e4dfd3"':""}>${a}</text>`; });
  return s + `</svg>`; }

/* ---- arayüz ---- */
function olcekHtml(dur, etiket, birim){ return `<div class="olcek"><div class="serit" style="background:linear-gradient(to right,${dur.join(",")})"></div>`
  + `<div class="etiketler">${etiket.map(([t, s]) => `<span style="left:${t*100}%">${s}</span>`).join("")}</div>${birim ? `<div class="birim" style="font-size:11px">${birim}</div>` : ""}</div>`; }
function aciklamaYaz(){ const el = $("#aciklama"), k = S.katman, yil = S.ay < 0;
  if(k === "kop"){ const pay = D.kop.pay, g = {A:0,B:0,C:0,D:0,E:0}; for(const [a, v] of Object.entries(pay)) g[a[0]] += v;
    el.innerHTML = (S.izole ? `<div class="izole"><span>Yalnız <b>${S.izole}</b>: ${KNAME[S.izole]} (%${virgul(pay[S.izole].toFixed(1))})</span><button id="izole-kapat">Hepsi</button></div>` : "")
      + `<button class="gruplar" id="siniflar-ac"><span class="cubuk">${Object.entries(g).map(([a, v]) => `<i style="width:${v}%;background:${GRUP_RENK[a]}"></i>`).join("")}</span><span class="ok">Sınıflar</span></button>`
      + `<div class="gruplar-etiket">${Object.entries(g).map(([a, v]) => `<span>${GRUP[a]} <b>%${Math.round(v)}</b></span>`).join("")}</div>`;
    $("#siniflar-ac").onclick = () => sayfaAc("#sayfa-siniflar"); const ik = $("#izole-kapat"); if(ik) ik.onclick = () => { S.izole = null; arayuz(); }; }
  else if(k === "sicaklik") el.innerHTML = yil ? olcekHtml(RAMPA.sicaklik, [[0,"−30°"],[.5,"0°"],[1,"30°"]], "yıllık ortalama, WorldClim 1970-2000")
    : olcekHtml(RAMPA.sicaklik, [[0,"−40°"],[.25,"−20°"],[.5,"0°"],[.75,"20°"],[1,"40°"]], AYLAR[S.ay] + " ortalaması");
  else if(k === "yagis") el.innerHTML = yil ? olcekHtml(RAMPA.yagis, [[0,"0"],[Math.sqrt(250/4000),"250"],[Math.sqrt(1000/4000),"1000"],[1,"4000 mm"]], "yıllık toplam")
    : olcekHtml(RAMPA.yagis, [[0,"0"],[Math.sqrt(25/500),"25"],[Math.sqrt(100/500),"100"],[1,"500 mm"]], AYLAR[S.ay] + " toplamı");
  else if(k === "kar") el.innerHTML = yil ? olcekHtml(["#343a3e", ...RAMPA.kar], [[0,"karsız"],[.5,"6 ay"],[1,"12 ay, kalıcı"]], "kar örtüsünün sürdüğü ay sayısı; aylık sıcaklık ve yağıştan Dünyam'ın kar modeliyle")
    : `<div class="dol-not"><span><i style="background:#e8eef3;height:8px"></i>${AYLAR[S.ay]} ortasında kar örtüsü</span><span><i style="background:#343a3e;height:8px"></i>örtü yok</span></div>`;
  else if(k === "dolasim") el.innerHTML = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup"><button role="radio" data-akim="ruzgar" aria-checked="${S.akim === "ruzgar"}">Rüzgâr</button><button role="radio" data-akim="akinti" aria-checked="${S.akim === "akinti"}">Akıntı</button></div></div>`
    + olcekHtml(RAMPA.sicaklik, [[0,"−2°"],[.5,"15°"],[1,"32°"]], "deniz yüzeyi sıcaklığı; beyaz: deniz buzu" + (yil ? " (yıllık; parçacıklar bu ayın)" : ""));
  else if(k === "yasam" && D.yasam){ const pk = S.yasamKiyi === "dar" ? "pay_dar" : "pay";
    el.innerHTML = `<div class="dol-ust"><div class="secim kucuk" role="radiogroup" aria-label="Nehir çevresi">`
      + [["genis","Geniş, yumuşak"],["dar","Nehrin yanı"]].map(([a, t]) => `<button role="radio" data-yasamkiyi="${a}" aria-checked="${S.yasamKiyi === a}">${t}</button>`).join("") + `</div></div>`
      + `<div class="dol-not">` + Object.values(D.yasam.siniflar).filter(c => c[pk] >= 0.005).map(c =>
        `<span><i style="background:rgb(${c.renk.join(",")});height:8px"></i>${c.ad} <b>%${Math.round(c[pk]*100)}</b></span>`).join("") + `</div>`;
    el.querySelectorAll("[data-yasamkiyi]").forEach(b => b.onclick = () => { S.yasamKiyi = b.dataset.yasamkiyi; kaydet(); arayuz(); }); }
  else if(k === "yukseklik") el.innerHTML = olcekHtml(ARAZI_DURAK.map(d => d[1]), [[0,"0"],[.25,"500"],[.5,"1500"],[.75,"3500"],[1,"6000 m"]], "")
    + olcekHtml(["#224d52","#0f252f","#070f16"], [[0,"0"],[.5,"~400"],[1,"6000 m"]], "deniz derinliği; ETOPO 2022, karada ~1,2 km'ye kadar");
  el.querySelectorAll("[data-akim]").forEach(b => b.onclick = () => { S.akim = b.dataset.akim; aciklamaYaz(); parcacikBaslat(); });
}
function arayuz(){
  $("#cipler").innerHTML = KATMANLAR[S.g].map(([k, a]) => `<button role="tab" data-k="${k}" aria-selected="${S.katman === k}">${a}</button>`).join("");
  $("#cipler").querySelectorAll("button").forEach(b => b.onclick = () => { S.katman = b.dataset.k; S.son[S.g] = S.katman; arayuz(); });
  document.querySelectorAll("#sekmeler button").forEach(b => { b.setAttribute("aria-selected", b.dataset.g === S.g);
    b.onclick = () => { S.g = b.dataset.g; S.katman = S.son[S.g]; arayuz(); }; });
  const aylik = ["sicaklik","yagis","kar","dolasim"].includes(S.katman);
  $("#donem").hidden = !aylik;
  $("#donem").innerHTML = `<button role="radio" data-ay="-1" aria-checked="${S.ay < 0}">Yıl</button>` + AY_HARF.map((a, i) => `<button role="radio" data-ay="${i}" aria-checked="${S.ay === i}">${a}</button>`).join("");
  $("#donem").querySelectorAll("button").forEach(b => b.onclick = () => { S.ay = +b.dataset.ay; arayuz(); });
  $("#altbaslik").textContent = ALTBASLIK[S.katman] + (aylik ? " · " + (S.ay < 0 ? "yıllık" : AYLAR[S.ay]) : "");
  aciklamaYaz(); boyutla();
  if(S.katman === "dolasim") Promise.all(["deniz","akinti","ruzgar"].map(izgaraYukle)).then(() => { sstTuval.clear(); cizIste(); parcacikBaslat(); });
  else parcacikBaslat();
  if(!$("#kart").hidden && isaret){ const [a, b] = ekranA(...isaret); kartAc(a, b); }
}
function sayfaAc(s){ $(s).hidden = false; }
document.querySelectorAll("[data-kapat]").forEach(b => b.onclick = () => b.closest(".sayfa").hidden = true);
$("#kart-kapat").onclick = () => { $("#kart").hidden = true; isaret = null; cizIste(); };
$("#menu").onclick = () => sayfaAc("#sayfa-ayar");
$("#sigdir").onclick = sigdir;
for(const [id, a] of [["#ay-kabartma","kabartma"],["#ay-su","su"],["#ay-buz","buz"],["#ay-sinir","sinir"],["#ay-piksel","piksel"],["#ay-ad","ad"]]){
  const el = $(id); el.checked = S[a]; el.onchange = () => { S[a] = el.checked; kaydet();
    if(a === "sinir" && S.sinir) vektorYukle("sinir"); cizIste(); }; }
function sinifListesi(){ const pay = D.kop.pay; let h = "";
  for(const g of "ABCDE"){ const kod = Object.keys(pay).filter(k => k[0] === g && pay[k] > 0); const top = kod.reduce((a, k) => a + pay[k], 0);
    h += `<div class="grup"><h4>${GRUP[g]}<span>%${virgul(top.toFixed(1))}</span></h4>`;
    for(const k of kod) h += `<button class="satir" data-sinif="${k}" aria-pressed="${S.izole === k}"><i style="background:${KPAL[k]}"></i><span class="kod">${k}</span><span class="ad">${KNAME[k]}</span><span class="pay">%${virgul(pay[k].toFixed(1))}</span></button>`;
    h += `</div>`; }
  $("#sinif-listesi").innerHTML = h;
  $("#sinif-listesi").querySelectorAll(".satir").forEach(b => b.onclick = () => { S.izole = S.izole === b.dataset.sinif ? null : b.dataset.sinif;
    $("#sayfa-siniflar").hidden = true; S.g = "iklim"; S.katman = "kop"; arayuz(); sinifListesi(); }); }
function kaynaklarYaz(){ const k = [
  ["Köppen-Geiger sınıfları", "Beck vd. 2023, Scientific Data 10, 724; 1991-2020, 1 km", "https://www.nature.com/articles/s41597-023-02549-6"],
  ["Yükseklik ve deniz tabanı", "ETOPO 2022, 60 yay saniyesi, yüzey yüksekliği (NOAA NCEI)", "https://www.ncei.noaa.gov/products/etopo-global-relief-model"],
  ["Aylık sıcaklık ve yağış", "WorldClim 2.1, 1970-2000, 2,5 yay dakikası (Fick ve Hijmans 2017)", "https://www.worldclim.org/data/worldclim21.html"],
  ["Kar örtüsü", "WorldClim aylık sıcaklık ve yağıştan, Dünyam'ın kar modeliyle (−2..+4 °C kar payı, 75 mm/°C/ay erime)", null],
  ["Rüzgâr", "NCEP/NCAR Reanalysis 1, 10 m rüzgârı, 1991-2020 aylık uzun dönem ortalaması (NOAA PSL)", "https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.derived.html"],
  ["Okyanus akıntıları", "NOAA Küresel Sürüklenen Şamandıra Programı, aylık iklimsel ortalama (Laurindo, Mariano ve Lumpkin 2017)", "https://www.aoml.noaa.gov/phod/gdp/"],
  ["Deniz yüzeyi sıcaklığı ve buz", "NOAA OISST v2.1, 1991-2020 aylık uzun dönem ortalaması", "https://psl.noaa.gov/data/gridded/data.noaa.oisst.v2.highres.html"],
  ["Kara, göller, nehirler, buzullar, sınırlar", "Natural Earth 1:10 milyon (kamu malı)", "https://www.naturalearthdata.com/"],
  ["Yer adları ve çevrimdışı arama", "Natural Earth yerleşim ve coğrafi adları (Türkçe adlarıyla); GeoNames, nüfusu 15 binden büyük yerleşimler (CC BY 4.0)", "https://www.geonames.org/"],
  ["İl ve ilçe sınırları", "İller: Natural Earth 10m admin-1 (kamu malı); ilçeler: geoBoundaries CGAZ ADM2 (Runfola vd. 2020, CC BY 4.0)", "https://www.geoboundaries.org/"],
  ["Yaşanabilirlik", "Dünyam'ın modeli (YASAM.md) gerçek girdilerle: WorldClim, ETOPO, HWSD v2 toprak (FAO/IIASA 2023), HydroRIVERS nehir debisi (Lehner ve Grill 2013), PB2002 levha sınırları (Bird 2003), Smithsonian GVP volkanları", "https://www.fao.org/soils-portal/data-hub/soil-maps-and-databases/harmonized-world-soil-database-v20/en/"],
  ["Çevrimiçi arama", "OpenStreetMap Nominatim; veri © OpenStreetMap katkıcıları (ODbL)", "https://www.openstreetmap.org/copyright"]];
  $("#kaynaklar").innerHTML = k.map(([a, b, u]) => `<p><b>${a}</b>${b}${u ? ` · <a href="${u}" target="_blank" rel="noopener">kaynak</a>` : ""}</p>`).join(""); }

async function baslat(){
  const [dizin, kop, zemin, iklim, dh] = await Promise.all(["dizin","kop","zemin","iklim","deniz_hava"].map(a => fetch(`veri/${a}.json`).then(r => r.json())));
  const yasam = await fetch("veri/yasam.json").then(r => r.ok ? r.json() : null).catch(() => null);
  D = {dizin, kop, zemin, iklim, dh, yasam};
  if(!yasam) document.querySelector('#sekmeler [data-g="yasam"]').hidden = true;
  kop.adlar.forEach((a, i) => { if(i) KPAL[a] = "#" + kop.renkler[i].map(v => v.toString(16).padStart(2, "0")).join(""); });
  kaynaklarYaz(); sinifListesi();
  addEventListener("resize", () => { boyutla(); }); boyutla(); sigdir(); arayuz();
  $("#yukleniyor").hidden = true;
  vektorYukle("su"); vektorYukle("buz"); if(S.sinir) vektorYukle("sinir");
  fetch("veri/idari.json").then(r => r.json()).then(d => { for(const k of ["1","2"]) d[k].set = new Set(d[k].var); IDARI = d; cizIste(); });
  fetch("veri/etiket.json").then(r => r.json()).then(e => { ETIKET = e.sort((a, b) => (a[3] - 1.5*a[4]) - (b[3] - 1.5*b[4])); cizIste(); });   // başkentler önce
}
baslat().catch(e => { $("#yukleniyor").textContent = "Yüklenemedi: " + e.message; });
