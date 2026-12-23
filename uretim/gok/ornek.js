// Takvim dışı örnek: üç ay birden Güneş'in önünde -> data/gok_ornek.json
//     node uretim/gok/ornek.js veri KLASOR            uclu.c'nin istediği veri.h'yi yazar
//     node uretim/gok/ornek.js sec CIKTI...           uclu çıktılarındaki SEC satırlarından en iyi seçileni yazar
// Durum, uclu.c'nin geçişten 2399 adım (60 gün) önceki hâli. Gün Güneş'in yerinden; günün saati ve boylam atlasın karasına düşecek biçimde
// seçilir (VARSAYIM: binlerce yıl sonra gezegenin dönme açısı bilinemez).
"use strict";
const fs = require("fs"), path = require("path"), KOK = path.join(__dirname, "../.."), G = require(path.join(KOK, "uygulama/gok_hesap.js"));
const [is, ...arg] = process.argv.slice(2), K = JSON.parse(fs.readFileSync(path.join(__dirname, "aylar.json"), "utf8"));
if(is === "veri"){ const b = K.baslangic_durumu, g = K.gezegen, d = L => "{"+L.flat().map(x => Number(x).toExponential(16)).join(",")+"}";
  fs.writeFileSync(path.join(arg[0], "veri.h"), `static const double GM[5]=${d(b.gm)};\nstatic const double X0[15]=${d(b.x)};\nstatic const double V0[15]=${d(b.v)};\nstatic const double J2R2=${b.J2R2_km2},KUT[3]=${d(b.kutup)};\nstatic const double RM[3]=${d(K.aylar.map(a => a.cap_km/2))},RS=${g.gunes_yaricapi_km}.,R=${g.yaricap_km}.;\n`); process.exit(); }
const J = JSON.parse(fs.readFileSync(path.join(KOK, "data/gok.json"), "utf8")), PAR = J.parca_gun, RAD = Math.PI/180, bf = fs.readFileSync(path.join(KOK, "data/gok_durum.bin")), H0 = G.kur(J, new Float32Array(bf.buffer.slice(bf.byteOffset, bf.byteOffset+bf.length)));
// her geçişin en iyi anı
const O = new Map(); for(const f of arg) for(const s of fs.readFileSync(f, "utf8").split("\n")) if(s.startsWith("SEC") && s.split(" ").length === 34){ const q = s.split(" "), a = `${q[1]}:${Math.round(+q[2]/80)}`, pay = +q[5]; const e = O.get(a); if(!e || pay > e.pay) O.set(a, {ad: a, pay, w: +q[3], yil: +q[2]*.025/365.25, d: q.slice(10).map(Number)}); }
const A = JSON.parse(fs.readFileSync(path.join(KOK, "data/atlas.json"), "utf8")).data.regions.global, W = A.w, Hh = A.h, [bB, gG, dD, kK] = A.bounds, bit = Buffer.from(A.land, "base64");
const karaMi = (x, y) => { if(x < 0 || y < 0 || x >= W || y >= Hh) return false; const i = y*W+x; return bit[i >> 3] >> (7-(i & 7)) & 1; };
// kıyıdan en uzak boylam: verilen enlemin satırında, çevresindeki kare en geniş kara
function boylamSec(lat){ const y = Math.floor((kK-lat)/(kK-gG)*Hh); let en = {r: 0}; for(let x=0;x<W;x++){ let r = 0; dis: for(;r<40;r++) for(let k=-r;k<=r;k++) if(!karaMi(x+k, y-r) || !karaMi(x+k, y+r) || !karaMi(x-r, y+k) || !karaMi(x+r, y+k)) break dis; if(r > en.r) en = {r, lon: bB+(x+.5)/W*(dD-bB)}; } return en; }
const boy = X => { const S = H0.yer(3, X); return Math.atan2(S[1], S[0]); };
// üç karaltının Güneş kenarından ve birbirinden en küçük açıklığı (derece)
const acikYaz = (H, z, n) => { const o = [0,1,2].map(i => H.ortme(i, z, n)), v = [0,1,2].map(i => H.gozlem(i, z, n)); if(o[0].gunes < 5) return -1; return Math.min(o[0].rs-o[0].rm-o[0].d, o[1].rs-o[1].rm-o[1].d, o[2].rs+o[2].rm-o[2].d, ...[[0,1],[0,2],[1,2]].map(([a, b]) => G.aci(v[a], v[b])-o[a].rm-o[b].rm))/RAD; };
const cik = []; for(const e of O.values()){ const t = (2398+e.w)*.025;
  // aynı durum, telefondaki hesapla; ikinci blok yalnız yarım yılın sonunu sınırlar
  const dur = new Float64Array(48); dur.set(e.d); dur.set(e.d, 24); const H = G.kur({...J, bulusma: []}, dur), S = H.yer(3, t), L = (Math.atan2(S[1], S[0])/RAD+360)%360;
  let gun = 0, en = 9; for(let g=0;g<366;g++){ const f = Math.abs(((boy(g)/RAD-L+540)%360+360)%360-180); if(f < en || g === 0){ en = f; gun = g; } }
  const acik = (z, n) => acikYaz(H, z, n);
  let iyi = {p: -9}; const tara = (z0, dz, la0, lo0, dl, k) => { for(let a=-k;a<=k;a++) for(let b=-k;b<=k;b++) for(let c=-3;c<=3;c++){ const n = {lat: la0+a*dl, lon: lo0+b*dl}, z = z0+c*dz; if(Math.abs(n.lat) > 85) continue; const p = acik(z, n); if(p > iyi.p) iyi = {p, z, ...n}; } };
  tara(t, 2/1440, 0, 0, 1.5, 60); tara(t, 2/1440, 0, 180, 1.5, 60); for(const dl of [.3, .06]) tara(iyi.z, dl/300, iyi.lat, iyi.lon, dl, 6);
  cik.push({...e, t: iyi.z, acik: iyi.p, lat: iyi.lat, lon: iyi.lon, gun, al: H.ortme(0, iyi.z, iyi).gunes}); }
cik.sort((a, b) => b.acik-a.acik); for(const c of cik) console.log(c.ad, "yıl", c.yil.toFixed(1), "açıklık", c.acik.toFixed(3), "° enlem", c.lat.toFixed(1), "Güneş", c.al.toFixed(0), "° gün", c.gun);
const c = cik.find(q => boylamSec(q.lat).r > 5); if(!c) throw Error("karaya düşen örnek yok");
// t+kay = gün+kesir: kesir gezegenin dönme açısını, dolayısıyla olayın boylamını belirler; saat buna uyar
const yer = boylamSec(c.lat), H1 = G.kur({...J, bulusma: []}, new Float64Array([...c.d, ...c.d])), fark = k => ((c.lon+(H1.yildiz(c.t, 0)-H1.yildiz(k, 0))/RAD-yer.lon+540)%360+360)%360-180;
let kes = [9999, 0]; for(let k=0;k<4e5;k++){ const f = Math.abs(fark(c.gun+k/4e5)); if(f < kes[0]) kes = [f, k/4e5]; }
// kadran ve yörünge izi günü tam sayıda başlatır: durum, kayma tam güne gelene dek ileri yürütülür
const ham = c.gun+kes[1]-c.t, ileri = Math.ceil(ham)-ham, st = {x: new Float64Array(15), v: new Float64Array(15)}; for(let i=0;i<4;i++) for(let q=0;q<3;q++){ st.x[3+3*i+q] = c.d[6*i+q]; st.v[3+3*i+q] = c.d[6*i+3+q]; }
G.ilerlet(st, J.gm, J.J2R2, J.kutup, ileri/20, 20); const dy = []; for(let i=0;i<4;i++) for(const D of [st.x, st.v]) for(let q=0;q<3;q++) dy.push(D[3+3*i+q]-D[q]);
const d9 = x => Number(x.toPrecision(12)), O2 = {not: "uretim/gok/ornek.js yazar; elle duzenlenmez", kaynak_yil: Math.round(c.yil), gun_kay: Math.round(ham+ileri), t: d9(c.t-ileri), lat: d9(c.lat), lon: +yer.lon.toFixed(4), aciklik: +c.acik.toFixed(3), durum: [...dy, ...dy].map(d9)};
const H2 = G.kur({...J, bulusma: [], gun_kay: O2.gun_kay}, new Float64Array(O2.durum)), son = acikYaz(H2, O2.t, O2); if(Math.abs(son-c.acik) > .003) throw Error("boylam kayması yanlış: "+son);
fs.writeFileSync(path.join(KOK, "data/gok_ornek.json"), JSON.stringify(O2)+"\n"); console.log("yazıldı:", c.ad, JSON.stringify({...O2, durum: 0}), "kıyıya hücre", yer.r, H2.tarih(O2.t, O2.lon), "açıklık", son);
