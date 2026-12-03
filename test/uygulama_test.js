// Uygulamanin tarayici testi. GitHub Actions'ta (uygulama.yml, veri.yml) ve
// elle kosar:
//
//     npm install --no-save playwright && npx playwright install chromium
//     node test/uygulama_test.js [klasor]        # varsayilan: repo koku
//     sh yayinla.sh && node test/uygulama_test.js site   # CI boyle (yayinlanan kume)
//     CHROMIUM_YOLU=/yol/chrome node ...          # hazir Chromium (indirmeden)
//
// Neden var: iki hata (piksel gorunumde okyanusun sinif rengine boyanmasi,
// yumusak gorunumun %28 karanlik olmasi) elle cekilen ekran goruntulerinden
// kacip telefonda bulundu. Piksel gorunum 2 Aralik'ta kalkti (arayuz
// yenileme); yumusak gorunumun denetimi duruyor. Buradaki denetimler o ikisini ve temel akisi
// yakalar. Olcumler ekran goruntusunden degil dogrudan WebGL tamponundan.
// Sayilar ASAGIDA; esikler bilerek genis, amac bozulmayi yakalamak.
"use strict";
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const KOK = path.resolve(process.argv[2] || path.join(__dirname, ".."));
const TUR = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".png": "image/png", ".jpg": "image/jpeg", ".webmanifest": "application/manifest+json" };

function sunucu() {
  const s = http.createServer((q, r) => {
    const yol = path.join(KOK, decodeURIComponent(q.url.split("?")[0]).replace(/\/$/, "/index.html"));
    if (!yol.startsWith(KOK) || !fs.existsSync(yol) || fs.statSync(yol).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "Content-Type": TUR[path.extname(yol)] || "application/octet-stream" });
    fs.createReadStream(yol).pipe(r);
  });
  return new Promise(ok => s.listen(0, "127.0.0.1", () => ok(s)));
}

const sonuclar = [];
function denetle(ad, gecti, ayrinti) {
  sonuclar.push({ ad, gecti });
  console.log(`${gecti ? "GECTI " : "DUSTU "} ${ad}${ayrinti ? "  (" + ayrinti + ")" : ""}`);
}

// sayfa icinde: kara/okyanus hucre merkezlerini ekranda ornekle, WebGL
// tamponundan ortalama parlaklik oku
const OLC = () => {
  const A = window.__atlas, D = A.D, s = A.durum(), cv = document.getElementById("gl");
  const gl = cv.getContext("webgl"), dpr = cv.width / cv.getBoundingClientRect().width;
  const ic = (i, r) => { const x = i % D.W, y = (i / D.W) | 0; for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= D.W || yy >= D.H) return false;
    if (D.land[yy * D.W + xx] !== D.land[i]) return false; } return true; };
  const ust = document.querySelector(".marka").getBoundingClientRect().bottom, alt = document.getElementById("dok").getBoundingClientRect().top;
  const px = new Uint8Array(4);
  const oku = (i) => { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, y = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
    if (x < 2 || x > cv.clientWidth - 2 || y < ust + 4 || y > alt - 4) return null;
    gl.readPixels(Math.round(x * dpr), cv.height - 1 - Math.round(y * dpr), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]; };
  const kara = [], deniz = [];
  const adim = Math.max(1, Math.floor(D.N / 5000)) | 1;   // kaba veride (--res 1.0) de yeterli orneklem
  for (let i = 0; i < D.N && (kara.length < 400 || deniz.length < 400); i += adim) {
    if (D.land[i] ? kara.length >= 400 : deniz.length >= 400) continue;
    if (!ic(i, D.land[i] ? 2 : 6)) continue;
    const v = oku(i); if (v === null) continue; (D.land[i] ? kara : deniz).push(v);
  }
  const ort = a => a.reduce((p, c) => p + c, 0) / Math.max(a.length, 1);
  // karada dokunulacak bir hucrenin ekran noktasi
  let hedef = null;
  for (let i = 0; i < D.N && !hedef; i += adim) if (D.land[i] && ic(i, 3)) {
    const x = s.ox + ((i % D.W) + 0.5) * s.olcek, y = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
    if (x > 30 && x < cv.clientWidth - 30 && y > ust + 30 && y < alt - 30) hedef = { x, y, i };
  }
  // denizde (Iklim sekmesinde de) dokunulacak bir hucre
  let denizHedef = null;
  for (let i = 0; i < D.N && !denizHedef; i += adim) if (!D.land[i] && ic(i, 3)) {
    const x = s.ox + ((i % D.W) + 0.5) * s.olcek, y = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
    if (x > 30 && x < cv.clientWidth - 30 && y > ust + 30 && y < alt - 30) denizHedef = { x, y, i };
  }
  return { kara: ort(kara), deniz: ort(deniz), nk: kara.length, nd: deniz.length, hedef, denizHedef };
};

(async () => {
  const srv = await sunucu(), port = srv.address().port; let kapali = false;
  const tarayici = await chromium.launch({
    executablePath: process.env.CHROMIUM_YOLU || undefined,
    args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const ctx = await tarayici.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  const hatalar = [];
  p.on("pageerror", e => hatalar.push(e.message));
  // 404 konsolda adresiz "Failed to load resource" olarak da duser; onu yanit
  // olayindan adresiyle yakalariz. Eski veride olmayan istege bagli dokular muaf.
  const ISTEGE_BAGLI = /data\/(kabartma_gri\.jpg|kabartma_bir\.jpg|dolasim\.png)$/;
  p.on("console", m => { if (m.type() === "error" && !/^Failed to load resource/.test(m.text())) hatalar.push(m.text()); });
  p.on("response", y => { if (y.status() >= 400 && !ISTEGE_BAGLI.test(y.url())) hatalar.push(`${y.status()} ${y.url()}`); });
  const bekle = ms => p.waitForTimeout(ms);
  // ilk acilista sayfa bir kez yuklenmeli (service worker ilk kurulumda
  // controllerchange ile yeniliyordu; gece denetimi)
  let yukleme = 0; p.on("framenavigated", f => { if (f === p.mainFrame()) yukleme++; });
  try {
    await p.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "networkidle" });
    await p.waitForFunction(() => document.querySelector("#yukleniyor").hidden, null, { timeout: 60000 });
    const d0 = await p.evaluate(() => window.__atlas.durum());
    denetle("acilis", true);
    await bekle(1500);
    denetle("ilk acilista tek yukleme", yukleme === 1, `${yukleme} yukleme`);
    denetle("WebGL ile ciziliyor", d0.webgl);

    await bekle(600);
    const yum = await p.evaluate(OLC);
    const f = v => v.toFixed(1);
    denetle("orneklem yeterli", yum.nk > 50 && yum.nd > 50, `kara ${yum.nk}, okyanus ${yum.nd}`);
    // okyanus zemini ~#0b141a..#11232c (parlaklik ~18-30); sinif rengi 90+
    denetle("yumusak: okyanus koyu", yum.deniz < 50, `parlaklik ${f(yum.deniz)}`);
    denetle("kara okyanustan belirgin", yum.kara > yum.deniz + 40, `kara ${f(yum.kara)}`);
    // ayarlarda piksel gorunum ve izgara yok (2 Aralik); Sicaklik modlari uc
    denetle("ayarlarda piksel ve izgara anahtari yok", await p.evaluate(() => !document.querySelector("#ay-piksel") && !document.querySelector("#ay-izgara")));

    if (yum.hedef) {
      await p.touchscreen.tap(yum.hedef.x, yum.hedef.y); await bekle(700);
      const kart = await p.evaluate(() => ({ acik: !document.querySelector("#kart").hidden,
        metin: document.querySelector("#kart-icerik").textContent, sec: window.__atlas.durum().sec }));
      denetle("karaya dokununca kart aciliyor", kart.acik && kart.sec === yum.hedef.i && /\d/.test(kart.metin) && /Kar/.test(kart.metin));
      if (await p.evaluate(() => !!window.__atlas.D.J.data.gezegen))
        denetle("kartta gunduz-gece satiri ve bant", /gündüz-gece farkı/.test(kart.metin) && await p.evaluate(() => !!document.querySelector("#kart .klimagram polygon")));
      // alt sayfa: ozet durakta acilir (cumle, dort sayi, sekmeler), harita ustte gorunur kalir;
      // tutamaga dokununca yariya, sekmeye dokununca o bolme gorunur
      const oz = await p.evaluate(() => { const k = document.querySelector("#kart"), r = k.getBoundingClientRect();
        return { durak: k.dataset.durak, h: r.height, ekran: innerHeight, cumle: document.querySelector("#kart .k-cumle")?.textContent || "",
          sekme: [...document.querySelectorAll("#kart [data-ks]")].map(b => b.textContent), ozetSayi: document.querySelectorAll("#kart .k-ozet .k-sayilar").length,
          kucuk: document.querySelector("#kart .k-ozet small")?.textContent || "" }; });
      // özet yalnız iki satır (2 Aralık, sahibi: "çok fazla bilgi var"); cümle İklim sekmesinde
      denetle("kart ozet durakta: iki satir ve sekmeler, ekranin dortte birinden az; cumle Iklim sekmesinde",
        oz.durak === "ozet" && /\.\s/.test(oz.cumle) && /Kar|kar/.test(oz.cumle) && oz.ozetSayi === 0 && /ortalama/.test(oz.kucuk) && oz.sekme.includes("İklim") && oz.h < oz.ekran*0.25, JSON.stringify(oz));
      { const t = await p.evaluate(() => { const r = document.querySelector("#kart-tutamak").getBoundingClientRect(); return { x: r.left + r.width/2, y: r.top + r.height/2 }; });
        await p.touchscreen.tap(t.x, t.y); await bekle(450); }
      const yari = await p.evaluate(() => ({ durak: document.querySelector("#kart").dataset.durak, h: document.querySelector("#kart").getBoundingClientRect().height }));
      await p.evaluate(() => document.querySelector("#kart [data-ks=yeryuzu]")?.click()); await bekle(200);
      const yer = await p.evaluate(() => ({ gorunen: [...document.querySelectorAll("#kart [data-kb]")].filter(b => !b.hidden).map(b => b.dataset.kb),
        metin: document.querySelector("#kart [data-kb=yeryuzu]")?.textContent || "" }));
      denetle("tutamaga dokununca yari durak; Yeryuzu sekmesi yalniz kendi bolmesini gosterir",
        yari.durak === "yari" && yari.h > oz.h + 60 && yer.gorunen.join() === "yeryuzu" && /Konum/.test(yer.metin), JSON.stringify({yari, yer}));
      await p.evaluate(() => document.querySelector("#kart [data-ks=iklim]")?.click()); await bekle(200);
      // klimagram (2 Aralik, iki panel): bir aya dokununca okuma satiri o ayi yazar; kart yari
      // durakta iken dok yalniz bolum sekmeleri (grafik ekranda kalsin)
      { const t = await p.evaluate(() => { const r = document.querySelector("#kart .klim-svg").getBoundingClientRect(), k = r.width / 360;
          return { x: r.left + (34 + 6.5 * 318 / 12) * k, y: r.top + 60 * k, alt: r.bottom, dok: document.querySelector("#dok").getBoundingClientRect().top,
            cipler: getComputedStyle(document.querySelector("#cipler")).display }; });
        await p.touchscreen.tap(t.x, t.y); await bekle(300);
        const ok = await p.evaluate(() => ({ oku: document.querySelector("#kart .klim-oku").textContent, panel: document.querySelectorAll("#kart .klimagram .k-y, #kart .klimagram .k-ys").length,
          sec: document.querySelectorAll("#kart .klimagram .k-ys").length }));
        denetle("klimagram: iki panel, aya dokununca o ay okunur; yari durakta dok kucuk",
          /^Temmuz/.test(ok.oku) && /mm/.test(ok.oku) && ok.panel === 12 && ok.sec === 1 && t.cipler === "none", JSON.stringify({ ...ok, cipler: t.cipler })); }
      // ince secim (3. asama): halka ve tutamak; tutamak surukulunce buyutec acilir, birakinca
      // kartin konumu degisir. Uzun basis da buyuteci acar.
      { await p.evaluate(() => { const k = document.querySelector("#kart"); if (k.dataset.durak !== "ozet") document.querySelector("#kart-tutamak").click(); });
        const once = await p.evaluate(() => { const t = document.querySelector("#secim-tutamak"), r = t.getBoundingClientRect();
          return { gizli: t.hidden, x: r.left + r.width/2, y: r.top + r.height/2, halka: document.querySelectorAll("#kaplama circle[r='10']").length,
            konum: document.querySelector("#kart [data-kb=yeryuzu]")?.textContent.match(/Konum ([^·]+)/)?.[1] || "" }; });
        let buy = null, sonra = null;
        if (!once.gizli) {
          await p.mouse.move(once.x, once.y); await p.mouse.down(); await p.mouse.move(once.x + 4, once.y - 3, { steps: 4 }); await bekle(150);
          buy = await p.evaluate(() => ({ acik: !document.querySelector("#buyutec").hidden, yazi: document.querySelector("#buyutec span").textContent }));
          await p.mouse.up(); await bekle(400);
          sonra = await p.evaluate(() => ({ buyutec: !document.querySelector("#buyutec").hidden,
            konum: document.querySelector("#kart-icerik")?.textContent.match(/Konum ([^·]+)/)?.[1] || "" })); }
        denetle("ince secim: halka ve tutamak; surukleyince buyutec, birakinca konum degisir",
          !once.gizli && once.halka >= 2 && buy && buy.acik && /°K|°G/.test(buy.yazi) && !sonra.buyutec && sonra.konum && sonra.konum !== once.konum,
          JSON.stringify({ once, buy, sonra })); }
      // Android geri tusu acik karti kapatmali, uygulamadan cikmamali (gece denetimi)
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      const geri = await p.evaluate(() => ({ kart: !document.querySelector("#kart").hidden, yol: location.pathname, acik: !!window.__atlas }));
      denetle("geri tusu karti kapatir, sayfada kalir", !geri.kart && geri.acik && /index\.html$|\/$/.test(geri.yol), JSON.stringify(geri));
    } else denetle("karaya dokununca kart aciliyor", false, "ekranda uygun kara hucresi yok");
    // uzun basis: haritada ~300 ms basili tutunca buyutec, birakinca kart
    if (yum.hedef) {
      await p.mouse.move(yum.hedef.x, yum.hedef.y); await p.mouse.down(); await bekle(500);
      const ub = await p.evaluate(() => !document.querySelector("#buyutec").hidden);
      await p.mouse.up(); await bekle(500);
      const uk = await p.evaluate(() => ({ kart: !document.querySelector("#kart").hidden, buyutec: !document.querySelector("#buyutec").hidden }));
      denetle("uzun basis buyuteci acar, birakinca kart", ub && uk.kart && !uk.buyutec, JSON.stringify({ ub, ...uk }));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
    }
    // denize dokununca Iklim sekmesinde de deniz karti (ruzgar, Beaufort, buz)
    if (yum.denizHedef) {
      await p.touchscreen.tap(yum.denizHedef.x, yum.denizHedef.y); await bekle(700);
      const dk = await p.evaluate(() => ({ acik: !document.querySelector("#kart").hidden, metin: document.querySelector("#kart-icerik").textContent,
        dol: !!window.__atlas.D.dol }));
      denetle("denize dokununca deniz karti", dk.acik && /Deniz/.test(dk.metin) && /En yakın kara/.test(dk.metin)
        && (!dk.dol || (/Beaufort/.test(dk.metin) && /Buz/.test(dk.metin))), dk.metin.slice(0, 80));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
    } else denetle("denize dokununca deniz karti", false, "ekranda uygun deniz hucresi yok");

    for (const k of ["sicaklik", "yagis", "kar", "arazi", "iklim"]) {
      await p.evaluate(k => document.querySelector(k === "arazi" ? "[data-g=yeryuzu]" : `[data-k=${k}]`).click(), k); await bekle(250);
      if (k === "sicaklik" || k === "yagis" || k === "kar") { await p.evaluate(() => document.querySelectorAll("#donem button")[7].click()); await bekle(250); }
    }
    // ay seridinde parmakla tarama: touch-action yokken tarayici ikinci
    // adimda pointercancel gonderiyordu, tarama telefonda calismiyordu (gece denetimi)
    { await p.evaluate(() => document.querySelector("[data-k=sicaklik]").click()); await bekle(250);
      const r = await p.evaluate(() => { const bs = [...document.querySelectorAll("#donem button")], a = bs[1].getBoundingClientRect(), z = bs[11].getBoundingClientRect();
        return [a.x + a.width / 2, z.x + z.width / 2, a.y + a.height / 2]; });
      const c = await ctx.newCDPSession(p);
      const t = (type, x) => c.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y: r[2] }] });
      await t("touchStart", r[0]); for (let i = 1; i <= 20; i++) { await t("touchMove", r[0] + (r[1] - r[0]) * i / 20); await bekle(16); }
      await t("touchEnd"); await bekle(300); await c.detach();
      const dn = await p.evaluate(() => window.__atlas.durum().donem);
      denetle("ay seridinde parmakla tarama", dn === 10, `ay ${dn}, beklenen 10`);
      await p.evaluate(() => document.querySelectorAll("#donem button")[0].click()); await bekle(250); }
    // gunluk sicaklik (veride gezegen alani varsa): gunduz katmani cizilmeli,
    // kartta gunduz-gece satiri ve klimagramda bant olmali
    if (await p.evaluate(() => !!window.__atlas.D.J.data.gezegen)) {
      await p.evaluate(() => { document.querySelector("[data-k=sicaklik]").click(); document.querySelector("[data-sicmod=gunduz]").click(); }); await bekle(400);
      const gs = await p.evaluate(() => { const c = document.getElementById("gl"), gl = c.getContext("webgl"), px = new Uint8Array(4), r = new Set();
        for (let i = 0; i < 80; i++) { gl.readPixels(Math.floor(c.width * (0.1 + 0.8 * (i % 10 + 0.5) / 10)), Math.floor(c.height * (0.35 + 0.45 * (((i / 10) | 0) + 0.5) / 8)), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); r.add(px.join()); }
        return { renk: r.size, alt: document.querySelector("#altbaslik").textContent }; });
      const modlar = await p.evaluate(() => [...document.querySelectorAll("[data-sicmod]")].map(b => b.dataset.sicmod).join());
      await p.evaluate(() => document.querySelector("[data-sicmod=ort]").click()); await bekle(250);
      denetle("gunduz sicakligi katmani ciziliyor", gs.renk > 5 && /gündüz/.test(gs.alt), `${gs.renk} farkli renk`);
      denetle("sicaklik haritasinda uc mod (tepe/dip yalniz kartta)", modlar === "ort,gunduz,gece", modlar);
    }
    // kar katmani: kar hesabi tembel; sekme acilinca cizilmeli, tuval tek renk kalmamali
    await p.evaluate(() => document.querySelector("[data-k=kar]").click()); await bekle(400);
    const kr = await p.evaluate(() => { const c = document.getElementById("gl"), gl = c.getContext("webgl"), px = new Uint8Array(4), r = new Set();
      // sabit 10x8 izgara: rastgele ornek her kosuda baska sonuc verebiliyordu
      for (let i = 0; i < 80; i++) { gl.readPixels(Math.floor(c.width * (0.1 + 0.8 * (i % 10 + 0.5) / 10)), Math.floor(c.height * (0.35 + 0.45 * (((i / 10) | 0) + 0.5) / 8)), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); r.add(px.join()); }
      return { renk: r.size, lejant: document.querySelector("#aciklama").textContent }; });
    denetle("kar katmani ciziliyor", kr.renk > 5 && /ay örtü/.test(kr.lejant), `${kr.renk} farkli renk`);
    await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    // Dolasim sekmesi (veride varsa): ruzgar oklari ve akinti yollari cizilmeli
    const dol = await p.evaluate(() => !!document.querySelector("[data-k=dolasim]"));
    if (dol) {
      await p.evaluate(() => document.querySelector("[data-k=dolasim]").click()); await bekle(400);
      await p.evaluate(() => document.querySelectorAll("#donem button")[1].click()); await bekle(400);
      // Kare yazilim GPU'da (SwiftShader) yarim saniyeyi asabiliyor: sabit
      // bekleme yerine kaplamanin dolmasi beklenir (en cok 5 s)
      await p.waitForFunction(() => document.querySelectorAll("#kaplama path.ruzgar").length > 0, null, { timeout: 5000 }).catch(() => {});
      const d = await p.evaluate(() => ({ cizgi: [...document.querySelectorAll("#kaplama path.ruzgar")].reduce((t, e) => t + e.getAttribute("d").split("M").length - 1, 0),
        akinti: document.querySelectorAll("#kaplama marker").length ? window.__atlas.D.akintilar.length : 0 }));
      denetle("dolasim: ruzgar cizgileri ve akintilar ciziliyor", d.cizgi > 20 && d.akinti > 0, `${d.cizgi} parca, ${d.akinti} akinti`);
      // hareketli ruzgar: parcacik tuvaline bir saniyede bir seyler cizilmeli
      await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(1200);
      await p.waitForFunction(() => { const c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 40 && ++n > 500) return true; return false; }, null, { timeout: 5000 }).catch(() => {});
      const pc = await p.evaluate(() => { const c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 40) n++; return { n, gizli: c.hidden }; });
      denetle("dolasim: hareketli ruzgar parcaciklari ciziliyor", !pc.gizli && pc.n > 500, `${pc.n} piksel`);
      await p.evaluate(() => document.querySelector("[data-zemin=hiz]").click()); await bekle(300);
      await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(200);
      await p.evaluate(() => document.querySelector("[data-zemin=sst]").click()); await bekle(200);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    }
    // su katmani (veride su.json varsa): goller ve nehirler #su tuvaline
    // cizilmeli; "Butun kollar" daha cok cizmeli; anahtar kapatinca bos;
    // gole dokununca kartta Gol satiri
    if (await p.evaluate(() => !!window.__atlas.D.su)) {
      const suPiksel = () => p.evaluate(() => { const c = document.querySelector("#su"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));   // cizim bitsin
      const ana = await suPiksel();
      await p.evaluate(() => document.querySelector("[data-sukol=tum]").click()); await bekle(400);
      const tum = await suPiksel();
      await p.evaluate(() => document.querySelector("[data-sukol=ana]").click()); await bekle(300);
      await p.evaluate(() => document.querySelector("#ay-su").click()); await bekle(300);
      const kapali = await suPiksel();
      await p.evaluate(() => document.querySelector("#ay-su").click()); await bekle(300);
      denetle("su katmani: ana kollar ve goller ciziliyor, butun kollar daha fazla, kapaliyken bos",
        ana > 2000 && tum > ana * 1.2 && kapali === 0, `ana ${ana}, butun ${tum}, kapali ${kapali} piksel`);
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B;
        const L = [...D.su.goller].sort((a, b) => b.alan - a.alan)[0], k = L.kutu, c = document.createElement("canvas").getContext("2d");
        for (let i = 1; i < 20; i++) for (let j = 1; j < 20; j++) { const lo = k[0] + (k[2] - k[0]) * i / 20, la = k[1] + (k[3] - k[1]) * j / 20;
          // kıyıdan en az bir hücre içeride: dokunuş hücre merkezine oturur, kıyıdaki nokta gölün dışına düşebilir
          const dx = (B[2] - B[0]) / D.W, dy = (B[3] - B[1]) / D.H, ic = (x, y) => c.isPointInPath(L.yol, x, y, "evenodd");
          if (ic(lo, la) && ic(lo - dx, la) && ic(lo + dx, la) && ic(lo, la - dy) && ic(lo, la + dy)) return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; }
        return null; });
      if (hedef) { await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
        const t = await p.evaluate(() => document.querySelector("#kart-icerik .k-su")?.textContent || "");
        denetle("gole dokununca kartta gol satiri", /Göl/.test(t) && /km²/.test(t), t.slice(0, 70));
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400); }
      else denetle("gole dokununca kartta gol satiri", false, "gol icinde nokta bulunamadi");
      // en buyuk nehrin ortasina dokununca kartta Nehir ve aylik Akis rejimi satiri (su/rejim.py)
      const nh = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B;
        const n = [...D.su.nehirler].sort((a, b) => b.Q - a.Q)[0]; if (!n.r) return null; const i = Math.floor(n.p.length / 4), lo = n.p[2*i], la = n.p[2*i+1];
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      if (nh) { await p.touchscreen.tap(nh.x, nh.y); await bekle(700);
        const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-su")].map(e => e.textContent).join(" | "));
        const cub = await p.evaluate(() => document.querySelectorAll("#kart-icerik .k-rejim .rejim i").length);
        denetle("nehre dokununca kartta aylik akis rejimi", /Nehir/.test(t) && /Akış/.test(t) && cub === 12, `${cub} cubuk; ${t.slice(0, 110)}`);
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400); }
    }
    // tektonik katman (veride tektonik.json varsa): Arazi > Levhalar #tekt
    // tuvaline levha, sinir ve volkan cizer; kartta Levha satiri; Yukseklik'e
    // donunce tuval bos
    if (await p.evaluate(() => !!window.__atlas.D.tk)) {
      const tkPiksel = () => p.evaluate(() => { const c = document.querySelector("#tekt"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      await p.evaluate(() => document.querySelector("[data-g=yeryuzu]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-arazimod=levha]").click());
      await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))); await bekle(300);
      const acik = await tkPiksel();
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B, lo = 12, la = 17.0;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
      const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-tk")].map(e => e.textContent).join(" | "));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-arazimod=yukseklik]").click());
      // yazilim GPU'da yeniden boyama gecikebilir: tuval bosalana kadar bekle (en cok 5 s)
      await p.waitForFunction(() => { const c = document.querySelector("#tekt"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        for (let i = 3; i < x.length; i += 4) if (x[i] > 30) return false; return true; }, null, { timeout: 5000 }).catch(() => {});
      const kapali = await tkPiksel();
      denetle("tektonik: levhalar, sinirlar ve volkanlar ciziliyor, kartta levha, yukseklikte bos",
        acik > 20000 && kapali === 0 && /Levha/.test(t), `acik ${acik}, kapali ${kapali} piksel; ${t.slice(0, 80)}`);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    }
    // bitki ortusu (veride bitki.json varsa): Arazi > Bitki ortusu #bitki
    // tuvaline biyom haritasi; kartta Bitki satiri; Yukseklik'e donunce bos
    if (await p.evaluate(() => !!document.querySelector("#bitki") && fetch("data/bitki.json").then(r => r.ok)).catch(() => false)) {
      const bkPiksel = () => p.evaluate(() => { const c = document.querySelector("#bitki"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      await p.evaluate(() => document.querySelector("[data-g=yeryuzu]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-arazimod=bitki]").click());
      await p.waitForFunction(() => { const c = document.querySelector("#bitki"); if (c.hidden || !c.width) return false; const x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30 && ++n > 50000) return true; return false; }, null, { timeout: 8000 }).catch(() => {});
      const acik = await bkPiksel();
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B, lo = 12, la = 17.0;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
      const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-bk")].map(e => e.textContent).join(" | "));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-arazimod=yukseklik]").click());
      await p.waitForFunction(() => document.querySelector("#bitki").hidden, null, { timeout: 5000 }).catch(() => {});
      const kapali = await bkPiksel();
      denetle("bitki ortusu: biyom haritasi ciziliyor, kartta bitki satiri, yukseklikte bos",
        acik > 50000 && kapali === 0 && /Bitki örtüsü/.test(t), `acik ${acik}, kapali ${kapali} piksel; ${t.slice(0, 80)}`);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    }
    // toprak turleri (veride toprak.json varsa): Arazi > Toprak #toprak
    // tuvaline uretim haritasi; kartta Yasanabilirlik satiri; Yukseklik'e donunce bos
    if (await p.evaluate(() => !!document.querySelector("#toprak") && fetch("data/toprak.json").then(r => r.ok)).catch(() => false)) {
      const tpPiksel = () => p.evaluate(() => { const c = document.querySelector("#toprak"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      await p.evaluate(() => document.querySelector("[data-g=yeryuzu]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-arazimod=toprak]").click());
      await p.waitForFunction(() => { const c = document.querySelector("#toprak"); if (c.hidden || !c.width) return false; const x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30 && ++n > 50000) return true; return false; }, null, { timeout: 8000 }).catch(() => {});
      const acik = await tpPiksel();
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B, lo = 12, la = 17.0;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
      const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-bk")].map(e => e.textContent).join(" | "));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-arazimod=yukseklik]").click());
      await p.waitForFunction(() => document.querySelector("#toprak").hidden, null, { timeout: 5000 }).catch(() => {});
      const kapali = await tpPiksel();
      denetle("toprak turleri: harita ciziliyor, kartta toprak satiri, yukseklikte bos",
        acik > 50000 && kapali === 0 && /Toprak/.test(t), `acik ${acik}, kapali ${kapali} piksel; ${t.slice(0, 80)}`);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    }
    // tarimsal verimlilik (veride tarim.json varsa): Arazi > Tarim #tarim
    // tuvaline harita; kartta Tarim satiri; sulamali/yagmur secenegi cizimi degistirir; Yukseklik'e donunce bos
    if (await p.evaluate(() => !!document.querySelector("#tarim") && fetch("data/tarim.json").then(r => r.ok)).catch(() => false)) {
      const trPiksel = () => p.evaluate(() => { const c = document.querySelector("#tarim"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      const trRenk = () => p.evaluate(() => { const c = document.querySelector("#tarim"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let t = 0; for (let i = 0; i < x.length; i += 4) if (x[i+3] > 30) t += x[i] + 2*x[i+1] + 3*x[i+2]; return t; });
      await p.evaluate(() => document.querySelector("[data-g=yeryuzu]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-arazimod=tarim]").click());
      await p.waitForFunction(() => { const c = document.querySelector("#tarim"); if (c.hidden || !c.width) return false; const x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30 && ++n > 50000) return true; return false; }, null, { timeout: 8000 }).catch(() => {});
      const acik = await trPiksel(), srenk = await trRenk();
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B, lo = 12, la = 17.0;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
      const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-bk")].map(e => e.textContent).join(" | "));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-arazimod=tarim]").click()); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-tarimsu=yagmur]")?.click()); await bekle(600);
      const ypx = await trPiksel(), yrenk = await trRenk(), ysec = await p.evaluate(() => document.querySelector("[data-tarimsu=yagmur]")?.getAttribute("aria-checked"));
      await p.evaluate(() => document.querySelector("[data-tarimsu=sulamali]")?.click()); await bekle(600);
      const ssec = await p.evaluate(() => document.querySelector("[data-tarimsu=sulamali]")?.getAttribute("aria-checked"));
      await p.evaluate(() => document.querySelector("[data-arazimod=yukseklik]").click());
      await p.waitForFunction(() => document.querySelector("#tarim").hidden, null, { timeout: 5000 }).catch(() => {});
      const kapali = await trPiksel();
      denetle("tarimsal verimlilik: harita ciziliyor, kartta Tarim satiri, yukseklikte bos",
        acik > 50000 && kapali === 0 && /Tarım/.test(t), `acik ${acik}, kapali ${kapali} piksel; ${t.slice(0, 80)}`);
      denetle("tarim: sulamali / yalniz yagmur secenegi cizimi ve secimi degistirir", ypx > 50000 && yrenk !== srenk && ysec === "true" && ssec === "true", `sulamali ${srenk}, yagmur ${yrenk}, yagmur secili ${ysec}, sulamali secili ${ssec}`);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250);
    }
    // hayvanlar (veride hayvan.json varsa): Yasam > Hayvanlar #hayvan; kartta Hayvanlar ve tipik
    // hayvanlar; Topluluklar / Tur zenginligi secenegi cizimi degistirir
    if (await p.evaluate(() => !!document.querySelector("[data-arazimod=hayvan]"))) {
      const hyRenk = () => p.evaluate(() => { const c = document.querySelector("#hayvan"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let t = 0, n = 0; for (let i = 0; i < x.length; i += 4) if (x[i+3] > 30) { t += x[i] + 2*x[i+1] + 3*x[i+2]; n++; } return [n, t]; });
      await p.evaluate(() => document.querySelector("[data-g=yasam]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-arazimod=hayvan]").click()); await bekle(1200);
      const [n1, r1] = await hyRenk();
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B, lo = 12, la = 17.0;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; });
      await p.touchscreen.tap(hedef.x, hedef.y); await bekle(700);
      const t = await p.evaluate(() => [...document.querySelectorAll("#kart-icerik .k-bk")].map(e => e.textContent).join(" | "));
      await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(400);
      await p.evaluate(() => document.querySelector("[data-arazimod=hayvan]").click()); await bekle(300);
      await p.evaluate(() => document.querySelector("[data-hayvanmod=zengin]").click()); await bekle(800);
      const [n2, r2] = await hyRenk(); const alt = await p.evaluate(() => document.querySelector("#altbaslik").textContent);
      await p.evaluate(() => document.querySelector("[data-hayvanmod=topluluk]").click()); await bekle(300);
      denetle("hayvanlar: topluluk haritasi, kartta tipik hayvanlar ve tur zenginligi, zenginlik secenegi",
        n1 > 50000 && n2 > 50000 && r1 !== r2 && /Hayvanlar/.test(t) && /Dünya'da tipik/.test(t) && /Tür zenginliği/.test(t) && /zenginliği/i.test(alt),
        `${n1}/${n2} piksel, ${alt}; ${t.slice(0, 120)}`);
      await p.evaluate(() => document.querySelector("[data-g=iklim]").click()); await bekle(250);
    }
    // bolumler ve cipler: Yasam'a gecince yalniz Yasam cipleri gorunur; Iklim'e donup Yasam'a
    // yeniden dokununca en son acilan katman (Toprak) gelir; Toplum ileride, pasif
    { await p.evaluate(() => document.querySelector("[data-arazimod=toprak]")?.click()); await bekle(300);
      await p.evaluate(() => document.querySelector("[data-g=iklim]").click()); await bekle(300);
      await p.evaluate(() => document.querySelector("[data-g=yasam]").click()); await bekle(400);
      const d = await p.evaluate(() => ({ gorunen: [...document.querySelectorAll("#cipler button")].filter(b => !b.hidden).map(b => b.textContent),
        secili: document.querySelector("#cipler button[aria-selected=true]")?.textContent, alt: document.querySelector("#altbaslik").textContent,
        toplum: document.querySelector("[data-g=toplum]").getAttribute("aria-disabled") }));
      await p.evaluate(() => document.querySelector("[data-g=toplum]").click()); await bekle(200);
      const hala = await p.evaluate(() => document.querySelector("#cipler button[aria-selected=true]")?.textContent);
      denetle("bolumler: Yasam ciplerini gosterir, son katmani hatirlar, Toplum pasif",
        d.gorunen.includes("Tarım") && !d.gorunen.includes("Sıcaklık") && d.secili === "Toprak" && /Toprak/.test(d.alt) && d.toplum === "true" && hala === "Toprak",
        JSON.stringify(d) + " toplumdan sonra " + hala);
      await p.evaluate(() => document.querySelector("[data-g=iklim]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-k=iklim]").click()); await bekle(250); }
    const kaynak = await p.evaluate(() => document.querySelectorAll("#kabartma-kaynak button").length);
    if (kaynak) { await p.evaluate(() => document.querySelector("[data-kaynak=gri]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-kaynak=editor]").click()); await bekle(250);
      await p.evaluate(() => document.querySelector("[data-kaynak=bir]")?.click()); }
    // Hakkinda: kunye ve tutarlilik ayar cekmecesinden ayri sayfada; kapaninca cekmece acik kalir
    { await p.evaluate(() => document.querySelector("#menu").click()); await bekle(350);
      await p.evaluate(() => document.querySelector("#hakkinda-ac").click()); await bekle(250);
      const h = await p.evaluate(() => ({ acik: !document.querySelector("#sayfa-hakkinda").hidden,
        denetim: document.querySelectorAll("#sayfa-hakkinda .denetim").length, kunye: document.querySelectorAll("#sayfa-hakkinda #kunye dt").length,
        cekmecede: !!document.querySelector("#sayfa-ayar #tutarlilik") }));
      await p.evaluate(() => document.querySelector("#sayfa-hakkinda [data-kapat]").click()); await bekle(200);
      const cek = await p.evaluate(() => !document.querySelector("#sayfa-ayar").hidden);
      await p.evaluate(() => document.querySelector("#sayfa-ayar [data-kapat]").click()); await bekle(200);
      denetle("Hakkinda sayfasi: kunye ve tutarlilik orada, kapaninca cekmeceye donulur",
        h.acik && h.denetim > 5 && h.kunye > 3 && !h.cekmecede && cek, JSON.stringify({...h, cek})); }
    denetle("katman, ay ve kabartma gecisleri hatasiz", hatalar.length === 0, hatalar.slice(0, 3).join(" | "));

    // pan siniri: cok yakinken uzaga surukleyince ekran bos okyanusa/verinin
    // disina kaymamali; ekranin ortasi kara kutusuna yakin kalmali (gece denetimi)
    await p.mouse.move(195, 420); for (let i = 0; i < 12; i++) await p.mouse.wheel(0, -400);
    await p.mouse.down(); await p.mouse.move(195 + 5000, 420 - 5000, { steps: 4 }); await p.mouse.up(); await bekle(300);
    const pan = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
      let kara = 0; for (let y = 140; y < 700; y += 10) for (let x = 5; x < 385; x += 10) {
        const gx = Math.floor((x - s.ox) / s.olcek), gy = Math.floor((y - s.oy) / s.olcek);
        if (gx >= 0 && gy >= 0 && gx < D.W && gy < D.H && D.land[gy * D.W + gx]) kara++; }
      return kara; });
    denetle("yakinken surukleyince kara ekranda kaliyor", pan > 0, `${pan} kara ornegi`);
    await p.click("#sigdir"); await bekle(250);

    // WebGL yoksa Canvas2D yedegi: telefonda GPU surucusu reddederse tek yol
    // bu; CI'da hic sinanmiyordu (gece denetimi)
    { const y = await ctx.newPage(), yh = [];
      y.on("pageerror", e => yh.push(e.message));
      await y.addInitScript(() => { const og = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (t, ...r) { return /webgl/.test(t) ? null : og.call(this, t, ...r); }; });
      await y.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
      const ac = await y.waitForFunction(() => document.querySelector("#yukleniyor").hidden, null, { timeout: 30000 }).then(() => true, () => false);
      const r = ac ? await y.evaluate(() => { const c = document.getElementById("gl"), x = c.getContext("2d"), n = new Set();
        for (let i = 0; i < 80; i++) n.add(x.getImageData(Math.floor(c.width * (0.1 + 0.8 * (i % 10 + 0.5) / 10)), Math.floor(c.height * (0.2 + 0.6 * (((i / 10) | 0) + 0.5) / 8)), 1, 1).data.join());
        return { webgl: window.__atlas.durum().webgl, renk: n.size }; }) : null;
      denetle("WebGL yokken Canvas2D ile ciziliyor", ac && r && !r.webgl && r.renk > 5 && yh.length === 0, r ? `${r.renk} farkli renk ${yh.join(" | ")}` : "acilmadi");
      await y.close(); }

    // telefon yan cevrilince dok sag sutunda, harita solda en az ekranin
    // yarisi (gece denetimi: alt dok haritaya ~97 px birakiyordu)
    { const y = await ctx.newPage(); await y.setViewportSize({ width: 844, height: 390 });
      await y.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
      await y.waitForFunction(() => document.querySelector("#yukleniyor").hidden, null, { timeout: 30000 });
      const d = await y.evaluate(() => { const r = document.getElementById("dok").getBoundingClientRect(); return { sol: r.left, ust: r.top, alt: r.bottom, h: innerHeight }; });
      denetle("yatay ekranda dok yan sutunda", d.ust < 1 && d.sol >= 422 && d.alt >= d.h - 1, JSON.stringify(d));
      await y.close(); }

    // "Guncellemeleri denetle" sunucuda yeni veri bulunca sayfayi yenilemeli ve
    // "Yeni veri yuklendi" demeli (gece denetimi: once sessizce yenileniyordu)
    { const g = await ctx.newPage();
      await g.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
      await g.waitForFunction(() => document.querySelector("#yukleniyor").hidden, null, { timeout: 30000 });
      const sahte = async r => { const y = await r.fetch(); const j = await y.json(); j.surum = "sinama0000"; await r.fulfill({ response: y, json: j }); };
      await ctx.route("**/data/atlas.json", sahte);
      await g.evaluate(() => document.getElementById("guncelle").click());
      const t = await g.waitForEvent("load", { timeout: 15000 })
        .then(() => g.waitForFunction(() => { const b = document.getElementById("bildirim"); return !b.hidden && /Yeni veri/.test(b.textContent) && b.textContent; }, null, { timeout: 8000 }))
        .then(h => h.jsonValue(), e => "yok: " + e.message.split("\n")[0]);
      await ctx.unroute("**/data/atlas.json", sahte);
      denetle("guncelleme denetimi yeni veride yeniler ve bildirir", /Yeni veri/.test(t), t);
      await g.close(); }

    // C tasarimi (c/, 3 Aralik): ayni veri, bastan yazilmis arayuz ve motor farklari (Yasam katmanlari
    // GL dokusu, gorunum onbellegi). Service worker kaydetmez.
    { const bc = await tarayici.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: "block" });
      const y = await bc.newPage(), ch = []; y.on("pageerror", e => ch.push(e.message));
      y.on("console", m => { if (m.type() === "error" && !/^Failed to load resource/.test(m.text())) ch.push(m.text()); });
      y.on("response", r => { if (r.status() >= 400 && !ISTEGE_BAGLI.test(r.url())) ch.push(`${r.status()} ${r.url()}`); });
      const yb = ms => y.waitForTimeout(ms);
      await y.goto(`http://127.0.0.1:${port}/c/`, { waitUntil: "load" });
      const ac = await y.waitForFunction(() => window.__atlas && document.querySelector("#yukleniyor").hidden, null, { timeout: 60000 }).then(() => true, () => false);
      denetle("C: aciliyor, WebGL", ac && await y.evaluate(() => window.__atlas.durum().webgl));
      if (ac) {
        const kad = t => y.evaluate(t => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === t).click(), t);
        const ekr = (lo, la) => y.evaluate(([lo, la]) => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B;
          return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; }, [lo, la]);
        // kara hedefi: OLC'nin kara hucresi (dokunus hucre merkezine)
        const hedefC = await y.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
          for (let i = 0; i < D.N; i += 97) if (D.land[i]) { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, yy = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
            let ic = true; for (const d of [-2, 2]) { if (!D.land[i + d] || !D.land[i + d * D.W]) ic = false; }
            if (ic && x > 60 && x < innerWidth - 60 && yy > 260 && yy < innerHeight - 260) return { x, y: yy, i }; } return null; });
        denetle("C: kadranda katmanlar, bolum sekmesi yok", await y.evaluate(() => document.querySelectorAll("#kadran button").length >= 7 && !document.querySelector("#sekmeler")));
        await kad("Sıcaklık"); await yb(400);
        const sc = await y.evaluate(() => ({ k: window.__atlas.durum().katman, z: !document.querySelector("#zaman").hidden, ad: document.querySelector("#hud-ad").textContent }));
        denetle("C: kadrandan Sicaklik, ay cetveli gorunur", sc.k === "sicaklik" && sc.z && sc.ad === "Sıcaklık", JSON.stringify(sc));
        { const r = await y.evaluate(() => { const b = document.querySelector('#cetvel [data-d="6"]').getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; });
          await y.touchscreen.tap(r.x, r.y); await yb(300); }
        const d6 = await y.evaluate(() => window.__atlas.durum().donem);
        await y.tap("#oynat"); await yb(2300); const o1 = await y.evaluate(() => window.__atlas.durum().donem);
        await y.tap("#oynat"); const o2 = await y.evaluate(() => window.__atlas.durum().donem); await yb(1300); const o3 = await y.evaluate(() => window.__atlas.durum().donem);
        denetle("C: cetvelde ay secimi, oynat ilerletir, durdur durdurur", d6 === 6 && o1 !== 6 && o2 === o3, `${d6} ${o1} ${o2} ${o3}`);
        if (hedefC) {
          await y.touchscreen.tap(hedefC.x, hedefC.y); await yb(500);
          const cg = await y.evaluate(() => ({ acik: !document.querySelector("#cagri").hidden, halka: !document.querySelector("#halka").hidden,
            t: document.querySelector("#cagri").textContent, sec: window.__atlas.durum().sec }));
          denetle("C: karaya dokununca halka ve cagri, acik katmanin degeri", cg.acik && cg.halka && /°C/.test(cg.t) && cg.sec !== null, cg.t.trim().slice(0, 60));
          await y.tap("#cagri .c-yazi"); await yb(600);
          const dt = await y.evaluate(() => ({ d: window.__atlas.durum().detay, ic: document.querySelector("#detay-ic").textContent, klim: !!document.querySelector("#detay .klimagram"),
            ust: document.querySelector("#detay").getBoundingClientRect().top, h: innerHeight }));
          denetle("C: cagriya dokununca ayrinti yarida, klimagram ve bolumler", dt.d === "yari" && dt.klim && /İklim/.test(dt.ic) && /Yaşam/.test(dt.ic) && dt.ust > dt.h * 0.3, `${dt.d} ust ${Math.round(dt.ust)}`);
          await y.evaluate(() => document.querySelector("#detay .tutamak").click()); await yb(500);
          const tm = await y.evaluate(() => window.__atlas.durum().detay);
          await y.goBack({ waitUntil: "commit" }).catch(() => {}); await yb(500);
          const gk = await y.evaluate(() => ({ d: window.__atlas.durum().detay, sec: window.__atlas.durum().sec }));
          denetle("C: tutamak tama acar, geri tusu ayrintiyi kapatir (secim kalir)", tm === "tam" && gk.d === null && gk.sec !== null, `${tm} ${JSON.stringify(gk)}`);
          // halka surukleme: buyutec acilir, birakinca secim degisir
          const s0 = await y.evaluate(() => window.__atlas.durum().sec);
          const h0 = await y.evaluate(() => { const r = document.querySelector("#halka").getBoundingClientRect(); return { x: r.x, y: r.y }; });
          const c = await bc.newCDPSession(y), tt = (type, x, yy) => c.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y: yy }] });
          await tt("touchStart", h0.x, h0.y); for (let k = 1; k <= 6; k++) { await tt("touchMove", h0.x + k * 6, h0.y + k * 4); await yb(30); }
          const buy = await y.evaluate(() => !document.querySelector("#buyutec").hidden); await tt("touchEnd"); await yb(300);
          const s1 = await y.evaluate(() => window.__atlas.durum().sec);
          denetle("C: halka suruklenince buyutec, birakinca yeni nokta", buy && s1 !== null && s1 !== s0, `buyutec ${buy}, ${s0} -> ${s1}`);
        } else denetle("C: kara hedefi bulundu", false);
        // Yasam: Bitki GL dokusuyla cizilir (Yukseklikten farkli piksel), cagri biyom adi verir
        if (await y.evaluate(() => !!document.querySelector("#kadran button") && [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Bitki"))) {
          await kad("Yükseklik"); await yb(300);
          const nk = await ekr(10, 40), pY = await y.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
          await kad("Bitki"); await y.waitForFunction(() => window.__atlas.durum().araziMod === "bitki", null, { timeout: 3000 }).catch(() => {}); await yb(2500);
          const pB = await y.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
          const fark = Math.abs(pY[0] - pB[0]) + Math.abs(pY[1] - pB[1]) + Math.abs(pY[2] - pB[2]);
          const biy = await y.evaluate(() => { const t = document.querySelector("#cagri b").textContent; return { t, var: Object.values(window.__atlas.D ? {} : {}).length, ad: t }; });
          denetle("C: Bitki katmani GL dokusuyla ciziliyor, cagri biyom adi", fark > 20 && biy.t.length > 2 && !/°C/.test(biy.t), `piksel ${pY} -> ${pB}, cagri ${biy.t}`);
          await kad("Köppen"); await yb(300);
        }
        // nehirler: ana kollar her olcekte yalniz 1. kademe; butun kollar dort kademe
        if (await y.evaluate(() => !!window.__atlas.D.su)) {
          await y.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
          const a0 = await y.evaluate(() => window.__atlas.su());
          await y.evaluate(() => { const h = document.querySelector("#harita"); for (let k = 0; k < 3; k++) h.dispatchEvent(new WheelEvent("wheel", { deltaY: -300, clientX: innerWidth / 2, clientY: innerHeight / 2, bubbles: true, cancelable: true })); });
          await yb(500); const a1 = await y.evaluate(() => ({ ...window.__atlas.su(), z: window.__atlas.durum().olcek }));
          await y.keyboard.press("0"); await yb(500);
          await y.tap("#ayar-ac"); await yb(450); await y.tap("[data-sukol=tum]"); await yb(400);
          const t0 = await y.evaluate(() => window.__atlas.su());
          await y.tap("[data-sukol=ana]"); await yb(200);
          denetle("C: nehir: ana kollar yakinlasinca da yalniz 1. kademe, butun kollar dort kademe",
            JSON.stringify(a0.kademe) === "[1]" && a1.kademe.every(k => k === 1) && t0.kademe.length === 4 && t0.kollar > a0.kollar, `ana ${JSON.stringify(a0)}, yakin ${JSON.stringify(a1)}, butun ${JSON.stringify(t0)}`);
          const kn = await y.evaluate(() => ({ kunye: document.querySelectorAll("#kunye dt").length, tut: document.querySelector("#tutarlilik-say").textContent }));
          denetle("C: ayarlar levhasi, kunye ve tutarlilik", kn.kunye > 3 && /\d+\/\d+/.test(kn.tut), JSON.stringify(kn));
          await y.evaluate(() => document.querySelector("#ayar-levha [data-kapat]").click()); await yb(300);
        }
        // denize dokununca deniz cagrisi
        { const dn = await y.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
            for (let i = 0; i < D.N; i += 13) if (!D.land[i]) { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, yy = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
              if (x > 40 && x < innerWidth - 40 && yy > 240 && yy < innerHeight - 220) { let ac = true; for (const d of [-3, 3]) if (D.land[i + d] || D.land[i + d * D.W]) ac = false; if (ac) return { x, y: yy }; } } return null; });
          if (dn) { await y.touchscreen.tap(dn.x, dn.y); await yb(450);
            denetle("C: denize dokununca deniz cagrisi", /Deniz/.test(await y.evaluate(() => document.querySelector("#cagri b").textContent))); } }
        // Koppen sinif listesi: dokununca yalniz o sinif
        await y.tap("#hud-katman"); await yb(450);
        await y.evaluate(() => document.querySelector("#sinif-listesi [data-sinif]").click()); await yb(300);
        const iz = await y.evaluate(() => ({ iz: window.__atlas.durum().izole, alt: document.querySelector("#hud-alt").textContent }));
        denetle("C: katman levhasindan sinif secimi haritada yalniz o sinif", !!iz.iz && /yalnız/.test(iz.alt), JSON.stringify(iz));
        // yatay: ayrinti sag tarafta yan panel
        await y.setViewportSize({ width: 844, height: 390 }); await yb(500);
        if (hedefC) { await y.keyboard.press("Escape"); await yb(200); await y.keyboard.press("Escape"); await yb(200);
          const nk = await ekr(10, 40); await y.touchscreen.tap(nk.x, nk.y); await yb(300);
          await y.evaluate(() => document.querySelector("#cagri").click()); await yb(500);
          const yn = await y.evaluate(() => { const r = document.querySelector("#detay").getBoundingClientRect(); return { sol: r.left, w: r.width, gw: innerWidth, d: window.__atlas.durum().detay }; });
          denetle("C: yatay ekranda ayrinti sagda yan panel", yn.d && yn.sol > yn.gw * 0.45 && yn.w < yn.gw * 0.55, JSON.stringify(yn)); }
      }
      denetle("C: sayfa hatasi yok", ch.length === 0, ch.join(" | "));
      await bc.close(); }

    // cevrimdisi: service worker her seyi onbellege almis olmali
    await p.evaluate(() => navigator.serviceWorker.ready); await bekle(2500);
    // Gercek kesinti: tarayicinin cevrimdisi taklidi yeniden baslayan service
    // worker'a uygulanmiyor (olculdu: reload sonrasi SW sunucuya ulasti, var
    // olmayan dosyaya 404 dondu); bu denetim ag acikken geciyordu. Sunucu da
    // kapatilir.
    await ctx.setOffline(true);
    srv.close(); srv.closeAllConnections?.(); kapali = true;
    await p.reload({ waitUntil: "load" }).catch(() => {});
    const cd = await p.waitForFunction(() => document.querySelector("#yukleniyor").hidden, null, { timeout: 20000 }).then(() => true, () => false);
    const ag = await p.evaluate(async () => { try { await fetch("data/yok_" + Date.now() + ".json"); return "acik"; } catch (_) { return "kapali"; } }).catch(() => "?");
    if (ag !== "kapali") console.log("UYARI: cevrimdisi denetiminde ag hala " + ag);
    denetle("internetsiz aciliyor", cd);
    // internetsizken "Guncellemeleri denetle" onbellekteki surumu "Guncel" diye
    // sunmamali (gece denetimi: service worker sessizce onbellege dusuyordu)
    if (cd) {
      const gm = await p.evaluate(async () => { const b = document.getElementById("bildirim"), g = [];
        new MutationObserver(() => g.push(b.textContent)).observe(b, { childList: true, characterData: true, subtree: true });
        document.getElementById("guncelle").click(); await new Promise(r => setTimeout(r, 2500)); return g; });
      denetle("internetsizken guncelleme denetimi 'Guncel' demiyor", gm.length > 0 && !gm.some(t => /Güncel ·/.test(t)), JSON.stringify(gm));
    }
    await ctx.setOffline(false);
  } catch (e) {
    denetle("beklenmeyen hata", false, e.message.split("\n")[0]);
  }
  await tarayici.close(); if (!kapali) srv.close();
  const dusen = sonuclar.filter(s => !s.gecti).length;
  console.log(dusen ? `\n${dusen} denetim DUSTU` : `\n${sonuclar.length}/${sonuclar.length} gecti`);
  process.exit(dusen ? 1 : 0);
})();
