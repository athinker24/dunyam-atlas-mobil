/* Dünyam'ın kendi hayvanları (24 Aralık; sahibi örnek ekranlarla onayladı: "Onaylıyorum, atlasa eklemeye başla").
   Veri: uretim/hayvan/tur.py. Burada yalnız veri okuma ve yazı; harita çizimi, levha ve geri tuşu app.js'te.
   - burada(n): noktada yaşayan türler. Yerler ardışık uzunluk olarak gelir (tur_bugun.bin), açılmadan ikili aramayla okunur.
   - yer / tur / dizin: noktanın listesi, bir hayvanın sayfası, bütün hayvanlar. Kısayollar data-hv özniteliğiyle.
   - boy / besin: insanla aynı ölçekte resim; besini, avları, düşmanları (çıkarım; tür sayfasında yazılı).
   - goc(id): bir türün 17 dönemi ve bugünü (uretim/hayvan/donem.py); dönemin haritası 7 sınıflı 8 bitlik dizi.
   - kucukHarita: "Tarihi" satırlarındaki küçük haritalar; satıra dokununca göç haritası o dönemde açılır. */
"use strict";
(function(){
const BUGUN = 17, SAYFA = BUGUN + 1;   // tur.json zaman: 17 dönem; son sıra bugün
const vir = s => String(s).replace(".", ","), bin = v => Math.round(v).toLocaleString("tr-TR");
const TEKIL = {otobur: "İri otobur", yirtici: "Büyük yırtıcı", kucuk: "Küçük memeli", primat: "Primat", kus: "Kuş", surungen: "Sürüngen"};
const SUZ = {otobur: "İri otobur", yirtici: "Yırtıcı", kucuk: "Küçük", primat: "Primat", kus: "Kuş", surungen: "Sürüngen", deniz: "Deniz", gol: "Göl"};
const kucult = s => s.toLocaleLowerCase("tr-TR");
const alanYaz = a => a >= 950 ? vir((a/1000).toFixed(1)).replace(/,0$/, "") + " milyon km²" : bin(Math.max(1, a)) + " bin km²";

// bir maske: ardışık uzunlukların birikimli sonları; çift sıradakiler boş, tek sıradakiler dolu
function uclar(b, p, n){ const s = []; let i = 0;
  while(i < n){ let v = 0, k = 0, x; do { x = b[p++]; v += (x & 127)*2**k; k += 7; } while(x > 127); i += v; s.push(i); }
  return [Uint32Array.from(s), p]; }
function dolu(u, i){ let a = 0, b = u.length - 1; while(a < b){ const m = (a + b) >> 1; if(u[m] > i) b = m; else a = m + 1; } return (a & 1) === 1; }
function boya(u, f){ for(let k = 1; k < u.length; k += 2) for(let i = u[k-1]; i < u[k]; i++) f(i); }

// atlasın parmak izi; uretim/hayvan/iz.py ile AYNI kalmalı (test karşılaştırır)
// insan.js de okur
const geri = `<button class="hv-geri" data-hvgeri aria-label="Geri"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>`;
const INSAN = "M30 1C24.6 1 21.4 5 21.6 10.6C21.8 16 24 20.6 26.4 22.8C26.6 25.4 26.2 27 24.6 28C20.4 30 14.6 30.6 11.8 34C9.4 37 9.2 43 8.4 50C7.6 58 5.6 64 4.6 71C3.8 76.6 3.6 82 3.4 86.4C3.2 90 4 94 6.4 94.6C8.6 95 9.6 92 9.8 88C10 82.6 11 77.4 12.2 71.6C13.4 66 14.6 60.6 15.6 55.6C16.2 60 16.8 64.6 16.6 69C16.4 74 15.4 79 15.2 85C15 95 16.2 106 17 116C17.6 124 17.4 132 18 141C18.4 148 19.2 154 19 160C18.8 163.6 14.6 166 14 168.4C13.8 169.6 14.8 170 16.4 170L25.4 170C26.6 170 27 169 26.9 167.4C26.7 162 26.4 156 26.8 148C27.2 138 27.8 128 28.2 118C28.6 108 29.2 99 30 91C30.8 99 31.4 108 31.8 118C32.2 128 32.8 138 33.2 148C33.6 156 33.3 162 33.1 167.4C33 169 33.4 170 34.6 170L43.6 170C45.2 170 46.2 169.6 46 168.4C45.4 166 41.2 163.6 41 160C40.8 154 41.6 148 42 141C42.6 132 42.4 124 43 116C43.8 106 45 95 44.8 85C44.6 79 43.6 74 43.4 69C43.2 64.6 43.8 60 44.4 55.6C45.4 60.6 46.6 66 47.8 71.6C49 77.4 50 82.6 50.2 88C50.4 92 51.4 95 53.6 94.6C56 94 56.8 90 56.6 86.4C56.4 82 56.2 76.6 55.4 71C54.4 64 52.4 58 51.6 50C50.8 43 50.6 37 48.2 34C45.4 30.6 39.6 30 35.4 28C33.8 27 33.4 25.4 33.6 22.8C36 20.6 38.2 16 38.4 10.6C38.6 5 35.4 1 30 1Z";
const bas = (ad, alt) => `<header class="d-bas hv-bas">${geri}<div><h3>${ad}</h3><p>${alt}</p></div></header>`;
function iz(g, b){ let h = 0x811C9DC5; const ek = s => { for(let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193); };
  for(const a of [g.elev, g.aylik.T, g.aylik.P]) ek(`${Math.round(a.lo*100)},${Math.round(a.hi*100)},${a.data};`);
  for(const k of Object.keys(b).sort((x, y) => x - y)) ek(`${k}:${Math.round(b[k].pay*1e4)};`);
  return (h >>> 0).toString(16).padStart(8, "0"); }

function kur(J, K){
  const w = J.w, h = J.h, N = w*h, kes = J.kesit, DZ = J.denizler || {w: 1, h: 1, kesit: [0, 0, 1, 1], balik: []}, DN = DZ.w*DZ.h, T = J.turler, ID = Object.fromEntries(T.map(t => [t.id, t]));
  const YAS = T.filter(t => !t.sondu), SON = T.length - YAS.length, KARADA = YAS.filter(t => !t.cins), DENIZDE = YAS.filter(t => t.sinif === "deniz"), GOLDE = YAS.filter(t => t.sinif === "gol");
  const cek = ad => fetch("data/" + ad).then(r => { if(!r.ok) throw Error(ad); return r.arrayBuffer(); }).then(b => new Uint8Array(b));
  const anlar = (b, n = N) => { const l = []; let p = 0, u; for(let k = 0; k < SAYFA; k++){ [u, p] = uclar(b, p, n); l.push(u); } return l; };
  let yer = null, kara = null, isi = null, dYer = null, dKara = null, dIsi = null;
  // bugünkü yerler ve dönemlerin karası: ilk gerektiğinde bir kez
  const hazirla = () => isi || (isi = Promise.all([cek("tur_bugun.bin"), cek("tur_kara.bin")]).then(([b, k]) => { let p = 0; const l = [];
      for(const t of KARADA){ let u; [u, p] = uclar(b, p, N); l.push([t, u]); } kara = anlar(k); yer = l; }).catch(e => { isi = null; throw e; }));
  // denizin hayvanları ayrı ızgarada (0,08 derece); sonda dört balık grubu
  const dHazirla = () => dIsi || (dIsi = Promise.all([cek("deniz_bugun.bin"), cek("deniz_kara.bin")]).then(([b, k]) => { let p = 0; const l = [];
      for(const t of [...DENIZDE, ...DZ.balik]){ let u; [u, p] = uclar(b, p, DN); l.push([t, u]); } dKara = anlar(k, DN); dYer = l; }).catch(e => { dIsi = null; throw e; }));
  // denizde yaşayanlar: {l: türler, b: balık grupları}; veri inmediyse ya da pencere dışıysa null
  function denizde(n){ if(!dYer){ dHazirla().then(K.tazele, () => {}); return null; }
    const k = DZ.kesit, x = Math.min(DZ.w - 1, Math.max(0, Math.floor((n.lon - k[0])/(k[2] - k[0])*DZ.w))), y = Math.min(DZ.h - 1, Math.max(0, Math.floor((k[3] - n.lat)/(k[3] - k[1])*DZ.h)));
    let i = y*DZ.w + x, ed = 99; if(dolu(dKara[BUGUN], i)) for(let dy = -4; dy <= 4; dy++) for(let dx = -4; dx <= 4; dx++){ const X = x + dx, Y = y + dy, d = dx*dx + dy*dy; if(d < ed && X >= 0 && Y >= 0 && X < DZ.w && Y < DZ.h && !dolu(dKara[BUGUN], Y*DZ.w + X)){ ed = d; i = Y*DZ.w + X; } }
    const o = dYer.filter(([, u]) => dolu(u, i)).map(([t]) => t); return {l: o.filter(t => t.id).sort((a, b) => b.kg - a.kg), b: o.filter(t => !t.id)}; }
  function hucre(n){ const x = Math.floor((n.lon - kes[0])/(kes[2] - kes[0])*w), y = Math.floor((kes[3] - n.lat)/(kes[3] - kes[1])*h);
    let en = null, ed = 99;
    // kıyıda çizilen kara bu ızgaranın karasından taşabilir: en yakın kara hücresi (en çok 3 hücre, ~30 km)
    for(let dy = -3; dy <= 3; dy++) for(let dx = -3; dx <= 3; dx++){ const X = x + dx, Y = y + dy, d = dx*dx + dy*dy; if(d < ed && X >= 0 && Y >= 0 && X < w && Y < h && dolu(kara[BUGUN], Y*w + X)){ ed = d; en = Y*w + X; } }
    return en; }
  let son = null;
  // noktada yaşayanlar, ağırdan hafife; veri inmediyse null
  function burada(n){ if(!yer){ hazirla().then(K.tazele, () => {}); return null; }
    const i = hucre(n); if(son && son.i === i) return son.l;
    const l = i === null ? [] : yer.filter(([, u]) => dolu(u, i)).map(([t]) => t).sort((a, b) => b.kg - a.kg); son = {i, l}; return l; }

  /* göl hayvanları ızgaradan değil dokunulan gölden bulunur: app.js'in verdiği göl (K.golde: kutu merkezi, tuzlu mu, alan) türün `goller` listesinde mi;
     ırmakta yaşayan için ırmağın çizgisine uzaklık (K.tol, derece). Göl ve ırmak yoksa null */
  function golde(n){ const g = K.golde ? K.golde(n.lon, n.lat) : null;
    if(g){ return {g, l: GOLDE.filter(t => t.goller.some(m => Math.abs(m[0] - g.m[0]) < .03 && Math.abs(m[1] - g.m[1]) < .03)).sort((a, b) => b.kg - a.kg)}; }
    const c = Math.cos(n.lat*Math.PI/180), tol = K.tol ? K.tol() : .1, l = GOLDE.filter(t => t.irmak && t.irmak.some((p, i) => { if(!i) return false; const q = t.irmak[i-1], ax = (q[0] - n.lon)*c, ay = q[1] - n.lat, dx = (p[0] - q[0])*c, dy = p[1] - q[1];
      const u = Math.max(0, Math.min(1, -(ax*dx + ay*dy)/(dx*dx + dy*dy || 1))); return Math.hypot(ax + u*dx, ay + u*dy) < tol; }));
    return l.length ? {g: null, l} : null; }
  const mevsim = (t, g) => !t.gocmen || !g ? "" : g.m[0] < t.goller[t.goller.length-1][0] + .03 && Math.abs(g.m[1] - t.goller[t.goller.length-1][1]) < .03 ? "kışın burada" : "yazın burada";
  const golOge = o => `<div class="hv-g">${o.l.map(t => oge(t, mevsim(t, o.g))).join("")}</div>`;

  const res = (t, k) => `data/tur/${t.id}${k ? "-k" : ""}.webp`;
  const oge = (t, not) => `<figure data-hv="${t.id}" role="button" tabindex="0"><img src="${res(t, 1)}" alt="" width="240" height="180" loading="lazy" decoding="async"><figcaption>${t.ad}<small>${not || (t.sondu ? "söndü" : t.kisa)}</small></figcaption></figure>`;
  const kapak = l => `<div class="hv-g${l.length === 4 ? " iki" : ""}">${l.map(t => oge(t)).join("")}</div>`;
  const gruplar = l => J.siniflar.map(([k, ad]) => { const g = l.filter(t => t.sinif === k); return g.length ? `<section class="d-bolum"><h4 class="hv-b">${ad}<span>${g.length}</span></h4>${kapak(g)}</section>` : ""; }).join("");
  const SAYAR = `Sayı yalnız bu dünya için tasarlanan ${KARADA.length} kara türünü sayar. Daha küçük ve sıradan hayvanlar ayrıca vardır, burada yazmaz.`;
  const DGRUP = [["Memeliler", ["Deniz memelisi"]], ["Balıklar", ["Balık"]], ["Ahtapotlar ve kabuklular", ["Ahtapot", "Kabuklu kafadan bacaklı"]], ["Öbürleri", ["Deniz sürüngeni", "Denizyıldızı akrabası", "Eklem bacaklı"]]];
  const denizGrup = l => DGRUP.map(([ad, c]) => { const g = l.filter(t => c.includes(t.cins)); return g.length ? `<section class="d-bolum"><h4 class="hv-b">${ad}<span>${g.length}</span></h4>${kapak(g)}</section>` : ""; }).join("");
  const suru = b => b.length ? `<p class="hv-yz">Balık sürüleri: ${nerede(b)}.</p>` : "";
  function denizYaz(n){ const o = denizde(n); if(!o) return `<div class="hv-yer"><p class="d-cumle">Hayvanlar yükleniyor.</p></div>`;
    return `<div class="hv-yer"><p class="d-cumle">${o.l.length ? `Bu denizde ${o.l.length} tür yaşıyor.` : "Tasarlanan türlerden hiçbiri burada yaşamıyor."}</p>${eskiNot()}${suru(o.b)}${denizGrup(o.l)}<p class="hv-not">Sayı yalnız bu dünya için tasarlanan ${DENIZDE.length} deniz hayvanını sayar.</p>${HEPSI}</div>`; }
  const denizSatir = n => { const o = denizde(n); return !o ? "" : K.kalem("Hayvanlar", o.l.length ? `${o.l.length} tür` : "tasarlanan tür yok", (o.l.length ? kapak(o.l) : "") + suru(o.b) + HEPSI); };
  const HEPSI = `<button class="hv-dm ince" data-hv="*">Bütün hayvanlar</button>`;
  // balonun resimleri: önce birer otobur ve yırtıcı, sonra en ağırlar
  const dizi = l => { const o = l.find(t => t.sinif === "otobur"), y = l.find(t => t.sinif === "yirtici"), s = [o, y].filter(Boolean);
    for(const t of l) if(s.length < 3 && !s.includes(t)) s.push(t); return s.sort((a, b) => b.kg - a.kg).map(t => `<img src="${res(t, 1)}" alt="">`).join(""); };
  function golYaz(n, o){ const k = burada(n) || [], ne = o.g ? "gölde" : "ırmakta";
    return `<div class="hv-yer"><p class="d-cumle">${o.l.length ? `Bu ${ne} ${o.l.length} tür yaşıyor.` : "Tasarlanan göl hayvanlarından hiçbiri burada yaşamıyor."}</p>${eskiNot()}${o.l.length ? `<section class="d-bolum">${golOge(o)}</section>` : ""}`
      + (k.length ? `<p class="d-cumle hv-ky2">Kıyısında ${k.length} tür yaşıyor.</p>${gruplar(k)}` : "") + `<p class="hv-not">Balıklar ve sıradan küçük hayvanlar ayrıca vardır, burada yazmaz.</p>${HEPSI}</div>`; }
  function yerYaz(n){ const o = golde(n); if(o) return golYaz(n, o); const l = burada(n);
    if(!l) return `<div class="hv-yer"><p class="d-cumle">Hayvanlar yükleniyor.</p></div>`;
    return `<div class="hv-yer"><p class="d-cumle">${l.length ? `Burada ${l.length} tür yaşıyor.` : "Tasarlanan türlerden hiçbiri burada yaşamıyor."}</p>${eskiNot()}${gruplar(l)}<p class="hv-not">${SAYAR}</p>${HEPSI}</div>`; }
  const satir = n => { const o = golde(n), l = burada(n); if(o && o.l.length) return K.kalem("Hayvanlar", `${o.l.length} tür`, golOge(o) + (l && l.length ? `<p class="hv-yz">Kıyısında ${l.length} tür yaşıyor.</p>` + kapak(l) : "") + HEPSI); return !l ? "" : l.length ? K.kalem("Hayvanlar", `${l.length} tür`, kapak(l) + HEPSI) : K.kalem("Hayvanlar", "tasarlanan tür yok", HEPSI); };
  const enYaygin = c => (J.topluluk[c] || []).map(id => ID[id].ad);

  // yerler öbür repoda hesaplanıyor: atlas o günden beri değiştiyse söyle (ilk gerektiğinde bir kez bakılır)
  let _eski = null; const eski = () => _eski ?? (_eski = !!J.iz && !!K.iz && K.iz() !== J.iz);
  const eskiNot = () => eski() ? `<p class="hv-not hv-eski">Hayvanların yerleri eski: atlasın iklimi, bitki örtüsü ya da arazisi değişti, yerler henüz yeniden hesaplanmadı.</p>` : "";
  const nerede = l => l.length > 2 ? l.slice(0, -1).join(", ") + " ve " + l[l.length-1] : l.join(" ve ");
  /* boy: hayvan ve 170 cm'lik insan aynı ölçekte (birim cm). Küçük hayvanda çerçeve daralır, insanın yalnız alt bölümü görünür */
  const uzunluk = v => v >= 200 ? vir(+(v/100).toFixed(2)) + " m" : `${v} cm`;
  const OLCU = {o: "Omzu", q: "Kalçası", b: "Burnundan kuyruk ucuna", g: "Başı ve gövdesi", d: "Ayakta boyu", k: "Kabuğu", a: "Kanat açıklığı", c: "Kolları açıkken boyu", s: "Sapları"};
  function boy(t){ const [k, cm, en, yuk, tah] = t.boy, yakin = Math.max(en*.6, yuk) < 45, ara = yakin ? 12 : 22;
    const yuz = t.sinif === "deniz" && !t.yerde && !yakin, V = Math.max((yakin ? 68 : Math.max(170, yuz ? Math.min(yuk*1.15, yuk + 40) : yuk))*1.1, (60 + ara + en + (yakin ? 12 : 24))*.75), G = V/.75, x0 = (G - 60 - ara - en)/2, yer = V*.95, ad = V > 500 ? 200 : V > 120 ? 100 : 25, c = [], yz = [];
    for(let y = ad; y < yer - V*.06; y += ad){ c.push(`<path class="cz" d="M0 ${yer - y}H${G}"/>`); yz.push(`<text x="${G*.985}" y="${yer - y - V*.012}" text-anchor="end" font-size="${V*.042}">${y >= 100 ? y/100 + " m" : y + " cm"}</text>`); }
    const alt = yuz ? Math.max((170 - yuk)/2, yuk*.08) : 0;
    return `<div class="hv-bb" hidden><svg class="hv-boy${t.sinif === "deniz" || t.su === 1 ? " su" : ""}" viewBox="0 0 ${G.toFixed(1)} ${V.toFixed(1)}" role="img" aria-label="${t.ad} ve 170 cm boyunda bir insan, aynı ölçekte">${c.join("")}<path class="yr" d="M0 ${yer}H${G}"/>`
      + `<path class="in" transform="translate(${x0.toFixed(1)} ${(yer - 170).toFixed(1)})" d="${INSAN}"/><image href="data/tur/${t.id}-s.webp" x="${(x0 + 60 + ara).toFixed(1)}" y="${(yer - yuk - alt).toFixed(1)}" width="${en}" height="${yuk}"/>${t.su > 0 && t.su < 1 ? `<rect class="sg" x="0" y="${(yer - yuk*(1 - t.su)).toFixed(1)}" width="${G.toFixed(1)}" height="${(V - yer + yuk*(1 - t.su)).toFixed(1)}"/>` : ""}${yz.join("")}</svg>`
      + `<p class="hv-yz">${k === "b" && (t.sinif === "kus" || t.cins === "Göl kuşu") ? "Gagasından kuyruk ucuna" : OLCU[k]} yaklaşık <b>${uzunluk(cm)}</b>, insan 170 cm${yakin ? "; çerçeveye yalnız alt bölümü sığıyor" : ""}.${tah ? " Hayvanın ölçüsü kütlesinden tahmin." : ""}</p></div>`; }
  // sayfa resimle açılır; "Boyu" aynı yerde insanla karşılaştırmayı gösterir (sahibi: "Asıl görsel hayvanın görseli olsun")
  function gorsel(b){ const k = b.closest(".hv-gor"), boyu = b.dataset.hvgor === "boy"; k.querySelector(".hv-res").hidden = boyu; k.querySelector(".hv-bb").hidden = !boyu;
    for(const x of k.querySelectorAll("[data-hvgor]")) x.setAttribute("aria-checked", String(x === b)); }
  // besin zinciri: bedeni ve yurdu tutan çiftler (uretim/hayvan/beslenme.py); yavru: yetişkini avcısına göre fazla iri
  const cift = ([id, y]) => oge(ID[id], y ? "yavrusu" : "");
  const sirali = l => `<div class="hv-g">${l.slice(0, 6).map(cift).join("")}</div>` + (l.length > 6 ? `<details class="hv-d"><summary>${l.length - 6} tür daha</summary><div class="hv-g">${l.slice(6).map(cift).join("")}</div></details>` : "");
  function besin(t){ const et = t.av.length > 0;
    const bol = (ad, n, ic) => `<section class="d-bolum"><h4 class="hv-b">${ad}${n ? `<span>${n}</span>` : ""}</h4>${ic}</section>`, dus = (t.dusman || []).map(([c, y]) => [c, 0, y]);
    const yalniz = dus.length && dus.every(d => d[2]), kimi = dus.some(d => d[2]);
    return (et ? bol("Avları", t.av.length, sirali(t.av)) : "")
      + (dus.length ? bol("Düşmanları", dus.length, (kimi ? `<p class="hv-yz">${yalniz && t.sinif === "gol" ? "Yetişkini avlanmaz, yalnız yumurtası ya da yavrusu alınır." : yalniz ? "Yetişkini avlanamayacak kadar iri, yalnız yavrusu avlanır." : "Bir bölümü yalnız yavrusunu alabilir."}</p>` : "") + sirali(dus))
        : t.dusNot ? bol("Düşmanları", 0, `<p class="hv-yz">${t.dusNot}</p>`) : t.dusman ? bol("Düşmanları", 0, `<p class="hv-yz">Listedeki yırtıcılardan hiçbirinin düzenli avı değil.</p>`) : ""); }
  // yaşayış künyesi: uzun paragraf yerine kısa satırlar; tarif "Görünüşü"nde kapalı durur (sahibi: "daha kompakt şekilde daha çok bilgi")
  const URK = ["neredeyse hiç", "az", "orta", "çok", "aşırı"], TEH = ["yok", "az", "orta", "yüksek", "çok yüksek"];
  function kunye(t){ const [etkin, top, yurt, av, hiz, omur, yavru, ses, zayif, urkek, tehlike] = t.kunye;
    const s = (ad, d, g) => `<div${g ? ' class="g"' : ""}><dt>${ad}</dt><dd>${d}</dd></div>`;
    const o = (ad, n, w) => `<div class="hv-olc"><span>${ad}</span><span aria-hidden="true">${w.map((_, k) => `<i${k < n ? ' class="d"' : ""}></i>`).join("")}</span><b>${w[n-1]}</b></div>`;
    return `<section class="d-bolum hv-ky"><dl>${s("Ne yer", t.besin, t.besin.length > 26)}${s("Etkin", etkin, t.besin.length > 26)}${s("Topluluk", top, 1)}${s(av[0] === "A" ? "Avlanma" : "Korunma", av.slice(2), 1)}`
      + `${s("Yurt", yurt)}${s("Yavru", yavru)}${s("Hız", hiz + " km/sa")}${s("Ömür", omur + " yıl")}${s("Sesi", ses, 1)}${s("Zayıf yanı", zayif, 1)}</dl>${o("Ürkeklik", urkek, URK)}${o("İnsana tehlike", tehlike, TEH)}</section>`
      + `<details class="d-bolum hv-gr"><summary>Görünüşü</summary><p>${t.tarif}</p></details>`; }
  function tur(id){ const t = ID[id], b = t.beden.split(", "), kg = / kg$/.test(t.kisa);
    const ilk = t.id === "kutuk-zambagi" ? ["4 ile 8 m", "sapının boyu"] : kg ? [vir(+t.kg.toFixed(t.kg < 10 ? 1 : 0)).replace(/,0$/, ""), / ile /.test(b[0]) ? "kg, " + b[0].replace(/ kg$/, "") : /^yaklaşık/.test(b[0]) ? "kg, yaklaşık" : "kg"] : [t.kisa.replace(/^(\S+ \S+) (\S+) /, "$1 $2 "), b[0] === t.kisa ? "boyu" : b[0]];
    const a = t.alanlar[BUGUN], s = t.sondu ? [ilk, ["Söndü", J.zaman[t.sondu-1]]]
      : [ilk, [`${t.kis_yaz[0]}°`.replace("-", "−"), t.sinif === "gol" ? (t.gocmen ? "kışlığının kışı" : "yurdunun kışı") : t.gocmen ? "kışlığının suyu" : t.cins ? "kışın suyu" : "yurdunun kışı"], [`${t.kis_yaz[1]}°`.replace("-", "−"), t.sinif === "gol" ? (t.gocmen ? "yazlığının yazı" : "yurdunun yazı") : t.gocmen ? "yazlığının suyu" : t.cins ? "yazın suyu" : "yurdunun yazı"], t.sinif === "gol" ? [bin(a), t.irmakKm ? `bin km² göl, ${bin(t.irmakKm)} km ırmak` : "bin km² göl"] : a >= 950 ? [vir((a/1000).toFixed(1)).replace(/,0$/, ""), t.kenar ? "milyon km², en az" : "milyon km² yer"] : [bin(Math.max(1, a)), "bin km² yer"]];
    const li = (f, z, m) => `<li role="button" tabindex="0" data-hvgoc="${id}" data-hvf="${f}"><div><b>${z}</b>${m}</div><canvas width="222" height="170" aria-hidden="true"></canvas><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></li>`;
    const olay = t.tarih.map(([f, m]) => li(f - 1, J.zaman[f-1], m)).join("") + (t.sondu ? "" : li(BUGUN, "Bugün", t.bugun || `${t.kenar ? "En az " : ""}${alanYaz(a)} yerde yaşıyor.`));
    return bas(t.ad, `${t.cins || TEKIL[t.sinif]} · ${t.sondu ? "söndü" : t.karalar.length ? nerede(t.karalar) : t.yurt}`)
      + `<div class="hv-gor"><img class="hv-res" src="${res(t)}" alt="${t.ad}" width="800" height="600">${boy(t)}<div class="secim kucuk" role="radiogroup" aria-label="Görsel"><button role="radio" data-hvgor="resim" aria-checked="true">Resim</button><button role="radio" data-hvgor="boy" aria-checked="false">Boyu</button></div></div>` + K.kutular(s).replace("d-sayilar", "d-sayilar hv-sayi" + (kg || /ton$/.test(t.kisa) ? "" : " uzun"))
      + eskiNot() + `<button class="hv-dm" data-hvgoc="${t.id}">Haritada göster</button>` + kunye(t) + besin(t)
      + `<section class="d-bolum"><h4>Tarihi</h4><ul class="hv-z">${olay}</ul></section>`
      + `<p class="hv-not">${t.sinif === "gol" ? GNOT(t) : t.cins ? DNOT(t) : `Yurdu ${t.yurt}. Nerede yaşadığı bu atlasın iklimi, bitki örtüsü ve arazisinden hesaplandı; kış ve yaz, yurdunun en soğuk ve en sıcak ayının ortalaması. Yaşayış bilgilerinin çoğu yaşayan benzer hayvanlara bakılarak yapılmış tahmin, sesler tasarımdır. Kimin kimi yediği gözlem değil çıkarım: aynı yerde yaşayan ve bedeni uyan türler eşleştirildi, yırtıcıların birbirini avlaması sayılmadı. Göç dönemlerinin deniz düzeyi varsayımdır.`}</p>`; }
  const GNOT = t => `Göller${t.irmak ? " ve ırmak" : ""} bu atlasın su hesabından; geçmişteki büyüklükleri aynı hesap o dönemlerin iklimiyle koşularak bulundu ve yaklaşıktır.${t.irmak ? " Irmağın yatağı geçmişte de aynı sayıldı." : ""}${t.gocmen ? " Kuğunun gölleri: kışın donan, yılın en çok yedi ayı 0 °C'nin altında kalanlar." : ""} Kış ve yaz, en soğuk ve en sıcak ayın hava ortalaması. Yaşayış bilgilerinin çoğu yaşayan benzer hayvanlara bakılarak yapılmış tahmin, sesler tasarımdır. Kimin kimi yediği tasarım kararıdır.`;
  const DNOT = t => `Nerede yaşadığı bu atlasın deniz sıcaklığı, derinliği ve kıyılarından hesaplandı; sıcaklık ve derinlik sınırları varsayım${t.gocmen ? ", haritada yazlığı görünüyor" : ""}${t.avPay ? `. Haritaya, avlanırken derin sudan kıyıya doğru sokulduğu ${t.avPay} km de katıldı` : ""}${t.kenar ? ". Hesap haritanın kenarında bitiyor, hayvan ötesinde de yaşar" : ""}. Yaşayış bilgilerinin çoğu yaşayan benzer hayvanlara bakılarak yapılmış tahmin, sesler tasarımdır. Kimin kimi yediği tasarım kararıdır. Göç dönemlerinin deniz düzeyi varsayımdır.`;
  function dizin(){ return bas("Bütün hayvanlar", `Karada ${KARADA.length}, denizde ${DENIZDE.length}, gölde ${GOLDE.length} yaşayan; ${SON} sönen`)
      + `<label class="hv-a"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><input type="search" id="hv-ara" placeholder="Ara: ad, yer, ortam" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"></label>`
      + `<div class="hv-s" role="radiogroup" aria-label="Süzgeç">${[["", "Hepsi"], ...J.siniflar.map(([k]) => [k, SUZ[k]]), ["son", "Sönen"]].map(([k, a]) => `<button role="radio" data-hvsuz="${k}" aria-checked="${k === ""}">${a}</button>`).join("")}</div>`
      + kapak([...T].sort((a, b) => a.ad.localeCompare(b.ad, "tr"))) + `<p class="hv-not" id="hv-bos" hidden>Bu aramaya uyan hayvan yok.</p>`; }
  const sade = s => " " + kucult(s).replace(/[^\p{L}\p{N}]+/gu, " ");   // sözcük başından arar: "ada" karada'yı bulmaz
  const metin = Object.fromEntries(T.map(t => [t.id, sade([t.ad, t.yurt, t.karalar.join(" "), t.cins || TEKIL[t.sinif], t.sinif === "deniz" ? "deniz" : t.sinif === "gol" ? "göl tatlı su" : "", t.tarif].join(" "))]));
  function suz(kok){ const q = sade(kok.querySelector("#hv-ara").value).split(" ").filter(Boolean).map(x => " " + x), k = kok.querySelector('[data-hvsuz][aria-checked="true"]').dataset.hvsuz; let n = 0;
    for(const f of kok.querySelectorAll(".hv-g figure")){ const t = ID[f.dataset.hv], v = (!k || (k === "son" ? !!t.sondu : t.sinif === k)) && q.every(x => metin[t.id].includes(x)); f.hidden = !v; n += v; }
    kok.querySelector("#hv-bos").hidden = n > 0; return n; }

  /* göç: dönemin soğuk ucu ve bugün. Sınıf: 1 kara, 2 türün yeri, 3 deniz çekilince açılan kara, 4 orada türün yeri,
     5 ve 6 yeni vardığı yer (kara, açılan kara): önceki dönemlerin hiçbirinde 14 hücre (~150 km) yakınında yaşamamıştı */
  const YENI = 14;
  const PAL = [[0, 0, 0, 0], [38, 50, 58, 255], [240, 176, 84, 255], [64, 78, 86, 255], [214, 150, 66, 255], [255, 243, 184, 255], [236, 220, 150, 255]];
  async function denizGoc(id){ const [b] = await Promise.all([cek(`tur/${id}.bin`), dHazirla()]), M = anlar(b, DN), t = ID[id], w = DZ.w, h = DZ.h, hafiza = {};
    const yeniler = f => { const s = new Set(); if(!f) return s; const W1 = w + 1, I = new Int32Array(W1*(h + 1)), o = new Uint8Array(DN);
      for(let k = 0; k < f; k++) boya(M[k], i => { o[i] = 1; });
      for(let y = 0; y < h; y++) for(let x = 0, r = 0; x < w; x++){ r += o[y*w + x]; I[(y+1)*W1 + x + 1] = I[y*W1 + x + 1] + r; }
      boya(M[f], i => { const x = i % w, y = (i - x)/w, x0 = Math.max(0, x - YENI), x1 = Math.min(w, x + YENI + 1), y0 = Math.max(0, y - YENI)*W1, y1 = Math.min(h, y + YENI + 1)*W1;
        if(I[y1 + x1] - I[y0 + x1] - I[y1 + x0] + I[y0 + x0] === 0) s.add(i); }); return s; };
    const yeni = f => hafiza[f] || (hafiza[f] = yeniler(f));
    return {t, w, h, deniz: true, kesit: DZ.kesit, pal: (() => { const p = new Uint8Array(1024); PAL.forEach((c, i) => p.set(c, 4*i)); return p; })(),
      dizi: (f, kucuk) => { const v = new Uint8Array(DN); boya(dKara[f], i => { v[i] = 3; }); if(kucuk) boya(dKara[BUGUN], i => { v[i] = 1; }); else boya(dKara[BUGUN], i => { v[i] = 0; });
        boya(M[f], i => { if(!v[i]) v[i] = 2; }); for(const i of yeni(f)) if(v[i] === 2) v[i] = 5; return v; },
      yeni: f => yeni(f).size, ilk: BUGUN, ...yazilar(t, f => yeni(f).size)}; }
  async function goc(id){ const golmu = ID[id].sinif === "gol"; if(ID[id].cins && !golmu) return denizGoc(id); const [b] = await Promise.all([cek(`tur/${id}.bin`), hazirla()]), M = anlar(b), t = ID[id], hafiza = {};
    const yeniler = f => { const s = new Set(); if(!f) return s; const W1 = w + 1, I = new Int32Array(W1*(h + 1)), o = new Uint8Array(N); let var_ = false;
      for(let k = 0; k < f; k++) boya(M[k], i => { o[i] = 1; var_ = true; }); if(!var_) return s;
      for(let y = 0; y < h; y++) for(let x = 0, r = 0; x < w; x++){ r += o[y*w + x]; I[(y+1)*W1 + x + 1] = I[y*W1 + x + 1] + r; }
      boya(M[f], i => { const x = i % w, y = (i - x)/w, x0 = Math.max(0, x - YENI), x1 = Math.min(w, x + YENI + 1), y0 = Math.max(0, y - YENI)*W1, y1 = Math.min(h, y + YENI + 1)*W1;
        if(I[y1 + x1] - I[y0 + x1] - I[y1 + x0] + I[y0 + x0] === 0) s.add(i); }); return s; };
    const yeni = f => hafiza[f] || (hafiza[f] = yeniler(f));
    return {t, w, h, kesit: kes, kutu: t.kutu, pal: (() => { const p = new Uint8Array(1024); PAL.forEach((c, i) => p.set(c, 4*i)); return p; })(),
      dizi: f => { const v = new Uint8Array(N); boya(kara[f], i => { v[i] = 3; }); boya(kara[BUGUN], i => { if(v[i]) v[i] = 1; }); if(golmu) boya(M[f], i => { v[i] = 2; }); else boya(M[f], i => { if(v[i]) v[i]++; }); for(const i of yeni(f)) if(v[i]) v[i] = v[i] === 4 ? 6 : 5; return v; },
      yeni: f => yeni(f).size,
      ilk: t.sondu ? t.sondu - 2 : BUGUN, ...yazilar(t, f => yeni(f).size)}; }
  const yazilar = (t, yeniN) => ({
      zaman: f => f === BUGUN ? "bugün" : f === BUGUN - 1 ? "son buzul, 20 bin yıl önce" : kucult(J.zaman[f]) + ", en soğuk anı",
      // dönemde ne oldu: tarihteki olay, yoksa haritadan okunan değişim
      olay: f => { const o = t.tarih.filter(x => x[0] === f + 1).map(x => x[1]), a = t.alanlar[f], b = t.alanlar[f-1];
        return o.length ? o.join(" ") : t.sondu && f + 1 >= t.sondu ? "Soyu tükenmişti." : f === BUGUN && t.bugun ? t.bugun : f === BUGUN ? "Buzullar çekildi, deniz yükseldi."
          : f + 1 < t.ayrildi ? "Henüz ayrı bir tür değil, atasının yeri görünüyor." : yeniN(f) > 40 ? "Yeni yerlere yayıldı." : a < b*.87 ? "Yeri daraldı." : a > b*1.15 ? "Yeri genişledi." : "Yeri pek değişmedi."; },
      yazi: f => { const a = t.alanlar[f], ata = f + 1 < t.ayrildi ? `atası ${t.ataAd || ID[t.ata].ad} · ` : "";
        return ata + (t.irmakKm ? `${bin(t.irmakKm)} km ırmak${a ? ` ve ${bin(a)} bin km² göl` : ""}` : t.sinif === "gol" ? `${bin(a)} bin km² göl` : a >= .5 ? (t.kenar ? "en az " : "") + alanYaz(a) : t.sondu && f + 1 >= t.sondu ? "söndü" : "yeri yok") + (f === BUGUN ? "" : ` · deniz ${-J.deniz[f]} m alçak`); }});
  const gocKart = t => `<div class="hv-u"><img src="${res(t, 1)}" alt=""><div><b>${t.ad}</b><span id="goc-yazi" aria-live="polite"></span></div><button class="ikon" id="goc-kapat" aria-label="Kapat"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg></button></div><p id="goc-olay" aria-live="polite"></p>`
    + `<div class="hv-t"><button class="oyn" id="goc-oynat" aria-label="Dönemleri oynat" aria-pressed="false"><svg class="oy" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg><svg class="du" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5.5h3.6v13H7zM13.4 5.5H17v13h-3.6z"/></svg></button>`
    + `<div class="hv-c" id="goc-cubuk" role="radiogroup" aria-label="Dönem">${J.zaman.map((z, i) => `<button role="radio" data-gocf="${i}"${t.tarih.some(x => x[0] === i + 1) ? ' class="o"' : ""} aria-label="${z}">${i+1}</button>`).join("")}<button role="radio" data-gocf="${BUGUN}">Bugün</button></div></div><div class="hv-n"><span>1: ${J.zaman[0].split(" ")[0]} milyon yıl önce</span><span>${BUGUN}: son 330 bin yıl</span></div>${t.kenar ? '<p class="hv-yz">Kenarda solan yerde hesap bitiyor, hayvanın yeri değil.</p>' : ""}`
    + `<div class="hv-l">${[[2, "yaşadığı yer"], [5, "yeni vardığı yer"], [3, "açılan kara"]].map(([c, a]) => `<span><i style="background:rgb(${PAL[c].slice(0, 3).join(",")})"></i>${a}</span>`).join("")}</div>`;
  // göl türünde küçük harita ülkeyi değil türün göllerini gösterir (en az 6 derece)
  function pencere(V){ const k = V.kesit; if(!V.kutu) return [0, 0, V.w, V.h]; const [a, b, c, d] = V.kutu, X = (a + c)/2, Y = (b + d)/2, cz = Math.cos(Y*Math.PI/180), gen = Math.max((c - a)*cz, (d - b)*222/170, 6)*1.25;
    const px = V.w/(k[2] - k[0]), py = V.h/(k[3] - k[1]), g = gen/cz*px, h = gen*170/222*py; return [(X - k[0])*px - g/2, (k[3] - Y)*py - h/2, g, h]; }
  async function kucukHarita(kok, id){ const c = [...kok.querySelectorAll("li[data-hvf] canvas")]; if(!c.length) return; let V; try { V = await goc(id); } catch(_){ for(const x of c) x.hidden = true; return; }
    const [px, py, pw, ph] = pencere(V);
    for(const x of c){ if(!x.isConnected) return; const d = V.dizi(+x.parentElement.dataset.hvf, true), g = x.getContext("2d"), I = g.createImageData(x.width, x.height);
      for(let y = 0, k = 0; y < x.height; y++) for(let q = 0; q < x.width; q++, k += 4){ const Y = Math.floor(py + (y + .5)*ph/x.height), X = Math.floor(px + (q + .5)*pw/x.width), p = PAL[X < 0 || Y < 0 || X >= V.w || Y >= V.h ? 0 : d[Y*V.w + X]]; I.data[k] = p[0]*1.25; I.data[k+1] = p[1]*1.25; I.data[k+2] = p[2]*1.25; I.data[k+3] = p[3]; }
      g.putImageData(I, 0, 0); await new Promise(ok => setTimeout(ok)); } }
  return {J, ID, eskiNot, denizde, golde, denizYer: denizYaz, denizSatir, dHazirla, gorsel, hazirla, burada, yer: yerYaz, satir, dizi, enYaygin, tur, dizin, suz, goc, gocKart, kucukHarita, res};
}
window.Hayvan = {kur, iz, INSAN, bas};
})();
