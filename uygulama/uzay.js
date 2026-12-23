/* Uzay görünümü: gezegen, üç ay ve yörüngeleri dışarıdan. gok.js "Uzay"a ilk basışta yükler.
   Uzaklıklar ve gölgeler gerçek ölçekte; uzaktan bir pikselin altına düşen cisim en küçük nokta boyuna büyütülür (ekranda yazar).
   Eksen: tutulum düzlemi, gezegen merkezli, dönmeyen (gok_hesap.js ile aynı). Küreler WebGL, çizgi ve yazılar üstteki 2B tuvalde. */
"use strict";
(function(){
const RAD = Math.PI/180, VS = `attribute vec2 a;attribute vec4 p;varying vec2 s;void main(){s=a;gl_Position=p;}`;
/* Her cisim, kameraya dik bir kare. s: kare içi yer, kenar = 1. n: yüzey dikmesi (tutulum ekseni). Uzunluk birimi 1000 km. */
const FS = `precision highp float;varying vec2 s;
uniform vec3 e1,e2,e3,yer,gunes;uniform vec4 engel[3];uniform vec3 renk;uniform float oran,yari,pix,gezegen,rGunes,yildiz,ce,se,kara,dokuVar;uniform vec4 kesit;uniform sampler2D doku;
float ort(vec3 P,vec4 o){vec3 m=o.xyz-P,g=gunes-P;float dm=length(m),dg=length(g);m/=dm;g/=dg;if(dot(m,g)<0.)return 0.;float d=length(cross(m,g)),a=o.w/dm,b=rGunes/dg;
 return (1.-smoothstep(abs(b-a),a+b,d))*min(1.,a*a/(b*b));}
void main(){float r=length(s);if(r>1.12)discard;
 float q=min(r,1.),tm=oran/sqrt(1.-oran*oran),th=atan(q*tm),fi=asin(min(1.,sin(th)/oran))-th;vec2 y=r>0.?s/r:vec2(0.);
 vec3 n=normalize(sin(fi)*(y.x*e1+y.y*e2)+cos(fi)*e3),P=yer+n*yari,g=normalize(gunes-P);float mu=dot(n,g),k=clamp((1.-r)*pix+.5,0.,1.);
 if(gezegen>.5){
  float X=n.x,Y=n.y*ce-n.z*se,Z=n.y*se+n.z*ce,lat=asin(clamp(Z,-1.,1.))*57.29578,lon=mod((atan(Y,X)-yildiz)*57.29578+540.,360.)-180.;
  vec3 deniz=vec3(.050,.135,.225),c=deniz;vec2 u=vec2((lon-kesit.x)/(kesit.z-kesit.x),(kesit.w-lat)/(kesit.w-kesit.y));
  float a=0.;vec4 d=texture2D(doku,clamp(u,0.,1.));if(dokuVar>.5&&u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){a=d.a*kara;c=mix(deniz,d.rgb/max(d.a,.01),a);}
  float o=1.;for(int i=0;i<3;i++)o*=1.-ort(P,engel[i]);
  float gun=smoothstep(-.10,.22,mu),v=dot(n,e3),par=pow(max(0.,dot(n,normalize(g+e3))),70.)*.13*(1.-a);
  vec3 z=c*(.10+gun*(.30+.85*max(mu,0.))*o)+par*gun*o;z+=vec3(.20,.42,.72)*pow(1.-max(v,0.),3.)*gun*o*.75;
  float dis=(1.-k)*clamp(1.-(r-1.)/.09,0.,1.);dis*=dis*.45*gun*step(12.,pix);
  gl_FragColor=vec4(z*k+vec3(.30,.55,.9)*dis,max(k,dis));
 }else{float o=1.-ort(P,engel[0]);vec3 c=renk*(.03+smoothstep(-.02,.16,mu)*(.55+.45*max(mu,0.))*o);c+=renk*vec3(.36,.11,.05)*(1.-o)*smoothstep(-.02,.2,mu);gl_FragColor=vec4(c*k,k);}
}`;
const RENK = [[.93,.91,.88],[.91,.88,.84],[.89,.88,.86]], ENKUCUK = [1.7, 2.3, 3.2, 4.6], ic = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], cik = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]];
const kes = (a, b, x) => Math.max(a, Math.min(b, x)), TAM = 1.32e6;

function kur(cv, H, ortak, haber){
  const gl = cv.getContext("webgl", {alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: "high-performance"}); if(!gl) throw Error("bu tarayıcıda WebGL yok");
  let pr, U, tampon, doku, dokuVar = 0, kesit = [0, 0, 1, 1];
  function hazirla(){ const sh = (t, k) => { const s = gl.createShader(t); gl.shaderSource(s, k); gl.compileShader(s); if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s) || "gölgelendirici"); return s; };
    pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if(!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error("gölgelendirici bağlanamadı"); gl.useProgram(pr);
    U = {}; for(const a of ["e1","e2","e3","yer","gunes","engel","renk","oran","yari","pix","gezegen","rGunes","yildiz","ce","se","kara","dokuVar","kesit","doku"]) U[a] = gl.getUniformLocation(pr, a);
    tampon = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, tampon); for(const [ad, n, o] of [["a", 2, 0], ["p", 4, 8]]){ const y = gl.getAttribLocation(pr, ad); gl.enableVertexAttribArray(y); gl.vertexAttribPointer(y, n, gl.FLOAT, false, 24, o); }
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); doku = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, doku); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); dokuVar = 0; dokuAl(); }
  // kıta: atlasın "Görünüm" katmanının doğal renkleri; çözme ve küçültme ana iş parçacığının dışında
  async function dokuAl(){ try{ const [J, b] = await Promise.all([fetch("data/gorunum.json").then(r => r.json()), fetch("data/gorunum.png").then(r => r.blob())]); kesit = J.kesit;
      const n = Math.min(2048, gl.getParameter(gl.MAX_TEXTURE_SIZE)), im = await createImageBitmap(b, {resizeWidth: n, resizeHeight: n, resizeQuality: "medium", premultiplyAlpha: "premultiply"});
      gl.bindTexture(gl.TEXTURE_2D, doku); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); im.close(); gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      const x = gl.getExtension("EXT_texture_filter_anisotropic"); if(x) gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, 4); dokuVar = 1; haber(); }catch(e){ console.error("kıta dokusu", e); } }
  hazirla(); let kayip = false; cv.addEventListener("webglcontextlost", e => { e.preventDefault(); kayip = true; }); cv.addEventListener("webglcontextrestored", () => { kayip = false; hazirla(); haber(); });

  /* kamera: odak (-1 gezegen, 0..2 ay), yön, uzaklık (km) */
  const K = {az: 0, el: 24, D: TAM, odak: -1, gecis: null}, yer = (i, t) => i < 0 ? [0, 0, 0] : H.yer(i, t), cap = i => i < 0 ? H.R : H.cap[i];
  const sinirla = () => { K.el = kes(-86, 86, K.el); K.D = kes(cap(K.odak)*(K.odak < 0 ? 1.5 : 4), 3e6, K.D); };
  function git(o, sure = 900){ const p = K.gecis ? K.gecis.T : null; K.gecis = {b: performance.now(), sure: ortak.sakin() ? 1 : sure, az: K.az, el: K.el, D: K.D, eski: K.odak, T: p, az1: o.az ?? K.az, el1: o.el ?? K.el, D1: o.D ?? K.D}; K.gecis.daz = ((K.gecis.az1-K.az+540)%360)-180; K.odak = o.odak ?? K.odak; }
  function adim(z){ const g = K.gecis; if(!g) return false; const w = kes(0, 1, (z-g.b)/g.sure), e = w*w*(3-2*w); g.e = e; K.az = g.az+g.daz*e; K.el = g.el+(g.el1-g.el)*e; K.D = Math.exp(Math.log(g.D)+(Math.log(g.D1)-Math.log(g.D))*e); if(w >= 1) K.gecis = null; return true; }
  const yonAci = v => ({az: Math.atan2(v[1], v[0])/RAD, el: Math.asin(v[2]/Math.hypot(...v))/RAD});

  let anlik = [];
  function ciz(C, d){ const {t, n, W, HH, cx, cy, dpr, secili, hizli} = d; anlik = [];
    const M = [0,1,2].map(i => H.yer(i, t)), S = H.yer(3, t), a = K.az*RAD, l = K.el*RAD, ca = Math.cos(a), sa = Math.sin(a), cl = Math.cos(l), sl = Math.sin(l);
    let T = yer(K.odak, t); if(K.gecis){ const g = K.gecis, o = yer(g.eski, t), e = g.e || 0; T = T.map((q, k) => o[k]+(q-o[k])*e); }
    const geri = [cl*ca, cl*sa, sl], sag = [-sa, ca, 0], ust = [-sl*ca, -sl*sa, cl], kam = T.map((q, k) => q+K.D*geri[k]), f = 1.35*Math.min(W, HH*.62);
    const iz = p => { const v = cik(p, kam), z = -ic(v, geri); return z < 1 ? null : {x: cx+f*ic(v, sag)/z, y: cy-f*ic(v, ust)/z, z}; };
    C.setTransform(dpr, 0, 0, dpr, 0, 0); C.clearRect(0, 0, W, HH);
    const g0 = iz([0,0,0]), gr = g0 ? f*H.R/Math.sqrt(Math.max(1, g0.z*g0.z-H.R*H.R)) : 0, ortulu = p => g0 && p.z > g0.z && Math.hypot(p.x-g0.x, p.y-g0.y) < gr;
    // çizgi ve yıldız tuvali kürelerin üstünde: arkada kalan burada elenir
    const disk = [g0 && [g0.x, g0.y, gr], ...M.map((q, k) => { const p = iz(q); return p && [p.x, p.y, f*H.cap[k]/p.z]; })].filter(Boolean);
    // yıldızlar (süs): gök küresine sabit
    const ce = Math.cos(H.eps), se = Math.sin(H.eps); C.fillStyle = "#fff"; for(const q of ortak.YILDIZ){ const v = [q[0], q[1]*ce+q[2]*se, -q[1]*se+q[2]*ce], z = -ic(v, geri); if(z < .2) continue; const x = cx+f*ic(v, sag)/z, y = cy-f*ic(v, ust)/z; if(x < 0 || x > W || y < 0 || y > HH || disk.some(o => Math.hypot(x-o[0], y-o[1]) < o[2])) continue; C.globalAlpha = q[3]*.7; C.fillRect(x-.6, y-.6, 1.3, 1.3); } C.globalAlpha = 1;
    // Güneş: görüş alanındaysa gerçek boyuyla, değilse kenarda yön oku
    const sp = iz(S); if(sp && sp.x > -40 && sp.x < W+40 && sp.y > -40 && sp.y < HH+40 && !ortulu(sp)){ const r = Math.max(1.5, f*H.cap[3]/sp.z), q = C.createRadialGradient(sp.x, sp.y, r*.6, sp.x, sp.y, r+46); q.addColorStop(0, "rgba(255,244,222,.95)"); q.addColorStop(.18, "rgba(255,224,170,.3)"); q.addColorStop(1, "rgba(255,210,150,0)"); C.fillStyle = q; C.beginPath(); C.arc(sp.x, sp.y, r+46, 0, 7); C.fill(); C.fillStyle = "#fff6e2"; C.beginPath(); C.arc(sp.x, sp.y, r, 0, 7); C.fill(); }
    // yörüngeler: her ayın son turu, geriye doğru sönerek
    for(const i of [2,1,0]){ const Tn = H.J.aylar[i].yildiz_donemi_gun, N = 120, ad = Tn/N, bas = Math.floor(t/ad); let on = iz(M[i]); if(on && f*H.cap[i]/on.z > 14) continue; C.lineWidth = i === secili ? 1.8 : 1.1; if(on && ortulu(on)) on = null;
      for(let b=0;b<6;b++){ C.strokeStyle = `rgba(255,255,255,${((i === secili ? .85 : .42)*(1-b/6.6)).toFixed(3)})`; C.beginPath(); if(on) C.moveTo(on.x, on.y); for(let k=b*20;k<(b+1)*20;k++){ const z = (bas-k)*ad; let p = iz(H.yer(i, z < 0 ? z+Tn : z)); if(p && ortulu(p)) p = null; if(p) on ? C.lineTo(p.x, p.y) : C.moveTo(p.x, p.y); on = p; } C.stroke(); } }

    /* küreler */
    gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); let buyutme = 1; const E = [], B = [-1,0,1,2].map(i => { const P = i < 0 ? [0,0,0] : M[i], p = iz(P); return p && {i, P, p}; }).filter(Boolean).sort((q, w) => w.p.z-q.p.z), km = v => v.map(q => q/1000);
    gl.uniform3fv(U.gunes, km(S)); gl.uniform1f(U.rGunes, H.cap[3]/1000); gl.uniform1f(U.yildiz, H.yildiz(t, 0)%(2*Math.PI)); gl.uniform1f(U.ce, ce); gl.uniform1f(U.se, se); gl.uniform1f(U.dokuVar, dokuVar); gl.uniform1f(U.kara, hizli ? .3 : 1); gl.uniform4fv(U.kesit, kesit);
    for(const {i, P, p} of B){ const R = cap(i), v = cik(kam, P), u = Math.hypot(...v), e3 = v.map(q => q/u); let e1 = [e3[1]*ust[2]-e3[2]*ust[1], e3[2]*ust[0]-e3[0]*ust[2], e3[0]*ust[1]-e3[1]*ust[0]]; const L = Math.hypot(...e1); e1 = e1.map(q => -q/L); const e2 = [e3[1]*e1[2]-e3[2]*e1[1], e3[2]*e1[0]-e3[0]*e1[2], e3[0]*e1[1]-e3[1]*e1[0]];
      const px = f*R/p.z, enk = ENKUCUK[i < 0 ? 3 : i], kat = Math.max(1, enk/px); if(kat > buyutme) buyutme = kat; const oran = Math.min(.95, R/u), yk = u*oran/Math.sqrt(1-oran*oran)*kat, r = yk*f/p.z, gizli = i >= 0 && ortulu(p) && r < gr;
      anlik.push({i, x: p.x, y: p.y, r, gizli}); if(!gizli) E.push({i, x: p.x, y: p.y, r});
      if(p.x < -r-20 || p.x > W+r+20 || p.y < -r-20 || p.y > HH+r+20 || kayip) continue;
      const V = []; for(const [x, y] of [[-1.12,-1.12],[1.12,-1.12],[-1.12,1.12],[1.12,1.12]]){ const q = cik(P.map((w, k) => w+yk*(x*e1[k]+y*e2[k])), kam), z = Math.max(1, -ic(q, geri))/p.z, X = cx/W*2-1+f*ic(q, sag)/p.z/z*2/W, Y = 1-cy/HH*2+f*ic(q, ust)/p.z/z*2/HH; V.push(x, y, X*z, Y*z, 0, z); }
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(V), gl.STREAM_DRAW); gl.uniform3fv(U.e1, e1); gl.uniform3fv(U.e2, e2); gl.uniform3fv(U.e3, e3); gl.uniform3fv(U.yer, km(P)); gl.uniform1f(U.oran, oran); gl.uniform1f(U.yari, R/1000); gl.uniform1f(U.pix, r*cv.width/W); gl.uniform1f(U.gezegen, i < 0 ? 1 : 0);
      const o = []; for(let k=0;k<3;k++){ if(i < 0) o.push(...km(M[k]), H.cap[k]/1000); else o.push(0, 0, 0, H.R/1000); } gl.uniform4fv(U.engel, o); if(i >= 0) gl.uniform3fv(U.renk, RENK[i]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }

    /* yazılar */
    const ad = []; for(const o of E){ if(o.i === secili && o.r < 40){ C.strokeStyle = "rgba(255,255,255,.75)"; C.lineWidth = 1.3; C.beginPath(); C.arc(o.x, o.y, o.r+7, 0, 7); C.stroke(); } if(o.r < 120) ad.push({x: o.x, y: o.y+o.r+(o.i === secili ? 22 : 16), ad: o.i < 0 ? "Dünyam" : ortak.KISA[o.i]}); }
    if(g0 && gr > 40){ const th = H.yildiz(t, n.lon), c = Math.cos(n.lat*RAD), X = c*Math.cos(th), y = c*Math.sin(th), z = Math.sin(n.lat*RAD), v = [X, y*ce+z*se, -y*se+z*ce], P = v.map(q => q*H.R), p = iz(P); if(p && ic(cik(kam, P), v) > 0){ C.beginPath(); C.arc(p.x, p.y, 4.5, 0, 7); C.fillStyle = "#fff"; C.fill(); C.lineWidth = 2; C.strokeStyle = "rgba(4,7,10,.8)"; C.stroke(); ad.push({x: p.x, y: p.y-11, ad: "Baktığın yer"}); } }
    ortak.adlar(C, ad);
    { const gu = ic(S, sag), gy = -ic(S, ust), L = Math.hypot(gu, gy) || 1, R = Math.min(W/2-26, 170), x = cx+gu/L*R, y = cy+gy/L*Math.min(R, HH*.22), gorunur = sp && sp.x > 0 && sp.x < W && sp.y > 60 && sp.y < HH*.7; if(!gorunur && L > .12*Math.hypot(...S)){ const q = Math.atan2(gy, gu); C.save(); C.translate(x, y); C.rotate(q); C.fillStyle = "#ffdf9e"; C.beginPath(); C.moveTo(9, 0); C.lineTo(-1, -5); C.lineTo(-1, 5); C.fill(); C.restore(); ortak.adlar(C, [{x: kes(34, W-34, x-gu/L*22), y: y+(gy > 0 ? -12 : 20), ad: "Güneş"}]); } }
    C.font = "400 11.5px system-ui,sans-serif"; C.textAlign = "center"; C.fillStyle = "rgba(255,255,255,.6)"; const not = gr > 60 ? "Atlasın dışındaki yüz düz deniz çizilir; bulut yok" : buyutme > 1.05 ? "Uzaklıklar gerçek ölçekte, küreler büyütülmüş" : K.odak >= 0 ? "Ayların yüzey haritası yok; küre düz çizilir" : ""; if(not && !d.dar) C.fillText(not, cx, d.notY); }

  return {K, ciz, adim, git, anlik: () => anlik, tam: () => K.odak < 0 && K.D > 6e5,
    hepsi: () => git({odak: -1, D: TAM, el: Math.abs(K.el) < 12 ? 24 : K.el}),
    odakla: (i, y) => git({odak: i, D: cap(i)*(i < 0 ? 4.6 : 9), ...(y ? {az: (H.yildiz(y.t, y.n.lon)/RAD)%360, el: kes(-60, 60, y.n.lat*.6)} : {})}),
    // Güneş tarafından bakış: ay tutulmasında kızaran ay görünür
    gunesten: (i, t) => { const S = H.yer(3, t), p = yer(i, t), y = yonAci(cik(S, p)); git({odak: i, az: y.az+(i < 0 ? 16 : 24), el: y.el+10, D: cap(i)*(i < 0 ? 4.6 : 9)}); },
    basla: t => { const y = yonAci(H.yer(3, t)); Object.assign(K, {az: y.az+62, el: 26, D: TAM*1.7, odak: -1, gecis: null}); git({D: TAM}, 1000); },
    cevir: (dx, dy) => { const h = kes(.02, .3, (K.D-cap(K.odak))/cap(K.odak)*.07); K.gecis = null; K.az -= dx*h; K.el += dy*h; sinirla(); }, yakin: k => { K.gecis = null; const r = cap(K.odak); K.D = r+(K.D-r)*k; sinirla(); } }; }
window.Uzay = {kur};
})();
