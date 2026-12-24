/* Dünyam'ın kendi hayvanları (24 Aralık; sahibi örnek ekranlarla onayladı: "Onaylıyorum, atlasa eklemeye başla").
   Veri: uretim/hayvan/tur.py. Burada yalnız veri okuma ve yazı; harita çizimi, levha ve geri tuşu app.js'te.
   - burada(n): noktada yaşayan türler. Yerler ardışık uzunluk olarak gelir (tur_bugun.bin), açılmadan ikili aramayla okunur.
   - yer / tur / dizin: noktanın listesi, bir hayvanın sayfası, bütün hayvanlar. Kısayollar data-hv özniteliğiyle.
   - goc(id): bir türün 12 dönemi ve bugünü; dönemin haritası 7 sınıflı 8 bitlik dizi.
   - kucukHarita: "Tarihi" satırlarındaki küçük haritalar; satıra dokununca göç haritası o dönemde açılır. */
"use strict";
(function(){
const SAYFA = 13, BUGUN = 12;
const vir = s => String(s).replace(".", ","), bin = v => Math.round(v).toLocaleString("tr-TR");
const TEKIL = {otobur: "İri otobur", yirtici: "Büyük yırtıcı", kucuk: "Küçük memeli", primat: "Primat", kus: "Kuş", surungen: "Sürüngen"};
const SUZ = {otobur: "İri otobur", yirtici: "Yırtıcı", kucuk: "Küçük", primat: "Primat", kus: "Kuş", surungen: "Sürüngen"};
const kucult = s => s.toLocaleLowerCase("tr-TR");
const alanYaz = a => a >= 950 ? vir((a/1000).toFixed(1)).replace(/,0$/, "") + " milyon km²" : bin(Math.max(1, a)) + " bin km²";

// bir maske: ardışık uzunlukların birikimli sonları; çift sıradakiler boş, tek sıradakiler dolu
function uclar(b, p, n){ const s = []; let i = 0;
  while(i < n){ let v = 0, k = 0, x; do { x = b[p++]; v += (x & 127)*2**k; k += 7; } while(x > 127); i += v; s.push(i); }
  return [Uint32Array.from(s), p]; }
function dolu(u, i){ let a = 0, b = u.length - 1; while(a < b){ const m = (a + b) >> 1; if(u[m] > i) b = m; else a = m + 1; } return (a & 1) === 1; }
function boya(u, f){ for(let k = 1; k < u.length; k += 2) for(let i = u[k-1]; i < u[k]; i++) f(i); }

function kur(J, K){
  const w = J.w, h = J.h, N = w*h, kes = J.kesit, T = J.turler, ID = Object.fromEntries(T.map(t => [t.id, t]));
  const YAS = T.filter(t => !t.sondu), SON = T.length - YAS.length;
  const cek = ad => fetch("data/" + ad).then(r => { if(!r.ok) throw Error(ad); return r.arrayBuffer(); }).then(b => new Uint8Array(b));
  const say13 = b => { const l = []; let p = 0, u; for(let k = 0; k < SAYFA; k++){ [u, p] = uclar(b, p, N); l.push(u); } return l; };
  let yer = null, kara = null, isi = null;
  // bugünkü yerler ve dönemlerin karası: ilk gerektiğinde bir kez
  const hazirla = () => isi || (isi = Promise.all([cek("tur_bugun.bin"), cek("tur_kara.bin")]).then(([b, k]) => { let p = 0; const l = [];
      for(const t of YAS){ let u; [u, p] = uclar(b, p, N); l.push([t, u]); } kara = say13(k); yer = l; }).catch(e => { isi = null; throw e; }));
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

  const res = (t, k) => `data/tur/${t.id}${k ? "-k" : ""}.webp`;
  const oge = t => `<figure data-hv="${t.id}" role="button" tabindex="0"><img src="${res(t, 1)}" alt="" width="240" height="180" loading="lazy" decoding="async"><figcaption>${t.ad}<small>${t.sondu ? "söndü" : t.kisa}</small></figcaption></figure>`;
  const kapak = l => `<div class="hv-g${l.length === 4 ? " iki" : ""}">${l.map(oge).join("")}</div>`;
  const gruplar = l => J.siniflar.map(([k, ad]) => { const g = l.filter(t => t.sinif === k); return g.length ? `<section class="d-bolum"><h4 class="hv-b">${ad}<span>${g.length}</span></h4>${kapak(g)}</section>` : ""; }).join("");
  const SAYAR = `Sayı yalnız bu dünya için tasarlanan ${YAS.length} türü sayar. Daha küçük ve sıradan hayvanlar ayrıca vardır, burada yazmaz.`;
  const HEPSI = `<button class="hv-dm ince" data-hv="*">Bütün hayvanlar</button>`;
  // balonun resimleri: önce birer otobur ve yırtıcı, sonra en ağırlar
  const dizi = l => { const o = l.find(t => t.sinif === "otobur"), y = l.find(t => t.sinif === "yirtici"), s = [o, y].filter(Boolean);
    for(const t of l) if(s.length < 3 && !s.includes(t)) s.push(t); return s.sort((a, b) => b.kg - a.kg).map(t => `<img src="${res(t, 1)}" alt="">`).join(""); };
  function yerYaz(n){ const l = burada(n);
    if(!l) return `<div class="hv-yer"><p class="d-cumle">Hayvanlar yükleniyor.</p></div>`;
    return `<div class="hv-yer"><p class="d-cumle">${l.length ? `Burada ${l.length} tür yaşıyor.` : "Tasarlanan türlerden hiçbiri burada yaşamıyor."}</p>${gruplar(l)}<p class="hv-not">${SAYAR}</p>${HEPSI}</div>`; }
  const satir = n => { const l = burada(n); return !l ? "" : l.length ? K.kalem("Hayvanlar", `${l.length} tür`, kapak(l) + HEPSI) : K.kalem("Hayvanlar", "tasarlanan tür yok", HEPSI); };
  const enYaygin = c => (J.topluluk[c] || []).map(id => ID[id].ad);

  const geri = `<button class="hv-geri" data-hvgeri aria-label="Geri"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>`;
  const bas = (ad, alt) => `<header class="d-bas hv-bas">${geri}<div><h3>${ad}</h3><p>${alt}</p></div></header>`;
  const nerede = l => l.length > 2 ? l.slice(0, -1).join(", ") + " ve " + l[l.length-1] : l.join(" ve ");
  function tur(id){ const t = ID[id], b = t.beden.split(", "), kg = / kg$/.test(t.kisa);
    const ilk = kg ? [vir(+t.kg.toFixed(t.kg < 10 ? 1 : 0)).replace(/,0$/, ""), b[0].replace(/ kg$/, "") === vir(t.kg) ? "kg" : "kg, " + b[0].replace(/ kg$/, "")] : [t.kisa.replace(/^(\S+ \S+) (\S+) /, "$1 $2 "), b[0] === t.kisa ? "boyu" : b[0]];
    const a = t.alanlar[BUGUN], s = t.sondu ? [ilk, ["Söndü", J.zaman[t.sondu-1]]]
      : [ilk, [`${t.kis_yaz[0]}°`.replace("-", "−"), "yurdunun kışı"], [`${t.kis_yaz[1]}°`.replace("-", "−"), "yurdunun yazı"], a >= 950 ? [vir((a/1000).toFixed(1)).replace(/,0$/, ""), "milyon km² yer"] : [bin(Math.max(1, a)), "bin km² yer"]];
    const li = (f, z, m) => `<li role="button" tabindex="0" data-hvgoc="${id}" data-hvf="${f}"><div><b>${z}</b>${m}</div><canvas width="222" height="170" aria-hidden="true"></canvas><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></li>`;
    const olay = t.tarih.map(([f, m]) => li(f - 1, J.zaman[f-1], m)).join("") + (t.sondu ? "" : li(BUGUN, "Bugün", `${alanYaz(a)} yerde yaşıyor.`));
    return bas(t.ad, `${TEKIL[t.sinif]} · ${t.sondu ? "söndü" : t.karalar.length ? nerede(t.karalar) : t.yurt}`)
      + `<img class="hv-res" src="${res(t)}" alt="${t.ad}" width="800" height="600">` + K.kutular(s).replace("d-sayilar", "d-sayilar hv-sayi" + (kg || /ton$/.test(t.kisa) ? "" : " uzun"))
      + `<button class="hv-dm" data-hvgoc="${t.id}">Haritada göster</button><p class="d-cumle">${t.tarif}</p>`
      + `<section class="d-bolum"><h4>Tarihi</h4><ul class="hv-z">${olay}</ul></section>`
      + `<p class="hv-not">Yurdu ${t.yurt}. Nerede yaşadığı bu atlasın iklimi, bitki örtüsü ve arazisinden hesaplandı; kış ve yaz, yurdunun en soğuk ve en sıcak ayının ortalaması. Göç dönemlerinin deniz düzeyi varsayımdır.</p>`; }
  function dizin(){ return bas("Bütün hayvanlar", `${YAS.length} yaşayan, ${SON} sönen`)
      + `<label class="hv-a"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg><input type="search" id="hv-ara" placeholder="Ara: ad, yer, ortam" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"></label>`
      + `<div class="hv-s" role="radiogroup" aria-label="Süzgeç">${[["", "Hepsi"], ...J.siniflar.map(([k]) => [k, SUZ[k]]), ["son", "Sönen"]].map(([k, a]) => `<button role="radio" data-hvsuz="${k}" aria-checked="${k === ""}">${a}</button>`).join("")}</div>`
      + kapak([...T].sort((a, b) => a.ad.localeCompare(b.ad, "tr"))) + `<p class="hv-not" id="hv-bos" hidden>Bu aramaya uyan hayvan yok.</p>`; }
  const sade = s => " " + kucult(s).replace(/[^\p{L}\p{N}]+/gu, " ");   // sözcük başından arar: "ada" karada'yı bulmaz
  const metin = Object.fromEntries(T.map(t => [t.id, sade([t.ad, t.yurt, t.karalar.join(" "), TEKIL[t.sinif], t.tarif].join(" "))]));
  function suz(kok){ const q = sade(kok.querySelector("#hv-ara").value).split(" ").filter(Boolean).map(x => " " + x), k = kok.querySelector('[data-hvsuz][aria-checked="true"]').dataset.hvsuz; let n = 0;
    for(const f of kok.querySelectorAll(".hv-g figure")){ const t = ID[f.dataset.hv], v = (!k || (k === "son" ? !!t.sondu : t.sinif === k)) && q.every(x => metin[t.id].includes(x)); f.hidden = !v; n += v; }
    kok.querySelector("#hv-bos").hidden = n > 0; return n; }

  /* göç: dönemin soğuk ucu ve bugün. Sınıf: 1 kara, 2 türün yeri, 3 deniz çekilince açılan kara, 4 orada türün yeri,
     5 ve 6 yeni vardığı yer (kara, açılan kara): önceki dönemlerin hiçbirinde 14 hücre (~150 km) yakınında yaşamamıştı */
  const YENI = 14;
  const PAL = [[0, 0, 0, 0], [38, 50, 58, 255], [240, 176, 84, 255], [64, 78, 86, 255], [214, 150, 66, 255], [255, 243, 184, 255], [236, 220, 150, 255]];
  async function goc(id){ const [b] = await Promise.all([cek(`tur/${id}.bin`), hazirla()]), M = say13(b), t = ID[id], hafiza = {};
    const yeniler = f => { const s = new Set(); if(!f) return s; const W1 = w + 1, I = new Int32Array(W1*(h + 1)), o = new Uint8Array(N); let var_ = false;
      for(let k = 0; k < f; k++) boya(M[k], i => { o[i] = 1; var_ = true; }); if(!var_) return s;
      for(let y = 0; y < h; y++) for(let x = 0, r = 0; x < w; x++){ r += o[y*w + x]; I[(y+1)*W1 + x + 1] = I[y*W1 + x + 1] + r; }
      boya(M[f], i => { const x = i % w, y = (i - x)/w, x0 = Math.max(0, x - YENI), x1 = Math.min(w, x + YENI + 1), y0 = Math.max(0, y - YENI)*W1, y1 = Math.min(h, y + YENI + 1)*W1;
        if(I[y1 + x1] - I[y0 + x1] - I[y1 + x0] + I[y0 + x0] === 0) s.add(i); }); return s; };
    const yeni = f => hafiza[f] || (hafiza[f] = yeniler(f));
    return {t, w, h, kesit: kes, pal: (() => { const p = new Uint8Array(1024); PAL.forEach((c, i) => p.set(c, 4*i)); return p; })(),
      dizi: f => { const v = new Uint8Array(N); boya(kara[f], i => { v[i] = 3; }); boya(kara[BUGUN], i => { if(v[i]) v[i] = 1; }); boya(M[f], i => { if(v[i]) v[i]++; }); for(const i of yeni(f)) if(v[i]) v[i] = v[i] === 4 ? 6 : 5; return v; },
      yeni: f => yeni(f).size,
      ilk: t.sondu ? t.sondu - 2 : BUGUN,
      zaman: f => f === BUGUN ? "bugün" : f === 11 ? "son buzul, 20 bin yıl önce" : kucult(J.zaman[f]) + ", en soğuk anı",
      // dönemde ne oldu: tarihteki olay, yoksa haritadan okunan değişim
      olay: f => { const o = t.tarih.filter(x => x[0] === f + 1).map(x => x[1]), a = t.alanlar[f], b = t.alanlar[f-1];
        return o.length ? o.join(" ") : t.sondu && f + 1 >= t.sondu ? "Soyu tükenmişti." : f === BUGUN ? "Buzullar çekildi, deniz yükseldi."
          : t.ata && f + 1 < t.ayrildi ? "Henüz ayrı bir tür değil, atasının yeri görünüyor." : yeni(f).size > 40 ? "Yeni yerlere yayıldı." : a < b*.87 ? "Yeri daraldı." : a > b*1.15 ? "Yeri genişledi." : "Yeri pek değişmedi."; },
      yazi: f => { const a = t.alanlar[f], ata = t.ata && f + 1 < t.ayrildi ? `atası ${ID[t.ata].ad} · ` : "";
        return ata + (a >= .5 ? alanYaz(a) : t.sondu && f + 1 >= t.sondu ? "söndü" : "yeri yok") + (f === BUGUN ? "" : ` · deniz ${-J.deniz[f]} m alçak`); }}; }
  const gocKart = t => `<div class="hv-u"><img src="${res(t, 1)}" alt=""><div><b>${t.ad}</b><span id="goc-yazi" aria-live="polite"></span></div><button class="ikon" id="goc-kapat" aria-label="Kapat"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg></button></div><p id="goc-olay" aria-live="polite"></p>`
    + `<div class="hv-t"><button class="oyn" id="goc-oynat" aria-label="Dönemleri oynat" aria-pressed="false"><svg class="oy" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg><svg class="du" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5.5h3.6v13H7zM13.4 5.5H17v13h-3.6z"/></svg></button>`
    + `<div class="hv-c" id="goc-cubuk" role="radiogroup" aria-label="Dönem">${J.zaman.map((z, i) => `<button role="radio" data-gocf="${i}"${t.tarih.some(x => x[0] === i + 1) ? ' class="o"' : ""} aria-label="${z}">${i+1}</button>`).join("")}<button role="radio" data-gocf="12">Bugün</button></div></div><div class="hv-n"><span>4 milyon yıl önce</span><span>bugün</span></div>`
    + `<div class="hv-l">${[[2, "yaşadığı yer"], [5, "yeni vardığı yer"], [3, "açılan kara"]].map(([c, a]) => `<span><i style="background:rgb(${PAL[c].slice(0, 3).join(",")})"></i>${a}</span>`).join("")}</div>`;
  async function kucukHarita(kok, id){ const c = [...kok.querySelectorAll("li[data-hvf] canvas")]; if(!c.length) return; let V; try { V = await goc(id); } catch(_){ for(const x of c) x.hidden = true; return; }
    for(const x of c){ if(!x.isConnected) return; const d = V.dizi(+x.parentElement.dataset.hvf), g = x.getContext("2d"), I = g.createImageData(x.width, x.height);
      for(let y = 0, k = 0; y < x.height; y++) for(let q = 0; q < x.width; q++, k += 4){ const p = PAL[d[Math.floor((y + .5)*h/x.height)*w + Math.floor((q + .5)*w/x.width)]]; I.data[k] = p[0]*1.25; I.data[k+1] = p[1]*1.25; I.data[k+2] = p[2]*1.25; I.data[k+3] = p[3]; }
      g.putImageData(I, 0, 0); await new Promise(ok => setTimeout(ok)); } }
  return {J, ID, hazirla, burada, yer: yerYaz, satir, dizi, enYaygin, tur, dizin, suz, goc, gocKart, kucukHarita, res};
}
window.Hayvan = {kur};
})();
