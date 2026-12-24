// Hayvanı resminin arka planından ayırır (boy karşılaştırması için). Bir kez, repo dışında bir klasörde koşulur; çıktısını tur_kesim.py paketler:
//   npm i @imgly/background-removal-node && cp <repo>/uretim/hayvan/tur_kesim.mjs . && node tur_kesim.mjs <repo>/data/tur <çıktı klasörü>
import {removeBackground} from "@imgly/background-removal-node"; import fs from "fs";
const [kay, cik] = process.argv.slice(2); fs.mkdirSync(cik, {recursive: true});
for(const f of fs.readdirSync(kay).filter(f => /\.webp$/.test(f) && !/-[ks]\.webp$/.test(f))){ const o = `${cik}/${f.replace(".webp", ".png")}`; if(fs.existsSync(o)) continue;
  const r = await removeBackground(new Blob([fs.readFileSync(`${kay}/${f}`)], {type: "image/webp"}), {model: "medium", output: {format: "image/png"}});
  fs.writeFileSync(o, Buffer.from(await r.arrayBuffer())); }
