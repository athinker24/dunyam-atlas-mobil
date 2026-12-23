/* Gök kipinin zemini: bakılan yerin basit 3B arazisi. gok.js ilk açılışta arkadan yükler.
   Atlastan gelen (piksel ~3,7 km): yükseklik, kıyı, doğal renk, örtü ve bitki yapısı, yer şekli, ayın karı. Ufuk çizgisi gezegenin
   eğriliğiyle hesaplanır, düşey abartma yok. Pikselin altındaki her şey (tepecik, tek tek ağaç, taş, ot) rastgele üretilir; boyu ve
   sıklığı o yerin yer şekli ve bitki yapısına bağlıdır. İzdüşüm gökyüzüyle aynı (stereografik): ay dağın ardına doğru yerde girer. */
"use strict";
(function(){
const RAD = Math.PI/180, NA = 480, NR = 120, DIL = 20, R0 = .6, UZAK = 2.1e5, GOZ = 5;
const ORTAK = `uniform vec3 c0,r0,u0;uniform vec4 ekr;/* F,cx,cy,- */uniform vec2 boy;uniform float goz;out float vz;
vec4 izdus(vec3 p){float L=length(p);vec3 d=p/L;float z=dot(d,c0),k=2.*ekr.x/max(1.+z,.02);vz=z;return vec4((ekr.y+k*dot(d,r0))/boy.x*2.-1.,1.-(ekr.z-k*dot(d,u0))/boy.y*2.,log2(L+1.)/9.-1.,1.);}`;
const ISIK = `uniform vec3 isikYon,isikRenk,ortam,ufuk,tepe;uniform float sis;in float vz;out vec4 cik;
vec3 pus(vec3 c,float d){return mix(c,ufuk,1.-exp(-d/sis));}`;
const VS = `#version 300 es
precision highp float;in vec3 p;in vec4 n;in vec4 r;in float kar;out vec3 P;out vec3 N;out vec4 K;out float S,kaya;${ORTAK}
void main(){P=p-vec3(0,0,goz);N=n.xyz;kaya=n.w;K=vec4(r.rgb*r.rgb,r.a);S=kar;gl_Position=izdus(P);}`;
const FS = `#version 300 es
precision highp float;in vec3 P;in vec3 N;in vec4 K;in float S,kaya;${ISIK}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float g(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
uniform float zaman;
void main(){if(vz<-.9)discard;float d=length(P);vec3 n=normalize(N),v=-P/d,c;
 if(K.a>.5){vec2 q=P.xy;float a=exp(-d/420.),z=1./(1.+d/2500.);vec2 e=vec2(g(q*.55+zaman*3.)-.5,g(q*.5-zaman*2.6+9.)-.5)*.30*a+vec2(g(q*.09+zaman)-.5,g(q*.08-zaman+4.)-.5)*.13*z+(d<160.?vec2(g(q*1.9-zaman*6.)-.5,g(q*2.1+zaman*5.)-.5)*.26/(1.+d/50.):vec2(0.));
  n=normalize(vec3(e,1.));float fr=.04+.96*pow(1.-max(dot(n,v),0.),5.);vec3 y=mix(ufuk,tepe,clamp(reflect(-v,n).z*2.2,0.,1.));c=vec3(.006,.026,.045)*(ortam*1.6+isikRenk*max(isikYon.z,0.)*.7);c=mix(c,y,clamp(fr,0.,.92));
  vec3 yy=normalize(isikYon+v);c+=isikRenk*pow(max(dot(n,yy),0.),420.)*1.5*smoothstep(4.,70.,d);c=pus(c,d*1.0);
 }else{vec2 w=P.xy;float a=1./(1.+d/70.),b=1./(1.+d/900.),x=(d<700.?(g(w*2.3)-.5)*.30*a:0.)+(d<6000.?(g(w*.33)-.5)*.34*b:0.)+(g(P.xy*.035)-.5)*.26/(1.+d/9000.);
  c=mix(K.rgb,vec3(.17,.15,.13),clamp(kaya+x*.5,0.,1.)*step(.02,kaya));c*=1.+x*1.5;c=mix(c,vec3(.74,.79,.86),smoothstep(.35,.62,S+x*.7)*(1.-.75*smoothstep(.55,.95,kaya)));
  c*=ortam*(.65+.35*n.z)+isikRenk*max(dot(n,isikYon),0.);c=pus(c,d);}
 cik=vec4(sqrt(c/(1.+.22*c)),1);}`;
const VB = `#version 300 es
precision highp float;in vec3 p;in vec3 n;in float t;in vec4 y;in vec4 b;in vec3 v;out vec3 N,K,V;out float d,T;${ORTAK}
void main(){float c=cos(b.x),s=sin(b.x);vec3 q=vec3(p.xy*b.y,p.z)*y.w;q=vec3(c*q.x-s*q.y,s*q.x+c*q.y,q.z);N=vec3(c*n.x-s*n.y,s*n.x+c*n.y,n.z);K=vec3(t,b.z,b.w);V=v;vec3 P=y.xyz+q-vec3(0,0,goz);d=length(P);T=p.z;gl_Position=izdus(P);}`;
const FB = `#version 300 es
precision highp float;in vec3 N,K,V;in float d,T;uniform vec3 govde,yaprak;uniform float karli,veri;${ISIK}
void main(){if(vz<-.9)discard;vec3 n=normalize(N),c=K.x<.5?govde:mix(yaprak,V,veri)*vec3(.82+.36*K.y,.86+.28*K.y,.80+.3*K.z);c*=K.x<.5?1.:.62+.5*T;c=mix(c,vec3(.74,.79,.86),karli*smoothstep(.15,.7,n.z)*.9);
 c*=ortam*(.6+.4*n.z)+isikRenk*max(dot(n,isikYon)*.8+.2*step(0.,isikYon.z),0.);c=pus(c,d);cik=vec4(sqrt(c/(1.+.22*c)),1);}`;

/* --- gürültü --- */
const hs = (x, y) => { let h = Math.imul(x, 374761393)^Math.imul(y, 668265263); h = Math.imul(h^(h>>>13), 1274126177); return ((h^(h>>>16))>>>0)/4294967296; };
function gur(x, y){ const i = Math.floor(x), j = Math.floor(y), f = x-i, g = y-j, u = f*f*(3-2*f), v = g*g*(3-2*g), a = hs(i, j), b = hs(i+1, j), c = hs(i, j+1), d = hs(i+1, j+1); return (a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v)*2-1; }
const ys = (a, b, x) => { x = Math.max(0, Math.min(1, (x-a)/(b-a))); return x*x*(3-2*x); }, kis = (a, b, x) => Math.max(a, Math.min(b, x));

/* --- basit biçimler: üçgen listesi [x,y,z, nx,ny,nz, yaprak mı]; boy 1 --- */
function bicim(f){ const V = []; const uc = (a, b, c, t, dis) => { const u = b.map((q, i) => q-a[i]), w = c.map((q, i) => q-a[i]); let n = [u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]]; const L = Math.hypot(...n) || 1; n = n.map(q => q/L); if(dis){ const m = a.map((q, i) => (q+b[i]+c[i])/3-dis[i]); if(m[0]*n[0]+m[1]*n[1]+m[2]*n[2] < 0) n = n.map(q => -q); } for(const p of [a, b, c]) V.push(...p, ...n, t); };
  const koni = (r, z0, z1, k, t, e = 0) => { for(let i=0;i<k;i++){ const a = 6.2832*i/k+e, b = 6.2832*(i+1)/k+e; uc([r*Math.cos(a), r*Math.sin(a), z0], [r*Math.cos(b), r*Math.sin(b), z0], [0, 0, z1], t, [0, 0, z0]); } };
  const top = (x, y, z, r, rz, k, t) => { const H = [[-.75,.66],[-.1,1],[.62,.75]]; const P = (h, i) => { const e = 1+.16*(hs(i%k+k*h, 7+Math.round(x*50))-.5)*2; return [x+r*H[h][1]*e*Math.cos(6.2832*(i+h*.5)/k), y+r*H[h][1]*e*Math.sin(6.2832*(i+h*.5)/k), z+rz*H[h][0]]; }, m = [x, y, z];
    for(let i=0;i<k;i++){ for(let h=0;h<2;h++){ uc(P(h, i), P(h, i+1), P(h+1, i), t, m); uc(P(h, i+1), P(h+1, i+1), P(h+1, i), t, m); } uc(P(2, i), P(2, i+1), [x, y, z+rz*.9], t, m); } };
  f(koni, top, uc); return new Float32Array(V); }
const BICIM = {
  igne: bicim((k) => { k(.035, 0, .5, 4, 0); k(.20, .13, .58, 7, 1); k(.155, .36, .79, 7, 1, .4); k(.10, .60, 1, 6, 1, .8); }),
  yaprakli: bicim((k, t) => { k(.045, 0, .75, 4, 0); t(0, 0, .64, .29, .34, 7, 1); t(.17, .07, .50, .19, .20, 6, 1); t(-.14, -.11, .54, .19, .21, 6, 1); }),
  akasya: bicim((k, t) => { k(.05, 0, .95, 4, 0); t(0, 0, .86, .52, .13, 8, 1); t(.24, .12, .73, .28, .08, 6, 1); }),
  palmiye: bicim((k, t, u) => { k(.03, 0, 1.6, 4, 0); for(let i=0;i<8;i++){ const a = .7854*i, c = Math.cos(a), s = Math.sin(a), o = [0, 0, .93], m = [c*.20, s*.20, 1], e = [c*.40, s*.40, .82], y = [-s*.045, c*.045, 0]; u(o, m.map((q, j) => q+y[j]), m.map((q, j) => q-y[j]), 1, [0, 0, 0]); u(m.map((q, j) => q+y[j]), e, m.map((q, j) => q-y[j]), 1, [0, 0, 0]); } }),
  yaprakli_u: bicim((k, t) => { k(.05, 0, .6, 3, 0); t(0, 0, .60, .33, .38, 5, 1); }),
  akasya_u: bicim((k, t) => { k(.05, 0, .9, 3, 0); t(0, 0, .86, .52, .13, 5, 1); }),
  cali_u: bicim((k, t) => { t(0, 0, .42, .58, .5, 4, 1); }),
  cali: bicim((k, t) => { t(0, 0, .42, .55, .5, 6, 1); t(.35, .2, .3, .35, .34, 5, 1); }),
  tas: bicim((k, t) => { t(0, 0, .28, .75, .55, 6, 1); }),
  ot: bicim((k, t, u) => { for(let i=0;i<5;i++){ const a = 1.2566*i, c = Math.cos(a), s = Math.sin(a); u([c*.1-s*.07, s*.1+c*.07, 0], [c*.1+s*.07, s*.1-c*.07, 0], [c*.42, s*.42, .75+.25*(i%2)], 1, [0, 0, -2]); } })};
// doğal örtü (gorunum.json "dogal" sırası) -> biçimler [ad, boy m, oran]
const AGAC = {1: [["yaprakli", 24, .78], ["palmiye", 17, .22]], 2: [["yaprakli", 15, .86], ["igne", 17, .14]], 3: [["igne", 14, .93], ["yaprakli", 10, .07]], 4: [["yaprakli", 11, 1]], 5: [["yaprakli", 8, 1]], 6: [["yaprakli", 6, 1]], 7: [["igne", 6, 1]], 8: [["akasya", 5, 1]], 10: [["yaprakli", 11, 1]], 11: [["akasya", 8, .8], ["yaprakli", 9, .2]]};
const SIK = {1: 1, 2: .2, 3: .012, 4: .008, 5: .002, 6: .012, 7: 0}, CALI = {1: .12, 2: .25, 3: 1, 4: .05, 5: .16, 6: .30, 7: .015}, OT = {1: .5, 2: .9, 3: .5, 4: 1, 5: .6, 6: .16, 7: .01}, TAS = {1: .02, 2: .05, 3: .12, 4: .05, 5: .22, 6: .40, 7: .5};
const ad0 = ad => ad.replace("_u", "");   // _u: uzaktakiler için az üçgenli biçim
const YAP = {igne: [.030,.062,.044], yaprakli: [.060,.115,.034], akasya: [.110,.130,.045], palmiye: [.060,.120,.040], cali: [.125,.145,.066], tas: [.20,.18,.155], ot: [.17,.20,.075]};

function kur(cv, R, haber){
  const gl = cv.getContext("webgl2", {alpha: true, antialias: true, premultipliedAlpha: true}); if(!gl) throw Error("WebGL2 yok");
  let sur = 0, U = {}, UB = {}, hazir = null, no = 0, kayip = false, temiz = false; const dosya = {}, RM = R*1000;
  const prog = (v, f, u, a) => { const p = gl.createProgram(); for(const [t, k] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]){ const s = gl.createShader(t); gl.shaderSource(s, k); gl.compileShader(s); if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s) || "gölgelendirici"); gl.attachShader(p, s); } a.forEach((q, i) => gl.bindAttribLocation(p, i, q)); gl.linkProgram(p); if(!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p) || "bağlanamadı"); const O = {p}; for(const q of u) O[q] = gl.getUniformLocation(p, q); return O; };
  const GEN = ["c0","r0","u0","ekr","boy","isikYon","isikRenk","ortam","ufuk","tepe","sis","goz"];
  function basla(){ U = prog(VS, FS, [...GEN, "zaman"], ["p","n","r","kar"]); UB = prog(VB, FB, [...GEN, "govde","yaprak","karli","veri"], ["p","n","t","y","b","v"]); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); }
  basla(); cv.addEventListener("webglcontextlost", e => { e.preventDefault(); kayip = true; }); cv.addEventListener("webglcontextrestored", () => { kayip = false; basla(); const h = hazir; hazir = null; if(h) kurYer(h.n, h.ay, h.sinir, h.ust); });

  /* --- veri: yalnız çevredeki pencere çözülür, ana iş parçacığının dışında --- */
  const al = ad => dosya[ad] || (dosya[ad] = fetch(`data/${ad}`).then(r => { if(!r.ok) throw Error(ad); return ad.endsWith("json") ? r.json() : r.blob(); }).catch(e => { delete dosya[ad]; throw e; }));
  // boyut dosyadan (PNG başlığı)
  async function pencere(ad, bb, n){ const b = await al(ad), bas = new DataView(await b.slice(16, 24).arrayBuffer()), w = bas.getUint32(0), h = bas.getUint32(4), dx = (bb[2]-bb[0])/w, dy = (bb[3]-bb[1])/h, cl = Math.max(.12, Math.cos(n.lat*RAD)), yx = Math.ceil(Math.min(9, 2.15/cl)/dx)+2, yy = Math.ceil(2.15/dy)+2, sx = Math.floor((n.lon-bb[0])/dx)-yx, sy = Math.floor((bb[3]-n.lat)/dy)-yy, W = 2*yx+1, H = 2*yy+1;
    const x0 = Math.max(0, sx), y0 = Math.max(0, sy), x1 = Math.min(w, sx+W), y1 = Math.min(h, sy+H), d = new Uint8ClampedArray(W*H*4); if(x1 > x0 && y1 > y0){ const im = await createImageBitmap(b, x0, y0, x1-x0, y1-y0, {colorSpaceConversion: "none", premultiplyAlpha: "none"}), t = document.createElement("canvas"); t.width = W; t.height = H; const c = t.getContext("2d", {willReadFrequently: true}); c.drawImage(im, x0-sx, y0-sy); im.close(); d.set(c.getImageData(0, 0, W, H).data); }
    return {d, W, H, x: lon => (lon-bb[0])/dx-sx-.5, y: lat => (bb[3]-lat)/dy-sy-.5}; }
  // ikinci derece B-eğrisi: yumuşak, taşmasız
  function duz(f, W, H, x, y){ const i = Math.round(x), j = Math.round(y), u = x-i, v = y-j, a = [.5*(.5-u)*(.5-u), .75-u*u, .5*(.5+u)*(.5+u)], b = [.5*(.5-v)*(.5-v), .75-v*v, .5*(.5+v)*(.5+v)]; let s = 0; for(let q=0;q<3;q++){ const J = kis(0, H-1, j+q-1)*W; for(let p=0;p<3;p++) s += a[p]*b[q]*f[J+kis(0, W-1, i+p-1)]; } return s; }

  // Catmull-Rom: yükseklikte dorukları korur (B-eğrisi alçaltır)
  function dik(f, W, H, x, y){ const i = Math.floor(x), j = Math.floor(y), k = u => { const v = u*u, w = v*u; return [-.5*w+v-.5*u, 1.5*w-2.5*v+1, -1.5*w+2*v+.5*u, .5*w-.5*v]; }, a = k(x-i), b = k(y-j); let s = 0; for(let q=0;q<4;q++){ const J = kis(0, H-1, j+q-1)*W; for(let p=0;p<4;p++) s += a[p]*b[q]*f[J+kis(0, W-1, i+p-1)]; } return Math.max(0, s); }

  async function kurYer(n, ay, sinir, ust){ const bu = ++no, S = sinir; if(hazir && hazir.n.lat === n.lat && hazir.n.lon === n.lon){ karAl(ay); haber(); return; }
    hazir = null; sur++; temiz = false; const J = await al("gorunum.json"), [Y, G, V] = await Promise.all([pencere("yukseklik.png", S, n), pencere("gorunum.png", J.kesit, n), pencere("gorunum_veri.png", J.kesit, n)]); if(bu !== no) return;
    const g = uret(n, Y, G, V, ust); await new Promise(ok => { const f = () => { if(bu !== no) return ok(); const t0 = performance.now(); let r; do r = g.next(); while(!r.done && performance.now()-t0 < 7); if(r.done){ hazir = yukleGL(r.value); hazir.n = n; hazir.sinir = S; hazir.ust = ust; ok(); } else setTimeout(f, 0); }; f(); });
    if(bu !== no || !hazir) return; hazir.ay = -1; sur++; await karAl(ay); haber(); }

  // yüzeyin tamamı; yer yer bırakır (yield), kare düşürmez
  function* uret(n, Y, G, V, ust){
    const h1 = new Float32Array(Y.W*Y.H), al_ = new Float32Array(G.W*G.H), gen = new Float32Array(G.W*G.H), kr = [0,1,2].map(() => new Float32Array(G.W*G.H)); for(let i=0;i<h1.length;i++){ const q = Y.d[4*i]/255; h1[i] = q*q*ust; } yield;
    for(let i=0;i<al_.length;i++){ al_[i] = G.d[4*i+3] > 127 ? 1 : 0; gen[i] = [4, 12, 28, 110, 380][V.d[4*i+1]>>3] || 4; for(let q=0;q<3;q++) kr[q][i] = al_[i] ? Math.pow(G.d[4*i+q]/255, 2) : 0; } yield;
    const cl = Math.max(.12, Math.cos(n.lat*RAD)), kx = Math.round(n.lon*300), ky = Math.round(n.lat*300);   // gürültü tohumu: yer
    const LL = (E, N) => [n.lon+E/(RM*Math.max(.12, Math.cos((n.lat+N/RM/RAD*.5)*RAD)))/RAD, n.lat+N/RM/RAD], g = (E, N, L, s) => gur(E/L+s*17.3+kx, N/L-s*9.1+ky);
    // bir noktanın yüksekliği, suyu; yakında tümsekler sönümlü ki göğün önü açık kalsın
    function yer(E, N){ const r = Math.hypot(E, N), w = 1700*ys(300, 7000, r), [lo, la] = LL(E+w*g(E, N, 5200, 1), N+w*g(E, N, 5200, 2)), gx = G.x(lo), gy = G.y(la), a = duz(al_, G.W, G.H, gx, gy); let b = dik(h1, Y.W, Y.H, Y.x(lo), Y.y(la));
      if(a < .5){ return {h: b < 45 ? 0 : b, su: 1, gx, gy, a}; }
      const c = ys(.5, .8, a), G0 = duz(gen, G.W, G.H, gx, gy), s = ys(150, 6000, r); let q = 0, t = 1, L = 6400; for(let k=0;k<6;k++){ const z = g(E, N, L, k+3); q += t*(G0 > 90 ? .55*z+.45*(1-2*Math.abs(z)) : z); t *= .48; L *= .46; }
      return {h: Math.max(.8, b*(.25+.75*c))+(q*G0*s*.8+.5*g(E, N, 31, 11)*ys(8, 60, r)+.12*g(E, N, 6, 12))*c, su: 0, gx, gy, a}; }
    const o = yer(0, 0), goz = o.h+GOZ, top_ = (NA)*(NR), P = new Float32Array(top_*3), N_ = new Int8Array(top_*4), K = new Uint8Array(top_*4), prof = new Float32Array(NA).fill(-9), YG = new Uint16Array(top_*2), or = Math.pow(UZAK/R0, 1/(NR-1)), yat = new Float32Array(NR), dus = r => r*r*.87/(2*RM);
    for(let k=0;k<NR;k++) yat[k] = R0*Math.pow(or, k);
    for(let k=0;k<NR;k++){ const r = yat[k]; for(let i=0;i<NA;i++){ const th = 2*Math.PI*i/NA, s = Math.sin(th), c = Math.cos(th); let q = yer(r*s, r*c), h = q.h; if(r > 9000 && !q.su) for(const m of [.94, 1.05]){ const z = yer(r*m*s, r*m*c); if(z.h > h) h = z.h; }
        const j = k*NA+i, z = h-goz-dus(r); P[3*j] = r*s; P[3*j+1] = r*c; P[3*j+2] = z; const e = Math.atan2(z, r)/RAD; if(e > prof[i]) prof[i] = e; K[4*j+3] = 255*kis(0, 1, .5+(.5-q.a)*2.2);   // kıyı: parça gölgelendiricide .5'ten geçer, basamaksız
         YG[2*j] = kis(0, G.W-1, Math.round(q.gx)); YG[2*j+1] = kis(0, G.H-1, Math.round(q.gy));
        { const a = Math.max(.05, duz(al_, G.W, G.H, q.gx, q.gy)); const v = [0,1,2].map(u => duz(kr[u], G.W, G.H, q.gx, q.gy)/a), gr = .35*v[0]+.5*v[1]+.15*v[2]; for(let u=0;u<3;u++) K[4*j+u] = 255*Math.sqrt(kis(0, 1, (v[u]*.72+gr*.28)*.80)); } } yield; }
    for(let k=0;k<NR;k++){ for(let i=0;i<NA;i++){ const j = k*NA+i, a = k*NA+(i+1)%NA, b = k*NA+(i+NA-1)%NA, c = Math.min(NR-1, k+1)*NA+i, d = Math.max(0, k-1)*NA+i, u = [P[3*a]-P[3*b], P[3*a+1]-P[3*b+1], P[3*a+2]-P[3*b+2]], w = [P[3*c]-P[3*d], P[3*c+1]-P[3*d+1], P[3*c+2]-P[3*d+2]]; let x = u[1]*w[2]-u[2]*w[1], y = u[2]*w[0]-u[0]*w[2], z = u[0]*w[1]-u[1]*w[0]; if(z < 0){ x = -x; y = -y; z = -z; } const L = Math.hypot(x, y, z) || 1; N_[4*j] = 127*x/L; N_[4*j+1] = 127*y/L; N_[4*j+2] = 127*z/L; const eg = Math.hypot(x, y)/(z || 1e-6); N_[4*j+3] = K[4*j+3] > 127 ? 0 : 127*.85*ys(.38, .85, eg); } if(k%8 === 7) yield; }
    const renk = q => { const a = Math.max(.05, duz(al_, G.W, G.H, q.gx, q.gy)), v = kr.map(k => duz(k, G.W, G.H, q.gx, q.gy)/a), gr = .35*v[0]+.5*v[1]+.15*v[2]; return v.map(w => kis(0, 1, (w*.72+gr*.28)*.80)); };
    /* bitki ve taş: boyunun en az 6 katı uzakta (açıklık); logaritmik seyrelme */
    const B = {}, ekle = (ad, E, N, h, en, kod) => { const q = yer(E, N); if(q.su || q.a < .56) return; const uz = Math.hypot(E, N) > 220 && BICIM[ad+"_u"] ? ad+"_u" : ad; (B[uz] = B[uz] || []).push(E, N, q.h-goz-dus(Math.hypot(E, N))-.02*h, h, 6.28*hs(kod, 5), en, hs(kod, 6), hs(kod, 7), ...renk(q).map(v => v*.8)); };
    const ortu = (E, N) => { const w = 900*ys(200, 2500, Math.hypot(E, N)), [lo, la] = LL(E+w*g(E, N, 1500, 21), N+w*g(E, N, 1500, 22)), i = 4*(kis(0, G.H-1, Math.round(G.y(la)))*G.W+kis(0, G.W-1, Math.round(G.x(lo)))); return G.d[i+3] < 128 ? null : {y: V.d[i+1]&7, o: V.d[i+2]>>4, s: V.d[i+1]>>3}; };
    const sac = (say, a, b, f) => { for(let k=0;k<say;k++){ const z = Math.round(kx*7+ky*13+k*31+say), r = a*Math.pow(b/a, hs(z, 1)), t = 6.2832*hs(z, 2), E = r*Math.sin(t), N = r*Math.cos(t), O = ortu(E, N); if(O) f(O, E, N, r, z); } };
    const obek = (E, N) => .5+.5*g(E, N, 260, 31);
    for(let p=0;p<9;p++){ sac(420+p, 45, 3200, (O, E, N, r, z) => { const L = AGAC[O.o]; if(!L) return; const s = SIK[O.y] ?? 0; if(hs(z, 3) > s*(O.y === 1 ? 1 : .3+1.4*obek(E, N))) return; let u = hs(z, 4), c = L[0]; for(const q of L){ c = q; if((u -= q[2]) < 0) break; } const h = c[1]*(.65+.6*hs(z, 8)); if(r < 6*h) return; ekle(c[0], E, N, h, (.8+.4*hs(z, 9))*(O.y === 1 ? 1+.8*ys(250, 900, r) : 1), z); }); yield; }
    sac(900, 14, 1100, (O, E, N, r, z) => { if(hs(z, 3) < (CALI[O.y] ?? 0)*(.4+1.2*obek(E, N))){ const h = (O.y === 5 ? .35 : 1)*(.4+.9*hs(z, 8)); if(r > 7*h) ekle("cali", E, N, h, 1+.6*hs(z, 9), z); } }); yield;
    sac(500, 9, 1400, (O, E, N, r, z) => { if(hs(z, 3) < (TAS[O.y] ?? 0)*(O.s >= 3 ? 1.5 : .7)){ const h = .25+1.5*Math.pow(hs(z, 8), 3)*Math.min(3, .5+r/150); if(r > 7*h) ekle("tas", E, N, h, 1+.7*hs(z, 9), z); } }); yield;
    sac(1500, 5, 75, (O, E, N, r, z) => { if(hs(z, 3) < (OT[O.y] ?? 0)) ekle("ot", E, N, .25+.4*hs(z, 8), 1, z); });
    return {P, N_, K, prof, YG, B, maks: Math.max(...prof), rakim: o.su ? null : o.h, su: !!o.su, GW: G.W, G, LL, yat}; }

  const tampon = (v, h = gl.ARRAY_BUFFER, u = gl.STATIC_DRAW) => { const b = gl.createBuffer(); gl.bindBuffer(h, b); gl.bufferData(h, v, u); return b; };
  let idx = null, eski = null;
  function yukleGL(D){ if(eski){ for(const q of eski.b) gl.deleteBuffer(q); for(const q of eski.v) gl.deleteVertexArray(q); }
    const ix = new Uint16Array((NR-1)*NA*6); let s = 0; for(let d=0;d<NA;d+=DIL) for(let k=0;k<NR-1;k++) for(let i=d;i<d+DIL;i++){ const a = k*NA+i, b = k*NA+(i+1)%NA; ix.set([a, b, a+NA, b, b+NA, a+NA], s); s += 6; }
    const vao = gl.createVertexArray(), b = [], bagla = (y, bf, n, t, nr, ad, o, bol) => { gl.bindBuffer(gl.ARRAY_BUFFER, bf); gl.enableVertexAttribArray(y); gl.vertexAttribPointer(y, n, t, nr, ad, o); gl.vertexAttribDivisor(y, bol || 0); };
    gl.bindVertexArray(vao); let q; b.push(q = tampon(D.P)); bagla(0, q, 3, gl.FLOAT, false, 0, 0); b.push(q = tampon(D.N_)); bagla(1, q, 4, gl.BYTE, true, 0, 0); b.push(q = tampon(D.K)); bagla(2, q, 4, gl.UNSIGNED_BYTE, true, 0, 0); const karB = tampon(new Uint8Array(NA*NR), gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); b.push(karB); bagla(3, karB, 1, gl.UNSIGNED_BYTE, true, 0, 0); b.push(tampon(ix, gl.ELEMENT_ARRAY_BUFFER)); const v = [vao];
    const bit = []; for(const ad in D.B){ const a = gl.createVertexArray(); v.push(a); gl.bindVertexArray(a); b.push(q = tampon(BICIM[ad])); bagla(0, q, 3, gl.FLOAT, false, 28, 0); bagla(1, q, 3, gl.FLOAT, false, 28, 12); bagla(2, q, 1, gl.FLOAT, false, 28, 24); b.push(q = tampon(new Float32Array(D.B[ad]))); bagla(3, q, 4, gl.FLOAT, false, 44, 0, 1); bagla(4, q, 4, gl.FLOAT, false, 44, 16, 1); bagla(5, q, 3, gl.FLOAT, false, 44, 32, 1); bit.push({ad, vao: a, uc: BICIM[ad].length/7, say: D.B[ad].length/11}); }
    gl.bindVertexArray(null); eski = {b, v}; return {vao, karB, bit, say: ix.length, prof: D.prof, prof0: D.prof, maks: D.maks, rakim: D.rakim, su: D.su, D, karli: 0}; }

  // ayın karı (kar_01..12.png): yalnız renk değişir, yüzey yeniden kurulmaz
  let karIs = null;
  async function karAl(ay){ const h = hazir; if(!h || h.ay === ay || karIs) return; karIs = true; try{ const n = h.n, K = await pencere(`kar_${String(ay+1).padStart(2, "0")}.png`, h.sinir, n); if(hazir !== h) return; const f = new Float32Array(K.W*K.H); for(let i=0;i<f.length;i++) f[i] = K.d[4*i]; const o = new Uint8Array(NA*NR), P = h.D.P;
      for(let j=0;j<o.length;j++){ if(h.D.K[4*j+3] > 200) continue; const [lo, la] = h.D.LL(P[3*j], P[3*j+1]); o[j] = 255*ys(15, 60, duz(f, K.W, K.H, K.x(lo), K.y(la))); } gl.bindBuffer(gl.ARRAY_BUFFER, h.karB); gl.bufferSubData(gl.ARRAY_BUFFER, 0, o); h.karli = ys(15, 60, duz(f, K.W, K.H, K.x(n.lon), K.y(n.lat))); h.ay = ay; sur++; haber(); }catch(e){ console.error("kar", e); h.ay = ay; } finally { karIs = null; } }

  /* s: {F,cx,cy,c0,r0,u0,W,HH, gunes:[E,N,U], ay:[E,N,U], ayPay, GA, tepe, ufuk, pay, alt: ekranın altındaki yükseklik} */
  function ciz(s){ if(!hazir || kayip) return false; if(s.alt > hazir.maks+1){ if(!temiz){ gl.clear(gl.COLOR_BUFFER_BIT); temiz = true; } return true; } temiz = false;
    gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT); const r = q => q.map(w => w*w/65025)   // ışık doğrusal, çıkışta karekök
      , gun = s.GA > -1, g = ys(-1, 12, s.GA)*(1-s.pay), sari = ys(0, 22, s.GA), aci = gun ? s.gunes : s.ay;
    const isik = gun ? [1.15*g, 1.15*g*(.52+.44*sari), 1.15*g*(.24+.62*sari)] : [.042, .052, .072].map(q => q*s.ayPay*ys(0, 12, s.ayAl)*ys(-2, -9, s.GA)), uf = r(s.ufuk), tp = r(s.tepe), gk = .10+.90*ys(-10, 8, s.GA)*(1-.8*s.pay), ort = [0,1,2].map(i => (.5*uf[i]+.5*tp[i])*.95*gk+[.0065, .0090, .0140][i]*(1+1.2*s.ayPay*ys(0, 12, s.ayAl)));
    for(const O of [U, UB]){ gl.useProgram(O.p); gl.uniform3fv(O.c0, s.c0); gl.uniform3fv(O.r0, s.r0); gl.uniform3fv(O.u0, s.u0); gl.uniform4f(O.ekr, s.F, s.cx, s.cy, 0); gl.uniform2f(O.boy, s.W, s.HH); gl.uniform3fv(O.isikYon, aci); gl.uniform3fv(O.isikRenk, isik); gl.uniform3fv(O.ortam, ort); gl.uniform3fv(O.ufuk, uf); gl.uniform3fv(O.tepe, tp); gl.uniform1f(O.sis, 85000); gl.uniform1f(O.goz, s.goz); }
    for(const b of hazir.bit){ const k = YAP[ad0(b.ad)]; gl.uniform3fv(UB.yaprak, k); gl.uniform3f(UB.govde, .055, .038, .026); gl.uniform1f(UB.veri, ad0(b.ad) === "tas" ? .35 : .6); gl.uniform1f(UB.karli, b.ad === "ot" ? 0 : hazir.karli); if(b.ad === "ot" && hazir.karli > .5) continue; gl.bindVertexArray(b.vao); gl.drawArraysInstanced(gl.TRIANGLES, 0, b.uc, b.say); }
    gl.useProgram(U.p); gl.uniform1f(U.zaman, s.zaman); gl.bindVertexArray(hazir.vao);
    // yalnız görüş alanındaki yön dilimleri; ekranın altı ayak dibine yakınsa hepsi
    const dl = hazir.say/(NA/DIL), ac = DIL*360/NA; let bas = -1; for(let q=0;q<=NA/DIL;q++){ const f = Math.abs(((q+.5)*ac-s.az+540)%360-180), g = q < NA/DIL && f < s.yanAci+ac/2+3; if(g && bas < 0) bas = q; if(!g && bas >= 0){ gl.drawElements(gl.TRIANGLES, (q-bas)*dl, gl.UNSIGNED_SHORT, bas*dl*2); bas = -1; } } gl.bindVertexArray(null); return true; }
  return {kurYer, karAl, ciz, surum: () => sur, hazir: () => !!hazir, rakim: () => hazir ? hazir.rakim : null,
    // bakış yüksekliği değişince arazinin ufku yeniden bulunur
    yuksel: h => { if(!hazir) return; if(!h){ hazir.prof = hazir.prof0; return; } const P = hazir.D.P, o = new Float32Array(NA).fill(-9); for(let j=0;j<NA*NR;j++){ const e = Math.atan2(P[3*j+2]-h, Math.hypot(P[3*j], P[3*j+1]))/RAD; if(e > o[j%NA]) o[j%NA] = e; } hazir.prof = o; },
    bilgi: () => hazir && {rakim: hazir.rakim, su: hazir.su, maks: hazir.maks, karli: hazir.karli, ay: hazir.ay, bit: hazir.bit.map(b => [b.ad, b.say])},
    ufuk: az => { if(!hazir) return 0; const x = ((az%360)+360)%360/360*NA, i = Math.floor(x)%NA, w = x-Math.floor(x); return hazir.prof[i]*(1-w)+hazir.prof[(i+1)%NA]*w; }}; }
window.Arazi = {kur};
})();
