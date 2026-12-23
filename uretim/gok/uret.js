// Gök kipinin verisi: uretim/gok/aylar.json -> data/gok.json, data/gok_durum.bin (~2 dk).
//     node uretim/gok/uret.js
// 1000 yılı tek koşuda, ince adımla (0,005 gün) birleştirir; her yarım yılın başındaki durumu ve üç ayın
// 5 dereceden küçük alana toplandığı anları yazar. Birleştirici telefondakiyle aynı dosya: uygulama/gok_hesap.js.
"use strict";
const fs = require("fs"), path = require("path"), KOK = path.join(__dirname, "../..");
const G = require(path.join(KOK, "uygulama/gok_hesap.js")), K = JSON.parse(fs.readFileSync(path.join(__dirname, "aylar.json"), "utf8")), B = K.baslangic_durumu;
const YIL = +process.argv[2] || 1000, PARCA = K.gezegen.yil_gun/2, ESIK = 5, H = PARCA/36525, ARA = 8, dt = H*ARA;
const s = {x: Float64Array.from(B.x.flat()), v: Float64Array.from(B.v.flat())}, durum = new Float32Array(24*(2*YIL+1)), kav = [];
const oku = () => { const o = new Float64Array(24); for(let i=0;i<4;i++) for(let q=0;q<3;q++){ o[6*i+q] = s.x[3+3*i+q]-s.x[q]; o[6*i+3+q] = s.v[3+3*i+q]-s.v[q]; } return o; };
const yay = v => Math.max(G.aci(v[0], v[1]), G.aci(v[0], v[2]), G.aci(v[1], v[2]))*180/Math.PI;
const ayir = o => [0,1,2].map(i => [o[6*i], o[6*i+1], o[6*i+2]]);
function ara(p, q, w, d){ const w2 = w*w, w3 = w2*w, a = 2*w3-3*w2+1, b = (w3-2*w2+w)*d, c = 3*w2-2*w3, e = (w3-w2)*d; return [0,1,2,3].map(i => [0,1,2].map(k => { const j = 6*i+k; return a*p[j]+b*p[j+3]+c*q[j]+e*q[j+3]; })); }
function incele(P){ let en = [9e9]; for(let u=0;u<=160;u++){ const w = u/80, L = w < 1 ? ara(P[0].o, P[1].o, w, P[1].t-P[0].t) : ara(P[1].o, P[2].o, w-1, P[2].t-P[1].t), y = yay(L); if(y < en[0]) en = [y, w < 1 ? P[0].t+w*(P[1].t-P[0].t) : P[1].t+(w-1)*(P[2].t-P[1].t), G.aci(L[2], L[3])*180/Math.PI]; }
  if(en[0] < ESIK){ const e = kav[kav.length-1]; if(e && en[1]-e[1] < 1){ if(en[0] < e[0]) kav[kav.length-1] = en; } else kav.push(en); } }
let P = [];
for(let k=0;k<=2*YIL;k++){
  durum.set(oku(), 24*k); if(k === 2*YIL) break;
  for(let n=0;n<36525;){ const o = oku(), t = k*PARCA+n*H; P.push({t, o, y: yay(ayir(o))}); if(P.length > 3) P.shift();
    if(P.length === 3 && P[1].y <= P[0].y && P[1].y < P[2].y && P[1].y < ESIK+8) incele(P);
    const m = Math.min(ARA, 36525-n); G.ilerlet(s, B.gm, B.J2R2_km2, B.kutup, H, m); n += m; }
}
const AD = {ic: "İç ay", orta: "Orta ay", buyuk: "Büyük ay"}, KOKEN = {
  buyuk: "Dev çarpışmadan doğdu. O zaman gezegenden 4 gezegen yarıçapı uzaktaydı ve gün 4,7 saatti; gelgit onu bugünkü yerine itti.",
  orta: "Büyük aydan 30 milyon yıl sonra, küçük bir ikinci çarpışmanın diskinden doğduğu varsayılır.",
  ic: "Orta ayla aynı diskten doğduğu varsayılır. Bu kadar küçük bir ay küre olamaz; biçimi düzensizdir, burada daire çizilir."};
const J = {not: "uretim/gok/uret.js yazar; elle duzenlenmez", yil: YIL, yil_gun: K.gezegen.yil_gun, parca_gun: PARCA, adim: 7300, baslangic: [2, 20], gezegen_yaricap_km: K.gezegen.yaricap_km, gunes_yaricap_km: K.gezegen.gunes_yaricapi_km,
  gm: B.gm, J2R2: B.J2R2_km2, kutup: B.kutup, aylar: K.aylar.map(a => ({kod: a.kod, ad: AD[a.kod], cap_km: a.cap_km, kutle_ay: a.kutle_ay, yildiz_donemi_gun: a.yildiz_donemi_gun, evre_donemi_gun: a.evre_donemi_gun, uzaklik_km: a.uzaklik_km, yansiticilik: a.yansiticilik, gelgit_gucu_ay: a.gelgit_gucu_ay, yas_milyar_yil: a.yas_milyar_yil, koken: KOKEN[a.kod]})),
  bulusma: kav.map(e => [+e[1].toFixed(3), +e[0].toFixed(2), Math.round(e[2])])};
const cikti = process.argv[3] || path.join(KOK, "data");
fs.writeFileSync(path.join(cikti, "gok.json"), JSON.stringify(J)+"\n"); fs.writeFileSync(path.join(cikti, "gok_durum.bin"), Buffer.from(durum.buffer));
console.log(`${YIL} yıl, ${kav.length} buluşma, ${kav.filter(e => e[0] < 3).length} tanesi 3 dereceden dar`);
