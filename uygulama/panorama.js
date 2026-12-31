/* Gök kipinin hazır manzarası: Blender'da çizilmiş 360 derecelik arazi görüntüsü (uretim/arazi). Göğü saydamdır, arkasında gök.js'in canlı
   göğü ve üç ay görünür. arazi.js ile aynı arayüz, aynı izdüşüm (stereografik). Işık ve gölge görüntüde sabittir: Güneş alçalınca görüntü
   yalnız kararır ve ısınır, gölgeler dönmez. */
"use strict";
(function(){
const VS = `#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0.,1.);}`;
const FS = `#version 300 es
precision highp float;uniform sampler2D im;uniform vec3 c0,r0,u0,renk;uniform vec4 ekr;/* F,cx,cy,dpr */uniform vec2 boy,aci;uniform sampler2D par;uniform vec4 pk;/* parça no (-1: yok), sayısı, eni, payı */uniform vec2 pa;out vec4 cik;
void main(){vec2 p=vec2(gl_FragCoord.x/ekr.w,boy.y-gl_FragCoord.y/ekr.w);float X=(p.x-ekr.y)/ekr.x*.5,Y=(ekr.z-p.y)/ekr.x*.5,q=X*X+Y*Y;
vec3 d=((1.-q)*c0+2.*X*r0+2.*Y*u0)/(1.+q);float al=degrees(asin(clamp(d.z,-1.,1.))),u=atan(d.x,d.y)/6.2831853+.5,v=(aci.x-al)/(aci.x-aci.y);
float w=fract(u+.5)-.5;vec2 gx=vec2(abs(dFdx(u))<abs(dFdx(w))?dFdx(u):dFdx(w),dFdx(v)),gy=vec2(abs(dFdy(u))<abs(dFdy(w))?dFdy(u):dFdy(w),dFdy(v));
// türevler yukarıda, erken çıkıştan ÖNCE alınır: sonra alınınca üst kenarda tanımsız kalıp gökte kahverengi çizgiler çıkarıyordu
// (1 Ocak, sahibin telefonu). Üstteki 0,2 derece zaten boştur (panorama.py), hiç çizilmez
float pu=u*pk.y-pk.x,pv=(pa.x-al)/(pa.x-pa.y);bool parca=pk.x>=0.;if(al>aci.x-.2||parca&&(pu<0.||pu>=1.||pv<=0.||pv>=1.)){if(parca)discard;cik=vec4(0.);return;}
vec4 t=textureGrad(im,vec2(u,min(v,.999)),gx,gy);
if(parca){float o=pk.z/(pk.z+2.*pk.w),k=(aci.x-aci.y)/(pa.x-pa.y);vec4 i=textureGrad(par,vec2((pu*pk.z+pk.w)/(pk.z+2.*pk.w),pv),vec2(gx.x*pk.y*o,gx.y*k),vec2(gy.x*pk.y*o,gy.y*k));t=mix(t,i,smoothstep(1.,.93,pv));}
cik=vec4(t.rgb*renk,t.a);}`;
const sik = (a, b, x) => Math.max(a, Math.min(b, x)), yum = (a, b, x) => { const w = sik(0, 1, (x-a)/(b-a)); return w*w*(3-2*w); }, kar = (a, b, w) => a.map((p, i) => p+(b[i]-p)*w);
function kur(cv, haber){
  const gl = cv.getContext("webgl2", {alpha: true, premultipliedAlpha: true, antialias: false}); if(!gl) throw Error("WebGL2 yok");
  let P = null, U = {}, doku = null, yer = null, resim = null, sur = 0;
  // ince ufuk şeridi: yalnız bakılan yönün parçaları iner, ekran kartında en çok TUT parça durur
  const TUT = 5, PAR = new Map(); let sira = 0;
  function parcaAt(k){ const q = PAR.get(k); if(q && q.d) gl.deleteTexture(q.d); PAR.delete(k); }
  function parcaBirak(){ for(const k of [...PAR.keys()]) parcaAt(k); }
  function parcaIste(i){ const q = {d: null, z: ++sira, hata: 0}, y = yer; PAR.set(i, q);
    fetch(`data/panorama/${y.kod}_${i}.webp`).then(r => { if(!r.ok) throw Error("parça "+r.status); return r.blob(); }).then(b => createImageBitmap(b, {premultiplyAlpha: "premultiply"})).then(b => {
      if(PAR.get(i) !== q || !P){ b.close(); return; } q.d = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, q.d); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); gl.generateMipmap(gl.TEXTURE_2D);
      for(const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      const dolu = [...PAR].filter(e => e[1].d).sort((a, b) => a[1].z-b[1].z); while(dolu.length > TUT) parcaAt(dolu.shift()[0]); sur++; haber(); }).catch(() => { if(PAR.get(i) === q){ q.hata = performance.now(); setTimeout(() => { sur++; haber(); }, 6000); } }); }
  // ekrandaki yatay açı aralığına düşen parçalar
  function gorunenParca(s){ const n = yer.serit.n, r = new Set(); for(let j=0;j<=6;j++) for(const y of [.2, .45, .7]){ const X = (s.W*j/6-s.cx)/s.F/2, Y = (s.cy-s.HH*y)/s.F/2, q = X*X+Y*Y, d = [0,1,2].map(k => ((1-q)*s.c0[k]+2*X*s.r0[k]+2*Y*s.u0[k])/(1+q)), al = Math.asin(sik(-1, 1, d[2]))*180/Math.PI;
      if(al < yer.serit.aci[1]-8 || al > yer.serit.aci[0]+25) continue; r.add(Math.floor(((Math.atan2(d[0], d[1])/2/Math.PI+.5)%1)*n)%n); } return [...r]; }
  function hazirla(){
    P = gl.createProgram(); for(const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]){ const g = gl.createShader(t); gl.shaderSource(g, s); gl.compileShader(g); if(!gl.getShaderParameter(g, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(g)); gl.attachShader(P, g); }
    gl.bindAttribLocation(P, 0, "a"); gl.linkProgram(P); if(!gl.getProgramParameter(P, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(P));
    U = {}; for(const a of ["im", "c0", "r0", "u0", "renk", "ekr", "boy", "aci", "par", "pk", "pa"]) U[a] = gl.getUniformLocation(P, a);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); doku = null; PAR.clear(); }
  function yukle(){ if(doku) gl.deleteTexture(doku); doku = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, doku); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    let r = resim; const en = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), 8192); if(r.width > en){ const c = document.createElement("canvas"); c.width = en; c.height = Math.round(r.height*en/r.width); c.getContext("2d").drawImage(r, 0, 0, c.width, c.height); r = c; }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, r); gl.generateMipmap(gl.TEXTURE_2D);
    for(const [k, v] of [[gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
  hazirla();
  cv.addEventListener("webglcontextlost", e => { e.preventDefault(); P = null; }); cv.addEventListener("webglcontextrestored", () => { hazirla(); if(resim) yukle(); sur++; haber(); });
  async function kurYer(y){ if(yer && yer.kod === y.kod){ haber(); return; } yer = null; parcaBirak(); const r = new Image(); r.src = `data/panorama/${y.kod}.webp`; await r.decode(); resim = r; yukle(); yer = y; sur++; haber(); }
  // Güneş ufukta sıcak ve sönük, batınca lacivert; ayın payı geceyi biraz açar
  function isik(s){ const gun = kar([.62,.46,.34], [1,1,1], yum(0, 24, s.GA)), gece = [.035,.045,.075].map(q => q*(1+2.2*(s.ayPay || 0))); return kar(gece, gun, yum(-9, 5, s.GA)).map(q => q*(1-.86*s.pay)); }
  function ciz(s){ if(!yer || !P || !doku) return false; gl.viewport(0, 0, cv.width, cv.height); gl.useProgram(P); gl.uniform1i(U.im, 0); gl.uniform1i(U.par, 1); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, doku); gl.uniform4f(U.pk, -1, 1, 1, 0); gl.uniform2f(U.pa, 1, 0);
    gl.uniform3fv(U.c0, s.c0); gl.uniform3fv(U.r0, s.r0); gl.uniform3fv(U.u0, s.u0); gl.uniform3fv(U.renk, isik(s)); gl.uniform4f(U.ekr, s.F, s.cx, s.cy, cv.width/s.W); gl.uniform2f(U.boy, s.W, s.HH); gl.uniform2f(U.aci, yer.aci[0], yer.aci[1]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    // büyük görüntünün pikseli ekrandakinden iriyse ince şerit üstüne çizilir
    if(yer.serit && s.F*Math.PI/180*cv.width/s.W > resim.width/360*.8){ const S = yer.serit; gl.uniform2f(U.pa, S.aci[0], S.aci[1]);
      for(const i of gorunenParca(s)){ let q = PAR.get(i); if(q && q.hata && performance.now()-q.hata > 5000){ PAR.delete(i); q = null; } if(!q){ parcaIste(i); continue; } if(!q.d) continue; q.z = ++sira;
        gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, q.d); gl.uniform4f(U.pk, i, S.n, S.en, S.pay); gl.drawArrays(gl.TRIANGLES, 0, 3); } gl.activeTexture(gl.TEXTURE0); }
    return true; }
  return {kurYer, ciz, karAl(){}, yuksel(){}, mesgul: () => false, surum: () => sur, hazir: () => !!yer, rakim: () => yer ? yer.rakim : null, suDenetim: () => null, bilgi: () => yer && {panorama: yer.kod, parca: [...PAR].filter(e => e[1].d).map(e => e[0])},
    ufuk: a => { if(!yer) return 0; const x = ((a%360)+360)%360/5, i = Math.floor(x), w = x-i; return yer.ufuk[i%72]*(1-w)+yer.ufuk[(i+1)%72]*w; }}; }
window.Panorama = {kur};
})();
