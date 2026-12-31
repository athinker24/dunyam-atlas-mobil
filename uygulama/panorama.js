/* Gök kipinin hazır manzarası: Blender'da çizilmiş 360 derecelik arazi görüntüsü (uretim/arazi). Göğü saydamdır, arkasında gök.js'in canlı
   göğü ve üç ay görünür. arazi.js ile aynı arayüz, aynı izdüşüm (stereografik). Işık ve gölge görüntüde sabittir: Güneş alçalınca görüntü
   yalnız kararır ve ısınır, gölgeler dönmez. */
"use strict";
(function(){
const VS = `#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0.,1.);}`;
const FS = `#version 300 es
precision highp float;uniform sampler2D im;uniform vec3 c0,r0,u0,renk;uniform vec4 ekr;/* F,cx,cy,dpr */uniform vec2 boy,aci;out vec4 cik;
void main(){vec2 p=vec2(gl_FragCoord.x/ekr.w,boy.y-gl_FragCoord.y/ekr.w);float X=(p.x-ekr.y)/ekr.x*.5,Y=(ekr.z-p.y)/ekr.x*.5,q=X*X+Y*Y;
vec3 d=((1.-q)*c0+2.*X*r0+2.*Y*u0)/(1.+q);float al=degrees(asin(clamp(d.z,-1.,1.))),u=atan(d.x,d.y)/6.2831853+.5,v=(aci.x-al)/(aci.x-aci.y);
if(v<=0.){cik=vec4(0.);return;}
float w=fract(u+.5)-.5;vec2 gx=vec2(abs(dFdx(u))<abs(dFdx(w))?dFdx(u):dFdx(w),dFdx(v)),gy=vec2(abs(dFdy(u))<abs(dFdy(w))?dFdy(u):dFdy(w),dFdy(v));
vec4 t=textureGrad(im,vec2(u,min(v,.999)),gx,gy);cik=vec4(t.rgb*renk,t.a);}`;
const sik = (a, b, x) => Math.max(a, Math.min(b, x)), yum = (a, b, x) => { const w = sik(0, 1, (x-a)/(b-a)); return w*w*(3-2*w); }, kar = (a, b, w) => a.map((p, i) => p+(b[i]-p)*w);
function kur(cv, haber){
  const gl = cv.getContext("webgl2", {alpha: true, premultipliedAlpha: true, antialias: false}); if(!gl) throw Error("WebGL2 yok");
  let P = null, U = {}, doku = null, yer = null, resim = null, sur = 0;
  function hazirla(){
    P = gl.createProgram(); for(const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]){ const g = gl.createShader(t); gl.shaderSource(g, s); gl.compileShader(g); if(!gl.getShaderParameter(g, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(g)); gl.attachShader(P, g); }
    gl.bindAttribLocation(P, 0, "a"); gl.linkProgram(P); if(!gl.getProgramParameter(P, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(P));
    U = {}; for(const a of ["im", "c0", "r0", "u0", "renk", "ekr", "boy", "aci"]) U[a] = gl.getUniformLocation(P, a);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); doku = null; }
  function yukle(){ if(doku) gl.deleteTexture(doku); doku = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, doku); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    let r = resim; const en = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), 8192); if(r.width > en){ const c = document.createElement("canvas"); c.width = en; c.height = Math.round(r.height*en/r.width); c.getContext("2d").drawImage(r, 0, 0, c.width, c.height); r = c; }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, r); gl.generateMipmap(gl.TEXTURE_2D);
    for(const [k, v] of [[gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); }
  hazirla();
  cv.addEventListener("webglcontextlost", e => { e.preventDefault(); P = null; }); cv.addEventListener("webglcontextrestored", () => { hazirla(); if(resim) yukle(); sur++; haber(); });
  async function kurYer(y){ if(yer && yer.kod === y.kod){ haber(); return; } yer = null; const r = new Image(); r.src = `data/panorama/${y.kod}.webp`; await r.decode(); resim = r; yukle(); yer = y; sur++; haber(); }
  // Güneş ufukta sıcak ve sönük, batınca lacivert; ayın payı geceyi biraz açar
  function isik(s){ const gun = kar([.62,.46,.34], [1,1,1], yum(0, 24, s.GA)), gece = [.035,.045,.075].map(q => q*(1+2.2*(s.ayPay || 0))); return kar(gece, gun, yum(-9, 5, s.GA)).map(q => q*(1-.86*s.pay)); }
  function ciz(s){ if(!yer || !P || !doku) return false; gl.viewport(0, 0, cv.width, cv.height); gl.useProgram(P); gl.uniform1i(U.im, 0);
    gl.uniform3fv(U.c0, s.c0); gl.uniform3fv(U.r0, s.r0); gl.uniform3fv(U.u0, s.u0); gl.uniform3fv(U.renk, isik(s)); gl.uniform4f(U.ekr, s.F, s.cx, s.cy, cv.width/s.W); gl.uniform2f(U.boy, s.W, s.HH); gl.uniform2f(U.aci, yer.aci[0], yer.aci[1]);
    gl.drawArrays(gl.TRIANGLES, 0, 3); return true; }
  return {kurYer, ciz, karAl(){}, yuksel(){}, mesgul: () => false, surum: () => sur, hazir: () => !!yer, rakim: () => yer ? yer.rakim : null, suDenetim: () => null, bilgi: () => yer && {panorama: yer.kod},
    ufuk: a => { if(!yer) return 0; const x = ((a%360)+360)%360/5, i = Math.floor(x), w = x-i; return yer.ufuk[i%72]*(1-w)+yer.ufuk[(i+1)%72]*w; }}; }
window.Panorama = {kur};
})();
