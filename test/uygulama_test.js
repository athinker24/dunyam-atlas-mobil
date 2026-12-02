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

    // ikinci tasarim (b/, 2 Aralik gecesi): ayni app.js, baska yerlesim. Katman tek listeden
    // secilir, ay seridinde oynat dugmesi, kart sekmesiz tek kaydirma. Service worker kaydetmez.
    { const bc = await tarayici.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, serviceWorkers: "block" });
      const y = await bc.newPage(), bh = []; y.on("pageerror", e => bh.push(e.message));
      y.on("response", r => { if (r.status() >= 400 && !ISTEGE_BAGLI.test(r.url())) bh.push(`${r.status()} ${r.url()}`); });
      await y.goto(`http://127.0.0.1:${port}/b/`, { waitUntil: "load" });
      const ac = await y.waitForFunction(() => document.querySelector("#yukleniyor").hidden && window.__atlas, null, { timeout: 60000 }).then(() => true, () => false);
      denetle("B: aciliyor, WebGL, service worker yok", ac && await y.evaluate(() => window.__atlas.durum().webgl && window.TASARIM === "b"));
      if (ac) {
        denetle("B: bolum sekmeleri ve cipler gizli", await y.evaluate(() => getComputedStyle(document.querySelector("#sekmeler")).display === "none" && getComputedStyle(document.querySelector("#cipler")).display === "none"));
        await y.tap("#b-katmanlar-dugme"); await y.waitForTimeout(300);
        const ls = await y.evaluate(() => ({ acik: !document.querySelector("#b-katmanlar").hidden, n: document.querySelectorAll(".b-satir").length,
          sec: document.querySelector('.b-satir[aria-pressed="true"]')?.textContent || "" }));
        denetle("B: katman listesi aciliyor, Koppen secili", ls.acik && ls.n >= 5 && /Köppen/.test(ls.sec), JSON.stringify(ls));
        await y.evaluate(() => [...document.querySelectorAll(".b-satir")].find(b => /Sıcaklık/.test(b.textContent)).click()); await y.waitForTimeout(400);
        const sc = await y.evaluate(() => ({ k: window.__atlas.durum().katman, kapali: document.querySelector("#b-katmanlar").hidden,
          zaman: getComputedStyle(document.querySelector("#b-zaman")).display !== "none", bas: document.querySelector("#altbaslik").textContent }));
        denetle("B: listeden Sicaklik aciliyor, zaman cubugu gorunur", sc.k === "sicaklik" && sc.kapali && sc.zaman && /Sıcaklık/.test(sc.bas), JSON.stringify(sc));
        await y.tap("#b-oynat"); await y.waitForTimeout(2700);
        const d1 = await y.evaluate(() => window.__atlas.durum().donem); await y.tap("#b-oynat");
        const d2 = await y.evaluate(() => window.__atlas.durum().donem); await y.waitForTimeout(1500);
        const d3 = await y.evaluate(() => window.__atlas.durum().donem);
        denetle("B: oynat aylari ilerletiyor, durdur durduruyor", d1 >= 1 && d2 === d3, `${d1} ${d2} ${d3}`);
        const hd = await y.evaluate(OLC);
        if (hd.hedef) { await y.touchscreen.tap(hd.hedef.x, hd.hedef.y); await y.waitForTimeout(700);
          const kb = await y.evaluate(() => ({ acik: !document.querySelector("#kart").hidden,
            gorunen: [...document.querySelectorAll("#kart .k-bolme")].filter(b => getComputedStyle(b).display !== "none").length,
            hepsi: document.querySelectorAll("#kart .k-bolme").length, sekme: getComputedStyle(document.querySelector("#kart .k-sekmeler") || document.body).display }));
          denetle("B: kart sekmesiz, butun bolmeler alt alta", kb.acik && kb.hepsi >= 2 && kb.gorunen === kb.hepsi && kb.sekme === "none", JSON.stringify(kb)); }
        else denetle("B: kart icin kara hedefi bulundu", false);
      }
      denetle("B: sayfa hatasi yok", bh.length === 0, bh.join(" | "));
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
