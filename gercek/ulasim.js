/* Gerçek Dünya ulaşımı: hesap (29 Aralık; sahibi: "Ulaşım katmanını gerçek dünyaya da ekle"). Üretici gercek/uret/ulasim.py,
   kurallar Dünyam'ınki (uretim/ulasim/kural.py; Dünyam uygulamasında app.js ulasim bölümü). Bu dosya iki yerde çalışır:
   sayfada (app.js: hücre okuma, geçilebilirlik haritası) ve ayrı iş parçacığında (Worker: rota). Dünya ızgarası Dünyam'ınkinin
   3,5 katı (3,3 milyon hücre); rota hesabı ana parçacıkta haritayı dondururdu.
   Fark: 180° boylamında ızgara kapanır; dar boğazlar (sınıf + 16) tekneye deniz, yürüyene kara; gemi kara dilinin köşesinden
   geçmez, üstünden atlamaz; arama A* (kuş uçuşu / en yüksek hız alt sınırı), sonucu Dijkstra ile aynı. */
(function(kok){
"use strict";
const RK = 6371.0, RAD = Math.PI/180;
const Y0 = [[0,1],[1,0],[1,1],[1,-1],[1,2],[2,1],[1,-2],[2,-1]], YON = [...Y0, ...Y0.map(([a, b]) => [-a, -b])];
const ARA = YON.map(([di, dj]) => Math.abs(di) + Math.abs(dj) !== 3 ? null
  : [[Math.abs(di) === 2 ? Math.sign(di) : 0, Math.abs(dj) === 2 ? Math.sign(dj) : 0], [Math.abs(di) === 1 ? di : Math.sign(di), Math.abs(dj) === 1 ? dj : Math.sign(dj)]]);

// ham piksel (RGBA) dizilerinden hücreler; v: {J ulasim.json, a, b, c, ruzgar, akinti (RGBA), dh deniz_hava.json, NJ nehir ağı}
function hucreler(v){ const Z = v.J.izgara, w = Z.w, h = Z.h, n = w*h;
  const U = {w, h, n, B: Z.bounds, K: v.J.kurallar, sinif: new Uint8Array(n), bogaz: new Uint8Array(n), egim: new Uint8Array(n), nq: new Uint8Array(n),
    bit: new Uint32Array(n), bit2: new Uint16Array(n), kor: new Uint8Array(n), NJ: v.NJ};
  for(let i = 0, q = 0; i < n; i++, q += 4){ const s = v.a[q]; U.sinif[i] = s & 15; U.bogaz[i] = s >> 4; U.egim[i] = v.a[q+1]; U.nq[i] = v.a[q+2];
    U.bit[i] = (v.b[q] << 16) | (v.b[q+1] << 8) | v.b[q+2]; U.bit2[i] = (v.c[q] << 8) | v.c[q+1]; U.kor[i] = v.c[q+2]; }
  // rüzgâr 1°, akıntı 0,5° (en yakın blok), m/s
  const r = v.dh.ruzgar, a = v.dh.akinti, m1 = 12*r.w*r.h, m2 = 12*a.w*a.h;
  U.ru = new Float32Array(m1); U.rv = new Float32Array(m1); U.au = new Float32Array(m2); U.av = new Float32Array(m2);
  for(let k = 0; k < m1; k++){ U.ru[k] = v.ruzgar[4*k]/r.olcek - r.ofset; U.rv[k] = v.ruzgar[4*k+1]/r.olcek - r.ofset; }
  for(let k = 0; k < m2; k++) if(v.akinti[4*k+2]){ U.au[k] = v.akinti[4*k]/a.olcek - a.ofset; U.av[k] = v.akinti[4*k+1]/a.olcek - a.ofset; }
  U.rw = r.w; U.rh = r.h; U.aw = a.w; U.ah = a.h; U.ak = a.kuzey; U.ac = a.cozunurluk;
  return U; }

// türetilen tablolar (postMessage ile taşınan U her iki tarafta bir kez kurulur)
function kur(U){ const {w, h, B} = U, dla = (B[3]-B[1])/h, dlo = (B[2]-B[0])/w;
  U.lat = new Float64Array(h); U.lon = new Float64Array(w); U.rs = new Int32Array(h); U.rk = new Int32Array(w); U.as = new Int32Array(h); U.ako = new Int32Array(w);
  for(let y = 0; y < h; y++){ U.lat[y] = B[3] - (y + 0.5)*dla; U.rs[y] = Math.floor(90 - U.lat[y]); const s = Math.floor((U.ak - U.lat[y])/U.ac); U.as[y] = s >= 0 && s < U.ah ? s : -1; }
  for(let x = 0; x < w; x++){ U.lon[x] = B[0] + (x + 0.5)*dlo; U.rk[x] = Math.floor(U.lon[x] + 180); U.ako[x] = Math.floor((U.lon[x] + 180)/U.ac); }
  U.km = new Float64Array(h*16); U.sy = new Float64Array(h*16); U.cy = new Float64Array(h*16);
  for(let y = 0; y < h; y++) for(let k = 0; k < 16; k++){ const [di, dj] = YON[k], orta = (U.lat[y] - di*dla/2)*RAD, ku = -di*dla*RAD*RK, dg = dj*dlo*RAD*RK*Math.cos(orta), m = Math.hypot(ku, dg);
    U.km[y*16 + k] = m; U.sy[y*16 + k] = dg/m; U.cy[y*16 + k] = ku/m; }
  U.hiz = {}; nehirKur(U, U.NJ); return U; }

function nehirKur(U, NJ){ const R = NJ.hucre.length, E = NJ.a.length; U.nR = R; U.nh = Int32Array.from(NJ.hucre); U.rn = new Int32Array(U.n).fill(-1);
  for(let k = 0; k < R; k++) U.rn[U.nh[k]] = k;
  const ne = U.ne = {a: Int32Array.from(NJ.a), b: Int32Array.from(NJ.b), km: Float64Array.from(NJ.km, v => v/100), q: Float64Array.from(NJ.q), s: Float64Array.from(NJ.s, v => v/1e6),
    kol: Int32Array.from(NJ.kol), rej: Int32Array.from(NJ.rej), u0: Float64Array.from(NJ.u0, v => v/100), u1: Float64Array.from(NJ.u1, v => v/100), rejim: NJ.rejim, sure: {}, kapali: {}};
  const bas = new Int32Array(R + 1); for(let e = 0; e < E; e++){ bas[ne.a[e] + 1]++; bas[ne.b[e] + 1]++; }
  for(let k = 0; k < R; k++) bas[k + 1] += bas[k];
  const yer = bas.slice(0, R), adj = new Int32Array(2*E);
  for(let e = 0; e < E; e++){ adj[yer[ne.a[e]]++] = 2*e; adj[yer[ne.b[e]]++] = 2*e + 1; }
  U.nbas = bas; U.nadj = adj;
  U.nTem = new Int32Array(R).fill(-1); for(let e = 0; e < E; e++) for(const k of [ne.a[e], ne.b[e]]) if(U.nTem[k] < 0 || ne.q[e] > ne.q[U.nTem[k]]) U.nTem[k] = e;
  U.bagN = new Map(); U.bagW = new Map(); const ekle = (M, a, b) => { const l = M.get(a); if(l) l.push(b); else M.set(a, [b]); };
  for(const [k, c, km, yn] of NJ.bag){ const d = [km/100, Math.sin(yn/1000), Math.cos(yn/1000)]; ekle(U.bagN, k, [c, ...d]); ekle(U.bagW, c, [k, ...d]); } }

// tekne yer hızı (kural._yer_hizi), akış hızı (Manning) ve ayın kenar süreleri: Dünyam app.js ulTekne, ulNehirSure
function tekne(u, isaret, K){ let lo = isaret < 0 ? u : 0, hi = lo + 10;
  for(let k = 0; k < 60; k++){ const m = (lo + hi)/2, t = m + isaret*u, f = m*t*t - K; if(f < 0) lo = m; else hi = m; } return (lo + hi)/2; }
const ayDebi = (U, e, ay) => U.ne.q[e]*(U.ne.rejim[U.ne.rej[e]][ay]/100);
function nehirSure(U, ay){ const ne = U.ne; if(ne.sure[ay]) return ne.sure[ay];
  const K = U.K, E = ne.a.length, asagi = new Float64Array(E).fill(Infinity), yukari = new Float64Array(E).fill(Infinity), akis = new Float64Array(E), kmg = v => v*3.6*K.nehir_saat;
  for(let e = 0; e < E; e++){ const Qm = ayDebi(U, e, ay), Qx = Math.max(Qm, 1e-6), w = K.genis[0]*Math.pow(Qx, K.genis[1]);
    const d = Math.pow(Qx*K.nehir_n/(w*Math.sqrt(Math.max(ne.s[e], K.nehir_egim_alt))), 0.6), u = Qx/(w*d); akis[e] = u;
    if(Qm < K.nehir_q || u > K.nehir_v_ust || !((U.bit2[U.nh[ne.a[e]]] >> ay) & 1) || !((U.bit2[U.nh[ne.b[e]]] >> ay) & 1)) continue;
    asagi[e] = ne.km[e]/kmg(tekne(u, -1, K.nehir_guc)); yukari[e] = ne.km[e]/kmg(tekne(u, 1, K.nehir_guc)); }
  return ne.sure[ay] = {asagi, yukari, akis}; }
function nehirNeden(U, e, ay){ const S = nehirSure(U, ay); if(S.asagi[e] < Infinity) return null;
  return ayDebi(U, e, ay) < U.K.nehir_q ? "debi" : S.akis[e] > U.K.nehir_v_ust ? "cag" : "donuk"; }

// kara hücresinin hızı, km/gün (kural.Hucreler.kara_hiz). Bellek için yalnız son iki araç-ay tutulur
function karaHiz(U, arac, ay){ const ak = arac + "|" + ay; if(U.hiz[ak]) return U.hiz[ak];
  const K = U.K, k = K.kara[arac === "su" ? "yaya" : arac], f = new Float64Array(U.n), sk = arac === "su" ? K.su_kara : 1;
  const ft = K.sinif.map(s => s === "buz" ? k.buz : K.ortu[s] ?? 0);
  for(let i = 0; i < U.n; i++){ const s = U.sinif[i]; if(s < 2) continue; let v = ft[s];
    if((U.bit[i] >> ay) & 1) v *= K.islak; if((U.bit[i] >> (12 + ay)) & 1) v *= k.kar; f[i] = k.kmh*sk*k.saat*v*(U.egim[i]/255); }
  const l = Object.keys(U.hiz); if(l.length > 1) delete U.hiz[l[0]];
  return U.hiz[ak] = f; }

// yelkenli (kural.deniz_sure): uçların rüzgâr ve akıntı ortalaması; açı fonksiyonları iç çarpımla (cos 2t = 2 cos² t - 1)
function denizHiz(U, a, b, sy, cy, ay){ const c = U.K.deniz, k = c.k, w = U.w, ya = (a/w)|0, yb = (b/w)|0, xa = a - ya*w, xb = b - yb*w, r0 = ay*U.rw*U.rh, a0 = ay*U.aw*U.ah;
  const p = r0 + U.rs[ya]*U.rw + U.rk[xa], q = r0 + U.rs[yb]*U.rw + U.rk[xb], uu = (U.ru[p] + U.ru[q])/2, vv = (U.rv[p] + U.rv[q])/2;
  const W = Math.sqrt(uu*uu + vv*vv), W0 = W < c.w_ust ? W : c.w_ust, ct = W > 0 ? -(uu*sy + vv*cy)/W : 1;
  let cu = 0, cv = 0; if(U.as[ya] >= 0){ const i = a0 + U.as[ya]*U.aw + U.ako[xa]; cu += U.au[i]; cv += U.av[i]; } if(U.as[yb] >= 0){ const i = a0 + U.as[yb]*U.aw + U.ako[xb]; cu += U.au[i]; cv += U.av[i]; }
  const hz = k[0] + k[1]*W0 + k[2]*W0*ct + k[3]*W0*(2*ct*ct - 1) + k[4]*W0*W0 + (cu*sy + cv*cy)/2*86.4;
  return (hz > c.hiz_alt ? hz : c.hiz_alt)*(c.verim ?? 1); }
// ayın denizde ulaşılabilecek en yüksek hızı (A* alt sınırı için; gözeden gözeye, yön serbest)
function denizUst(U, ay){ U.dUst = U.dUst || {}; if(U.dUst[ay]) return U.dUst[ay]; const c = U.K.deniz, k = c.k; let p = 0, q = 0;
  for(let W = 0; W <= c.w_ust + 1e-9; W += c.w_ust/90) for(let t = 0; t <= 180; t += 3){ const ct = Math.cos(t*RAD); p = Math.max(p, k[0] + k[1]*W + k[2]*W*ct + k[3]*W*(2*ct*ct - 1) + k[4]*W*W); }
  for(let i = ay*U.aw*U.ah, s = i + U.aw*U.ah; i < s; i++){ const m = U.au[i]*U.au[i] + U.av[i]*U.av[i]; if(m > q) q = m; }
  return U.dUst[ay] = (Math.max(p, c.hiz_alt) + 1 + Math.sqrt(q)*86.4)*(c.verim ?? 1); }

/* en hızlı yol. hedef < 0: Dijkstra (bütün düğümler); hedef >= 0: A*. Üretici: her 60.000 düğümde bir yield (iptal için).
   Döner {d, o, oe}: süre (gün), öncül, düğüme nehir kenarıyla gelindiyse kenar kodu. */
let YER = null;   // diziler koşular arasında yeniden kullanılır (100 MB)
function* ara(U, arac, ay, kaynak, hedef = -1){
  const {n, w, h, bit2} = U, K = U.K, vk = karaHiz(U, arac, ay), su = arac === "su", binis = K.binis, nR = su ? U.nR : 0, NN = n + nR, ns = nR ? nehirSure(U, ay) : null, ne = U.ne;
  if(!YER || YER.d.length < n + U.nR) YER = {d: new Float64Array(n + U.nR), o: new Int32Array(n + U.nR), oe: new Int32Array(n + U.nR), bit: new Uint8Array(n + U.nR), hu: new Uint8Array(n)};
  const {d, o, oe, bit: bitmis, hu} = YER; d.fill(Infinity); o.fill(-1); oe.fill(-1); bitmis.fill(0);
  // hücre türü: 1 kara, 2 açık su, 0 kapalı, 3 kapalı su (donuk; köşe denetiminde sudur)
  for(let i = 0; i < n; i++){ const s = U.sinif[i]; hu[i] = s >= 2 && !(su && U.bogaz[i]) ? 1 : !su ? 0 : (bit2[i] >> ay) & 1 ? 2 : 3; }
  // A*: hedefe kuş uçuşu (kenar boyları küreye düzlemle yaklaşır, 0,999 payı bunun için). Nehir düğümünün yeri hücre merkezi,
  // kenar boyu ise nehrin hücredeki boyu: 40 km pay düşülür, kapanan düğüme daha kısa yol çıkarsa yeniden açılır
  const kk = K.kara[su ? "yaya" : arac], vKara = kk.kmh*kk.saat*Math.max(...Object.values(K.ortu), kk.buz)*(su ? K.su_kara : 1);
  const v = su ? Math.max(vKara, denizUst(U, ay), 3.6*K.nehir_saat*tekne(K.nehir_v_ust, -1, K.nehir_guc)) : vKara, kats = 0.999*2*RK/v, pay = su ? 40/v : 0;
  let sl = null, cl = null, cd = null, hs = 0, hc = 0; if(hedef >= 0){ const hy = (hedef/w)|0, hx = hedef - hy*w; sl = Float64Array.from(U.lat, a => Math.sin(a*RAD)); cl = Float64Array.from(U.lat, a => Math.cos(a*RAD));
    cd = Float64Array.from(U.lon, a => Math.cos((a - U.lon[hx])*RAD)); hs = sl[hy]; hc = cl[hy]; }
  const alt = u => { if(hedef < 0) return 0; const c = u < n ? u : U.nh[u - n], y = (c/w)|0, x = c - y*w, t = (1 - (sl[y]*hs + cl[y]*hc*cd[x]))/2; if(t <= 0) return 0; const g = kats*Math.asin(Math.sqrt(t < 1 ? t : 1)) - pay; return g > 0 ? g : 0; };
  let hk = new Float64Array(1 << 16), hd = new Int32Array(1 << 16), hn = 0;
  const it = (k, v) => { if(hn >= hk.length){ const a = new Float64Array(hk.length*2), b = new Int32Array(hk.length*2); a.set(hk); b.set(hd); hk = a; hd = b; }
    let i = hn++; while(i > 0){ const p = (i - 1) >> 1; if(hk[p] <= k) break; hk[i] = hk[p]; hd[i] = hd[p]; i = p; } hk[i] = k; hd[i] = v; };
  const al = () => { const v = hd[0], sk = hk[--hn], sd = hd[hn]; let i = 0;
    while(true){ let c = 2*i + 1; if(c >= hn) break; if(c + 1 < hn && hk[c+1] < hk[c]) c++; if(hk[c] >= sk) break; hk[i] = hk[c]; hd[i] = hd[c]; i = c; } hk[i] = sk; hd[i] = sd; return v; };
  const gev = (v, t, u, kod) => { if(t < d[v]){ d[v] = t; o[v] = u; oe[v] = kod; bitmis[v] = 0; it(t + alt(v), v); } };
  const bagS = (c, km, sy, cy) => (km ? km/denizHiz(U, c, c, sy, cy, ay) : 0) + (U.sinif[c] === 1 ? 0 : binis);
  d[kaynak] = 0; it(0, kaynak); let say = 0;
  while(hn){ const u = al(); if(bitmis[u]) continue; bitmis[u] = 1; if(u === hedef) break; const du = d[u];
    if(++say % 60000 === 0) yield say;
    if(u >= n){ const k = u - n, c = U.nh[k];
      if(hu[c] === 1) gev(c, du, u, -1);
      for(let j = U.nbas[k]; j < U.nbas[k + 1]; j++){ const kod = U.nadj[j], e = kod >> 1, yuk = kod & 1, v = n + (yuk ? ne.a[e] : ne.b[e]);
        if(d[v] > du){ const s = yuk ? ns.yukari[e] : ns.asagi[e]; if(s < Infinity) gev(v, du + s, u, kod); } }
      const L = U.bagN.get(k); if(L) for(const [c2, km, sy, cy] of L) if(hu[c2] === 2) gev(c2, du + bagS(c2, km, sy, cy), u, -1);
      continue; }
    const y = (u/w)|0, x = u - y*w, ku = hu[u] === 1;
    if(nR){ const k = U.rn[u]; if(k >= 0 && ku) gev(n + k, du + binis, u, -1);
      if(!ku){ const L = U.bagW.get(u); if(L) for(const [k2, km, sy, cy] of L) gev(n + k2, du + bagS(u, km, sy, cy), u, -1); } }
    for(let k = 0; k < 16; k++){ const Y = YON[k], y2 = y + Y[0]; if(y2 < 0 || y2 >= h) continue; let x2 = x + Y[1]; if(x2 < 0) x2 += w; else if(x2 >= w) x2 -= w;
      const v = y2*w + x2, tv = hu[v]; if(tv === 0 || tv === 3 || d[v] <= du) continue;
      const ar = ARA[k]; if(ar){ let ok = true; for(let j = 0; j < 2; j++){ const ya = y + ar[j][0]; let xa = x + ar[j][1]; if(xa < 0) xa += w; else if(xa >= w) xa -= w;
          const t = ya < 0 || ya >= h ? 0 : hu[ya*w + xa]; if(t === 0 || t === 3 || (su && ku === (tv === 1) && ku !== (t === 1))){ ok = false; break; } } if(!ok) continue; }
      const kv = tv === 1; if(!ku && !kv && Y[0] && Y[1] && !ar && hu[y*w + x2] === 1 && hu[y2*w + x] === 1) continue;
      const ix = y*16 + k, km = U.km[ix]; let s;
      if(ku && kv) s = km/2*(1/vk[u] + 1/vk[v]);
      else if(!ku && !kv) s = km/denizHiz(U, u, v, U.sy[ix], U.cy[ix], ay);
      else if(ku) s = km/2/denizHiz(U, v, v, U.sy[ix], U.cy[ix], ay) + km/2/vk[u] + binis;
      else s = km/2/denizHiz(U, u, u, U.sy[ix], U.cy[ix], ay) + km/2/vk[v];
      gev(v, du + s, u, -1); } }
  return {d, o, oe, say}; }

const hucre = (U, lon, lat) => { const x = Math.floor((lon - U.B[0])/(U.B[2] - U.B[0])*U.w), y = Math.floor((U.B[3] - lat)/(U.B[3] - U.B[1])*U.h); return x < 0 || y < 0 || x >= U.w || y >= U.h ? -1 : y*U.w + x; };
const gecer = (U, i, arac, ay) => i >= 0 && (U.sinif[i] >= 2 && !(arac === "su" && U.bogaz[i]) || (arac === "su" && ((U.bit2[i] >> ay) & 1) === 1));

// öncül zincirinden yol: adımlar [lon, lat, tür (0 kara, 1 nehir, 2 deniz), nehir kenar kodu ya da -1]; neden: Dünyam'daki kural (ulZincir)
function zincir(U, r, hi, arac, ay){ const {d, o, oe} = r; if(!(d[hi] < Infinity)) return {adim: [], km: 0, gun: Infinity, neden: {}};
  const n = U.n, w = U.w, nok = []; let x = hi, km = 0; while(x >= 0){ nok.push(x); x = o[x]; } nok.reverse();
  const hcr = i => i < n ? i : U.nh[i - n], yer = c => [U.lon[c % w], U.lat[(c/w)|0]], suMu = c => U.sinif[c] < 2 || (arac === "su" && U.bogaz[c]);
  const uz = (a, b) => { let dl = Math.abs(b[0] - a[0]); if(dl > 180) dl = 360 - dl; return Math.hypot((b[1]-a[1])*RAD*RK, dl*RAD*RK*Math.cos((a[1]+b[1])/2*RAD)); };
  const acikMi = c => { const k = U.rn[c]; return k < 0 || U.nTem[k] < 0 ? undefined : nehirNeden(U, U.nTem[k], ay); };
  const nedenAl = (a, b) => { if(acikMi(a) === null && acikMi(b) === null) return "kestirme"; const x0 = b % w, y0 = (b/w)|0, say = {};
    for(let dy = -3; dy <= 3; dy++) for(let dx = -3; dx <= 3; dx++){ const y = y0 + dy; if(y < 0 || y >= U.h) continue; const m = acikMi(y*w + (x0 + dx + w) % w);
      if(m === null) return "ulasma"; if(m) say[m] = (say[m] || 0) + 1; }
    const l = Object.entries(say).sort((p, q) => q[1] - p[1]); return l.length ? l[0][0] : "ulasma"; };
  const adim = [[...yer(hcr(nok[0])), 0, -1]], neden = {}; let son = hcr(nok[0]);
  for(let k = 1; k < nok.length; k++){ const a = nok[k-1], b = nok[k], cb = hcr(b);
    if(a >= n && b >= n && oe[b] >= 0){ km += U.ne.km[oe[b] >> 1]; adim.push([...yer(cb), 1, oe[b]]); son = cb; continue; }
    if(cb === son) continue; const ka = suMu(hcr(a)), kb = suMu(cb),
      t = kb || (ka && k === nok.length - 1) ? 2 : ka && arac !== "su" ? 2 : 0,   // denizden karaya çıkıp süren adım taşımadır
       dk = uz(yer(son), yer(cb));
    if(t === 0 && arac === "su"){ const nd = nedenAl(hcr(a), cb); neden[nd] = (neden[nd] || 0) + dk; }
    km += dk; adim.push([...yer(cb), t, -1]); son = cb; }
  return {adim, km, gun: d[hi], neden}; }

const M = {YON, hucreler, kur, karaHiz, denizHiz, nehirSure, nehirNeden, ayDebi, ara, hucre, gecer, zincir};
if(typeof document === "undefined" && typeof importScripts === "function"){
  // iş parçacığı: {kur: U} bir kez; {is, arac, ay, a, b} rota ister; yeni istek gelince eskisi bırakılır
  let U = null, son = 0;
  // {yukle: {taban, dh}}: dosyaları burada indirir, çözer, kurar; ana işe hazır U'nun kopyası taşınır (29 Aralık: ana işte
  // yapmak katmanın ilk açılışını CPU x4'te 1,7 sn donduruyordu)
  const piksel = async yol => { const r = await fetch(yol); if(!r.ok) throw new Error(yol); const b = await createImageBitmap(await r.blob(), {colorSpaceConversion: "none"});
    const g = new OffscreenCanvas(b.width, b.height).getContext("2d", {willReadFrequently: true}); g.drawImage(b, 0, 0); const o = g.getImageData(0, 0, b.width, b.height).data; b.close(); return o; };
  const tamponlar = (o, l = []) => { for(const v of Object.values(o)) if(ArrayBuffer.isView(v)) l.push(v.buffer); else if(v && v.constructor === Object) tamponlar(v, l); return l; };
  const yukle = async ({taban, dh}) => { const js = a => fetch(taban + a + ".json").then(r => { if(!r.ok) throw new Error(a); return r.json(); });
    const [J, NJ, a, b, c, ruzgar, akinti] = await Promise.all([js("ulasim"), js("ulasim_nehir"), ...["ulasim_a", "ulasim_b", "ulasim_c", "ruzgar", "akinti"].map(x => piksel(taban + x + ".png"))]);
    U = kur(hucreler({J, NJ, a, b, c, ruzgar, akinti, dh})); delete U.NJ;
    const kopya = structuredClone(U); postMessage({U: kopya, J}, tamponlar(kopya)); };
  onmessage = async e => { const m = e.data; if(m.kur){ U = kur(m.kur); postMessage({hazir: true}); return; }
    if(m.yukle){ try{ await yukle(m.yukle); }catch(x){ postMessage({yuklenemedi: String(x)}); } return; }
    if(m.birak){ son = m.birak; return; }
    const is = son = m.is; if(!gecer(U, m.a, m.arac, m.ay) || !gecer(U, m.b, m.arac, m.ay)){ postMessage({is, ad: m.ad, y: {adim: [], km: 0, gun: Infinity, neden: {}}}); return; }
    const t0 = performance.now(), g = ara(U, m.arac, m.ay, m.a, m.b); let r;
    while(!(r = g.next()).done){ await new Promise(c => setTimeout(c, 0)); if(son !== is) return; }
    postMessage({is, ad: m.ad, y: zincir(U, r.value, m.b, m.arac, m.ay), ms: performance.now() - t0, say: r.value.say}); };
} else if(typeof module !== "undefined" && module.exports) module.exports = M;
else kok.Ulasim = M;
})(typeof self !== "undefined" ? self : this);
