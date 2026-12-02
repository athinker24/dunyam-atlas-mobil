/* İkinci tasarım (B), 2 Aralık gecesi. app.js'ten sonra yüklenir ve yalnız
   yerleşimi değiştirir: veri, harita, kart ve bütün hesap app.js'te aynı kalır.

   - Bölüm sekmeleri ve çip satırı yok; katman, üstteki başlıktan ya da sağ alttaki
     katman düğmesinden açılan TEK listeden seçilir (gruplu, her satırda katmanın
     renk şeridi ve bir satırlık açıklaması). Seçim app.js'in gizli çipine .click()
     ile iletilir; iç model (katman, ayar.araziMod) hiç değişmez.
   - Aylık katmanlarda ay şeridinin solunda oynat düğmesi: aylar 1,2 s arayla döner.
     Parmak şeride değince durur.
   - Kart sekmesiz: dört bölme alt alta, başlıklı tek kaydırma (b.css).
   Ölçüt ve gerekçeler DURUM.md → "B tasarımı". */
(() => {
  "use strict";
  const $ = s => document.querySelector(s);
  const ACIKLAMA = {
    iklim: "Köppen-Geiger iklim sınıfları",
    sicaklik: "Aylık ve yıllık; ortalama, gündüz, gece",
    yagis: "Aylık ve yıllık toplam",
    kar: "Yerdeki kar ve örtü süresi",
    dolasim: "Yüzey rüzgârı, deniz sıcaklığı, akıntılar",
    yukseklik: "Arazi yüksekliği ve kabartma",
    levha: "Levhalar, sınırlar, volkan kuşakları",
    bitki: "İklimden doğal bitki örtüsü",
    toprak: "WRB toprak türleri",
    tarim: "Dört etkenli verimlilik puanı",
    hayvan: "Topluluklar ve tür zenginliği",
  };
  const GRUPLAR = [["iklim", "İklim"], ["yeryuzu", "Yeryüzü"], ["yasam", "Yaşam"], ["toplum", "Toplum"]];
  const rgb = c => `rgb(${c.join(",")})`;
  const kesikli = renkler => `linear-gradient(90deg,${renkler.map((c, i) =>
    `${c} ${(i/renkler.length*100).toFixed(2)}% ${((i + 1)/renkler.length*100).toFixed(2)}%`).join(",")})`;
  const surekli = renkler => `linear-gradient(90deg,${renkler.join(",")})`;
  const json = ad => fetch(`data/${ad}.json`).then(r => r.ok ? r.json() : null).catch(() => null);

  // renk şeridi: app.js'in üst düzey sabitlerinden (classic script, ortak kapsam) ve katman json'larından
  const serit = {
    iklim: kesikli(Object.values(GRUP_RENK)),
    sicaklik: surekli(RAMPA.sicaklik), yagis: surekli(RAMPA.yagis), kar: surekli(RAMPA.kar),
    dolasim: surekli(RAMPA.ruzgar),
    yukseklik: surekli(ARAZI_DURAK.map(d => d[1])),
    levha: kesikli(Object.values(LEVHA_RENK).slice(0, 8).map(rgb)),
  };
  const siraliRenk = o => Object.values(o || {}).filter(x => x.pay >= 0.01).sort((a, b) => b.pay - a.pay).map(x => rgb(x.renk));
  const jsonlar = Promise.all([json("bitki"), json("toprak"), json("tarim"), json("hayvan")]).then(([bk, tp, tr, hy]) => {
    if(bk) serit.bitki = kesikli(siraliRenk(bk.biyomlar));
    if(tp) serit.toprak = kesikli(siraliRenk(tp.topraklar));
    if(tr && tr.rampa) serit.tarim = `linear-gradient(90deg,${tr.rampa.map(([v, c]) => `${rgb(c)} ${v}%`).join(",")})`;
    if(hy) serit.hayvan = kesikli(siraliRenk(hy.topluluklar));
  });

  const anahtar = b => b.dataset.arazimod || b.dataset.k;
  function listeKur(){
    const cipler = [...$("#cipler").children];
    $("#b-liste").innerHTML = GRUPLAR.map(([g, ad]) => {
      const c = cipler.filter(b => b.dataset.grup === g);
      if(!c.length) return g === "toplum" ? `<section class="b-grup"><h3>${ad}</h3><p class="b-bos">Henüz katman yok; ileride.</p></section>` : "";
      return `<section class="b-grup"><h3>${ad}</h3>` + c.map(b => { const k = anahtar(b);
        return `<button class="b-satir" data-c="${b.dataset.c}" aria-pressed="${b.getAttribute("aria-selected")}">`
          + `<i style="background:${serit[k] || "var(--yuzey-2)"}"></i><span>${b.textContent}<small>${ACIKLAMA[k] || ""}</small></span>`
          + `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></button>`; }).join("") + `</section>`;
    }).join("");
  }
  function secimYaz(){
    for(const s of document.querySelectorAll(".b-satir")){
      const c = $(`#cipler [data-c="${s.dataset.c}"]`);
      s.setAttribute("aria-pressed", c ? c.getAttribute("aria-selected") : "false"); }
  }
  const sayfa = $("#b-katmanlar");
  function ac(){ listeKur(); sayfa.hidden = false; }
  $("#b-katman-ac").addEventListener("click", ac);
  $("#b-katmanlar-dugme").addEventListener("click", ac);
  $("#b-liste").addEventListener("click", e => { const s = e.target.closest(".b-satir"); if(!s) return;
    const c = $(`#cipler [data-c="${s.dataset.c}"]`); if(c) c.click();
    sayfa.hidden = true; });

  /* --- oynat: aylık katmanlarda ayları sırayla gösterir --- */
  const oynat = $("#b-oynat"); let zaman = null;
  function dur(){ clearInterval(zaman); zaman = null; oynat.setAttribute("aria-pressed", "false"); oynat.setAttribute("aria-label", "Ayları oynat"); }
  function ileri(){ const d = window.__atlas.durum().donem, m = d < 0 ? 0 : (d + 1) % 12;
    const b = $(`#donem [data-d="${m}"]`); if(b) b.click(); }
  oynat.addEventListener("click", () => {
    if(zaman) return dur();
    oynat.setAttribute("aria-pressed", "true"); oynat.setAttribute("aria-label", "Durdur");
    ileri(); zaman = setInterval(ileri, 1200); });
  $("#donem").addEventListener("pointerdown", dur);

  /* --- kart yüksekliği: sağ alttaki düğmeler özet kartın üstüne otursun --- */
  const kart = $("#kart");
  const kartH = () => document.documentElement.style.setProperty("--kart-h", (kart.hidden ? 0 : kart.getBoundingClientRect().height) + "px");
  if(window.ResizeObserver) new ResizeObserver(kartH).observe(kart);
  new MutationObserver(kartH).observe(kart, {attributes: true, attributeFilter: ["hidden", "style"]});

  addEventListener("atlas-katman", e => { if(!e.detail.aylik) dur(); secimYaz(); });
  addEventListener("atlas-hazir", () => { listeKur(); jsonlar.then(() => { if(sayfa.hidden) listeKur(); }); });
})();
