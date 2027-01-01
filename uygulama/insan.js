/* İnsan (28 Aralık): bugünkü yeri, yoğunluğu ve sayfası. Veri data/insan.json, insan.png, insan_veri.png (uretim/insan/insan.py).
   - oku(n): dokunulan yerdeki yoğunluk (100 km²'de kişi) ya da boşsa nedeni; insan_veri.png R yoğunluk × 10, G neden.
   - satir / yer: her katmandaki kartın "Yaşam" satırı, İnsan katmanındaki kartın başı. sayfa: hayvan sayfalarının levhasında açılır (app.js hvAc "insan").
   Haritada kart açılmaz; on iki halkın numarasına dokununca sayfası açılır (halk, app.js halkCiz). İnsanın kendi sayfasında silüet.
   - İlk tarım (1 Ocak): T = data/ilk_tarim.json (uretim/insan/ilk_tarim.py). Halkların yurdu, tarımın varışı ve açılan orman üç ayrı harita;
     balon ve kart insan_tarim_veri.png'den (tarimOku). Sayfalar: "ilktarim" ve merkezler ("merkez-<id>"). Son an 2.000 yıl öncesi. */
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
  const sinif = v => { const e = [0, 1, 3, 7, 15]; let k = 0; while(k < 4 && v >= e[k+1]) k++; return S[k + 2]; };
  const renk = o => `rgb(${(o.neden ? S[1] : sinif(o.v)).renk.join(",")})`;
  function ozet(n){ const o = oku(n); if(o === null) return null; if(!o) return {renk: "#888", bas: "İnsan", alt: "yükleniyor"};
    return o.neden ? {renk: renk(o), bas: "İnsan yaşamıyor", alt: o.neden} : {renk: renk(o), bas: `${sayi(o.v)} kişi`, alt: "100 km²'de, tarımdan önce"}; }
  const dugme = `<button class="hv-dm ince" data-hv="insan">İnsan sayfası</button>`;
  function satir(n){ const o = oku(n); return o ? K.kalem("İnsan", o.neden ? "yaşamıyor" : `100 km²'de ${sayi(o.v)} kişi`, (o.neden ? `<p>${buyut(o.neden)}.</p>` : "<p>Tarımdan önce.</p>") + eskiNot() + dugme, renk(o)) : ""; }
  function yer(n){ const o = oku(n); return o ? `<section class="hv-yer"><h4 class="hv-b">İnsan</h4><p class="hv-yz">${o.neden ? `Burada yaşamıyor. ${buyut(o.neden)}.` : `100 km²'de tarımdan önce yaklaşık <b>${sayi(o.v)} kişi</b> yaşıyordu.`}</p>${eskiNot()}${dugme}</section>` : ""; }
  // boy: kadın 155, erkek 170 cm (sayfada yazan aralıkların ortası); çerçeve hayvan sayfasındakiyle aynı ölçü
  function boy(){ const V = 198, G = V/.75, y = V*.95, c = [100].map(h => `<path class="cz" d="M0 ${y - h}H${G}"/><text x="${G*.985}" y="${y - h - 2}" text-anchor="end" font-size="8">${h/100} m</text>`).join("");
    const k = (x, h, ad) => `<path class="in" transform="translate(${x} ${(y - h).toFixed(1)}) scale(${(h/170).toFixed(4)})" d="${window.Hayvan.INSAN}"/><text x="${x + 30*h/170}" y="${(y - h - 3).toFixed(1)}" text-anchor="middle" font-size="8">${ad} ${h} cm</text>`;
    return `<svg class="hv-boy" viewBox="0 0 ${G.toFixed(1)} ${V}" role="img" aria-label="Kadın 155, erkek 170 cm"><path class="yr" d="M0 ${y}H${G}"/>${k(48, 155, "Kadın")}${k(132, 170, "Erkek")}${c}</svg>`; }
  const sayfa = () => window.Hayvan.bas("İnsan", `Tarımdan önce karanın %${Math.round(100*J.kara_payi)}'inde yaşıyordu, tek tür`) + boy()
    + K.kutular([[vir((J.kisi_bin/1000).toFixed(2)), "milyon kişi"], [vir((J.alan_bin_km2/1000).toFixed(1)), "milyon km² yer"], ["62", "kg, ortalama"], ["1400", "cm³ beyin"]]).replace("d-sayilar", "d-sayilar hv-sayi")
    + eskiNot() + `<button class="hv-dm" data-insanharita="kisi">Haritada göster</button>${T ? `<button class="hv-dm" data-hv="ilktarim">İlk tarım sayfası</button>` : ""}`
    + `<section class="d-bolum hv-ky"><dl>${J.kunye.map(([a, d, g]) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${d}</dd></div>`).join("")}</dl></section>`
    + (HL.length ? `<section class="d-bolum"><h4 class="hv-b">Halkları<span>${HL.length}</span></h4>${halklar(HL)}</section>` : "")
    + `<details class="d-bolum hv-gr"><summary>Görünüşü</summary><p>${J.gorunus}</p></details>`
    + `<section class="d-bolum"><h4>Geçmişi</h4><ul class="in-g">${J.gecmis.map(([z, b, m]) => `<li><b>${z}</b>${m}${b ? `<span>Beyni ${b} cm³</span>` : ""}</li>`).join("")}</ul></section>`
    + `<p class="hv-not">Nerede yaşadığı bu atlasın iklimi, suyu, bitkisi ve av hayvanlarından hesaplandı. Yoğunluk, Dünya'da kaydedilmiş avcı toplayıcı topluluklara göre ayarlandı; nüfus 4 milyona kadar çıkabilir. Bu sayılar tarımdan öncesi; balık ve deniz ürünü sayılmadı, bu yüzden kıyılar olduğundan seyrek görünür. Boy, görünüş, alet, topluluk, konuşma ve beynin büyümesi varsayımdır.</p>`;
  // on iki halk (uretim/insan/halk.py): numara haritada, küçük resimler insan sayfasında, her birinin kendi sayfası ("halk-<no>")
  const HL = J.halklar || [], GK = J.goz;
  const halkOge = h => `<figure data-hv="halk-${h.n}" role="button" tabindex="0"><img src="data/halk/${h.n}-k.webp" alt="" width="240" height="180" loading="lazy" decoding="async"><figcaption><i class="hl-n">${h.n}</i>${h.ad}</figcaption></figure>`;
  const halklar = l => `<div class="hv-g${l.length < 3 || l.length === 10 ? " iki" : ""}">${l.map(halkOge).join("")}</div>`;
  function halk(n){ const h = HL.find(x => x.n === n), d = (a, b, g) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${b}</dd></div>`, eksi = v => `${v}°`.replace("-", "−");
    return window.Hayvan.bas(h.ad, `İnsanın on iki halkından ${h.n} numara`)
      + `<img class="hv-res hl" src="data/halk/${h.n}.webp" alt="${h.ad} halkından bir kadın ve bir erkek" width="864" height="1152">`
      + K.kutular([[String(h.bin), "bin kişi, tarımdan önce"], ...(h.sonra ? [h.sonra >= 1000 ? [vir((h.sonra/1000).toFixed(1)), "milyon, 2.000 yıl önce"] : [String(h.sonra), "bin, 2.000 yıl önce"]] : []), [String(h.erkek[0]), `cm erkek, ${h.erkek[1]} kg`], [String(h.kadin[0]), `cm kadın, ${h.kadin[1]} kg`]]).replace("d-sayilar", "d-sayilar hv-sayi")
      + eskiNot() + `<button class="hv-dm" data-insanharita="${h.n}">Haritada göster</button>`
      + `<section class="d-bolum hv-ky"><dl>${d("Ten", `<i class="hl-t" style="background:${h.renk}"></i>${h.ten}`)}${d("Saç", h.sac)}${d("Yüz", h.yuz)}${d("Beden", h.beden)}${d("Vücut kılı", h.kil)}${d("Sakal", h.sakal)}</dl></section>`
      + `<section class="d-bolum"><h4>Göz rengi</h4><div class="hl-s">${h.goz.map((v, i) => v ? `<i style="width:${v}%;background:${GK[i][1]}"></i>` : "").join("")}</div><p class="hl-a">${h.goz.map((v, i) => v ? `<span><i style="background:${GK[i][1]}"></i>${GK[i][0]} %${v}</span>` : "").join("")}</p></section>`
      + `<section class="d-bolum hv-ky"><h4>Yurdu</h4><dl>${d("Arazi", h.yurt, 1)}${d("En soğuk ay", eksi(h.kis))}${d("En sıcak ay", eksi(h.yaz))}</dl></section>`
      + (T && h.orman != null ? `<section class="d-bolum hv-ky"><h4>Tarımı</h4><dl>${d("Yurdun yarısına varışı", h.varis ? `${bin(h.varis)} yıl önce` : "2.000 yıl önce henüz değil", !h.varis)}${h.varis ? d("En yaygın", mz(h.merkez).ad) : ""}${h.varis ? d("Büyük ölçek", h.buyuk ? `${bin(h.buyuk)} yıl önce` : "2.000 yıl önce henüz değil", !h.buyuk) : ""}${d("Açılan orman", `%${vir(h.orman)}`)}</dl><button class="hv-dm ince" data-hv="ilktarim">İlk tarım sayfası</button></section>` : "")
      + `<section class="d-bolum"><h4 class="hv-b">Komşuları</h4>${h.komsu.length ? halklar(HL.filter(x => h.komsu.includes(x.n))) : `<p class="hv-yz">${h.ayri}, komşusu yok.</p>`}</section>`
      + `<p class="hv-not">Bütün halklar tek tür. Aralarında sınır yok, görünüş komşudan komşuya yavaş değişir; yazılanlar ortalamadır. Nüfus, herkes dağı ve denizi dolaşarak en yakın halk merkezine sayılıp bulundu; nehir balığı da katıldığı için halkların toplamı 2 milyon, İnsan sayfasındaki 1,65 milyon balıksız. Halkların 60 bin yıldır ayrıldığı varsayıldı. Tenin sırası güneş ışığından, bedenin yönü sıcaklıktan; saç, yüz, göz ve sayılar tasarım. Karşılaştırmak için hepsi aynı sade örtüyle çizildi, gerçek giysileri değil.</p>`; }
  /* --- ilk tarım --- */
  const bin = v => String(v).replace(/\B(?=(\d{3})+$)/g, "."), kisi = b => b >= 1000 ? `${vir((b/1000).toFixed(1))} milyon` : `${Math.round(b)} bin`, mz = id => T.merkezler.find(m => m.id === id);
  const eskiT = () => T && K.iz() !== T.iz ? `<p class="hv-not hv-eski">Bu harita eski: atlasın iklimi, bitki örtüsü ya da arazisi değişti, henüz yeniden hesaplanmadı.</p>` : "";
  // {halk, yil, merkez, suru, orman (% ya da null)}; görsel yüklenene kadar undefined, denizde null
  function tarimOku(n){ const p = T ? K.piksel("insan_tarim_veri", T.kesit, n) : null; if(!p) return p; if(!p[1]) return null;
    return {halk: HL[(p[1] >> 4) - 1], yil: p[0] ? Math.round(p[0]/2)*100 : 0, merkez: p[0] ? T.merkezler[(p[1] & 7) - 1] : null, suru: !!(p[1] & 8), orman: p[2] & 31 ? (p[2] & 31) - 1 : null, kaynak: p[2] >> 5 ? T.merkezler[(p[2] >> 5) - 1] : null}; }
  const or = v => v < 1 ? "%1'den azı" : `%${v}'${ek(v)}`;
  function ek(v){ return v === 10 ? "u" : ["", "i", "si", "ü", "ü", "i", "sı", "si", "i", "u"][v % 10]; }
  function ozetT(mod, n, renkli){ const o = tarimOku(n); if(o === null) return null; if(!o) return {renk: "#888", bas: {halk: "Halklar", tarim: "İlk tarım", orman: "Orman kaybı"}[mod], alt: "yükleniyor"};
    const renk = renkli || "#888";
    return mod === "halk" ? {renk, bas: o.halk.ad, alt: `${o.halk.n} numaralı halkın yurdu`}
      : mod === "tarim" ? o.kaynak ? {renk, bas: o.kaynak.ad, alt: `ilk tarım yeri, ${bin(o.kaynak.yil)} yıl önce`} : o.yil ? {renk, bas: `${bin(o.yil)} yıl önce`, alt: o.suru ? "sürüyle başladı" : `tarım başladı, ${o.merkez.ad.toLocaleLowerCase("tr-TR")} ekinleri`} : {renk, bas: "Avcı toplayıcı", alt: "2.000 yıl önce tarım yok"}
      : o.orman === null ? {renk, bas: "Orman değil", alt: "doğal örtüsü açık"} : {renk, bas: o.orman ? `Ormanın ${or(o.orman)} açıldı` : "Orman duruyor", alt: "2.000 yıl önce"}; }
  function yerT(n){ const o = tarimOku(n); if(!o) return ""; const d = (a, b) => `<div><dt>${a}</dt><dd>${b}</dd></div>`;
    return `<section class="hv-yer hv-ky"><h4 class="hv-b">2.000 yıl önce</h4><dl>${o.kaynak ? d("İlk tarım yeri", `${o.kaynak.ad}, ${bin(o.kaynak.yil)} yıl önce`) : ""}${d("Halk", o.halk.ad)}${d("Tarım", o.yil ? `${bin(o.yil)} yıl önce ${o.suru ? "sürüyle " : ""}başladı` : "yok, avcı toplayıcı")}${o.merkez ? d("Geldiği merkez", o.merkez.ad) : ""}${d("Açılan orman", o.orman === null ? "orman değil" : o.orman ? `%${o.orman}` : "%1'den az")}</dl>${eskiT()}${o.kaynak ? `<button class="hv-dm ince" data-hv="merkez-${o.kaynak.id}">${o.kaynak.ad} sayfası</button>` : ""}<button class="hv-dm ince" data-hv="ilktarim">İlk tarım sayfası</button></section>`; }
  const mzSira = () => T.merkezler.slice().sort((a, b) => b.yil - a.yil);
  const tarimSayfa = () => window.Hayvan.bas("İlk tarım", "Beş ayrı yerde başladı; 2.000 yıl öncesine kadar") + K.kutular([["5", "merkez"], [bin(mzSira()[0].yil), "yıl önce ilk başlangıç"], ["%" + T.yayilma[T.yayilma.length-1][1], "karanın, 2.000 yıl önce"], ["%" + vir(T.orman_ozet.pay), "ormanın açılanı"]]).replace("d-sayilar", "d-sayilar hv-sayi")
    + eskiT() + `<button class="hv-dm" data-insanharita="tarim">Yayılması haritada</button><button class="hv-dm" data-insanharita="orman">Orman kaybı haritada</button>`
    + `<section class="d-bolum"><h4>İlk tarım yerleri</h4><div class="it-l">${mzSira().map(m => `<button data-hv="merkez-${m.id}"><b>${m.ad}</b><span>${bin(m.yil)} yıl önce</span><small>${bin(m.alan)} bin km², ${m.kisi} bin kişi</small></button>`).join("")}</div></section>`
    + `<section class="d-bolum"><h4>Yayılması</h4><table class="it-t"><thead><tr><th>Yıl önce</th><th>Tarım yapılan kara</th><th>Dünya nüfusu</th></tr></thead><tbody>${T.yayilma.map(([y, p, n]) => `<tr><td>${bin(y)}</td><td><i style="width:${p}%"></i><span>%${p}</span></td><td>${vir(n.toFixed(1))} milyon</td></tr>`).join("")}</tbody></table></section>`
    + `<section class="d-bolum"><h4>Açılan orman, 2.000 yıl önce</h4><table class="it-t"><thead><tr><th>Orman</th><th>Açılanı</th><th>Büyüklüğü</th></tr></thead><tbody>${T.orman_ozet.turler.map(([a, k, p]) => `<tr><td>${a}</td><td><i class="o" style="width:${p*5}%"></i><span>%${vir(p)}</span></td><td>${vir((k/1000).toFixed(1))} milyon km²</td></tr>`).join("")}</tbody></table></section>`
    + `<p class="hv-not">Bu atlasın ikliminden, yabani ekin ve hayvanların yerinden hesaplandı; sürüyle geçinilen yer de tarıma sayıldı. Başlangıç tarihleri Dünya'dakilere benzetildi. Yayılma hızı, nüfus yoğunluğu ve kişi başına açılan 3,2 hektar varsayım. 3.000 metreden yüksek sıradağlar aşılmaz sayıldı. Son 2.000 yıl burada yok.</p>`;
  function merkezSayfa(id){ const m = mz(id), h = HL.find(x => x.n === m.halk), d = (a, b, g) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${b}</dd></div>`;
    return window.Hayvan.bas(m.ad, `İlk tarım yeri, ${h.ad}`) + K.kutular([[bin(m.yil), "yıl önce başladı"], [String(m.alan), "bin km², başlangıçta"], [String(m.kisi), "bin kişi, başlangıçta"]]).replace("d-sayilar", "d-sayilar hv-sayi")
      + eskiT() + `<button class="hv-dm" data-insanharita="merkez-${id}">Haritada göster</button>`
      + `<section class="d-bolum hv-ky"><dl>${d("Ekinler", m.ekin, 1)}${d("Halk", `<button class="it-b" data-hv="halk-${h.n}">${h.n} · ${h.ad}</button>`)}${d("Yeri", m.yer > 1 ? `${m.yer} ayrı yer` : "tek yer")}</dl></section>`
      + `<section class="d-bolum hv-ky"><h4>2.000 yıl önce</h4><dl>${d("Yayıldığı yer", `${vir((m.alan2/1000).toFixed(1))} milyon km²`)}${d("Orada yaşayan", kisi(m.kisi2))}</dl></section>`
      + `<p class="hv-not">Büyüklük, yabani ekinlerin bir arada bulunduğu ve tarlaya elverişli yerin tamamı; tarla alanı değil. Yayıldığı yer, tarımın ilk bu merkezden ulaştığı yer.</p>`; }
  return {T, ozetT, yerT, eskiT, tarimSayfa, merkezSayfa, HL, halk, J, oku, ozet, satir, yer, sayfa, eskiNot};
}
window.Insan = {kur};
})();
