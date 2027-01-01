/* İnsan (28 Aralık): bugünkü yeri, yoğunluğu ve sayfası. Veri data/insan.json, insan.png, insan_veri.png (uretim/insan/insan.py).
   - oku(n): dokunulan yerdeki yoğunluk (100 km²'de kişi) ya da boşsa nedeni; insan_veri.png R yoğunluk × 10, G neden.
   - satir / yer: her katmandaki kartın "Yaşam" satırı, İnsan katmanındaki kartın başı. sayfa: hayvan sayfalarının levhasında açılır (app.js hvAc "insan").
   Haritada kart açılmaz; on bir halkın numarasına dokununca sayfası açılır (halk, app.js halkCiz). İnsanın kendi sayfasında silüet. */
"use strict";
(function(){
function kur(J, K){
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
    return o.neden ? {renk: renk(o), bas: "İnsan yaşamıyor", alt: o.neden} : {renk: renk(o), bas: `${sayi(o.v)} kişi`, alt: "100 km²'de"}; }
  const dugme = `<button class="hv-dm ince" data-hv="insan">İnsan sayfası</button>`;
  function satir(n){ const o = oku(n); return o ? K.kalem("İnsan", o.neden ? "yaşamıyor" : `100 km²'de ${sayi(o.v)} kişi`, (o.neden ? `<p>${buyut(o.neden)}.</p>` : "") + eskiNot() + dugme, renk(o)) : ""; }
  function yer(n){ const o = oku(n); return o ? `<section class="hv-yer"><h4 class="hv-b">İnsan</h4><p class="hv-yz">${o.neden ? `Burada yaşamıyor. ${buyut(o.neden)}.` : `100 km²'de yaklaşık <b>${sayi(o.v)} kişi</b> yaşıyor.`}</p>${eskiNot()}${dugme}</section>` : ""; }
  // boy: kadın 155, erkek 170 cm (sayfada yazan aralıkların ortası); çerçeve hayvan sayfasındakiyle aynı ölçü
  function boy(){ const V = 198, G = V/.75, y = V*.95, c = [100].map(h => `<path class="cz" d="M0 ${y - h}H${G}"/><text x="${G*.985}" y="${y - h - 2}" text-anchor="end" font-size="8">${h/100} m</text>`).join("");
    const k = (x, h, ad) => `<path class="in" transform="translate(${x} ${(y - h).toFixed(1)}) scale(${(h/170).toFixed(4)})" d="${window.Hayvan.INSAN}"/><text x="${x + 30*h/170}" y="${(y - h - 3).toFixed(1)}" text-anchor="middle" font-size="8">${ad} ${h} cm</text>`;
    return `<svg class="hv-boy" viewBox="0 0 ${G.toFixed(1)} ${V}" role="img" aria-label="Kadın 155, erkek 170 cm"><path class="yr" d="M0 ${y}H${G}"/>${k(48, 155, "Kadın")}${k(132, 170, "Erkek")}${c}</svg>`; }
  const sayfa = () => window.Hayvan.bas("İnsan", `Karanın %${Math.round(100*J.kara_payi)}'inde yaşıyor, tek tür`) + boy()
    + K.kutular([[vir((J.kisi_bin/1000).toFixed(2)), "milyon kişi"], [vir((J.alan_bin_km2/1000).toFixed(1)), "milyon km² yer"], ["62", "kg, ortalama"], ["1400", "cm³ beyin"]]).replace("d-sayilar", "d-sayilar hv-sayi")
    + eskiNot() + `<button class="hv-dm" data-insanharita>Haritada göster</button>`
    + `<section class="d-bolum hv-ky"><dl>${J.kunye.map(([a, d, g]) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${d}</dd></div>`).join("")}</dl></section>`
    + (HL.length ? `<section class="d-bolum"><h4 class="hv-b">Halkları<span>${HL.length}</span></h4>${halklar(HL)}</section>` : "")
    + `<details class="d-bolum hv-gr"><summary>Görünüşü</summary><p>${J.gorunus}</p></details>`
    + `<section class="d-bolum"><h4>Geçmişi</h4><ul class="in-g">${J.gecmis.map(([z, b, m]) => `<li><b>${z}</b>${m}${b ? `<span>Beyni ${b} cm³</span>` : ""}</li>`).join("")}</ul></section>`
    + `<p class="hv-not">Nerede yaşadığı bu atlasın iklimi, suyu, bitkisi ve av hayvanlarından hesaplandı. Yoğunluk, Dünya'da kaydedilmiş avcı toplayıcı topluluklara göre ayarlandı; nüfus 4 milyona kadar çıkabilir. Tarım yok, balık ve deniz ürünü sayılmadı, bu yüzden kıyılar olduğundan seyrek görünür. Boy, görünüş, alet, topluluk, konuşma ve beynin büyümesi varsayımdır.</p>`;
  // on bir halk (uretim/insan/halk.py): numara haritada, küçük resimler insan sayfasında, her birinin kendi sayfası ("halk-<no>")
  const HL = J.halklar || [], GK = J.goz;
  const halkOge = h => `<figure data-hv="halk-${h.n}" role="button" tabindex="0"><img src="data/halk/${h.n}-k.webp" alt="" width="240" height="180" loading="lazy" decoding="async"><figcaption><i class="hl-n">${h.n}</i>${h.ad}</figcaption></figure>`;
  const halklar = l => `<div class="hv-g${l.length < 3 || l.length === 10 ? " iki" : ""}">${l.map(halkOge).join("")}</div>`;
  function halk(n){ const h = HL.find(x => x.n === n), d = (a, b, g) => `<div${g ? ' class="g"' : ""}><dt>${a}</dt><dd>${b}</dd></div>`, eksi = v => `${v}°`.replace("-", "−");
    return window.Hayvan.bas(h.ad, `İnsanın on bir halkından ${h.n} numara`)
      + `<img class="hv-res hl" src="data/halk/${h.n}.webp" alt="${h.ad} halkından bir kadın ve bir erkek" width="864" height="1152">`
      + K.kutular([[String(h.bin), "bin kişi, yaklaşık"], [String(h.erkek[0]), `cm erkek, ${h.erkek[1]} kg`], [String(h.kadin[0]), `cm kadın, ${h.kadin[1]} kg`]]).replace("d-sayilar", "d-sayilar hv-sayi")
      + eskiNot() + `<button class="hv-dm" data-insanharita="${h.n}">Haritada göster</button>`
      + `<section class="d-bolum hv-ky"><dl>${d("Ten", `<i class="hl-t" style="background:${h.renk}"></i>${h.ten}`)}${d("Saç", h.sac)}${d("Yüz", h.yuz)}${d("Beden", h.beden)}${d("Vücut kılı", h.kil)}${d("Sakal", h.sakal)}</dl></section>`
      + `<section class="d-bolum"><h4>Göz rengi</h4><div class="hl-s">${h.goz.map((v, i) => v ? `<i style="width:${v}%;background:${GK[i][1]}"></i>` : "").join("")}</div><p class="hl-a">${h.goz.map((v, i) => v ? `<span><i style="background:${GK[i][1]}"></i>${GK[i][0]} %${v}</span>` : "").join("")}</p></section>`
      + `<section class="d-bolum hv-ky"><h4>Yurdu</h4><dl>${d("Arazi", h.yurt, 1)}${d("En soğuk ay", eksi(h.kis))}${d("En sıcak ay", eksi(h.yaz))}</dl></section>`
      + `<section class="d-bolum"><h4 class="hv-b">Komşuları</h4>${h.komsu.length ? halklar(HL.filter(x => h.komsu.includes(x.n))) : `<p class="hv-yz">${h.ayri}, komşusu yok.</p>`}</section>`
      + `<p class="hv-not">Bütün halklar tek tür. Aralarında sınır yok, görünüş komşudan komşuya yavaş değişir; yazılanlar ortalamadır. Nüfus, herkes en yakın halk merkezine sayılarak bulundu. Halkların 60 bin yıldır ayrıldığı varsayıldı. Tenin sırası güneş ışığından, bedenin yönü sıcaklıktan; saç, yüz, göz ve sayılar tasarım. Karşılaştırmak için hepsi aynı sade örtüyle çizildi, gerçek giysileri değil.</p>`; }
  return {HL, halk, J, oku, ozet, satir, yer, sayfa, eskiNot};
}
window.Insan = {kur};
})();
