/* Gök kipinin zemini: bakılan yerin 3B arazisi. gok.js ilk açılışta arkadan yükler (önce arazi_doku.js: resimler).
   Atlastan gelen: yükseklik (~2,5 km), Görünüm katmanının ayrıntılı türü (~3,7 km; her türün sahnesi arazi_tur.js'te), örtü, bitki yapısı,
   yer şekli, yüzey çökeli, nehirler ve göller, ayın karı. Ufuk çizgisi gezegenin eğriliğiyle hesaplanır, düşey abartma yok. Pikselin altındaki her şey rastgele üretilir: tepecik,
   kumul sırtı, su birikintisi, tek tek bitki ve taş; türü, boyu, sıklığı o yerin örtüsüne bağlıdır. VARSAYIM: bakılan nokta küçük bir
   tümseğin üstüdür (en çok ~50 m, suda ve vadi kenarında yok; kartta yazan rakıma katılmaz), renkler ve bulutlar temsilîdir, ılıman ormanın bir bölümü 32 derecenin ötesinde kışın yaprak döker.
   Bitkiler hep bakana dönük resimlerdir, uzaktan yakına çizilir. İzdüşüm gökyüzüyle aynı (stereografik): ay dağın ardına doğru yerde girer. */
"use strict";
(function(){
const RAD = Math.PI/180, NA = 600, NR = 170, DIL = 20, R0 = .8, UZAK = 2.1e5, GOZ = 3.2, D_ = window.AraziDoku, NO = D_.NO, TURLER = window.AraziTur;
const ORTAK = `uniform vec3 c0,r0,u0;uniform vec4 ekr;/* F,cx,cy,- */uniform vec2 boy;uniform float goz;out float vz;
vec4 izdus(vec3 p){float L=length(p);vec3 d=p/L;float z=dot(d,c0),k=2.*ekr.x/max(1.+z,.02);vz=z;return vec4((ekr.y+k*dot(d,r0))/boy.x*2.-1.,1.-(ekr.z-k*dot(d,u0))/boy.y*2.,log2(L+1.)/9.-1.,1.);}`;
const ISIK = `uniform vec3 isikYon,isikRenk,ortam,ufuk,tepe;uniform float sis;in float vz;out vec4 cik;
vec3 hava(vec3 v){float m=max(dot(v,isikYon),0.);return ufuk+isikRenk*(.10*m*m+.22*pow(m,12.));}
vec3 pus(vec3 c,float d,vec3 v){float a=1.-exp(-d/sis);return mix(c*vec3(1.-a*.25,1.-a*.12,1.),hava(v),a);}
vec3 ton(vec3 c){c=max(c,0.);c=c*(1.+c*.10)/(1.+c*.42);float l=dot(c,vec3(.3,.55,.15));return sqrt(max(mix(vec3(l),c,.98),0.));}`;
const VS = `#version 300 es
precision highp float;in vec3 p;in vec4 n;in vec4 r;in float kar;in vec4 t;in vec4 o;in vec4 w;out vec3 P;out vec3 N;out vec4 K,T,O,W;out float S,kaya;${ORTAK}
void main(){P=p-vec3(0,0,goz);N=n.xyz;kaya=n.w;K=vec4(r.rgb*r.rgb,r.a);T=vec4(t.rgb*t.rgb,t.a);O=o;W=vec4(w.rgb*w.rgb,w.a);S=kar;gl_Position=izdus(P);}`;
const FS = `#version 300 es
precision highp float;in vec3 P;in vec3 N;in vec4 K,T,O,W;in float S,kaya;${ISIK}
uniform sampler2D gur;uniform float zaman,kis,goz2;uniform vec2 kose;
void main(){if(vz<-.9)discard;float d=length(P);vec3 n=normalize(N),v=-P/d,c;vec2 q=P.xy+kose;
 if(K.a>.5){float z=zaman*.02;vec2 e=(texture(gur,q/7.+z).gb-.5)*.55*exp(-d/160.)+(texture(gur,q.yx/41.-z).gb-.5)*.50*exp(-d/1500.)+(texture(gur,q/330.+z*.2).gb-.5)*.30*exp(-d/9000.);
  n=normalize(vec3(e*mix(1.,.30,O.a),1.));float fr=.02+.98*pow(1.-max(dot(n,v),0.),5.);vec3 y=reflect(-v,n),g=mix(ufuk,tepe,1.-exp(-max(y.z,0.)*3.4));vec3 su=mix(vec3(.010,.050,.070),vec3(.045,.040,.020),O.a)*(ortam*1.5+isikRenk*max(isikYon.z,0.)*.8);
  float s=max(dot(y,isikYon),0.);c=mix(su,g,clamp(fr,0.,.95))+isikRenk*(pow(s,700.)*14.+pow(s,60.)*.35);float kp=smoothstep(.62,.50,K.a)*(1.-O.a)*smoothstep(.35,.7,texture(gur,q/19.+z).r)*smoothstep(.30,.62,texture(gur,q.yx/143.-z*.3).r)*exp(-d/900.);c=mix(c,vec3(.8)*(ortam+isikRenk*max(isikYon.z,0.)),kp);c=pus(c,d,-v);
 }else{vec4 a=texture(gur,q/2.7),b=texture(gur,vec2(.8*q.x-.6*q.y,.6*q.x+.8*q.y)/19.),e=texture(gur,q/173.),f=texture(gur,vec2(.6*q.x+.8*q.y,-.8*q.x+.6*q.y)/2300.);
  float wa=exp(-d/55.),wb=exp(-d/420.),we=exp(-d/6000.),kum=O.r,buz=O.g,tas=O.b;
  vec2 eg=(a.gb-.5)*.75*wa*(1.-kum*.8)*(1.-buz*.6)+(b.gb-.5)*.55*wb*(1.-kum*.7)+(e.gb-.5)*.55*we*(1.-kum*.6)+(f.gb-.5)*(.25+1.3*kaya)*smoothstep(300.,4000.,d);
  c=K.rgb;float x=(a.r-.5)*.55*wa+(b.r-.5)*.55*wb+(e.r-.5)*.42*we+(f.r-.5)*.35;
  float lk=smoothstep(.40,.72,b.r*.35*wb+e.r*.45+f.r*.35+.05);vec3 kuru=c*vec3(1.42,1.06,.66)+vec3(.018,.006,0.);c=mix(c,kuru,lk*(.14+.48*smoothstep(-.02,.05,c.g-c.r))*(1.-kum)*(1.-buz));
  vec3 top_=mix(c*.55,vec3(.105,.066,.038),.6);c=mix(c,top_,smoothstep(.60,.80,b.a*.35+e.r*.35+a.r*.35)*.55*(1.-kum)*(1.-buz)*(1.-.5*T.a));
  float ck=smoothstep(.10,.26,a.a);c=mix(c,mix(vec3(.20,.17,.145)*(.7+.9*a.r),c,.35),tas*wa*ck*.9);c*=1.-tas*wa*(1.-ck)*.55;
  c*=1.+x*(1.-kum*.85)*(1.-buz*.8);
  if(kum>.02){float ds=dot(q,vec2(.83,.55))+(b.r-.5)*2.6+(e.r-.5)*16.,rp=sin(ds*6.5);eg+=vec2(.83,.55)*rp*.20*kum*exp(-d/26.);c*=1.+.05*rp*kum*exp(-d/26.);}
  if(O.a>.02){float h1=texture(gur,q/52.+(b.gb-.5)*.02).a,h2=smoothstep(.16,.03,h1)*exp(-d/260.);c=mix(c*vec3(.90,.91,.93),vec3(.86,.83,.78),h2*O.a);eg*=1.-.6*O.a;eg+=(texture(gur,q/52.+.004).a-h1)*vec2(1.2)*O.a*exp(-d/120.);}
  if(buz>.02){float ds=dot(q,vec2(.45,.89))+(b.r-.5)*14.;eg+=vec2(.45,.89)*(smoothstep(.3,.8,a.r*.4+b.r*.6)-.5)*.5*buz*wb;c=mix(c,vec3(.36,.58,.74),buz*smoothstep(.56,.80,e.r*.6+f.r*.4)*.55);}
  float or=T.a*smoothstep(140.,1000.,d);if(or>.01){float y1=texture(gur,q/mix(38.,61.,smoothstep(500.,1500.,d))).a,y2=e.a;c=mix(c,T.rgb*(.22+1.25*mix(y1,y2,smoothstep(2500.,12000.,d))+.5*(f.r-.5)),or);eg=mix(eg,(texture(gur,q/88.).gb-.5)*1.7*exp(-d/14000.)+(f.gb-.5)*.5,or);}
  c=mix(c,dot(c,vec3(.4,.5,.1))*vec3(1.42,1.12,.68),kis*.62*(1.-kum)*(1.-buz));
  float kk=smoothstep(.30,.62,kaya+(e.r-.5)*.35+(f.r-.5)*.3);if(kk>.004){vec3 ky=W.rgb*(.62+.55*e.r+.40*f.r)*(.74+.52*texture(gur,vec2((q.x+q.y)/900.,P.z/75.)).r);
  if(W.a>.01){float zz=P.z+goz2+(e.r-.5)*7.,b1=texture(gur,vec2(.37,zz/310.)).r,b2=texture(gur,vec2(.71,zz/83.)).r;ky*=mix(vec3(1),mix(vec3(.62,.50,.48),vec3(1.42,1.40,1.34),smoothstep(.30,.70,b1*.55+b2*.45)),W.a);}
  c=mix(c,ky,kk*(1.-kum*.7));}
  n=normalize(vec3(n.xy-eg*(1.+.8*kk),n.z));
  float sn=smoothstep(.36,.60,S+x*.55+(n.z-.86)*.7);c=mix(c,vec3(.80,.86,.93),sn*(1.-.85*smoothstep(.55,.95,kk*(1.35-n.z))));
  float g=max(dot(n,isikYon),0.);vec3 am=ortam*(.52+.48*n.z)*mix(vec3(1),vec3(1.0,.95,.88),1.-n.z)+isikRenk*.055;
  c*=am+isikRenk*g;c=pus(c,d,-v);}
 cik=vec4(ton(c),1);}`;
/* resim: y = yer (3) + boy, b = en oranı, hücre, tohum, tür; k = renk çarpanı, eğim (2) */
const VBAS = `#version 300 es
precision highp float;in vec2 p;in vec4 y;in vec4 b;in vec3 k;in vec2 eg;uniform vec4 kutu[48];/* resmin dolu dikdörtgeni */uniform vec2 yaprak;/* güz, çıplak */uniform float karli;
vec2 hucre(float h,vec2 u){return h>31.5&&h<39.5?vec2(((h-32.)*512.+3.+u.x*506.)/2048.,(1024.+3.+(1.-u.y)*250.)/1536.):vec2((mod(h,8.)*256.+3.+u.x*250.)/2048.,(floor(h/8.)*256.+3.+(1.-u.y)*250.)/1536.);}
float hc(){return b.w>.5&&b.w<1.5&&fract(b.z*7.3)<yaprak.y?${NO.ciplak}.+step(.5,fract(b.z*31.7)):b.y;}`;
const VB = VBAS+`out vec2 uv,st;out vec3 K,R,V;out float d,tur,guz;${ORTAK}
void main(){vec3 P=y.xyz-vec3(0,0,goz),D=normalize(P);R=normalize(vec3(D.y,-D.x,0));vec3 U=normalize(vec3(0,0,1)-D*D.z*.85);float s=fract(b.z*3.7)<.5?-1.:1.,h=hc();vec4 q=kutu[int(h+.5)];vec2 a=mix(q.xy,q.zw,p),m=vec2(s>0.?a.x:1.-a.x,a.y);P+=R*(m.x-.5)*y.w*b.x+U*(m.y-.022)*y.w;
 uv=hucre(h,a);st=vec2(m.x*2.-1.,m.y);K=k*k;V=D;tur=b.w;guz=(b.w>.5&&b.w<1.5)?clamp(yaprak.x*1.5-fract(b.z*7.3)*.7,0.,1.)*(.6+.4*fract(b.z*17.)):0.;d=length(P);gl_Position=dot(normalize(y.xyz-vec3(0,0,goz)),c0)<-.35||(b.w>3.5&&fract(b.z*5.1)*.8<karli-.12)?vec4(2,2,2,1):izdus(P);}`;
const FB = `#version 300 es
precision highp float;in vec2 uv,st;in vec3 K,R,V;in float d,tur,guz;uniform sampler2D res;uniform float karli,gor,kis;${ISIK}
void main(){if(vz<-.9)discard;vec4 t=texture(res,uv);float a=t.a;if(a<.02)discard;vec3 c=t.rgb/a;float l=dot(c,vec3(.33));c*=c;
 if(tur>2.5&&tur<3.5){float w=st.y;vec3 z=isikRenk*(.10+.70*l*l)+tepe*.55+ufuk*.50;z*=.18+.92*l*l;float dg=max(dot(V,isikYon),0.);z+=isikRenk*pow(dg,6.)*.6*(1.-a);z=mix(z,hava(V),K.r);a*=K.g*gor;cik=vec4(ton(z)*a,a);return;}
 c*=K;if(guz>0.&&l>.12)c=mix(c,vec3(dot(c,vec3(.45,.5,.05)))*mix(vec3(2.2,1.10,.22),vec3(2.3,.62,.20),fract(K.r*91.)),guz);
 c=mix(c,dot(c,vec3(.4,.5,.1))*vec3(1.42,1.12,.68),kis*.62*step(3.5,tur));float ot=step(3.5,tur)*step(tur,4.5),ts=step(1.5,tur)*step(tur,2.5);vec3 n=normalize(R*st.x*mix(.95,.35,ot)-V*.55+vec3(0,0,mix(st.y*1.1-.25,.75,ot)));
 float g=dot(n,isikYon),gi=mix(max(g*.78+.22,0.),max(g,0.)*1.1,ts)*step(0.,isikYon.z+.03);gi*=mix(mix(.62,1.05,st.y),1.,ts);float ar=pow(max(dot(V,isikYon),0.),3.)*(1.-ts);
 if(karli>.01){float s=smoothstep(.16,.40,l*.8+(st.y-.30)*.55)*karli*(1.-ot);c=mix(c,vec3(.80,.86,.93),s*.86);}
 c*=ortam*mix(.55,1.10,st.y)*(.85+.15*n.z)+isikRenk*(gi*.95+ar*.55*(.3+l));c=pus(c,d,V);
 a=clamp((a-.12)*(1.25+min(d/500.,1.)),0.,1.);cik=vec4(ton(c)*a,a);}`;
const VG = VBAS+`out vec2 uv,st;out float guc;uniform vec3 isikYon;${ORTAK}
void main(){float h=hc();vec4 z=kutu[int(h+.5)];vec2 p1=p;{vec2 p=mix(z.xy,z.zw,p1);vec2 S=-normalize(isikYon.xy+1e-5),Q=vec2(S.y,-S.x);float u=y.w*clamp(length(isikYon.xy)/max(isikYon.z,.05),.25,3.2);u=min(u,.42*length(y.xy));vec2 e=Q*(p.x-.5)*y.w*b.x+S*(p.y*1.06-.06)*u;vec3 P=y.xyz+vec3(e,clamp(dot(e,clamp(eg,-.35,.35)),-12.,1.6)+.03)-vec3(0,0,goz);float d=length(P);P*=1.-.004-min(.02,d*2e-5);
 uv=hucre(h,p);st=p;guc=b.w>2.5?0.:exp(-length(y.xyz-vec3(0,0,goz))/900.);/* köşe başına değil resim başına: bir köşesi elenen gölge göğe doğru uzuyordu */gl_Position=guc<.05||dot(normalize(y.xyz-vec3(0,0,goz)),c0)<.1?vec4(2,2,2,1):izdus(P);}}`;
const FG = `#version 300 es
precision highp float;in vec2 uv,st;in float guc,vz;uniform sampler2D res;uniform float golge;out vec4 cik;
void main(){if(vz<.36)discard;float a=texture(res,uv,1.5+2.*st.y).a*golge*guc*(1.-.35*st.y);cik=vec4(vec3(.02,.03,.06)*a,a);}`;

/* --- gürültü --- */
const hs = (x, y) => { let h = Math.imul(x, 374761393)^Math.imul(y, 668265263); h = Math.imul(h^(h>>>13), 1274126177); return ((h^(h>>>16))>>>0)/4294967296; };
function gur(x, y){ const i = Math.floor(x), j = Math.floor(y), f = x-i, g = y-j, u = f*f*(3-2*f), v = g*g*(3-2*g), a = hs(i, j), b = hs(i+1, j), c = hs(i, j+1), d = hs(i+1, j+1); return (a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v)*2-1; }
const ys = (a, b, x) => { x = Math.max(0, Math.min(1, (x-a)/(b-a))); return x*x*(3-2*x); }, kis_ = (a, b, x) => Math.max(a, Math.min(b, x));

/* --- örtüler (gorunum.json "dogal" sırası). zemin: yer rengi, tac: uzaktan orman rengi. Bitki: [resim, boy m, en oranı, pay] --- */
const TUR = {sogut: 1, kavak: 1, yosunkaya: 2, mese: 1, mese2: 1, kayin: 1, hus: 1, kaya: 2, kaya2: 2, kaya3: 2, ot: 4, otuzun: 4, ottuy: 4, igneot: 4, saz: 4, cicek: 4, pamuk: 4, egrelti: 4, cuce: 4};
const GRUP = {ladin: "igne", ladin2: "igne", cam: "igne", mese: "yaprakli", mese2: "yaprakli", kayin: "yaprakli", hus: "yaprakli", kapok: "yaprakli", yagmur: "yaprakli", sogut: "yaprakli", kavak: "yaprakli", defne: "yaprakli", mangrov: "yaprakli", makilik: "yaprakli"};
const ORTU = {
  1: {zemin: [58,78,34], tac: [40,70,28], agac: [["yagmur",27,1.0,.74],["kapok",40,.95,.06],["palmiye",19,1.0,.20]], cali: [["egrelti",2.6,1.2,.6],["cali",3.2,1.1,.4]], ot: [["egrelti",1.3,1.15,.40],["ot",.8,1.2,.60]], pus: 26e3, bulut: 9},
  2: {zemin: [90,112,46], tac: [66,92,36], agac: [["mese",18,1.05,.30],["mese2",19,1,.24],["kayin",23,.95,.24],["hus",16,.8,.10],["ladin",22,.8,.12]], cali: [["cali",1.9,1.2,.7],["egrelti",1.0,1.3,.3]], ot: [["ot",.55,1.3,.70],["cicek",.6,1.2,.16],["igneot",.5,1.4,.14]], pus: 38e3, bulut: 6},
  3: {zemin: [84,92,48], tac: [42,60,42], agac: [["ladin",20,.85,.46],["ladin2",18,.75,.26],["cam",19,.85,.18],["hus",13,.8,.10]], cali: [["cuce",.8,1.5,.6],["cali",1.4,1.2,.4]], ot: [["igneot",.45,1.4,.55],["cuce",.35,1.6,.45]], pus: 45e3, bulut: 6},
  4: {zemin: [122,138,60], tac: [84,106,44], agac: [["mese",12,1.15,1]], cali: [["cali",1.3,1.3,1]], ot: [["ot",.75,1.2,.52],["otuzun",.95,1,.22],["cicek",.7,1.2,.26]], pus: 50e3, bulut: 7},
  5: {zemin: [182,162,98], tac: [134,132,80], agac: [["makilik",5,1.1,1]], cali: [["adacayi",.9,1.3,1]], ot: [["ottuy",.65,1.2,.7],["igneot",.4,1.4,.3]], pus: 60e3, bulut: 3},
  6: {zemin: [152,132,84], tac: [108,110,66], agac: [["makilik",6,1.1,.8],["cam",10,1,.2]], cali: [["adacayi",1.2,1.3,.45],["makilik",2.6,1.2,.35],["cali",1.4,1.3,.2]], ot: [["ottuy",.5,1.3,.6],["igneot",.45,1.4,.4]], pus: 50e3, bulut: 3},
  7: {zemin: [124,112,66], tac: [92,92,58], agac: [["ladin2",5,.7,1]], cali: [["cuce",.6,1.7,1]], ot: [["pamuk",.5,1.3,.30],["cuce",.32,1.8,.35],["igneot",.35,1.5,.35]], pus: 60e3, bulut: 6},
  8: {zemin: [184,142,102], tac: [140,120,84], agac: [["akasya2",4.5,1.2,1]], cali: [["kurucali",1.2,1.4,.62],["sukulent",3.0,.9,.05],["adacayi",.7,1.4,.28]], ot: [["ottuy",.4,1.3,1]], pus: 55e3, bulut: 1},
  9: {zemin: [240,245,250], tac: [240,245,250], agac: [], cali: [], ot: [], pus: 45e3, bulut: 4},
  10: {zemin: [92,108,48], tac: [54,78,40], agac: [["kayin",14,.95,.38],["mese",13,1.1,.24],["hus",11,.8,.26],["olu",9,.9,.12]], cali: [["saz",2.3,1.0,.7],["cali",2.0,1.2,.3]], ot: [["saz",1.5,1.0,.14],["ot",.8,1.2,.72],["pamuk",.6,1.2,.14]], pus: 24e3, bulut: 7},
  11: {zemin: [178,150,88], tac: [116,118,58], agac: [["akasya",10,1.35,.56],["akasya2",8,1.3,.30],["mese",9,1.1,.08],["olu",7,1,.06]], cali: [["cali",1.6,1.2,.5],["kurucali",1.4,1.3,.5]], ot: [["otuzun",1.15,1,.62],["ot",.8,1.2,.38]], pus: 45e3, bulut: 4}};
// çöl ve bozkırda yüzey çökeli (kaya.json ortu_turleri): [yer rengi, kum, taş]
const COKEL = {0: [[172,128,94],.10,.85], 1: [[190,162,120],.25,.5], 2: [[224,180,116],1,0], 3: [[206,176,124],.35,.08], 4: [[150,146,138],0,.9], 5: [[162,126,98],0,1], 6: [[212,205,192],0,0], 7: [[192,160,120],.35,.35]};
const SIK = {1: 1, 2: .16, 3: .014, 4: .010, 5: .003, 6: .010, 7: 0}, CALI = {1: .30, 2: .30, 3: .85, 4: .07, 5: .28, 6: .30, 7: .02}, OT = {1: .85, 2: 1, 3: .55, 4: 1, 5: .9, 6: .22, 7: .02}, TAS = {1: .03, 2: .05, 3: .14, 4: .05, 5: .24, 6: .42, 7: .45}, TACPAY = {1: 1, 2: .30, 3: .12};

function kur(cv, R, haber){
  const gl = cv.getContext("webgl2", {alpha: true, antialias: true, premultipliedAlpha: true}); if(!gl) throw Error("WebGL2 yok");
  let sur = 0, U = {}, UB = {}, UG = {}, hazir = null, no = 0, kayip = false, temiz = false, kare = null, resim = null, gurT = null, doku = null; const dosya = {}, RM = R*1000;
  const prog = (v, f, u, a) => { const p = gl.createProgram(); for(const [t, k] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]){ const s = gl.createShader(t); gl.shaderSource(s, k); gl.compileShader(s); if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s) || "gölgelendirici"); gl.attachShader(p, s); } a.forEach((q, i) => gl.bindAttribLocation(p, i, q)); gl.linkProgram(p); if(!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p) || "bağlanamadı"); const O = {p}; for(const q of u) O[q] = gl.getUniformLocation(p, q); return O; };
  const GEN = ["c0","r0","u0","ekr","boy","isikYon","isikRenk","ortam","ufuk","tepe","sis","goz"];
  // discard'lı gölgelendiricide ekran kartı örtülen parçayı boyamadan eleyemez: yalnız bakışın arkasına uzanan karelerde (UA) kullanılır
  let U0 = null, UA = null; const zeminP = f => prog(VS, f, [...GEN, "zaman", "kose", "gur", "kis", "goz2"], ["p","n","r","kar","t","o","w"]);
  function basla(){ UA = null; U0 = U = zeminP(FS.replace("if(vz<-.9)discard;", "")); UB = prog(VB, FB, [...GEN, "res", "karli", "gor", "yaprak", "kis", "kutu"], ["p","y","b","k","eg"]); UG = prog(VG, FG, [...GEN, "res", "golge", "yaprak", "kutu"], ["p","y","b","k","eg"]); gl.enable(gl.DEPTH_TEST); gl.clearColor(0, 0, 0, 0); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); kare = tampon(new Float32Array([0,0, 1,0, 0,1, 1,1])); if(doku) dokuYukle(); }
  function dokuYukle(){ const an = gl.getExtension("EXT_texture_filter_anisotropic"), T = (u, f) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0+u); gl.bindTexture(gl.TEXTURE_2D, t); f(); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); return t; };
    gurT = T(0, () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, doku.g.n, doku.g.n, 0, gl.RGBA, gl.UNSIGNED_BYTE, doku.g.d)); if(an) gl.texParameteri(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(2, gl.getParameter(an.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    resim = T(1, () => { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, doku.cv); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); }); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MAX_LOD, 5); gl.activeTexture(gl.TEXTURE0); for(const O of [UB, UG]){ gl.useProgram(O.p); gl.uniform4fv(O.kutu, doku.kutu); } }
  // üreteci 7 ms'lik dilimlerle koşturur
  // dilimler arası MessageChannel: setTimeout 4 ms bekletiyordu, kurulumun üçte biri boş geçiyordu
  const sira = [], kapi = new MessageChannel(); kapi.port1.onmessage = () => { const f = sira.shift(); if(f) f(); };
  const kos = (g, gecerli) => new Promise(ok => { const f = () => { if(!gecerli()) return ok(null); const t0 = performance.now(); let r; do r = g.next(); while(!r.done && performance.now()-t0 < 7); if(r.done) ok(r.value); else { sira.push(f); kapi.port2.postMessage(0); } }; f(); });
  let dokuIs = null; const dokuAl = () => dokuIs || (dokuIs = D_.oku().then(d => d || kos(D_.uret(), () => true).then(q => { setTimeout(() => D_.yaz(q), 3000); return q; })).then(d => { doku = d; if(!kayip) dokuYukle(); }));
  basla(); cv.addEventListener("webglcontextlost", e => { e.preventDefault(); kayip = true; }); cv.addEventListener("webglcontextrestored", () => { kayip = false; basla(); const h = hazir; hazir = null; if(h) kurYer(h.n, h.ay, h.sinir, h.ust); });

  /* --- veri: yalnız çevredeki pencere çözülür, ana iş parçacığının dışında --- */
  const al = ad => dosya[ad] || (dosya[ad] = fetch(`data/${ad}`).then(r => { if(!r.ok) throw Error(ad); return ad.endsWith("json") ? r.json() : r.blob(); }).catch(e => { delete dosya[ad]; throw e; }));
  // boyut dosyadan (PNG başlığı)
  async function pencere(ad, bb, n){ const b = await al(ad), bas = new DataView(await b.slice(16, 24).arrayBuffer()), w = bas.getUint32(0), h = bas.getUint32(4), dx = (bb[2]-bb[0])/w, dy = (bb[3]-bb[1])/h, cl = Math.max(.12, Math.cos(n.lat*RAD)), yx = Math.ceil(Math.min(9, 2.15/cl)/dx)+2, yy = Math.ceil(2.15/dy)+2, sx = Math.floor((n.lon-bb[0])/dx)-yx, sy = Math.floor((bb[3]-n.lat)/dy)-yy, W = 2*yx+1, H = 2*yy+1;
    const x0 = Math.max(0, sx), y0 = Math.max(0, sy), x1 = Math.min(w, sx+W), y1 = Math.min(h, sy+H), d = new Uint8ClampedArray(W*H*4); if(x1 > x0 && y1 > y0){ const im = await createImageBitmap(b, x0, y0, x1-x0, y1-y0, {colorSpaceConversion: "none", premultiplyAlpha: "none"}), t = document.createElement("canvas"); t.width = W; t.height = H; const c = t.getContext("2d", {willReadFrequently: true}); c.drawImage(im, x0-sx, y0-sy); im.close(); d.set(c.getImageData(0, 0, W, H).data); }
    return {d, W, H, x: lon => (lon-bb[0])/dx-sx-.5, y: lat => (bb[3]-lat)/dy-sy-.5}; }
  // ikinci derece B-eğrisi: yumuşak, taşmasız
  function duz(f, W, H, x, y){ const i = Math.round(x), j = Math.round(y), u = x-i, v = y-j, a = [.5*(.5-u)*(.5-u), .75-u*u, .5*(.5+u)*(.5+u)], b = [.5*(.5-v)*(.5-v), .75-v*v, .5*(.5+v)*(.5+v)]; let s = 0; for(let q=0;q<3;q++){ const J = kis_(0, H-1, j+q-1)*W; for(let p=0;p<3;p++) s += a[p]*b[q]*f[J+kis_(0, W-1, i+p-1)]; } return s; }

  // Catmull-Rom: yükseklikte dorukları korur (B-eğrisi alçaltır)
  function dik(f, W, H, x, y){ const i = Math.floor(x), j = Math.floor(y), k = u => { const v = u*u, w = v*u; return [-.5*w+v-.5*u, 1.5*w-2.5*v+1, -1.5*w+2*v+.5*u, .5*w-.5*v]; }, a = k(x-i), b = k(y-j); let s = 0; for(let q=0;q<4;q++){ const J = kis_(0, H-1, j+q-1)*W; for(let p=0;p<4;p++) s += a[p]*b[q]*f[J+kis_(0, W-1, i+p-1)]; } return Math.max(0, s); }

  // atlasın nehirleri (su.json, 0,01 derece, fark kodlu): 45 km içindeki parçalar yerel metreye; en ~4,5 √debi m (akarsuda genişlik debinin ~0,5 kuvvetiyle artar, katsayı VARSAYIM)
  async function nehirAl(n){ const J = await al("su.json").catch(() => null), O = []; if(!J || !J.nehirler) return O; const cl = Math.max(.12, Math.cos(n.lat*RAD)), D = RM*RAD, X = Math.round(n.lon*100), Y = Math.round(n.lat*100); for(const h of J.nehirler){ const p = h.p; let x = 0, y = 0, e0 = 0, n0 = 0; for(let i=0;i<p.length;i+=2){ x += p[i]; y += p[i+1]; const E = (x-X)/100*cl*D+(X/100-n.lon)*cl*D, N = (y/100-n.lat)*D; if(i && Math.min(Math.abs(E), Math.abs(e0)) < 45e3 && Math.min(Math.abs(N), Math.abs(n0)) < 45e3){ const q = Math.pow(10, h.q[Math.min(i/2, h.q.length-1)]/10); O.push([e0, n0, E-e0, N-n0, Math.max(9, 2.25*Math.sqrt(q))]); } e0 = E; n0 = N; } } return O; }

  async function kurYer(n, ay, sinir, ust){ const bu = ++no, S = sinir; if(hazir && hazir.n.lat === n.lat && hazir.n.lon === n.lon){ karAl(ay); haber(); return; }
    hazir = null; sur++; temiz = false; const J = await al("gorunum.json"), [Y, G, V, SU, NH] = await Promise.all([pencere("yukseklik.png", S, n), pencere("gorunum.png", J.kesit, n), pencere("gorunum_veri.png", J.kesit, n), pencere("su_doku.png", S, n), nehirAl(n), dokuAl()]); if(bu !== no) return;
    const r = await kos(uret(n, Y, G, V, ust, SU, NH), () => bu === no); if(bu !== no || !r) return; hazir = yukleGL(r); hazir.n = n; hazir.kose = [((n.lon*7919)%1)*2000, ((n.lat*7919)%1)*2000]; hazir.sinir = S; hazir.ust = ust; hazir.ay = -1; sur++; await karAl(ay); haber(); }

  // yüzeyin tamamı; yer yer bırakır (yield), kare düşürmez
  function* uret(n, Y, G, V, ust, SU, NH){
    const N0 = G.W*G.H, tuz = new Uint8Array(G.W*G.H), h1 = new Float32Array(Y.W*Y.H), al_ = new Float32Array(N0), gen = new Float32Array(N0), NF = 15, F = new Float32Array(N0*NF); for(let i=0;i<h1.length;i++){ const q = Y.d[4*i]/255; h1[i] = q*q*ust; } yield;
    // piksel başına görünüm: ayrıntılı tür (arazi_tur.js), olmayan alanı doğal örtüden. Alanlar: yer rengi 0-2, taç 3-5, orman 6, kum 7, buz 8, taş 9, kaya rengi 11-13, katman 14
    const onb = {}, gorunus = i => { const t = V.d[4*i], b = V.d[4*i+2], y = V.d[4*i+1]&7, a = t+"/"+b+"/"+y; return onb[a] || (onb[a] = (() => { const o = b>>4, c = b&15, O = ORTU[o] || ORTU[4], p = TURLER[t] || {}, col = o === 8, kel = col ? c === 6 ? 0 : c === 2 ? .25 : 1 : 1, sec = (u, v) => u === undefined ? v : u; return {...O, ...p, t, o, c, y, col, z: p.z || (col ? COKEL[c] || COKEL[0] : [O.zemin])[0], tac: p.tac || O.tac, k: p.k || [146,130,112], kat: p.kat || 0, b: p.b || [], sik: p.sik === undefined ? col && (c === 2 || c === 6) ? 0 : SIK[y] ?? 0 : p.kapali ? p.sik : p.sik*(y === 1 ? 6 : y === 2 ? 2.2 : 1), csik: sec(p.csik, (CALI[y] ?? 0)*kel), osik: sec(p.osik, (OT[y] ?? 0)*kel), tas: sec(p.tas, o === 9 || c === 2 || c === 6 ? 0 : TAS[y] ?? 0)}; })()); };
    for(let i=0;i<N0;i++){ al_[i] = G.d[4*i+3] > 127 ? 1 : 0; gen[i] = [4, 9, 16, 34, 90][V.d[4*i+1]>>3] || 4; if(!al_[i]) continue; const O = gorunus(i), q = NF*i, o = O.o, c = O.c, C = COKEL[c] || COKEL[0];
      for(let u=0;u<3;u++){ F[q+u] = (O.z[u]*.88+G.d[4*i+u]*.12)/255; F[q+3+u] = O.tac[u]/255; F[q+11+u] = O.k[u]/255; } F[q+14] = O.kat; F[q+6] = o === 8 || o === 9 || O.ada ? (O.ada ? .25 : 0) : O.sik > .5 ? 1 : (TACPAY[O.y] || 0)*(O.sik > 0 ? 1 : 0); F[q+7] = O.t === 14 ? 1 : o === 8 ? C[1]*.9 : 0; F[q+8] = o === 9 ? 1 : 0; F[q+9] = o === 9 ? 0 : Math.min(1, O.tas); tuz[i] = O.t === 15 || o === 8 && c === 6 ? 1 : 0; } yield;
    // yükseklik verisinin yerel engebesi (5 piksel, ~12 km): pikselin altındaki tepeciklerin boyu buna bağlı
    const eng = new Float32Array(h1.length); for(let y=2;y<Y.H-2;y++){ for(let x=2;x<Y.W-2;x++){ let a = 1e9, b = 0; for(let q=-2;q<=2;q+=2) for(let p=-2;p<=2;p+=2){ const z = h1[(y+q)*Y.W+x+p]; if(z < a) a = z; if(z > b) b = z; } eng[y*Y.W+x] = b-a; } if(y%64 === 63) yield; }
    const alan = new Float64Array(NF+1); function alanlar(x, y){ const i = Math.round(x), j = Math.round(y), u = x-i, v = y-j, a = [.5*(.5-u)*(.5-u), .75-u*u, .5*(.5+u)*(.5+u)], b = [.5*(.5-v)*(.5-v), .75-v*v, .5*(.5+v)*(.5+v)]; alan.fill(0); for(let q=0;q<3;q++){ const J = kis_(0, G.H-1, j+q-1)*G.W; for(let p=0;p<3;p++){ const w = a[p]*b[q], I = J+kis_(0, G.W-1, i+p-1); if(!al_[I]) continue; alan[NF] += w; for(let k=0;k<NF;k++) alan[k] += w*F[I*NF+k]; } } const s = Math.max(.02, alan[NF]); for(let k=0;k<NF;k++) alan[k] /= s; return alan; }
    const cl = Math.max(.12, Math.cos(n.lat*RAD)), kx = Math.round(n.lon*300), ky = Math.round(n.lat*300);   // gürültü tohumu: yer
    const LL = (E, N) => [n.lon+E/(RM*Math.max(.12, Math.cos((n.lat+N/RM/RAD*.5)*RAD)))/RAD, n.lat+N/RM/RAD], g = (E, N, L, s) => gur(E/L+s*17.3+kx, N/L-s*9.1+ky);
    const m0 = [G.x(n.lon), G.y(n.lat)], suda = duz(al_, G.W, G.H, ...m0) < .5, A0 = Array.from(alanlar(...m0)), sulak0 = [7,8,10,11].includes(V.d[4*(kis_(0, G.H-1, Math.round(m0[1]))*G.W+kis_(0, G.W-1, Math.round(m0[0])))]) ? 1 : 0, orta0 = [1,2,3][(V.d[4*(kis_(0, G.H-1, Math.round(m0[1]))*G.W+kis_(0, G.W-1, Math.round(m0[0])))+2]>>4)-1] || 2, kenar = (TURLER[V.d[4*(kis_(0, G.H-1, Math.round(m0[1]))*G.W+kis_(0, G.W-1, Math.round(m0[0])))]] || {}).kenar, tumsek = suda || kenar ? 0 : 22-14*sulak0-6*A0[7]+A0[6]*(1-.6*sulak0)*[0,-8,26,22][orta0] ;
    // bir noktanın yüksekliği, suyu
    const C_ = {g, hs, kx, ky, a: 1, nehir: false, vadi: {}}, tk = new Int32Array(9), ta = new Float64Array(9);
    // en yakın gerçek nehir: yatağa uzaklık - yarı en
    const nehir = (E, N, L = NH) => { let en = 1e9; const e = E+90*g(E, N, 700, 81)+22*g(E, N, 160, 82), m = N+90*g(E, N, 700, 83)+22*g(E, N, 160, 84); for(const [x, y, dx, dy, w] of L){ const t = kis_(0, 1, ((e-x)*dx+(m-y)*dy)/(dx*dx+dy*dy+1e-6)), d = Math.hypot(e-x-t*dx, m-y-t*dy)-w; if(d < en) en = d; } return en; };
    C_.nehir = NH.length > 0 && nehir(0, 0) < 5000; if(suda || nehir(0, 0) < 12) NH = NH.filter(() => false);   // bakılan yer yatağın içindeyse nehir çizilmez
    // 3 km'lik gözler: noktaya 900 m'den yakın olabilecek parçalar (kıvrım payı 112 m). Uzaktaki nokta hiç parça taramaz
    const GOZ_ = 3000, gozler = new Map(), ga = (x, y) => (x+64)*128+y+64; for(const q of NH){ const [x, y, dx, dy, w] = q, m = 900+115+w, y0 = Math.floor((Math.min(y, y+dy)-m)/GOZ_), y1 = Math.floor((Math.max(y, y+dy)+m)/GOZ_), x1 = Math.floor((Math.max(x, x+dx)+m)/GOZ_); for(let i=Math.floor((Math.min(x, x+dx)-m)/GOZ_);i<=x1;i++) for(let j=y0;j<=y1;j++){ if(Math.abs(i) > 60 || Math.abs(j) > 60) continue; const k = ga(i, j), L = gozler.get(k); if(L) L.push(q); else gozler.set(k, [q]); } }
    const golG = SU.d, golde = (lo, la) => { const x = SU.x(lo), y = SU.y(la), i = Math.floor(x), j = Math.floor(y), u = x-i, v = y-j, f = (p, q) => golG[4*(kis_(0, SU.H-1, j+q)*SU.W+kis_(0, SU.W-1, i+p))+1]; return ((f(0, 0)*(1-u)+f(1, 0)*u)*(1-v)+(f(0, 1)*(1-u)+f(1, 1)*u)*v-128)/16; };
    // gerçek göllerin düzeyi: göl pencerede tek parça olarak bulunur, yüzü altındaki yükseklik verisinin alt beşte birine oturur; kıyıdaki 3 piksele de yazılır
    const golSev = new Float32Array(SU.W*SU.H).fill(-1); { const W = SU.W, H = SU.H, gor = new Uint8Array(W*H), dx = Y.W/W, dy = Y.H/H, kom = i => { const x = i%W, o = []; if(x) o.push(i-1); if(x < W-1) o.push(i+1); if(i >= W) o.push(i-W); if(i < W*(H-1)) o.push(i+W); return o; }; let uc = [];
      for(let i=0;i<W*H;i++){ if(gor[i] || golG[4*i+1] <= 126) continue; const L = [i]; gor[i] = 1; for(let k=0;k<L.length;k++) for(const m of kom(L[k])) if(!gor[m] && golG[4*m+1] > 126){ gor[m] = 1; L.push(m); } const z = L.map(m => h1[kis_(0, Y.H-1, Math.round((((m/W)|0)+.5)*dy-.5))*Y.W+kis_(0, Y.W-1, Math.round((m%W+.5)*dx-.5))]).sort((a, b) => a-b)[Math.floor(L.length*.2)]; for(const m of L) golSev[m] = z; uc.push(...L); }
      for(let t=0;t<3;t++){ const y = []; for(const i of uc) for(const m of kom(i)) if(golSev[m] < 0){ golSev[m] = golSev[i]; y.push(m); } uc = y; } } yield;
    const golDuz = (lo, la) => golSev[kis_(0, SU.H-1, Math.round(SU.y(la)))*SU.W+kis_(0, SU.W-1, Math.round(SU.x(lo)))];
    const tarnlar = new Map();
    // kuru: göletsiz yükseklik (eğim ölçmek için)
    function yer(E, N, kuru){ const r = Math.hypot(E, N), w = 1700*ys(300, 7000, r), [lo, la] = LL(E+w*g(E, N, 5200, 1), N+w*g(E, N, 5200, 2)), gx = G.x(lo), gy = G.y(la), a = duz(al_, G.W, G.H, gx, gy); let b = dik(h1, Y.W, Y.H, Y.x(lo), Y.y(la));
      if(a < .5) return {h: b < 45 ? 0 : b, su: 1, gx, gy, a, sig: 0, kaya: 0, bk: 0, orman: 0, col: 0};
      const c = ys(.5, .8, a), G0 = Math.min(150, duz(gen, G.W, G.H, gx, gy)*.45+.16*duz(eng, Y.W, Y.H, Y.x(lo), Y.y(la))), s = ys(90, 4500, r); let q = 0, t = 1, L = 6400; for(let k=0;k<6;k++){ const z = g(E, N, L, k+3); q += t*(G0 > 60 ? .55*z+.45*(1-2*Math.abs(z)) : z); t *= .50; L *= .46; }
      const x = {h: 0, t: 0, den: 0, gol: 0, sd: -1, sig: 0, kaya: 0, bk: 0, boya: null, orman: 0, col: 0, fiy: false}; C_.a = a;
      // çevredeki 3 x 3 pikselin türleri, B-eğrisi ağırlığıyla: biçimler birbirine kayarak geçer
      const i = Math.round(gx), j = Math.round(gy), u = gx-i, v = gy-j; let ns = 0; for(let q=-1;q<=1;q++){ const wy = q ? .5*(.5+q*v)*(.5+q*v) : .75-v*v; for(let p=-1;p<=1;p++){ const I = kis_(0, G.H-1, j+q)*G.W+kis_(0, G.W-1, i+p); if(!al_[I]) continue; const w = wy*(p ? .5*(.5+p*u)*(.5+p*u) : .75-u*u), tt = V.d[4*I]; let k = 0; while(k < ns && tk[k] !== tt) k++; if(k === ns){ tk[k] = tt; ta[k] = 0; ns++; } ta[k] += w; } }
      for(let k=0;k<ns;k++){ const D = TURLER[tk[k]], w = ta[k]; if(!D || !D.b || w < .03) continue; const y = {h: 0, t: 0, den: 0, gol: 0, sd: -1, sig: 0, kaya: 0, bk: 0, boya: null, orman: 0, col: 0}; for(const f of D.b) f(y, E, N, r, C_); x.h += w*(y.h+y.t); x.kaya += w*y.kaya; x.orman += w*y.orman; x.den += w*y.den; const z = y.sd-(1-ys(.45, .75, w)); if(z > x.sd){ x.sd = z; x.sig = y.sig; x.gol = y.gol; x.fiy = y.den > 0; } if(y.bk*w > x.bk){ x.bk = y.bk*w; x.boya = y.boya; x.col = y.col*w; } }
      if(x.fiy && x.sd > 0) x.den = 1;   // tür sınırında da su deniz düzeyinde
      if(kuru) return b*(.25+.75*c)+(x.h+x.t+q*G0*s*.85)*c*(1-x.den);
      // gölet yalnız düzlükte durur: engebeli yerde zeminin eğimi ölçülür, dik yerde su çekilir
      if(x.gol && x.sd > 0 && G0 > 8){ const d = Math.max(30, r*.03), h0 = yer(E, N, 1), eg = Math.max(Math.abs(yer(E+d, N, 1)-h0), Math.abs(yer(E-d, N, 1)-h0), Math.abs(yer(E, N+d, 1)-h0), Math.abs(yer(E, N-d, 1)-h0))/d; x.sd -= 1.5*ys(.015, .05, eg); }
      // buzul gölü (tür alanı "tarn"): düzlüğe yakın yerlerde, yüzü ortasının yüksekliğinde dümdüz; çevresi ona bağlanır
      let tk_ = 0, tz = 0; const TA = (TURLER[V.d[4*(kis_(0, G.H-1, j)*G.W+kis_(0, G.W-1, i))]] || {}).tarn; if(TA && r < 14e3){ const [L, R1, sk] = TA, m = Math.floor(E/L), q0 = Math.floor(N/L); for(let q=-1;q<=1;q++) for(let p=-1;p<=1;p++){ const a = m+p, e = q0+q, an = a+","+e; let G_ = tarnlar.get(an);
          if(G_ === undefined){ G_ = null; const s = a+kx*3, t = e+ky*3; if(hs(s, t*5+101) < sk){ const X = (a+.2+.6*hs(s, t*5+102))*L, Z = (e+.2+.6*hs(s, t*5+103))*L, R2 = R1*(.55+.9*hs(s, t*5+104)); if(Math.hypot(X, Z) > R2*1.8+60){ const z = yer(X, Z, 1), k = [[1,0],[-1,0],[0,1],[0,-1]].map(w => yer(X+w[0]*R2, Z+w[1]*R2, 1)); if(Math.max(...k.map(w => Math.abs(w-z)))/R2 < .16) G_ = {X, Z, R: R2, h: Math.min(z, ...k)}; } } tarnlar.set(an, G_); }
          if(!G_) continue; const w = Math.hypot(E-G_.X, N-G_.Z)/(G_.R*(1+.34*g(E, N, G_.R*1.1, 87)+.12*g(E, N, G_.R*.35, 88))); if(w < 2.1){ const k = 1-ys(1, 2.1, w); if(k > tk_){ tk_ = k; tz = G_.h; } const z = (1-w)*1.6; if(z > x.sd){ x.sd = Math.min(1, z); x.sig = 0; } } } }
      if(NH.length && r < 5e4){ const L = gozler.get(ga(Math.floor(E/GOZ_), Math.floor(N/GOZ_))), d = L ? nehir(E, N, L) : 1e9; if(d < 900){ x.h = x.h*ys(10, 260, d)-9*(1-ys(0, 420, d)); x.orman = Math.max(x.orman, (1-ys(60, 130, d))*.8); const z = -d/45; if(z > x.sd){ x.sd = Math.min(1, z); x.sig = 1; } } }
      let gk = 0; const gl_ = golde(lo, la); if(gl_ > -.35){ const z = (gl_+.05*g(E, N, 700, 85))*2.4; if(r > 30 && z > x.sd){ x.sd = Math.min(1, z); x.sig = 0; } gk = golDuz(lo, la) < 0 ? 0 : ys(-.35, -.06, gl_); }
      const su = x.sd > 0 ? 1 : 0, tm = tumsek ? tumsek*(1-ys(12, tumsek > 30 ? 330 : 560, r))*(1+.22*g(E, N, 90, 14))*c : 0;
      const H_ = Math.max(.8, b*(.25+.75*c))+tm+((su ? 0 : 1)*(.55*g(E, N, 31, 11)*ys(8, 60, r)+.10*g(E, N, 6, 12))+x.h+q*G0*s*.85*(sulak0 ? .3 : 1))*c;
      // den: fiyort suyu deniz düzeyindedir; gk: gölün yüzü düzdür, kıyısı ona iner
      return {ham: b, h: Math.max(0, ((H_*(1-x.den))*(1-tk_)+tk_*tz)*(1-gk)+gk*(gk && golDuz(lo, la))), su, gx, gy, a: Math.min(a, .5-x.sd*.9), sig: su ? x.sig : 0, kaya: x.kaya, bk: x.bk, boya: x.boya, orman: x.orman, col: x.col}; }
    const o = yer(0, 0), goz = o.h+GOZ, top_ = NA*NR, P = new Float32Array(top_*3), N_ = new Int8Array(top_*4), K = new Uint8Array(top_*4), T = new Uint8Array(top_*4), M = new Uint8Array(top_*4), KY = new Uint8Array(top_*4), KA = new Float32Array(top_), prof = new Float32Array(NA).fill(-9), or = Math.pow(UZAK/R0, 1/(NR-1)), yat = new Float32Array(NR), dus = r => r*r*.87/(2*RM);
    for(let k=0;k<NR;k++) yat[k] = R0*Math.pow(or, k);
    for(let k=0;k<NR;k++){ const r = yat[k]; for(let i=0;i<NA;i++){ const th = 2*Math.PI*i/NA, s = Math.sin(th), c = Math.cos(th); let q = yer(r*s, r*c), h = q.h; if(r > 9000 && !q.su){ const z = yer(r*1.035*s, r*1.035*c); if(z.h > h) h = z.h; }
        const j = k*NA+i, z = h-goz-dus(r); P[3*j] = r*s; P[3*j+1] = r*c; P[3*j+2] = z; KA[j] = q.kaya; const e = Math.atan2(z, r)/RAD; if(e > prof[i]) prof[i] = e; K[4*j+3] = 255*kis_(0, 1, .5+(.5-q.a)*2.2);   // kıyı: parça gölgelendiricide .5'ten geçer, basamaksız
        const A = alanlar(q.gx, q.gy); for(let u=0;u<3;u++){ K[4*j+u] = 255*kis_(0, 1, q.bk ? A[u]*(1-q.bk)+q.boya[u]/255*q.bk : A[u]); KY[4*j+u] = 255*A[11+u]; T[4*j+u] = 255*kis_(0, 1, A[3+u]); } KY[4*j+3] = 255*A[14]; T[4*j+3] = 255*kis_(0, 1, Math.max(A[6]*(1-q.col), q.orman*.8)*(1-kis_(0, 1, q.kaya))); M[4*j] = 255*kis_(0, 1, A[7]); M[4*j+1] = 255*kis_(0, 1, A[8]); M[4*j+2] = 255*kis_(0, 1, A[9]); M[4*j+3] = q.sig || tuz[kis_(0, G.H-1, Math.round(q.gy))*G.W+kis_(0, G.W-1, Math.round(q.gx))] ? 255 : 0; } yield; }
    for(let k=0;k<NR;k++){ for(let i=0;i<NA;i++){ const j = k*NA+i, a = k*NA+(i+1)%NA, b = k*NA+(i+NA-1)%NA, c = Math.min(NR-1, k+1)*NA+i, d = Math.max(0, k-1)*NA+i, u = [P[3*a]-P[3*b], P[3*a+1]-P[3*b+1], P[3*a+2]-P[3*b+2]], w = [P[3*c]-P[3*d], P[3*c+1]-P[3*d+1], P[3*c+2]-P[3*d+2]]; let x = u[1]*w[2]-u[2]*w[1], y = u[2]*w[0]-u[0]*w[2], z = u[0]*w[1]-u[1]*w[0]; if(z < 0){ x = -x; y = -y; z = -z; } const L = Math.hypot(x, y, z) || 1; N_[4*j] = 127*x/L; N_[4*j+1] = 127*y/L; N_[4*j+2] = 127*z/L; const eg = Math.hypot(x, y)/(z || 1e-6); N_[4*j+3] = K[4*j+3] > 127 ? 0 : 127*Math.max(.95*ys(.36, .80, eg), kis_(0, 1, KA[j])); } if(k%8 === 7) yield; }
    /* bitki ve taş: hepsi tek dizi, uzaktan yakına sıralı (saydam kenarlar için) */
    const B = [], say = {}, ekle = (ad, E, N, h, en, kod, renk, q0) => { const q = q0 || yer(E, N); if(q.su || q.a < (ad === "mangrov" || ad === "saz" ? .47 : .56) || q.col > .6 && !/kaya/.test(ad)) return; const r = Math.hypot(E, N); let ex = 0, ey = 0; if(r < 900 && h > .6){ const d = Math.max(3, h*.5); ex = (yer(E+d, N).h-yer(E-d, N).h)/(2*d); ey = (yer(E, N+d).h-yer(E, N-d).h)/(2*d); } const a = GRUP[ad] || ad; say[a] = (say[a] || 0)+1; const t = TUR[ad] || 0, f = .86+.28*hs(kod, 6), k = renk || [f*(.95+.12*hs(kod, 7)), f, f*(.92+.12*hs(kod, 8))]; B.push([r, E, N, q.h-goz-dus(r), h, en, NO[ad], hs(kod, 5), t, ...k, ex, ey]); };
    const ortu = (E, N) => { const w = 900*ys(200, 2500, Math.hypot(E, N)), [lo, la] = LL(E+w*g(E, N, 1500, 21), N+w*g(E, N, 1500, 22)), i = kis_(0, G.H-1, Math.round(G.y(la)))*G.W+kis_(0, G.W-1, Math.round(G.x(lo))); return al_[i] ? {D: gorunus(i), i} : null; };
    const sac = (say, a, b, f, us = 1) => { for(let k=0;k<say;k++){ const z = Math.round(kx*7+ky*13+k*31+say), r = a*Math.pow(b/a, Math.pow(hs(z, 1), us)), t = 6.2832*hs(z, 2), E = r*Math.sin(t), N = r*Math.cos(t), O = ortu(E, N); if(O) f(O, E, N, r, z); } };
    const t_ = (E, N) => Math.atan2(E, N);
    const obek = (E, N, L = 260, s = 31) => .5+.5*g(E, N, L, s), sec = (L, u) => { for(const q of L) if((u -= q[3]) < 0) return q; return L[L.length-1]; };
    const kr = O => O.D.k.map(v => Math.min(1.3, v/165));
    const zr = (O, k) => { const i = O.i*NF; return [0,1,2].map(u => Math.min(1.35, F[i+u]*k)); };
    // ağaç: sık örtüde açıklıklar bırakılır ki önü kapanmasın
    const agac = (O, E, N, r, z) => { const D = O.D, ozel = D.b.length > 0; let L = D.agac, s = D.sik; const sikO = s > .5, u3 = hs(z, 3), ob = obek(E, N); if(!L.length && !D.galeriAgac || !ozel && u3 > s*1.7) return; let q = null;
      if(ozel && (D.galeriAgac || NH.length || D.t === 12 || D.t === 13)){ q = yer(E, N); if(q.orman > .15){ s = Math.max(s, .7*q.orman); L = D.galeriAgac || L; } if(q.col > .5) return; }
      const ac = .6*obek(E, N, 95, 33)+.4*obek(E, N, 330, 34)+.10*ys(150, 700, r), pay = s > .5 ? s*(r < 700 ? ys(.34, .50, ac)*(.45+.55*ys(60, 320, r)) : .55+.45*ob) : D.ada ? s*2.2*ys(.56, .66, obek(E, N, 210, 37)) : s*(.3+1.4*ob)*(r < 200 ? .8 : 1);
      if(u3 > pay) return; const c = sec(L, hs(z, 4)), h = c[1]*(.62+.62*hs(z, 8)); if(r < 3.2*h) return; q = q || yer(E, N); if(q.kaya > .55 && hs(z, 12) > .12) return; if(r < 1500){ const i = Math.floor(((t_(E, N)/6.2832)%1+1)%1*NA)%NA, e = Math.atan2(q.h-goz+h, r)/RAD, u = Math.max(.6, prof[i]); if(e > u+1.2 && !(r < 420 && g(Math.sin(i/NA*6.2832)*2.3, Math.cos(i/NA*6.2832)*2.3, 1, 39) > (sikO ? -.75 : -.12))) return; } ekle(c[0], E, N, h, c[2]*(.86+.3*hs(z, 9)), z, null, q); };
    for(let p=0;p<16;p++){ sac(620+p, 42, 4200, agac, .86); yield; }
    if(A0[6] > .5) for(let p=0;p<14;p++){ sac(700+p, 90, 3200, (O, E, N, r, z) => { if(O.D.sik > .5) agac(O, E, N, r, z); }, .62); yield; }   // kapalı orman: taçlar birbirine değsin
    for(let p=0;p<3;p++){ sac(900+p, 9, 900, (O, E, N, r, z) => { const D = O.D; if(!D.cali.length || hs(z, 3) > D.csik*(.2+1.5*obek(E, N, 60, 35))) return; const c = sec(D.cali, hs(z, 4)), h = c[1]*(.55+.8*hs(z, 8)); if(r > 6*h) ekle(c[0], E, N, h, c[2]*(.85+.4*hs(z, 9)), z, c[0] === "yosunkaya" ? kr(O) : null); }); yield; }
    // taş: rengi o türün kayasından
    sac(1500, 7, 1500, (O, E, N, r, z) => { if(hs(z, 3) < O.D.tas*(O.D.b.length ? 1 : .6)*(.15+1.9*ys(.45, .8, obek(E, N, 130, 36)))){ const h = .22+2.6*Math.pow(hs(z, 8), 4)*Math.min(3.2, .5+r/110); if(r > 5*h) ekle(["kaya","kaya2","kaya2","kaya"][(hs(z, 11)*4)|0], E, N, h, 1.15+.6*hs(z, 9), z, kr(O)); } }); yield;
    for(let p=0;p<4;p++){ sac(2300+p, 2.2, 130, (O, E, N, r, z) => { const D = O.D; if(!D.ot.length || hs(z, 3) > D.osik*(.30+1.2*obek(E, N, 14, 37))) return; const c = sec(D.ot, hs(z, 4)*.75+.25*obek(E, N, 24, 38)), h = c[1]*(.6+.75*hs(z, 8)); if(r < 2.2*h) return; const gri = /^(ot|otuzun|ottuy|igneot)$/.test(c[0]); ekle(c[0], E, N, h, c[2]*(.9+.5*hs(z, 9)), z, gri ? zr(O, 1.14+.36*hs(z, 6)) : null); }, .72); yield; }
    B.sort((a, b) => b[0]-a[0]); const Q = new Float32Array(B.length*13); B.forEach((q, i) => { for(let k=0;k<13;k++) Q[13*i+k] = q[k+1]; }); yield;
    // bulutlar: gökte yön ve yükseklik; yağışlı örtüde çok, çölde az (VARSAYIM). k = [uzaklık pusu, saydamlık]
    const O0 = gorunus(kis_(0, G.H-1, Math.round(m0[1]))*G.W+kis_(0, G.W-1, Math.round(m0[0]))), C = []; const nb = suda ? 6 : O0.bulut; for(let i=0;i<nb*3;i++){ const u = hs(kx+i, 91), e = 1.0+13*u*u, a = 6.2832*(i+.8*hs(ky+i, 92))/(nb*3), tip = hs(i, kx+93), tl = tip < .16 ? 3 : (tip*17|0)%3, L = 6e4, en = (9+15*u)*(tl === 3 ? 1.5 : 1)*(.7+.7*hs(i, 94)), ce = Math.cos(e*RAD); C.push([-e, L*ce*Math.sin(a), L*ce*Math.cos(a), L*Math.sin(e*RAD)-L*.012, L*en*RAD*.5*(tl === 3 ? .55 : .85), tl === 3 ? 3.4 : 2.3, 32+tl, hs(i, 95), 3, Math.sqrt(.74-.62*ys(0, 11, e)), Math.sqrt(tl === 3 ? .55 : .93), 0, 0, 0]); }
    const CQ = new Float32Array(C.length*13); C.sort((a, b) => b[0]-a[0]).forEach((q, i) => { for(let k=0;k<13;k++) CQ[13*i+k] = q[k+1]; });
    return {P, N_, K, T, M, KY, goz, tur: suda ? 0 : O0.t, prof, Q, say, C: CQ, pus: suda ? 45e3 : O0.pus, maks: Math.max(...prof), rakim: suda ? null : o.ham, su: suda, G, LL, yat, bulutAlt: C.length ? 22 : -9}; }

  function tampon(v, h = gl.ARRAY_BUFFER, u = gl.STATIC_DRAW){ const b = gl.createBuffer(); gl.bindBuffer(h, b); gl.bufferData(h, v, u); return b; }
  let eski = null;
  function yukleGL(D){ if(eski){ for(const q of eski.b) gl.deleteBuffer(q); for(const q of eski.v) gl.deleteVertexArray(q); }
    const ix = new Uint32Array((NR-1)*NA*6); let s = 0; for(let d=0;d<NA;d+=DIL) for(let k=0;k<NR-1;k++) for(let i=d;i<d+DIL;i++){ const a = k*NA+i, b = k*NA+(i+1)%NA; ix.set([a, b, a+NA, b, b+NA, a+NA], s); s += 6; }
    const vao = gl.createVertexArray(), b = [], bagla = (y, bf, n, t, nr, ad, o, bol) => { gl.bindBuffer(gl.ARRAY_BUFFER, bf); gl.enableVertexAttribArray(y); gl.vertexAttribPointer(y, n, t, nr, ad, o); gl.vertexAttribDivisor(y, bol || 0); };
    gl.bindVertexArray(vao); let q; b.push(q = tampon(D.P)); bagla(0, q, 3, gl.FLOAT, false, 0, 0); b.push(q = tampon(D.N_)); bagla(1, q, 4, gl.BYTE, true, 0, 0); b.push(q = tampon(D.K)); bagla(2, q, 4, gl.UNSIGNED_BYTE, true, 0, 0); const karB = tampon(new Uint8Array(NA*NR), gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW); b.push(karB); bagla(3, karB, 1, gl.UNSIGNED_BYTE, true, 0, 0); b.push(q = tampon(D.T)); bagla(4, q, 4, gl.UNSIGNED_BYTE, true, 0, 0); b.push(q = tampon(D.M)); bagla(5, q, 4, gl.UNSIGNED_BYTE, true, 0, 0); b.push(q = tampon(D.KY)); bagla(6, q, 4, gl.UNSIGNED_BYTE, true, 0, 0); b.push(tampon(ix, gl.ELEMENT_ARRAY_BUFFER)); const v = [vao];
    const resimler = A => { const a = gl.createVertexArray(); v.push(a); gl.bindVertexArray(a); bagla(0, kare, 2, gl.FLOAT, false, 0, 0); const q = tampon(A); b.push(q); bagla(1, q, 4, gl.FLOAT, false, 52, 0, 1); bagla(2, q, 4, gl.FLOAT, false, 52, 16, 1); bagla(3, q, 3, gl.FLOAT, false, 52, 32, 1); bagla(4, q, 2, gl.FLOAT, false, 52, 44, 1); return {vao: a, say: A.length/13}; };
    const bit = resimler(D.Q), blt = resimler(D.C); gl.bindVertexArray(null); eski = {b, v}; return {vao, karB, bit, blt, say: ix.length, prof: D.prof, prof0: D.prof, maks: D.maks, rakim: D.rakim, su: D.su, D, karli: 0}; }

  // ayın karı (kar_01..12.png): yalnız renk değişir, yüzey yeniden kurulmaz
  let karIs = null;
  async function karAl(ay){ const h = hazir; if(!h || h.ay === ay || karIs) return; karIs = true; try{ const n = h.n, K = await pencere(`kar_${String(ay+1).padStart(2, "0")}.png`, h.sinir, n); if(hazir !== h) return; const f = new Float32Array(K.W*K.H); for(let i=0;i<f.length;i++) f[i] = K.d[4*i]; const o = new Uint8Array(NA*NR), P = h.D.P;
      for(let j=0;j<o.length;j++){ if(h.D.K[4*j+3] > 200) continue; const [lo, la] = h.D.LL(P[3*j], P[3*j+1]); o[j] = 255*ys(15, 60, duz(f, K.W, K.H, K.x(lo), K.y(la))); } gl.bindBuffer(gl.ARRAY_BUFFER, h.karB); gl.bufferSubData(gl.ARRAY_BUFFER, 0, o); h.karli = ys(15, 60, duz(f, K.W, K.H, K.x(n.lon), K.y(n.lat))); h.ay = ay; sur++; haber(); }catch(e){ console.error("kar", e); h.ay = ay; } finally { karIs = null; } }

  // yaprak dökümü: aylara göre [güz, çıplak]; 32 derecenin ötesinde artar, güney yarıda altı ay kayar
  const GUZ = [0,0,0,0,0,0,0,0,.25,.8,1,.4], CIP = [1,1,.85,.25,0,0,0,0,0,.08,.55,1];
  /* s: {F,cx,cy,c0,r0,u0,W,HH, gunes:[E,N,U], ay:[E,N,U], ayPay, GA, tepe, ufuk, pay, alt: ekranın altındaki yükseklik} */
  function ciz(s){ if(!hazir || kayip || !resim) return false; const gor = ys(260, 1500, s.HH/s.F*1000) ; if(s.alt > hazir.maks+1 && (gor <= 0 || s.alt > hazir.D.bulutAlt)){ if(!temiz){ gl.clear(gl.COLOR_BUFFER_BIT); temiz = true; } return true; } temiz = false;
    gl.viewport(0, 0, cv.width, cv.height); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT); const r = q => q.map(w => w*w/65025)   // ışık doğrusal, çıkışta karekök
      , gun = s.GA > -1, g = ys(-1, 12, s.GA)*(1-s.pay), sari = ys(0, 24, s.GA), aci = gun ? s.gunes : s.ay;
    const isik = gun ? [1.75*g, 1.75*g*(.46+.48*sari), 1.75*g*(.18+.64*sari)] : [.042, .052, .072].map(q => q*1.3*s.ayPay*ys(0, 12, s.ayAl)*ys(-2, -9, s.GA)), uf = r(s.ufuk), tp = r(s.tepe), gk = .10+.90*ys(-10, 8, s.GA)*(1-.8*s.pay), ort = [0,1,2].map(i => (.55*uf[i]+.45*tp[i])*[1.05,.98,.90][i]*gk+[.0065, .0090, .0140][i]*(1+1.2*s.ayPay*ys(0, 12, s.ayAl)));
    const kat = ys(32, 44, Math.abs(hazir.n.lat)), ay = ((hazir.ay < 0 ? 5 : hazir.ay)+(hazir.n.lat < 0 ? 6 : 0))%12, yp = [GUZ[ay]*kat, CIP[ay]*kat];
    { const e = Math.min(180, s.yanAci+DIL*180/NA+4+DIL*180/NA)*RAD, sn = s.c0[2], ca = Math.cos(e), k = Math.sqrt(Math.max(0, 1-sn*sn)); U = Math.max(Math.abs(sn), ca < 0 ? Math.hypot(sn, k*ca) : 0) < .88 ? U0 : UA || (UA = zeminP(FS)); }
    for(const O of [U, UB, UG]){ gl.useProgram(O.p); gl.uniform3fv(O.c0, s.c0); gl.uniform3fv(O.r0, s.r0); gl.uniform3fv(O.u0, s.u0); gl.uniform4f(O.ekr, s.F, s.cx, s.cy, 0); gl.uniform2f(O.boy, s.W, s.HH); gl.uniform3fv(O.isikYon, aci); gl.uniform3fv(O.isikRenk, isik); gl.uniform3fv(O.ortam, ort); gl.uniform3fv(O.ufuk, uf); gl.uniform3fv(O.tepe, tp); gl.uniform1f(O.sis, hazir.D.pus); gl.uniform1f(O.goz, s.goz); if(O.res) gl.uniform1i(O.res, 1); if(O.yaprak) gl.uniform2f(O.yaprak, ...yp); }
    gl.enable(gl.BLEND); gl.useProgram(UB.p); gl.uniform1f(UB.karli, hazir.karli); gl.uniform1f(UB.kis, yp[1]); gl.uniform1f(UB.gor, gor); if(gor > 0 && hazir.blt.say){ gl.disable(gl.DEPTH_TEST); gl.uniform1f(UB.goz, 0); gl.bindVertexArray(hazir.blt.vao); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hazir.blt.say); gl.enable(gl.DEPTH_TEST); gl.uniform1f(UB.goz, s.goz); }
    gl.disable(gl.BLEND); gl.useProgram(U.p); gl.uniform1f(U.zaman, s.zaman); gl.uniform1i(U.gur, 0); gl.uniform1f(U.kis, yp[1]); gl.uniform1f(U.goz2, hazir.D.goz); gl.uniform2f(U.kose, hazir.kose[0], hazir.kose[1]); gl.bindVertexArray(hazir.vao);
    // yalnız görüş alanındaki yön dilimleri; ekranın altı ayak dibine yakınsa hepsi
    const dl = hazir.say/(NA/DIL), ac = DIL*360/NA; let bas = -1; for(let q=0;q<=NA/DIL;q++){ const f = Math.abs(((q+.5)*ac-s.az+540)%360-180), g = q < NA/DIL && f < s.yanAci+ac/2+3; if(g && bas < 0) bas = q; if(!g && bas >= 0){ gl.drawElements(gl.TRIANGLES, (q-bas)*dl, gl.UNSIGNED_INT, bas*dl*4); bas = -1; } }
    gl.enable(gl.BLEND); gl.depthMask(false); if(hazir.bit.say){ gl.bindVertexArray(hazir.bit.vao); const gg = gun ? .62*g*ys(1, 8, s.GA) : .30*s.ayPay*ys(4, 14, s.ayAl)*ys(-2, -9, s.GA); if(gg > .02 && !s.hafif){ gl.useProgram(UG.p); gl.uniform1f(UG.golge, gg); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hazir.bit.say); }
      gl.useProgram(UB.p); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, hazir.bit.say); } gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null); const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); if(f) cit.push([f, performance.now()]); gl.flush(); return true; }
  // ekran kartı iki kareden fazla geride mi; 4 saniyede bitmeyen kare beklenmez (bağlam yitmiş olabilir)
  const cit = [];
  function mesgul(){ while(cit.length && (kayip || performance.now()-cit[0][1] > 4000 || gl.getSyncParameter(cit[0][0], gl.SYNC_STATUS) !== gl.UNSIGNALED)) gl.deleteSync(cit.shift()[0]); return cit.length > 1; }
  return {kurYer, karAl, ciz, mesgul, surum: () => sur, hazir: () => !!hazir, rakim: () => hazir ? hazir.rakim : null,
    // bakış yüksekliği değişince arazinin ufku yeniden bulunur
    yuksel: h => { if(!hazir) return; if(!h){ hazir.prof = hazir.prof0; return; } const P = hazir.D.P, o = new Float32Array(NA).fill(-9); for(let j=0;j<NA*NR;j++){ const e = Math.atan2(P[3*j+2]-h, Math.hypot(P[3*j], P[3*j+1]))/RAD; if(e > o[j%NA]) o[j%NA] = e; } hazir.prof = o; },
    bilgi: () => hazir && {rakim: hazir.rakim, su: hazir.su, maks: hazir.maks, karli: hazir.karli, ay: hazir.ay, bit: Object.entries(hazir.D.say)},
    // sınama: göl ve göletlerin yana eğimi (halkada komşu iki su köşesi; deniz dışında), yüzde 95'lik değer ve köşe sayısı; en alçak su (m)
    suDenetim: () => { if(!hazir) return null; const P = hazir.D.P, K = hazir.D.K, e = []; let alt = 1e9; for(let k=30;k<NR;k++) for(let i=0;i<NA;i++){ const j = k*NA+i, m = k*NA+(i+1)%NA; if(K[4*j+3] < 128 || K[4*m+3] < 128) continue; const r = Math.hypot(P[3*j], P[3*j+1]), h = P[3*j+2]+hazir.D.goz+r*r*.87/(2*RM); if(h < alt) alt = h; if(h > .5 || h < -.5) e.push(Math.abs(P[3*j+2]-P[3*m+2])/(r*2*Math.PI/NA)); } e.sort((a, b) => a-b); return {say: e.length, egim: e.length ? +e[Math.floor(e.length*.95)].toFixed(3) : 0, alt: alt > 1e8 ? null : +alt.toFixed(1)}; },
    ufuk: az => { if(!hazir) return 0; const x = ((az%360)+360)%360/360*NA, i = Math.floor(x)%NA, w = x-Math.floor(x); return hazir.prof[i]*(1-w)+hazir.prof[(i+1)%NA]*w; }}; }
window.Arazi = {kur};
})();
