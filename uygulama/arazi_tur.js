/* Zeminin tür tablosu: Görünüm katmanının ayrıntılı türleri (gorunum.json "turler", kod 1-70) nasıl görünür. Tarifler oradaki "ne"
   ve "Dünya'da" satırlarından; sayılar (boy, sıklık, derinlik, renk) VARSAYIM. Yükseklik verisinin pikseli ~2,5-3 km olduğundan
   mesa, koni, obruk, kanyon gibi ondan küçük biçimler burada üretilir; büyük dağ ve vadiler veriden gelir.
   Alanlar: z yer, k kaya rengi, kat yatay katman (0-1), tac uzaktan orman rengi, agac/cali/ot [resim, boy m, en, pay],
   sik/csik/osik/tas sıklıklar (yoksa örtü yapısından), ada ağaçlar öbek öbek, b biçimler, tarn buzul gölleri [göz m, yarıçap m, sıklık], pus görüş (m), bulut. */
"use strict";
(function(){
const ys = (a, b, x) => { x = Math.max(0, Math.min(1, (x-a)/(b-a))); return x*x*(3-2*x); };
/* biçim: (x sonuç, E, N, r uzaklık, C {g gürültü, hs, kx, ky, nehir}) ; x: h yükseklik, sd su (artı = su), sig bulanık, kaya, bk/boya, orman */
const hucre = (L, sk, t, f) => (x, E, N, r, C) => { const u = Math.floor(E/L), v = Math.floor(N/L); for(let q=-1;q<=1;q++) for(let p=-1;p<=1;p++){ const a = u+p+C.kx*3+t*7, d = v+q+C.ky*3; if(C.hs(a, d*5+1) > sk) continue; f(x, E-(u+p+.2+.6*C.hs(a, d*5+2))*L, N-(v+q+.2+.6*C.hs(a, d*5+3))*L, .55+.75*C.hs(a, d*5+4), r, C, E, N, C.hs(a, d*5+5)); } };
const cevre = (dx, dy, R1, C, E, N, k = .30) => Math.hypot(dx, dy)/(R1*(1+k*C.g(E, N, R1*.9, 51)+.14*C.g(E, N, R1*.3, 52)));
const mesa = (L, R0, H, sk = .6) => hucre(L, sk, 1, (x, dx, dy, m, r, C, E, N, u) => { const w = cevre(dx, dy*(1+.7*u), R0*m, C, E, N); if(w < 2.2) x.t = Math.max(x.t, H*(.6+.5*m)*(.72*(1-ys(.86, 1.04, w))+.28*Math.pow(Math.max(0, 1-w/2.1), 1.3))*ys(500, 1500, r)); });
const kubbe = (L, R0, H, sk = .6, on = 350) => hucre(L, sk, 2, (x, dx, dy, m, r, C, E, N, u) => { const w = cevre(dx, dy*(1+.6*u), R0*m, C, E, N, .22); if(w < 1.25){ const h = Math.sqrt(Math.max(0, 1-w*w))*ys(on, on*2.5, r); x.t = Math.max(x.t, H*(.5+.6*m)*h); if(w < 1) x.kaya = Math.max(x.kaya, ys(.25, .55, h)*.8); } });
const kule = (L, R0, H, sk = .7) => hucre(L, sk, 3, (x, dx, dy, m, r, C, E, N, u) => { const w = cevre(dx, dy*(1+.5*u), R0*m, C, E, N, .4); if(w < 2) x.t = Math.max(x.t, H*(.5+.6*m)*((1-ys(.40, 1.05, w))*(.82+.18*C.g(E, N, 40, 53))+.10*Math.max(0, 1-w/2))*ys(420, 1100, r)); });
const koni = (L, R0, H, sk = .75) => hucre(L, sk, 4, (x, dx, dy, m, r, C, E, N) => { const w = Math.hypot(dx, dy)/(R0*m); if(w < 3.4){ const kr = .13, h = Math.exp(-w*1.55)-.034; x.t = Math.max(x.t, H*m*(w < kr ? Math.exp(-kr*1.55)-.034-(kr-w)*.9 : h)*(1+.07*C.g(E, N, 420, 54))*ys(1400, 3600, r)); x.kaya = Math.max(x.kaya, .75*ys(.32, .62, h)); } });
const obruk = (L, R0, D, sk = .55, su = .35) => hucre(L, sk, 5, (x, dx, dy, m, r, C, E, N, u) => { const w = cevre(dx, dy, R0*m, C, E, N, .15); if(w < 1.2 && r > 45){ x.h -= D*m*(1-ys(.55, 1.05, w)); if(w > .5 && w < 1.02) x.kaya = Math.max(x.kaya, .9); if(u < su && w < .55) x.sd = Math.max(x.sd, .55-w); } });
const sirt = (L, H, a = 700, b = 4200) => (x, E, N, r, C) => { const w = 500*C.g(E, N, 2600, 55), n1 = 1-Math.abs(C.g(E+w, N-w, L, 56))*1.5, n2 = 1-Math.abs(C.g(E, N+w, L*.42, 57))*1.5, n3 = 1-Math.abs(C.g(E, N, L*.17, 58))*1.5; const q = Math.max(0, n1); x.h += H*(q*q*.62+q*Math.max(0, n2)*.30+q*Math.max(0, n3)*.12-.30)*ys(a, b, r); };
const dalga = (L, H, a = 90, b = 900) => (x, E, N, r, C) => { x.h += H*(C.g(E, N, L, 59)+.38*C.g(E, N, L*.43, 60))*ys(a, b, r); };
const tumsek = (L, H, esker) => (x, E, N, r, C) => { const n = C.g(E, N, L, 61), s = ys(25, 160, r); x.h += H*(n*Math.abs(n)*1.6+.25*C.g(E, N, L*.4, 62))*s; if(esker){ const v = Math.abs(C.g(E, N, 1500, 63)-C.g(0, 0, 1500, 63)+.22); x.h += esker*(1-ys(0, .055, v))*s; } };
const basamak = (L, d, a = 260) => (x, E, N, r, C) => { const q = (1.5*C.g(E, N, L, 64)+.5*C.g(E, N, L*.3, 65))*3.2, f = q-Math.floor(q), s = ys(a, a*3, r); x.h += d*(Math.floor(q)+ys(.74, .96, f))*s; if(f > .74 && f < .97) x.kaya = Math.max(x.kaya, .85*s*(1-.7*ys(L*1.5, L*4, r))); };
const yarinti = (L, D) => (x, E, N, r, C) => { const v = Math.abs(C.g(E, N, L, 66)), w = Math.abs(C.g(E, N, L*.4, 67)), k = 1-ys(.0, .20, v), m = 1-ys(.0, .16, w), s = ys(30, 170, r); x.h -= D*(k+.35*m)*s; const q = (C.g(E, N, L*1.7, 68)*2.5+9)%1; x.h += D*.22*ys(.7, 1, q)*s; x.kaya = Math.max(x.kaya, .8*k*(1-k)*4*s*.6); };
const balina = (L, H) => (x, E, N, r, C) => { const p = E*.82+N*.57, q = (N*.82-E*.57)*2.4, n = C.g(p, q, L, 69)+.25*C.g(E, N, L*.2, 70), s = ys(10, 60, r); x.h += H*Math.pow(Math.max(0, n), .6)*s; x.kaya = Math.max(x.kaya, ys(.14, .30, n)*s*(1-.75*ys(L*3, L*7, r))); };
const golet = (L, esik, sig = 1, yak = 40) => (x, E, N, r, C) => { const z = C.g(E, N, L, 41)+.45*C.g(E, N, L*.28, 42)-esik-.9*(1-ys(yak*.4, yak*1.6, r)); if(z > -.3){ x.h -= .7*ys(-.3, .05, z); if(z > x.sd){ x.sd = z; x.sig = sig; x.gol = 1; } } };
/* vadi: gürültünün eş değer çizgisi kıvrılan bir yatak verir; c0 bakılan yerden uzaklığını, w yarı enini, D derinliği söyler (gürültü birimi ~ L/1,5 m) */
const vadi = o => (x, E, N, r, C) => { if(o.su && C.nehir && !o.zorla) return; const L = o.L, t = o.t || 71, f0 = (a, b) => C.g(a, b, L, t)+.10*C.g(a, b, L*.22, t+1), an = t+"/"+L; let A = C.vadi[an];
  if(!A){ const m = f0(0, 0), d = Math.abs(o.c0)*L/1.5; let en = 0; for(let i=0;i<16;i++){ const z = f0(d*Math.sin(i*.3927), d*Math.cos(i*.3927))-m; if(Math.abs(z) > Math.abs(en)) en = z; } A = C.vadi[an] = [m+en, Math.abs(o.c0)/Math.max(.02, Math.abs(en))]; }   // yatak bakılan yerden tam c0 L/1,5 m ötede geçer
  const v = Math.abs(f0(E, N)-A[0])*A[1]; const kes = v => { const k = 1-ys(o.w, o.g, v); if(!o.kat) return k; const q = k*o.kat, f = q-Math.floor(q); if(f > .4 && f < .97 && v > o.w) x.kaya = Math.max(x.kaya, .95); return (Math.floor(q)+ys(.45, .95, f))/o.kat; };
  let k = kes(v); if(r < 40){ const k0 = kes(Math.abs(o.c0)); k = k0+(k-k0)*ys(4, 36, r); }   /* bakılan yer yamaçta küçük bir düzlük */
  x.h -= o.D*k; if(o.duvar && k > .08 && k < .92) x.kaya = Math.max(x.kaya, o.duvar);
  if(o.su){ const sd = (o.w-v)*Math.min(8, .35/o.w); if(sd > x.sd){ x.sd = sd; x.sig = o.sig ?? 1; } } if(o.galeri) x.orman = Math.max(x.orman, 1-ys(o.galeri*.75, o.galeri, v)); if(o.dis){ const d = ys(o.serit*.8, o.serit, v); x.bk = d; x.boya = o.dis; x.col = d; } };
/* fiyort: vadi() gibi kıvrılan yatak, ama suyu deniz düzeyinde (x.den); iki yanında duvar, üstünde omuz H m yükselir. c0 bakılan yerin sudan uzaklığı */
const fiyort = o => (x, E, N, r, C) => { const y = {h: 0, sd: -1, sig: 0, kaya: 0}; o.v = o.v || vadi({L: o.L, c0: o.c0, w: o.w, g: o.g, D: 1, su: 1, sig: 0, zorla: 1}); o.o = o.o || vadi({L: o.L, c0: o.c0, w: o.g*.8, g: o.g*.8+o.omuz, D: 1, zorla: 1}); o.v(y, E, N, r, C); const k = -y.h; y.h = 0; o.o(y, E, N, r, C); const u = 1+y.h, yk = ys(120, 900, r);
  x.den = Math.max(x.den, k); x.h += o.H*u*yk*(.75+.35*C.g(E, N, 1500, 76)); if(y.sd > x.sd){ x.sd = y.sd > 0 ? Math.min(1, 5*y.sd) : y.sd; x.sig = 0; } if(k > .06 && k < .97) x.kaya = Math.max(x.kaya, .8); x.kaya = Math.max(x.kaya, .8*ys(.10, .35, u)*(1-ys(.55, .9, u))*yk); };
const kumul = (A, L) => (x, E, N, r, C) => { const z = (E*.83+N*.55)/L+1.0*C.g(E, N, L*2.4, 15)+.30*C.g(E, N, L*.7, 16), f = z-Math.floor(z), S = f < .74 ? Math.pow(f/.74, 1.5) : 1-ys(.74, 1, f); x.h += A*(S-.27)*(.62+.38*C.g(E, N, L*3.4, 17))*ys(35, 300, r); };
const lav = () => (x, E, N, r, C) => { const n = C.g(E, N, 700, 72)+.4*C.g(E, N, 90, 73), k = ys(.10, .42, n)*ys(30, 190, r); if(k > 0){ x.h += k*(3+2.5*C.g(E, N, 14, 74)); x.kaya = Math.max(x.kaya, k); } };
const yar = H => (x, E, N, r, C) => { x.h += H*ys(.50, .60, C.a); };

const T = {
  1: {z: [240,245,250], k: [112,110,114], b: [dalga(2600, 26, 300, 2500), kule(9000, 420, 420, .5)], pus: 60e3},
  2: {z: [84,72,56], k: [66,56,54], b: [koni(9500, 2300, 1500), lav(), tumsek(420, 12)], sik: .10, tas: .5, bulut: 6},
  3: {z: [112,118,72], k: [132,134,140], tac: [44,62,44], agac: [["ladin2",12,.7,.5],["ladin",16,.8,.3],["cam",13,.85,.2]], cali: [["cuce",.7,1.6,.7],["cali",1.2,1.3,.3]], ot: [["cicek",.45,1.3,.35],["igneot",.4,1.4,.45],["cuce",.3,1.7,.2]], sik: .05, csik: .30, osik: .7, tas: .55, b: [sirt(3000, 760), golet(420, .52, 0, 60), tumsek(180, 7)], tarn: [2100, 330, .75], pus: 70e3},
  4: {z: [84,102,56], k: [112,114,120], tac: [40,58,42], agac: [["ladin",20,.85,.6],["hus",12,.8,.25],["cam",17,.85,.15]], sik: .12, tas: .3, b: [fiyort({L: 6200, c0: .19, w: .13, g: .18, omuz: .28, H: 620}), sirt(3400, 420, 1800, 5000)], pus: 40e3, bulut: 8},
  5: {z: [96,100,56], k: [172,158,150], tac: [46,64,44], agac: [["cam",12,.9,.55],["hus",9,.8,.25],["ladin2",11,.7,.20]], cali: [["cuce",.6,1.7,.6],["yosunkaya",1.4,1.4,.4]], sik: .035, csik: .4, tas: .35, b: [balina(260, 11), golet(300, .30, 0, 55)], pus: 50e3},
  6: {z: [104,118,58], k: [138,132,122], b: [tumsek(260, 17, 14), golet(360, .42, 0, 60)], tas: .28},
  7: {z: [92,112,50], k: [120,104,80], agac: [["sogut",12,1.15,.6],["kavak",18,.45,.4]], cali: [["saz",2.6,1,1]], ot: [["saz",1.5,1,.10],["ot",.8,1.2,.90]], sik: .035, csik: .22, osik: 1, tas: 0, b: [vadi({L: 520, c0: .20, w: .085, g: .15, D: 1.6, su: 1, zorla: 1}), vadi({L: 900, c0: -.30, w: .06, g: .12, D: 1.6, su: 1, t: 75, zorla: 1}), golet(120, .42)], pus: 28e3, bulut: 7},
  8: {z: [104,88,62], k: [92,78,60], tac: [40,72,40], agac: [["mangrov",11,1.25,1]], cali: [["mangrov",3.6,1.2,1]], ot: [["mangrov",1.0,1.1,1]], sik: .85, csik: .45, osik: .16, tas: 0, b: [vadi({L: 420, c0: .16, w: .085, g: .15, D: 1.4, su: 1, zorla: 1}), golet(70, .22)], pus: 24e3, bulut: 8},
  9: {z: [120,128,66], k: [182,170,152], b: [yar(110), sirt(2600, 260), basamak(800, 9)], tas: .4, kat: .4},
  10: {z: [108,96,50], k: [96,92,86], tac: [58,70,46], agac: [["ladin2",6,.7,.6],["cam",6,.8,.3],["olu",5,.9,.1]], cali: [["cuce",.6,1.8,1]], ot: [["pamuk",.55,1.3,.32],["cuce",.35,1.8,.34],["saz",.9,1.1,.12],["igneot",.45,1.4,.22]], sik: .035, csik: .4, osik: .8, tas: 0, b: [golet(110, .06, 1, 26), golet(420, .40, 0, 80)], pus: 30e3, bulut: 8},
  11: {z: [90,110,46], agac: [["sogut",13,1.15,.5],["mese",13,1.1,.2],["palmiye",13,1,.2],["olu",9,.9,.1]], cali: [["saz",2.8,1,.8],["cali",2,1.2,.2]], ot: [["saz",1.6,1,.13],["ot",.8,1.2,.87]], sik: .06, csik: .35, osik: 1, tas: 0, b: [golet(170, -.05, 1, 30)], pus: 24e3, bulut: 7},
  12: {z: [98,124,50], k: [196,150,104], tac: [66,96,44], agac: [["palmiye",16,1,.75],["sogut",9,1.1,.25]], cali: [["saz",2.4,1,.5],["cali",1.8,1.2,.5]], ot: [["ot",.8,1.2,.8],["saz",1.4,1,.2]], sik: .16, csik: .4, osik: 1, tas: .05, b: [vadi({L: 2100, c0: .17, w: .045, g: .30, D: 9, su: 1, galeri: .24, serit: .30, dis: [212,172,120], zorla: 1}), mesa(3400, 620, 120, .7)], pus: 55e3, bulut: 1},
  13: {z: [108,128,56], tac: [70,98,44], agac: [["kavak",22,.45,.45],["sogut",13,1.15,.40],["mese",16,1.05,.15]], cali: [["saz",2.2,1,.5],["cali",1.8,1.2,.5]], ot: [["ot",.85,1.2,.72],["cicek",.6,1.2,.16],["otuzun",1,1,.12]], sik: .02, tas: 0, b: [vadi({L: 1700, c0: .19, w: .060, g: .14, D: 3, su: 1, galeri: .17}), golet(420, .62, 1, 90)], pus: 38e3},
  14: {z: [226,184,120], k: [206,160,102], sik: 0, csik: .004, osik: .03, tas: 0, cali: [["kurucali",1,1.4,1]], b: [kumul(135, 1500), kumul(26, 310), kumul(4, 60)], bulut: 0, pus: 50e3},
  15: {z: [212,205,192], sik: 0, csik: 0, osik: 0, tas: 0, bulut: 1, pus: 65e3},
  16: {z: [204,180,122], k: [204,174,116], agac: [["mese",10,1.1,.5],["kavak",14,.45,.5]], ot: [["ottuy",.6,1.2,.7],["ot",.6,1.2,.3]], sik: .012, osik: .8, tas: 0, b: [yarinti(620, 26), basamak(500, 6, 120)], kat: .25, pus: 38e3},
  17: {z: [120,124,72], k: [206,204,196], agac: [["cam",13,.9,.45],["makilik",5,1.1,.35],["servi",13,.32,.20]], sik: .07, tas: .85, b: [kule(760, 170, 150, .85), obruk(300, 44, 16, .5, .1), balina(120, 5)], pus: 55e3},
  18: {z: [152,152,96], k: [212,208,196], sik: .012, tas: .8, b: [obruk(230, 48, 17, .65, .4), balina(90, 2.5)], pus: 55e3},
  19: {z: [128,124,62], k: [80,72,74], ot: [["ot",.7,1.2,.5],["ottuy",.6,1.2,.35],["cicek",.6,1.2,.15]], tas: .4, b: [basamak(1500, 24), mesa(3600, 900, 90, .5)], kat: .7, pus: 55e3},
  20: {z: [178,148,96], k: [204,164,136], tas: .7, b: [kubbe(1500, 230, 95, .7), kubbe(420, 26, 11, .35, 60)], pus: 60e3},
  21: {z: [196,122,80], k: [196,100,58], kat: 1, agac: [["akasya2",4,1.2,1]], cali: [["adacayi",.9,1.3,.6],["kurucali",1.1,1.4,.4]], sik: .001, csik: .10, osik: .14, tas: .4, b: [mesa(2400, 430, 170, .8), kule(3100, 90, 150, .5)], pus: 75e3, bulut: 3},
  22: {z: [190,128,84], k: [198,104,64], kat: 1, sik: .002, osik: .16, csik: .08, tas: .4, b: [vadi({L: 2700, c0: .158, w: .012, g: .20, D: 330, kat: 5, su: 1, zorla: 1}), mesa(4200, 700, 150, .5)], pus: 75e3, bulut: 3},
  23: {z: [138,118,82], k: [92,112,94], agac: [["cam",8,.85,.7],["servi",7,.35,.3]], cali: [["makilik",1.8,1.2,.5],["adacayi",.8,1.3,.5]], sik: .012, csik: .2, osik: .3, tas: .8, b: [dalga(1200, 60), kubbe(900, 150, 50, .5)], pus: 50e3},
  24: {z: [172,152,122], k: [142,124,108], cali: [["yosunkaya",.6,1.5,.4],["adacayi",.5,1.5,.6]], ot: [["ottuy",.4,1.3,1]], sik: 0, csik: .06, osik: .35, tas: .6, b: [golet(900, .55, 0, 220), sirt(4200, 420, 2500, 8000)], pus: 95e3, bulut: 3},
  25: {z: [178,166,98], ot: [["ottuy",.45,1.3,.75],["ot",.4,1.3,.25]], sik: 0, csik: .02, osik: 1, tas: .12, b: [dalga(1900, 26), sirt(4600, 300, 3500, 9000)], pus: 85e3, bulut: 5},
  26: {z: [112,142,58], ot: [["ot",.5,1.3,.62],["cicek",.55,1.2,.38]], sik: .010, tas: .15, b: [vadi({L: 3200, c0: .225, w: .01, g: .30, D: 150}), dalga(1100, 22)], pus: 60e3, bulut: 9},
  27: {z: [140,146,66], tac: [84,106,46], ada: 1, agac: [["mese",14,1.1,.6],["hus",13,.8,.4]], ot: [["otuzun",.9,1,.40],["ot",.7,1.2,.38],["cicek",.65,1.2,.22]], sik: .30, osik: 1, tas: .02, b: [dalga(1300, 14)], pus: 55e3},
  28: {z: [186,160,110], ot: [["ottuy",.42,1.3,1]], cali: [["adacayi",.6,1.4,1]], sik: 0, csik: .10, osik: .45, tas: .25, b: [dalga(1800, 12)], pus: 65e3, bulut: 2},
  29: {z: [118,112,62], tac: [56,72,48], ada: 1, agac: [["ladin2",5.5,.65,.8],["hus",4.5,.9,.2]], cali: [["cuce",.7,1.7,.8],["yosunkaya",.8,1.4,.2]], ot: [["cuce",.32,1.8,.45],["pamuk",.45,1.3,.2],["igneot",.35,1.5,.35]], sik: .16, csik: .3, osik: .8, tas: .15, b: [golet(260, .38, 0, 60), dalga(900, 9)], pus: 55e3},
  30: {z: [170,152,82], tac: [58,88,40], agac: [["akasya",10,1.35,.6],["mese",10,1.1,.4]], ot: [["otuzun",1.3,1,.7],["ot",.9,1.2,.3]], sik: .012, osik: 1, tas: .02, galeriAgac: [["yagmur",22,1,.7],["palmiye",16,1,.3]], b: [vadi({L: 1500, c0: .20, w: .022, g: .12, D: 8, su: 1, galeri: .115, zorla: 1}), dalga(1400, 10)], pus: 40e3, bulut: 7},
  31: {z: [138,128,116], k: [146,136,130], sik: 0, csik: .03, osik: .2, tas: 1, b: [sirt(2800, 900)], pus: 85e3},
  32: {z: [116,140,62], k: [140,136,130], agac: [["ladin",17,.8,1]], ot: [["cicek",.5,1.2,.45],["ot",.45,1.3,.55]], sik: .02, tas: .3, b: [sirt(3200, 620), dalga(800, 14)], pus: 70e3},
  33: {z: [48,74,38], agac: [["yagmur",15,1,.8],["egrelti",6,1.1,.2]], b: [sirt(2200, 520)], pus: 5e3, bulut: 14},
  34: {z: [54,78,36], k: [104,92,74], b: [sirt(2100, 420, 350, 2600)], pus: 14e3, bulut: 11},
  35: {z: [178,158,92], k: [150,130,104], agac: [["kavak",13,.42,.6],["sogut",8,1.1,.4]], ot: [["ottuy",.5,1.3,.8],["ot",.5,1.2,.2]], sik: .004, osik: 1, tas: .18, b: [sirt(3000, 380, 500, 3200), dalga(900, 34)], pus: 70e3, bulut: 4},
  36: {b: [sirt(2900, 430, 500, 3400), dalga(800, 20)], k: [126,120,110], pus: 42e3},
  37: {b: [sirt(2700, 540, 500, 3400), dalga(800, 18)], k: [130,130,132], agac: [["ladin",22,.8,.55],["cam",20,.85,.25],["ladin2",18,.7,.20]], tas: .28, pus: 50e3},
  38: {z: [156,136,86], k: [192,178,152], agac: [["zeytin",6,1.15,.35],["cam",11,.95,.25],["servi",12,.30,.15],["makilik",5,1.1,.25]], cali: [["makilik",2.3,1.2,.5],["adacayi",1.1,1.3,.5]], sik: .07, csik: .42, tas: .55, b: [sirt(2400, 340, 450, 3000), balina(140, 4)], pus: 60e3},
  39: {z: [186,140,100], k: [184,122,84], kat: .85, sik: 0, csik: .03, osik: .06, tas: .75, b: [sirt(2300, 520, 450, 2800), yarinti(700, 10)], pus: 80e3, bulut: 1},
  40: {z: [168,144,80], k: [150,122,94], agac: [["mese",9,1.15,.45],["akasya",8,1.35,.35],["diken",4,1.2,.20]], sik: .07, tas: .35, b: [sirt(2600, 380, 450, 3200)], pus: 50e3},
  41: {z: [118,116,82], k: [120,122,122], cali: [["yosunkaya",1.2,1.4,.6],["cuce",.5,1.8,.4]], sik: 0, csik: .3, tas: .7, b: [dalga(3000, 190, 500, 3200), dalga(700, 16)], pus: 70e3},
  42: {b: [dalga(950, 46)], pus: 20e3, bulut: 10}, 43: {b: [dalga(1050, 44)]}, 44: {b: [dalga(1100, 42), golet(520, .60, 0, 120)]},
  45: {z: [168,146,86], k: [198,184,156], agac: [["zeytin",6.5,1.15,.50],["servi",13,.30,.25],["cam",11,.95,.15],["mese",8,1.1,.10]], sik: .035, csik: .16, osik: .8, tas: .35, b: [dalga(950, 42)], pus: 60e3},
  46: {b: [dalga(1200, 40), kubbe(2300, 120, 34, .4)], osik: 1}, 47: {z: [190,168,96], b: [dalga(1000, 46), dalga(300, 7)], ot: [["ottuy",.5,1.3,.8],["ot",.45,1.3,.2]], osik: 1, sik: 0, pus: 70e3},
  48: {z: [176,132,98], k: [142,104,82], sik: 0, csik: .03, osik: .05, tas: .9, b: [dalga(850, 48), kule(1700, 230, 60, .6)], bulut: 0, pus: 65e3},
  49: {z: [120,118,70], cali: [["yosunkaya",.9,1.4,.4],["cuce",.6,1.7,.6]], b: [dalga(1200, 40), golet(330, .42, 0, 70)], tas: .4, pus: 65e3},
  50: {b: [vadi({L: 3000, c0: .168, w: .01, g: .22, D: 170, duvar: .5}), mesa(4200, 1100, 90, .5)], k: [156,134,108], kat: .5},
  51: {z: [180,146,86], k: [176,112,78], kat: .5, b: [basamak(2200, 22, 500), mesa(4800, 900, 110, .4)], osik: 1, pus: 60e3},
  52: {z: [186,170,104], k: [204,190,158], kat: .6, sik: 0, osik: 1, b: [mesa(3300, 1100, 80, .6), basamak(1700, 13, 400)], pus: 75e3, bulut: 3},
  53: {z: [150,116,88], k: [128,92,72], kat: .5, sik: 0, csik: .006, osik: .02, tas: 1.6, b: [mesa(3800, 900, 85, .6), basamak(2100, 9, 600)], bulut: 0, pus: 70e3},
  54: {k: [92,90,92], kat: .5, b: [basamak(2300, 26, 500), golet(520, .46, 0, 90)], tas: .3, pus: 60e3},
  55: {b: [vadi({L: 1300, c0: .16, w: .055, g: .10, D: 4, su: 1})], pus: 18e3, bulut: 11},
  56: {z: [120,112,58], tac: [92,100,44], agac: [["mese",18,1.1,.6],["yagmur",20,1,.4]], pus: 28e3},
  57: {z: [190,164,84], agac: [["akasya",11,1.4,1]], ot: [["otuzun",1.1,1,.9],["ot",.7,1.2,.1]], sik: .004, csik: .02, osik: 1, tas: .01, b: [kubbe(3600, 110, 28, .35, 500)], pus: 65e3, bulut: 5},
  58: {z: [172,130,78], tac: [104,112,50], agac: [["mese2",10,1.1,.55],["akasya2",9,1.25,.30],["olu",7,1,.15]], ot: [["ottuy",.7,1.2,.5],["otuzun",.8,1,.5]], sik: .11, osik: .7, pus: 32e3},
  59: {z: [186,138,88], tac: [118,112,62], agac: [["diken",4.5,1.3,.75],["akasya2",6,1.3,.25]], cali: [["diken",2.2,1.3,.7],["kurucali",1.4,1.3,.3]], ot: [["ottuy",.5,1.3,1]], sik: .10, csik: .42, osik: .35, tas: .12, pus: 45e3, bulut: 3},
  60: {z: [192,168,98], agac: [["zeytin",6.5,1.15,.6],["mese",9,1.15,.2],["servi",12,.3,.2]], cali: [["makilik",2.2,1.2,.6],["adacayi",1,1.3,.4]], ot: [["ottuy",.6,1.2,.6],["otuzun",.8,1,.4]], sik: .03, csik: .16, osik: 1, pus: 60e3},
  61: {z: [84,104,44], tac: [44,76,34], agac: [["defne",20,1,.6],["cam",22,.8,.2],["palmiye",9,1,.2]], cali: [["defne",3,1.1,.5],["egrelti",1.4,1.2,.5]], pus: 26e3, bulut: 8},
  62: {agac: [["mese",18,1.05,.36],["mese2",19,1,.28],["kayin",23,.95,.36]], pus: 40e3},
  63: {z: [96,106,52], tac: [58,78,40], agac: [["hus",18,.8,.28],["cam",21,.85,.27],["ladin",21,.82,.22],["mese",16,1.05,.23]], b: [tumsek(420, 6)]},
  64: {z: [82,86,48], tac: [36,54,40], agac: [["ladin",19,.8,.55],["ladin2",18,.72,.33],["hus",12,.8,.12]], b: [golet(520, .50, 0, 100), golet(140, .72)], pus: 40e3},
  65: {z: [118,140,58], ot: [["ot",.95,1.2,.42],["otuzun",1.1,1,.30],["cicek",.85,1.2,.28]], sik: 0, csik: .01, osik: 1, tas: 0, b: [dalga(2300, 10)], pus: 60e3},
  66: {z: [190,172,104], ot: [["ottuy",.36,1.4,.85],["ot",.3,1.4,.15]], sik: 0, csik: .01, osik: .95, tas: .06, b: [dalga(3000, 8)], pus: 75e3, bulut: 4},
  67: {z: [170,152,124], k: [130,120,110], cali: [["adacayi",.7,1.4,1]], ot: [["ottuy",.35,1.3,1]], sik: 0, csik: .20, osik: .28, tas: .7, b: [sirt(4800, 260, 5000, 12000)], pus: 80e3, bulut: 2},
  68: {z: [200,154,106], k: [170,120,86], agac: [["saguaro",7.5,.62,.7],["akasya2",4.5,1.2,.3]], cali: [["sukulent",2.6,.9,.2],["kurucali",1.2,1.4,.4],["diken",1.8,1.3,.4]], ot: [["ottuy",.4,1.3,1]], sik: .035, csik: .22, osik: .22, tas: .35, b: [kule(3000, 300, 110, .5)], pus: 65e3, bulut: 2},
  69: {z: [152,122,96], k: [110,86,72], sik: 0, csik: 0, osik: 0, tas: 1.8, bulut: 0, pus: 70e3},
  70: {z: [130,122,66], sik: 0, csik: .06, osik: 1, tas: .03, b: [golet(95, .16, 0, 34), golet(600, .46, 0, 140)], pus: 60e3, bulut: 7}
};
for(const t of [55,34,42,33]) T[t].kapali = 1;
for(const t of [4,22,26,50]) T[t].kenar = 1;   // bakış noktası vadinin kenarında: altına tümsek konmaz
window.AraziTur = T;
})();
