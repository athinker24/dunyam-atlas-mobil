/* Gök olaylarının yeri, atlas haritasının üstünde (23 Aralık; sahibi: "Tutulmayi yap", sonra "Her olay için aynı
   tutulmalarda olduğu gibi olayın olduğu yere gitme özelliği ekle"). Olay türü: gunes, ay (büyük ayın tutulması), bulus.
   İlk kullanımda yüklenir. Hesap gok_hesap.js'in ay ve Güneş yerlerinden; bu dosyada veri yok, uydurma yok.
   - Yol: Ay'ın tam gölge (ya da halkalıda uzantısının) konisi küreyle kesiştirilir. Her adımda gölgenin kenarı
     24 ışınla bulunur; ardışık iki kenarın dışbükey örtüsü boyanır, birleşimleri yoldur.
   - Örtülme eğrileri: ızgaranın her noktasında, Güneş ufkun üstündeyken Güneş yüzeyinin en çok ne kadarı örtülüyor.
   - Harita eşit dereceli: her şey boylam-enlem olarak bir kez kurulur, kaydırırken yalnız SVG dönüşümü değişir. */
"use strict";
(function(){
const RAD = Math.PI/180, AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"], DK = 1/1440;
const AD = {tam: "Tam güneş tutulması", halkali: "Halkalı güneş tutulması", karma: "Karma güneş tutulması", parcali: "Parçalı güneş tutulması"};
const v1 = (x, k = 1) => x.toFixed(k).replace(".", ","), iki = x => String(x).padStart(2, "0");

/* --- hesap --- */
function hesap(H, B, karaMi = () => true){
  const R = H.R, Rm = H.cap[2], Rs = H.cap[3], ce = Math.cos(H.eps), se = Math.sin(H.eps), orta = (B[0]+B[2])/2;
  const ic = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], boy = a => Math.sqrt(ic(a, a));
  const sar = (lon, o) => lon - 360*Math.round((lon-o)/360);
  function yerde(P, t, o = orta){ const y = P[1]*ce-P[2]*se, z = P[1]*se+P[2]*ce, r = boy(P);
    return {lat: Math.asin(z/r)/RAD, lon: sar((Math.atan2(y, P[0])-H.yildiz(t, 0))/RAD, o)}; }
  function an(t){ const M = H.yer(2, t), S = H.yer(3, t), D = M.map((m, i) => m-S[i]), r = boy(D), u = D.map(x => x/r);
    let e1 = [-u[1], u[0], 0]; const q = boy(e1); e1 = e1.map(x => x/q); const e2 = [u[1]*e1[2]-u[2]*e1[1], u[2]*e1[0]-u[0]*e1[2], u[0]*e1[1]-u[1]*e1[0]];
    const b = -ic(M, u); return {t, M, u, r, e1, e2, b, gama: Math.sqrt(Math.max(0, ic(M, M)-b*b))}; }
  // ışın M'den D yönünde: küreye ilk değdiği yer; ıskalarsa (ufuk çizgisi) en yakın geçtiği yer
  function kes(P, D){ const L = boy(D), d = D.map(x => x/L), b = ic(P, d), k = b*b-ic(P, P)+R*R, s = -b-(k > 0 ? Math.sqrt(k) : 0); return {X: P.map((p, i) => p+s*d[i]), s, degdi: k > 0}; }
  function merkez(a){ const k = kes(a.M, a.u); if(!k.degdi) return null; const n = yerde(k.X, a.t); n.w = Rm-k.s*(Rs-Rm)/a.r; return n; }   // w > 0 tam, < 0 halkalı (gölge yarıçapı, km)
  // gölgenin yerdeki kenarı; yan = -1 tam gölge, +1 yarı gölge
  function kenar(a, yan, n, o){ const out = []; for(let i=0;i<n;i++){ const f = 2*Math.PI*i/n, c = Math.cos(f), s = Math.sin(f), e = a.e1.map((x, j) => c*x+s*a.e2[j]);
      const P = a.M.map((m, j) => m+Rm*e[j]), D = a.u.map((x, j) => a.r*x+(yan > 0 ? Rs+Rm : Rm-Rs)*e[j]), q = yerde(kes(P, D).X, a.t, o); o = q.lon; out.push([q.lon, q.lat]); } return out; }
  function ortu(P){ P.sort((a, b) => a[0]-b[0] || a[1]-b[1]); const c = (o, a, b) => (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]), yari = L => { const h = []; for(const p of L){ while(h.length > 1 && c(h[h.length-2], h[h.length-1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; };
    return [...yari(P), ...yari([...P].reverse())]; }
  // yeni ay anı e çevresinde: gölge ekseninin gezegene değdiği aralık ve en derin an
  function sinirlar(e){ const f = q => an(e+q).gama; let m = 0, en = 1e9; for(let q=-.2;q<=.2;q+=2*DK){ const g = f(q); if(g < en){ en = g; m = q; } }
    const bul = (esik, y) => { let a = m, b = m+y*.3; if(f(a) > esik) return null; for(let k=0;k<22;k++){ const c = (a+b)/2; if(f(c) < esik) a = c; else b = c; } return e+a; };
    const y = an(e+m), yg = Rm+y.b*(Rs+Rm)/y.r; if(en > R+yg) return null;
    return {tur: "gunes", en: e+m, m0: bul(R-.5, -1), m1: bul(R-.5, 1), y0: bul(R+yg, -1), y1: bul(R+yg, 1)}; }
  const icinde = p => p.lon > B[0] && p.lon < B[2] && p.lat > B[1] && p.lat < B[3];
  function haritadan(s){ if(!s || s.m0 == null) return false; for(let k=0;k<=140;k++){ const p = merkez(an(s.m0+(s.m1-s.m0)*k/140)); if(p && icinde(p) && karaMi(p)) return true; } return false; }
  // t'den sonra (yon 1) ya da önce (-1) merkez yolu haritadaki karadan geçen ilk tutulma
  function ara(t, yon){ for(let k=0;k<30;k++){ const a = yon > 0 ? t+k*60 : t-(k+1)*60, L = H.evreAnlari(Math.max(0, a), a < 0 ? 60+a : 60).filter(e => !e.dolu && (yon > 0 ? e.t > t : e.t < t)); if(yon < 0) L.reverse();
      for(const e of L){ const s = sinirlar(e.t); if(haritadan(s)) return s; } if(a < 0 || a > H.son) return null; } return null; }
  function yol(s){ if(s.m0 == null) return {cokgen: [], cizgi: [], tur: "parcali"}; const N = 180, cokgen = [], cizgi = []; let once = null, tam = 0, hal = 0, o = orta;
    const p0 = merkez(an(s.en)); if(p0) o = p0.lon;
    for(let k=0;k<=N;k++){ const a = an((s.m0+s.m1)/2+(s.m1-s.m0)/2*Math.sin((k/N-.5)*Math.PI)), m = merkez(a); if(!m) continue; m.lon = sar(m.lon, cizgi.length ? cizgi[cizgi.length-1].lon : o); m.t = a.t; m.w > 0 ? tam++ : hal++; cizgi.push(m);
      const K = kenar(a, -1, 24, m.lon); if(once) cokgen.push(ortu([...once, ...K])); once = K; }
    // bütün yol harita ortasına en yakın kopyasına
    const kay = sar(cizgi[cizgi.length>>1].lon, orta)-cizgi[cizgi.length>>1].lon; if(kay){ cizgi.forEach(m => m.lon += kay); cokgen.forEach(P => P.forEach(q => q[0] += kay)); }
    return {cokgen, cizgi, tur: hal === 0 ? "tam" : tam === 0 ? "halkali" : "karma"}; }
  /* örtülme ızgarası: her noktada en büyük örtülme (0..1), hiç değmiyorsa eksi. Güneş'in doğup battığı an ara değerle katılır */
  function izgara(s, adim = 1.5){ const nt = Math.ceil((s.y1-s.y0)/(3*DK)), T = []; for(let i=0;i<=nt;i++){ const t = s.y0+(s.y1-s.y0)*i/nt, th = H.yildiz(t, 0), c = Math.cos(th), q = Math.sin(th);
      const d = X => { const y = X[1]*ce-X[2]*se, z = X[1]*se+X[2]*ce; return [c*X[0]+q*y, -q*X[0]+c*y, z]; }; T.push([...d(H.yer(2, t)), ...d(H.yer(3, t))]); }
    const rs = Rs/Math.hypot(T[nt>>1][3], T[nt>>1][4], T[nt>>1][5]), x0 = orta-105, y0 = -72, nx = Math.round(210/adim)+1, ny = Math.round(156/adim)+1, V = new Float32Array(nx*ny), h = new Float64Array(nt+1), g = new Float64Array(nt+1), al = new Float64Array(nt+1);
    for(let j=0;j<ny;j++){ const la = (y0+j*adim)*RAD, cl = Math.cos(la), z = Math.sin(la); for(let i=0;i<nx;i++){ const lo = (x0+i*adim)*RAD, x = cl*Math.cos(lo), y = cl*Math.sin(lo); let en = -9, ki = -1;
        for(let k=0;k<=nt;k++){ const q = T[k], sx = q[3]-R*x, sy = q[4]-R*y, sz = q[5]-R*z, sr = Math.sqrt(sx*sx+sy*sy+sz*sz); al[k] = (sx*x+sy*y+sz*z)/sr+.0145;   // ufuk: kırılma ve yarıçap, 0,83°
          if(al[k] < -.02){ g[k] = -9; h[k] = 9; continue; }
          const mx = q[0]-R*x, my = q[1]-R*y, mz = q[2]-R*z, mr = Math.sqrt(mx*mx+my*my+mz*mz), cx = my*sz-mz*sy, cy = mz*sx-mx*sz, cz = mx*sy-my*sx;
          h[k] = Math.sqrt(cx*cx+cy*cy+cz*cz)/(mr*sr); g[k] = Rm/mr; }
        const dg = (d, rm) => d < rs+rm ? GokHesap.ortulen(rs, rm, d) : (rs+rm-d)/(2*rs);
        let d2 = 9, km = -1; for(let k=0;k<=nt;k++) if(al[k] >= 0 && h[k] < d2){ d2 = h[k]; km = k; }
        if(km >= 0){ let d = d2; if(km > 0 && km < nt && h[km-1] < 8 && h[km+1] < 8 && al[km-1] >= 0 && al[km+1] >= 0){ const a = h[km-1]**2, b = d2*d2, c = h[km+1]**2, p = a-2*b+c; if(p > 0) d = Math.sqrt(Math.max(0, b-(a-c)*(a-c)/(8*p))); }
          en = dg(d, g[km]); }
        for(let k=1;k<=nt;k++) if((al[k] >= 0) !== (al[k-1] >= 0) && h[k] < 8 && h[k-1] < 8){ const w = al[k-1]/(al[k-1]-al[k]); en = Math.max(en, dg(h[k-1]+(h[k]-h[k-1])*w, g[k-1]+(g[k]-g[k-1])*w)); }
        V[j*nx+i] = Math.max(-.3, en); } }
    return {V, nx, ny, x0, y0, adim}; }
  // eş örtülme parçaları (yürüyen kareler): [x1,y1,x2,y2, …] boylam, enlem
  function egri(G, z){ const {V, nx, ny, x0, y0, adim} = G, out = []; for(let j=0;j<ny-1;j++) for(let i=0;i<nx-1;i++){ const a = V[j*nx+i]-z, b = V[j*nx+i+1]-z, c = V[(j+1)*nx+i+1]-z, d = V[(j+1)*nx+i]-z, p = [];
      if((a > 0) !== (b > 0)) p.push([i+a/(a-b), j]); if((b > 0) !== (c > 0)) p.push([i+1, j+b/(b-c)]); if((c > 0) !== (d > 0)) p.push([i+d/(d-c), j+1]); if((d > 0) !== (a > 0)) p.push([i, j+a/(a-d)]);
      for(let k=0;k+1<p.length;k+=2) out.push(x0+p[k][0]*adim, y0+p[k][1]*adim, x0+p[k+1][0]*adim, y0+p[k+1][1]*adim); } return out; }
  // bir yerden görünüş: başlangıç, en büyük an, bitiş, tam (halkalı) evre. Ufkun altındaki bölüm sayılmaz
  function yerel(s, n){ const f = t => { const o = H.ortme(2, t, n); o.t = t; o.ust = o.gunes > -.83; return o; }, N = Math.ceil((s.y1-s.y0)/(2*DK)); let en = null, bas = null, son = null, once = null;
    const kok = (g, a, b) => { const ga = g(a); for(let k=0;k<20;k++){ const c = (a+b)/2; if(g(c) === ga) a = c; else b = c; } return (a+b)/2; }, var_ = t => { const o = f(t); return o.pay > 0 && o.ust; };
    for(let i=0;i<=N;i++){ const t = s.y0+(s.y1-s.y0)*i/N, o = f(t), v = o.pay > 0 && o.ust; if(v && !bas) bas = once ? kok(var_, once.t, t) : t; if(!v && bas && !son) son = kok(var_, once.t, t); if(v && (!en || o.d < en.d)) en = o; once = o; }
    if(!en) return null; if(!son) son = s.y1;
    let a = Math.max(bas, en.t-2*DK), b = Math.min(son, en.t+2*DK); for(let k=0;k<40;k++){ const c = a+(b-a)*.382, d = a+(b-a)*.618; if(f(c).d < f(d).d) b = d; else a = c; } const z = f((a+b)/2); if(z.pay > 0 && z.ust && z.d < en.d) en = z;
    const mer = t => { const o = f(t); return o.ust && o.d < Math.abs(o.rm-o.rs); }, out = {bas, son, t: en.t, pay: en.pay, al: en.gunes, dogarken: f(bas).gunes < -.7, batarken: f(son).gunes < -.7, tur: "parcali", sure: 0};
    if(mer(en.t)){ out.tur = en.rm >= en.rs ? "tam" : "halkali"; const u = 12*DK, g0 = kok(mer, en.t, en.t-u), g1 = kok(mer, en.t, en.t+u); out.sure = (g1-g0)*86400; }
    return out; }
  /* ay tutulması ve buluşma: nereden görünür. Cismin yönü yerle dönen eksende; yükseklik, gözlemcinin yeri dahil (derece) */
  const yerle = (i, t) => { const X = H.yer(i, t), th = H.yildiz(t, 0), c = Math.cos(th), s = Math.sin(th), y = X[1]*ce-X[2]*se, z = X[1]*se+X[2]*ce; return [c*X[0]+s*y, -s*X[0]+c*y, z]; };
  const birim = (la, lo) => [Math.cos(la*RAD)*Math.cos(lo*RAD), Math.cos(la*RAD)*Math.sin(lo*RAD), Math.sin(la*RAD)];
  const yuk = (X, e) => { const x = X[0]-R*e[0], y = X[1]-R*e[1], z = X[2]-R*e[2]; return Math.asin((x*e[0]+y*e[1]+z*e[2])/Math.sqrt(x*x+y*y+z*z))/RAD+.57; };
  const tepe = (i, t) => { const n = yerde(H.yer(i, t), t); n.t = t; return n; };
  // ay tutulmasının sınırları: gölgeye giriş ve çıkış, tam evre
  function aySinir(e){ const tur = t => { const g = H.golge(2, t); return !g || g.tur === "yari" ? 0 : g.tur === "tam" ? 2 : 1; }; let m = 0, en = 1e9; for(let q=-.2;q<=.2;q+=2*DK){ const g = H.golge(2, e+q); if(g && g.q < en){ en = g.q; m = q; } }
    const t = e+m, k = tur(t); if(!k) return null; const bul = (es, y) => { let a = t, b = t+y*.35; for(let i=0;i<22;i++){ const c = (a+b)/2; if(tur(c) >= es) a = c; else b = c; } return a; };
    return {tur: "ay", en: t, y0: bul(1, -1), y1: bul(1, 1), tam0: k === 2 ? bul(2, -1) : null, tam1: k === 2 ? bul(2, 1) : null}; }
  const bulusSinir = t => { const b = H.J.bulusma.reduce((a, q) => Math.abs(q[0]-t) < Math.abs(a[0]-t) ? q : a); return {tur: "bulus", en: b[0], y0: Math.max(0, b[0]-.125), y1: Math.min(H.son, b[0]+.125), yayilim: b[1]}; };
  const anlar = s => { if(!s.anlar) s.anlar = Array.from({length: s.tur === "ay" ? 13 : 25}, (_, i, k = s.tur === "ay" ? 12 : 24) => { const t = s.y0+(s.y1-s.y0)*i/k; return {t, C: [0,1,2,3].map(q => yerle(q, t))}; }); return s.anlar; };
  /* yerin iki ölçüsü (derece; artıysa sağlanır). ay: a = bir bölümü, b = tümü görünür. bulus: a = üçü birden ufkun üstünde ve 8°'den dar alanda, b = üstelik hava karanlık */
  const dar = (C, e) => { const v = [0,1,2].map(i => [C[i][0]-R*e[0], C[i][1]-R*e[1], C[i][2]-R*e[2]]); return Math.max(GokHesap.aci(v[0], v[1]), GokHesap.aci(v[0], v[2]), GokHesap.aci(v[1], v[2]))/RAD; };
  function olcu(s, e){ let a = -90, b = s.tur === "ay" ? 90 : -90; for(const {C} of anlar(s)){ if(s.tur === "ay"){ const h = yuk(C[2], e); a = Math.max(a, h); b = Math.min(b, h); } else { let h = Math.min(yuk(C[0], e), yuk(C[1], e), yuk(C[2], e)); if(h > b) h = Math.min(h, 3*(8-dar(C, e))); a = Math.max(a, h); if(h > b) b = Math.max(b, Math.min(h, -12-yuk(C[3], e))); } } return [a, b]; }
  function gorunurluk(s, adim = 2){ const x0 = orta-105, y0 = -72, nx = Math.round(210/adim)+1, ny = Math.round(156/adim)+1, a = new Float32Array(nx*ny), b = new Float32Array(nx*ny), V = new Float32Array(nx*ny), k = x => Math.max(0, Math.min(1, x/3+.5));
    for(let j=0;j<ny;j++) for(let i=0;i<nx;i++){ const q = j*nx+i, o = olcu(s, birim(y0+j*adim, x0+i*adim)); a[q] = o[0]; b[q] = o[1]; V[q] = 1-(k(o[0])*.55+k(o[1])*.45); } const G = {nx, ny, x0, y0, adim}; return {...G, V, a: {...G, V: a}, b: {...G, V: b}}; }
  const gorunur = (s, n) => s.tur === "gunes" ? !!yerel(s, n) : s.tur === "ay" ? yuk(anlar(s)[6].C[2], birim(n.lat, n.lon)) > 0 : !!H.bulusma(s.en, n);
  let KARA = null; const kara = () => KARA || (KARA = (() => { const L = []; for(let la=Math.ceil(B[1]);la<B[3] && la<88;la+=2) for(let lo=Math.ceil(B[0]);lo<B[2];lo+=2){ const n = {lat: la, lon: lo}; if(karaMi(n)) L.push(n); } return L; })());
  const butun = () => { const L = []; for(let la=-80;la<=80;la+=8) for(let lo=-180;lo<180;lo+=8) L.push({lat: la, lon: sar(lo, orta)}); return L; };
  // olayın en iyi göründüğü yer: önce atlastaki kara, orada hiç görünmüyorsa gezegenin herhangi bir yeri (kara: false)
  function enIyi(s, cizgi){ const sec = (L, f) => { let en = null, p = 0; for(const n of L){ const q = f(n); if(q > p){ p = q; en = n; } } return en; };
    if(s.tur === "gunes"){ const c = cizgi || yol(s).cizgi, k = c.filter(m => karaMi(m)).sort((a, b) => Math.abs(a.t-s.en)-Math.abs(b.t-s.en))[0]; if(k) return {lat: k.lat, lon: k.lon, kara: true};
      const u = sec(kara(), n => { const q = yerel(s, n); return q ? q.pay : 0; }); if(u) return {...u, kara: true}; const o = c[c.length>>1] || tepe(2, s.en); return {lat: o.lat, lon: o.lon, kara: false}; }
    const f = s.tur === "ay" ? n => { const e = birim(n.lat, n.lon), h = yuk(anlar(s)[6].C[2], e); return h > 0 ? h : Math.max(0, olcu(s, e)[0])/100; }
      : n => { const e = birim(n.lat, n.lon); let p = 0; for(const {C} of anlar(s)){ const h = Math.min(yuk(C[0], e), yuk(C[1], e), yuk(C[2], e)); if(h < 0) continue; p = Math.max(p, Math.min(1, .2+h/15)/(1+dar(C, e)+(yuk(C[3], e) < -12.6 ? 0 : 6))); } return p; };
    const k = sec(kara(), f); if(k) return {...k, kara: true}; const o = s.tur === "ay" ? tepe(2, s.en) : sec(butun(), f) || tepe(2, s.en); return {lat: o.lat, lon: o.lon, kara: false}; }
  // aynı türden, atlastaki karadan görünen sonraki ya da önceki olay (tutulmanın ortası, buluşmada karanlık an görünmeli)
  function araTur(tur, t, yon){ if(tur === "gunes") return ara(t, yon); const uy = s => s && kara().some(n => { const e = birim(n.lat, n.lon); return (tur === "ay" ? yuk(anlar(s)[6].C[2], e) : olcu(s, e)[1]) > 3; });
    if(tur === "bulus"){ const L = H.J.bulusma.filter(b => b[1] <= 4 && (yon > 0 ? b[0] > t : b[0] < t)); if(yon < 0) L.reverse(); for(const b of L){ const s = bulusSinir(b[0]); if(uy(s)) return s; } return null; }
    for(let k=0;k<30;k++){ const a = yon > 0 ? t+k*60 : t-(k+1)*60; if(a+60 < 0 || a > H.son) return null; const L = H.evreAnlari(Math.max(0, a), a < 0 ? 60+a : 60).filter(e => e.dolu && (yon > 0 ? e.t > t : e.t < t)); if(yon < 0) L.reverse(); for(const e of L){ const s = aySinir(e.t); if(uy(s)) return s; } } return null; }
  const olay = (tur, t) => tur === "ay" ? aySinir(t) : tur === "bulus" ? bulusSinir(t) : sinirlar(t);
  // ay tutulmasının bir yerden hali: ayın ufkun üstünde olduğu bölüm
  function ayYerel(s, n){ const e = birim(n.lat, n.lon), h = t => yuk(yerle(2, t), e), N = 60; let a = null, b = null, en = null; const kok = (x, y) => { const p = h(x) > 0; for(let k=0;k<18;k++){ const c = (x+y)/2; if((h(c) > 0) === p) x = c; else y = c; } return (x+y)/2; };
    for(let i=0, o=null;i<=N;i++){ const t = s.y0+(s.y1-s.y0)*i/N, v = h(t) > 0; if(v && a === null) a = o === null ? t : kok(o, t); if(!v && a !== null && b === null) b = kok(o, t); if(v && (en === null || Math.abs(t-s.en) < Math.abs(en-s.en))) en = t; o = t; }
    if(a === null) return null; return {bas: a, son: b === null ? s.y1 : b, t: h(s.en) > 0 ? s.en : en, al: h(h(s.en) > 0 ? s.en : en), dogarken: a > s.y0, batarken: b !== null}; }
  return {olay, araTur, enIyi, gorunur, gorunurluk, ayYerel, tepe, olcu: (s, n) => olcu(s, birim(n.lat, n.lon)), an, merkez, kenar, sinirlar, ara, yol, izgara, egri, yerel, haritadan, icinde};
}

/* --- ekran: harita (A) app.js'ten gelir: svg, kart, donusum(), ciz(), sigdir(), goge(n, t), kapandi() --- */
function kur(H, B, A){
  const h = hesap(H, B, A.karaMi), svg = A.svg, kart = A.kart; let s = null, n = null, T = 0, L = null, G = null, esler = [], is = 0, tepeN = null, iyi = null;
  const tarihY = (t, lon) => { const d = H.tarih(t, lon); return `${d.gun} ${AYLAR[d.ay]}, ${d.yil}. yıl`; }, saatY = (t, lon) => { const m = Math.floor(H.tarih(t, lon).saat*60); return `${iki(Math.floor(m/60))}:${iki(m%60)}`; };
  const yerY = p => `${v1(Math.abs(p.lat))}°${p.lat >= 0 ? "K" : "G"} ${v1(Math.abs(p.lon))}°${p.lon >= 0 ? "D" : "B"}`, sureY = x => { x = Math.round(x); return x < 60 ? `${x} sn` : `${Math.floor(x/60)} dk ${x%60} sn`; };
  kart.innerHTML = `<div class="olc-ust"><div><b id="tut-ad"></b><span id="tut-tarih"></span></div><button class="ikon" id="tut-kapat" aria-label="Tutulma yolunu kapat"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg></button></div>
   <div id="tut-yer" aria-live="polite"></div><label class="tut-an"><span id="tut-ne">Gölge</span><input type="range" id="tut-kay" min="0" max="1000" aria-label="Olayın anı"><b id="tut-saat"></b></label>
   <div class="olc-dugmeler"><button id="tut-once">Önceki</button><button id="tut-gok">Buradan izle</button><button id="tut-sonra">Sonraki</button></div>`;
  const $ = q => kart.querySelector(q);
  const nk = P => "M"+P.map(q => q[0].toFixed(3)+","+(-q[1]).toFixed(3)).join("L")+"Z";
  const saatler = () => { $("#tut-saat").textContent = saatY(T, n.lon); $("#tut-kay").value = Math.round((T-s.y0)/(s.y1-s.y0)*1000); };
  function golgeCiz(){ if(s.tur !== "gunes"){ const p = h.tepe(2, T), g = svg.querySelector("#tut-golge"); if(g) g.innerHTML = `<path class="tepe" d="M${p.lon.toFixed(3)},${(-p.lat).toFixed(3)}h0"/>`; tepeN = p; saatler(); return; }
    tepeN = null; const a = h.an(T), m = h.merkez(a), g = svg.querySelector("#tut-golge"); if(!g) return; const o = m ? m.lon : (B[0]+B[2])/2;
    svg.querySelector(".yari").setAttribute("d", nk(h.kenar(a, 1, 72, o))); g.innerHTML = (m ? `<path class="tamg" d="${nk(h.kenar(a, -1, 24, o))}"/>` : "");
    saatler(); }
  // koordinat satırı: olayın en iyi göründüğü yerde değilsek oraya götüren düğme
  const basY = () => `<div class="tut-bas"><b>${yerY(n)}${n.lon < B[0] || n.lon > B[2] || n.lat < B[1] || n.lat > B[3] ? " · atlasın dışında" : ""}</b>${iyi && Math.hypot(iyi.lat-n.lat, iyi.lon-n.lon) > .05 ? `<button id="tut-iyi">${s.tur === "gunes" ? "Yola git" : "En iyi yere git"}</button>` : ""}</div>`;
  const disi = () => iyi && !iyi.kara ? " Atlastaki karadan görünmüyor." : "";
  function yerYaz(){ if(s.tur !== "gunes") return yerYaz2(); const y = L = h.yerel(s, n), e = $("#tut-yer"); $("#tut-gok").disabled = !y; $("#tut-tarih").textContent = tarihY(y ? y.t : s.en, n.lon) + (h.sonYol.tur === "karma" ? " · yolu yer yer tam, yer yer halkalı" : "");
    if(!y){ e.innerHTML = `${basY()}<p>Bu noktadan görünmez.${disi()}</p>`; return; }
    const pay = y.tur === "tam" ? "Güneş bütünüyle örtülür" : `Güneş yüzeyinin %${v1(y.pay*100, y.pay < .1 ? 1 : 0)} kadarı örtülür`;
    e.innerHTML = `${basY()}<p>${pay}${y.sure ? `, ${y.tur === "tam" ? "tam evre" : "halka"} ${sureY(y.sure)} sürer` : ""}.</p><p class="saat"><span>${y.dogarken ? "Güneş tutulmuş doğar" : "başlar"} ${saatY(y.bas, n.lon)}</span><span>en büyük ${saatY(y.t, n.lon)}</span><span>${y.batarken ? "tutulmuş batar" : "biter"} ${saatY(y.son, n.lon)}</span></p>`; }
  function yerYaz2(){ const e = $("#tut-yer"), ay = s.tur === "ay", y = L = ay ? h.ayYerel(s, n) : H.bulusma(s.en, n); $("#tut-gok").disabled = !y; $("#tut-tarih").textContent = tarihY(y ? y.t : s.en, n.lon) + (ay ? "" : ` · merkezden ${v1(s.yayilim)}°`);
    if(!y){ e.innerHTML = `${basY()}<p>Bu noktadan görünmez.${disi()}</p>`; return; }
    if(!ay){ e.innerHTML = `${basY()}<p>Üç ay ${v1(y.yayilim)}° içinde, ${y.gunes < -12 ? "gece" : y.gunes > -.8 ? "ama gündüz" : "alacakaranlıkta"}.</p><p class="saat"><span>en dar ${saatY(y.t, n.lon)}</span></p>`; return; }
    const tamSaat = s.tam0 !== null && y.bas < s.tam1 && y.son > s.tam0 ? `<span>tam ${saatY(Math.max(y.bas, s.tam0), n.lon)} ile ${saatY(Math.min(y.son, s.tam1), n.lon)} arası</span>` : "";
    e.innerHTML = `${basY()}<p>${y.dogarken || y.batarken ? "Bir bölümü görünür" : "Tümü görünür"}; ay ufkun ${Math.max(0, Math.round(y.al))}° üstünde.</p><p class="saat"><span>${y.dogarken ? "tutulmuş doğar" : "başlar"} ${saatY(y.bas, n.lon)}</span>${tamSaat}<span>${y.batarken ? "tutulmuş batar" : "biter"} ${saatY(y.son, n.lon)}</span></p>`; }
  const resim = (G, V) => { const c = document.createElement("canvas"); c.width = G.nx; c.height = G.ny; const x = c.getContext("2d"), I = x.createImageData(G.nx, G.ny); for(let j=0;j<G.ny;j++) for(let i=0;i<G.nx;i++) I.data[4*((G.ny-1-j)*G.nx+i)+3] = 150*Math.max(0, V[j*G.nx+i]); x.putImageData(I, 0, 0);
    return `<image href="${c.toDataURL()}" x="${G.x0-G.adim/2}" y="${-(G.y0+(G.ny-.5)*G.adim)}" width="${G.nx*G.adim}" height="${G.ny*G.adim}" preserveAspectRatio="none"/>`; };
  const esYol = e => { let d = ""; for(let k=0;k<e.p.length;k+=4) d += `M${e.p[k].toFixed(2)},${(-e.p[k+1]).toFixed(2)}L${e.p[k+2].toFixed(2)},${(-e.p[k+3]).toFixed(2)}`; return `<path class="es${e.dis ? " dis" : ""}" d="${d}"/>`; };
  // ay tutulması ve buluşma: görünmeyen yer karanlık; kesikli çizgi görünme sınırı, düz çizgi tümünün (buluşmada gecenin) sınırı
  function goster2(nokta){ G = h.gorunurluk(s); h.sonYol = {tur: s.tur, cizgi: []}; iyi = h.enIyi(s); esler = [{p: h.egri(G.a, 0), ad: "sınır", dis: true}, {p: h.egri(G.b, 0), ad: s.tur === "ay" ? "tümü" : "gece"}];
    n = nokta && h.gorunur(s, nokta) ? nokta : {lat: iyi.lat, lon: iyi.lon}; svg.innerHTML = `<g id="tut-g">${resim(G, G.V)}${esler.map(esYol).join("")}<g id="tut-golge"></g></g><g id="tut-yazi"></g>`;
    $("#tut-ad").textContent = s.tur === "bulus" ? "Üç ayın buluşması" : s.tam0 !== null ? "Büyük ayın tam tutulması" : "Büyük ayın parçalı tutulması"; $("#tut-ne").textContent = "An"; yerYaz(); T = L ? L.t : s.en; golgeCiz(); A.ciz(); }
  function goster(yeni, nokta, kal){ s = yeni; if(s.tur !== "gunes") return goster2(nokta || n); $("#tut-ne").textContent = "Gölge"; const Y = h.yol(s); G = h.izgara(s); esler = [.01, .25, .5, .75].map(z => ({p: h.egri(G, z), dis: z < .02, ad: z < .02 ? "sınır" : "%"+z*100}));
    const icte = Y.cizgi.filter(h.icinde), en = icte.sort((a, b) => Math.abs(a.t-s.en)-Math.abs(b.t-s.en))[0]; iyi = h.enIyi(s, Y.cizgi); if(nokta) n = kal && !h.gorunur(s, nokta) ? {lat: iyi.lat, lon: iyi.lon} : nokta; else if(!n) n = en || {lat: (B[1]+B[3])/2, lon: (B[0]+B[2])/2};
    svg.innerHTML = `<g id="tut-g">${resim(G, G.V)}${esler.map(esYol).join("")}
      <path class="yari"/><path class="yol" d="${Y.cokgen.map(nk).join("")}"/><g id="tut-golge"></g></g><g id="tut-yazi"></g>`;
    h.sonYol = Y; $("#tut-ad").textContent = AD[Y.tur]; yerYaz(); T = L ? L.t : s.en; golgeCiz(); A.ciz(); }
  function ciz(){ if(!s) return; const d = A.donusum(); svg.querySelector("#tut-g").setAttribute("transform", `matrix(${d.a} 0 0 ${d.b} ${d.e} ${d.f})`);
    const X = lon => d.e+lon*d.a, Y = lat => d.f-lat*d.b, w = A.gorunen(), hx = w.w*.8, dolu = []; let y = "";
    // eğri yazısı: ekranın sağına yakın, serbest alanda kalan parçaya
    for(const e of esler){ for(const yan of s.tur === "gunes" ? [1, -1] : [0]){ let en = null, ed = 1e9; for(let k=0;k<e.p.length;k+=4){ const px = X(e.p[k]), py = Y(e.p[k+1]); if(px < 26 || px > w.w-26 || py < w.ust+14 || py > w.alt-14 || dolu.some(q => Math.abs(q[0]-px) < 40 && Math.abs(q[1]-py) < 15)) continue; const c = h.sonYol.cizgi.length ? h.sonYol.cizgi.reduce((q, m) => Math.abs(m.lon-e.p[k]) < Math.abs(q.lon-e.p[k]) ? m : q).lat : 0; if((e.p[k+1]-c)*yan < 0) continue; const m = Math.abs(px-hx); if(m < ed){ ed = m; en = [px, py]; } }
      if(en) dolu.push(en), y += `<text x="${en[0].toFixed(1)}" y="${(en[1]+4).toFixed(1)}">${e.ad}</text>`; } }
    if(tepeN){ const a = X(tepeN.lon), b = Y(tepeN.lat); if(a > 40 && a < w.w-40 && b > w.ust+20 && b < w.alt-10) y += `<text x="${a.toFixed(1)}" y="${(b-11).toFixed(1)}">ay tepede</text>`; }
    svg.querySelector("#tut-yazi").innerHTML = y+`<circle cx="${X(n.lon).toFixed(1)}" cy="${Y(n.lat).toFixed(1)}" r="6.5"/>`; }
  // ağır iş kart çizildikten sonra
  function sonra(f){ const k = ++is; kart.classList.add("bekle"); setTimeout(() => { if(k !== is || !A.acik()) return; try{ f(); } finally { kart.classList.remove("bekle"); } }, 30); }
  function gec(yon){ sonra(() => { const y = h.araTur(s.tur, s.en+yon*(s.tur === "bulus" ? .5 : 2), yon); if(y) goster(y); else A.bildir(yon > 0 ? "Takvimin sonuna gelindi" : "Takvimin başına gelindi"); }); }
  $("#tut-once").addEventListener("click", () => gec(-1)); $("#tut-sonra").addEventListener("click", () => gec(1)); $("#tut-kapat").addEventListener("click", A.kapat);
  $("#tut-gok").addEventListener("click", () => { if(L) A.goge(n, L.t, s.tur); });
  $("#tut-yer").addEventListener("click", e => { if(e.target.id === "tut-iyi" && s){ nokta({lat: iyi.lat, lon: iyi.lon}); if(!iyi.kara) A.bildir("Olayın yeri atlasın kapsadığı karaların dışında"); } });
  function nokta(p){ if(!s) return; n = p; yerYaz(); golgeCiz(); if(L){ T = L.t; golgeCiz(); } A.ciz(); }
  $("#tut-kay").addEventListener("input", e => { if(!s) return; T = s.y0+(s.y1-s.y0)*e.target.value/1000; golgeCiz(); });
  return {ac(t, nokta, tam, tur = "gunes"){ is++; s = null; svg.innerHTML = ""; n = nokta; $("#tut-ad").textContent = "Hesaplanıyor…"; $("#tut-tarih").textContent = ""; $("#tut-yer").innerHTML = "";
      sonra(() => { const y = tam ? h.olay(tur, t) : h.ara(t, 1) || h.ara(t, -1); if(y) goster(y, nokta, tam); A.sigdir(); }); },
    kapat(){ is++; s = null; svg.innerHTML = ""; }, ciz, nokta,
    _: {h, durum: () => ({s, n, T, L, tur: h.sonYol && h.sonYol.tur, cizgi: h.sonYol && h.sonYol.cizgi, G})}};
}
window.Tutulma = {kur, hesap};
})();
