/* Gök kipi: seçilen yerden, seçilen anda gök. app.js ilk açılışta yükler (gokAc); atlasın açılışına yük bindirmez.
   Yer ve zamanı gok_hesap.js verir. Disklerin birbirine oranı hep gerçektir; geniş açıda Güneş ve üç ay aynı katsayıyla
   (en çok 4) büyütülür, yakınlaşınca (12 dereceden dar açı) gerçek boyuttadır. */
"use strict";
(function(){
const RAD = Math.PI/180, AYLAR = ["Ocak","Şubat","Mart","Nisan","Mayıs","Haziran","Temmuz","Ağustos","Eylül","Ekim","Kasım","Aralık"];
const YON = ["K","KD","D","GD","G","GB","B","KB"], YON_AD = ["kuzey","kuzeydoğu","doğu","güneydoğu","güney","güneybatı","batı","kuzeybatı"];
const v1 = (x, b = 1) => x.toFixed(b).replace(".", ","), bin = x => Math.round(x).toLocaleString("tr-TR"), iki = x => String(x).padStart(2, "0"), sik = (a, b, x) => Math.max(a, Math.min(b, x));
const X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg>';
let H = null, kok, cv, C, kcv, KC, n = null, kara = false, t = 0, W = 0, HH = 0, dpr = 1, kirli = false, acik = false, raf = 0, kapandi = null;
let az = 150, al = 25, fov = 75, secili = 2, izle = false, olcek = "saat", hiz = 1, uzay = null, uzayda = false, arazi = null, yz, Y, yuk = 0, yukH = 0, araziIm = "", araziZ = 0, araziS = 0, oynar = false, akis = null, gecis = null, levha = null, sonKare = 0, gunBas = 0, gunKay = 0;
const az_ = matchMedia("(prefers-reduced-motion: reduce)"), $ = s => kok.querySelector(s);
const BIRIM = {dakika: 1/1440, saat: 1/24, gun: 1}, BIRIM_AD = {dakika: "Dakika", saat: "Saat", gun: "Gün"}, HIZ = [1,2,5,10,30];
// uzayda gün kadranı kesintisiz akar; gökte tam gün atlar (saat sabit)
const an = () => uzayda ? H.sinir(t+gunKay) : t;
const KISA = ["İç", "Orta", "Büyük"];

/* --- iskelet --- */
function insaEt(){
  kok = document.createElement("section"); kok.id = "gok"; kok.setAttribute("aria-label", "Gökyüzü"); kok.hidden = true;
  kok.innerHTML = `<canvas id="uzay-cv" aria-hidden="true" hidden></canvas><canvas id="gok-cv" tabindex="0" role="img" aria-label="Gökyüzü. Sürükleyince bakış yönü döner, iki parmak yakınlaştırır."></canvas><canvas id="arazi-cv" aria-hidden="true"></canvas><canvas id="gok-yz" aria-hidden="true"></canvas>
  <div class="perde ust"></div><div class="perde alt"></div>
  <header id="gok-hud"><button id="gok-an" aria-haspopup="dialog" aria-label="Tarih ve olaylar"><b></b><span></span><span></span></button>
    <div class="secim" id="gok-gorunus" role="radiogroup" aria-label="Görünüş"><button role="radio" data-gorunus="gok" aria-checked="true">Gök</button><button role="radio" data-gorunus="uzay" aria-checked="false">Uzay</button></div><button class="ikon" id="gok-kapat" aria-label="Haritaya dön">${X}</button></header>
  <div id="gok-alt"><button id="gok-yuksel" aria-pressed="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V6M6 12l6-6 6 6"/></svg><span>Yüksel</span></button><div id="gok-aylar">${[2,1,0].map(i => `<button data-ay="${i}" aria-pressed="false"><canvas></canvas><span>${KISA[i]}<small></small></span></button>`).join("")}</div>
    <div id="gok-kadran-k"><canvas id="gok-kadran" tabindex="0" role="slider" aria-label="Zaman"></canvas><button id="gok-birim" aria-label="Kadran birimi: saat">Saat</button></div>
    <div id="gok-dizi"><button id="gok-oynat" aria-label="Zamanı akıt" aria-pressed="false"><svg class="oy" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg><svg class="du" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5.5h3.6v13H7zM13.4 5.5H17v13h-3.6z"/></svg></button>
      <div class="secim" role="radiogroup" aria-label="Akış hızı">${HIZ.map(h => `<button role="radio" data-hiz="${h}" aria-checked="${h === 1}">${h}x</button>`).join("")}</div>
      <button id="gok-olay-ac" aria-haspopup="dialog">Olaylar</button></div></div>
  ${["ay", "olay"].map(k => `<section id="gok-${k}" class="levha" role="dialog" aria-label="${k === "ay" ? "Ay" : "Olaylar"}" hidden><div class="tutamak" aria-hidden="true"></div>
    <header><h2></h2><button class="ikon" data-kapat aria-label="Kapat">${X}</button></header><div class="levha-ic"></div></section>`).join("")}`;
  document.body.appendChild(kok); cv = $("#gok-cv"); C = cv.getContext("2d"); yz = $("#gok-yz"); Y = yz.getContext("2d"); kcv = $("#gok-kadran"); KC = kcv.getContext("2d");
  bagla(); }

/* --- izdüşüm: stereografik (açılar korunur, aylar yuvarlak kalır) --- */
let F = 1, cx = 0, cy = 0, c0 = [], r0 = [], u0 = [];
const yonVek = (a, l) => { const c = Math.cos(l*RAD); return [c*Math.sin(a*RAD), c*Math.cos(a*RAD), Math.sin(l*RAD)]; };
const ic = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
let kat = 1; const yariPx = (q, p) => q.yari*RAD*p.k*kat;
function kamera(){ kat = 1+3*sik(0, 1, (fov-12)/38); F = Math.min(W, HH)*.95/(4*Math.tan(fov*RAD/4)); c0 = yonVek(az, al); r0 = [Math.cos(az*RAD), -Math.sin(az*RAD), 0]; u0 = yonVek(az, al+90); }
function iz(d){ const z = ic(d, c0); if(z < -.6) return null; const k = 2/(1+z); return {x: cx+F*k*ic(d, r0), y: cy-F*k*ic(d, u0), k: F*k}; }

/* --- renk --- */
const kar = (a, b, w) => a.map((p, i) => p+(b[i]-p)*w), rgb = (c, a = 1) => `rgba(${c.map(q => Math.round(q)).join(",")},${a})`;
const GOK = [[-18,[5,8,14],[10,15,23]],[-12,[7,12,24],[19,29,46]],[-6,[17,31,58],[84,82,96]],[-1,[36,62,106],[206,146,104]],[6,[52,96,150],[186,196,202]],[20,[54,106,168],[152,184,210]]];
function gokRengi(g){ if(g <= GOK[0][0]) return GOK[0].slice(1); for(let i=1;i<GOK.length;i++) if(g < GOK[i][0]){ const w = (g-GOK[i-1][0])/(GOK[i][0]-GOK[i-1][0]); return [kar(GOK[i-1][1], GOK[i][1], w), kar(GOK[i-1][2], GOK[i][2], w)]; } return GOK[GOK.length-1].slice(1); }

// süs: Dünyam'ın yıldız haritası yok; sabit tohumla dağıtılır, kartta söylenir
const YILDIZ = (() => { let s = 7; const r = () => (s = (s*16807)%2147483647)/2147483647, L = []; for(let i=0;i<900;i++){ const z = 2*r()-1, a = 6.28318*r(), q = Math.sqrt(1-z*z); L.push([q*Math.cos(a), q*Math.sin(a), z, .12+.5*Math.pow(r(), 5)]); } return L; })();

/* --- ay diski: aydınlık yüz, Güneş yönüne dönük --- */
function disk(c, x, y, r, evreAci, yonAci, aydin, karan){
  c.save(); c.translate(x, y); c.rotate(yonAci); c.beginPath(); c.arc(0, 0, r, 0, 7); c.fillStyle = karan; c.fill();
  const k = Math.cos(evreAci); c.beginPath(); c.arc(0, 0, r, -Math.PI/2, Math.PI/2); c.ellipse(0, 0, Math.abs(k)*r, r, 0, Math.PI/2, -Math.PI/2, k < 0); c.fillStyle = aydin; c.fill(); c.restore(); }
const evreAdi = f => { const g = f*360; return g < 6 || g > 354 ? "yeni ay" : g < 84 ? "büyüyen hilal" : g <= 96 ? "ilk dördün" : g < 174 ? "büyüyen şişkin ay" : g <= 186 ? "dolunay" : g < 264 ? "küçülen şişkin ay" : g <= 276 ? "son dördün" : "küçülen hilal"; };
const buyuk = s => s[0].toLocaleUpperCase("tr-TR")+s.slice(1);

/* --- gök --- */
let anlik = [];   // son çizimde cisimler: dokunma ve denetim için
function ciz(){
  kamera(); C.setTransform(dpr, 0, 0, dpr, 0, 0);
  const g = [0,1,2,3].map(i => H.gorunen(i, t, n)), GA = g[3].al, ort = [0,1,2].map(i => GA > -1 ? H.ortme(i, t, n) : null), pay = Math.max(...ort.map(o => o ? o.pay : 0));
  let [tepe, ufuk] = gokRengi(GA); if(pay > 0){ const w = 1-Math.pow(1-pay, .33); tepe = kar(tepe, [9,14,28], w*.92); ufuk = kar(ufuk, [58,52,62], w*.9); }
  const renkte = a => kar(ufuk, tepe, 1-Math.exp(-Math.max(0, a)/17));
  // gök geçişi: ekranın orta sütunundaki yükseklikler
  const gr = C.createLinearGradient(0, 0, 0, HH); for(let i=0;i<=10;i++){ const y = HH*i/10; let a = al+2*Math.atan((cy-y)/F/2)/RAD; if(a > 90) a = 180-a; gr.addColorStop(i/10, rgb(renkte(a))); }
  C.fillStyle = gr; C.fillRect(0, 0, W, HH);
  const gece = sik(0, 1, (-6-GA)/9), ayIsik = g[2].al > 0 ? H.evre(2, t).pay : 0;
  if(GA > -12 && GA < 14 && fov > 20){ const p = iz(yonVek(g[3].az, Math.max(0, GA))); if(p){ const R = Math.min(F*1.0, 1400), w = GA < 0 ? sik(0, 1, (GA+12)/12) : 1-GA/14, s = C.createRadialGradient(p.x, p.y, 0, p.x, p.y, R); s.addColorStop(0, rgb([255,176,104], .5*w*(1-pay))); s.addColorStop(1, rgb([255,150,90], 0)); C.fillStyle = s; C.fillRect(0, 0, W, HH); } }
  if(gece > 0){ const th = H.yildiz(t, n.lon), c = Math.cos(th), s = Math.sin(th), cf = Math.cos(n.lat*RAD), sf = Math.sin(n.lat*RAD); C.fillStyle = "#fff";
    for(const q of YILDIZ){ const m = c*q[0]+s*q[1], z = cf*m+sf*q[2]; if(z < 0) continue; const p = iz([-s*q[0]+c*q[1], -sf*m+cf*q[2], z]); if(!p || p.x < 0 || p.x > W || p.y < 0 || p.y > HH) continue; C.globalAlpha = q[3]*gece*(1-.55*ayIsik)*sik(0, 1, z*6); C.fillRect(p.x-.6, p.y-.6, 1.3, 1.3); } C.globalAlpha = 1; }
  yolCiz(g);
  // cisimler: uzaktan yakına
  anlik = []; const yerler = g.map(q => iz(yonVek(q.az, q.al)));
  { const p = yerler[3]; if(p){ const r = yariPx(g[3], p), R = Math.max(r*7, 26); anlik.push({i: 3, x: p.x, y: p.y, r});
      if(GA > -2){ const s = C.createRadialGradient(p.x, p.y, r*.8, p.x, p.y, R); s.addColorStop(0, rgb([255,240,214], .75*(1-pay)+.02)); s.addColorStop(1, rgb([255,226,180], 0)); C.fillStyle = s; C.beginPath(); C.arc(p.x, p.y, R, 0, 7); C.fill();
        if(pay >= .999){ const k = C.createRadialGradient(p.x, p.y, r, p.x, p.y, r*3.4); k.addColorStop(0, "rgba(255,255,255,.75)"); k.addColorStop(.25, "rgba(236,240,255,.22)"); k.addColorStop(1, "rgba(230,236,255,0)"); C.fillStyle = k; C.beginPath(); C.arc(p.x, p.y, r*3.4, 0, 7); C.fill(); } }
      C.beginPath(); C.arc(p.x, p.y, r, 0, 7); C.fillStyle = GA < 2 ? "#ffd9a0" : "#fff6e2"; C.fill(); } }
  for(const i of [2,1,0]){ const p = yerler[i]; if(!p) continue; const r = yariPx(g[i], p); anlik.push({i, x: p.x, y: p.y, r}); if(p.x < -r-40 || p.x > W+r+40 || p.y < -r-40 || p.y > HH+r+40 || g[i].al < -1.5) continue;
    const e = H.evre(i, t, n), s = gunesYonu(g[i], g[3], p), fon = renkte(g[i].al), gun = 1-gece, tam = [[238,234,226],[232,226,216],[226,224,219]][i];
    const aydin = kar(tam, fon, .34*sik(0, 1, (GA+4)/12)), G = H.golge(i, t);
    let parlak = e.pay; if(G && G.tur === "tam") parlak = .04; else if(G && G.tur === "parcali") parlak *= .5;
    if(r < 12 && gun < .9 && g[i].al > -.5){ const R = [9,13,26][i]*(.6+.4*parlak); const s2 = C.createRadialGradient(p.x, p.y, 0, p.x, p.y, R); s2.addColorStop(0, rgb([255,252,244], .5*parlak*(1-gun))); s2.addColorStop(1, rgb([255,250,238], 0)); C.fillStyle = s2; C.beginPath(); C.arc(p.x, p.y, R, 0, 7); C.fill(); }
    if(r < 1.1){ C.globalAlpha = sik(.12, 1, parlak*1.25)*(gun > .9 ? .55 : 1); C.fillStyle = G && G.tur === "tam" ? "#8a4a34" : rgb(aydin); C.beginPath(); C.arc(p.x, p.y, 1.35, 0, 7); C.fill(); C.globalAlpha = 1; }
    else { // Güneş'in önünde yalnız örttüğü bölüm görünür: ayın karanlık yüzü gündüz gökten ayrılmaz
      const o = ort[i], P3 = yerler[3], on = o && o.pay > 0 && o.pay < .995 && P3; if(on){ C.save(); C.beginPath(); C.arc(P3.x, P3.y, yariPx(g[3], P3)+.5, 0, 7); C.clip(); }
      disk(C, p.x, p.y, r, e.aci, s, rgb(aydin), rgb(on ? kar(fon, [150,160,172], .35*(1-pay)) : gun > .6 && pay < .5 ? fon : kar(fon, [40,44,50], .22*gece))); if(on) C.restore();
      if(G) golgeCiz(i, G, p, r); } }
  Y.setTransform(dpr, 0, 0, dpr, 0, 0); Y.clearRect(0, 0, W, HH); const alt = al+2*Math.atan((cy-HH)/F/2)/RAD, yv = o => yonVek(g[o].az, g[o].al);
  // kamera durgunken zemin saniyede en çok ~8 kez yenilenir: ışık yavaş değişir, tuval son halini korur
  const kam = [az, al, fov, yuk].join(); if(kam !== kamera_){ kamera_ = kam; kimildadi(); }
  const zd = zeminDpr(), im = [az, al, fov, W, HH, cx, cy, dpr, zd, yuk, arazi && arazi.surum()].join(), z = performance.now(), taze = arazi && arazi.hazir() && im === araziIm && z-araziZ < 120;
  if(taze){ clearTimeout(araziS); araziS = setTimeout(() => { if(acik && !uzayda) iste(); }, 140); } else { clearTimeout(araziS); araziIm = im; araziZ = z; }
  if(!taze){ const c = $(zeminId), p = Math.round(W*zd), q = Math.round(HH*zd); if(c.width !== p || c.height !== q){ c.width = p; c.height = q; } }
  if(!taze && (!arazi || !arazi.ciz({hafif: zd < .6, goz: yuk, az, yanAci: yanAci(alt), F, cx, cy, c0, r0, u0, W, HH, gunes: yv(3), ay: yv(2), ayAl: g[2].al, ayPay: ayIsik, GA, tepe, ufuk, pay, alt, zaman: (t*2000)%400}))) yerCiz(GA, pay);
  yonYaz(); etiketle(g, yerler); }
// ekran kenarının bakış yönünden en çok kaç derece yana açıldığı (arazi dilimlerini ayıklamak için)
function yanAci(alt){ if(alt < -62 || al > 60) return 180; let en = 0; for(const x of [0, W]) for(let j=0;j<=8;j++){ const X = (x-cx)/F/2, Y_ = (cy-HH*j/8)/F/2, q = X*X+Y_*Y_, d = [0,1,2].map(k => ((1-q)*c0[k]+2*X*r0[k]+2*Y_*u0[k])/(1+q)); if(d[2] > .35) continue; en = Math.max(en, Math.abs((Math.atan2(d[0], d[1])/RAD-az+900)%360-180)); } return en || 180; }
// Güneş'in ekrandaki yönü: aydan Güneş'e doğru küçük bir adım atılıp izdüşürülür
function gunesYonu(m, s, p){ const a = yonVek(m.az, m.al), b = yonVek(s.az, s.al), d = ic(a, b), v = b.map((q, k) => q-d*a[k]), L = Math.hypot(...v) || 1, q = iz(a.map((x, k) => x+v[k]/L*1e-4)); return q ? Math.atan2(q.y-p.y, q.x-p.x) : 0; }
function golgeCiz(i, G, p, r){ const M = H.yer(i, t), v = H.ufukta(M.map((q, k) => q-G.d[k]), t, n), y = H.yon(v), q = iz(yonVek(y.az, y.al+(H.gorunen(i, t, n).al-H.gorunen(i, t, n).gercek))); if(!q) return;
  const k = r/G.r, R1 = G.tam*k, R2 = G.yari*k; C.save(); C.beginPath(); C.arc(p.x, p.y, r+.4, 0, 7); C.clip();
  const s = C.createRadialGradient(q.x, q.y, R1, q.x, q.y, R2); s.addColorStop(0, "rgba(20,14,12,.72)"); s.addColorStop(1, "rgba(20,14,12,0)"); C.fillStyle = s; C.beginPath(); C.arc(q.x, q.y, R2, 0, 2*Math.PI); C.moveTo(q.x+R1, q.y); C.arc(q.x, q.y, R1, 0, 2*Math.PI, true); C.fill();
  const u = C.createRadialGradient(q.x, q.y, 0, q.x, q.y, R1); u.addColorStop(0, "rgba(58,16,10,.9)"); u.addColorStop(.75, "rgba(96,34,18,.86)"); u.addColorStop(1, "rgba(120,60,40,.8)"); C.fillStyle = u; C.beginPath(); C.arc(q.x, q.y, R1, 0, 7); C.fill(); C.restore(); }
// seçili ayın önündeki ve ardındaki yolu
function yolCiz(g){ if(fov < 12) return; const uz = secili === 0 ? 1.9 : .5, ad = uz/50, isr = secili === 0 ? .25 : .125; C.lineWidth = 1.2; C.strokeStyle = "rgba(255,255,255,.3)"; C.beginPath(); let on = null; const no = [];
  const b = Math.floor((t-uz)/ad)*ad; for(let z=b;z<=t+uz;z+=ad){ if(z < 0 || z > H.son) continue; const q = H.gorunen(secili, z, n), p = q.al > -1 ? iz(yonVek(q.az, q.al)) : null; if(p && on && Math.hypot(p.x-on.x, p.y-on.y) < 400) C.lineTo(p.x, p.y); else if(p) C.moveTo(p.x, p.y); on = p; }
  C.stroke(); for(let k=Math.ceil((t+n.lon/360-uz)/isr);k*isr<=t+n.lon/360+uz;k++){ const q = H.gorunen(secili, k*isr-n.lon/360, n); if(q.al < 0 || Math.abs(k*isr-n.lon/360-t) < isr*.3) continue; const p = iz(yonVek(q.az, q.al)); if(p) no.push([p, (Math.round(k*isr*24)%24+24)%24]); }
  C.fillStyle = "rgba(255,255,255,.55)"; C.font = "500 10px system-ui,sans-serif"; C.textAlign = "center"; for(const [p, s] of no){ C.beginPath(); C.arc(p.x, p.y, 1.8, 0, 7); C.fill(); if(fov < 95) C.fillText(iki(s), p.x, p.y-7); } }
function yerCiz(GA, pay){ const isik = sik(.35, 1, (GA+9)/18)*(1-.6*pay), z = kar([4,6,8], kara ? [46,48,44] : [22,44,58], isik), R = F*(Math.tan(al*RAD/2)+1/Math.tan(al*RAD/2)); C.beginPath();
  if(R < 30000){ C.rect(-5, -5, W+10, HH+10); C.arc(cx, cy-F*(1/Math.tan(al*RAD/2)-Math.tan(al*RAD/2)), R, 0, 2*Math.PI, true); C.fillStyle = rgb(z); C.fill("evenodd"); }
  else { const y = a => { const p = iz(yonVek(a, 0)); return p; }, L = Math.min(80, fov*2); let ilk = true; for(let k=-20;k<=20;k++){ const p = y(az+L*k/20); if(!p) continue; if(ilk){ C.moveTo(p.x, HH+10+Math.max(0, p.y)); ilk = false; } C.lineTo(p.x, p.y); if(k === 20) C.lineTo(p.x, HH+10+Math.max(0, p.y)); } C.closePath(); C.fillStyle = rgb(z); C.fill(); }
}
function yonYaz(){ const C = Y; C.textAlign = "center"; C.lineJoin = "round"; for(let a=0;a<360;a+=15){ const p = iz(yonVek(a, 0)); if(!p || p.x < -20 || p.x > W+20 || p.y > HH) continue; const ana = a%45 === 0; C.fillStyle = `rgba(255,255,255,${ana ? .8 : .3})`; C.fillRect(p.x-.6, p.y, 1.2, ana ? 7 : 4); if(ana && fov > 6){ C.font = `${a%90 ? 500 : 650} ${a%90 ? 11 : 13}px system-ui,sans-serif`; C.lineWidth = 3; C.strokeStyle = "rgba(4,7,10,.5)"; C.strokeText(YON[a/45], p.x, p.y+22); C.fillText(YON[a/45], p.x, p.y+22); } } }
// yakın adlar tek satırda birleşir; gölge yerine kontur (shadowBlur telefonda pahalı)
function adlar(c, L){ const E = []; for(const q of L){ const o = E.find(w => Math.abs(w.x-q.x) < 44 && Math.abs(w.y-q.y) < 16); if(o){ o.ad += " · "+q.ad; o.y = Math.max(o.y, q.y); } else E.push({...q}); }
  c.font = "600 12px system-ui,sans-serif"; c.textAlign = "center"; c.lineJoin = "round"; c.lineWidth = 3; c.strokeStyle = "rgba(4,7,10,.55)"; for(const q of E){ c.strokeText(q.ad, q.x, q.y); c.fillStyle = q.alt ? "rgba(255,255,255,.55)" : "rgba(255,255,255,.95)"; c.fillText(q.ad, q.x, q.y); } }
function etiketle(g, yerler){ const C = Y; C.textAlign = "center"; const E = []; for(const i of [2,1,0]){ const p = yerler[i]; if(!p || p.x < 0 || p.x > W || p.y < 0 || p.y > HH) continue; const r = Math.max(yariPx(g[i], p), 2), alt = g[i].al < Math.max(0, arazi ? arazi.ufuk(g[i].az) : 0)-g[i].yari;
    if(alt){ C.setLineDash([2,3]); C.strokeStyle = "rgba(255,255,255,.4)"; C.lineWidth = 1; C.beginPath(); C.arc(p.x, p.y, Math.max(r, 4), 0, 7); C.stroke(); C.setLineDash([]); }
    if(i === secili && fov > 6){ C.strokeStyle = "rgba(255,255,255,.75)"; C.lineWidth = 1.3; C.beginPath(); C.arc(p.x, p.y, r+8, 0, 7); C.stroke(); }
    if(r < 90){ const y = p.y+r+(i === secili ? 24 : 18); E.push({x: p.x, y, ad: KISA[i], alt}); } }
  adlar(C, E);
  if(fov < 4){ C.font = "400 11.5px system-ui,sans-serif"; C.fillStyle = "rgba(255,255,255,.6)"; C.fillText("Ayların yüzey haritası yok; disk düz çizilir", cx, HH*.17+18); } }

/* --- zaman kadranı --- */
// Saat ve dakika ölçeğinde şerit 80 piksellik karolardan; karo bir kez çizilir, zaman akarken yalnız kayar.
const KB = new Map(), KARO = 80, KS = 20; let KBn = "";
const gunPx = () => olcek === "saat" ? W/1.25 : olcek === "dakika" ? W*24/2.5 : 50;
function karo(k, P, h){ const a = [n.lat, n.lon, secili, olcek, W, h, dpr].join(); if(KBn !== a){ KB.clear(); KBn = a; } let q = KB.get(k); if(q) return q; if(KB.size > 80) KB.delete(KB.keys().next().value);
  q = document.createElement("canvas"); q.width = Math.ceil((KARO+1)*dpr); q.height = Math.round(h*dpr); const c = q.getContext("2d"), al_ = [[],[],[]], yy = v => h-19-(h-26)*Math.max(0, v)/90; c.setTransform(dpr, 0, 0, dpr, 0, 0);
  for(let j=0;j<=KS;j++){ const z = H.sinir((k*KARO+j*KARO/KS)/P), g = H.gorunen(3, z, n).al, o = g > -1 ? H.ortme(2, z, n).pay : 0; for(const i of [0,1,2]) al_[i].push(H.gorunen(i, z, n).al); c.fillStyle = rgb(kar(kar(...gokRengi(g), .45), [14,18,32], 1-Math.pow(1-o, .5))); c.fillRect(j*KARO/KS, 0, KARO/KS+1, h-18); }
  c.fillStyle = "#0a0f13"; c.fillRect(0, h-18, KARO+1, 18);
  for(const i of [0,1,2]){ c.beginPath(); let on = false; al_[i].forEach((v, j) => { if(v < 0){ on = false; return; } on ? c.lineTo(j*KARO/KS, yy(v)) : c.moveTo(j*KARO/KS, yy(v)); on = true; }); c.strokeStyle = `rgba(255,255,255,${i === secili ? 1 : .5})`; c.lineWidth = i === secili ? 2.2 : 1.1; c.setLineDash(i === 0 ? [2,3] : i === 1 ? [6,2] : []); c.stroke(); }
  KB.set(k, q); return q; }
function kadranCiz(){ const h = kcv.clientHeight || 66, c = KC, P = gunPx(), L = n.lon/360; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, h); c.textAlign = "center";
  if(olcek !== "gun"){ const b0 = t*P-W/2; for(let k=Math.floor(b0/KARO);k*KARO<b0+W;k++) c.drawImage(karo(k, P, h), Math.round((k*KARO-b0)*dpr)/dpr, 0, KARO+1, h);
    const b = olcek === "saat" ? 8 : 48; c.font = "500 11px system-ui,sans-serif"; c.fillStyle = "rgba(255,255,255,.75)"; for(let s=Math.ceil((t+L-W/2/P)*b);s/b<=t+L+W/2/P;s++){ const m = ((s*1440/b)%1440+1440)%1440; c.fillText(b === 8 ? iki(m/60) : `${iki(Math.floor(m/60))}:${iki(m%60)}`, W/2+(s/b-L-t)*P, h-5); } }
  else { c.fillStyle = "#0a0f13"; c.fillRect(0, 0, W, h); const T = t+gunKay, m = Math.ceil(W/2/P)+1, taban = Math.round(gunKay);
    for(let k=-m;k<=m;k++){ const z = t+taban+k; if(z < 0 || z > H.son) continue; const x = W/2+(z-T)*P, d = H.tarih(z, n.lon), e = H.evre(2, z), orta = Math.abs(x-W/2) < P/2; disk(c, x, 22, 10, e.aci, e.dongu < .5 ? 0 : Math.PI, "#e2e0db", "#1d272e");
      c.font = `${orta ? 650 : 500} 12px system-ui,sans-serif`; c.fillStyle = orta ? "#fff" : "rgba(255,255,255,.6)"; c.fillText(d.gun === 1 ? AYLAR[d.ay].slice(0, 3) : d.gun, x, 49);
      if(bulusGun(Math.floor(z+L), L)){ c.beginPath(); c.arc(x, 58, 2.4, 0, 7); c.fill(); } } }
  c.fillStyle = "#fff"; if(olcek !== "gun"){ c.fillRect(W/2-1, 0, 2, h-16); c.beginPath(); c.moveTo(W/2-5, 0); c.lineTo(W/2+5, 0); c.lineTo(W/2, 6); c.fill(); } else { c.strokeStyle = "#fff"; c.lineWidth = 1.5; c.beginPath(); c.roundRect(W/2-P/2+2, 2, P-4, h-4, 9); c.stroke(); } }

let BG = null, BGl = null; const bulusGun = (g, L) => { if(BGl !== L){ BGl = L; BG = new Set(H.J.bulusma.filter(b => b[1] < 3).map(b => Math.floor(b[0]+L))); } return BG.has(g); };

/* --- yazılar --- */
const sure = d => { const s = Math.round(d*1440); return s < 60 ? `${s} dk` : s < 1440 ? `${Math.floor(s/60)} sa ${s%60} dk` : `${Math.floor(s/1440)} gün ${Math.floor(s%1440/60)} sa`; };
const saatYaz = d => { const m = Math.min(1439, Math.floor(d.saat*60+1e-6)); return `${iki(Math.floor(m/60))}:${iki(m%60)}`; };
const tarihYaz = z => { const d = H.tarih(z, n.lon); return `${d.gun} ${AYLAR[d.ay]}`; };
const koord = () => `${v1(Math.abs(n.lat))}°${n.lat >= 0 ? "K" : "G"} ${v1(Math.abs(n.lon))}°${n.lon >= 0 ? "D" : "B"}`;
const koy = (e, m) => { if(e.textContent !== m) e.textContent = m; };
let cip = null; const rakimYaz = () => { const r = arazi ? arazi.rakim() : null; return r === null ? "" : ` · ${bin(r)} m`; };
function yaz(){ const t = an(), d = H.tarih(t, n.lon), g = H.gorunen(3, t, n).al, S = $("#gok-an").children; if(arazi && !(oynar && olcek === "gun")) arazi.karAl(d.ay); koy(S[0], saatYaz(d)); koy(S[1], `${d.gun} ${AYLAR[d.ay]}, ${ornek ? "takvim dışı örnek" : d.yil+". yıl"}`);
  koy(S[2], oynar ? `1 saniyede ${hiz} ${BIRIM_AD[olcek].toLocaleLowerCase("tr-TR")}` : `${g > -.8 ? "gündüz" : g > -12 ? "alacakaranlık" : "gece"} · ${manzarada() ? yerBilgi.pano.ad : koord()}${rakimYaz()}`);
  kcv.setAttribute("aria-valuetext", `${S[1].textContent}, ${S[0].textContent}`); kcv.setAttribute("aria-valuenow", t.toFixed(3)); kcv.setAttribute("aria-valuemin", 0); kcv.setAttribute("aria-valuemax", Math.floor(H.son));
  cip = cip || [...kok.querySelectorAll("#gok-aylar button")].map(b => ({b, i: +b.dataset.ay, c: b.querySelector("canvas"), y: b.querySelector("small"), k: ""}));
  for(const o of cip){ const {b, i, c} = o, q = H.gorunen(i, t, n), e = H.evre(i, t, uzayda ? undefined : n), G = H.golge(i, t), ust = uzayda || q.al > -q.yari, tut = !!G && G.tur === "tam", buyuyor = H.evre(i, t).dongu < .5, k = [Math.round(e.aci*40), tut, buyuyor, dpr].join();
    if(o.k !== k){ o.k = k; if(c.width !== Math.round(30*dpr)) c.width = c.height = Math.round(30*dpr); const x = c.getContext("2d"); x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, 30, 30); disk(x, 15, 15, 12, e.aci, buyuyor ? 0 : Math.PI, tut ? "#7a3524" : "#e6e3dc", "#26313a"); }
    b.classList.toggle("batik", !ust); if(b.getAttribute("aria-pressed") !== String(i === secili)) b.setAttribute("aria-pressed", String(i === secili)); koy(o.y, uzayda ? `${Math.round(Math.hypot(...H.yer(i, t))/1000)} bin km` : ust ? `${Math.round(Math.max(0, q.al))}° ${YON[Math.round(q.az/45)%8]}` : "batık"); } }

function ayLevhasi(i){ dur(); gunKoy(); const a = H.J.aylar[i], q = H.gorunen(i, t, n), e = H.evre(i, t, n), G = H.golge(i, t), d = H.dogusBatis(i, t, n), sn = H.gorunen(3, t, n), ust = q.al > -q.yari, L = $("#gok-ay");
  L.querySelector("h2").textContent = a.ad;
  const z = x => x === null ? "12 gün içinde yok" : `${sure(x-t)} sonra (${Math.floor(x+n.lon/360) === Math.floor(t+n.lon/360) ? "" : tarihYaz(x)+", "}${saatYaz(H.tarih(x, n.lon))})`;
  const yn = YON_AD[Math.round(q.az/45)%8], O = q.al > 0 && sn.al > -1 ? H.ortme(i, t, n) : null;
  let c = `${buyuk(evreAdi(H.evre(i, t).dongu))}, yüzünün %${Math.round(e.pay*100)} kadarı aydınlık. ` + (ust ? `Yönü ${yn}, ufkun ${Math.round(Math.max(0, q.al))}° üstünde.` : "Şu anda ufkun altında.");
  if(ust && !uzayda && arazi && q.al < arazi.ufuk(q.az)) c += " Buradan bakınca arazinin ardında kalıyor.";
  if(G && G.tur !== "yari") c += G.tur === "tam" ? " Gezegenin gölgesinde: ay tutulması var." : " Bir bölümü gezegenin gölgesinde.";
  if(O && O.pay > 0) c += ` Güneş'in önünde, yüzeyinin %${v1(O.pay*100, O.pay < .1 ? 1 : 0)} kadarını örtüyor.`;
  if(i === 0) c += " Çıplak gözle disk değil, parlak bir nokta olarak görünür.";
  L.querySelector(".levha-ic").innerHTML = `<p class="g-cumle">${c}</p>
   <div class="g-dugme">${uzayda || ust ? `<button class="ana" data-is="durbun">${uzayda ? "Yakınlaş" : "Dürbünle bak"}</button>` : ""}${d.dogus !== null ? `<button data-git="${d.dogus}">Doğuşuna git</button>` : ""}${d.batis !== null ? `<button data-git="${d.batis-.002}">Batışına git</button>` : ""}</div>
   <dl>${[["Doğuş", z(d.dogus)], ["Batış", z(d.batis)], ["Sana uzaklığı", bin(q.r)+" km"], ["Görünür çapı", `${v1(q.yari*2, i ? 2 : 3)}° (Güneş ${v1(sn.yari*2, 2)}°)`], ["Dolunaydan dolunaya", v1(a.evre_donemi_gun, i ? 1 : 3)+" gün"], ["Yörüngede bir tur", v1(a.yildiz_donemi_gun, i === 0 ? 3 : 1)+" gün"],
     ["Gezegene uzaklığı", `${bin(a.uzaklik_km[0])} ile ${bin(a.uzaklik_km[1])} km`], ["Çapı", bin(a.cap_km)+" km"], ["Kütlesi", a.kutle_ay < 1e-4 ? `Ay'ın ${v1(1e-6/a.kutle_ay, 2)} milyonda biri` : a.kutle_ay < .1 ? `Ay'ın yüzde ${v1(a.kutle_ay*100, 2)} kadarı` : `Ay'ın ${v1(a.kutle_ay)} katı`], ["Gelgit gücü", a.gelgit_gucu_ay < .001 ? "yok denecek kadar az" : `Ay'ınkinin ${v1(a.gelgit_gucu_ay, 2)} katı`], ["Yaşı", v1(a.yas_milyar_yil, 2)+" milyar yıl"]].map(([p, r]) => `<dt>${p}</dt><dd>${r}</dd>`).join("")}</dl>
   <p class="not">${a.koken} Ad geçicidir. Geniş açıda Güneş ve aylar aynı oranda büyütülür, dürbünde gerçek boyuttadır. ${manzarada() ? "Zemin önceden çizilmiş bir görüntüdür: dağların, ormanın ve karın yeri atlastan, vadiler aşındırma hesabından, tek tek ağaç ve ot rastgeledir. Işığı ağustos öğleden sonrasına göredir; saat değişince gölgeler dönmez, mevsim değişmez." : "Zeminde dağlar, kıyı ve bitki örtüsünün türü atlastandır; tek tek bitki, taş, tepecik, kumul ve göletler o yerin türüne göre rastgele çizilir."} Doğuş ve batış düz ufka göredir. Yıldızlar yalnız süstür, Dünyam'ın yıldız haritası yok. Bulutlar temsilîdir: gökcisimlerini örtebilir ama bir hava tahmini değildir.</p>`;
  levhaAc(L); }

/* --- takvim dışı örnek: üç ay birden Güneş'in önünde. Takvimin 1000 yılında yok; data/gok_ornek.json aynı hesabın binlerce yıl
   ilerisinden gerçek bir geçişin başlangıç durumudur (uretim/gok/ornek.js). Hesap nesnesi yerinde değişir, her görünüm onu izler. --- */
let ornek = null, yerBilgi = null, ornekO = null;
async function ornekAc(){ try{ if(!ornekO) ornekO = await fetch("data/gok_ornek.json").then(r => { if(!r.ok) throw Error("örnek verisi yok"); return r.json(); }); }catch(e){ console.error(e); const q = $("#gok-liste .olay-n small"); if(q) q.textContent = "Örnek açılamadı: "+e.message; return; }
  if(!acik || ornek) return; const o = ornekO; levhaKapat(); if(uzayda) await gorunusSec("gok"); dur(); gunKoy(); ornek = {t, n, kara, asil: {...H}}; Object.assign(H, GokHesap.kur({...H.J, bulusma: [], gun_kay: o.gun_kay}, new Float64Array(o.durum))); BGl = null;
  n = {lat: o.lat, lon: o.lon}; kara = true; secili = 0; ornekYaz(); birimSec("dakika"); zamanAl(o.t); araziKur(yerBilgi); fov = 40; ayaGit(3, 1.1); }
function ornekKapat(yeniden = true){ if(!ornek) return; const o = ornek; ornek = null; dur(); if(uzayda){ uzayda = false; gunKay = 0; gorunusYaz(); } Object.assign(H, o.asil); BGl = null; t = o.t; n = o.n; kara = o.kara; secili = 2; izle = false; gecis = null; ornekYaz(); if(yeniden){ birimSec("saat"); araziKur(yerBilgi); git(az, 26, 75); } }
function ornekYaz(){ kok.classList.toggle("ornekte", !!ornek); $("#gok-olay-ac").textContent = ornek ? "Takvime dön" : "Olaylar"; }
function ornekLevhasi(){ dur(); const L = $("#gok-olay"); L.querySelector("h2").textContent = "Üç ay birden Güneş'in önünde"; L.querySelector(".levha-ic").innerHTML = `<p class="g-cumle">Bu, takvimde olmayan bir örnek. Aynı yörünge hesabı binlerce yıl ileri yürütülünce çıkan bir geçiş.</p>
   <div class="g-dugme"><button class="ana" data-ornek="git">Geçişe dön</button><button data-ornek="kapat">Takvime dön</button></div>
   <dl><dt>Takvimin 1000 yılında</dt><dd>hiç yok</dd><dt>Ortalama sıklığı</dt><dd>4000 yılda bir</dd><dt>Üçü ayrı ayrı seçilerek</dt><dd>12.500 yılda bir</dd><dt>80 yılda bir kez olma olasılığı</dt><dd>%2, gezegenin herhangi bir yerinde</dd></dl>
   <p class="not">Sıklık, 200.000 yıllık hesapta sayılan 50 olaydan. Gün, Güneş'in o andaki yerinden bulundu. Geçişin saati ve boylamı, olay atlastaki bir karaya düşsün diye seçildi: o kadar uzak bir tarihte günün saati bilinemez.</p>`; levhaAc(L); }

let olaylar = [];
function olayBul(){ const B = [], A = H.evreAnlari(t, 400), YOK = "Buradan görünmez";
  for(const e of A){ if(!e.dolu){ const o = H.gunesTutulmasi(e.t, n); if(o && o.t > t) B.push({k: "gunes", t: o.t, i: 2, ad: o.tur === "tam" ? "Tam güneş tutulması" : o.tur === "halkali" ? "Halkalı güneş tutulması" : "Parçalı güneş tutulması", not: `Güneş yüzeyinin %${v1(o.pay*100, o.pay < .1 ? 1 : 0)} kadarı örtülür`, hedef: 3}); else if(!o) B.push({k: "gunes", t: e.t, i: 2, ad: "Güneş tutulması", not: YOK, yok: 1}); }
    else { const q = H.gorunen(2, e.t, n); const G = H.golge(2, e.t); if(G && G.tur !== "yari") B.push(q.al <= 0 ? {k: "ay", t: e.t, i: 2, ad: "Büyük ayın tutulması", not: YOK, yok: 1} : {k: "ay", t: e.t, i: 2, ad: "Büyük ayın tutulması", not: `${G.tur === "tam" ? "Tam" : "Parçalı"} tutulma; tutulma ortasında ay ufkun ${Math.round(q.al)}° üstünde`, hedef: 2}); } }
  let s = 0; for(const b of H.J.bulusma){ if(b[0] < t || b[1] > 4 || s >= 8) continue; s++; const o = H.bulusma(b[0], n), g = o && o.gunes < -12;
    B.push({k: "bulus", t: o ? o.t : b[0], i: 2, ad: "Üç ayın buluşması", not: o ? `Buradan ${v1(o.yayilim)}° içinde${g ? ", gece" : o.gunes > -.8 ? ", ama gündüz" : ", alacakaranlıkta"}` : `Buradan görünmez; gezegen merkezinden ${v1(b[1])}°`, yok: o ? 0 : 1, hedef: 2}); }
  return B.sort((a, b) => a.t-b.t); }
let olayTur = "hepsi";
function olayListe(){ const L = olaylar.filter(o => olayTur === "hepsi" || o.k === olayTur).slice(0, 48); $("#gok-liste").innerHTML = (olayTur === "ay" || olayTur === "bulus" ? "" : `<div class="olay-s olay-n"><div class="olay"><span>Üç ay birden Güneş'in önünde<small>Takvimin 1000 yılında yok, ortalama 4000 yılda bir</small></span></div><button class="olay-h" data-ornek="ac">Örneği izle</button></div>`) + (L.map(o => `<div class="olay-s${o.yok ? " yok" : ""}"><button class="olay" data-olay="${olaylar.indexOf(o)}"><span>${o.ad}<small>${o.not}</small></span><span>${tarihYaz(o.t)}<small>${H.tarih(o.t, n.lon).yil}. yıl, ${saatYaz(H.tarih(o.t, n.lon))}</small></span></button>${haritaya ? `<button class="olay-h" data-harita="${o.t}" data-tur-h="${o.k}">Haritada</button>` : ""}</div>`).join("") || `<p class="not">Önümüzdeki 400 günde bu yerden görünen yok.</p>`);
  for(const b of kok.querySelectorAll("[data-tur]")) b.setAttribute("aria-checked", String(b.dataset.tur === olayTur)); }
function olayLevhasi(){ if(ornek) return ornekLevhasi(); dur(); gunKoy(); olaylar = []; const d = H.tarih(t, n.lon), L = $("#gok-olay"); L.querySelector("h2").textContent = "Tarih ve olaylar";
  L.querySelector(".levha-ic").innerHTML = `<form class="g-tarih"><label>Gün<input name="g" type="number" inputmode="numeric" min="1" max="31" value="${d.gun}"></label><label>Ay<select name="a">${AYLAR.map((q, k) => `<option value="${k}"${k === d.ay ? " selected" : ""}>${q}</option>`).join("")}</select></label><label>Yıl<input name="y" type="number" inputmode="numeric" min="1" max="${H.J.yil}" value="${d.yil}"></label><button>Git</button></form>
   <div class="secim kucuk" role="radiogroup" aria-label="Olay türü">${[["hepsi","Hepsi"],["gunes","Güneş"],["ay","Ay"],["bulus","Buluşma"]].map(([k, q]) => `<button role="radio" data-tur="${k}">${q}</button>`).join("")}</div>
   <div id="gok-liste"></div><p class="not">Tutulmalar önümüzdeki 400 gün için. “Haritada” olayın nereden göründüğünü gösterir; buradan görünmeyen olay, en iyi göründüğü yere götürür. Buluşma: üç ay, gezegen merkezinden 4 dereceden dar bir alanda. Saat, bulunduğun boylamın güneş saatidir. Takvim hesabın başladığı günden, 1. yılın 20 Mart'ından başlar ve ${H.J.yil} yıl sürer.</p>`;
  olayListe(); $("#gok-liste").innerHTML = `<p class="not">Hesaplanıyor…</p>`; levhaAc(L);
  // levha açılışı takılmasın: liste (yavaş telefonda ~0,8 s) kayma bitince
  setTimeout(() => { if(levha === L){ olaylar = olayBul(); olayListe(); } }, az_.matches ? 0 : 280); }

/* --- levha: atlasınkiyle aynı davranış --- */
function levhaAc(L){ if(levha && levha !== L) levhaKapat(false); dur(); levha = L; L.hidden = false; L.querySelector(".levha-ic").scrollTop = 0; L.classList.remove("acik"); L.getBoundingClientRect(); L.classList.add("acik"); kok.classList.add("levhali"); boyutla(); }
function levhaKapat(anim = true){ if(!levha) return; const L = levha; levha = null; L.classList.remove("acik"); L.style.transform = ""; kok.classList.remove("levhali"); if(anim) setTimeout(() => { if(levha !== L) L.hidden = true; }, 200); else L.hidden = true; boyutla(); }

/* --- hareket --- */
const dur = () => { akis = null; if(oynar){ oynar = false; $("#gok-oynat").setAttribute("aria-pressed", "false"); } };
// tek döngü: kare() içindeki zamanAl da iste() çağırır; ikinci bir istek açılırsa kareler her adımda ikiye katlanır
function iste(yalniz){ if(yalniz !== true) kirli = true; if(!raf && acik){ istendi = performance.now(); raf = requestAnimationFrame(kare); } }
function zamanAl(z){ t = sik(.001, H.son-1.001, z); iste(); }
const devam = () => { if(oynar) return; akis = null; oynar = true; gunBas = 0; $("#gok-oynat").setAttribute("aria-pressed", "true"); iste(); };
function gunKoy(){ const k = Math.round(gunKay); if(k){ const z = sik(.001, H.son-1.001, t+k); gunKay -= k; if(z !== t+k) gunKay = 0; t = z; } }
function git(az1, al1, fov1, sure = 550, bitti){ if(az_.matches) sure = 1; const d = ((az1-az+540)%360)-180; gecis = {b: performance.now(), sure, az0: az, al0: al, f0: fov, daz: d, al1: sik(1, 88, al1), f1: fov1, bitti}; iste(); }
function ayaGit(i, f){ const q = H.gorunen(i, t, n); if(q.al < -.6 && f < 12) f = 60; izle = false; git(q.az, i === 3 || f < 12 ? q.al : Math.max(16, q.al*.8), f, 550, () => { izle = f < 12 ? i : false; }); }
// yazılar akarken saniyede ~10 kez; durunca son hali
let yaziZ = 0, yaziS = 0;
function altYazi(){ kadranCiz(); clearTimeout(yaziS); if(performance.now()-yaziZ > 95){ yaziZ = performance.now(); yaz(); } else yaziS = setTimeout(() => { if(acik){ yaziZ = performance.now(); yaz(); } }, 100); }
// kareler uzun süre yavaşsa çözünürlük bir basamak iner (akıcılık netlikten önce)
let kareSay = 0, ADPR = 1.5, DPR = 2, olcS = [], olcOn = 0, istendi = 0, olcSur = -1, atla = 0, dingin = true, dinS = 0, kamera_ = "", oynadi = false;
// bakış dönerken zemin cihazın yetiştiği çözünürlükte (ADPR), durunca bir kez keskin çizilir
// hazır manzara tek doku okur, ucuzdur: durunca telefonun tam çözünürlüğünde
const zeminDpr = () => manzarada() ? dingin && !oynar && ADPR >= 1 ? Math.min(3, devicePixelRatio || 1) : ADPR < 1.5 ? Math.min(dpr, ADPR) : dpr : Math.min(dpr, dingin && !oynar ? (ADPR < .6 ? 1 : 1.5) : ADPR);
function kimildadi(){ oynadi = true; dingin = false; clearTimeout(dinS); dinS = setTimeout(() => { dingin = true; if(acik && !uzayda && zeminDpr() > ADPR) iste(); }, 220); }
// olcOn yalnız ardışık akan karelerde dolu: kare ne kadar uzun sürerse sürsün sayılır (25 Aralık: 400 ms üstü atılıyordu, en yavaş cihaz hiç inmiyordu)
function olc(z, sure){ const d = sure || (olcOn ? z-olcOn : 0); olcOn = z; if(d <= 0) return;
  if(arazi){ if(!arazi.hazir()){ olcS = []; return; } if(arazi.surum() !== olcSur){ olcSur = arazi.surum(); olcS = []; atla = 2; } if(atla){ atla--; return; } }   // yer kurulurken ve ilk karelerde yavaşlık geçicidir
  olcS.push(d); const s4 = olcS.slice(-4).sort((a, b) => a-b), iki = olcS.slice(-2), cok = s4.length === 4 && s4[1] > 70 || iki.length === 2 && Math.min(...iki) > 130; if(olcS.length < 24 && !cok) return; const o = cok ? Math.min(...iki) > 130 ? Math.min(...iki) : s4[1] : olcS.sort((a, b) => a-b)[olcS.length>>1]; olcS = []; if(o <= 27) return;
  const su = Math.min(dpr, ADPR), alt = uzayda ? 0 : [1, .75, .5].find(v => v < su-.01 && (v > .5 || o > 45) && (v === .5 || o < 70 || v <= su*Math.sqrt(45/o))); if(alt){ ADPR = alt; boyutla(); } else if(DPR > 1.25){ DPR = DPR > 1.6 ? 1.5 : 1.25; boyutla(); } }
function kare(z){ raf = 0; if(!acik) return; const ist = istendi;
  if(!uzayda && arazi && arazi.mesgul()){ const q = istendi; iste(true); istendi = q; return; }   // ekran kartı geride: yeni kare sıraya konmaz, yoksa ekran saniyelerce geriden gelir ve olc yavaşlığı göremez
  const dt = Math.max(0, Math.min(60, z-sonKare)); sonKare = z; let canli = false;
  if(gecis){ const w = Math.min(1, (z-gecis.b)/gecis.sure), e = 1-Math.pow(1-Math.max(0, w), 3); az = gecis.az0+gecis.daz*e; al = gecis.al0+(gecis.al1-gecis.al0)*e; fov = Math.exp(Math.log(gecis.f0)+(Math.log(gecis.f1)-Math.log(gecis.f0))*e); kirli = true; if(w >= 1){ const b = gecis.bitti; gecis = null; if(b) b(); } canli = true; }
  if(akis){ if(akis.tur === "zaman"){ kaydir(akis.v*dt); akis.v *= Math.exp(-dt/380); if(Math.abs(akis.v) < .012) akis = null; } else if(akis.tur === "yasla"){ const d = Math.round(gunKay)-gunKay; gunKay += d*Math.min(1, dt/70); if(Math.abs(d) < .01){ gunKay = Math.round(gunKay); gunKoy(); akis = null; } kirli = true; } else { bakis(akis.x*dt, akis.y*dt); const k = Math.exp(-dt/260); akis.x *= k; akis.y *= k; if(Math.hypot(akis.x, akis.y) < .02) akis = null; } if(!akis && olcek === "gun" && !oynar && gunKay%1) akis = {tur: "yasla"}; canli = true; }
  kareSay++;
  if(oynar){ const g = dt/1000*hiz*BIRIM[olcek]; if(olcek !== "gun") zamanAl(t+g); else if(uzayda) kaydir(-g*gunPx()); else { gunBas += g; const k = Math.floor(gunBas); if(k){ gunBas -= k; zamanAl(t+k); } } H.hazirla(t+91); if(t >= H.son-1.01) dur(); canli = true; }
  if(uzayda && uzay.adim(z)) kirli = canli = true;
  if(uzayda){ if(kirli){ kirli = false; uzay.ciz(C, {t: an(), n, W, HH, cx, cy, dpr, secili, dar: HH < 520, notY: Math.max(HH*.17, 132), hizli: oynar && olcek === "gun" && hiz > 2}); altYazi(); } if(canli) olc(z); else olcOn = 0; if(canli) iste(true); return; }
  if(yuk !== yukH && !uzayda){ const f = az_.matches ? 1 : 1-Math.exp(-dt/260); yuk += (yukH-yuk)*f; if(Math.abs(yukH-yuk) < 1) yuk = yukH; kirli = canli = true; }
  if(izle !== false && H.gorunen(izle, t, n).al < -.8){ const i = izle; izle = false; ayaGit(i, 60); canli = true; }
  if(izle !== false){ const q = H.gorunen(izle, t, n); az = q.az; al = sik(1, 88, q.al); }
  oynadi = false; if(kirli){ kirli = false; ciz(); altYazi(); }
  // parmakla çevirirken kare aralığı parmağın hızıdır; onun yerine karenin istenmesinden bitmesine geçen süre sayılır (8 ms: ekran yenilemesini bekleme payı)
  if(canli) olc(z); else if(oynadi) olc(z, performance.now()-ist-8); else olcOn = 0;
  if(canli) iste(true); }
function bakis(dx, dy){ if(uzayda){ uzay.cevir(dx, dy); kirli = true; return; } az = (az-dx/F/RAD/Math.max(.2, Math.cos(al*RAD))+360)%360; al = sik(1, 88, al+dy/F/RAD); kirli = true; }
function kaydir(dx){ if(olcek !== "gun") zamanAl(t-dx/gunPx()); else { gunKay -= dx/gunPx(); if(Math.abs(gunKay) >= 1){ const k = Math.trunc(gunKay), z = sik(.001, H.son-1.001, t+k); if(z === t+k) gunKay -= k; else gunKay = 0; t = z; } } kirli = true; iste(); }

function boyutla(){ W = innerWidth; HH = innerHeight; dpr = Math.min(DPR, devicePixelRatio || 1); for(const [c, h] of [[cv, HH], [yz, HH], ...(uzayda ? [[$("#uzay-cv"), HH]] : []), [kcv, kcv.clientHeight || 66]]){ const p = Math.round(W*dpr), q = Math.round(h*dpr); if(c.width !== p || c.height !== q){ c.width = p; c.height = q; } }
  const alt = levha ? (levha.offsetWidth > W*.8 ? levha.offsetHeight : 0) : $("#gok-alt").offsetHeight; cx = levha && levha.offsetWidth < W*.8 ? (W-levha.offsetWidth)/2 : W/2; cy = Math.max(120, (HH-alt)/2+38); iste(); }

function yukselt(h, ani){ yukH = h; if(ani) yuk = h; const d = $("#gok-yuksel"); d.setAttribute("aria-pressed", String(!!h)); d.lastElementChild.textContent = h ? "Yere in" : "Yüksel"; if(arazi) arazi.yuksel(h); iste(); }
function birimSec(b){ gunKoy(); if(uzayda) t = an(); gunKay = 0; akis = null; olcek = b; const d = $("#gok-birim"); d.textContent = BIRIM_AD[b]; d.setAttribute("aria-label", `Kadran birimi: ${BIRIM_AD[b].toLocaleLowerCase("tr-TR")}`); iste(); }
function bagla(){
  const P = new Map(); let bas = null, son = null;
  cv.addEventListener("pointerdown", e => { cv.setPointerCapture(e.pointerId); P.set(e.pointerId, {x: e.clientX, y: e.clientY}); akis = null; gecis = null; if(P.size === 1){ bas = {x: e.clientX, y: e.clientY, t: performance.now(), tasindi: false}; son = {x: 0, y: 0, t: performance.now()}; } else if(bas) bas.tasindi = true; });
  cv.addEventListener("pointermove", e => { const p = P.get(e.pointerId); if(!p) return; const dx = e.clientX-p.x, dy = e.clientY-p.y;
    if(P.size === 2){ const [a, b] = [...P.values()], d0 = Math.hypot(a.x-b.x, a.y-b.y); p.x = e.clientX; p.y = e.clientY; const d1 = Math.hypot(a.x-b.x, a.y-b.y); if(d0 > 8 && d1 > 8) yakinlas(d0/d1); return; }
    if(!bas) return; if(!bas.tasindi && Math.hypot(e.clientX-bas.x, e.clientY-bas.y) < 7) return; bas.tasindi = true; izle = false; p.x = e.clientX; p.y = e.clientY; bakis(dx, dy); const z = performance.now(), d = Math.max(4, z-son.t); son = {x: dx/d, y: dy/d, t: z}; iste(); });
  const birak = e => { if(!P.delete(e.pointerId)) return; if(P.size || !bas) return; if(!bas.tasindi && e.type === "pointerup") dokun(e.clientX, e.clientY); else if(performance.now()-son.t < 50 && Math.hypot(son.x, son.y) > .15 && !az_.matches){ akis = {tur: "bakis", x: son.x, y: son.y}; iste(); } bas = null; };
  cv.addEventListener("pointerup", birak); cv.addEventListener("pointercancel", birak);
  cv.addEventListener("wheel", e => { e.preventDefault(); yakinlas(Math.exp(e.deltaY*.0012)); }, {passive: false});
  let k = null; kcv.addEventListener("pointerdown", e => { kcv.setPointerCapture(e.pointerId); dur(); k = {x: e.clientX, b: e.clientX, v: 0, t: performance.now(), tasindi: false}; });
  kcv.addEventListener("pointermove", e => { if(!k) return; if(!k.tasindi && Math.abs(e.clientX-k.b) < 5) return; k.tasindi = true; const z = performance.now(), dx = e.clientX-k.x; k.v = .6*k.v+.4*dx/Math.max(4, z-k.t); k.x = e.clientX; k.t = z; kaydir(dx); });
  const kb = e => { if(!k) return; const q = k; k = null; if(!q.tasindi){ if(e.type === "pointerup" && olcek === "gun"){ const d = Math.round((e.clientX-W/2)/gunPx()); if(d) zamanAl(t+d); } return; } if(performance.now()-q.t < 60 && Math.abs(q.v) > .1 && !az_.matches) akis = {tur: "zaman", v: sik(-6, 6, q.v)}; else if(olcek === "gun") akis = {tur: "yasla"}; iste(); };
  kcv.addEventListener("pointerup", kb); kcv.addEventListener("pointercancel", kb);
  kcv.addEventListener("wheel", e => { e.preventDefault(); if(olcek === "saat") kaydir(-(e.deltaX || e.deltaY)*.6); else zamanAl(t+Math.sign(e.deltaX || e.deltaY)); }, {passive: false});
  $("#gok-kapat").addEventListener("click", kapat); $("#gok-an").addEventListener("click", olayLevhasi); $("#gok-olay-ac").addEventListener("click", () => ornek ? ornekKapat() : olayLevhasi());
  $("#gok-oynat").addEventListener("click", () => { if(oynar){ dur(); if(olcek === "gun" && gunKay%1) akis = {tur: "yasla"}; iste(); } else devam(); });
  $("#gok-yuksel").addEventListener("click", () => yukselt(yukH ? 0 : 300));
  $("#gok-birim").addEventListener("click", () => birimSec({dakika: "saat", saat: "gun", gun: "dakika"}[olcek]));
  $("#gok-aylar").addEventListener("click", e => { const b = e.target.closest("button"); if(!b) return; const i = +b.dataset.ay; if(uzayda){ if(i === secili) return ayLevhasi(i); secili = i; if(uzay.K.odak >= 0) uzay.odakla(i); return iste(); } const q = anlik.find(o => o.i === i), ekranda = q && q.x > 0 && q.x < W && q.y > 70 && q.y < HH-$("#gok-alt").offsetHeight; if(i === secili && ekranda) return ayLevhasi(i); secili = i; ayaGit(i, fov < 12 ? durbun(i) : Math.max(fov, 50)); });
  kok.addEventListener("click", e => { const b = e.target.closest("button"); if(!b) return;
    if(b.hasAttribute("data-kapat")) levhaKapat();
    else if(b.dataset.hiz){ hiz = +b.dataset.hiz; for(const q of kok.querySelectorAll("[data-hiz]")) q.setAttribute("aria-checked", String(q === b)); devam(); }
    else if(b.dataset.gorunus) gorunusSec(b.dataset.gorunus);
    else if(b.dataset.tur){ olayTur = b.dataset.tur; olayListe(); }
    else if(b.dataset.is === "durbun"){ levhaKapat(); if(uzayda) uzay.odakla(secili); else ayaGit(secili, durbun(secili)); iste(); }
    else if(b.dataset.git){ levhaKapat(); zamanAl(+b.dataset.git); if(!uzayda) ayaGit(secili, 70); }
    else if(b.dataset.ornek){ if(b.dataset.ornek === "ac") ornekAc(); else { levhaKapat(); if(b.dataset.ornek === "kapat") ornekKapat(); else { zamanAl(ornekO.t); if(uzayda) uzay.odakla(-1, {t: ornekO.t, n}); else ayaGit(3, 1.1); } } }
    else if(b.dataset.harita){ const f = haritaya, z = +b.dataset.harita; t = z; f(z, {...n}, b.dataset.turH); }
    else if(b.dataset.olay){ const o = olaylar[+b.dataset.olay]; if(o.yok && haritaya){ t = o.t; haritaya(o.t, {...n}, o.k); return; } secili = o.i; levhaKapat(); birimSec(o.k === "bulus" ? "saat" : "dakika"); zamanAl(o.t); if(!uzayda) ayaGit(o.hedef, o.k === "bulus" ? 14 : 1.6); else if(o.k === "bulus") uzay.hepsi(); else if(o.k === "gunes") uzay.odakla(-1, {t: o.t, n}); else uzay.gunesten(2, o.t); } });
  $("#gok-olay").addEventListener("submit", e => { e.preventDefault(); const f = e.target, y = sik(1, H.J.yil, Math.round(+f.y.value) || 1), a = +f.a.value, m = H.AY_GUN[a]+(a === 1 && H.artik(y) ? 1 : 0), g = sik(1, m, Math.round(+f.g.value) || 1); levhaKapat(); document.activeElement?.blur(); zamanAl(H.zaman(y, a, g, H.tarih(t, n.lon).saat, n.lon)); });
  for(const L of kok.querySelectorAll(".levha")){ let b = null; L.addEventListener("pointerdown", e => { if(!e.target.closest(".tutamak, header") || e.target.closest("button")) return; b = {y: e.clientY, t: performance.now()}; L.setPointerCapture(e.pointerId); L.style.transition = "none"; });
    L.addEventListener("pointermove", e => { if(b) L.style.transform = `translateY(${Math.max(0, e.clientY-b.y)}px)`; }); const s = e => { if(!b) return; const d = e.clientY-b.y, h = d/Math.max(16, performance.now()-b.t); b = null; L.style.transition = ""; if(d > 90 || h > .5) levhaKapat(); else L.style.transform = ""; }; L.addEventListener("pointerup", s); L.addEventListener("pointercancel", s); }
  addEventListener("resize", () => { if(acik) boyutla(); });
  kok.addEventListener("keydown", e => { if(e.target.closest("input, select, .levha")) return; const s = {dakika: 1/1440, saat: 1/144, gun: 1}[olcek]; if(e.key === "ArrowLeft") zamanAl(t-s); else if(e.key === "ArrowRight") zamanAl(t+s); else if(e.key === "+") yakinlas(1/1.3); else if(e.key === "-") yakinlas(1.3); else return; e.preventDefault(); }); }
const durbun = i => i === 2 ? 1.5 : i === 1 ? .5 : .16;
function yakinlas(k){ if(uzayda){ uzay.yakin(k); return iste(); } const f = sik(.1, 110, fov*k); if(f < 12 && k < 1 && izle === false){ const q = H.gorunen(secili, t, n), p = iz(yonVek(q.az, q.al)); if(p && Math.hypot(p.x-cx, p.y-cy) < 90) izle = secili; } else if(f > 14) izle = false; fov = f; iste(); }
function dokun(x, y){ if(levha) return levhaKapat();
  if(uzayda){ const u = uzay.anlik().filter(o => !o.gizli).map(o => ({...o, u: Math.max(0, Math.hypot(o.x-x, o.y-y)-o.r)})).sort((a, b) => a.u-b.u || a.r-b.r)[0]; if(!u || u.u > 24) return; if(u.i < 0){ if(uzay.tam() || uzay.K.odak >= 0) uzay.odakla(-1, {t: an(), n}); } else { secili = u.i; ayLevhasi(u.i); } return iste(); } const u = anlik.filter(o => o.i < 3).map(o => ({...o, u: Math.hypot(o.x-x, o.y-y)-o.r})).sort((a, b) => a.u-b.u)[0]; if(u && u.u < 26){ secili = u.i; ayLevhasi(u.i); iste(); } }

/* --- uzay görünümü --- */
let uzayYuk = null;
async function gorunusSec(g){ const u = g === "uzay"; if(u === uzayda) return; levhaKapat(false); akis = null;
  if(u){ try{ if(!uzay){ uzayYuk = uzayYuk || new Promise((ok, hata) => { const e = document.createElement("script"); e.src = "uzay.js"; e.onload = ok; e.onerror = () => hata(Error("uzay.js yüklenemedi")); document.head.appendChild(e); }); await uzayYuk; if(!acik) return; uzay = Uzay.kur($("#uzay-cv"), H, {YILDIZ, KISA, adlar, sakin: () => az_.matches}, () => { if(acik && uzayda) iste(); }); } }
    catch(e){ console.error(e); uzayYuk = null; const S = $("#gok-an").children[2]; S.textContent = "Uzay açılamadı: "+e.message; return; }
    gunKoy(); uzayda = true; uzay.basla(t); } else { gunKoy(); uzayda = false; gunKay = 0; }
  gorunusYaz(); boyutla(); if(!az_.matches) for(const c of [cv, $("#uzay-cv")]) c.animate([{opacity: 0}, {opacity: 1}], {duration: 320, easing: "ease-out"}); iste(); }
function gorunusYaz(){ $("#uzay-cv").hidden = !uzayda; $("#gok-yz").hidden = uzayda; zeminGoster(); kok.classList.toggle("uzayda", uzayda); cv.setAttribute("aria-label", uzayda ? "Uzaydan görünüm. Sürükleyince döner, iki parmak yakınlaştırır." : "Gökyüzü. Sürükleyince bakış yönü döner, iki parmak yakınlaştırır."); for(const b of kok.querySelectorAll("[data-gorunus]")) b.setAttribute("aria-checked", String((b.dataset.gorunus === "uzay") === uzayda)); }

/* --- giriş ve çıkış --- */
let yukS = null;
const yukle = () => yukS || (yukS = yukle_().catch(e => { yukS = null; throw e; }));
async function yukle_(){ const [J, b] = await Promise.all([fetch("data/gok.json", {cache: "no-cache"}).then(r => { if(!r.ok) throw Error("gök verisi yok"); return r.json(); }), fetch("data/gok_durum.bin", {cache: "no-cache"}).then(r => { if(!r.ok) throw Error("gök verisi yok"); return r.arrayBuffer(); })]);
  H = GokHesap.kur(J, new Float32Array(b)); insaEt();
  let z = 0; try{ z = +localStorage.getItem("gok-an") || 0; }catch(_){} const f = () => { if(!acik && !H.hazirla(z, 300)) setTimeout(f, 8); }; f(); }
function ilkAn(){ let z = 0; try{ z = +localStorage.getItem("gok-an"); }catch(_){} if(z > 0 && z < H.son-1) return z;
  for(let g=0;g<40;g++){ const q = H.zaman(1, 2, 20, 21, n.lon)+g; if(q > 0 && H.gorunen(2, q, n).al > 25 && H.gorunen(1, q, n).al > 8) return q; } return .9; }
// zemin: gök açıldıktan sonra arkadan kurulur, hazır olunca belirir; kurulamazsa düz ufuk kalır
let araziYuk = null, haritaya = null, zeminId = "#arazi-cv", uretilen = null, pano = null, panoYuk = null;
const manzarada = () => !!pano && arazi === pano;
function zeminGoster(){ for(const k of ["#arazi-cv", "#pano-cv"]){ const c = $(k); if(c) c.hidden = uzayda || k !== zeminId; } }
// hazır 360 derece manzara (panorama.js): zeminin yerine geçer; yüklenemezse o yerin üretilen arazisi kurulur
async function panoKur(yer){ if(!panoYuk) panoYuk = new Promise((ok, hata) => { const b = document.createElement("script"); b.src = "panorama.js"; b.onload = ok; b.onerror = () => hata(Error("panorama.js yüklenemedi")); document.head.appendChild(b); });
  await panoYuk; let c = $("#pano-cv"); if(!c){ c = document.createElement("canvas"); c.id = "pano-cv"; c.setAttribute("aria-hidden", "true"); $("#arazi-cv").after(c); }
  if(!pano) pano = Panorama.kur(c, () => { if(pano && pano.hazir()) c.classList.add("hazir"); if(acik) iste(); }); arazi = pano; zeminId = "#pano-cv"; zeminGoster(); await pano.kurYer(yer.pano); if(acik) iste(); }
async function araziKur(yer){ const e = $("#arazi-cv");
  if(yer.pano && !ornek){ $("#gok-yuksel").hidden = true; yukselt(0, true); try{ await panoKur(yer); return; }catch(h){ console.error("panorama", h); panoYuk = null; if(pano && !pano.hazir()) pano = null; const c = $("#pano-cv"); if(c && !pano) c.remove(); } }
  arazi = uretilen; zeminId = "#arazi-cv"; zeminGoster(); ADPR = ADPR < .75 ? .75 : ADPR < 1 ? 1 : 1.5;   // öğrenilen basamak korunur, yeni yerde yalnız bir üstü denenir
  e.classList.remove("hazir"); $("#gok-yuksel").hidden = true; yukselt(0, true); if(!yer.sinir) return; try{ if(!araziYuk){ await new Promise(ok => setTimeout(ok, 350)); araziYuk = araziYuk || new Promise((ok, hata) => { const y = (ad, sonra) => { const b = document.createElement("script"); b.src = ad; b.onload = sonra; b.onerror = () => hata(Error(ad+" yüklenemedi")); document.head.appendChild(b); }; y("arazi_doku.js", () => y("arazi_tur.js", () => y("arazi.js", ok))); }); } await araziYuk;
    if(!uretilen) uretilen = Arazi.kur(e, H.R, () => { if(uretilen.hazir()){ e.classList.add("hazir"); if(arazi === uretilen) $("#gok-yuksel").hidden = false; } if(acik) iste(); }); if(yerBilgi !== yer) return; arazi = uretilen; await arazi.kurYer(n, H.tarih(t, n.lon).ay, yer.sinir, yer.ust); }catch(h){ console.error("arazi", h); if(!uretilen) araziYuk = null; } }
// manzaranın çizildiği ışığa en yakın an: aynı ay, Güneş aynı yönde
function manzaraAni(p){ let z0 = 0; try{ z0 = +localStorage.getItem("gok-an") || 0; }catch(_){} const y = H.tarih(z0, n.lon).yil; let g = H.zaman(y, p.ay, 15, 14, n.lon); if(!(g > 0 && g < H.son-1)) g = H.zaman(y > 1 ? y-1 : 2, p.ay, 15, 14, n.lon);
  let iyi = g, en = 999; for(let k=-20;k<=20;k++){ const q = H.gorunen(3, g+k/160, n), f = Math.abs((q.az-p.gunes[0]+540)%360-180); if(f < en){ en = f; iyi = g+k/160; } } return iyi; }
async function ac(yer, bitti){ await yukle(); if(acik) return; n = {lat: yer.lat, lon: yer.lon}; kara = !!yer.kara; kapandi = bitti; t = yer.t !== undefined ? yer.t : yer.pano ? manzaraAni(yer.pano) : ilkAn(); haritaya = yer.harita; yerBilgi = yer; fov = 75; izle = false; gunKay = 0; acik = true; kok.hidden = false;
  secili = 2; const q = H.gorunen(2, t, n); az = q.al > 0 ? q.az : H.gorunen(3, t, n).az; al = 26; boyutla(); if(q.al > 0) al = sik(16, 56, q.al*.66); if(yer.pano && yer.t === undefined) [az, al] = yer.pano.bakis; araziKur(yer); cancelAnimationFrame(raf); raf = 0; kirli = true; kare(performance.now()); kok.getBoundingClientRect(); kok.classList.add("acik"); document.body.classList.add("gokte"); clearTimeout(ac.z); ac.z = setTimeout(() => { if(acik) document.body.classList.add("gokte-tam"); }, 520); cv.focus({preventScroll: true}); if(yer.t !== undefined){ secili = 2; birimSec(yer.tur === "bulus" ? "saat" : "dakika"); ayaGit(yer.tur && yer.tur !== "gunes" ? 2 : 3, yer.tur === "bulus" ? 14 : 1.6); } }
function kapat(){ if(!acik) return; ornekKapat(false); dur(); gunKoy(); if(uzayda){ uzayda = false; gunKay = 0; gorunusYaz(); } levhaKapat(false); acik = false; cancelAnimationFrame(raf); raf = 0; if(!yerBilgi.pano) try{ localStorage.setItem("gok-an", t.toFixed(4)); }catch(_){} document.body.classList.remove("gokte-tam"); void document.body.offsetWidth; document.body.classList.remove("gokte"); kok.classList.remove("acik"); clearTimeout(ac.z); ac.z = setTimeout(() => { if(!acik) kok.hidden = true; }, 520); const e = H.evre(2, t); if(kapandi) kapandi({pay: e.pay, buyuyor: e.dongu < .5}); }
// geri tuşu: önce levha, sonra dürbün, sonra harita
function geri(){ if(levha) levhaKapat(); else if(uzayda){ if(uzay.tam()) gorunusSec("gok"); else { uzay.hepsi(); iste(); } } else if(fov < 12) { izle = false; git(az, Math.max(16, al*.8), 70); } else if(ornek) ornekKapat(); else kapat(); }
window.Gok = {hazirla: yukle, hesap: () => H, ac, kapat, geri, acik: () => acik, _: {durum: () => ({t, n, az, al, fov, secili, izle, olcek, hiz, arazi: arazi && arazi.bilgi(), araziSu: () => arazi && arazi.suDenetim(), kareSay, uzayda, kamera: uzay && {...uzay.K, gecis: null}, uzayAnlik: uzay && uzay.anlik(), dpr, ADPR, oynar, araziUfuk: a => arazi && arazi.ufuk(a), levha: levha && levha.id, ornek: !!ornek, anlik}), git: zamanAl, yon: (a, l) => { izle = false; gecis = null; az = a; al = l; iste(); }, bak: (i, f) => { if(i < 3) secili = i; ayaGit(i, f); }, hesap: () => H, araziDene: (y, sinir, ust) => arazi.kurYer(y, H.tarih(t, y.lon).ay, sinir, ust)}};
})();
