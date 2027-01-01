/* İnsan (28 Aralık): bugünkü yeri, yoğunluğu ve sayfası. Veri data/insan.json, insan.png, insan_veri.png (uretim/insan/insan.py).
   - oku(n): dokunulan yerdeki yoğunluk (100 km²'de kişi) ya da boşsa nedeni; insan_veri.png R yoğunluk × 10, G neden.
   - satir: öbür katmanlardaki kartın "Yaşam" satırı. kart: İnsan katmanında balondan açılan kart. sayfa: hayvan sayfalarının levhasında açılır (app.js hvAc "insan").
   Haritada kart açılmaz; halkların sayfası (halk) lejanttaki resimden ya da karttan açılır. İnsanın kendi sayfasında silüet.
   - İlk tarım (1 Ocak): T = data/ilk_tarim.json (uretim/insan/ilk_tarim.py). Halkların yurdu, tarımın varışı ve açılan orman üç ayrı harita;
     balon ve kart insan_tarim_veri.png'den (tarimOku). Sayfalar: "ilktarim", "orman" ve merkezler ("merkez-<id>"). Son an 2.000 yıl öncesi. */
"use strict";
(function(){
function kur(J, K, T){
  const vir = s => String(s).replace(".", ","), S = J.siniflar;
  const sayi = v => v < 3 ? vir(v.toFixed(1)).replace(/,0$/, "") : String(Math.round(v));
  const buyut = s => s.charAt(0).toLocaleUpperCase("tr-TR") + s.slice(1);
  const eski = () => K.iz() !== J.iz;
  const eskiNot = () => eski() ? `<p class="hv-not hv-eski">İnsanın yeri eski: atlasın iklimi, bitki örtüsü ya da arazisi değişti, yeri henüz yeniden hesaplanmadı.</p>` : "";
  // {v: 100 km²'de kişi} ya da {neden}; görsel yüklenene kadar undefined, denizde null
  function oku(n){ const p = K.piksel("insan_veri", J.kesit, n); return p === undefined ? undefined : !p || !(p[0] || p[1]) ? null : p[0] ? {v: p[0]/10} : {neden: J.neden[p[1]]}; }
  const sinif = v => S[v < 3 ? 2 : v < 7 ? 3 : v < 15 ? 4 : 5];
  const renk = o => `rgb(${(o.neden ? S[1] : sinif(o.v)).renk.join(",")})`;
  function ozet(n){ const o = oku(n); if(o === null) return null; if(!o) return {renk: "#888", bas: "İnsan", alt: "yükleniyor"};
    return o.neden ? {renk: renk(o), bas: "İnsan yaşamıyor", alt: o.neden} : {renk: renk(o), bas: `${sayi(o.v)} kişi`, alt: "100 km²'de, tarımdan önce"}; }
  const dugme = `<button class="hv-dm ince" data-hv="insan">İnsan sayfası</button>`;
  function satir(n){ const o = oku(n); return o ? K.kalem("İnsan", o.neden ? "yaşamıyor" : `100 km²'de ${sayi(o.v)} kişi`, (o.neden ? `<p>${buyut(o.neden)}.</p>` : "<p>Tarımdan önce.</p>") + eskiNot() + dugme, renk(o)) : ""; }
  // boy: kadın 155, erkek 170 cm (sayfada yazan aralıkların ortası); çerçeve hayvan sayfasındakiyle aynı ölçü
  function boy(){ const V = 198, G = V/.75, y = V*.95, c = [100].map(h => `<path class="cz" d="M0 ${y - h}H${G}"/><text x="${G*.985}" y="${y - h - 2}" text-anchor="end" font-size="8">${h/100} m</text>`).join("");
    const k = (x, h, ad) => `<path class="in" transform="translate(${x} ${(y - h).toFixed(1)}) scale(${(h/170).toFixed(4)})" d="${window.Hayvan.INSAN}"/><text x="${x + 30*h/170}" y="${(y - h - 3).toFixed(1)}" text-anchor="middle" font-size="8">${ad} ${h} cm</text>`;
    return `<svg class="hv-boy" viewBox="0 0 ${G.toFixed(1)} ${V}" role="img" aria-label="Kadın 155, erkek 170 cm"><path class="yr" d="M0 ${y}H${G}"/>${k(48, 155, "Kadın")}${k(132, 170, "Erkek")}${c}</svg>`; }
  const ac = (ad, ic) => `<details class="d-bolum hv-gr"><summary>${ad}</summary>${ic}</details>`, dl = l => `<dl>${l.filter(Boolean).map(([a, b, g]) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${b}</dd></div>`).join("")}</dl>`;
  const kutu = l => K.kutular(l).replace("d-sayilar", "d-sayilar hv-sayi");
  // tek satır: solda ad, sağda değer; sayfası varsa dokunulur
  const satr = (a, b, hv) => `<${hv ? `button data-hv="${hv}"` : "div"} class="in-r"><span>${a}</span><b>${b}</b></${hv ? "button" : "div"}>`;
  const sayfa = () => window.Hayvan.bas("İnsan", "Tarımdan önce, tek tür") + boy()
    + kutu([[vir((J.kisi_bin/1000).toFixed(2)), "milyon kişi"], [vir((J.alan_bin_km2/1000).toFixed(1)), "milyon km² yer"], ["%" + Math.round(100*J.kara_payi), "karanın"]])
    + eskiNot() + `<button class="hv-dm" data-insanharita="kisi">Haritada göster</button>`
    + (HL.length ? `<section class="d-bolum"><h4 class="hv-b">Halkları<span>${HL.length}</span></h4>${halklar(HL)}</section>` : "")
    + ac("Yaşamı", `<div class="hv-ky">${dl(J.kunye)}</div>`) + ac("Görünüşü", `<p>${J.gorunus} Ortalama 62 kg, beyni 1.400 cm³.</p>`)
    + ac("Geçmişi", `<ul class="in-g">${J.gecmis.map(([z, b, m]) => `<li><b>${z}</b>${m}${b ? `<span>Beyni ${b} cm³</span>` : ""}</li>`).join("")}</ul>`)
    + ac("Nasıl hesaplandı", `<p>Nerede yaşadığı bu atlasın iklimi, suyu, bitkisi ve av hayvanlarından hesaplandı. Yoğunluk, Dünya'da kaydedilmiş avcı toplayıcı topluluklara göre ayarlandı; nüfus 4 milyona kadar çıkabilir. Bu sayılar tarımdan öncesi; balık ve deniz ürünü sayılmadı, bu yüzden kıyılar olduğundan seyrek görünür. Boy, görünüş, alet, topluluk, konuşma ve beynin büyümesi varsayımdır.</p>`);
  // on iki halk (uretim/insan/halk.py): küçük resimler lejantta ve insan sayfasında, her birinin kendi sayfası ("halk-<no>"); numara ekranda yok (sahibi, 1 Ocak)
  const HL = J.halklar || [], GK = J.goz;
  const halkOge = h => `<figure data-hv="halk-${h.n}" role="button" tabindex="0"><img src="data/halk/${h.n}-k.webp" alt="" width="240" height="180" loading="lazy" decoding="async"><figcaption>${h.ad}</figcaption></figure>`;
  const halklar = l => `<div class="hv-g${l.length < 3 || l.length === 4 ? " iki" : ""}">${l.map(halkOge).join("")}</div>`;
  function halk(n){ const h = HL.find(x => x.n === n), eksi = v => `${v}°`.replace("-", "−");
    return window.Hayvan.bas(h.ad, h.yurt) + `<img class="hv-res hl" src="data/halk/${h.n}.webp" alt="${h.ad} halkından bir kadın ve bir erkek" width="864" height="1152">`
      + kutu([[String(h.bin), "bin kişi, tarımdan önce"], ...(h.sonra ? [h.sonra >= 1000 ? [vir((h.sonra/1000).toFixed(1)), "milyon, 2.000 yıl önce"] : [String(h.sonra), "bin, 2.000 yıl önce"]] : [])])
      + eskiNot() + `<button class="hv-dm" data-insanharita="${h.n}">Haritada göster</button>`
      + `<section class="d-bolum hv-ky"><h4>Görünüşü</h4>${dl([["Ten", `<i class="hl-t" style="background:${h.renk}"></i>${h.ten}`], ["Saç", h.sac], ["Yüz", h.yuz], ["Beden", h.beden], ["Erkek", `${h.erkek[0]} cm, ${h.erkek[1]} kg`], ["Kadın", `${h.kadin[0]} cm, ${h.kadin[1]} kg`], ["Vücut kılı", h.kil], ["Sakal", h.sakal]])}<h4 class="in-g4">Göz rengi</h4><div class="hl-s">${h.goz.map((v, i) => v ? `<i style="width:${v}%;background:${GK[i][1]}"></i>` : "").join("")}</div><p class="hl-a">${h.goz.map((v, i) => v ? `<span><i style="background:${GK[i][1]}"></i>${GK[i][0]} %${v}</span>` : "").join("")}</p></section>`
      + `<section class="d-bolum"><h4>Yurdu</h4>${satr("En soğuk ay", eksi(h.kis))}${satr("En sıcak ay", eksi(h.yaz))}${T && h.orman != null ? satr("Tarım", h.varis ? `${bin(h.varis)} yıl önce, ${kucuk(mz(h.merkez).ad)}` : "2.000 yıl önce yok", "ilktarim") + satr("Açılan orman", `%${vir(h.orman)}`, "orman") : ""}</section>`
      + `<section class="d-bolum"><h4 class="hv-b">Komşuları</h4>${h.komsu.length ? halklar(HL.filter(x => h.komsu.includes(x.n))) : `<p class="hv-yz">${h.ayri}, komşusu yok.</p>`}</section>`
      + ac("Nasıl hesaplandı", `<p>Bütün halklar tek tür. Aralarında sınır yok, görünüş komşudan komşuya yavaş değişir; yazılanlar ortalamadır. Nüfus, herkes dağı ve denizi dolaşarak en yakın halk merkezine sayılıp bulundu; nehir balığı da katıldığı için halkların toplamı 2 milyon, İnsan sayfasındaki 1,65 milyon balıksız. Tarımın tarihi, yurdun tarıma elverişli yerinin yarısına vardığı zamandır. Halkların 60 bin yıldır ayrıldığı varsayıldı. Tenin sırası güneş ışığından, bedenin yönü sıcaklıktan; saç, yüz, göz ve sayılar tasarım. Karşılaştırmak için hepsi aynı sade örtüyle çizildi, gerçek giysileri değil.</p>`); }
  /* --- ilk tarım --- */
  const kucuk = s => s.toLocaleLowerCase("tr-TR"), bin = v => String(v).replace(/\B(?=(\d{3})+$)/g, "."), kisi = b => b >= 1000 ? `${vir((b/1000).toFixed(1))} milyon` : `${Math.round(b)} bin`, mz = id => T.merkezler.find(m => m.id === id);
  const eskiT = () => T && K.iz() !== T.iz ? `<p class="hv-not hv-eski">Bu harita eski: atlasın iklimi, bitki örtüsü ya da arazisi değişti, henüz yeniden hesaplanmadı.</p>` : "";
  // {halk, yil, merkez, suru, orman (% ya da null)}; görsel yüklenene kadar undefined, denizde null
  function tarimOku(n){ const p = T ? K.piksel("insan_tarim_veri", T.kesit, n) : null; if(!p) return p; if(!p[1]) return null;
    return {halk: HL[(p[1] >> 4) - 1], yil: p[0] ? Math.round(p[0]/2)*100 : 0, merkez: p[0] ? T.merkezler[(p[1] & 7) - 1] : null, suru: !!(p[1] & 8), orman: p[2] & 31 ? (p[2] & 31) - 1 : null, kaynak: p[2] >> 5 ? T.merkezler[(p[2] >> 5) - 1] : null}; }
  const or = v => v < 1 ? "%1'den azı" : `%${v}'${ek(v)}`;
  function ek(v){ return v === 10 ? "u" : ["", "i", "si", "ü", "ü", "i", "sı", "si", "i", "u"][v % 10]; }
  function ozetT(mod, n, renkli){ const o = tarimOku(n); oku(n); if(o === null) return null; if(!o) return {renk: "#888", bas: {halk: "Halklar", tarim: "İlk tarım", orman: "Orman kaybı"}[mod], alt: "yükleniyor"};
    const renk = renkli || "#888";
    return mod === "halk" ? {renk, bas: o.halk.ad, alt: o.halk.yurt}
      : mod === "tarim" ? o.kaynak ? {renk, bas: o.kaynak.ad, alt: `ilk tarım yeri, ${bin(o.kaynak.yil)} yıl önce`} : o.yil ? {renk, bas: `${bin(o.yil)} yıl önce`, alt: o.suru ? "sürüyle başladı" : `tarım başladı, ${kucuk(o.merkez.ad)}`} : {renk, bas: "Avcı toplayıcı", alt: "2.000 yıl önce tarım yok"}
      : o.orman === null ? {renk, bas: "Orman değil", alt: "doğal örtüsü açık"} : {renk, bas: o.orman ? `Ormanın ${or(o.orman)} açıldı` : "Orman duruyor", alt: "2.000 yıl önce"}; }
  // İnsan haritasında balondan açılan kart: o yerin halkı ve üç satır; iklim ve arazi kartı alttaki düğmede. Kara değilse "" (olağan kart açılır); iki veri görselini balon çağırır
  function kart(n){ const o = tarimOku(n), y = oku(n); if(o === null || y === null) return ""; if(!o || !y) return `<header class="d-bas"><h3>İnsan</h3><p>yükleniyor</p></header>`; const h = o.halk;
    return `<header class="d-bas in-k" data-hv="halk-${h.n}" role="button" tabindex="0"><img src="data/halk/${h.n}-k.webp" alt="" width="240" height="180" decoding="async"><div><h3>${h.ad}</h3><p>${h.yurt}</p></div></header>`
      + `<section class="d-bolum">${satr("Nüfus<small>tarımdan önce, 100 km²'de</small>", y.neden ? "yaşamıyor" : `${sayi(y.v)} kişi`, "insan")}`
      + (o.kaynak ? satr("İlk tarım yeri", `${o.kaynak.ad}, ${bin(o.kaynak.yil)} yıl önce`, "merkez-" + o.kaynak.id)
        : satr(`Tarım<small>${o.yil ? o.suru ? "sürüyle başladı" : `${kucuk(o.merkez.ad)} ekinleriyle başladı` : "2.000 yıl önce"}</small>`, o.yil ? `${bin(o.yil)} yıl önce` : "yok", "ilktarim"))
      + satr("Orman<small>2.000 yıl önce</small>", o.orman === null ? "orman değil" : o.orman ? `${or(o.orman)} açılmış` : "duruyor", "orman") + `</section>${eskiT()}<button class="hv-dm ince" data-insantam>İklim ve arazi</button>`; }
  const mzSira = () => T.merkezler.slice().sort((a, b) => b.yil - a.yil);
  const cubuk = (l, r) => `<div class="in-c">${l.map(([a, v, t, b]) => `<span>${a}</span><b>${t}</b><i><u style="width:${v}%;background:${r}"></u></i><small>${b}</small>`).join("")}</div>`;
  const tarimSayfa = () => window.Hayvan.bas("İlk tarım", "Beş ayrı yerde başladı") + eskiT() + `<button class="hv-dm" data-insanharita="tarim">Haritada göster</button>`
    + `<section class="d-bolum"><h4>İlk yerler</h4>${mzSira().map(m => satr(m.ad, `${bin(m.yil)} yıl önce`, "merkez-" + m.id)).join("")}</section>`
    + `<section class="d-bolum"><h4>Yayılması</h4>${cubuk(T.yayilma.filter(([y]) => y % 2000 === 0).map(([y, p, n]) => [`${bin(y)} yıl önce`, p, `%${p}`, `${vir(n.toFixed(1))} milyon kişi`]), "#dbad3f")}<p class="hv-not">Çubuk, tarla ya da sürüyle geçinilen karanın payı; altında dünya nüfusu.</p></section>`
    + ac("Nasıl hesaplandı", `<p>Bu atlasın ikliminden, yabani ekin ve hayvanların yerinden hesaplandı. Başlangıç tarihleri Dünya'dakilere benzetildi. Yayılma hızı ve nüfus yoğunluğu varsayım. 3.000 metreden yüksek sıradağlar aşılmaz sayıldı. 2.000 yıl öncesinde durur; sonrası henüz hesaplanmadı.</p>`);
  const ormanSayfa = () => window.Hayvan.bas("Orman kaybı", "2.000 yıl önce") + kutu([["%" + vir(T.orman_ozet.pay), "ormanın açılanı"], [String(T.orman_ozet.acilan), "bin km² açıldı"]]) + eskiT() + `<button class="hv-dm" data-insanharita="orman">Haritada göster</button>`
    + `<section class="d-bolum"><h4>Orman türüne göre</h4>${cubuk(T.orman_ozet.turler.map(([a, k, p]) => [a, p*10, `%${vir(p)}`, `${vir((k/1000).toFixed(1))} milyon km² orman`]), "#8fb36a")}<p class="hv-not">Çubuğun tamamı %10.</p></section>`
    + ac("Nasıl hesaplandı", `<p>Tarla ve otlak için açılan orman; kişi başına 3,2 hektar varsayıldı. Bölgenin nüfusu ve tarımın oraya vardığı tarih bu atlastan.</p>`);
  function merkezSayfa(id){ const m = mz(id), h = HL.find(x => x.n === m.halk);
    return window.Hayvan.bas(m.ad, "İlk tarım yeri") + kutu([[bin(m.yil), "yıl önce"], [String(m.alan), "bin km²"], [String(m.kisi), "bin kişi"]])
      + eskiT() + `<button class="hv-dm" data-insanharita="merkez-${id}">Haritada göster</button>`
      + `<section class="d-bolum">${satr("Ekinler", m.ekin)}${satr("Halk", h.ad, "halk-" + h.n)}${m.yer > 1 ? satr("Yeri", `${m.yer} ayrı yer`) : ""}</section>`
      + `<section class="d-bolum"><h4>2.000 yıl önce</h4>${satr("Yayıldığı yer", `${vir((m.alan2/1000).toFixed(1))} milyon km²`)}${satr("Orada yaşayan", kisi(m.kisi2))}</section>`
      + ac("Nasıl hesaplandı", `<p>Büyüklük, yabani ekinlerin bir arada bulunduğu ve tarlaya elverişli yerin tamamı; tarla alanı değil. Yayıldığı yer, tarımın ilk bu merkezden ulaştığı yer.</p>`); }
  return {T, ozetT, kart, eskiT, tarimSayfa, ormanSayfa, merkezSayfa, HL, halk, halklar, J, oku, ozet, satir, sayfa, eskiNot};
}
window.Insan = {kur};
})();
