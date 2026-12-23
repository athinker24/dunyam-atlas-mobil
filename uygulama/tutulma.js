/* Güneş tutulmasının yolu, atlas haritasının üstünde (23 Aralık; sahibi: "Tutulmayi yap").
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
    return {en: e+m, m0: bul(R-.5, -1), m1: bul(R-.5, 1), y0: bul(R+yg, -1), y1: bul(R+yg, 1)}; }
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
  return {an, merkez, kenar, sinirlar, ara, yol, izgara, egri, yerel, haritadan, icinde};
}

/* --- ekran: harita (A) app.js'ten gelir: svg, kart, donusum(), ciz(), sigdir(), goge(n, t), kapandi() --- */
function kur(H, B, A){
  const h = hesap(H, B, A.karaMi), svg = A.svg, kart = A.kart; let s = null, n = null, T = 0, L = null, G = null, esler = [], is = 0;
  const tarihY = (t, lon) => { const d = H.tarih(t, lon); return `${d.gun} ${AYLAR[d.ay]}, ${d.yil}. yıl`; }, saatY = (t, lon) => { const m = Math.floor(H.tarih(t, lon).saat*60); return `${iki(Math.floor(m/60))}:${iki(m%60)}`; };
  const yerY = p => `${v1(Math.abs(p.lat))}°${p.lat >= 0 ? "K" : "G"} ${v1(Math.abs(p.lon))}°${p.lon >= 0 ? "D" : "B"}`, sureY = x => { x = Math.round(x); return x < 60 ? `${x} sn` : `${Math.floor(x/60)} dk ${x%60} sn`; };
  kart.innerHTML = `<div class="olc-ust"><div><b id="tut-ad"></b><span id="tut-tarih"></span></div><button class="ikon" id="tut-kapat" aria-label="Tutulma yolunu kapat"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg></button></div>
   <div id="tut-yer" aria-live="polite"></div><label class="tut-an"><span>Gölge</span><input type="range" id="tut-kay" min="0" max="1000" aria-label="Gölgenin anı"><b id="tut-saat"></b></label>
   <div class="olc-dugmeler"><button id="tut-once">Önceki</button><button id="tut-gok">Buradan izle</button><button id="tut-sonra">Sonraki</button></div>`;
  const $ = q => kart.querySelector(q);
  const nk = P => "M"+P.map(q => q[0].toFixed(3)+","+(-q[1]).toFixed(3)).join("L")+"Z";
  function golgeCiz(){ const a = h.an(T), m = h.merkez(a), g = svg.querySelector("#tut-golge"); if(!g) return; const o = m ? m.lon : (B[0]+B[2])/2;
    svg.querySelector(".yari").setAttribute("d", nk(h.kenar(a, 1, 72, o))); g.innerHTML = (m ? `<path class="tamg" d="${nk(h.kenar(a, -1, 24, o))}"/>` : "");
    $("#tut-saat").textContent = saatY(T, n.lon); $("#tut-kay").value = Math.round((T-s.y0)/(s.y1-s.y0)*1000); }
  function yerYaz(){ const y = L = h.yerel(s, n), e = $("#tut-yer"); $("#tut-gok").disabled = !y; $("#tut-tarih").textContent = tarihY(y ? y.t : s.en, n.lon) + (h.sonYol.tur === "karma" ? " · yolu yer yer tam, yer yer halkalı" : "");
    if(!y){ e.innerHTML = `<b>${yerY(n)}</b><p>Bu noktadan görünmez. Başka bir yere dokun.</p>`; return; }
    const pay = y.tur === "tam" ? "Güneş bütünüyle örtülür" : `Güneş yüzeyinin %${v1(y.pay*100, y.pay < .1 ? 1 : 0)} kadarı örtülür`;
    e.innerHTML = `<b>${yerY(n)}</b><p>${pay}${y.sure ? `, ${y.tur === "tam" ? "tam evre" : "halka"} ${sureY(y.sure)} sürer` : ""}.</p><p class="saat"><span>${y.dogarken ? "Güneş tutulmuş doğar" : "başlar"} ${saatY(y.bas, n.lon)}</span><span>en büyük ${saatY(y.t, n.lon)}</span><span>${y.batarken ? "tutulmuş batar" : "biter"} ${saatY(y.son, n.lon)}</span></p>`; }
  function goster(yeni, nokta){ s = yeni; const Y = h.yol(s); G = h.izgara(s); esler = [.01, .25, .5, .75].map(z => ({z, p: h.egri(G, z)}));
    const icte = Y.cizgi.filter(h.icinde), en = icte.sort((a, b) => Math.abs(a.t-s.en)-Math.abs(b.t-s.en))[0]; if(nokta) n = nokta; else if(!n) n = en || {lat: (B[1]+B[3])/2, lon: (B[0]+B[2])/2};
    // karartma: ızgara küçük bir resme, tarayıcı yumuşatarak büyütür
    const c = document.createElement("canvas"); c.width = G.nx; c.height = G.ny; const x = c.getContext("2d"), I = x.createImageData(G.nx, G.ny); for(let j=0;j<G.ny;j++) for(let i=0;i<G.nx;i++) I.data[4*((G.ny-1-j)*G.nx+i)+3] = 150*Math.max(0, G.V[j*G.nx+i]); x.putImageData(I, 0, 0);
    svg.innerHTML = `<g id="tut-g"><image href="${c.toDataURL()}" x="${G.x0-G.adim/2}" y="${-(G.y0+(G.ny-.5)*G.adim)}" width="${G.nx*G.adim}" height="${G.ny*G.adim}" preserveAspectRatio="none"/>
      ${esler.map(e => { let d = ""; for(let k=0;k<e.p.length;k+=4) d += `M${e.p[k].toFixed(2)},${(-e.p[k+1]).toFixed(2)}L${e.p[k+2].toFixed(2)},${(-e.p[k+3]).toFixed(2)}`; return `<path class="es${e.z < .02 ? " dis" : ""}" d="${d}"/>`; }).join("")}
      <path class="yari"/><path class="yol" d="${Y.cokgen.map(nk).join("")}"/><g id="tut-golge"></g></g><g id="tut-yazi"></g>`;
    h.sonYol = Y; $("#tut-ad").textContent = AD[Y.tur]; yerYaz(); T = L ? L.t : s.en; golgeCiz(); A.ciz(); }
  function ciz(){ if(!s) return; const d = A.donusum(); svg.querySelector("#tut-g").setAttribute("transform", `matrix(${d.a} 0 0 ${d.b} ${d.e} ${d.f})`);
    const X = lon => d.e+lon*d.a, Y = lat => d.f-lat*d.b, w = A.gorunen(), hx = w.w*.8, dolu = []; let y = "";
    // eğri yazısı: ekranın sağına yakın, serbest alanda kalan parçaya
    for(const e of esler){ for(const yan of [1, -1]){ let en = null, ed = 1e9; for(let k=0;k<e.p.length;k+=4){ const px = X(e.p[k]), py = Y(e.p[k+1]); if(px < 26 || px > w.w-26 || py < w.ust+14 || py > w.alt-14 || dolu.some(q => Math.abs(q[0]-px) < 40 && Math.abs(q[1]-py) < 15)) continue; const c = h.sonYol.cizgi.length ? h.sonYol.cizgi.reduce((q, m) => Math.abs(m.lon-e.p[k]) < Math.abs(q.lon-e.p[k]) ? m : q).lat : 0; if((e.p[k+1]-c)*yan < 0) continue; const m = Math.abs(px-hx); if(m < ed){ ed = m; en = [px, py]; } }
      if(en) dolu.push(en), y += `<text x="${en[0].toFixed(1)}" y="${(en[1]+4).toFixed(1)}">${e.z < .02 ? "sınır" : "%"+e.z*100}</text>`; } }
    svg.querySelector("#tut-yazi").innerHTML = y+`<circle cx="${X(n.lon).toFixed(1)}" cy="${Y(n.lat).toFixed(1)}" r="6.5"/>`; }
  // ağır iş kart çizildikten sonra
  function sonra(f){ const k = ++is; kart.classList.add("bekle"); setTimeout(() => { if(k !== is || !A.acik()) return; try{ f(); } finally { kart.classList.remove("bekle"); } }, 30); }
  function gec(yon){ sonra(() => { const y = h.ara(s.en+yon*2, yon); if(y) goster(y); else A.bildir(yon > 0 ? "Takvimin sonuna gelindi" : "Takvimin başına gelindi"); }); }
  $("#tut-once").addEventListener("click", () => gec(-1)); $("#tut-sonra").addEventListener("click", () => gec(1)); $("#tut-kapat").addEventListener("click", A.kapat);
  $("#tut-gok").addEventListener("click", () => { if(L) A.goge(n, L.t); });
  $("#tut-kay").addEventListener("input", e => { if(!s) return; T = s.y0+(s.y1-s.y0)*e.target.value/1000; golgeCiz(); });
  return {ac(t, nokta, tam){ is++; s = null; svg.innerHTML = ""; n = nokta; $("#tut-ad").textContent = "Tutulma aranıyor…"; $("#tut-tarih").textContent = ""; $("#tut-yer").innerHTML = "";
      sonra(() => { const y = tam ? h.sinirlar(t) : h.ara(t, 1) || h.ara(t, -1); if(y) goster(y, nokta); A.sigdir(); }); },
    kapat(){ is++; s = null; svg.innerHTML = ""; }, ciz, nokta(p){ if(!s) return; n = p; yerYaz(); golgeCiz(); if(L){ T = L.t; golgeCiz(); } A.ciz(); },
    _: {h, durum: () => ({s, n, T, L, tur: h.sonYol && h.sonYol.tur, cizgi: h.sonYol && h.sonYol.cizgi, G})}};
}
window.Tutulma = {kur, hesap};
})();
