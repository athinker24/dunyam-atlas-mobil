/* Gök hesabı: ayların ve Güneş'in yeri. Ekrana dokunmaz; hem telefonda (gok.js) hem üreticide
   (uretim/gok/uret.js, Node) aynı dosya koşar.

   Veri: data/gok.json (cisimler, takvim) ve data/gok_durum.bin (her yarım yılın başındaki durum). Telefon
   yalnız bakılan yarım yılı birleştirir: orta ay zayıf kaotik, 1000 yıl tek koşuda telefondan telefona ayrışırdı.
   Denklem ve birleştirici dunyam-aylar/uretim/aylar.c ile aynı (gezegen J2, karşılıklı çekim, Güneş;
   Blanes-Moan 4. derece). Birim km, gün. Eksen: tutulum düzlemi, x ekinoks. Sıra: iç, orta, büyük ay, Güneş. */
"use strict";
(function(kok){
const RAD = Math.PI/180, IKI = 2*Math.PI, NC = 4;
const A = [0.0792036964311957, 0.353172906049774, -0.0420650803577195, 0.21937695575349958, -0.0420650803577195, 0.353172906049774, 0.0792036964311957];
const BK = [0.209515106613362, -0.143851773179818, 0.434336666566456, 0.434336666566456, -0.143851773179818, 0.209515106613362];

/* s: 5 cismin (gezegen önce) x ve v'si; n adım ilerletir */
function ilerlet(s, gm, J2R2, k, h, n){
  const x = s.x, v = s.v, a = new Float64Array(15), kx = k[0], ky = k[1], kz = k[2];
  for(let t=0;t<n;t++) for(let p=0;p<7;p++){
    const c = h*A[p]; for(let i=0;i<15;i++) x[i] += c*v[i];
    if(p === 6) break;
    a.fill(0);
    for(let i=0;i<5;i++) for(let j=i+1;j<5;j++){
      const I = 3*i, J = 3*j, dx = x[J]-x[I], dy = x[J+1]-x[I+1], dz = x[J+2]-x[I+2], r2 = dx*dx+dy*dy+dz*dz, q = 1/(r2*Math.sqrt(r2)), gi = gm[i]*q, gj = gm[j]*q;
      a[I] += gj*dx; a[I+1] += gj*dy; a[I+2] += gj*dz; a[J] -= gi*dx; a[J+1] -= gi*dy; a[J+2] -= gi*dz;
      if(i === 0){ const z = dx*kx+dy*ky+dz*kz, w = -1.5*J2R2*q/r2, u = 1-5*z*z/r2, fx = w*(u*dx+2*z*kx), fy = w*(u*dy+2*z*ky), fz = w*(u*dz+2*z*kz);
        a[J] += gm[0]*fx; a[J+1] += gm[0]*fy; a[J+2] += gm[0]*fz; a[0] -= gm[j]*fx; a[1] -= gm[j]*fy; a[2] -= gm[j]*fz; } }
    const b = h*BK[p]; for(let i=0;i<15;i++) v[i] += b*a[i]; }
}
const ic = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], boy = a => Math.sqrt(ic(a, a));
const aci = (a, b) => { const c = [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]; return Math.atan2(boy(c), ic(a, b)); };
// iki dairenin örtüşmesi: rs yarıçaplı dairenin rm yarıçaplı daireyle örtülen payı (d merkez uzaklığı)
function ortulen(rs, rm, d){
  if(d >= rs+rm) return 0; if(d <= Math.abs(rs-rm)) return rm >= rs ? 1 : (rm*rm)/(rs*rs);
  const a = Math.acos((d*d+rs*rs-rm*rm)/(2*d*rs)), b = Math.acos((d*d+rm*rm-rs*rs)/(2*d*rm));
  return (rs*rs*(a-Math.sin(2*a)/2)+rm*rm*(b-Math.sin(2*b)/2))/(Math.PI*rs*rs); }

/* Takvim: yıl 365,25 gün, dört yılda bir artık gün. t = 0 (gün) başlangıç meridyeninde gece yarısı. */
const AY_GUN = [31,28,31,30,31,30,31,31,30,31,30,31];
const artik = y => ((y%4)+4)%4 === 0;
const yilBasi = y => 365*(y-1) + Math.floor((y-1)/4);          // 1. yılın 1 Ocak'ı = 0
function gunNo(y, a, g){ let n = yilBasi(y)+g-1; for(let i=0;i<a;i++) n += AY_GUN[i]+(i === 1 && artik(y) ? 1 : 0); return n; }
function tarihten(n){ let y = Math.floor(n/365.25)+1; while(yilBasi(y+1) <= n) y++; while(yilBasi(y) > n) y--;
  let g = n-yilBasi(y), a = 0; for(;;){ const u = AY_GUN[a]+(a === 1 && artik(y) ? 1 : 0); if(g < u) break; g -= u; a++; } return {yil: y, ay: a, gun: g+1}; }

function kur(J, durum){
  const PAR = J.parca_gun, ADIM = J.adim, h = PAR/ADIM, son = (durum.length/24-1)*PAR, eps = Math.atan2(J.kutup[1], J.kutup[2]), ce = Math.cos(eps), se = Math.sin(eps);
  const R = J.gezegen_yaricap_km, cap = [...J.aylar.map(a => a.cap_km/2), J.gunes_yaricap_km], bas = gunNo(1, J.baslangic[0], J.baslangic[1]), kay = J.gun_kay || 0;   // kay: takvim dışı örneğin (gok_ornek.json) gün kayması
  const bellek = new Map();
  // yarım yıl; hazirla() parça parça ilerletir, parca() kalanı bitirir (zaman akarken 50 ms'lik takılma olmasın)
  function basla(k){ const s = {x: new Float64Array(15), v: new Float64Array(15)}, c = new Float64Array((ADIM+1)*24); let t = 0;
    for(let i=0;i<4;i++) for(let q=0;q<3;q++){ s.x[3+3*i+q] = durum[24*k+6*i+q]; s.v[3+3*i+q] = durum[24*k+6*i+3+q]; }
    return {c, ilerle(son){ for(;t<=Math.min(ADIM, son);t++){ if(t) ilerlet(s, J.gm, J.J2R2, J.kutup, h, 1);
      for(let i=0;i<4;i++) for(let q=0;q<3;q++){ c[24*t+6*i+q] = s.x[3+3*i+q]-s.x[q]; c[24*t+6*i+3+q] = s.v[3+3*i+q]-s.v[q]; } } return t > ADIM; }, kac: () => t}; }
  let yarim = null;
  const sakla = (k, c) => { bellek.set(k, c); if(bellek.size > 8) bellek.delete(bellek.keys().next().value); return c; };
  function parca(k){ let c = bellek.get(k); if(c){ bellek.delete(k); bellek.set(k, c); return c; }
    const y = yarim && yarim.k === k ? yarim : basla(k); y.ilerle(ADIM); if(y === yarim) yarim = null; return sakla(k, y.c); }
  function hazirla(t, n = 250){ const k = Math.floor(sinir(t)/PAR); if(bellek.has(k)) return true; if(!yarim || yarim.k !== k) yarim = Object.assign(basla(k), {k}); if(!yarim.ilerle(yarim.kac()+n)) return false; sakla(k, yarim.c); yarim = null; return true; }
  const sinir = t => Math.max(0, Math.min(son-1e-6, t));
  // cismin gezegen merkezli yeri, tutulum ekseninde (kübik Hermite)
  function yer(i, t){ t = sinir(t); const k = Math.floor(t/PAR), c = parca(k), u = (t-k*PAR)/h, j = Math.min(ADIM-1, Math.floor(u)), w = u-j, p = 24*j+6*i, q = p+24, w2 = w*w, w3 = w2*w;
    const a = 2*w3-3*w2+1, b = (w3-2*w2+w)*h, d = 3*w2-2*w3, e = (w3-w2)*h;
    return [a*c[p]+b*c[p+3]+d*c[q]+e*c[q+3], a*c[p+1]+b*c[p+4]+d*c[q+1]+e*c[q+4], a*c[p+2]+b*c[p+5]+d*c[q+2]+e*c[q+5]]; }
  // yıldız zamanı: ortalama güneş günü tam 1, yıl J.yil_gun; t = 0'da 0 boylamında gece yarısı
  const yildiz = (t, lon) => Math.PI + IKI*(((t+kay)*(1+1/J.yil_gun))%1) + lon*RAD;
  // yer = {lat, lon}; dönen vektör (doğu, kuzey, yukarı) km, gözlemciden
  function ufukta(X, t, n){ const th = yildiz(t, n.lon), c = Math.cos(th), s = Math.sin(th), cf = Math.cos(n.lat*RAD), sf = Math.sin(n.lat*RAD);
    const x = X[0], y = X[1]*ce-X[2]*se, z = X[1]*se+X[2]*ce, m = c*x+s*y;
    return [-s*x+c*y, -sf*m+cf*z, cf*m+sf*z-R]; }
  const gozlem = (i, t, n) => ufukta(yer(i, t), t, n);
  const yon = v => { const r = boy(v), al = Math.asin(v[2]/r); return {az: (Math.atan2(v[0], v[1])/RAD+360)%360, al: al/RAD, r}; };
  // kırılma (Saemundsson 1986, derece): yalnız ufka yakın önemli
  const kirilma = al => al < -1.2 ? 0 : 1.02/60/Math.tan((al+10.3/(al+5.11))*RAD);
  function gorunen(i, t, n){ const v = gozlem(i, t, n), y = yon(v), ka = kirilma(y.al); return {...y, al: y.al+ka, gercek: y.al, v, yari: Math.asin(cap[i]/y.r)/RAD}; }
  // evre: ay i, gözlemci n (yoksa merkez). aydinlik pay, evre açısı, büyüyor mu
  function evre(i, t, n){ const M = yer(i, t), S = yer(3, t), o = n ? null : 1, g = [S[0]-M[0], S[1]-M[1], S[2]-M[2]];
    let b = [-M[0], -M[1], -M[2]]; if(!o){ const v = ufukta(M, t, n), s = ufukta(S, t, n), a = aci([-v[0], -v[1], -v[2]], [s[0]-v[0], s[1]-v[1], s[2]-v[2]]); return bit(a); }
    return bit(aci(b, g));
    function bit(a){ const f = ((Math.atan2(M[1], M[0])-Math.atan2(S[1], S[0]))/IKI+2)%1; return {pay: (1+Math.cos(a))/2, aci: a, dongu: f}; } }
  // gezegenin gölgesi: ayın gölge eksenine dik uzaklık vektörü (km, tutulum ekseni), tam ve yarı gölge yarıçapı
  function golge(i, t){ const M = yer(i, t), S = yer(3, t), sr = boy(S), u = S.map(q => q/sr), b = ic(M, u); if(b >= 0) return null;
    const d = [M[0]-b*u[0], M[1]-b*u[1], M[2]-b*u[2]], z = -b, tam = R-z*(cap[3]-R)/sr, yari = R+z*(cap[3]+R)/sr, r = cap[i], q = boy(d);
    return q > yari+r ? null : {d, q, tam, yari, r, tur: q < tam-r ? "tam" : q < tam+r ? "parcali" : "yari"}; }
  // n'den bakınca ay i Güneş'i ne kadar örtüyor
  function ortme(i, t, n){ const m = gozlem(i, t, n), s = gozlem(3, t, n), rm = Math.asin(cap[i]/boy(m)), rs = Math.asin(cap[3]/boy(s)), d = aci(m, s);
    return {d, rm, rs, pay: ortulen(rs, rm, d), gunes: yon(s).al}; }
  const ust = (i, t, n) => { const g = gorunen(i, t, n); return g.al+g.yari; };
  function kok2(f, a, b){ let fa = f(a); for(let k=0;k<40 && b-a > 2e-5;k++){ const m = (a+b)/2, fm = f(m); if((fm > 0) === (fa > 0)){ a = m; fa = fm; } else b = m; } return (a+b)/2; }
  // sonraki (yon=+1) ya da önceki (-1) doğuş ve batış; en çok "gun" gün
  function dogusBatis(i, t, n, gun = 12, yn = 1){ const f = z => ust(i, z, n), ad = .015; let a = t, fa = f(a), out = {ustte: fa > 0, dogus: null, batis: null};
    for(let k=1;k*ad <= gun;k++){ const b = t+yn*k*ad; if(b < 0 || b > son) break; const fb = f(b);
      if((fb > 0) !== (fa > 0)){ const z = yn > 0 ? kok2(f, a, b) : kok2(f, b, a), dog = (fb > 0) === (yn > 0); if(dog && out.dogus === null) out.dogus = z; if(!dog && out.batis === null) out.batis = z; if(out.dogus !== null && out.batis !== null) break; }
      a = b; fa = fb; }
    return out; }
  // büyük ayın yeni (0) ve dolunay (0.5) anları [t, t+gun]
  function evreAnlari(t, gun, i = 2){ const f = z => { const M = yer(i, z), S = yer(3, z); return Math.sin(Math.atan2(M[1], M[0])-Math.atan2(S[1], S[0])); }, ad = Math.min(1, J.aylar[i].evre_donemi_gun/12), out = [];
    let a = t, fa = f(a); for(let b=t+ad;b <= Math.min(son, t+gun);b+=ad){ const fb = f(b); if((fb > 0) !== (fa > 0)){ const z = kok2(f, a, b), M = yer(i, z), S = yer(3, z); out.push({t: z, dolu: ic(M, S) < 0}); } a = b; fa = fb; }
    return out; }
  function enAz(f, a, b){ const g = .6180339887; let c = b-g*(b-a), d = a+g*(b-a), fc = f(c), fd = f(d); for(let k=0;k<40 && b-a > 1e-5;k++){ if(fc < fd){ b = d; d = c; fd = fc; c = b-g*(b-a); fc = f(c); } else { a = c; c = d; fc = fd; d = a+g*(b-a); fd = f(d); } } return (a+b)/2; }
  // yeni aydaki tutulma n'den görünür mü; en büyük örtme anı (Güneş ufuk üstünde)
  function gunesTutulmasi(tz, n, i = 2){ let en = null; const f = z => ortme(i, z, n).d;
    for(let q=-.2;q<=.2;q+=.01){ const o = ortme(i, tz+q, n); if(o.gunes > -.5 && o.pay > 0 && (!en || o.d < en.d)) en = {...o, t: tz+q}; }
    if(!en) return null; const z = enAz(f, en.t-.01, en.t+.01), o = ortme(i, z, n); if(o.gunes > -.5 && o.d <= en.d) en = {...o, t: z};
    return {...en, tur: en.d < Math.abs(en.rm-en.rs) ? (en.rm >= en.rs ? "tam" : "halkali") : "parcali"}; }
  function yayilim(t, n){ const v = [0,1,2].map(i => n ? gozlem(i, t, n) : yer(i, t)); return Math.max(aci(v[0], v[1]), aci(v[0], v[2]), aci(v[1], v[2]))/RAD; }
  // üçlü buluşmanın n'den hali: ±3 saatte üç ay da ufkun üstündeyken en dar yayılım; karanlık an, 6° daha geniş olsa da yeğlenir
  function bulusma(tz, n){ let en = null; for(let q=-.125;q<=.1251;q+=.01){ const z = tz+q; if([0,1,2].some(i => ust(i, z, n) < 0)) continue; const y = yayilim(z, n), g = gorunen(3, z, n).al, p = y+(g < -12 ? 0 : 6); if(!en || p < en.p) en = {t: z, yayilim: y, gunes: g, p}; } return en; }
  const tarih = (t, lon) => { const L = t+kay+lon/360, g = Math.floor(L), s = L-g; return {...tarihten(bas+g), saat: s*24, gunNo: g}; };
  const zaman = (y, a, g, saat, lon) => gunNo(y, a, g)-bas-kay+saat/24-lon/360;
  return {J, son, R, cap, eps, yer, gozlem, gorunen, yon, evre, golge, ortme, dogusBatis, evreAnlari, gunesTutulmasi, yayilim, bulusma, tarih, zaman, ufukta, yildiz, sinir, parca, hazirla, AY_GUN, artik};
}
kok.GokHesap = {kur, ilerlet, gunNo, tarihten, ortulen, aci, boy};
if(typeof module !== "undefined") module.exports = kok.GokHesap;
})(typeof self !== "undefined" ? self : globalThis);
