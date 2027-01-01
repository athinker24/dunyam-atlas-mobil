// Uygulamanin tarayici testi. GitHub Actions'ta (uygulama.yml, veri.yml) ve
// elle kosar:
//
//     npm install --no-save playwright && npx playwright install chromium
//     node test/uygulama_test.js [klasor]        # varsayilan: repo koku
//     sh yayinla.sh && node test/uygulama_test.js site   # CI boyle (yayinlanan kume)
//     CHROMIUM_YOLU=/yol/chrome node ...          # hazir Chromium (indirmeden)
//
// Neden var: hatalar elle cekilen ekran goruntulerinden kacip telefonda bulunuyordu.
// 3 Aralik'tan beri arayuz C tasarimi (kadran, cagri balonu, ayrinti karti, levhalar);
// denetimler onun akislarini ve onceki arayuzden kalan temel denetimleri (okyanus koyu,
// katmanlar cizilir, WebGL yedegi, guncelleme, cevrimdisi) kapsar. Olcumler ekran
// goruntusunden degil WebGL tamponundan (__atlas.piksel: cizimle ayni karede okunur;
// tampon korunmuyor).
// Sayilar ASAGIDA; esikler bilerek genis, amac bozulmayi yakalamak.
"use strict";
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const KOK = path.resolve(process.argv[2] || path.join(__dirname, ".."));
const TUR = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json",
  ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".webmanifest": "application/manifest+json" };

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

// sayfa icinde: kara/okyanus hucre merkezlerini ekranda ornekle, parlakligi WebGL tamponundan oku
const OLC = async () => {
  const A = window.__atlas, D = A.D, s = A.durum(), cv = document.getElementById("gl");
  const ic = (i, r) => { const x = i % D.W, y = (i / D.W) | 0; for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= D.W || yy >= D.H) return false;
    if (D.land[yy * D.W + xx] !== D.land[i]) return false; } return true; };
  const ust = document.getElementById("hud").getBoundingClientRect().bottom, alt = document.getElementById("alt").getBoundingClientRect().top;
  const nokta = i => { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, y = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
    return (x < 2 || x > cv.clientWidth - 2 || y < ust + 4 || y > alt - 4) ? null : { x, y, i }; };
  const kara = [], deniz = [], adim = Math.max(1, Math.floor(D.N / 5000)) | 1;
  for (let i = 0; i < D.N && (kara.length < 300 || deniz.length < 300); i += adim) {
    if (D.land[i] ? kara.length >= 300 : deniz.length >= 300) continue;
    if (!ic(i, D.land[i] ? 2 : 6)) continue; const q = nokta(i); if (q) (D.land[i] ? kara : deniz).push(q); }
  const oku = async a => (await Promise.all(a.map(q => A.piksel(q.x, q.y)))).map(px => 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]);
  const [k, d] = await Promise.all([oku(kara), oku(deniz)]);
  const ort = a => a.reduce((p, c) => p + c, 0) / Math.max(a.length, 1);
  return { kara: ort(k), deniz: ort(d), nk: k.length, nd: d.length };
};
// ekranda 10x8 izgarada kac farkli renk (katman cizildi mi)
const RENK = async () => { const A = window.__atlas, a = [];
  for (let i = 0; i < 80; i++) a.push(A.piksel(innerWidth * (0.1 + 0.8 * (i % 10 + 0.5) / 10), innerHeight * (0.3 + 0.4 * (((i / 10) | 0) + 0.5) / 8)));
  return new Set((await Promise.all(a)).map(x => x.join())).size; };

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
    await p.waitForFunction(() => window.__atlas && document.querySelector("#yukleniyor").hidden, null, { timeout: 60000 });
    const d0 = await p.evaluate(() => window.__atlas.durum());
    denetle("acilis", true);
    await bekle(1500);
    denetle("ilk acilista tek yukleme", yukleme === 1, `${yukleme} yukleme`);
    denetle("WebGL ile ciziliyor", d0.webgl);
    const yum = await p.evaluate(OLC), f = v => v.toFixed(1);
    denetle("orneklem yeterli", yum.nk > 50 && yum.nd > 50, `kara ${yum.nk}, okyanus ${yum.nd}`);
    // okyanus zemini ~#0b141a..#11232c (parlaklik ~18-30); sinif rengi 90+
    denetle("okyanus koyu", yum.deniz < 50, `parlaklik ${f(yum.deniz)}`);
    denetle("kara okyanustan belirgin", yum.kara > yum.deniz + 40, `kara ${f(yum.kara)}`);

      const kad = t => p.evaluate(t => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === t).click(), t);
      const ekr = (lo, la) => p.evaluate(([lo, la]) => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B;
        return { x: s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y: s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek }; }, [lo, la]);
      // kara hedefi: OLC'nin kara hucresi (dokunus hucre merkezine)
      const hedefC = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
        for (let i = 0; i < D.N; i += 97) if (D.land[i]) { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, yy = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
          let ic = true; for (const d of [-2, 2]) { if (!D.land[i + d] || !D.land[i + d * D.W]) ic = false; }
          if (ic && x > 60 && x < innerWidth - 60 && yy > 260 && yy < innerHeight - 260) return { x, y: yy, i }; } return null; });
      denetle("kadranda katmanlar, bolum sekmesi yok", await p.evaluate(() => document.querySelectorAll("#kadran button").length >= 7 && !document.querySelector("#sekmeler")));
      await kad("Sıcaklık"); await bekle(400);
      const sc = await p.evaluate(() => ({ k: window.__atlas.durum().katman, z: !document.querySelector("#zaman").hidden, ad: document.querySelector("#hud-ad").textContent }));
      denetle("kadrandan Sicaklik, ay cetveli gorunur", sc.k === "sicaklik" && sc.z && sc.ad === "Sıcaklık", JSON.stringify(sc));
      { const r = await p.evaluate(() => { const b = document.querySelector('#cetvel [data-d="6"]').getBoundingClientRect(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; });
        await p.touchscreen.tap(r.x, r.y); await bekle(300); }
      const d6 = await p.evaluate(() => window.__atlas.durum().donem);
      await p.tap("#oynat"); await bekle(2300); const o1 = await p.evaluate(() => window.__atlas.durum().donem);
      await p.tap("#oynat"); const o2 = await p.evaluate(() => window.__atlas.durum().donem); await bekle(1300); const o3 = await p.evaluate(() => window.__atlas.durum().donem);
      denetle("cetvelde ay secimi, oynat ilerletir, durdur durdurur", d6 === 6 && o1 !== 6 && o2 === o3, `${d6} ${o1} ${o2} ${o3}`);
      if (hedefC) {
        await p.touchscreen.tap(hedefC.x, hedefC.y); await bekle(500);
        const cg = await p.evaluate(() => ({ acik: !document.querySelector("#cagri").hidden, halka: !document.querySelector("#halka").hidden,
          t: document.querySelector("#cagri").textContent, sec: window.__atlas.durum().sec }));
        denetle("karaya dokununca halka ve cagri, acik katmanin degeri", cg.acik && cg.halka && /°C/.test(cg.t) && cg.sec !== null, cg.t.trim().slice(0, 60));
        // gorsel iscisi (28 Aralik): kart verisi ve katman dizisi, gorselin kendisiyle piksel piksel ayni
        const gi = await p.evaluate(async () => { const A = window.__atlas, son = performance.now() + 20000, r = {isci: A.isciVar, n: 0, fark: 0, dizi: 0}; const bek = ms => new Promise(o => setTimeout(o, ms));
          const oku = async (ad, w, h) => { const im = new Image(); im.src = `data/${ad}.png`; await im.decode(); const c = document.createElement("canvas"); c.width = w || im.naturalWidth; c.height = h || im.naturalHeight; const g = c.getContext("2d", { willReadFrequently: true }); g.imageSmoothingEnabled = false; g.drawImage(im, 0, 0, c.width, c.height); return { d: new Uint32Array(g.getImageData(0, 0, c.width, c.height).data.buffer), w: c.width, h: c.height }; };
          for (const ad of ["kaya_veri", "tehlike_veri2", "tarim_veri"]) { let v; while (!(v = A.veri(ad)) && performance.now() < son) await bek(100); if (!v || !v.oku) { r.fark = -1; return r; }
            const k = await oku(ad); if (k.w !== v.naturalWidth || k.h !== v.naturalHeight) r.fark++;
            for (let i = 0; i < k.d.length; i += 37) { const q = v.oku(i % k.w, i / k.w), a = k.d[i]; r.n++; if (q[0] !== (a & 255) || q[1] !== ((a >> 8) & 255) || q[2] !== ((a >> 16) & 255) || q[3] !== 255) r.fark++; } }
          let b; while (!(b = A.kat("bitki")) && performance.now() < son) await bek(100); if (!b) { r.dizi = -1; return r; }
          const k = await oku("bitki", b.w, b.h); for (let i = 0; i < k.d.length; i += 37) { const a = k.d[i], q = b.v[i] * 4, bos = (a >>> 24) < 128; r.n++; if (bos ? b.v[i] !== 0 : b.pal[q] !== (a & 255) || b.pal[q+1] !== ((a >> 8) & 255) || b.pal[q+2] !== ((a >> 16) & 255)) r.dizi++; }
          return r; });
        denetle("gorsel iscisi: kart verisi ve katman dizisi gorselle ayni", gi.isci && gi.n > 400000 && gi.fark === 0 && gi.dizi === 0, JSON.stringify(gi));
        // takilmasiz acilis (28 Aralik): icerik basmadan once hazir, basinca yeniden yazilmaz
        // once kart verisinin hepsi gelsin: gelen her gorsel kapali karti da yeniler (yavas makinede denetimin ortasina denk geliyordu)
        await p.waitForFunction(() => ["bitki_veri", "toprak_veri", "kaya_veri", "tehlike_veri", "tehlike_veri2", "maden_veri", "gorunum_veri", "tarim_veri", "hayvan_veri"].every(a => window.__atlas.veri(a)), null, { timeout: 30000 }).catch(() => {}); await bekle(500);
        const hz = await p.waitForFunction(() => { const d = document.querySelector("#detay"), b = document.querySelector("#detay-ic .d-bas"); return d.hidden && d.inert && d.classList.contains("hazir") && b && (b.dataset.iz = "1"); }, null, { timeout: 4000 }).then(() => true, () => false);
        await p.tap("#cagri .c-yazi"); await bekle(600);
        const iz = await p.evaluate(() => { const d = document.querySelector("#detay"); return { ayni: document.querySelector("#detay-ic .d-bas").dataset.iz === "1", acik: !d.hidden && !d.inert }; });
        denetle("ayrinti balona basmadan once hazir, basinca yeniden kurulmuyor", hz && iz.ayni && iz.acik, `${hz} ${JSON.stringify(iz)}`);
        const dt = await p.evaluate(() => ({ d: window.__atlas.durum().detay, ic: document.querySelector("#detay-ic").textContent, klim: !!document.querySelector("#detay .klimagram"),
          ust: document.querySelector("#detay").getBoundingClientRect().top, h: innerHeight }));
        denetle("cagriya dokununca ayrinti yarida, klimagram ve bolumler", dt.d === "yari" && dt.klim && /İklim/.test(dt.ic) && /Yaşam/.test(dt.ic) && dt.ust > dt.h * 0.3, `${dt.d} ust ${Math.round(dt.ust)}`);
        await p.evaluate(() => document.querySelector("#detay .tutamak").click()); await bekle(500);
        const tm = await p.evaluate(() => window.__atlas.durum().detay);
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(500);
        const gk = await p.evaluate(() => ({ d: window.__atlas.durum().detay, sec: window.__atlas.durum().sec }));
        denetle("tutamak tama acar, geri tusu ayrintiyi kapatir (secim kalir)", tm === "tam" && gk.d === null && gk.sec !== null, `${tm} ${JSON.stringify(gk)}`);
        // halka surukleme: buyutec acilir, birakinca secim degisir
        const s0 = await p.evaluate(() => window.__atlas.durum().sec);
        const h0 = await p.evaluate(() => { const r = document.querySelector("#halka").getBoundingClientRect(); return { x: r.x, y: r.y }; });
        const c = await ctx.newCDPSession(p), tt = (type, x, yy) => c.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y: yy }] });
        await tt("touchStart", h0.x, h0.y); for (let k = 1; k <= 6; k++) { await tt("touchMove", h0.x + k * 6, h0.y + k * 4); await bekle(30); }
        const buy = await p.evaluate(() => !document.querySelector("#buyutec").hidden); await tt("touchEnd"); await bekle(300);
        const s1 = await p.evaluate(() => window.__atlas.durum().sec);
        denetle("halka suruklenince buyutec, birakinca yeni nokta", buy && s1 !== null && s1 !== s0, `buyutec ${buy}, ${s0} -> ${s1}`);
      } else denetle("kara hedefi bulundu", false);
      // Yasam: Bitki GL dokusuyla cizilir (Yukseklikten farkli piksel), cagri biyom adi verir
      if (await p.evaluate(() => !!document.querySelector("#kadran button") && [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Bitki"))) {
        await kad("Yükseklik"); await bekle(300);
        const nk = await ekr(10, 40), pY = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        await kad("Bitki"); await p.waitForFunction(() => window.__atlas.durum().araziMod === "bitki", null, { timeout: 3000 }).catch(() => {}); await bekle(2500);
        const pB = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        const fark = Math.abs(pY[0] - pB[0]) + Math.abs(pY[1] - pB[1]) + Math.abs(pY[2] - pB[2]);
        const biy = await p.evaluate(() => { const t = document.querySelector("#cagri b").textContent; return { t, var: Object.values(window.__atlas.D ? {} : {}).length, ad: t }; });
        denetle("Bitki katmani GL dokusuyla ciziliyor, cagri biyom adi", fark > 20 && biy.t.length > 2 && !/°C/.test(biy.t), `piksel ${pY} -> ${pB}, cagri ${biy.t}`);
        // Biyom (varsayilan) / Ortu yapisi (9 Aralik): lejantta iki dugme; yapi secilince alt satir ve lejant yapi siniflari
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const varBY = await p.evaluate(() => !!document.querySelector('[data-bitkimod="yapi"]'));
        if (varBY) { await p.evaluate(() => document.querySelector('[data-bitkimod="yapi"]').click()); await bekle(2000); }
        const by = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, sin: /Kapalı orman/.test(document.querySelector("#aciklama").textContent) }));
        if (varBY) { await p.evaluate(() => document.querySelector('[data-bitkimod="biyom"]').click()); await bekle(400); }
        await p.keyboard.press("Escape"); await bekle(300);
        denetle("Bitki: Ortu yapisi seceneginde yapi siniflari", varBY && /örtü yapısı/.test(by.alt) && by.sin, JSON.stringify(by));
        await kad("Köppen"); await bekle(300);
      }
      // Gorunum (9 Aralik): GL dokusuyla cizilir; cagri tur adi ve "... gibi", lejantta turler, kartta Gorunum satiri
      if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Görünüm"))) {
        await kad("Yükseklik"); await bekle(300);
        const nk = await ekr(10, 40), pY = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        await kad("Görünüm"); await p.waitForFunction(() => window.__atlas.durum().araziMod === "gorunum", null, { timeout: 3000 }).catch(() => {}); await bekle(2500);
        const pG = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        const fark = Math.abs(pY[0] - pG[0]) + Math.abs(pY[1] - pG[1]) + Math.abs(pY[2] - pG[2]);
        const gj = await p.evaluate(() => fetch("data/gorunum.json").then(r => r.json()));
        // ince ızgaranın kutusu içinde bir noktaya dokun (testin başta seçtiği kara hücresi kutunun dışında kalabiliyor)
        await p.touchscreen.tap(nk.x, nk.y); await bekle(2500);
        const t = await p.evaluate(() => document.querySelector("#cagri").textContent);
        const tur = Object.values(gj.turler).some(g => t.includes(g.ad)) && (!gj.dogal || gj.dogal.some(g => t.includes(g.ad)));
        // ayrıntı kartında Görünüm satırı ve bileşenleri (yer şekli, örtü, zemin)
        await p.tap("#cagri .c-yazi"); await bekle(800);
        const gk = await p.evaluate(() => document.querySelector("#detay-ic").textContent);
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(500);
        denetle("ayrinti kartinda Gorunum satiri ve bilesenleri", /Görünüm/.test(gk) && /Bileşenler: yer şekli/.test(gk), gk.slice(gk.indexOf("Görünüm"), gk.indexOf("Görünüm") + 160));
        // uzak ölçek (9 Aralık): kıta ölçeğinde genel harita (benekler temizlenmiş), lejant her ölçekte bütün türler
        await p.evaluate(() => document.querySelector("#ortala").click()); await bekle(1500);
        const pU = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]); await bekle(1500);
        const dU = await p.evaluate(() => window.__atlas.durum());
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const lejU = await p.evaluate(() => ({ n: document.querySelectorAll("#aciklama .bk-not span").length, t: document.querySelector("#aciklama").textContent }));
        await p.keyboard.press("Escape"); await bekle(300);
        await p.evaluate(() => { const h = document.querySelector("#harita"); for (let k = 0; k < 3; k++) h.dispatchEvent(new WheelEvent("wheel", { deltaY: -300, clientX: innerWidth / 2, clientY: innerHeight / 2, bubbles: true, cancelable: true })); });
        await bekle(1500);
        const dY = await p.evaluate(() => window.__atlas.durum());
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const lej = await p.evaluate(() => document.querySelectorAll("#aciklama .bk-not span").length);  // bütün türler (kaydırılabilir)
        await p.keyboard.press("Escape"); await bekle(300);
        // Görünüm doğal renk portresi (9 Aralık): lejant ana örtüler (doğal lejant), çağrı ve kart yine türü yazar
        denetle("Gorunum portresi GL dokusuyla ciziliyor, cagri ortu ve tur adi, lejantta dogal ortuler", fark > 20 && tur && lej >= 6 && lej <= 12 && /karışımı/.test(lejU.t), `piksel ${pY} -> ${pG}, cagri ${t.trim().slice(0, 70)}, lejant ${lej}`);
        denetle("Uzak olcek: Gorunum portresinin genel haritasi yok, uzak ve yakin lejant ayni", dU.genel === null && dU.uzak && !dY.uzak && lejU.n === lej && pU[3] > 0,
          JSON.stringify({ uzak: dU.genel, lejant: lejU.n, yakin: dY.uzak, tur: lej }));
        // ayrıntılı seçenek (10 Aralık): Türler seçilince harita değişir, lejantta türler, çağrı tür adı
        const pD = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const tvar = await p.evaluate(() => { const b = document.querySelector("[data-gorunummod=tur]"); if (b) b.click(); return !!b; }); await bekle(3000);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const tl = await p.evaluate(() => ({ n: document.querySelectorAll("#aciklama .lj-s").length, alt: document.querySelector("#hud-alt").textContent }));
        await p.keyboard.press("Escape"); await bekle(300);
        const pT = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        await p.touchscreen.tap(nk.x, nk.y); await bekle(1500);
        const tc = await p.evaluate(() => document.querySelector("#cagri").textContent);
        const ft = Math.abs(pD[0] - pT[0]) + Math.abs(pD[1] - pT[1]) + Math.abs(pD[2] - pT[2]);
        denetle("Gorunum Turler secenegi: harita degisir, lejantta turler, cagri tur adi", tvar && ft > 0 && tl.n >= 30 && /türleri/.test(tl.alt) && Object.values(gj.turler).some(g => tc.includes(g.ad)),
          JSON.stringify({ tvar, ft, lej: tl.n, alt: tl.alt, cagri: tc.trim().slice(0, 50) }));
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        await p.evaluate(() => { const b = document.querySelector("[data-gorunummod=dogal]"); if (b) b.click(); }); await bekle(500);
        await p.keyboard.press("Escape"); await bekle(300);
        await kad("Köppen"); await bekle(300);
      }
      // Dogal tehlikeler (19 Aralik): birlesik harita, iki satirli secici (Birlesik | Yer | Su | Hava), kartta bolum
      if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Tehlike"))) {
        await kad("Yükseklik"); await bekle(300);
        const nt = await ekr(10, 40), tY = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nt.x, nt.y]);
        await kad("Tehlike"); await p.waitForFunction(() => window.__atlas.durum().araziMod === "tehlike", null, { timeout: 3000 }).catch(() => {}); await bekle(3000);
        const tB = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nt.x, nt.y]);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const l0 = await p.evaluate(() => ({ g: document.querySelectorAll("[data-thgrup]").length, t: document.querySelectorAll("[data-thmod]").length, alt: document.querySelector("#hud-alt").textContent }));
        await p.evaluate(() => document.querySelector('[data-thgrup="su"]').click()); await bekle(500);
        const l1 = await p.evaluate(() => ({ t: [...document.querySelectorAll("[data-thmod]")].map(b => b.textContent).join(","), alt: document.querySelector("#hud-alt").textContent }));
        // yatak değiştirme (23 Aralık): nehirler sınıf renginde; kapalı su katmanında da çizilir
        await p.evaluate(() => document.querySelector('[data-thmod="yatak"]').click()); await bekle(1500);
        const l2 = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, not: document.querySelector(".bk-not").textContent,
          y: window.__atlas.D.su.nehirler.filter(n => n.y && n.y.length === n.q.length).length, n: window.__atlas.D.su.nehirler.length,
          ust: Math.max(...window.__atlas.D.su.nehirler.map(n => Math.max(...n.y)))  }));
        denetle("Tehlike > Su > Yatak: her nehir noktasinin sinifi var, lejant dort sinif", l2.y === l2.n && l2.ust < 64 && l2.ust >= 48 && /yatak değiştirme/.test(l2.alt) && /Çok yüksek.*Yüksek.*Seyrek.*Kararlı/.test(l2.not), JSON.stringify(l2));
        await p.evaluate(() => document.querySelector('[data-thgrup="birlesik"]').click()); await bekle(300);
        await p.keyboard.press("Escape"); await bekle(300);
        const fark = Math.abs(tY[0] - tB[0]) + Math.abs(tY[1] - tB[1]) + Math.abs(tY[2] - tB[2]);
        denetle("Tehlike: birlesik harita ciziliyor, dort grup, Su grubunda Taskin ve Sel", fark > 20 && l0.g === 4 && l0.t === 0 && /en yüksek/.test(l0.alt) && l1.t === "Taşkın,Sel,Yatak" && /taşkını/.test(l1.alt),
          JSON.stringify({ fark, l0, l1 }));
        await p.mouse.click(nt.x, nt.y); await bekle(1500); await p.mouse.click(nt.x, nt.y); await bekle(1200);
        await p.tap("#cagri .c-yazi").catch(() => {}); await bekle(800);
        const tk = await p.evaluate(() => document.querySelector("#detay-ic").textContent);
        denetle("ayrinti kartinda Dogal tehlikeler bolumu", /Doğal tehlikeler/.test(tk), tk.slice(tk.indexOf("Doğal tehlikeler"), tk.indexOf("Doğal tehlikeler") + 80));
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(500);
      }
      // Ulasim (20 Aralik): Python denetim sureleri ile tarayicidaki Dijkstra ayni
      if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Ulaşım"))) {
        await p.keyboard.press("Escape"); await bekle(300);
        await p.evaluate(() => { const k = document.querySelector("#cagri .c-kapat"); if (k && !document.querySelector("#cagri").hidden) k.click(); }); await bekle(300);
        await kad("Ulaşım"); await p.waitForFunction(() => window.__atlas.ulasim.hazir(), null, { timeout: 20000 }).catch(() => {});
        const den = await p.evaluate(() => fetch("data/ulasim.json").then(r => r.json()).then(J => J.denetim));
        const gr = {}; for (const d of den) (gr[d.arac + "|" + d.ay + "|" + d.kaynak] ||= []).push(d);
        let enFark = 0;
        for (const [k, l] of Object.entries(gr)) { const [arac, ay, kaynak] = k.split("|");
          const r = await p.evaluate(([a, y, s, h]) => window.__atlas.ulasim.sure(a, +y, +s, h), [arac, ay, kaynak, l.map(d => d.hedef)]);
          l.forEach((d, j) => { enFark = Math.max(enFark, Math.abs(r[j] - d.gun) / Math.max(d.gun, 1e-9)); }); }
        denetle("Ulasim: tarayici sureleri ureticinin denetim sureleriyle ayni", den.length >= 16 && enFark < 1e-4, `${den.length} sure, en buyuk goreli fark ${enFark.toExponential(1)}`);
        // Tekne (21 Aralik, sahibi "C: Nehirde kal", "Evet, göster"): karadaki yolun nedeni ayakta yazar; kapali kesim sayisi aya gore
        const tn = await p.evaluate(() => { const U = window.__atlas.ulasim, a = U.hucre(13.72, 53.28), b = U.hucre(11.6, 48.03), n = U.rota("su", 3, a, b), g = U.rota("su", 7, a, b);
          return {nis: Math.round(n.gun), agu: Math.round(g.gun), donuk: Math.round(n.neden.donuk || 0), kNis: U.kapali(3), kAgu: U.kapali(7)}; });
        denetle("Ulasim: tekne karada nedeni tutar, Nisan'da donuk nehir, kapali kesim Agustos'ta az", tn.donuk > 50 && tn.nis > tn.agu && tn.kNis > tn.kAgu && tn.kAgu > 0, JSON.stringify(tn));
        // Rota (21 Aralik, sahibi "D: Bant yok"): dokunus nokta koyar (balon ve kart acilmaz), yol noktadan noktaya; alttaki kartta
        // toplam, Geri al, Temizle; noktaya yeniden dokunmak kaldirir; ay cetveli ulasimin ayini secer
        const ks = [[10, 40], ...[3, 5, 7, 9, 2, 4, 11, 13].flatMap(d => [[10 + d, 40], [10 + d, 38], [10 + d, 42], [10 - d, 40]])];
        const kp = []; for (const [lo, la] of ks) { if (kp.length >= 3) break; if (await p.evaluate(([lo, la]) => window.__atlas.ulasim.sinif(lo, la), [lo, la]) < 2) continue;
          const e = await ekr(lo, la); if (kp.every(q => Math.hypot(q.e.x - e.x, q.e.y - e.y) > 60)) kp.push({ L: [lo, la], e }); }
        const tik = async q => { await p.mouse.click(q.e.x, q.e.y); await bekle(450); };
        const kart = () => p.evaluate(() => ({ g: !document.querySelector("#ul-kart").hidden, t: document.querySelector("#ul-kart").textContent.replace(/\s+/g, " "),
          n: window.__atlas.ulasim.noktalar(), T: window.__atlas.ulasim.toplam(), cagri: !document.querySelector("#cagri").hidden, c: window.__atlas.ulasim.cizgi() }));
        await tik(kp[0]); const k1 = await kart();
        await tik(kp[1]); await p.waitForFunction(() => { const T = window.__atlas.ulasim.toplam(); return T && T.ayak.length === 1; }, null, { timeout: 30000 }).catch(() => {});
        const k2 = await kart();
        denetle("Ulasim: dokunus nokta koyar, balon acilmaz, kartta gun ve km", k1.g && k1.n === 1 && !k1.cagri && /Başlangıç/.test(k1.t) && k2.n === 2 && k2.c && /gün/.test(k2.t) && /km/.test(k2.t) && !k2.cagri,
          JSON.stringify({ k1: k1.t.slice(0, 60), k2: k2.t.slice(0, 80) }));
        await tik(kp[2]); await p.waitForFunction(() => { const T = window.__atlas.ulasim.toplam(); return T && T.ayak.length === 2; }, null, { timeout: 30000 }).catch(() => {});
        const T3 = await p.evaluate(() => ({ T: window.__atlas.ulasim.toplam(), n: window.__atlas.ulasim.noktalar() }));
        const h = await p.evaluate(L => L.map(l => window.__atlas.ulasim.hucre(...l)), kp.map(q => q.L));
        const ayk = await p.evaluate(h => { const U = window.__atlas.ulasim; return [U.ayak("yaya", 3, h[0], h[1]), U.ayak("yaya", 3, h[1], h[2]), U.ayak("yaya", 3, h[0], h[2])]; }, h);
        denetle("Ulasim: ucuncu dokunus yeni nokta, toplam sure ayaklarin toplami", T3.n === 3 && !!T3.T && Math.abs(T3.T.gun - ayk[0] - ayk[1]) < 1e-6 * Math.max(1, T3.T.gun), JSON.stringify({ T3, ayk }));
        await tik(kp[1]); await p.waitForFunction(() => { const T = window.__atlas.ulasim.toplam(); return T && T.ayak.length === 1; }, null, { timeout: 30000 }).catch(() => {});
        const kS = await kart();
        await p.evaluate(() => document.querySelector("#ul-geri").click()); await bekle(300); const kG = await kart();
        await p.evaluate(() => document.querySelector("#ul-temizle").click()); await bekle(300); const kT = await kart();
        denetle("Ulasim: noktaya dokunmak kaldirir (ayak yeniden), Geri al ve Temizle", kS.n === 2 && kS.T && Math.abs(kS.T.gun - ayk[2]) < 1e-6 * Math.max(1, ayk[2]) && kG.n === 1 && kT.n === 0,
          JSON.stringify({ s: kS.n, sT: kS.T && kS.T.gun, a: ayk[2], g: kG.n, t: kT.n }));
        const cv = await p.evaluate(() => { const b = document.querySelector('#cetvel button[data-d="0"]'), r = b.getBoundingClientRect();
          b.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2, pointerId: 7 }));
          b.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, pointerId: 7 }));
          return { z: !document.querySelector("#zaman").hidden, yil: getComputedStyle(document.querySelector('#cetvel button[data-d="-1"]')).display, alt: document.querySelector("#hud-alt").textContent }; });
        await p.evaluate(() => { const b = document.querySelector('#cetvel button[data-d="3"]'), r = b.getBoundingClientRect();
          b.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, clientX: r.x + r.width / 2, clientY: r.y + r.height / 2, pointerId: 8 }));
          b.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, pointerId: 8 })); });
        denetle("Ulasim: ay cetveli ulasimin ayini secer, Yil yok", cv.z && cv.yil === "none" && /ocak/.test(cv.alt), JSON.stringify(cv));
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        await p.evaluate(() => document.querySelector('[data-ulgor="koridor"]').click()); await bekle(800);
        const kr = await p.evaluate(() => document.querySelector("#hud-alt").textContent);
        await p.evaluate(() => document.querySelector('[data-ulgor="sure"]').click()); await bekle(300);
        await p.keyboard.press("Escape"); await bekle(300);
        denetle("Ulasim: dogal koridor gorunumu", /yıl boyu/.test(kr), kr);
        await p.evaluate(() => { const k = document.querySelector("#cagri .c-kapat"); if (k) k.click(); }); await bekle(300);
        await kad("Köppen"); await bekle(300);
        // sonraki denetimler (10, 40) noktasinin secili kalmasini bekler
        const ns = await ekr(10, 40); await p.mouse.click(ns.x, ns.y); await bekle(800);
      }
      // Kaya (8 Aralik): GL dokusuyla cizilir; cagri kaya grubu ve il adi, ayrinti kartinin Yeryuzu bolumunde Kaya satiri
      if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Kaya"))) {
        await kad("Yükseklik"); await bekle(300);
        const nk = await ekr(10, 40), pY = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        await kad("Kaya"); await p.waitForFunction(() => window.__atlas.durum().araziMod === "kaya", null, { timeout: 3000 }).catch(() => {}); await bekle(2500);
        const pK = await p.evaluate(([x, yy]) => window.__atlas.piksel(x, yy), [nk.x, nk.y]);
        const fark = Math.abs(pY[0] - pK[0]) + Math.abs(pY[1] - pK[1]) + Math.abs(pY[2] - pK[2]);
        const kj = await p.evaluate(() => fetch("data/kaya.json").then(r => r.json()));
        const t = await p.evaluate(() => document.querySelector("#cagri").textContent);
        const gr = Object.values(kj.gruplar).some(g => t.includes(g.ad)), il = Object.values(kj.iller).some(i => t.includes(i.ad));
        denetle("Kaya katmani GL dokusuyla ciziliyor, cagri kaya grubu ve il", fark > 20 && gr && il, `piksel ${pY} -> ${pK}, cagri ${t.trim().slice(0, 60)}`);
        await p.tap("#cagri .c-yazi"); await bekle(600);
        const ic = await p.evaluate(() => document.querySelector("#detay-ic").textContent);
        denetle("ayrinti kartinda Yeryuzu > Kaya satiri", /Yeryüzü/.test(ic) && /Kaya/.test(ic), ic.slice(ic.indexOf("Yeryüzü"), ic.indexOf("Yeryüzü") + 80));
        await p.goBack({ waitUntil: "commit" }).catch(() => {}); await bekle(500);
        // Ana kaya (varsayilan) / Yuzey secimi: lejantta iki dugme, Yuzey'de alt satir ve harita degisir
        const ky0 = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, pay: [...document.querySelectorAll(".bk-not span")].map(e => e.textContent).join("|") }));
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500);
        const varY = await p.evaluate(() => !!document.querySelector('[data-kayamod="yuzey"]'));
        if (varY) { await p.evaluate(() => document.querySelector('[data-kayamod="yuzey"]').click()); await bekle(2500); }
        const ky1 = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, cakil: /Alüvyon|Kumul kumu/.test(document.querySelector("#aciklama").textContent) }));
        if (varY) { await p.evaluate(() => document.querySelector('[data-kayamod="ana"]').click()); await bekle(400); }
        await p.keyboard.press("Escape"); await bekle(300);
        denetle("Kaya: varsayilan ana kaya, Yuzey seceneginde gevsek ortu", /ana kaya/.test(ky0.alt) && varY && /yüzey/.test(ky1.alt) && ky1.cakil, JSON.stringify({ ky0: ky0.alt, ky1 }));
        await kad("Köppen"); await bekle(300);
      }
      // nehirler: ana kollar her olcekte yalniz 1. kademe; butun kollar dort kademe
      if (await p.evaluate(() => !!window.__atlas.D.su)) {
        await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
        const a0 = await p.evaluate(() => window.__atlas.su());
        await p.evaluate(() => { const h = document.querySelector("#harita"); for (let k = 0; k < 3; k++) h.dispatchEvent(new WheelEvent("wheel", { deltaY: -300, clientX: innerWidth / 2, clientY: innerHeight / 2, bubbles: true, cancelable: true })); });
        await bekle(500); const a1 = await p.evaluate(() => ({ ...window.__atlas.su(), z: window.__atlas.durum().olcek }));
        await p.keyboard.press("0"); await bekle(500);
        await p.tap("#ayar-ac"); await bekle(450); await p.tap("[data-sukol=tum]"); await bekle(400);
        const t0 = await p.evaluate(() => window.__atlas.su());
        await p.tap("[data-sukol=ana]"); await bekle(200);
        denetle("nehir: ana kollar yakinlasinca da yalniz 1. kademe, butun kollar dort kademe",
          JSON.stringify(a0.kademe) === "[1]" && a1.kademe.every(k => k === 1) && t0.kademe.length === 4 && t0.kollar > a0.kollar, `ana ${JSON.stringify(a0)}, yakin ${JSON.stringify(a1)}, butun ${JSON.stringify(t0)}`);
        const kn = await p.evaluate(() => ({ kunye: document.querySelectorAll("#kunye dt").length, tut: document.querySelector("#tutarlilik-say").textContent }));
        denetle("ayarlar levhasi, kunye ve tutarlilik", kn.kunye > 3 && /\d+\/\d+/.test(kn.tut), JSON.stringify(kn));
        await p.evaluate(() => document.querySelector("#ayar-levha [data-kapat]").click()); await bekle(300);
      }
      // denize dokununca deniz cagrisi
      { const dn = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
          for (let i = 0; i < D.N; i += 13) if (!D.land[i]) { const x = s.ox + ((i % D.W) + 0.5) * s.olcek, yy = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
            if (x > 40 && x < innerWidth - 40 && yy > 240 && yy < innerHeight - 220) { let ac = true; for (const d of [-3, 3]) if (D.land[i + d] || D.land[i + d * D.W]) ac = false; if (ac) return { x, y: yy }; } } return null; });
        if (dn) { await p.touchscreen.tap(dn.x, dn.y); await bekle(450);
          denetle("denize dokununca deniz cagrisi", /Deniz/.test(await p.evaluate(() => document.querySelector("#cagri b").textContent))); } }
      // Koppen sinif listesi: dokununca yalniz o sinif
      await p.tap("#hud-katman"); await bekle(450);
      await p.evaluate(() => document.querySelector("#sinif-listesi [data-sinif]").click()); await bekle(300);
      const iz = await p.evaluate(() => ({ iz: window.__atlas.durum().izole, alt: document.querySelector("#hud-alt").textContent }));
      denetle("katman levhasindan sinif secimi haritada yalniz o sinif", !!iz.iz && /yalnız/.test(iz.alt), JSON.stringify(iz));
      // yatay: ayrinti sag tarafta yan panel
      await p.setViewportSize({ width: 844, height: 390 }); await bekle(500);
      if (hedefC) { await p.keyboard.press("Escape"); await bekle(200); await p.keyboard.press("Escape"); await bekle(200);
        const nk = await ekr(10, 40); await p.touchscreen.tap(nk.x, nk.y); await bekle(300);
        await p.evaluate(() => document.querySelector("#cagri").click()); await bekle(500);
        const yn = await p.evaluate(() => { const r = document.querySelector("#detay").getBoundingClientRect(); return { sol: r.left, w: r.width, gw: innerWidth, d: window.__atlas.durum().detay }; });
        denetle("yatay ekranda ayrinti sagda yan panel", yn.d && yn.sol > yn.gw * 0.45 && yn.w < yn.gw * 0.55, JSON.stringify(yn)); }

    // Sicaklik: uc mod (ortalama, gunduz, gece) katman levhasinda; gunduz cizilir
    await p.keyboard.press("Escape"); await bekle(200); await p.keyboard.press("Escape"); await bekle(200); await p.keyboard.press("Escape"); await bekle(200);
    await p.setViewportSize({ width: 390, height: 844 }); await bekle(400);
    const kad2 = t => p.evaluate(t => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === t).click(), t);
    if (await p.evaluate(() => !!window.__atlas.D.J.data.gezegen)) {
      // katman geçişi ~280 ms'lik animasyon (başlık önce, katman sonra değişir); yük altında sabit 300 ms yetmiyordu (levha Köppen'inkiyle açılıyordu)
      await kad2("Sıcaklık"); await p.waitForFunction(() => window.__atlas.durum().katman === "sicaklik", null, { timeout: 5000 }).catch(() => {});
      await bekle(150); await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(400);
      const modlar = await p.evaluate(() => [...document.querySelectorAll("[data-sicmod]")].map(b => b.dataset.sicmod).join());
      await p.evaluate(() => document.querySelector("[data-sicmod=gunduz]").click()); await bekle(500);
      const gs = { renk: await p.evaluate(RENK), alt: await p.evaluate(() => document.querySelector("#hud-alt").textContent) };
      await p.evaluate(() => document.querySelector("[data-sicmod=ort]").click()); await bekle(200);
      await p.evaluate(() => document.querySelector("#katman-levha [data-kapat]").click()); await bekle(300);
      denetle("gunduz sicakligi katmani ciziliyor, uc mod", gs.renk > 5 && /gündüz/.test(gs.alt) && modlar === "ort,gunduz,gece", `${gs.renk} renk, ${gs.alt}, ${modlar}`);
    }
    // kar katmani: kar hesabi tembel; acilinca cizilmeli, tek renk kalmamali
    await kad2("Kar"); await bekle(600);
    { const kr = await p.evaluate(RENK), al = await p.evaluate(() => document.querySelector("#hud-olcek").textContent);
      denetle("kar katmani ciziliyor", kr > 5 && /ay|mm/.test(al), `${kr} farkli renk, ${al}`); }
    // Ruzgar: cizgiler, akintilar, hareketli parcaciklar
    if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Rüzgâr"))) {
      await kad2("Rüzgâr"); await bekle(500);
      await p.waitForFunction(() => document.querySelectorAll("#kaplama path.ruzgar").length > 0, null, { timeout: 5000 }).catch(() => {});
      const d = await p.evaluate(() => ({ cizgi: [...document.querySelectorAll("#kaplama path.ruzgar")].reduce((t, e) => t + e.getAttribute("d").split("M").length - 1, 0),
        akinti: document.querySelectorAll("#kaplama path[marker-end]").length }));   // marker tanimlari hep var; okli akinti yolu sayilir
      denetle("ruzgar: yalniz ruzgar cizgileri, akintilar ayri gosterimde", d.cizgi > 20 && d.akinti === 0, `${d.cizgi} parca, ${d.akinti} akinti`);
      await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(400);
      await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(1200);
      await p.waitForFunction(() => { const c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 40 && ++n > 500) return true; return false; }, null, { timeout: 5000 }).catch(() => {});
      const pc = await p.evaluate(() => { const c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 40) n++; return { n, gizli: c.hidden }; });
      denetle("ruzgar: hareketli parcaciklar ciziliyor", !pc.gizli && pc.n > 500, `${pc.n} piksel`);
      await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(200);
      // Akinti gosterimi (Rüzgâr'dan ayri): hizi tanimli akintilar kendiliginden akar, ruzgar cizilmez
      await p.evaluate(() => document.querySelector('[data-akim="akinti"]').click()); await bekle(1800);
      await p.waitForFunction(() => { const c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 40 && ++n > 300) return true; return false; }, null, { timeout: 5000 }).catch(() => {});
      const ak = await p.evaluate(() => { const A = window.__atlas.D.akintilar, c = document.querySelector("#parcacik"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
        let mavi = 0, ruz = 0; for (let i = 0; i < x.length; i += 4) { if (x[i+3] < 100) continue; if (x[i+2] > 200 && x[i] < 190) mavi++; else if (x[i] > 220 && x[i+1] > 220) ruz++; }
        return { akan: A.filter(a => a.hiz_cm_s != null).length, akmayan: A.filter(a => a.hiz_cm_s == null).map(a => a.ad), mavi, ruz, alan: !!(window.__atlas.D.dol && window.__atlas.D.dol.au), rcizgi: document.querySelectorAll("#kaplama path.ruzgar").length, ok: document.querySelectorAll("#kaplama marker").length, gizli: c.hidden,
          secili: document.querySelector('[data-akim="akinti"]').getAttribute("aria-checked"), hareketli: !!document.querySelector("#parcacik-ac") }; });
      denetle("akinti: elle cizilen hizli akintilar alana islenir, genlik ve yukselim degil", ak.akan === 4 && ak.akmayan.length === 2 && ak.akmayan.every(a => /genlik|soğuk dili/i.test(a)), `${ak.akan} akan, akmayan: ${ak.akmayan.join(" / ")}`);
      denetle("akinti: akinti alani yuklu, parcaciklar butun denizde kendiliginden ciziliyor", ak.alan && !ak.gizli && ak.mavi > 2000 && ak.ruz < ak.mavi/10, `${ak.mavi} akinti, ${ak.ruz} ruzgar rengi piksel`);
      denetle("akinti: ruzgar cizgisi yok, Hareketli dugmesi yok, Akinti secili", ak.rcizgi === 0 && !ak.hareketli && ak.secili === "true", `ruzgar ${ak.rcizgi}, dugme ${ak.hareketli}`);
      await p.evaluate(() => document.querySelector('[data-akim="ruzgar"]').click()); await bekle(800);
      const rk = await p.evaluate(() => ({ ok: document.querySelectorAll("#kaplama marker").length, hareketli: !!document.querySelector("#parcacik-ac"), c: document.querySelector("#parcacik").hidden }));
      denetle("ruzgar'a donunce akinti kalkar, Hareketli dugmesi geri gelir", rk.hareketli && rk.c, JSON.stringify(rk));
      await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(200);
      await p.evaluate(() => document.querySelector("#katman-levha [data-kapat]")?.click()); await bekle(300);
    }
    // Levhalar: tektonik tuvali dolar, Yukseklik'te bos
    if (await p.evaluate(() => !!window.__atlas.D.tk)) {
      const tkPiksel = () => p.evaluate(() => { const c = document.querySelector("#tekt"); if (c.hidden || !c.width) return 0;
        const x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < x.length; i += 4) if (x[i] > 30) n++; return n; });
      await kad2("Levhalar"); await bekle(700); const acik = await tkPiksel();
      await kad2("Yükseklik"); await bekle(500); const kapali = await tkPiksel();
      denetle("levhalar: sinirlar ve levha renkleri ciziliyor, yukseklikte bos", acik > 20000 && kapali === 0, `acik ${acik}, kapali ${kapali}`);
      // 18 Aralik (son tektonik paket): Bloklar ve Taban yasi gorunumleri, lejantta zaman cubugu (Gecmis)
      if (await p.evaluate(() => !!window.__atlas.D.tk.blokTuval)) {
        await kad2("Levhalar"); await bekle(500);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(600);
        const tm = await p.evaluate(() => document.querySelectorAll("[data-levhamod]").length);
        await p.evaluate(() => document.querySelector('[data-levhamod="taban"]').click()); await bekle(700); const tb = await tkPiksel();
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(400);
        await p.waitForFunction(() => document.querySelector("#tg-yas") && /MYÖ|Bugün/.test(document.querySelector("#tg-yas").textContent), null, { timeout: 8000 }).catch(() => {});
        const g0 = await p.evaluate(() => document.querySelector("#tg-yas")?.textContent);
        await p.evaluate(() => { const k = document.querySelector("#tg-kay"); k.value = "30"; k.dispatchEvent(new Event("input", { bubbles: true })); }); await bekle(300);
        const g1 = await p.evaluate(() => { const c = document.querySelector("#tg-cv"), x = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
          let n = 0; for (let i = 0; i < x.length; i += 4) if (Math.abs(x[i] - 0x14) + Math.abs(x[i + 1] - 0x28) + Math.abs(x[i + 2] - 0x3a) > 60) n++;
          return { yas: document.querySelector("#tg-yas").textContent, n, donem: document.querySelector("#tg-donem").textContent }; });
        await p.evaluate(() => document.querySelector('[data-levhamod="levha"]').click()); await bekle(300);
        await p.evaluate(() => document.querySelector("#katman-levha [data-kapat]")?.click()); await bekle(300);
        denetle("levhalar: uc gorunum (levha, blok, taban yasi), taban yasi ciziliyor, zaman cubugu yas degistirince bloklari ciziyor",
          tm === 3 && tb > 20000 && g0 === "Bugün" && /MYÖ/.test(g1.yas) && g1.n > 2000 && g1.donem, JSON.stringify({ tm, tb, g0, g1 }));
      }
    }
    // Tarim: iki secenek cizimi degistirir
    if (await p.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Tarım"))) {
      await kad2("Tarım"); await bekle(2500); const r0 = await p.evaluate(RENK);
      await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(400);
      // tarım sistemleri (10 Aralık): varsayılan harita; lejantta sistemler; sonraki denetimler En uygun ekin seçeneğinde
      const sis = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, var: !!document.querySelector("[data-tarimmod=sistem]"),
        lej: /Tahıl ve hayvan tarımı/.test(document.querySelector("#aciklama").textContent) }));
      if (sis.var) { await p.evaluate(() => document.querySelector("[data-tarimmod=ekin]").click()); await bekle(2500);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(400); }
      denetle("tarim: varsayilan harita tarim sistemleri, lejantta sistemler", sis.var && /tarım sistemleri/.test(sis.alt) && sis.lej && r0 > 5, JSON.stringify(sis));
      const r1 = await p.evaluate(RENK);
      const var2 = await p.evaluate(() => !!document.querySelector("[data-tarimsu=yagmur]"));
      if (var2) { await p.evaluate(() => document.querySelector("[data-tarimsu=yagmur]").click()); await bekle(3000); }
      const alt = await p.evaluate(() => document.querySelector("#hud-alt").textContent), r2 = await p.evaluate(RENK);
      if (var2) { await p.evaluate(() => document.querySelector("[data-tarimsu=sulamali]").click()); await bekle(300); }
      // en uygun ekin / verimlilik secimi (5 Aralik): varsayilan ekin haritasi, Verimlilik puan rampasina gecer
      const mod2 = await p.evaluate(() => !!document.querySelector("[data-tarimmod=puan]"));
      let altP = "", r3 = 0;
      if (mod2) { await p.evaluate(() => document.querySelector("[data-tarimmod=puan]").click()); await bekle(2500);
        altP = await p.evaluate(() => document.querySelector("#hud-alt").textContent); r3 = await p.evaluate(RENK);
        await p.evaluate(() => document.querySelector("[data-tarimmod=ekin]").click()); await bekle(300); }
      const altE = await p.evaluate(() => document.querySelector("#hud-alt").textContent);
      await p.evaluate(() => document.querySelector("#katman-levha [data-kapat]").click()); await bekle(300);
      denetle("tarim: harita ciziliyor, yalniz yagmur secenegi", r1 > 5 && (!var2 || /yağmur/.test(alt)) && r2 > 5, `${r1} / ${r2} renk, ${alt}`);
      if (mod2) denetle("tarim: en uygun ekin secenegi, verimlilik secenegi puan haritasi", /en uygun ekin/.test(altE) && /verimlilik/.test(altP) && r3 > 5, `${altE} | ${altP} | ${r3}`);
      // kartta en uygun uc ekin
      if (mod2) {
        const hd = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
          for (let i = Math.floor(D.N * 0.45); i < D.N; i += 97) if (D.land[i] && D.land[i + 2] && D.land[i - 2] && D.land[i + 2 * D.W] && D.land[i - 2 * D.W]) {
            const x = s.ox + ((i % D.W) + 0.5) * s.olcek, y = s.oy + (((i / D.W) | 0) + 0.5) * s.olcek;
            if (x > 60 && x < innerWidth - 60 && y > 260 && y < innerHeight - 260) return { x, y }; } return null; });
        if (hd) { await p.touchscreen.tap(hd.x, hd.y); await bekle(600); await p.tap("#cagri .c-yazi"); await bekle(400);
          // ekilebilir yerde ilk uc ekin satiri, ekilmez ya da buzda o satir (orta enlem kara hucresi; nokta veriye bagli)
          const tk = await p.waitForFunction(() => /En uygun ekinler|Ekilmez|Buz/.test([...document.querySelectorAll("#detay-ic .kalem")].map(e => e.textContent).find(x => /^\s*Tarım/.test(x)) || ""), null, { timeout: 10000 }).then(() => true, () => false);
          const kt = await p.evaluate(() => ({ t: ([...document.querySelectorAll("#detay-ic .kalem")].map(e => e.textContent).find(x => /^\s*Tarım/.test(x)) || "").replace(/\s+/g, " ").slice(0, 80),
            n: document.querySelectorAll("#detay-ic .etken.ekin").length, e: document.querySelectorAll("#detay-ic .etken:not(.ekin)").length }));
          const ekilir = /En uygun ekinler/.test(kt.t);
          denetle("tarim: kartta en uygun ekinler ve bes etken", tk && (!ekilir || (kt.n >= 1 && kt.n <= 3 && kt.e >= 5)), `${kt.t} | ${kt.n} ekin, ${kt.e} etken`);
          await p.keyboard.press("Escape"); await bekle(300); await p.keyboard.press("Escape"); await bekle(300); } }
    }
    // gole dokununca ayrintida Gol satiri
    if (await p.evaluate(() => !!window.__atlas.D.su)) {
      await kad2("Köppen"); await p.keyboard.press("0"); await bekle(500);
      // gorunum 1 sn sabit kalana kadar bekle (6 Aralik): katman gecisinden sonra harita bir kez 17 px kaydi; hedef kaymadan once
      // hesaplaninca dokunus golun disina dusuyordu (5 kosudan 1-2'si)
      for (let n = 0, onc = "", ayni = 0; n < 40 && ayni < 4; n++) { const g = await p.evaluate(() => { const s = window.__atlas.durum(); return [s.ox, s.oy, s.olcek].map(v => v.toFixed(2)).join(); });
        ayni = g === onc ? ayni + 1 : 0; onc = g; await bekle(250); }
      const hedef = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum(), B = D.B;
        // buyukten kucuge, ust baslik ve alt kadranin disinda, kiyidan en az 3 hucre icerde kalan ilk nokta (6 Aralik: en buyuk gol
        // 59°K'ye kaydi)
        const c = document.createElement("canvas").getContext("2d");
        for (const L of [...D.su.goller].sort((a, b) => b.alan - a.alan).slice(0, 8)) { const k = L.kutu;
        for (let i = 1; i < 20; i++) for (let j = 1; j < 20; j++) { const lo = k[0] + (k[2] - k[0]) * i / 20, la = k[1] + (k[3] - k[1]) * j / 20;
          const dx = (B[2] - B[0]) / D.W, dy = (B[3] - B[1]) / D.H, ic = (x, y) => c.isPointInPath(L.yol, x, y, "evenodd");
          const x = s.ox + (lo - B[0]) / (B[2] - B[0]) * D.W * s.olcek, y = s.oy + (B[3] - la) / (B[3] - B[1]) * D.H * s.olcek;
          if (x > 40 && x < innerWidth - 40 && y > 140 && y < innerHeight - 200 &&
              [[0, 0], [-3, 0], [3, 0], [0, -3], [0, 3], [-2, -2], [2, 2], [-2, 2], [2, -2]].every(([a, b]) => ic(lo + a * dx, la + b * dy))) return { x, y }; } }
        return null; });
      if (hedef) { await p.touchscreen.tap(hedef.x, hedef.y); await bekle(500); await p.evaluate(() => document.querySelector("#cagri").click()); await bekle(600);
        // sabit bekleme yerine satiri bekle
        await p.waitForFunction(() => [...document.querySelectorAll("#detay-ic .kalem")].some(e => /^\s*Göl/.test(e.textContent)), null, { timeout: 10000 }).catch(() => {});
        const t = await p.evaluate(() => [...document.querySelectorAll("#detay-ic .kalem")].map(e => e.textContent).find(x => /^\s*Göl/.test(x)) || "");
        denetle("gole dokununca ayrintida gol satiri", /Göl/.test(t) && /km²/.test(t), t.slice(0, 70));
        await p.keyboard.press("Escape"); await bekle(300); await p.keyboard.press("Escape"); await bekle(300); }
      else denetle("gole dokununca ayrintida gol satiri", false, "gol icinde nokta bulunamadi");
    }
    // olcum (4 Aralik): uc nokta yol, ilk noktaya dokununca alan; kopr. sonuc kartinda profil / icindekiler
    await p.keyboard.press("0"); await bekle(500);
    await p.click("#olc-ac"); await bekle(300);
    for (const [x, y] of [[110, 330], [260, 300], [300, 430]]) { await p.mouse.click(x, y); await bekle(420); }
    await bekle(400);
    const oy = await p.evaluate(() => [document.querySelector("#olc-deger").textContent, !!document.querySelector("#olc-ic svg"), document.querySelectorAll("#olc circle").length]);
    await p.mouse.click(110, 330); await bekle(700);
    const oa = await p.evaluate(() => [document.querySelector("#olc-deger").textContent, document.querySelector("#olc-ic").textContent]);
    denetle("olcum: yol km (profil), ilk noktaya dokununca alan km2 (icindekiler)", /km$/.test(oy[0]) && oy[1] && oy[2] === 3 && /km²/.test(oa[0]) && /kara %/.test(oa[1]), JSON.stringify([oy, oa[0]]));
    await p.keyboard.press("Escape"); await bekle(300);
    denetle("olcum: Escape kapatir, kadran geri gelir", await p.evaluate(() => document.querySelector("#olc-kart").hidden && getComputedStyle(document.querySelector("#alt")).display !== "none"));
    denetle("katman, ay ve secim gecislerinde sayfa hatasi yok", hatalar.length === 0, hatalar.slice(0, 3).join(" | "));

    // pan siniri: cok yakinken uzaga surukleyince ekran bos okyanusa/verinin
    // disina kaymamali; ekranin ortasi kara kutusuna yakin kalmali (gece denetimi)
    await p.mouse.move(195, 420); for (let i = 0; i < 12; i++) await p.mouse.wheel(0, -400);
    await p.mouse.down(); await p.mouse.move(195 + 5000, 420 - 5000, { steps: 4 }); await p.mouse.up(); await bekle(1500);
    const pan = await p.evaluate(() => { const A = window.__atlas, D = A.D, s = A.durum();
      let kara = 0; for (let y = 140; y < 700; y += 10) for (let x = 5; x < 385; x += 10) {
        const gx = Math.floor((x - s.ox) / s.olcek), gy = Math.floor((y - s.oy) / s.olcek);
        if (gx >= 0 && gy >= 0 && gx < D.W && gy < D.H && D.land[gy * D.W + gx]) kara++; }
      return kara; });
    denetle("yakinken surukleyince kara ekranda kaliyor", pan > 0, `${pan} kara ornegi`);
    // savurma (29 Aralik: "geride kaliyor sonra geliyor gibi"): birakinca hiz duraksamadan azalir; levha tuvali kayarken kenarlari dolu kalir
    { const kt = t => p.evaluate(t => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === t).click(), t);
      const once = await p.evaluate(() => { const s = window.__atlas.durum(); return { k: s.katman, ad: document.querySelector('#kadran button[aria-selected="true"]').textContent }; });
      await p.evaluate(() => document.querySelector("#ortala").click()); await bekle(800); await p.mouse.move(195, 420); for (let i = 0; i < 3; i++) await p.mouse.wheel(0, -400); await kt("Levhalar"); await bekle(1200);
      await p.mouse.move(320, 420); await p.mouse.down(); for (let i = 1; i <= 6; i++) { await p.mouse.move(320 - i * 35, 420); await bekle(12); }
      const ac = await p.waitForFunction(() => { const c = document.querySelector("#tekt"), m = new DOMMatrix(getComputedStyle(c).transform); return Math.abs(m.e) < 2 && Math.abs(m.f) < 2 && Math.abs(m.a - 1) < .01; }, null, { timeout: 5000 }).then(() => true, () => false);
      await p.mouse.up(); await bekle(1200);
      await p.evaluate(() => { window.__iz = []; const f = z => { window.__iz.push([z, window.__atlas.durum().ox]); if (window.__iz.length < 600) requestAnimationFrame(f); }; requestAnimationFrame(f); });
      await p.evaluate(() => addEventListener("pointerup", () => { window.__birak = window.__iz.length; }, { once: true, capture: true }));
      // olay saatleri gercek dokunmatikteki gibi 16 ms arayla (yavas makinede fare olaylari arasi 60 ms'yi asip 'parmak durdu' sayiliyordu)
      { const c = await ctx.newCDPSession(p), t0 = Date.now() / 1000, tt = (type, i) => c.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x: 60 + i * 20, y: 420 }], timestamp: t0 + i * .016 });
        await tt("touchStart", 0); for (let i = 1; i <= 7; i++) await tt("touchMove", i); await tt("touchEnd", 8);
        await p.waitForFunction(() => window.__iz.length > window.__birak + 12, null, { timeout: 20000 }).catch(() => {}); await c.detach(); }
      const sv = await p.evaluate(() => { const v = [], I = window.__iz; for (let i = window.__birak + 1; i < I.length && v.length < 20; i++) { const dt = Math.min(40, I[i][0] - I[i-1][0]); if (dt > 0) v.push(Math.abs(I[i][1] - I[i-1][1]) / dt); } return v; });
      denetle("savurma: birakinca hiz duraksamadan azaliyor, kayarken levha tuvalinin kenari dolu", ac && sv.length > 4 && sv[0] > .1 && sv.every((v, i) => !i || v <= sv[i-1] * 1.03 + .005), JSON.stringify({ ac, v: sv.slice(0, 8).map(v => +v.toFixed(2)) }));
      // saga cekince solda acilan kenar (29 Aralik: "sol tarafta o hareket oluyor"): her karede levha tuvali ve ruzgar cizgileri ekrani orter
      const orta = async () => { await p.evaluate(() => document.querySelector("#ortala").click()); await bekle(800); await p.mouse.move(195, 420); for (let i = 0; i < 3; i++) await p.mouse.wheel(0, -400); await bekle(1200); };
      const cek = async sec => { await p.evaluate(sec => { window.__k = []; window.__dur = false; const f = () => { let a = 1e9, b = -1e9; for (const e of document.querySelectorAll(sec)) { const r = e.getBoundingClientRect(); a = Math.min(a, r.left); b = Math.max(b, r.right); }
          window.__k.push([a, b]); if (!window.__dur) requestAnimationFrame(f); }; requestAnimationFrame(f); }, sec);
        const x0 = await p.evaluate(() => window.__atlas.durum().ox); await p.mouse.move(40, 420); await p.mouse.down(); for (let i = 1; i <= 15; i++) { await p.mouse.move(40 + i * 20, 420); await bekle(16); }
        const dx = await p.evaluate(() => { window.__dur = true; return window.__atlas.durum().ox; }) - x0; await bekle(100); await p.mouse.up(); await bekle(900);
        return { dx: Math.round(dx), sol: await p.evaluate(() => Math.round(Math.max(...window.__k.map(k => k[0])))), sag: await p.evaluate(() => Math.round(Math.min(...window.__k.map(k => k[1])))) }; };
      await orta(); const lv = await cek("#tekt"); await kt("Rüzgâr"); await orta();
      // onceki denetimler Hareketli'yi acik birakir: cizgi icin kapatilir, sonra geri acilir
      const hrk = async () => { await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500); await p.evaluate(() => document.querySelector("#parcacik-ac").click()); await bekle(300); await p.evaluate(() => document.querySelector("#katman-levha [data-kapat]")?.click()); await bekle(500); };
      const par = await p.evaluate(() => !document.querySelector("#parcacik").hidden); if (par) await hrk();
      await p.waitForFunction(() => document.querySelector("#kaplama path.ruzgar"), null, { timeout: 8000 }).catch(() => {}); await bekle(500);
      const yol = () => p.evaluate(() => { const e = document.querySelector("#kaplama path.ruzgar"); return e ? e.getAttribute("d") : ""; });
      const y0 = await yol(), rz = await cek("#kaplama path"), y1 = await yol();
      denetle("kaydirirken acilan kenar bos kalmiyor: levha tuvali ve ruzgar cizgileri; duran cizgi yer degistirmiyor", lv.dx > 200 && rz.dx > 200 && lv.sol <= 0 && lv.sag >= 390 && rz.sol <= 5 && rz.sag >= 385 && y0.length > 50 && y0 === y1, JSON.stringify({ lv, rz, ayni: y0 === y1 }));
      if (par) await hrk();
      await kt(once.ad); await bekle(800); await p.evaluate(() => document.querySelector("#ortala").click()); await bekle(500); }
    await p.keyboard.press("0"); await bekle(400);

    // WebGL yoksa Canvas2D yedegi: telefonda GPU surucusu reddederse tek yol
    { const y = await ctx.newPage(), yh = [];
      y.on("pageerror", e => yh.push(e.message));
      await y.addInitScript(() => { const og = HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext = function (t, ...r) { return /webgl/.test(t) ? null : og.call(this, t, ...r); }; });
      await y.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
      const ac = await y.waitForFunction(() => window.__atlas && document.querySelector("#yukleniyor").hidden, null, { timeout: 30000 }).then(() => true, () => false);
      const r = ac ? await y.evaluate(() => { const c = document.getElementById("gl"), x = c.getContext("2d"), n = new Set();
        for (let i = 0; i < 80; i++) n.add(x.getImageData(Math.floor(c.width * (0.1 + 0.8 * (i % 10 + 0.5) / 10)), Math.floor(c.height * (0.2 + 0.6 * (((i / 10) | 0) + 0.5) / 8)), 1, 1).data.join());
        return { webgl: window.__atlas.durum().webgl, renk: n.size }; }) : null;
      denetle("WebGL yokken Canvas2D ile ciziliyor", ac && r && !r.webgl && r.renk > 5 && yh.length === 0, r ? `${r.renk} farkli renk ${yh.join(" | ")}` : "acilmadi");
      await y.close(); }

    // "Guncellemeleri denetle" sunucuda yeni veri bulunca sayfayi yenilemeli ve
    // "Yeni veri yuklendi" demeli (gece denetimi: once sessizce yenileniyordu)
    { const g = await ctx.newPage();
      await g.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: "load" });
      await g.waitForFunction(() => window.__atlas && document.querySelector("#yukleniyor").hidden, null, { timeout: 30000 });
      const sahte = async r => { const y = await r.fetch(); const j = await y.json(); j.surum = "sinama0000"; await r.fulfill({ response: y, json: j }); };
      await ctx.route("**/data/atlas.json", sahte);
      await g.evaluate(() => document.getElementById("guncelle").click());
      const t = await g.waitForEvent("load", { timeout: 15000 })
        .then(() => g.waitForFunction(() => { const b = document.getElementById("bildirim"); return !b.hidden && /Yeni veri/.test(b.textContent) && b.textContent; }, null, { timeout: 8000 }))
        .then(h => h.jsonValue(), e => "yok: " + e.message.split("\n")[0]);
      await ctx.unroute("**/data/atlas.json", sahte);
      denetle("guncelleme denetimi yeni veride yeniler ve bildirir", /Yeni veri/.test(t), t);
      await g.close(); }

    // Gercek Dunya atlasi (gercek/, varsa): ayni arayuz; dokununca cagri, ayrinti, kadran, arama
    if (fs.existsSync(path.join(KOK, "gercek", "index.html"))) {
      const y = await ctx.newPage(), gh = []; y.on("pageerror", e => gh.push(e.message));
      // yakin olcek kabartmasi AWS Terrain Tiles'tan gelir; test aga cikmaz: istekler sayilir ve kesilir (kesik ag yolu)
      const arazIstek = []; await y.route("**/elevation-tiles-prod/**", r => { arazIstek.push(r.request().url()); return r.abort(); });
      // eski arayuzun "piksel" ayari kayitliysa yok sayilir (C arayuzunde anahtari yok; acik kalinca renk kare kare buyuyordu)
      await y.addInitScript(() => { try { if (!sessionStorage.getItem("pk")) { localStorage.setItem("gercek-ayar", JSON.stringify({piksel: true})); sessionStorage.setItem("pk", 1); } } catch (e) {} });
      await y.goto(`http://127.0.0.1:${port}/gercek/`, { waitUntil: "load" });
      const ac = await y.waitForFunction(() => window.__gercek && document.querySelector("#yukleniyor").hidden, null, { timeout: 60000 }).then(() => true, () => false);
      if (ac) {
        // Ekran noktası harita DURDUKTAN sonra hesaplanır: ayrıntı kartı kapanınca harita noktayı geri kaydırıyor; kayarken
        // hesaplanan nokta GitHub'ın yavaş koşucusunda başka yere düşüyordu (9 Aralık: Amazon'a dokunuş denize ve başka ormana)
        const ekr = (lon, lat) => y.evaluate(([lon, lat]) => new Promise(bitti => {
          let son = "", ayni = 0, n = 0;
          const bak = () => { const V = window.__gercek.V, a = V.k + "," + V.ox + "," + V.oy;
            ayni = a === son ? ayni + 1 : 0; son = a;
            if (ayni >= 10 || ++n > 300) bitti({ x: (lon + 180) * V.k + V.ox, y: (90 - lat) * V.k + V.oy }); else requestAnimationFrame(bak); };
          bak(); }), [lon, lat]);
        // kadrandan katman secimi: kaydirma bitince ortadaki dugme secilir, komsuya donerse yeniden tiklanir (yavas kosucu;
        // 11 Aralik: Toprak, Tarim'in komsusu olunca Tarim tiklamasi Toprak'ta kaliyordu)
        const gSec = async ad => { for (let d = 0; d < 4; d++) {
          await y.evaluate(a => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === a).click(), ad);
          await y.waitForTimeout(1200);
          if (await y.evaluate(a => { const b = document.querySelector('#kadran button[aria-selected="true"]'); return !!b && b.textContent === a; }, ad)) { await y.waitForTimeout(400);
            if (await y.evaluate(a => document.querySelector('#kadran button[aria-selected="true"]').textContent === a, ad)) return; } } };
        const n = await ekr(32.85, 39.93); await y.touchscreen.tap(n.x, n.y);
        await y.waitForFunction(() => /Türkiye/.test(document.querySelector("#cagri .c-alt").textContent), null, { timeout: 10000 }).catch(() => {});   // balon önce kısmi (yükseklik, sınıf), iklim gelince tam, yer adı en sonda
        const cg = await y.evaluate(() => document.querySelector("#cagri").textContent);
        await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(600);
        const dt = await y.evaluate(() => ({ d: window.__gercek.durum().detay, ic: document.querySelector("#detay-ic").textContent, klim: !!document.querySelector("#detay .klimagram") }));
        denetle("gercek: dokununca cagri ve ayrinti (klimagram)", /Csa|Ilıman/.test(cg) && dt.d === "yari" && dt.klim && /İklim/.test(dt.ic), cg.trim().slice(0, 50));
        await y.evaluate(() => document.querySelector("#detay-kapat").click());
        await y.evaluate(() => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === "Sıcaklık").click()); await y.waitForTimeout(400);
        const sc = await y.evaluate(() => ({ k: window.__gercek.durum().katman, z: !document.querySelector("#zaman").hidden }));
        await y.evaluate(() => { window.__olay = []; for (const t of ["resize", "popstate"]) addEventListener(t, () => window.__olay.push(t + "@" + Math.round(performance.now()))); window.__olay.push("ara@" + Math.round(performance.now())); });
        await y.evaluate(() => document.querySelector("#ara-ac").click()); await y.waitForTimeout(400); await y.fill("#ara-kutu", "Trabzon"); await y.waitForTimeout(800);
        // yakınlaşma animasyonu 700 ms; yüklü koşucuda kareler seyrekleşince işaret 2,5 s'den geç konabiliyordu (12 Aralık)
        await y.evaluate(() => document.querySelector("#ara-sonuc .yer").click());
        await y.waitForFunction(() => window.__gercek.durum().isaret, null, { timeout: 10000 }).catch(() => {}); await y.waitForTimeout(500);
        const is = await y.evaluate(() => window.__gercek.durum().isaret);
        if (!is) console.log("ARA_KARE", await y.evaluate(() => new Promise(ok => { let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f); else ok(n); }; requestAnimationFrame(f); setTimeout(() => ok("zaman aşımı " + n), 3000); })),
          await y.evaluate(() => document.visibilityState + " " + document.hasFocus()));
        if (!is) console.log("ARA_DOKUM", JSON.stringify(await y.evaluate(() => ({ V: window.__gercek.V, levha: !document.querySelector("#ara-levha").hidden, kutu: document.querySelector("#ara-kutu").value, sonuc: (document.querySelector("#ara-sonuc").textContent || "").slice(0, 80), cagri: !document.querySelector("#cagri").hidden, durum: window.__gercek.durum(), olay: window.__olay, simdi: Math.round(performance.now()) }))), JSON.stringify(gh.slice(0, 5)));
        denetle("gercek: kadrandan Sicaklik, arama yere gider", sc.k === "sicaklik" && sc.z && is && Math.abs(is[0] - 39.7) < 0.5, JSON.stringify({ ...sc, is }));
        // Tarim katmani: harita cizilir (viridis renkleri), dokununca sinif ve puan, kartta etken cubuklari, yalniz yagmur secenegi
        if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Tarım"))) {
          await y.evaluate(() => document.querySelector("#detay-kapat") && document.querySelector("#detay-kapat").click());
          await y.keyboard.press("Escape"); await y.waitForTimeout(400);
          await gSec("Tarım");
          await y.waitForFunction(() => window.__gercek.durum().katman === "tarim", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(2500);
          await y.evaluate(() => document.querySelector("#ortala").click()); await y.waitForTimeout(1800);      // arama yakinlastirmisti
          const tn = await ekr(2.5, 48.5); await y.touchscreen.tap(tn.x, tn.y);
          await y.waitForFunction(() => /\/100/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
          const tb = await y.evaluate(() => document.querySelector("#cagri b").textContent);
          const hd = await y.evaluate(() => document.querySelector("#hud-ad").textContent + "|" + document.querySelector("#hud-alt").textContent);
          await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
          const tk = await y.evaluate(() => ({ ek: document.querySelectorAll("#detay .etken.ekin").length, et: document.querySelectorAll("#detay .etken:not(.ekin)").length,
            toprak: [...document.querySelectorAll("#detay .kalem")].some(e => /^\s*Toprak/.test(e.textContent)) }));
          // ekin modeli (5 Aralik): balonda en uygun ekin ve puan, kartta ilk uc ekin ve bes etken
          const tp = +(/ · (\d+)\/100/.exec(tb) || [0, 0])[1];
          denetle("gercek: Tarim katmani, Paris'te en uygun ekin ve puan, kartta ilk uc ekin, bes etken ve toprak", /Tarım/.test(hd) && /en uygun ekin/.test(hd) && /sulamalı/.test(hd)
            && /^(Buğday|Arpa|Yulaf|Çavdar|Patates|Bakla ve bezelye) · /.test(tb) && tp >= 40 && tk.ek >= 1 && tk.ek <= 3 && tk.et === 5 && tk.toprak, JSON.stringify({ hd, tb, tk }));
          // Verimlilik secenegi: puan haritasi, balonda yine ekin ve puan
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
          const vm = await y.evaluate(() => !!document.querySelector("[data-tarimmod=puan]"));
          if (vm) await y.evaluate(() => document.querySelector("[data-tarimmod=puan]").click());
          await y.waitForTimeout(1500);
          const hv = await y.evaluate(() => document.querySelector("#hud-alt").textContent);
          if (vm) await y.evaluate(() => document.querySelector("[data-tarimmod=ekin]").click());
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          denetle("gercek: Tarim, Verimlilik secenegi", vm && /verimlilik/.test(hv), hv);
          // Gozlenen tarim alani (Potapov vd.): Iowa'da yuksek pay, kartta modelle karsilastirma satiri
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          await gSec("Tarım alanı");
          await y.waitForFunction(() => window.__gercek.durum().katman === "tarimg", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(2000);
          const io = await ekr(-93.5, 42.0); await y.touchscreen.tap(io.x, io.y);
          await y.waitForFunction(() => /tarım alanı/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
          const gb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
          await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
          const gk = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /Tarım alanı \(gözlem\)/.test(e.textContent)));
          const gp = +(/%(\d+) tarım alanı/.exec(gb) || [0, 0])[1];
          denetle("gercek: Tarim alani (gozlem), Iowa'da yuksek pay ve modelle karsilastirma", gp >= 50 && /Model/.test(gb) && gk, gb);
          // GAEZ (FAO ve IIASA): Iowa'da yuksek uygunluk ve en uygun ekin, kartta GAEZ satiri; yagmurla secenegi
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          await gSec("GAEZ");
          await y.waitForFunction(() => window.__gercek.durum().katman === "gaez", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(2000);
          const iz = await ekr(-93.5, 42.0); await y.touchscreen.tap(iz.x, iz.y);
          await y.waitForFunction(() => /\/100 · /.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
          const zb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
          await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
          const zk = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /GAEZ uygunluk/.test(e.textContent)));
          const zp = +(/^(\d+)\/100/.exec(zb) || [0, 0])[1];
          denetle("gercek: GAEZ katmani, Iowa'da yuksek uygunluk, en uygun ekin, modelle karsilastirma", zp >= 70 && /Tarım modeli/.test(zb) && zk, zb);
          // Bitki ve hayvanlar (8 Aralik): Amazon'da gozlem yagmur ormani, kartta uc satir; Model secenegi; tur zenginligi sayilari
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === "Bitki"))) {
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await gSec("Bitki");
            await y.waitForFunction(() => window.__gercek.durum().katman === "bitki", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(2000);
            const am = await ekr(-62, -4); await y.touchscreen.tap(am.x, am.y);
            await y.waitForFunction(() => /Tropikal yağmur ormanı/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const bb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
            const bk = await y.evaluate(() => ["Bitki örtüsü", "Hayvan topluluğu", "Tür zenginliği"].every(a => [...document.querySelectorAll("#detay .kalem")].some(e => e.textContent.includes(a))));
            denetle("gercek: Bitki katmani, Amazon'da gozlenen yagmur ormani, kartta bitki, topluluk, zenginlik", /Tropikal yağmur ormanı/.test(bb) && bk, bb);
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            await y.evaluate(() => document.querySelector('[data-yasamkay="model"]').click()); await y.waitForTimeout(300);
            const bm = await y.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, pay: document.querySelectorAll(".yasam-pay span").length, not: document.querySelector("#aciklama").textContent }));
            await y.evaluate(() => document.querySelector('[data-yasamkay="gozlem"]').click()); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle("gercek: Bitki, Model secenegi ve lejantta gozlem-model paylari, uyum notu", /model/.test(bm.alt) && bm.pay >= 10 && /kappa/.test(bm.not), JSON.stringify({ alt: bm.alt, pay: bm.pay }));
            await gSec("Hayvanlar");
            await y.waitForFunction(() => window.__gercek.durum().katman === "hayvan", null, { timeout: 5000 }).catch(() => {});
            await y.evaluate(() => { window.__gercek.S.hayvanMod = "zengin"; }); await y.waitForTimeout(1500);
            const am2 = await ekr(-62, -4); await y.touchscreen.tap(am2.x, am2.y);
            await y.waitForFunction(() => /memeli/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const hz = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            const mem = +(/(\d+) memeli/.exec(hz) || [0, 0])[1];
            await y.evaluate(() => { window.__gercek.S.hayvanMod = "topluluk"; });
            denetle("gercek: Hayvanlar, tur zenginligi, Amazon'da yuz uzeri memeli ve model sinifi", mem >= 100 && /model:/.test(hz), hz);
          }
          // Kaya (8 Aralik): GLiM; Dekkan Yaylasi bazalt, kartin Yeryuzu bolumunde Kaya satiri, lejantta Dunyam paylari
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === "Kaya"))) {
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await gSec("Kaya");
            await y.waitForFunction(() => window.__gercek.durum().katman === "kaya", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(2000);
            const dk = await ekr(75.5, 19.5); await y.touchscreen.tap(dk.x, dk.y);
            await y.waitForFunction(() => /Bazalt/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const kb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
            const ks = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /^\s*Kaya/.test(e.textContent)));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            const kl = await y.evaluate(() => ({ n: document.querySelectorAll(".yasam-pay span").length, d: document.querySelectorAll(".yasam-pay em").length }));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle("gercek: Kaya katmani, Dekkan'da bazalt, kartta Kaya satiri, lejantta Dunyam paylari", /Bazalt/.test(kb) && ks && kl.n >= 10 && kl.d >= 8, kb + " " + JSON.stringify(kl));
          }
          // Levhalar (11 Aralik): PB2002 ve GVP; Japonya'da levha adi ve yakin sinir, kartta Levha satiri, lejantta Bird turleri
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === "Levhalar"))) {
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            // kadran kaydirmasi bitince ortadaki dugme secilir; komsu katmana donerse yeniden tiklanir (yavas kosucu)
            for (let d = 0; d < 3; d++) {
              await y.evaluate(() => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === "Levhalar").click());
              await y.waitForFunction(() => window.__gercek.durum().katman === "levha", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(1500);
              if (await y.evaluate(() => window.__gercek.durum().katman === "levha")) break; }
            await y.waitForTimeout(1000);
            await y.evaluate(() => document.querySelector("#ortala").click()); await y.waitForTimeout(1500);   // önceki denetimin yakınlaşması hedefi ekran dışına atmasın
            const jp = await ekr(140.5, 38.5); await y.touchscreen.tap(jp.x, jp.y);
            await y.waitForFunction(() => /Levhası/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const lb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
            const lk = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /^\s*Levha/.test(e.textContent)) && [...document.querySelectorAll("#detay .kalem")].some(e => /En yakın sınır/.test(e.textContent)));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            const ll = await y.evaluate(() => ({ n: document.querySelectorAll(".yasam-pay span").length, not: document.querySelector("#aciklama").textContent }));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle("gercek: Levhalar katmani, Japonya'da Ohotsk levhasi ve yakin sinir, kartta Levha satiri, lejantta Bird turleri ve volkan", /Ohotsk Levhası/.test(lb) && lk && ll.n >= 9 && /Holosen/.test(ll.not), lb + " " + JSON.stringify({ n: ll.n }));
          }
          // Gorunum (12 Aralik): Dunyam'in gorunum kurallari gercek girdilerle; Rub al-Hali'de kum denizi, kartta Gorunum satiri, lejantta turler
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === "Görünüm"))) {
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await gSec("Görünüm"); await y.waitForTimeout(1500);
            await y.evaluate(() => document.querySelector("#ortala").click()); await y.waitForTimeout(1500);   // önceki denetimin yakınlaşması hedefi ekran dışına atmasın
            const rk = await ekr(50, 20); await y.touchscreen.tap(rk.x, rk.y);
            await y.waitForFunction(() => /Kum denizi/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const gb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
            const gk = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /^\s*Görünüm/.test(e.textContent)));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            const gl = await y.evaluate(() => document.querySelectorAll(".yasam-pay span").length);
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle("gercek: Gorunum katmani, Rub al-Hali'de kum denizi, kartta Gorunum satiri, lejantta turler", /Kum denizi/.test(gb) && gk && gl >= 30, gb + " " + gl);
          }
          // Toprak (11 Aralik): SoilGrids gozlemi Dunyam turlerinde; Ukrayna'da Chernozem, kartta Toprak satiri ve model; Model secenegi
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === "Toprak"))) {
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            // kadran kaydirmasi bitince ortadaki dugme secilir; komsu katmana donerse yeniden tiklanir (yavas kosucu)
            for (let d = 0; d < 3; d++) {
              await y.evaluate(() => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === "Toprak").click());
              await y.waitForFunction(() => window.__gercek.durum().katman === "toprak", null, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(1500);
              if (await y.evaluate(() => window.__gercek.durum().katman === "toprak")) break; }
            await y.waitForTimeout(1000);
            await y.evaluate(() => document.querySelector("#ortala").click()); await y.waitForTimeout(1500);   // önceki denetimin yakınlaşması hedefi ekran dışına atmasın
            const uk = await ekr(33.5, 48.5); await y.touchscreen.tap(uk.x, uk.y);
            await y.waitForFunction(() => /Chernozem/.test(document.querySelector("#cagri b").textContent), null, { timeout: 15000 }).catch(() => {});
            const tb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForTimeout(800);
            const ts = await y.evaluate(() => [...document.querySelectorAll("#detay .kalem")].some(e => /^\s*Toprak/.test(e.textContent) && /Gözlem: SoilGrids/.test(e.textContent)));
            await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            await y.evaluate(() => document.querySelector('[data-yasamkay="model"]').click()); await y.waitForTimeout(300);
            const tm = await y.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, n: document.querySelectorAll(".yasam-pay span").length, not: document.querySelector("#aciklama").textContent }));
            await y.evaluate(() => document.querySelector('[data-yasamkay="gozlem"]').click()); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle("gercek: Toprak katmani, Ukrayna'da Chernozem, kartta Toprak satiri, Model secenegi ve uyum notu", /Chernozem/.test(tb) && ts && /model/.test(tm.alt) && tm.n >= 12 && /uyum|aynı türde/.test(tm.not), tb + " " + JSON.stringify({ alt: tm.alt, n: tm.n }));
          }
          // Nehirler (11 Aralik): HydroRIVERS kollari debiyle; kademe ve kalinlik kovalari kurulur
          const nh = await y.waitForFunction(() => window.__gercek.durum().nehir > 0, null, { timeout: 20000 }).then(() => y.evaluate(() => window.__gercek.durum().nehir), () => 0);
          denetle("gercek: HydroRIVERS nehirleri debiyle yuklenir", nh >= 10, String(nh));
          // Ulasim (29 Aralik, sahibi: "Ulasim katmanini gercek dunyaya da ekle"): rota ayri is parcaciginda; A* sureleri ureticinin
          // denetim sureleriyle ayni; dokunus nokta koyar, cift dokunus geri alir; cetvelde "Yil" yok; koridorda kart ve cetvel yok
          if (await y.evaluate(() => [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Ulaşım"))) {
            const cift = () => y.evaluate(() => { const c = document.querySelector("#cagri .c-kapat"); if (c && !document.querySelector("#cagri").hidden) c.click(); });
            await cift(); await y.evaluate(() => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === "Ulaşım").click());
            const hz = await y.waitForFunction(() => window.__gercek.ul.hazir(), null, { timeout: 30000 }).then(() => true, () => false);
            const den = hz ? await y.evaluate(async () => { const J = await fetch("veri/ulasim.json").then(r => r.json()), g = window.__gercek.ul, U = g.U(), M = window.Ulasim, sec = [];
              // surus basina bir cift: yaya, su (yakin olanlar; uzaklari uretici ve Node denetler)
              for (const a of ["yaya", "atli", "su"]) { const l = J.denetim.filter(d => d.arac === a && d.gun < 1e6).sort((p, q) => p.gun - q.gun); if (l.length) sec.push(l[0]); if (l.length > 2) sec.push(l[1]); }
              return sec.map(d => { const it = M.ara(U, d.arac, d.ay, d.kaynak, d.hedef); let r; while (!(r = it.next()).done); return [d.arac, d.gun, r.value.d[d.hedef]]; }); }) : [];
            denetle("gercek: Ulasim, tarayici sureleri ureticininkiyle ayni", den.length >= 4 && den.every(d => Math.abs(d[2] - d[1]) <= 1e-4 * Math.max(1, d[1])), JSON.stringify(den));
            const pn = (lo, la) => y.evaluate(([lo, la]) => { const V = window.__gercek.V; return [(lo + 180) * V.k + V.ox, (90 - la) * V.k + V.oy]; }, [lo, la]);
            await y.evaluate(() => { const g = window.__gercek, V = g.V; V.k = 40; V.ox = innerWidth / 2 - (30.5 + 180) * 40; V.oy = 330 - (90 - 40.2) * 40; g.ciz(); });
            const dok = async (lo, la) => { const [x, yy] = await pn(lo, la); await y.mouse.click(x, yy); await y.waitForTimeout(500); };
            const durum = () => y.evaluate(() => ({ n: window.__gercek.ul.nok().length, T: window.__gercek.ul.toplam(), kart: !document.querySelector("#ul-kart").hidden, t: document.querySelector("#ul-kart").textContent.replace(/\s+/g, " "),
              cagri: !document.querySelector("#cagri").hidden, cet: !document.querySelector("#zaman").hidden, yil: getComputedStyle(document.querySelector('#cetvel button[data-d="-1"]')).display }));
            const bek = () => y.waitForFunction(() => { const T = window.__gercek.ul.toplam(); return T && T.ayak.length; }, null, { timeout: 30000 }).catch(() => {});
            await y.evaluate(() => window.__gercek.ul.sec({ ulArac: "yaya", ulAy: 5 }));
            await dok(29.1, 40.2); const u1 = await durum(); await dok(32.8, 39.9); await bek(); const u2 = await durum();       // Bursa - Ankara, yuruyerek
            denetle("gercek: Ulasim, dokunus nokta koyar, Bursa-Ankara yaya 8-25 gun, cetvelde Yil yok", u1.n === 1 && u1.kart && !u1.cagri && u1.cet && u1.yil === "none" && u2.n === 2 && u2.T && u2.T.gun > 8 && u2.T.gun < 25 && /gün/.test(u2.t),
              JSON.stringify({ n: u2.n, gun: u2.T && u2.T.gun, km: u2.T && u2.T.km, t: u2.t.slice(0, 70) }));
            // Bogazlar: Trabzon'dan Pire'ye gemi, Istanbul ve Canakkale'den; yolda kara yok
            const bg = await y.evaluate(async () => { const g = window.__gercek.ul; document.querySelector("#ul-temizle").click(); g.sec({ ulArac: "su", ulAy: 5 }); g.ekle(39.7, 41.4); g.ekle(23.5, 37.8);
              for (let k = 0; k < 300 && !g.toplam(); k++) await new Promise(r => setTimeout(r, 100)); const T = g.toplam(); if (!T) return null; const A = T.ayak[0].adim;
              return { gun: T.gun, ms: g.son()[0], ist: A.some(a => Math.abs(a[0] - 29.05) < 0.3 && Math.abs(a[1] - 41.1) < 0.3), can: A.some(a => Math.abs(a[0] - 26.4) < 0.4 && Math.abs(a[1] - 40.2) < 0.3), kara: A.slice(1, -1).filter(a => a[2] === 0).length }; });
            denetle("gercek: Ulasim, Trabzon-Pire gemisi Istanbul ve Canakkale bogazlarindan gecer, kara yok", !!bg && bg.gun < 40 && bg.ist && bg.can && bg.kara === 0, JSON.stringify(bg));
            await y.evaluate(() => window.__gercek.ul.sec({ ulGor: "koridor" })); await y.waitForTimeout(400); const u3 = await durum(), lj = await y.evaluate(() => document.querySelector("#hud-alt").textContent);
            await y.evaluate(() => { window.__gercek.ul.sec({ ulGor: "sure" }); document.querySelector("#ul-temizle").click(); }); const u4 = await durum();
            denetle("gercek: Ulasim, dogal koridorlarda kart ve cetvel yok, Temizle noktalari kaldirir", !u3.kart && !u3.cet && /koridor|yıl boyu/.test(lj) && u4.n === 0 && u4.kart, JSON.stringify({ kart: u3.kart, cet: u3.cet, lj }));
          }
          // boyanmis dosemeler sinirli (29 Aralik: hic silinmiyordu, ay oynatip gezdikce bellek buyuyordu); son kullanilan kalir
          const rk = await y.evaluate(() => { const c = document.createElement("canvas"); c.width = c.height = 1; renkliKoy("dnm|ilk", c); for (let i = 0; i < 400; i++) { renkliKoy("dnm|" + i, c); renkliAl("dnm|ilk"); }
            const r = { n: renkli.size, ilk: renkli.has("dnm|ilk"), eski: renkli.has("dnm|0") }; for (const k of [...renkli.keys()]) if (k.startsWith("dnm|")) renkli.delete(k); return r; });
          denetle("gercek: boyanmis doseme bellegi sinirli, son kullanilan silinmiyor", rk.n <= 160 && rk.ilk && !rk.eski, JSON.stringify(rk));
          // Bitki > Ortu yapisi ve Kaya > Yuzey (11 Aralik): Amazon'da kapali orman, Rub al-Hali'de kumul kumu
          for (const [ad, k, sec, lon, lat, bek] of [["Bitki", "bitki", '[data-bitkimod="yapi"]', -62, -4, /Kapalı orman/], ["Kaya", "kaya", '[data-kayamod="yuzey"]', 50, 20, /Kumul/]]) {
            if (!(await y.evaluate(a => [...document.querySelectorAll("#kadran button")].some(x => x.textContent === a), ad))) continue;
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            for (let d = 0; d < 3; d++) {
              await y.evaluate(a => [...document.querySelectorAll("#kadran button")].find(x => x.textContent === a).click(), ad);
              await y.waitForFunction(k => window.__gercek.durum().katman === k, k, { timeout: 5000 }).catch(() => {}); await y.waitForTimeout(1500);
              if (await y.evaluate(k => window.__gercek.durum().katman === k, k)) break; }
            await y.evaluate(() => document.querySelector("#hud-katman").click()); await y.waitForTimeout(500);
            const var2 = await y.evaluate(s => { const b = document.querySelector(s); if (b) b.click(); return !!b; }, sec); await y.waitForTimeout(300);
            const alt = await y.evaluate(() => document.querySelector("#hud-alt").textContent);
            await y.keyboard.press("Escape"); await y.waitForTimeout(1500);
            await y.evaluate(() => document.querySelector("#ortala").click()); await y.waitForTimeout(1500);   // önceki denetimin yakınlaşması hedefi ekran dışına atmasın
            const q = await ekr(lon, lat); await y.touchscreen.tap(q.x, q.y);
            await y.waitForFunction(b => new RegExp(b).test(document.querySelector("#cagri b").textContent), bek.source, { timeout: 15000 }).catch(() => {});
            const cb = await y.evaluate(() => document.querySelector("#cagri b").textContent + " | " + document.querySelector("#cagri .c-alt").textContent);
            await y.evaluate(() => { const S = window.__gercek.S; S.bitkiMod = "biyom"; S.kayaMod = "ana"; });
            await y.keyboard.press("Escape"); await y.waitForTimeout(300);
            denetle(`gercek: ${ad} katmaninda ${k === "bitki" ? "Ortu yapisi" : "Yuzey"} secenegi`, var2 && bek.test(cb) && /örtü yapısı|yüzey çökeli/.test(alt), cb + " | " + alt);
          }
          // olcum: Istanbul-Ankara kus ucusu ~349 km (kure), uc nokta ve alan
          await y.keyboard.press("Escape"); await y.waitForTimeout(300); await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          await y.evaluate(() => { const V = window.__gercek.V; V.k = 40; V.ox = innerWidth/2 - (30.5 + 180)*40; V.oy = 400 - (90 - 40)*40; });
          await y.waitForTimeout(300);
          await y.click("#olc-ac"); await y.waitForTimeout(400);
          const tik = async (lon, lat, t) => { const q = await ekr(lon, lat); await y.touchscreen.tap(q.x, q.y); await y.waitForTimeout(t); };
          await tik(28.978, 41.008, 450); await tik(32.860, 39.933, 700);
          const om = await y.evaluate(() => document.querySelector("#olc-deger").textContent);
          await tik(27.14, 38.42, 450); await tik(28.978, 41.008, 1500);
          const oa = await y.evaluate(() => [document.querySelector("#olc-deger").textContent, document.querySelector("#olc-ic").textContent]);
          const km = +om.replace(/\D/g, "");
          denetle("gercek: olcum Istanbul-Ankara ~349 km, ucgen alan km2 ve kara payi", km > 330 && km < 370 && /km²/.test(oa[0]) && /kara %/.test(oa[1]), `${om} / ${oa[0]}`);
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          // yakin olcek: Toroslar'da gercek yukseklik dosemeleri istenir (Terrarium, z 6-12); ag yoksa ETOPO golgesi kalir, hata yok
          const ilk = arazIstek.length;
          await y.evaluate(() => { const g = window.__gercek, V = g.V; V.k = 900; V.ox = innerWidth/2 - (33.3 + 180)*900; V.oy = innerHeight/2 - (90 - 37)*900; g.ciz(); });
          await y.waitForTimeout(1500);
          const ar = await y.evaluate(() => window.__gercek.durum().arazi), yeni = arazIstek.slice(ilk);
          // hizli yakinlasma (1 s'de k 20 -> 3000): ara seviyelerin dosemeleri istenmez, yalniz son gorunum (eskiden ~300-400 istek)
          const ilk2 = arazIstek.length;
          await y.evaluate(() => new Promise(ok => { const g = window.__gercek, V = g.V, b0 = performance.now();
            const adim = () => { const t = Math.min(1, (performance.now() - b0)/1000), k = 20*(3000/20)**t;
              V.k = k; V.ox = innerWidth/2 - (35 + 180)*k; V.oy = innerHeight/2 - (90 - 38)*k; g.ciz(); t < 1 ? requestAnimationFrame(adim) : ok(); };
            requestAnimationFrame(adim); }));
          await y.waitForTimeout(1500);
          const hiz = arazIstek.length - ilk2, pk = await y.evaluate(() => window.__gercek.S.piksel);
          denetle("gercek: hizli yakinlasmada yalniz son gorunumun dosemeleri istenir, eski piksel ayari yok sayilir", hiz > 0 && hiz <= 60 && pk === false, JSON.stringify({ istek: hiz, piksel: pk }));
          denetle("gercek: yakinda gercek yukseklik dosemeleri istenir, ag yokken bozulmaz", ar.gerek && ar.z >= 10 && yeni.length > 0 && yeni.every(u => /\/terrarium\/\d+\/\d+\/\d+\.png$/.test(u)) && (ar.dos["-1"] || 0) > 0, JSON.stringify({ ...ar, istek: yeni.length, ornek: yeni[0] }));
        }
        // Buradan bak (26 Aralik): ag kesikken arazi atlasin yuksekliginden kurulur, gok dogru (ephem 4.2 ile hesaplanan yerler), fotograf metni HTML sayilmaz
        { const uydu = []; await y.route("**/tiles.maps.eox.at/**", r => { uydu.push(r.request().url()); return r.abort(); });
          await y.route("**/thumb.ornek/**", r => r.fulfill({ status: 200, contentType: "image/png", body: fs.readFileSync(path.join(KOK, "icons/icon-192.png")) }));
          await y.route("**/commons.wikimedia.org/**", r => r.fulfill({ status: 200, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({ query: { pages: [1, 2, 3, 4].map(i => ({ title: `File:${["Vadi 1", "Vadi 2", "Brintesia circe, Giresun", "Konferans"][i - 1]}.jpg`, coordinates: [{ lat: 38.65, lon: 34.83 + i/50 }], imageinfo: [{ width: 1600, height: 900, thumburl: "https://thumb.ornek/330px-a.jpg", url: "https://thumb.ornek/a.jpg", descriptionurl: "https://commons.wikimedia.org/wiki/x", extmetadata: { Categories: { value: ["Landscapes of Turkey", "Quality images", "Brintesia circe|Landscapes of Turkey|Quality images", "Self-published work"][i - 1] }, Artist: { value: '<b>Ada</b><img src=x onerror="window.__kotu=1">' }, LicenseShortName: { value: "CC BY 4.0" }, LicenseUrl: { value: "javascript:window.__kotu=2" } } }] })) } }) }));
          await y.keyboard.press("Escape"); await y.waitForTimeout(300);
          await y.evaluate(() => { const g = window.__gercek, V = g.V; V.k = 60; V.ox = innerWidth/2 - (34.83 + 180)*60; V.oy = 400 - (90 - 38.64)*60; g.ciz(); }); await y.waitForTimeout(500);
          const q = await ekr(34.83, 38.64); await y.touchscreen.tap(q.x, q.y); await y.waitForFunction(() => !document.querySelector("#cagri").hidden && !/yükleniyor/.test(document.querySelector("#cagri").textContent), null, { timeout: 10000 }).catch(() => {}); await y.waitForTimeout(600);
          await y.evaluate(() => document.querySelector("#cagri").click()); await y.waitForFunction(() => window.__gercek.durum().detay, null, { timeout: 15000 }).catch(() => {}); await y.waitForTimeout(600); await y.evaluate(() => document.querySelector(".bak-buradan").click());
          const bh = await y.waitForFunction(() => window.Bak && window.Bak._.durum().hazir && window.Bak._.durum().foto === 2 && !/iniyor/.test(document.querySelector("#bak-durum").textContent), null, { timeout: 40000 }).then(() => true, () => false);
          const bd = bh ? await y.evaluate(async () => { const B = window.Bak, bek = () => new Promise(r => setTimeout(r, 400)); B._.git(Date.UTC(2026, 5, 21, 12)); await bek(); const d = B._.durum(), H = window.BakHesap, a = H.cisim("ay", { lat: 40.07, lon: 29.22 }, Date.UTC(2027, 0, 15, 19)); return { h0: d.h0, tz: d.tz, saat: d.saat, g: d.gunes, a: [a.az, a.gercek], tut: H.ortme(H.cisim("gunes", { lat: 25.5, lon: 33.2 }, Date.UTC(2027, 7, 2, 10, 7)), H.cisim("ay", { lat: 25.5, lon: 33.2 }, Date.UTC(2027, 7, 2, 10, 7))), not: document.querySelector("#bak-durum").textContent }; }) : {};
          denetle("gercek: Buradan bak aciliyor, ag kesikken arazi atlasin yuksekliginden, kaynak yalniz son yer", bh && Math.abs(bd.h0 - 1130) < 150 && /İnternet yok/.test(bd.not) && uydu.length === 216, JSON.stringify({ h0: bd.h0, not: bd.not, uydu: uydu.length }));
          denetle("gercek: Gunes, Ay, tutulma ve yerel saat dogru", bh && Math.abs(bd.g.az - 252.617) < .05 && Math.abs(bd.g.al - 57.123) < .05 && Math.abs(bd.a[0] - 252.209) < .06 && Math.abs(bd.a[1] - 39.781) < .06 && bd.tut === 1 && bd.saat === "15.00", JSON.stringify(bd));
          await y.evaluate(() => { const b = document.querySelector("#bak-foto button"); if (b) b.click(); }); await y.waitForTimeout(600);
          const bf = await y.evaluate(() => ({ yazi: (document.querySelector("#bak-serit figcaption") || {}).textContent, kotu: window.__kotu, js: !!document.querySelector('#bak a[href^="javascript"]') }));
          await y.goBack(); await y.waitForTimeout(300); const g1 = await y.evaluate(() => window.Bak.acik() && document.querySelector("#bak-buyuk").hidden); await y.goBack(); const g2 = await y.waitForFunction(() => !window.Bak.acik() && !!window.__gercek.durum().detay, null, { timeout: 5000 }).then(() => true, () => false);
          denetle("gercek: fotograf yoreyi gosterir (kelebek ve ilgisiz elenir), en yakin once, cekeni ve lisansiyla, disaridan gelen metin HTML sayilmaz; geri tusu sirayla kapatir", /^Vadi 1.*Ada.*CC BY 4\.0/.test(bf.yazi || "") && !bf.kotu && !bf.js && g1 && g2, JSON.stringify({ ...bf, g1, g2 }));
          // keskin goruntu: gecersiz anahtar silinir, 10 m'lik kaynaga donulur, form nedenini yazar
          const esri = []; await y.route("**/ibasemaps-api.arcgis.com/**", r => { esri.push(r.request().url()); return r.fulfill({ status: 200, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: '{"error":{"code":498,"message":"Token Invalid."}}' }); });
          await y.evaluate(() => document.querySelector(".bak-buradan").click()); await y.waitForTimeout(500); await y.evaluate(() => document.querySelector("#bak-keskin").click()); await y.fill("#bak-anahtar-k", "yanlis&x"); const u0 = uydu.length; await y.evaluate(() => document.querySelector("#bak-anahtar button[type=submit]").click());
          const ae = await y.waitForFunction(() => /kabul etmedi/.test(document.querySelector("#bak-anahtar-not").textContent) && !document.querySelector("#bak-anahtar").hidden, null, { timeout: 20000 }).then(() => true, () => false); await y.waitForTimeout(1500);
          denetle("gercek: gecersiz Esri anahtari silinir, Sentinel-2'ye donulur", ae && /token=yanlis%26x$/.test(esri[0] || "") && uydu.length > u0 && await y.evaluate(() => localStorage.getItem("gercek-esri") === null), JSON.stringify({ ae, esri: esri.length, uydu: uydu.length - u0 }));
          // Yerden (29 Aralik: "insan gozunden yani yerden gorme"): sokak fotografi. Resim: ortadaki 30 derece kirmizi, gerisi mavi; kameranin pusulasi 90
          { const pano = Buffer.from(await y.evaluate(() => { const c = document.createElement("canvas"); c.width = 720; c.height = 360; const x = c.getContext("2d"); x.fillStyle = "#00f"; x.fillRect(0, 0, 720, 360); x.fillStyle = "#f00"; x.fillRect(330, 0, 60, 360); return c.toDataURL("image/png").split(",")[1]; }), "base64"), cors = { "access-control-allow-origin": "*" };
            const oge = (id, dlon, pan, yon, kim, ev) => ({ id, geometry: { coordinates: [34.83 + dlon, 38.64] }, links: [{ rel: "license", href: "javascript:window.__kotu=3" }], assets: Object.fromEntries(["sd", "thumb"].map(k => [k, { href: `https://${ev}/${id}.png` }])), properties: { "view:azimuth": yon, license: "CC-BY-SA-4.0", datetime: "2024-05-06T10:00:00Z", "geovisio:producer": kim, "pers:interior_orientation": pan ? { field_of_view: 360 } : {} } });
            const L = [oge("yok", 0, true, 0, "x", "yok.ornek"), oge("bir", .0001, true, 90, '<img src=x onerror="window.__kotu=4">ada@posta.ornek', "foto.ornek"), oge("iki", .0003, true, 90, "ada", "foto.ornek"), oge("duz", .00005, false, 0, "ada", "foto.ornek")];
            await y.route("**/api.panoramax.xyz/**", r => r.fulfill({ status: 200, contentType: "application/json", headers: cors, body: JSON.stringify({ features: L }) })); await y.route("**/foto.ornek/**", r => r.fulfill({ status: 200, contentType: "image/png", headers: cors, body: pano })); await y.route("**/yok.ornek/**", r => r.fulfill({ status: 404, headers: cors, body: "" }));
            const map = []; await y.route("**/graph.mapillary.com/**", r => { const u = new URL(r.request().url()), a = u.searchParams.get("access_token"); map.push(u.href); if (/yanlis/.test(a)) return r.fulfill({ status: 400, contentType: "application/json", headers: cors, body: '{"error":{"code":190}}' });
              const [b0, b1, b2, b3] = u.searchParams.get("bbox").split(",").map(Number), ic = b0 < 34.8299 && b2 > 34.8299 && b1 < 38.64 && b3 > 38.64, eyfel = b0 > 2 && b2 < 3; if ((b2 - b0)*(b3 - b1) >= .01) return r.fulfill({ status: 400, headers: cors, body: "{}" });
              return r.fulfill({ status: 200, contentType: "application/json", headers: cors, body: JSON.stringify({ data: /secret/.test(a) ? [] : eyfel ? [{ id: "1" }] : ic ? [{ id: "77", is_pano: true, captured_at: 1.7e12, computed_compass_angle: 90, computed_geometry: { coordinates: [34.82999, 38.64] }, thumb_256_url: "https://foto.ornek/m.png", thumb_2048_url: "https://foto.ornek/m.png", creator: { username: "mapci" } }] : [] }) }); });
            await y.evaluate(() => { document.querySelector("#bak-anahtar").hidden = true; const n = window.Bak._.durum().n; n.lat = 38.64; n.lon = 34.83; document.querySelector("#bak-yerden").click(); });
            const ya = await y.waitForFunction(() => window.Yerden && window.Yerden._.durum().dw, null, { timeout: 15000 }).then(() => true, () => false);
            const renk = a => y.evaluate(a => new Promise(ok => { window.Yerden._.bak(a, 0); requestAnimationFrame(() => { const c = document.querySelector("#yer-cv"), g = c.getContext("webgl2"), b = new Uint8Array(4); g.readPixels(c.width >> 1, c.height >> 1, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); ok([b[0], b[2]].join()); }); }), a);
            const yd = ya ? { d: await y.evaluate(() => window.Yerden._.durum()), on: await renk(90), arka: await renk(270), sol: await renk(60), kim: await y.evaluate(() => document.querySelector("#yer-kim").textContent), kotu: await y.evaluate(() => [window.__kotu, !!document.querySelector('#yerden a[href^="javascript"]')].join()) } : {};
            denetle("yerden: en yakin 360 fotograf acilir (dosyasi olmayan atlanir), pusula dogru, komsuya ok; cekenin e-postasi ve HTML'i yazilmaz", ya && yd.d.id === "pbir" && yd.on === "255,0" && yd.arka === "0,255" && yd.sol === "0,255" && yd.d.ok.length === 1 && yd.d.ok[0][0] === "piki" && Math.abs(yd.d.ok[0][1] - 90) < 1 && /ada · CC-BY-SA/.test(yd.kim) && !/posta/.test(yd.kim) && yd.kotu === ",false", JSON.stringify(yd));
            const du = ya ? await y.evaluate(() => { const D = window.Yerden._.durus, a = D({ yon: 0, don: [Math.PI/2 + .1, 0, 0] }), b = D({ yon: 90, don: [Math.PI/2 + .1, 0, 0] }); return [a[8], b[8], b[6]].map(v => +v.toFixed(3)); }) : [];
            // yanlis anahtar ve Client Secret (kabul edilir ama bos doner) kaydedilmez, nedeni yazilir; dogru anahtar kaydedilir ve Mapillary fotografi acilir
            await y.evaluate(() => document.querySelector("#yer-ekle").click());
            const gir = async (a, re) => { await y.fill("#yer-form-k", a); await y.evaluate(() => document.querySelector("#yer-form button[type=submit]").click()); return y.waitForFunction(re => !document.querySelector("#yer-form").hidden && new RegExp(re).test(document.querySelector("#yer-form-not").textContent), re, { timeout: 10000 }).then(() => y.evaluate(() => localStorage.getItem("gercek-mapillary") === null), () => false); };
            const mf = await gir("MLY|yanlis", "kabul etmedi") && await gir("MLY|secret", "Client Secret"); await y.fill("#yer-form-k", "MLY|dogru"); await y.evaluate(() => document.querySelector("#yer-form button[type=submit]").click());
            const md = await y.waitForFunction(() => document.querySelector("#yer-form").hidden && window.Yerden._.durum().id === "m77" && window.Yerden._.durum().dw && /mapci/.test(document.querySelector("#yer-kim").textContent), null, { timeout: 10000 }).then(() => y.evaluate(() => localStorage.getItem("gercek-mapillary") === "MLY|dogru"), () => false);
            await y.evaluate(() => { localStorage.removeItem("gercek-mapillary"); document.querySelector("#yer-ekle").click(); });
            const gz = await y.evaluate(() => { const a = document.querySelector("#yer-google"); a.addEventListener("click", e => e.preventDefault(), { once: true }); a.click(); return a.href; });
            await y.goBack(); await y.waitForTimeout(300); const k1 = await y.evaluate(() => window.Yerden.acik() && document.querySelector("#yer-form").hidden); await y.goBack(); await y.waitForTimeout(300); const k2 = await y.evaluate(() => !window.Yerden.acik() && window.Bak.acik());
            denetle("yerden: Mapillary durusu (egiklik; pusulayla celisirse kullanilmaz), yanlis anahtar ve Client Secret kaydedilmez, dogrusuyla fotograf gelir, Google baglantisi, geri tusu sirayla", du.join() === "-0.1,0,1" && mf && md && /map_action=pano&viewpoint=38\.64/.test(gz) && k1 && k2, JSON.stringify({ du, mf, md, map: map.length, gz, k1, k2 })); }
          await y.evaluate(() => window.Bak.kapat()); }
      } else denetle("gercek: aciliyor", false);
      denetle("gercek: sayfa hatasi yok", gh.length === 0, gh.join(" | "));
      await y.close(); }

    // gok kipi (23 Aralik): noktadan giris, cizim, kadran, kart, olay, geri tusu; hesap sayfada denetlenir
    { const g = () => p.evaluate(() => { const d = window.Gok._.durum(); return { t: d.t, lat: d.n && d.n.lat, fov: d.fov, levha: d.levha, acik: window.Gok.acik(), izle: d.izle }; });
      await p.tap("#gok-ac"); const acildi = await p.waitForFunction(() => window.Gok && window.Gok.acik() && document.body.classList.contains("gokte-tam"), null, { timeout: 15000 }).then(() => true, () => false);
      denetle("gok: dugmeyle aciliyor", acildi);
      if (acildi) {
        const h = await p.evaluate(async () => { const H = window.Gok._.hesap(), aci = (a, b) => window.GokHesap.aci(a, b) * 180 / Math.PI, durum = new Float32Array(await (await fetch("data/gok_durum.bin")).arrayBuffer());
          let fark = 0; for (const k of [0, 777, 1998]) { const c = H.parca(k); for (let i = 0; i < 4; i++) fark = Math.max(fark, aci([0,1,2].map(q => c[24 * H.J.adim + 6 * i + q]), [0,1,2].map(q => durum[24 * (k + 1) + 6 * i + q]))); }
          const y = { lat: 24, lon: -29 }, T = H.gunesTutulmasi(119.36, y), e = { lat: 0, lon: 0 }, a = H.dogusBatis(0, 0, e, 20), b = H.dogusBatis(0, a.dogus + .01, e, 20), o = H.gorunen(3, .5, { lat: 38, lon: 0 }).al;
          return { fark, tut: T && T.tur, ust: b.batis - a.dogus, ogle: o, tarih: H.tarih(H.zaman(500, 1, 29 - (500 % 4 ? 1 : 0), 13.5, 40), 40) }; });
        denetle("gok: telefonun hesabi ureticinin 1000 yillik kosusuyla ayni (< 0,1 derece)", h.fark < .1, h.fark.toFixed(3));
        denetle("gok: bilinen tam tutulma, ic ayin 3,6 gunluk gecisi, ekinoks oglesi ve takvim", h.tut === "tam" && Math.abs(h.ust - 3.62) < .1 && Math.abs(h.ogle - 52) < 1 && h.tarih.yil === 500 && h.tarih.ay === 1 && Math.abs(h.tarih.saat - 13.5) < .01, JSON.stringify(h));
        // arazi: yukseklik atlasin pikseliyle, kuzey ufku ham yukseklik verisinden bagimsiz hesapla karsilastirilir
        const ar = await p.waitForFunction(() => { const d = window.Gok._.durum(); return d.arazi && d.arazi.ay >= 0; }, null, { timeout: 15000 }).then(() => true, () => false);
        denetle("arazi: gokle birlikte kuruluyor", ar && await p.evaluate(() => { const c = document.getElementById("arazi-cv"); return c.classList.contains("hazir"); }));
        const av = await p.evaluate(async () => { const D = window.__atlas.D, B = D.B, ust = D.doku.yukseklik_ust, n = { lat: 38.98, lon: 15.31 }, im = await createImageBitmap(await (await fetch("data/yukseklik.png")).blob()), c = document.createElement("canvas"); c.width = im.width; c.height = im.height; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0);
          const m = (la, lo) => { const v = x.getImageData(Math.floor((lo - B[0]) / (B[2] - B[0]) * im.width), Math.floor((B[3] - la) / (B[3] - B[1]) * im.height), 1, 1).data[0] / 255; return v * v * ust; }, R = window.Gok._.hesap().R * 1000, h0 = m(n.lat, n.lon); let u = -9;
          for (let d = 8000; d < 2e5; d += 1500) u = Math.max(u, Math.atan2(m(n.lat + d / R * 180 / Math.PI, n.lon) - h0 - d * d * .87 / 2 / R, d) * 180 / Math.PI);
          const eski = localStorage.getItem("gok-an"), y0 = window.Gok._.durum().n; const A = window.Gok._.araziDene; await A(n, B, ust); const r = { agac: window.Gok._.durum().arazi.bit.reduce((s, b) => s + (/^(igne|yaprakli)/.test(b[0]) ? b[1] : 0), 0), rakim: window.Gok._.durum().arazi.rakim, veri: h0, ufuk: window.Gok._.durum().araziUfuk(0), veriUfuk: u }; await A(y0, B, ust); return r; });
        denetle("arazi: yukseklik ve kuzeydeki dagin ufuk acisi atlas verisiyle ayni, ormanda agac var", av.agac > 1000 && Math.abs(av.rakim - av.veri) < 60 && av.veriUfuk > 2 && Math.abs(av.ufuk - av.veriUfuk) < 1, JSON.stringify(av));
        // su duz durur: buzul daginda goletler yamaca yapismaz, fiyort suyu deniz duzeyinde (26 Aralik'tan once yana egim 0,30 ve 0,21, en alcak su -554 m)
        const suD = await p.evaluate(async () => { const D = window.__atlas.D, G = window.Gok._, y0 = G.durum().n, r = {}; for (const [ad, n] of [["dag", { lat: 52.11, lon: 27.643 }], ["fiyort", { lat: 61.941, lon: 10.467 }]]) { await G.araziDene(n, D.B, D.doku.yukseklik_ust); r[ad] = G.durum().araziSu(); } await G.araziDene(y0, D.B, D.doku.yukseklik_ust); return r; });
        denetle("arazi: goletler yamaca yapismiyor, fiyort suyu deniz duzeyinde", suD.dag.say > 300 && suD.dag.egim < .13 && suD.fiyort.say > 50 && suD.fiyort.egim < .13 && suD.fiyort.alt >= -.5, JSON.stringify(suD));
        // zemin kurulunca ekran karti kuyrugunda birikmis is kalmamali (25 Aralik: bitki resimleri 9-22 sn bekletiyordu)
        const kuy = await p.evaluate(() => { const t = performance.now(); document.getElementById("gok-cv").getContext("2d").getImageData(0, 0, 1, 1); return performance.now() - t; });
        denetle("gok: zemin kurulunca ekran kartinda birikmis is yok (< 3 sn)", kuy < 3000, kuy.toFixed(0) + " ms");
        // boyanan resimler saklanir, sonraki acilista boyanmaz; saklanan kopya ayni olcude ve kutulari gecerli
        const skl = await p.evaluate(async () => { for (const z0 = performance.now(); performance.now() - z0 < 15000; await new Promise(r => setTimeout(r, 300))) { const d = await window.AraziDoku.oku(); if (d) return { w: d.cv.width, k: d.kutu.length, dar: [...d.kutu].filter((v, i) => i % 4 === 2 && v > d.kutu[i - 2]).length, ms: Math.round(performance.now() - z0) }; } return { yok: (await caches.keys()).join() }; });
        denetle("arazi: boyanan resimler cihazda saklaniyor", skl.w === 2048 && skl.k === 192 && skl.dar === 48, JSON.stringify(skl));
        const renk = await p.evaluate(() => { const c = document.getElementById("gok-cv"), x = c.getContext("2d"), S = new Set(); for (let i = 0; i < 60; i++) S.add(x.getImageData(c.width * .5, c.height * i / 60, 1, 1).data.join()); return S.size; });
        denetle("gok: cizildi", renk > 8, String(renk));
        const k = await p.locator("#gok-kadran").boundingBox(), t0 = (await g()).t; await p.mouse.move(k.x + 250, k.y + 30); await p.mouse.down(); await p.mouse.move(k.x + 130, k.y + 30, { steps: 6 }); await bekle(120); await p.mouse.up(); await bekle(300);
        const t1 = (await g()).t; denetle("gok: kadran zamani sariyor", t1 - t0 > .2 && t1 - t0 < .6, (t1 - t0).toFixed(3));
        // surerken dongu ikiye katlanmamali (23 Aralik takilmasi): kare sayisi ekraninkini gecemez
        const ak = await p.evaluate(async () => { const b = window.Gok._.durum(); document.querySelector('[data-hiz="2"]').click(); let n = 0; const z0 = performance.now(); while (performance.now() - z0 < 1500) { await new Promise(r => requestAnimationFrame(r)); n++; } const s = window.Gok._.durum(); document.getElementById("gok-oynat").click(); const dur = window.Gok._.durum().t; await new Promise(r => setTimeout(r, 300)); return { kare: s.kareSay - b.kareSay, ekran: n, gun: s.t - b.t, durdu: window.Gok._.durum().t === dur }; });
        denetle("gok: 2x akis saniyede 2 saat, kare basina tek cizim, durunca duruyor", ak.kare <= ak.ekran + 3 && ak.gun > .02 && ak.gun < .14 && ak.durdu, JSON.stringify(ak));
        const t1b = (await g()).t; await p.tap("#gok-birim"); await p.mouse.move(k.x + 250, k.y + 30); await p.mouse.down(); await p.mouse.move(k.x + 100, k.y + 30, { steps: 6 }); await bekle(120); await p.mouse.up(); await bekle(700);
        const t2 = (await g()).t; denetle("gok: gun kadrani tam gun atliyor", Math.abs(t2 - t1b - 3) < 1e-6, (t2 - t1b).toFixed(4));
        await p.tap("#gok-olay-ac"); await bekle(1500); const ol = await p.locator("#gok-liste button.olay").count(); denetle("gok: olay listesi dolu", ol > 3, String(ol));
        // takvim disi ornek: uc ay birden Gunes'in onunde; kapaninca takvim, yer ve an aynen geri gelir
        const oz = () => p.evaluate(() => { const H = window.Gok._.hesap(), q = window.Gok._.durum(); return { t: q.t, n: q.n, fov: q.fov, ornek: q.ornek, levha: q.levha, son: H.son, kay: H.J.gun_kay || 0, pay: [0, 1, 2].map(i => H.ortme(i, q.t, q.n).pay), saat: document.querySelector("#gok-an").innerText.slice(0, 5), kara: H.tarih(q.t, q.n.lon).saat }; });
        const o0 = await oz(); await p.tap('[data-ornek="ac"]'); await p.waitForFunction(() => window.Gok._.durum().ornek, null, { timeout: 15000 }).catch(() => {}); await bekle(1500); const o1 = await oz();
        denetle("gok: uclu gecis ornegi uc ayi da Gunes'in onunde gosteriyor, saat tam gune oturuyor", o1.ornek && o1.pay.every(x => x > .005) && o1.fov < 3 && Number.isInteger(o1.kay) && o1.kay > 0, JSON.stringify(o1));
        await p.goBack(); await bekle(800); if ((await oz()).ornek) { await p.goBack(); await bekle(800); } const o2 = await oz();
        denetle("gok: ornekten cikinca takvim, yer ve an aynen geri", !o2.ornek && await p.evaluate(() => window.Gok.acik()) && o2.t === o0.t && o2.son === o0.son && o2.n.lat === o0.n.lat && o2.kay === 0, JSON.stringify(o2));
        await p.tap("#gok-olay-ac"); await bekle(1500);
        await p.locator("#gok-liste .olay-s:not(.yok) button.olay").first().tap(); await bekle(900); const d1 = await g(); denetle("gok: olaya gidiyor", d1.t > t2 && d1.fov < 20 && !d1.levha, JSON.stringify(d1));
        await p.goBack(); await bekle(500); await p.waitForFunction(() => window.Gok._.durum().fov > 60, null, { timeout: 10000 }).catch(() => {}); await bekle(200); const d2 = await g(); await p.tap('#gok-aylar [data-ay="2"]'); await bekle(700); if (!(await g()).levha) await p.tap('#gok-aylar [data-ay="2"]'); await bekle(400); const d3 = await g();
        await p.goBack(); await bekle(400); const d4 = await g();
        // uzay gorunumu: acilir, ucu de ve gezegen ekranda, kureler cizili, yaklasir; geri once tume, sonra goge doner
        await p.tap('[data-gorunus="uzay"]'); const uz = await p.waitForFunction(() => window.Gok._.durum().uzayda, null, { timeout: 10000 }).then(() => true, () => false); await bekle(1800);
        const u1 = await p.evaluate(() => { const d = window.Gok._.durum(); return { D: d.kamera && d.kamera.D, c: (d.uzayAnlik || []).filter(o => o.x > 0 && o.x < innerWidth && o.y > 60 && o.y < innerHeight - 180).length, p: (d.uzayAnlik || []).find(o => o.i < 0) }; });
        denetle("uzay: aciliyor, gezegen ve uc ay ekranda", uz && u1.c === 4, JSON.stringify(u1));
        await p.touchscreen.tap(u1.p.x, u1.p.y); await bekle(1600); const u2 = await p.evaluate(() => { const d = window.Gok._.durum(); return { D: d.kamera.D, r: d.uzayAnlik.find(o => o.i < 0).r }; });
        await p.goBack(); await bekle(1300); const u3 = await p.evaluate(() => window.Gok._.durum().kamera.D); await p.goBack(); await bekle(500); const u4 = await p.evaluate(() => ({ u: window.Gok._.durum().uzayda, a: window.Gok.acik() }));
        denetle("uzay: gezegene yaklasiyor; geri once tume, sonra goge", u2.D < 4e4 && u2.r > 60 && u3 > 1e6 && !u4.u && u4.a, JSON.stringify({ u2, u3, u4 }));
        await p.goBack(); await bekle(800);
        const son = await p.evaluate(() => ({ acik: window.Gok.acik(), gizli: document.getElementById("gok").hidden, harita: getComputedStyle(document.getElementById("harita")).opacity }));
        denetle("gok: geri tusu once durbunu, sonra karti, sonra gogu kapatir", d2.acik && d2.fov > 20 && d3.levha === "gok-ay" && d4.acik && !d4.levha && !son.acik && son.gizli && son.harita === "1", JSON.stringify({ d2, d3, d4, son })); } }
        // tutulma yolu: olay listesinden haritaya; yol merkezi, kenari ve izgarasi tek nokta hesabiyla ayni; dokunus, sonraki, goge gecis, geri
        await p.tap("#gok-ac"); await p.waitForFunction(() => window.Gok.acik()); await bekle(900); await p.evaluate(() => window.Gok._.git(20)); await p.tap("#gok-olay-ac"); await p.waitForSelector("[data-harita]", { timeout: 10000 }); await p.tap('#gok-olay [data-tur="gunes"]'); await p.locator(".olay-s:not(.yok) [data-harita]").first().tap();
        const ty = await p.waitForFunction(() => document.querySelector("#tut-golge path"), null, { timeout: 15000 }).then(() => true, () => false); await bekle(700);
        const tb = await p.evaluate(() => ({ gok: window.Gok.acik(), sinif: document.body.className, ad: document.querySelector("#tut-ad").textContent, yaz: document.querySelector("#tut-tarih").textContent, sag: document.querySelector("#tut-yazi").childElementCount }));
        denetle("tutulma: olay listesinden haritaya geciyor", ty && !tb.gok && /tutulma/.test(tb.sinif) && /tutulması/.test(tb.ad) && tb.sag > 2, JSON.stringify(tb));
        const th = await p.evaluate(() => { const H = window.Gok.hesap(), h = window.Tutulma.hesap(H, window.__atlas.D.B), r = { n: 0, mer: 0, disi: 0, izg: 0, tur: [] }; let t = 0;
          for (let k = 0; k < 4; k++) { const s = h.ara(t, 1), Y = h.yol(s), G = h.izgara(s, 6); t = s.en + 2; r.tur.push(Y.tur);
            for (let i = 20; i < Y.cizgi.length - 20; i += 20) { const m = Y.cizgi[i], o = H.ortme(2, m.t, m), d = Y.cizgi[i + 1], dx = (d.lon - m.lon) * Math.cos(m.lat * Math.PI / 180), dy = d.lat - m.lat, L = Math.hypot(dx, dy), u = 400 / 111.2; r.n++;
              if (o.d < 2e-5) r.mer++; const y = h.yerel(s, { lat: m.lat + dx / L * u, lon: m.lon - dy / L * u / Math.cos(m.lat * Math.PI / 180) }); if (!y || !y.sure) r.disi++; }
            for (let i = 3; i < G.V.length; i += 41) { const y = h.yerel(s, { lat: G.y0 + Math.floor(i / G.nx) * 6, lon: G.x0 + i % G.nx * 6 }); r.izg = Math.max(r.izg, Math.abs(Math.max(0, G.V[i]) - (y ? y.pay : 0))); } } return r; });
        denetle("tutulma: yol merkezi, disi ve ortulme izgarasi tek nokta hesabiyla ayni", th.n > 20 && th.mer === th.n && th.disi === th.n && th.izg < .02, JSON.stringify(th));
        await p.tap("#tut-sonra"); await p.waitForFunction(a => document.querySelector("#tut-tarih").textContent !== a, tb.yaz, { timeout: 10000 }).catch(() => {});
        const yb = await p.locator("#tut-yer b").textContent(); await p.touchscreen.tap(150, 330); await bekle(500); const ty2 = await p.evaluate(() => ({ yaz: document.querySelector("#tut-tarih").textContent, yer: document.querySelector("#tut-yer b").textContent, cagri: document.querySelector("#cagri").hidden }));
        denetle("tutulma: sonraki tutulma ve dokunusla yer degisiyor, balon acilmiyor", ty2.yaz !== tb.yaz && ty2.yer !== yb && ty2.cagri, JSON.stringify(ty2));
        for (let i = 0; i < 12 && await p.locator("#tut-gok").isDisabled(); i++) { await p.tap("#tut-sonra"); await bekle(900); }
        await p.tap("#tut-gok"); await p.waitForFunction(() => window.Gok.acik()); await bekle(1300); const olunca = (f, ms = 10000) => p.waitForFunction(f, null, { timeout: ms }).then(() => bekle(150), () => {});  const tg = await p.evaluate(() => ({ fov: window.Gok._.durum().fov }));
        const tp = await p.evaluate(() => { const d = window.Gok._.durum(); return window.Gok.hesap().ortme(2, d.t, d.n).pay; }); await p.goBack(); await bekle(700); if (await p.evaluate(() => window.Gok.acik())) await p.goBack(); await olunca(() => !window.Gok.acik() && !document.querySelector("#tut-kart").hidden);
        const t5 = await p.evaluate(() => ({ gok: window.Gok.acik(), tut: !document.querySelector("#tut-kart").hidden })); await p.goBack(); await olunca(() => document.querySelector("#tut-kart").hidden && !/tutulma|olcum/.test(document.body.className)); const t6 = await p.evaluate(() => ({ tut: document.querySelector("#tut-kart").hidden, sinif: document.body.className }));
        denetle("tutulma: buradan izle Gunes'e bakiyor, geri once haritaya, sonra kipten cikiyor", tg.fov < 3 && tp > 0 && !t5.gok && t5.tut && t6.tut && !/tutulma|olcum/.test(t6.sinif), JSON.stringify({ fov: tg.fov, tp, t5, t6 }));
        // her olay icin yer: gorunurluk gogun kendi yukseklik hesabiyla ayni; buradan gorunmeyen olay en iyi gorundugu yere goturur
        const olYer = await p.evaluate(() => { const H = window.Gok.hesap(), h = window.Tutulma.hesap(H, window.__atlas.D.B), r = { n: 0, ayni: 0, iyi: [] }; let t = 3;
          for (const tur of ["ay", "ay", "ay", "bulus", "bulus", "bulus"]) { const s = h.araTur(tur, tur === "bulus" ? t * 60 : t, 1); t = tur === "ay" ? s.en + 2 : t + 9;
            for (let la = -70; la <= 80; la += 15) for (let lo = -170; lo < 180; lo += 23) { const n = { lat: la, lon: lo }, o = h.olcu(s, n); let a = -99, b = 99; const K = tur === "ay" ? 12 : 24; let kb = -99; for (let k = 0; k <= K; k++) { const z = s.y0 + (s.y1 - s.y0) * k / K, q = i => H.yon(H.gozlem(i, z, n)).al + .57, v = tur === "ay" ? q(2) : Math.min(q(0), q(1), q(2), 3 * (8 - H.yayilim(z, n))); a = Math.max(a, v); b = Math.min(b, v); kb = Math.max(kb, Math.min(v, -12 - q(3))); }
              if (tur === "bulus") b = kb;
              r.n++; if (Math.abs(a - o[0]) < .01 && (Math.abs(b - o[1]) < .01 || (tur === "bulus" && b < 0 && o[1] < 0))) r.ayni++; }
            const y = h.enIyi(s), g = tur === "ay" ? H.gorunen(2, s.en, y).al : (H.bulusma(s.en, y) || { gunes: 99 }).gunes; r.iyi.push([tur, y.kara, Math.round(g)]); } return r; });
        denetle("olay yeri: gorunurluk gok hesabiyla ayni, en iyi yer olayi goruyor", olYer.n === olYer.ayni && olYer.iyi.every(q => q[1] && (q[0] === "ay" ? q[2] > 5 : q[2] < -11)), JSON.stringify(olYer));
        const yk = [];
        for (const tur of ["ay", "bulus"]) { await p.tap("#gok-ac"); await p.waitForFunction(() => window.Gok.acik()); await bekle(900); await p.evaluate(() => window.Gok._.git(20)); await p.tap("#gok-olay-ac"); await p.waitForSelector("[data-harita]", { timeout: 10000 }); await p.tap(`#gok-olay [data-tur="${tur}"]`);
          const yok = p.locator(".olay-s.yok .olay"), say = await yok.count(); if (say) await yok.first().tap(); else await p.locator("[data-harita]").first().tap();
          await p.waitForFunction(() => document.querySelector("#tut-golge path"), null, { timeout: 15000 }).catch(() => {}); await bekle(500); yk.push(await p.evaluate(() => ({ ad: document.querySelector("#tut-ad").textContent, izle: !document.querySelector("#tut-gok").disabled, gok: window.Gok.acik() })));
          await p.tap("#tut-kapat"); await bekle(300); }
        denetle("olay yeri: ay tutulmasi ve bulusma haritada, gorunen yere gidiyor", /ayın/.test(yk[0].ad) && /buluşması/.test(yk[1].ad) && yk.every(q => q.izle && !q.gok), JSON.stringify(yk));

    // hayvanlar (24 Aralik): Dunyam'in kendi turleri. Sayi haritasi, balon, kart, hayvan sayfasi, goc haritasi, liste, geri tusu
    if (await p.evaluate(() => !!window.Hayvan && [...document.querySelectorAll("#kadran button")].some(b => b.textContent === "Hayvan"))) {
      const sayfa = () => p.evaluate(() => ({ bas: (document.querySelector("#detay:not([hidden]) .d-bas h3") || {}).textContent || "", goc: !document.querySelector("#goc-kart").hidden, alt: document.querySelector("#hud-alt").textContent, yazi: (document.querySelector("#goc-yazi") || {}).textContent || "" }));
      const nokta = (lon, lat) => p.evaluate(([lon, lat]) => { const D = window.__atlas.D, s = window.__atlas.durum(), B = D.B; return [s.ox + (lon - B[0]) / (B[2] - B[0]) * D.W * s.olcek, s.oy + (B[3] - lat) / (B[3] - B[1]) * D.H * s.olcek]; }, [lon, lat]);
      await p.evaluate(() => { for (const id of ["#cagri .c-kapat", "#detay-kapat"]) document.querySelector(id).click(); }); await bekle(400);
      await p.keyboard.press("0"); await bekle(900);
      await p.evaluate(() => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === "Hayvan").click()); await bekle(3500);
      // veri: her yasayan turun yeri kendi kodundan, bugunku toplu dosyadan ve alandan ayni cikar; metinlerde uzun cizgi yok
      const hv = await p.evaluate(async () => { const J = await (await fetch("data/tur.json")).json(), H = window.Hayvan.kur(J, { kalem: () => "", kutular: () => "", tazele: () => {} }); await H.hazirla();
        const K = J.kesit, r = { yas: J.turler.filter(t => !t.sondu && !t.cins).length, son: J.turler.filter(t => t.sondu).length, n: 0, ayni: 0, alan: 0, cizgi: /[\u2013\u2014]/.test(JSON.stringify(J.turler)) };
        for (const id of ["mamut", "12-A", "ada-yilani", "leptomeryx-dogu"]) { const V = await H.goc(id), d = V.dizi(17); let a = 0, k = 0;
          for (let i = 0; i < d.length; i++) if (d[i] === 2) { const la = K[3] - ((i / J.w | 0) + .5) * (K[3] - K[1]) / J.h; a += Math.cos(la * Math.PI / 180) * ((K[2] - K[0]) / J.w * 111.19) ** 2 / 1000;
            if (k++ % 97 === 0) { r.n++; r.ayni += H.burada({ lat: la, lon: K[0] + (i % J.w + .5) * (K[2] - K[0]) / J.w }).some(t => t.id === id); } }
          r.alan = Math.max(r.alan, Math.abs(a / H.ID[id].alanlar[17] - 1)); }
        return r; });
      denetle("hayvan: 118 yasayan, 2 sonen tur; noktadaki liste ve alanlar tur haritalariyla ayni", hv.yas === 118 && hv.son === 2 && hv.n > 20 && hv.n === hv.ayni && hv.alan < .03 && !hv.cizgi, JSON.stringify(hv));
      // boy ve besin zinciri: 120 kara, 23 deniz, 6 gol turunun sayfasinda hayvan ve insan ayni olcekte, cercevenin icinde, resmi iniyor; av ile dusman listeleri karsilikli
      const bz = await p.evaluate(async () => { const J = await (await fetch("data/tur.json")).json(), H = window.HvT = window.Hayvan.kur(J, { kutular: () => "" }), r = { resim: 0, tasan: [], tek: [], avsiz: [], harita: !!document.querySelector("#hv-harita, #hv-goster") };
        await Promise.all(J.turler.map(async t => { const d = document.createElement("div"); d.innerHTML = H.tur(t.id); const s = d.querySelector(".hv-boy"), [, , G, V] = s.getAttribute("viewBox").split(" ").map(Number), i = s.querySelector("image"), a = k => +i.getAttribute(k);
          if (a("x") < 60 || a("x") + a("width") > G || a("y") < 0 || a("y") + a("height") > V) r.tasan.push(t.id);
          const g = new Image(); g.src = i.getAttribute("href"); await g.decode().then(() => { if (Math.abs(g.naturalWidth / g.naturalHeight / (a("width") / a("height")) - 1) < .04) r.resim++; }, () => {});
          for (const [c, y] of t.av) if (!t.sondu && !H.ID[c].dusman.some(q => q[0] === t.id && q[1] === y)) r.tek.push(t.id + ">" + c);
          for (const [c, y] of t.dusman || []) if (!t.sondu && !H.ID[c].av.some(q => q[0] === t.id && q[1] === y)) r.tek.push(t.id + "<" + c);
          if (t.sinif === "yirtici" && !t.av.length) r.avsiz.push(t.id); })); return r; });
      denetle("hayvan: 149 boy resmi olcekli ve cercevede; av ve dusman karsilikli, her buyuk yirticinin avi var; haritada resim yok", bz.resim === 149 && !bz.tasan.length && !bz.tek.length && !bz.avsiz.length && !bz.harita, JSON.stringify(bz));
      const [hx, hy] = await nokta(10, 45); await p.touchscreen.tap(hx, hy); await bekle(1200);
      const hb = await p.evaluate(() => ({ b: document.querySelector("#cagri b").textContent, alt: document.querySelector("#hud-alt").textContent, res: [...document.querySelectorAll("#hv-dizi img")].filter(i => i.naturalWidth > 0).length }));
      denetle("hayvan: harita okumasi ve balonda tur sayisi, uc resim", /^\d+ hayvan$/.test(hb.b) && /kaç tür/.test(hb.alt) && hb.res === 3, JSON.stringify(hb));
      await p.tap("#cagri"); await bekle(900);
      const hk = await p.evaluate(() => { const k = document.querySelector("#detay-ic"), y = k.querySelector(".hv-yer"); return { cumle: y && y.querySelector(".d-cumle").textContent, n: y ? y.querySelectorAll("figure").length : 0, not: /yalnız bu dünya için tasarlanan 118/.test(y && y.textContent), iklim: !!(y && [...k.querySelectorAll(".d-bolum h4")].some(h => h.textContent === "İklim" && y.compareDocumentPosition(h) & 4)) }; });
      denetle("hayvan: kartta tur listesi ustte, iklim altta, sayinin neyi saydigi yazili", hk.n > 0 && hk.cumle === `Burada ${hk.n} tür yaşıyor.` && hb.b === `${hk.n} hayvan` && hk.not && hk.iklim, JSON.stringify(hk));
      await p.evaluate(() => document.querySelector('#detay-ic button[data-hv="*"]').click()); await bekle(500);
      await p.fill("#hv-ara", "spiro"); const hs = await p.evaluate(() => { const g = () => [...document.querySelectorAll("#detay-ic figure")].filter(f => !f.hidden).map(f => f.dataset.hv), a = g(), i = document.querySelector("#hv-ara"); i.value = ""; i.dispatchEvent(new Event("input", { bubbles: true })); const hep = g().length; document.querySelector('[data-hvsuz="son"]').click(); return { a, hep, son: g().sort() }; });
      denetle("hayvan: butun hayvanlar 149, arama ve suzgec", hs.a.join() === "spirocerus" && hs.hep === 149 && hs.son.join() === "16-B,plesiogulo", JSON.stringify(hs));
      await p.evaluate(() => document.querySelector('#detay-ic figure[data-hv="spirocerus"]').click()); await p.waitForFunction(() => { const i = document.querySelector(".hv-res"); return i && i.naturalWidth === 800; }, null, { timeout: 8000 }).catch(() => {});
      // sayfa hayvanin resmiyle acilir; "Boyu" ayni yerde, ayni boyutta karsilastirmayi gosterir, "Resim" geri getirir
      const gb = await p.evaluate(() => { const g = () => ["hv-res", "hv-boy"].map(c => { const r = document.querySelector("#detay-ic ." + c).getBoundingClientRect(); return [Math.round(r.top), Math.round(r.height)]; }), bas = b => document.querySelector(`#detay-ic [data-hvgor="${b}"]`).click(), a = g(), y = document.querySelector('[data-hvgor="boy"]').getBoundingClientRect(); bas("boy"); const b = g(); bas("resim"); return { a, b, c: g(), alt: Math.round(y.bottom), h: innerHeight }; });
      denetle("hayvan: sayfa resimle aciliyor, Boyu dugmesi ilk ekranda ve karsilastirma ayni yerde", gb.a[0][1] > 150 && gb.a[1][1] === 0 && gb.b[0][1] === 0 && Math.abs(gb.b[1][0] - gb.a[0][0]) < 2 && Math.abs(gb.b[1][1] - gb.a[0][1]) < 3 && gb.c[1][1] === 0 && gb.alt < gb.h, JSON.stringify(gb));
      // kunye: 149 turde on satir ve iki olcek, bos satir yok, tasma yok; uzun tarif kapali baslar
      const ky = await p.evaluate(async () => { const J = await (await fetch("data/tur.json")).json(), bozuk = []; for(const t of J.turler){ const d = document.createElement("div"); d.innerHTML = HvT.tur(t.id);
          const dd = [...d.querySelectorAll(".hv-ky dd")].map(x => x.textContent.trim()), n = [...d.querySelectorAll(".hv-olc")].map(o => o.querySelectorAll("i.d").length); if(dd.length !== 10 || dd.some(x => !x || /undefined|NaN/.test(x)) || n.join() !== t.kunye.slice(9).join()) bozuk.push(t.id); }
        const k = document.querySelector("#detay-ic .hv-ky"), g = document.querySelector("#detay-ic .hv-gr"), p0 = g.getBoundingClientRect().height; g.querySelector("summary").click(); const p1 = g.getBoundingClientRect().height; g.querySelector("summary").click();
        return { n: J.turler.length, bozuk, tasma: k.scrollWidth - k.clientWidth, kapali: p0, acik: p1, ad: [...k.querySelectorAll("dt")].map(x => x.textContent) }; });
      denetle("hayvan: 149 kunye tam (sesi ve zayif yani hepsinde), gorunusu kapali basliyor ve aciliyor", ky.n === 149 && !ky.bozuk.length && ky.tasma <= 0 && ky.kapali < 60 && ky.acik > ky.kapali + 40 && ky.ad.includes("Sesi") && ky.ad.includes("Zayıf yanı"), JSON.stringify(ky));
      // dusmanina dokununca onun sayfasi, orada avlari; geri tusu bu sayfaya
      const av0 = await p.evaluate(() => { const b = [...document.querySelectorAll("#detay-ic .d-bolum")].find(x => /^Düşmanları/.test((x.querySelector("h4") || x).textContent.trim())), f = b && b.querySelector("figure"); if (f) f.click(); return f ? f.dataset.hv : ""; }); await bekle(500);
      const av1 = await p.evaluate(() => { const b = [...document.querySelectorAll("#detay-ic .d-bolum")].find(x => /^Avları/.test((x.querySelector("h4") || x).textContent.trim())); return { bas: document.querySelector("#detay .d-bas h3").textContent, av: b ? [...b.querySelectorAll("figure")].map(f => f.dataset.hv) : [] }; });
      // yerler eskidi mi: iz iki kodda ayni; atlas degisince uyari cikar, degismeyince cikmaz. Kutuda agirlik iki kez yazmaz
      const ez = await p.evaluate(async () => { const al = async a => (await fetch("data/" + a)).json(), J = await al("tur.json"), A = (await al("atlas.json")).data.regions.global, B = (await al("bitki.json")).biyomlar;
        const iz = window.Hayvan.iz(A, B), H = z => window.Hayvan.kur({ ...J, iz: z }, { kutular: a => JSON.stringify(a), iz: () => iz }), P = { ...A, aylik: { ...A.aylik, P: { ...A.aylik.P, data: "B" + A.aylik.P.data.slice(1) } } };
        const cift = J.turler.filter(t => { const m = /\[\["([^"]*)","([^"]*)"/.exec(H(J.iz).tur(t.id)); return m && m[2].split(" ").includes(m[1]) && !/ ile /.test(m[2]); }).map(t => t.id);
        return { iz, veri: J.iz, ayni: H(iz).eskiNot(), eski: /yerleri eski/.test(H("0").tur("spirocerus")), yagis: window.Hayvan.iz(P, B) !== iz, cift, kutu: /\[\["[^\]]*\]/.exec(H(iz).tur("synthetoceras"))[0] }; });
      const ip = require("child_process").spawnSync("python3", [path.join(__dirname, "../../uretim/hayvan/iz.py")], { encoding: "utf8" }).stdout || "";
      denetle("hayvan: atlas degisince yerler eski uyarisi, iz iki kodda ayni; agirlik iki kez yazmaz", ez.ayni === "" && ez.eski && ez.yagis && !ez.cift.length && ip.includes("atlas " + ez.iz), JSON.stringify({ ...ez, ip: ip.trim(), durum: ez.iz === ez.veri ? "guncel" : "YERLER ESKI" }));
      await p.goBack(); await bekle(500); const av2 = await sayfa();
      denetle("hayvan: dusmanina dokununca sayfasi ve avlari, geri donus", !!av0 && av1.bas !== "Spirocerus" && av1.av.includes("spirocerus") && av2.bas === "Spirocerus", JSON.stringify([av0, av1, av2.bas]));
      await p.waitForFunction(() => { const i = document.querySelector(".hv-res"); return i && i.naturalWidth === 800; }, null, { timeout: 8000 }).catch(() => {});
      const ht = await p.evaluate(() => ({ kutu: [...document.querySelectorAll(".hv-sayi em")].map(e => e.textContent), z: document.querySelectorAll(".hv-z li").length, res: (document.querySelector(".hv-res") || {}).naturalWidth }));
      await p.evaluate(() => document.querySelector("[data-hvgoc]").click()); await p.waitForFunction(() => !document.querySelector("#goc-kart").hidden, null, { timeout: 8000 }).catch(() => {}); await bekle(1500);
      // bugun ve son buzul: turun yeri turuncu; buzulda acilan taban denizin ustunde (deniz pikseli koyulasip grilesir)
      const g0 = await sayfa(), turuncu = q => q[0] > 150 && q[0] > q[2] * 1.6, yer = await p.evaluate(async () => { const V = await window.Hayvan.kur(await (await fetch("data/tur.json")).json(), {}).goc("spirocerus"), d = V.dizi(17), e = V.dizi(16), K = V.kesit, bul = f => { for (let y = 6; y < V.h - 6; y += 3) for (let x = 6; x < V.w - 6; x += 3) { let t = true; for (let a = -4; a <= 4 && t; a += 2) for (let b = -4; b <= 4 && t; b += 2) t = f((y + a) * V.w + x + b); if (t) return [K[0] + (x + .5) * (K[2] - K[0]) / V.w, K[3] - (y + .5) * (K[3] - K[1]) / V.h]; } };
        return [bul(i => d[i] === 2), bul(i => e[i] === 3)]; });
      const oku = async n => { const [x, y] = await nokta(...n); return p.evaluate(([x, y]) => window.__atlas.piksel(x, y), [x, y]); };
      const p0 = await oku(yer[0]), t0 = await oku(yer[1]); await p.tap('[data-gocf="16"]'); await bekle(900); const g1 = await sayfa(), t1 = await oku(yer[1]);
      denetle("hayvan: sayfada dort sayi, tarih, 800 piksel resim; haritada goster turun yerini boyuyor", ht.kutu.length === 4 && ht.z >= 4 && ht.res === 800 && g0.goc && /bugün/.test(g0.alt) && turuncu(p0), JSON.stringify({ ht, g0, p0 }));
      denetle("hayvan: son buzulda deniz 99 m alcak, acilan taban kara gibi ciziliyor", /99 m alçak/.test(g1.yazi) && /son buzul/.test(g1.alt) && Math.abs(t1[0] - 64) < 25 && Math.abs(t1[0] - t0[0]) > 15, JSON.stringify({ g1, t0, t1 }));
      // tarih satiri: kucuk harita dolu; dokununca harita o donemde, cumlesi yazili, yeni vardigi yer acik sari
      await p.tap("#goc-kapat"); await bekle(900); const mini = await p.evaluate(() => [...document.querySelectorAll(".hv-z canvas")].map(c => { const d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) n += d[i] > 200; return n; }));
      await p.evaluate(() => document.querySelector('.hv-z li[data-hvf="4"]').click()); await p.waitForFunction(() => !document.querySelector("#goc-kart").hidden, null, { timeout: 8000 }).catch(() => {}); await bekle(1200);
      const yn = await p.evaluate(async () => { const V = await window.HvT.goc("spirocerus"), d = V.dizi(4), K = V.kesit; let x = 0, y = 0, n = 0; for (let i = 0; i < d.length; i++) if (d[i] === 5) { n++; } let en = null; for (let i = 0; i < d.length && !en; i++) { let t = d[i] === 5; for (let a = -4; a <= 4 && t; a += 2) for (let b = -4; b <= 4 && t; b += 2) t = d[i + a * V.w + b] === 5; if (t) en = [K[0] + (i % V.w + .5) * (K[2] - K[0]) / V.w, K[3] - ((i / V.w | 0) + .5) * (K[3] - K[1]) / V.h]; } return { n, en, olay: document.querySelector("#goc-olay").textContent, f: document.querySelector('#goc-cubuk [aria-checked="true"]').dataset.gocf, nokta: document.querySelectorAll("#goc-cubuk .o").length }; });
      const yp = yn.en ? await oku(yn.en) : [0, 0, 0];
      denetle("hayvan: tarih satirinda kucuk harita; dokununca o donem, olay cumlesi, yeni vardigi yer acik sari", mini.length === 5 && mini.every(n => n > 50) && yn.f === "4" && /güneybatı kıtasına geçti/.test(yn.olay) && yn.nokta === 4 && yp[0] > 200 && yp[1] > 190 && yp[2] > 120, JSON.stringify({ mini, yn, yp }));
      await p.tap('[data-gocf="16"]'); await bekle(900);
      await p.tap("#goc-oynat"); await bekle(1800); const g2 = await sayfa();
      await p.goBack(); await bekle(700); const g3 = await sayfa(); await p.goBack(); await bekle(400); const g4 = await sayfa(); await p.goBack(); await bekle(400); const g5 = await sayfa();
      denetle("hayvan: oynat bugune variyor; geri tusu haritadan sayfaya, listeye, noktanin kartina", /bugün/.test(g2.alt) && !g3.goc && g3.bas === "Spirocerus" && g4.bas === "Bütün hayvanlar" && g5.bas && g5.bas !== "Bütün hayvanlar" && /kaç tür/.test(g5.alt), JSON.stringify([g2, g3, g4, g5].map(g => [g.bas, g.alt])));
      await p.evaluate(() => { document.querySelector("#detay-kapat").click(); document.querySelector("#hud-katman").click(); }); await bekle(600);
      await p.evaluate(() => document.querySelector('[data-hayvanoku="topluluk"]').click()); await bekle(1500);
      const tp = await p.evaluate(() => ({ alt: document.querySelector("#hud-alt").textContent, b: document.querySelector("#cagri b").textContent }));
      await p.evaluate(() => document.querySelector('[data-hayvanoku="sayi"]').click()); await bekle(500);
      denetle("hayvan: Topluluklar okumasi kaliyor", tp.alt === "topluluklar" && tp.b.length > 2 && !/hayvan$/.test(tp.b), JSON.stringify(tp));
      // deniz hayvanlari (26 Aralik): ayri izgara. Noktadaki liste ve alan haritalarla ayni; karaya dokununca kara, denize dokununca deniz turleri
      const dv = await p.evaluate(async () => { const H = window.HvT, J = H.J; await H.dHazirla(); const K = J.denizler.kesit, w = J.denizler.w, h = J.denizler.h, r = { n: J.turler.filter(t => t.sinif === "deniz").length, kac: 0, ayni: 0, alan: 0 };
        for (const id of ["disli-avci-balina", "sarmal-kabuklu", "dev-kaplumbaga", "aci-su-balinasi"]) { const V = await H.goc(id), d = V.dizi(17, true); let a = 0, k = 0;
          for (let i = 0; i < d.length; i++) if (d[i] === 2 || d[i] === 5) { const la = K[3] - ((i / w | 0) + .5) * (K[3] - K[1]) / h, lo = K[0] + (i % w + .5) * (K[2] - K[0]) / w; a += Math.cos(la * Math.PI / 180) * (.08 * 111.19) ** 2 / 1000;
            if (k++ % 397 === 0) { r.kac++; r.ayni += H.denizde({ lat: la, lon: lo }).l.some(t => t.id === id); } }
          r.alan = Math.max(r.alan, Math.abs(a / H.ID[id].alanlar[17] - 1)); }
        return r; });
      denetle("deniz hayvanlari: 23 tur, noktadaki liste ve alanlar haritalarla ayni", dv.n === 23 && dv.kac > 100 && dv.kac === dv.ayni && dv.alan < .02, JSON.stringify(dv));
      await p.evaluate(() => { if (!document.querySelector("#katman-levha").hidden) document.querySelector("#hud-katman").click(); for (const id of ["#cagri .c-kapat", "#detay-kapat"]) document.querySelector(id).click(); }); await p.keyboard.press("0"); await bekle(1200);
      const DN = [0, 25], [dx, dy] = await nokta(...DN); await p.touchscreen.tap(dx, dy); await bekle(1200);
      const db = await p.evaluate(() => ({ b: document.querySelector("#cagri b").textContent, res: [...document.querySelectorAll("#hv-dizi img")].filter(i => i.naturalWidth > 0).length }));
      await p.tap("#cagri"); await bekle(900);
      const dk = await p.evaluate(() => { const y = document.querySelector("#detay-ic .hv-yer"); return { cumle: y && y.querySelector(".d-cumle").textContent, n: y ? y.querySelectorAll("figure").length : 0, balik: /Balık sürüleri:/.test(y && y.textContent), not: /tasarlanan 23 deniz/.test(y && y.textContent) }; });
      denetle("deniz hayvanlari: denize dokununca balonda sayi ve resimler, kartta liste ve balik suruleri", dk.n > 2 && db.b === `${dk.n} hayvan` && db.res === 3 && dk.cumle === `Bu denizde ${dk.n} tür yaşıyor.` && dk.balik && dk.not, JSON.stringify([db, dk]));
      await p.evaluate(() => document.querySelector('#detay-ic button[data-hv="*"]').click()); await bekle(400);
      const ds = await p.evaluate(() => { document.querySelector('[data-hvsuz="deniz"]').click(); return [...document.querySelectorAll("#detay-ic figure")].filter(f => !f.hidden).length; });
      await p.evaluate(() => document.querySelector('#detay-ic figure[data-hv="disli-avci-balina"]').click()); await bekle(500);
      const dy1 = await p.evaluate(() => ({ kutu: [...document.querySelectorAll(".hv-sayi")].map(e => e.textContent).join(" "), alt: document.querySelector("#detay .d-bas p").textContent, bozuk: /undefined|NaN|null/.test(document.querySelector("#detay-ic").textContent) }));
      await p.evaluate(() => document.querySelector("[data-hvgoc]").click()); await p.waitForFunction(() => !document.querySelector("#goc-kart").hidden, null, { timeout: 8000 }).catch(() => {}); await bekle(1500);
      const dd = [await oku(DN), await oku([10, 45])], dKen = [await oku([0, -6]), await oku([0, -8.9])], dYz = await p.evaluate(() => document.querySelector("#goc-kart").textContent); await p.tap("#goc-kapat"); await bekle(600);
      denetle("deniz hayvanlari: Deniz suzgeci 23, sayfa, goc haritasi denizi boyuyor karayi boyamiyor", ds === 23 && /suyu/.test(dy1.kutu) && /Deniz memelisi/.test(dy1.alt) && !dy1.bozuk && turuncu(dd[0]) && !turuncu(dd[1]), JSON.stringify([ds, dy1, dd]));
      // avci balina her deniz avinin yerinde de var (avlanma payi, uretim/hayvan/deniz.py); hesap penceresinin kenari solar
      const dAv = await p.evaluate(async () => { const H = window.HvT, B = (await H.goc("disli-avci-balina")).dizi(17, true), o = {}; for (const [id] of H.ID["disli-avci-balina"].av) { const d = (await H.goc(id)).dizi(17, true); let n = 0, q = 0; for (let i = 0; i < d.length; i++) if (d[i] === 2 || d[i] === 5) { n++; if (B[i] === 2 || B[i] === 5) q++; } o[id] = +(q / n).toFixed(2); } return o; });
      denetle("deniz hayvanlari: avci balina sekiz avinin da yerinde, haritanin kenari soluyor ve yaziyor", Object.keys(dAv).length === 8 && Object.values(dAv).every(v => v > .05) && dKen[0][0] > dKen[1][0] + 60 && /en az/.test(dYz) && /hesap bitiyor/.test(dYz), JSON.stringify([dAv, dKen]));
      // gol hayvanlari (26 Aralik): yer izgaradan degil dokunulan golden. Turlerin golleri su.json'daki goller; gole, irmaga, karaya dokunus ayri
      const gv = await p.evaluate(async () => { const S = await (await fetch("data/su.json")).json(), H = window.HvT, m = S.goller.map(g => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const p of g.c) { let x = 0, y = 0; for (let i = 0; i < p.length; i += 2) { x += p[i]; y += p[i + 1]; a = Math.min(a, x); c = Math.max(c, x); b = Math.min(b, y); d = Math.max(d, y); } } return [(a + c) / 200, (b + d) / 200]; });
        const T = H.J.turler.filter(t => t.sinif === "gol"); return { n: T.length, gol: T.map(t => t.goller.length).join(), yok: T.flatMap(t => t.goller.filter(g => !m.some(q => Math.abs(q[0] - g[0]) < .03 && Math.abs(q[1] - g[1]) < .03)).map(() => t.id)), kugu: H.ID["dev-kugu"].yurt }; });
      const golKart = async (lon, lat) => { await p.evaluate(() => { for (const id of ["#cagri .c-kapat", "#detay-kapat"]) document.querySelector(id).click(); }); await p.keyboard.press("0"); await bekle(900);
        // yavas makinede (GitHub) harita hala kayarken dokunulmasin. Konumun yarim saniye ayni kalmasi yetmiyordu: tek kare
        // yarim saniyeyi asinca harita durmus saniliyordu; uygulamanin kendi bilgisi (kayiyor) ve ustune iki kare
        await p.waitForFunction(() => !window.__atlas.durum().kayiyor, null, { timeout: 20000 }); await p.evaluate(() => new Promise(o => requestAnimationFrame(() => requestAnimationFrame(o))));
        const [x, y] = await nokta(lon, lat); await p.touchscreen.tap(x, y); await p.waitForFunction(() => !document.querySelector("#cagri").hidden, null, { timeout: 15000 }); await bekle(900);
        const b = await p.evaluate(() => document.querySelector("#cagri b").textContent); await p.tap("#cagri"); await bekle(800);
        return p.evaluate(b => { const y = document.querySelector("#detay-ic .hv-yer"); return { b, cumle: y.querySelector(".d-cumle").textContent, id: [...y.querySelectorAll("figure")].map(f => f.dataset.hv), kiyi: /Kıyısında \d+ tür yaşıyor/.test(y.textContent), mevsim: (y.querySelector('[data-hv="dev-kugu"] small') || {}).textContent }; }, b); };
      const gk = []; for (const n of [[-18.75, 9.6], [32.95, 41.7], [-9.5, 32.1], [39, 47], [-20.7, 10.5], [-5, 50]]) gk.push(await golKart(...n));
      denetle("gol hayvanlari: 6 tur, golleri atlasin golleri; kugunun goller sayisi adinda yaziyor", gv.n === 6 && !gv.yok.length && gv.kugu.includes(`${+gv.gol.split(",").pop() - 1} göl`), JSON.stringify(gv));
      denetle("gol hayvanlari: gole, irmaga ve karaya dokununca dogru liste, mevsim ve kiyi", gk[0].b === "3 hayvan" && gk[0].id.slice(0, 3).join() === "boynuz-kaplumbaga,keseli-su-avcisi,ucamayan-dalgic" && gk[0].kiyi && gk[1].id.slice(0, 2).join() === "dev-semender,dev-kugu" && gk[1].mevsim === "yazın burada"
        && gk[2].mevsim === "kışın burada" && /ırmakta 1 tür/.test(gk[3].cumle) && gk[3].id[0] === "dev-semender" && gk[4].id[0] === "yuzen-flamingo" && /^Burada/.test(gk[5].cumle), JSON.stringify(gk.map(g => [g.b, g.cumle, g.id.slice(0, 3), g.mevsim])));
      await p.evaluate(() => document.querySelector('#detay-ic button[data-hv="*"]').click()); await bekle(400);
      const gs = await p.evaluate(() => { document.querySelector('[data-hvsuz="gol"]').click(); return [...document.querySelectorAll("#detay-ic figure")].filter(f => !f.hidden).length; });
      await p.evaluate(() => document.querySelector('#detay-ic figure[data-hv="yuzen-flamingo"]').click()); await bekle(500);
      const gy = await p.evaluate(() => ({ kutu: [...document.querySelectorAll(".hv-sayi")].map(e => e.textContent).join(" "), bozuk: /undefined|NaN|null/.test(document.querySelector("#detay-ic").textContent) }));
      await p.evaluate(() => document.querySelector("[data-hvgoc]").click()); await p.waitForFunction(() => !document.querySelector("#goc-kart").hidden, null, { timeout: 8000 }).catch(() => {}); await bekle(1800);
      const gd = [await oku([-20.7, 10.5]), await oku([-18.75, 9.6])], gz = await p.evaluate(() => window.__atlas.durum().olcek); await p.tap("#goc-kapat"); await bekle(600);
      denetle("gol hayvanlari: Gol suzgeci 6, sayfa, goc haritasi gole yaklasiyor ve yalniz turun golunu boyuyor", gs === 6 && /bin km² göl/.test(gy.kutu) && !gy.bozuk && turuncu(gd[0]) && !turuncu(gd[1]) && gz > 2, JSON.stringify([gs, gy, gd, gz]));

      // Donemler ve insan (28 Aralik): 17 donem ve bugun, tarih 5,65 milyon yildan baslar; insan haritasi, balon, kart satiri ve sayfa
      const dn = await p.evaluate(() => { const b = [...document.querySelectorAll("#goc-cubuk button")], J = window.HvT.J; return { n: b.length, son: b[b.length - 1].textContent, z: J.zaman.length, bas: J.zaman[0], d: J.deniz.length, alan: J.turler.every(t => t.alanlar.length === 18 && t.tarih.every(([f]) => f >= 1 && f <= 17)) }; });
      denetle("donemler: 17 donem ve bugun, 5,65 milyon yil once baslar, her turun 18 alani var", dn.z === 17 && dn.d === 17 && dn.alan && /^5,65/.test(dn.bas) && (!dn.n || dn.n === 18 && dn.son === "Bugün"), JSON.stringify(dn));
      await p.evaluate(() => { document.querySelector("#detay-kapat").click(); }); await bekle(500);
      await p.evaluate(() => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === "İnsan").click()); await bekle(900); await p.keyboard.press("0"); await bekle(1500);
      const ins = [];
      for (const q of [[10, 48], [20, 20]]) { const [x, y] = await nokta(...q); await p.touchscreen.tap(x, y); await p.waitForFunction(() => !/yükleniyor/.test(document.querySelector("#cagri").textContent), null, { timeout: 8000 }).catch(() => {}); await bekle(700);
        ins.push({ balon: await p.evaluate(() => document.querySelector("#cagri").textContent.trim()), renk: await oku(q) }); }
      const il = await p.evaluate(() => { const J = window.Insan && document.querySelector("#hud-alt").textContent; document.querySelector("#hud-katman").click(); const t = document.querySelector("#katman-levha").textContent; return { alt: J, lejant: /15 ve üstü/.test(t) && /3'ten az/.test(t) }; }); await bekle(500);
      await p.evaluate(() => document.querySelector("#katman-levha [data-hv=insan]").click()); await bekle(600);
      const isy = await p.evaluate(() => { const k = document.querySelector("#detay-ic"); return { bas: k.querySelector("h3").textContent, sayi: k.querySelector(".hv-sayi").textContent, g: k.querySelectorAll(".in-g li").length, boy: !!k.querySelector(".hv-boy .in"), bozuk: /undefined|NaN|null|[\u2013\u2014]/.test(k.textContent), eski: !!k.querySelector(".hv-eski") }; });
      await p.evaluate(() => document.querySelector("[data-insanharita]").click()); await bekle(600);
      const ih = await p.evaluate(() => ({ kapali: document.querySelector("#detay").hidden || !window.__atlas.durum().detay, m: window.__atlas.durum().araziMod }));
      denetle("insan: haritada yasadigi yer renkli, colde yok; balonda yogunluk ve neden", /^3 kişi/.test(ins[0].balon) && /İnsan yaşamıyor/.test(ins[1].balon) && /kurak/.test(ins[1].balon) && ins[0].renk[0] > ins[1].renk[0] + 40 && il.lejant && /100 km²/.test(il.alt), JSON.stringify([ins, il]));
      denetle("insan: sayfa acilir, sayilar ve gecmis dolu, haritada goster katmani acar", isy.bas === "İnsan" && /1,65/.test(isy.sayi) && /22,2/.test(isy.sayi) && isy.g === 12 && isy.boy && !isy.bozuk && !isy.eski && ih.kapali && ih.m === "insan", JSON.stringify([isy, ih]));
      await p.evaluate(() => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === "Köppen").click()); await bekle(700);
      { const [x, y] = await nokta(10, 48); await p.touchscreen.tap(x, y); await bekle(900); await p.evaluate(() => document.querySelector("#cagri").querySelector("button, #cagri-ac, div").click()); await bekle(900); }
      const ik = await p.evaluate(() => { const k = [...document.querySelectorAll("#detay-ic .kalem")].find(e => /^İnsan/.test(e.textContent.trim())); return k ? k.textContent.trim() : ""; });
      denetle("insan: baska katmandaki kartin Yasam bolumunde satiri var", /100 km²'de 3 kişi/.test(ik), ik);
      {
      // On iki halk (28 Aralik; 1 Ocak bastan): haritada numara yok; lejantta on iki resim, her biri sayfasini acar; haritada goster yalniz onun yurdunu boyar, baska yere dokununca kalkar
      await p.evaluate(() => { const k = document.querySelector("#detay-kapat"); if(window.__atlas.durum().detay) k.click(); }); await bekle(500);
      await p.evaluate(() => [...document.querySelectorAll("#kadran button")].find(b => b.textContent === "İnsan").click()); await bekle(700); await p.keyboard.press("0"); await bekle(1200);
      await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500); await p.evaluate(() => document.querySelector('[data-insanoku="halk"]').click()); await bekle(1200);
      const hsn = await p.evaluate(() => document.querySelectorAll("#katman-levha [data-hv^=halk-]").length), hs = [];
      for (let n = 1; n <= 12; n++) { await p.evaluate(n => { if (n === 1) document.querySelector("#katman-levha [data-hv=halk-1]").click(); else { document.querySelector(".hv-geri").click(); document.querySelector("#hud-katman").click(); document.querySelector(`#katman-levha [data-hv=halk-${n}]`).click(); } }, n); await bekle(500);
        hs.push(await p.evaluate(async n => { const k = document.querySelector("#detay-ic"), r = k.querySelector(".hv-res"); if(r) await r.decode().catch(() => {}); const y = [...k.querySelectorAll(".hv-g img")]; for (const i of y) { i.loading = "eager"; await i.decode().catch(() => {}); }
          return !!r && r.src.endsWith(`/halk/${n}.webp`) && r.naturalWidth === 864 && y.every(i => i.naturalWidth === 240) && !/undefined|NaN|null|[\u2013\u2014]/.test(k.textContent); }, n)); }
      await p.evaluate(() => document.querySelector("[data-insanharita]").click()); await bekle(1200); const hz = await p.evaluate(() => [document.querySelector("#hud-alt").textContent, !window.__atlas.durum().detay]); await p.keyboard.press("0"); await bekle(1000);
      const grilik = c => Math.max(...c.slice(0, 3)) - Math.min(...c.slice(0, 3)), hr = [grilik(await oku([33, 47])), grilik(await oku([-26, 47]))];
      { const [x, y] = await nokta(-26, 47); await p.touchscreen.tap(x, y); await bekle(900); } const hr2 = grilik(await oku([-26, 47]));
      denetle("halklar: haritada numara yok, lejantta on iki resim; sayfalar dolu; haritada goster yalniz o yurdu boyar, baska yere dokununca kalkar", !await p.evaluate(() => document.querySelector("#halklar")) && hsn === 12 && hs.every(Boolean) && /^yalnız doğu bozkırı/.test(hz[0]) && hz[1] && hr[0] > 30 && hr[1] < 20 && hr2 > 30, JSON.stringify([hsn, hs, hz, hr, hr2]));
      // kart: basligi halk, uc satir, olagan kart dugmede
      await p.evaluate(() => document.querySelector("#cagri").click()); await bekle(900);
      const kr = await p.evaluate(() => { const k = document.querySelector("#detay-ic"), o = { h: k.querySelector("h3").textContent, r: [...k.querySelectorAll(".in-r")].map(e => e.dataset.hv), t: k.textContent }; k.querySelector("[data-insantam]").click(); o.tam = !k.querySelector(".in-k") && !!k.querySelector(".gok-buradan"); return o; });
      denetle("insan karti: basligi halk, nufus, tarim ve orman satirlari; iklim ve arazi dugmede", kr.h === "Batı ormanı" && kr.r.join() === "insan,ilktarim,orman" && !/undefined|NaN|null/.test(kr.t) && kr.tam, JSON.stringify(kr));
      await p.evaluate(() => document.querySelector("#detay-kapat").click()); await bekle(500); await p.evaluate(() => { document.querySelector("#hud-katman").click(); }); await bekle(500); await p.evaluate(() => { document.querySelector('[data-insanoku="kisi"]').click(); document.querySelector("#hud-katman").click(); }); await bekle(600);
      await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500); await p.evaluate(() => document.querySelector("#katman-levha [data-hv=insan]").click()); await bekle(600);
      const hl = await p.evaluate(() => { const f = [...document.querySelectorAll('#detay-ic figure[data-hv^="halk-"]')]; f[8] && f[8].click(); return f.length; }); await bekle(500);
      const h9 = await p.evaluate(() => { const b = document.querySelector("#detay-ic h3").textContent; document.querySelector(".hv-geri").click(); return b; }); await bekle(400);
      denetle("halklar: insan sayfasinda on iki kucuk resim, sayfasi acilir, geri insana doner", hl === 12 && h9 === "Uzak kuzey" && await p.evaluate(() => document.querySelector("#detay-ic h3").textContent) === "İnsan", JSON.stringify([hl, h9]));
      // Ilk tarim (1 Ocak): dort gorunum; harita, balon, isaretler, suzgec; sayfalari ve haritaya donus
      await p.evaluate(() => document.querySelector("#detay-kapat").click()); await bekle(500);
      const gor = {};
      for (const g of ["halk", "tarim", "orman", "kisi"]) {
        await p.evaluate(() => { if (document.querySelector("#katman-levha").hidden) document.querySelector("#hud-katman").click(); }); await bekle(500);
        await p.evaluate(g => document.querySelector(`[data-insanoku="${g}"]`).click(), g); await bekle(1500);
        const lej = await p.evaluate(() => document.querySelectorAll("#katman-levha [data-katsinif]").length);
        await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500); await p.keyboard.press("0"); await bekle(1000);
        const r = []; for (const q of [[-25, 36], [18, 62]]) { const [x, y] = await nokta(...q); await p.touchscreen.tap(x, y); await p.waitForFunction(() => !/yükleniyor/.test(document.querySelector("#cagri").textContent), null, { timeout: 8000 }).catch(() => {}); await bekle(600);
          r.push(await p.evaluate(() => document.querySelector("#cagri").textContent.trim()), (await oku(q)).join()); }
        gor[g] = { lej, r, ad: await p.evaluate(() => document.querySelector("#hud-ad").textContent) }; }
      denetle("ilk tarim: halk, tarim ve orman haritalari ayri cizilir, balon dogru, baslik gorunume gore", /Kuzeybatı/.test(gor.halk.r[0]) && /Uzak kuzey/.test(gor.halk.r[2]) && gor.halk.r[1] !== gor.halk.r[3] && gor.tarim.lej === 5 && /^8\.[2-4]00 yıl önce/.test(gor.tarim.r[0]) && /Avcı toplayıcı/.test(gor.tarim.r[2]) && gor.orman.lej === 4 && /orman/i.test(gor.orman.r[0]) && [gor.kisi, gor.halk, gor.tarim, gor.orman].map(g => g.ad).join() === "Nüfus,Halklar,İlk tarım,Orman kaybı" && gor.kisi.lej === 5, JSON.stringify(gor));
      await p.evaluate(() => document.querySelector("#hud-katman").click()); await bekle(500); await p.evaluate(() => document.querySelector('[data-insanoku="tarim"]').click()); await bekle(600); await p.evaluate(() => document.querySelector("#katman-levha [data-hv=ilktarim]").click()); await bekle(600);
      const its = await p.evaluate(async () => { const k = document.querySelector("#detay-ic"), b = e => /undefined|NaN|null|[\u2013\u2014]/.test(e.textContent), l = [...k.querySelectorAll("[data-hv^=merkez-]")], o = { n: l.length, t: k.querySelectorAll(".in-c i").length, bozuk: b(k), eski: !!k.querySelector(".hv-eski"), m: [] };
        for (let i = 0; i < l.length; i++) { k.querySelectorAll("[data-hv^=merkez-]")[i].click(); o.bozuk = o.bozuk || b(k); o.m.push(k.querySelector("h3").textContent); if (i < l.length - 1) document.querySelector(".hv-geri").click(); } return o; }); await bekle(300);
      await p.evaluate(() => document.querySelector("#detay-ic [data-insanharita]").click()); await bekle(1000);
      await p.waitForFunction(() => !/yükleniyor/.test(document.querySelector("#cagri").textContent), null, { timeout: 8000 }).catch(() => {});
      const itm = await p.evaluate(() => { const r = document.querySelector("#halka").getBoundingClientRect(), c = document.querySelector("#cagri"); return [Math.abs(r.x + r.width/2 - innerWidth/2), c.textContent.trim(), c.hidden]; });
      await p.evaluate(() => document.querySelector("#cagri").click()); await bekle(900); const itk = await p.evaluate(() => { const b = document.querySelector("#detay-ic [data-hv=merkez-GD]"); if (!b) return null; b.click(); return document.querySelector("#detay-ic h3").textContent; });
      await p.evaluate(() => document.querySelector("#detay-kapat").click()); await bekle(500);
      denetle("ilk tarim: sayfada bes merkez, yayilma cubuklari; merkez haritada ortalanir, adi surekli durmaz, balonda cikar, karttan sayfasi acilir", its.n === 5 && its.t === 4 && !its.bozuk && !its.eski && its.m.join() === "Buğday,Mısır,Kum darısı,Çeltik,Sorgum" && itm[0] < 3 && /^Sorgumilk tarım yeri, 3\.600/.test(itm[1]) && !itm[2] && itk === "Sorgum", JSON.stringify([its, itm, itk]));
      await p.evaluate(() => { document.querySelector("#hud-katman").click(); }); await bekle(500); await p.evaluate(() => { document.querySelector('[data-insanoku="kisi"]').click(); document.querySelector("#hud-katman").click(); }); await bekle(500);
      }
    }

    // acilis (29 Aralik, optimizasyon): hicbir gorsel iki kez inmez (once <img> ve isci ayri ayri istiyordu), kabartmanin
    // yalniz secili kaynagi iner, levha tuvalleri istenince kurulur
    { const c2 = await tarayici.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: "block" }), q = await c2.newPage(), say = {};
      q.on("request", r => { const m = /\/data\/([^?]+\.(?:png|jpg))/.exec(r.url()); if (m) say[m[1]] = (say[m[1]] || 0) + 1; });
      await q.goto(`http://127.0.0.1:${port}/`); await q.waitForFunction(() => window.__atlas && window.__atlas.kat("hayvan|t"), null, { timeout: 60000 }).catch(() => {});
      const cift = Object.entries(say).filter(a => a[1] > 1), kab = Object.keys(say).filter(a => /^kabartma/.test(a)), ok = await q.evaluate(() => window.__atlas.durum().webgl && !!window.__atlas.D.tk.tuval().width);
      denetle("acilis: her gorsel bir kez iner, kabartmanin yalniz secili kaynagi", !cift.length && kab.join() === "kabartma_bir.jpg" && Object.keys(say).length > 20 && ok, JSON.stringify([Object.keys(say).length, cift, kab, ok]));
      await c2.close(); }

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
    if (cd) { const kr = await p.evaluate(async () => { const J = await (await fetch("data/tur.json")).json(), s = await Promise.all(J.turler.map(t => fetch(`data/tur/${t.id}-k.webp`).then(r => r.ok, () => false)));
        return { kucuk: s.filter(Boolean).length, bakilan: await fetch("data/tur/spirocerus.webp").then(r => r.ok, () => false) }; });
      denetle("internetsizken 149 kucuk hayvan resmi ve bakilan hayvanin buyuk resmi var", kr.kucuk === 149 && kr.bakilan, JSON.stringify(kr)); }
    // internetsizken "Guncellemeleri denetle" onbellekteki surumu "Guncel" diye
    // sunmamali (gece denetimi: service worker sessizce onbellege dusuyordu)
    if (cd) {
      const gm = await p.evaluate(async () => { const b = document.getElementById("bildirim"), g = [];
        new MutationObserver(() => g.push(b.textContent)).observe(b, { childList: true, characterData: true, subtree: true });
        document.getElementById("guncelle").click(); await new Promise(r => setTimeout(r, 2500)); return g; });
      denetle("internetsizken guncelleme denetimi 'Guncel' demiyor", gm.length > 0 && !gm.some(t => /güncel \(veri/i.test(t)), JSON.stringify(gm));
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
