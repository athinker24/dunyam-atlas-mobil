/* Yerden: "Buradan bak"ta göz hizası. Uydu görüntüsü yere inince lekeye döner; burada o yerde gerçekten çekilmiş sokak fotoğrafları gösterilir.
   360° olanlar içinden bakar gibi döner, zemindeki oklarla komşu fotoğrafa geçilir. Kaynak: Panoramax (anahtarsız) ve Mapillary (sahibin
   ücretsiz anahtarı, yalnız bu cihazda). bak.js ilk basışta yükler. Yöntem: README.md, "Yerden". */
"use strict";
(function(){
const RAD = Math.PI/180, RM = 6371000, YON_AD = ["kuzey","kuzeydoğu","doğu","güneydoğu","güney","güneybatı","batı","kuzeybatı"], YON = ["K","KD","D","GD","G","GB","B","KB"], AY = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"];
const X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg>', EN_BUYUK = 6144;
const sik = (a, b, x) => Math.max(a, Math.min(b, x)), mod = x => ((x%360)+360)%360, uzak = d => d < 950 ? `${Math.max(5, Math.round(d/(d < 95 ? 5 : 50))*(d < 95 ? 5 : 50))} m` : `${(d/1000).toFixed(d < 9500 ? 1 : 0).replace(".", ",")} km`;
let kok = null, cv, gl = null, P = null, W = 0, HH = 0, acik = false, raf = 0, no = 0, kes = null, n = null, S = new Map(), sec = null, tek = null, tekO = null, az = 0, al = 0, fov = 70, dz = {k: 1, x: .5, y: .5}, oklar = [], merkez = null, kesF = null, sonHata = 0, mapDurum = "";
let anahtar = ""; try { anahtar = localStorage.getItem("gercek-mapillary") || ""; }catch(_){}
let anahtarTamam = false;
const $ = s => kok.querySelector(s), iste = () => { if(!raf && acik) raf = requestAnimationFrame(kare); };
const ara = (a, b) => { const x = ((b.lon-a.lon+540)%360-180)*Math.cos(a.lat*RAD), y = b.lat-a.lat; return {d: Math.hypot(x, y)*RAD*RM, y: mod(Math.atan2(x, y)/RAD)}; };

function insaEt(ust){ kok = document.createElement("section"); kok.id = "yerden"; kok.setAttribute("role", "dialog"); kok.setAttribute("aria-label", "Yerden bakış"); kok.hidden = true;
  kok.innerHTML = `<canvas id="yer-cv" tabindex="0" role="img" aria-label="Sokak fotoğrafı. Sürükleyince döner, iki parmak yakınlaştırır."></canvas><div id="yer-ok"></div><div class="perde ust"></div>
  <header><div><b id="yer-ad"></b><span id="yer-bilgi"></span><span id="yer-yon"></span></div><button class="ikon" id="yer-kapat" aria-label="Yukarıdan bakışa dön">${X}</button></header>
  <p id="yer-durum" role="status" hidden></p>
  <div id="yer-alt"><div id="yer-serit" aria-label="Çevredeki sokak fotoğrafları"></div><div id="yer-dugme"><a id="yer-google" target="_blank" rel="noopener">Google Street View</a><button id="yer-ekle"></button></div><p id="yer-kim"></p></div>
  <form id="yer-form" class="bak-form" hidden><h3>Daha çok sokak fotoğrafı</h3><p>Panoramax'ta Türkiye'nin çoğu yeri yok. Mapillary'nin arşivi daha geniş; okumak için kendi ücretsiz anahtarın gerekir.</p>
    <ol><li><a href="https://www.mapillary.com/dashboard/developers" target="_blank" rel="noopener">mapillary.com/dashboard/developers</a> adresinde hesap aç ya da gir.</li><li>"Register application" ile bir uygulama kaydet; yalnız okuma (read) yetkisi yeter.</li><li>Uygulamanın satırında "Client Token" sütunundaki "View"a bas, çıkan değeri kopyala. "Client Secret" değil: o da MLY ile başlar ama fotoğraf göstermez.</li></ol>
    <input id="yer-form-k" type="password" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Anahtarı yapıştır" aria-label="Mapillary anahtarı"><p id="yer-form-not" role="status"></p>
    <div><button type="button" data-is="sil">Anahtarı sil</button><button type="button" data-is="kapat">Vazgeç</button><button type="submit">Kaydet</button></div></form>`;
  ust.appendChild(kok); cv = $("#yer-cv"); bagla(); glKur(); }

/* --- kaynaklar --- */
async function json(u, s){ const r = await fetch(u, {signal: s}), J = await r.json().catch(() => null); if(!r.ok || !J){ const e = Error(String(r.status)); e.kod = J && J.error && J.error.code; throw e; } return J; }
async function panoramax(m, r, s, en){ const J = await json("https://api.panoramax.xyz/api/search?"+new URLSearchParams({place_position: `${m.lon.toFixed(6)},${m.lat.toFixed(6)}`, place_distance: `0-${Math.round(r)}`, limit: en}), s), L = [];
  for(const f of J.features || []){ const p = f.properties || {}, a = f.assets || {}, c = f.geometry && f.geometry.coordinates, h = k => a[k] && /^https:\/\//.test(a[k].href) ? a[k].href : ""; if(!c || !h("sd")) continue; const lis = (f.links || []).find(l => l.rel === "license");
    L.push({id: "p"+f.id, lon: +c[0], lat: +c[1], pano: (p["pers:interior_orientation"] || {}).field_of_view === 360, yon: Number.isFinite(p["view:azimuth"]) ? p["view:azimuth"] : null, kucuk: h("thumb"), orta: h("sd"), buyuk: h("hd"), t: Date.parse(p.datetime), kim: kisi(p["geovisio:producer"]), lis: String(p.license || "lisansı sayfasında"), lisU: lis && /^https:\/\//.test(lis.href) ? lis.href : "", ad: "Panoramax", sayfa: `https://api.panoramax.xyz/#focus=pic&pic=${encodeURIComponent(f.id)}`}); }
  return L; }
const MF = "id,is_pano,captured_at,compass_angle,computed_compass_angle,computed_rotation,computed_geometry,geometry,thumb_256_url,thumb_2048_url,thumb_original_url,creator";
async function mapillary(m, r, s, en, kx = 0, ky = 0){ const dy = r/RM/RAD, dx = Math.min(dy/Math.max(.05, Math.cos(m.lat*RAD)), .0098/4/dy), lo = m.lon+2*kx*dx, la = m.lat+2*ky*dy;   // kutu 0,01 derece kareden küçük olmalı
  const J = await json("https://graph.mapillary.com/images?"+new URLSearchParams({access_token: anahtar, fields: MF, limit: en, bbox: [lo-dx, la-dy, lo+dx, la+dy].map(v => v.toFixed(6)).join()}), s), L = [];
  for(const f of J.data || []){ const c = (f.computed_geometry || f.geometry || {}).coordinates, y = Number.isFinite(f.computed_compass_angle) ? f.computed_compass_angle : f.compass_angle; if(!c || !/^https:\/\//.test(f.thumb_2048_url || "")) continue;
    L.push({id: "m"+f.id, lon: +c[0], lat: +c[1], pano: !!f.is_pano, yon: Number.isFinite(y) ? mod(y) : null, don: f.is_pano ? f.computed_rotation : null, kucuk: f.thumb_256_url || f.thumb_2048_url, orta: f.thumb_2048_url, buyuk: /^https:\/\//.test(f.thumb_original_url || "") ? f.thumb_original_url : "", t: +new Date(f.captured_at), kim: kisi((f.creator || {}).username), lis: "CC BY-SA 4.0", lisU: "https://creativecommons.org/licenses/by-sa/4.0/", ad: "Mapillary", sayfa: `https://www.mapillary.com/app/?pKey=${encodeURIComponent(f.id)}&focus=photo`}); }
  return L; }
// Mapillary anahtarı reddederse (190) silinir ve form nedenini söyler; başka hata yalnız o kaynağı düşürür
// kimi kullanıcı adı e-posta adresi: yalnız @ öncesi yazılır
const kisi = m => String(m || "").split("@")[0].trim() || "bilinmiyor";
const mapHata = e => { if(e.name === "AbortError") return; if(e.kod === 190){ if(anahtar){ anahtarYaz(""); formAc("Mapillary bu anahtarı kabul etmedi; silindi. Client Token'ı eksiksiz kopyaladığından emin ol."); } } else { sonHata++; mapDurum = "hata"; } };
/* Anahtar sınanır: Client Secret da MLY ile başlar ve hata vermez, yalnız boş liste döner (Mapillary forumu, 10767). Fotoğrafı bol olduğu bilinen küçük bir
   kutu (Eyfel Kulesi) sorulur. Sonuç: "tamam", "secret" (kabul edildi ama hiçbir şey görmüyor), "red" ya da "ag" */
async function sina(a){ try { const J = await json("https://graph.mapillary.com/images?"+new URLSearchParams({access_token: a, fields: "id", limit: 1, bbox: "2.2925,48.857,2.2965,48.86"}), AbortSignal.timeout(20000)); return (J.data || []).length ? "tamam" : "secret"; }catch(e){ return e.kod === 190 ? "red" : "ag"; } }
const SINA = {secret: "Mapillary anahtarı tanıdı ama hiç fotoğraf göstermiyor. Bu büyük olasılıkla Client Secret. \"Client Token\" sütunundaki \"View\"a basıp oradaki değeri kopyala.", red: "Mapillary bu anahtarı kabul etmedi. Client Token'ı eksiksiz kopyaladığından emin ol.", ag: "Mapillary'ye ulaşılamadı; anahtar sınanamadı, kaydedilmedi. Biraz sonra yeniden dene."};
// ölü: dosyası olmayan fotoğraf ya da cevap vermeyen sunucu; çevre yeniden sorulunca geri gelmesin
const olu = new Set(), ev = q => new URL(q.orta).host, ekle = L => { for(const f of L || []) if(!S.has(f.id) && !olu.has(f.id) && !olu.has(ev(f))) S.set(f.id, f); };
async function topla(){ const bu = ++no; if(kes) kes.abort(); kes = new AbortController(); const s = kes.signal; S = new Map(); olu.clear(); sonHata = 0; mapDurum = ""; sec = null; oklar = []; merkez = null; tekSil(); ciz_(); $("#yer-serit").innerHTML = ""; durum("Sokak fotoğrafları aranıyor…");
  // dar halkadan başlanır: arama sonucu en yakın olanla sınırlı değil. 360° bulununca, düz fotoğraf bulununca da 1 km'de durulur
  for(const [r, p] of [[60, 60], [250, 250], [1000, 1000], [4500, 4500], [0, 30000]]){ const q = [panoramax(n, p, s, 80).then(ekle, e => { if(e.name !== "AbortError") sonHata++; })];
    if(anahtar) if(r) q.push(mapillary(n, r, s, 200).then(ekle, mapHata)); else for(const x of [-1, 0, 1]) for(const y of [-1, 0, 1]) if(x || y) q.push(mapillary(n, 4500, s, 60, x, y).then(ekle, mapHata));
    await Promise.all(q); if(bu !== no || !acik) return; if(S.size && ([...S.values()].some(f => f.pano) || (r || p) >= 1000)) break; }
  // anahtar var ama Mapillary'den hiçbir şey gelmediyse: orada mı yok, anahtar mı yanlış? Oturumda bir kez sınanır
  if(anahtar && !anahtarTamam && ![...S.keys()].some(k => k[0] === "m")){ const a = anahtar, k = await sina(a); if(bu !== no || !acik) return; if(k === "tamam") anahtarTamam = true; else if(k === "ag") mapDurum = "hata"; else if(a === anahtar){ anahtarYaz(""); formAc(SINA[k]+" Eski anahtar silindi."); } }
  const L = sirala(); if(!L.length){ durum(!anahtar ? `${sonHata ? "Fotoğraf kaynağına ulaşılamadı." : "30 km içinde açık sokak fotoğrafı bulunamadı."} Mapillary anahtarıyla daha çok yer çıkar.` : mapDurum || sonHata ? "Fotoğraf kaynaklarının birine ulaşılamadı. Dokununca yeniden denenir." : "Mapillary anahtarın çalışıyor, ama bu noktanın 13 km çevresinde Mapillary, 30 km çevresinde Panoramax fotoğrafı yok. Yol ya da şehir üstünde bir nokta dene.", !!sonHata || !!mapDurum); yaz(); return; }
  serit(L); goster(L[0]); }
// 360 öne geçer: düz fotoğraf iki kat uzaktaymış gibi sayılır; yönü bilinmeyen biraz geride kalır (ok ve yön yazısı çıkmaz)
const deger = f => { const d = ara(n, f).d; return (f.pano ? d : 2*d+30)+(f.yon === null ? 30 : 0); };
const sirala = () => [...S.values()].sort((a, b) => deger(a)-deger(b));
function serit(L){ const y = $("#yer-serit"), al_ = []; for(const f of L){ const d = ara(n, f).d; if(al_.some(q => ara(q, f).d < Math.max(15, .2*d))) continue; al_.push(f); if(al_.length >= 18) break; } y.innerHTML = "";
  al_.sort((a, b) => ara(n, a).d-ara(n, b).d); for(const f of al_){ const b = document.createElement("button"), im = document.createElement("img"), s = document.createElement("small"), g = ara(n, f); im.src = f.kucuk; im.alt = ""; im.loading = "lazy"; im.draggable = false; s.textContent = `${f.pano ? "360° · " : ""}${uzak(g.d)}`; b.dataset.id = f.id; b.setAttribute("aria-label", `${f.pano ? "360 derece" : "Düz"} fotoğraf, ${uzak(g.d)} ${YON_AD[Math.round(g.y/45)%8]}`); b.append(im, s); b.onclick = () => goster(f); y.appendChild(b); } }

/* --- fotoğraf yükleme --- */
async function bitmap(u, s, tavan){ const r = await fetch(u, {signal: s}); if(!r.ok){ const e = Error(r.status); e.yok = r.status === 404 || r.status === 403 || r.status === 410; throw e; } const b = await r.blob(); let im = await createImageBitmap(b); if(im.width > tavan){ const o = {resizeWidth: tavan, resizeHeight: Math.round(im.height*tavan/im.width), resizeQuality: "high"}, k = await createImageBitmap(im, o); im.close(); im = k; } return im; }
async function goster(f){ if(!gl) return; sec = f; if(kesF) kesF.abort(); kesF = new AbortController(); const s = kesF.signal, bu = no, benim = () => sec === f && bu === no && acik && !s.aborted; for(const b of kok.querySelectorAll("#yer-serit button")) b.setAttribute("aria-current", b.dataset.id === f.id); durum("Fotoğraf iniyor…"); yaz(); const tavan = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), EN_BUYUK);
  try { const im = await bitmap(f.orta, s, tavan); if(!benim()) return im.close(); const g = ara(n, f); if(!f.pano) dz = {k: 1, x: .5, y: .5}; doku(im, f); durum(""); okKur(); if(g.d > 0) cevre(f, bu);
    // 2048 piksel 360 derecede kaba: üstünde durulursa asıl boyu iner (veri tasarrufu açıksa inmez)
    if(f.pano && f.buyuk && !(navigator.connection && navigator.connection.saveData)){ await new Promise(r => setTimeout(r, 500)); if(!benim()) return; const b = await bitmap(f.buyuk, s, tavan).catch(() => null); if(!b) return; if(benim() && b.width > tekO.w) doku(b, f); else b.close(); } }
  catch(e){ if(!benim() || e.name === "AbortError") return;
    // o sunucuya ulaşılamıyorsa (Panoramax birçok ayrı sunucudan oluşur) başka sunucudaki fotoğraflar denenir
    const h = ev(f); if(!e.yok && [...S.values()].some(q => ev(q) !== h)){ olu.add(h); for(const q of [...S.values()]) if(ev(q) === h) S.delete(q.id); const L = sirala(); serit(L); return goster(L[0]); }
    // sunucuda dosyası kalmamış fotoğraf listeden düşer, sıradakine geçilir
    if(e.yok){ olu.add(f.id); S.delete(f.id); const L = sirala(); if(L.length){ serit(L); return goster(L[0]); } sec = null; yaz(); return durum("Buradaki fotoğrafların dosyaları sunucuda yok."); } durum("Fotoğraf inmedi. Dokununca yeniden denenir.", true); } }
// yürüdükçe komşular: son aramanın merkezinden 25 m uzaklaşınca 60 m çevre yeniden sorulur
async function cevre(f, bu){ if(merkez && ara(merkez, f).d < 25) return; merkez = f; const s = kes.signal, q = [panoramax(f, 60, s, 60).then(ekle, () => {})]; if(anahtar) q.push(mapillary(f, 60, s, 100).then(ekle, mapHata)); await Promise.all(q); if(bu === no && acik) okKur(); }
function okKur(){ const f = sec, L = []; if(f && f.pano && f.yon !== null) for(const q of [...S.values()].filter(q => q.pano && q !== f).map(q => ({q, ...ara(f, q)})).filter(q => q.d > 3 && q.d < 60).sort((a, b) => a.d-b.d)){ if(L.some(o => Math.abs(((o.y-q.y+540)%360)-180) < 50)) continue; L.push(q); if(L.length > 3) break; }
  oklar = L; const y = $("#yer-ok"); y.innerHTML = ""; for(const o of L){ const b = document.createElement("button"); b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7"/></svg>'; b.setAttribute("aria-label", `${uzak(o.d)} ${YON_AD[Math.round(o.y/45)%8]} yönüne ilerle`); b.onclick = () => goster(o.q); o.el = b; y.appendChild(b); } iste(); }

/* --- çizim --- */
const VS = "#version 300 es\nin vec2 p;out vec2 v;void main(){v=p;gl_Position=vec4(p,0,1);}", FS = `#version 300 es
precision highp float;in vec2 v;out vec4 o;uniform sampler2D t;uniform bool duz;uniform vec3 f,r,u;uniform mat3 m;uniform float yay;uniform vec4 kes;
void main(){vec2 q;if(duz)q=kes.xy+vec2(v.x,-v.y)*kes.zw;else{vec3 c=m*normalize(f+r*v.x+u*v.y);q=vec2(atan(c.x,c.z)/6.2831853+.5,.5+asin(clamp(c.y,-1.,1.))/yay);}
bool ic=q.y>=0.&&q.y<=1.&&(!duz||q.x>=0.&&q.x<=1.);o=ic?vec4(texture(t,q).rgb,1):vec4(.016,.027,.039,1);}`;
function glKur(){ gl = cv.getContext("webgl2", {antialias: false, alpha: false}); if(!gl) return; const g = (tur, k) => { const s = gl.createShader(tur); gl.shaderSource(s, k); gl.compileShader(s); return s; }, p = gl.createProgram(); gl.attachShader(p, g(gl.VERTEX_SHADER, VS)); gl.attachShader(p, g(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p); if(!gl.getProgramParameter(p, gl.LINK_STATUS)){ gl = gl.isContextLost() ? gl : null; return; }
  P = {p}; for(const u of ["duz","f","r","u","m","yay","kes"]) P[u] = gl.getUniformLocation(p, u); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.useProgram(p); }
function tekSil(){ if(gl && tek) gl.deleteTexture(tek); tek = tekO = null; }
function doku(im, f){ tekSil(); tek = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tek); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); for(const [k, d] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, f.pano ? gl.REPEAT : gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, d);
  tekO = {w: im.width, h: im.height, f, m: f.pano ? durus(f) : null}; im.close(); iste(); }
/* Dünya yönünü (doğu, kuzey, yukarı) kamera eksenine (sağ, aşağı, ileri) çeviren satırlar. Mapillary'nin hesaplanmış duruşu (eksen-açı) eğikliği de düzeltir;
   pusulayla 20 dereceden fazla ayrışıyorsa ya da kamerayı 45 dereceden çok yatırıyorsa kullanılmaz, fotoğraf düz durur sayılır */
function durus(f){ const h = (f.yon || 0)*RAD, D = [Math.cos(h), -Math.sin(h), 0, 0, 0, -1, Math.sin(h), Math.cos(h), 0], w = f.don; if(!Array.isArray(w) || w.length !== 3 || !w.every(Number.isFinite)) return D; const a = Math.hypot(...w); if(a < 1e-6) return D; const [x, y, z] = w.map(v => v/a), c = Math.cos(a), s = Math.sin(a), k = 1-c;
  const R = [c+x*x*k, x*y*k-z*s, x*z*k+y*s, y*x*k+z*s, c+y*y*k, y*z*k-x*s, z*x*k-y*s, z*y*k+x*s, c+z*z*k], p = mod(Math.atan2(R[6], R[7])/RAD); return -R[5] > .7 && (f.yon === null || Math.abs(((p-f.yon+540)%360)-180) < 20) ? R : D; }
const eksen = () => { const a = az*RAD, e = al*RAD, sa = Math.sin(a), ca = Math.cos(a), se = Math.sin(e), ce = Math.cos(e); return [[sa*ce, ca*ce, se], [ca, -sa, 0], [-sa*se, -ca*se, ce]]; };
// düz fotoğraf: ekranı doldurarak açılır, iki parmakla tamamı görünene dek küçülür
function duzKes(){ const g = Math.max(W/tekO.w, HH/tekO.h), kucuk = Math.min(W/tekO.w, HH/tekO.h)/g; dz.k = sik(kucuk, 6, dz.k); const hx = W/2/(tekO.w*g*dz.k), hy = HH/2/(tekO.h*g*dz.k); dz.x = hx < .5 ? sik(hx, 1-hx, dz.x) : .5; dz.y = hy < .5 ? sik(hy, 1-hy, dz.y) : .5; return [dz.x, dz.y, hx, hy]; }
function ciz_(){ if(!gl) return; const d = Math.min(2, devicePixelRatio || 1); W = innerWidth; HH = innerHeight; const w = Math.round(W*d), h = Math.round(HH*d); if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); if(!tek){ gl.clearColor(.016, .027, .039, 1); gl.clear(gl.COLOR_BUFFER_BIT); return; }
  const pano = tekO.f.pano; gl.uniform1i(P.duz, pano ? 0 : 1); if(pano){ const [f, r, u] = eksen(), ty = Math.tan(fov/2*RAD), tx = ty*W/HH; gl.uniform3fv(P.f, f); gl.uniform3fv(P.r, r.map(v => v*tx)); gl.uniform3fv(P.u, u.map(v => v*ty)); gl.uniformMatrix3fv(P.m, true, tekO.m); gl.uniform1f(P.yay, 2*Math.PI*tekO.h/tekO.w); } else gl.uniform4fv(P.kes, duzKes()); gl.drawArrays(gl.TRIANGLES, 0, 3); }
function kare(){ raf = 0; if(!acik) return; ciz_(); const pano = tekO && tekO.f.pano; const E = eksen(), F = HH/2/Math.tan(fov/2*RAD);
  for(const o of oklar){ const b = o.y*RAD, e = -20*RAD, v = [Math.sin(b)*Math.cos(e), Math.cos(b)*Math.cos(e), Math.sin(e)], [z, x, y] = E.map(q => q[0]*v[0]+q[1]*v[1]+q[2]*v[2]), px = W/2+x/z*F, py = HH/2-y/z*F, g = pano && z > .1 && px > 10 && px < W-10 && py > 110 && py < HH-190; o.el.hidden = !g; if(g) o.el.style.transform = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px) translate(-50%,-50%) perspective(160px) rotateX(48deg) rotateZ(${(((o.y-az+540)%360)-180).toFixed(1)}deg)`; }
  const y = pano && tekO.f.yon !== null ? `${YON_AD[Math.round(az/45)%8]} yönüne bakıyorsun` : ""; if($("#yer-yon").textContent !== y) $("#yer-yon").textContent = y; }

/* --- yazılar --- */
function durum(m, yeniden){ const d = $("#yer-durum"); d.hidden = !m; d.textContent = m; d.onclick = yeniden ? () => { sec ? goster(sec) : topla(); } : null; d.classList.toggle("bas", !!yeniden); }
function yaz(){ const f = sec, k = $("#yer-kim"), l = (m, u) => { const a = document.createElement(u ? "a" : "span"); a.textContent = m; if(u){ a.href = u; a.target = "_blank"; a.rel = "noopener"; } return a; }; $("#yer-ad").textContent = n.ad || "Yerden"; k.textContent = "";
  $("#yer-ekle").textContent = anahtar ? "Mapillary anahtarı" : "Daha çok fotoğraf";
  if(!f){ $("#yer-bilgi").textContent = ""; return; } const g = ara(n, f), t = new Date(f.t); $("#yer-bilgi").textContent = [g.d < 5 ? "tam burada" : `${uzak(g.d)} ${YON[Math.round(g.y/45)%8]}`, f.t === f.t ? `${AY[t.getUTCMonth()]} ${t.getUTCFullYear()}` : "", f.pano ? "360°" : "düz fotoğraf"].filter(Boolean).join(" · ");
  k.append(`© ${f.kim.slice(0, 60)} · `, l(f.lis, f.lisU), " · ", l(f.ad, f.sayfa)); }
// Google'ın anahtarsız bağlantısı: o noktaya en yakın Street View'ı Google Haritalar'da açar
function google(){ const q = sec || n; return "https://www.google.com/maps/@?"+new URLSearchParams({api: 1, map_action: "pano", viewpoint: `${q.lat.toFixed(6)},${q.lon.toFixed(6)}`, heading: Math.round(az), pitch: 0}); }
function anahtarYaz(a){ anahtar = a; anahtarTamam = false; try { a ? localStorage.setItem("gercek-mapillary", a) : localStorage.removeItem("gercek-mapillary"); }catch(_){} }
function formAc(m){ $("#yer-form").hidden = false; $("#yer-form-k").value = ""; $("#yer-form-not").textContent = m || "Anahtar yalnız bu telefonda saklanır."; $('#yer-form [data-is="sil"]').hidden = !anahtar; }

/* --- dokunuş --- */
function bagla(){ const par = new Map();
  cv.addEventListener("pointerdown", e => { cv.setPointerCapture(e.pointerId); par.set(e.pointerId, [e.clientX, e.clientY]); });
  const kat = k => { if(!tekO) return; if(tekO.f.pano) fov = sik(20, 95, fov/k); else dz.k *= k; iste(); };
  cv.addEventListener("pointermove", e => { const p = par.get(e.pointerId); if(!p || !tekO) return; const x = e.clientX, y = e.clientY, dx = x-p[0], dy = y-p[1]; if(par.size === 1){ if(tekO.f.pano){ const k = Math.tan(fov/2*RAD)/(HH/2)/RAD; az = mod(az-dx*k/Math.max(.35, Math.cos(al*RAD))); al = sik(-80, 80, al+dy*k); } else { const g = Math.max(W/tekO.w, HH/tekO.h)*dz.k; dz.x -= dx/(tekO.w*g); dz.y -= dy/(tekO.h*g); } }
    else { const o = [...par].find(([i]) => i !== e.pointerId)[1], a = Math.hypot(p[0]-o[0], p[1]-o[1]), b = Math.hypot(x-o[0], y-o[1]); if(a > 10) kat(b/a); } p[0] = x; p[1] = y; iste(); });
  const son = e => par.delete(e.pointerId); cv.addEventListener("pointerup", son); cv.addEventListener("pointercancel", son); cv.addEventListener("wheel", e => { e.preventDefault(); kat(Math.exp(-e.deltaY*.0012)); }, {passive: false});
  cv.addEventListener("keydown", e => { const k = {ArrowLeft: [-1,0], ArrowRight: [1,0], ArrowUp: [0,1], ArrowDown: [0,-1]}[e.key]; if(k){ az = mod(az+k[0]*fov/10); al = sik(-80, 80, al+k[1]*fov/10); dz.x += k[0]*.05; dz.y -= k[1]*.05; iste(); } else if(e.key === "+") kat(1.2); else if(e.key === "-") kat(1/1.2); else return; e.preventDefault(); });
  // bağlam (bellek baskısı) kaybolursa yeniden kurulup eldeki fotoğraf tekrar yüklenir
  cv.addEventListener("webglcontextlost", e => { e.preventDefault(); tek = tekO = null; }); cv.addEventListener("webglcontextrestored", () => { glKur(); if(acik && sec) goster(sec); });
  $("#yer-kapat").onclick = kapat; $("#yer-google").addEventListener("click", e => { e.currentTarget.href = google(); }); $("#yer-ekle").onclick = () => formAc(); addEventListener("resize", iste);
  const fr = $("#yer-form"); fr.onsubmit = e => { e.preventDefault(); const a = $("#yer-form-k").value.trim(); if(!a) return; const not = $("#yer-form-not"), dg = fr.querySelector("[type=submit]"); not.textContent = "Anahtar deneniyor…"; dg.disabled = true;
    sina(a).then(k => { dg.disabled = false; if(!acik || fr.hidden) return; if(k !== "tamam"){ not.textContent = SINA[k]; return; } anahtarYaz(a); anahtarTamam = true; fr.hidden = true; topla(); }); }; fr.onclick = e => { const i = e.target.dataset.is; if(!i) return; fr.hidden = true; if(i === "sil"){ anahtarYaz(""); topla(); } }; }
function ac(ust, q, a){ if(!kok) insaEt(ust); n = {lat: q.lat, lon: q.lon, ad: q.ad}; az = mod(a || 0); al = 0; fov = 70; acik = true; kok.hidden = false; $("#yer-form").hidden = true; $("#yer-google").href = google(); yaz(); if(!gl){ durum("Bu telefonda WebGL açılamadı; fotoğraflar Google'da açılabilir."); return; } topla().then(() => { if(acik) $("#yer-google").href = google(); }); }
function kapat(){ if(!acik) return; acik = false; no++; if(kes) kes.abort(); if(kesF) kesF.abort(); tekSil(); oklar = []; $("#yer-ok").innerHTML = ""; kok.hidden = true; }
function geri(){ if(!acik) return false; if(!$("#yer-form").hidden) $("#yer-form").hidden = true; else kapat(); return true; }
window.Yerden = {ac, kapat, geri, acik: () => acik, _: {durum: () => ({say: S.size, id: sec && sec.id, pano: !!(sec && sec.pano), yon: sec && sec.yon, dw: tekO && tekO.w, az, al, fov, dz: {...dz}, ok: oklar.map(o => [o.q.id, Math.round(o.y), Math.round(o.d)]), not: $("#yer-durum").textContent}), sec: id => goster(S.get(id)), bak: (a, e, f) => { az = a; al = e; if(f) fov = f; iste(); }, durus}};
})();
