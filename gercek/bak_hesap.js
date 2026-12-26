/* Gerçek gök hesabı: Güneş, Ay ve yıldızların yeri. Ekrana dokunmaz (bak.js kullanır, test Node'da da koşar).
   Güneş: Meeus, Astronomical Algorithms, böl. 25 (düşük duyarlık). Ay: böl. 47'nin büyük terimleri. Yıldız: J2000'den tarihe
   presesyon. Gözlemcinin yeri elipsoitte (Ay'ın ıraklık açısı 1 dereceye varır), ufuk kırılması Sæmundsson.
   t: ms (Unix). Dönüş: az kuzeyden doğuya derece, al görünen yükseklik, yari yarıçap (derece). */
"use strict";
(function(kok){
const R = Math.PI/180, sn = a => Math.sin(a*R), cs = a => Math.cos(a*R), m360 = a => ((a%360)+360)%360, AB = 149597870.7;
const jy = t => (t/864e5+2440587.5-2451545)/36525;      // UT, Jülyen yüzyılı
const DT = 69.2/86400/36525;                             // TT-UT ~69 s (2020'ler)
const LR = [[0,0,1,0,6288774,-20905355],[2,0,-1,0,1274027,-3699111],[2,0,0,0,658314,-2955968],[0,0,2,0,213618,-569925],[0,1,0,0,-185116,48888],[0,0,0,2,-114332,-3149],[2,0,-2,0,58793,246158],[2,-1,-1,0,57066,-152138],[2,0,1,0,53322,-170733],[2,-1,0,0,45758,-204586],[0,1,-1,0,-40923,-129620],[1,0,0,0,-34720,108743],[0,1,1,0,-30383,104755],[2,0,0,-2,15327,10321],[0,0,1,2,-12528,0],[0,0,1,-2,10980,79661],[4,0,-1,0,10675,-34782],[0,0,3,0,10034,-23210],[4,0,-2,0,8548,-21636],[2,1,-1,0,-7888,24208],[2,1,0,0,-6766,30824],[1,0,-1,0,-5163,-8379],[1,1,0,0,4987,-16675],[2,-1,1,0,4036,-12831],[2,0,2,0,3994,-10445],[4,0,0,0,3861,-11650],[2,0,-3,0,3665,14403]];
const B = [[0,0,0,1,5128122],[0,0,1,1,280602],[0,0,1,-1,277693],[2,0,0,-1,173237],[2,0,-1,1,55413],[2,0,-1,-1,46271],[2,0,0,1,32573],[0,0,2,1,17198],[2,0,1,-1,9266],[0,0,2,-1,8822],[2,-1,0,-1,8216],[2,0,-2,-1,4324],[2,0,1,1,4200]];
const egik = T => 23.4392911-.0130042*T;
const ekvator = (l, b, d, e) => { const x = cs(b)*cs(l), y = cs(b)*sn(l), z = sn(b); return [d*x, d*(y*cs(e)-z*sn(e)), d*(y*sn(e)+z*cs(e))]; };
// yermerkezli konum, tarih ekinoksu, km
function gunes(t){ const T = jy(t)+DT, L = 280.46646+36000.76983*T, M = 357.52911+35999.05029*T, e = .016708634-.000042037*T;
  const C = (1.914602-.004817*T)*sn(M)+(.019993-.000101*T)*sn(2*M)+.000289*sn(3*M), r = 1.000001018*(1-e*e)/(1+e*cs(M+C)); return ekvator(m360(L+C-.00569), 0, r*AB, egik(T)); }
function ay(t){ const T = jy(t)+DT, L = 218.3164477+481267.88123421*T-.0015786*T*T, D = 297.8501921+445267.1114034*T-.0018819*T*T, M = 357.5291092+35999.0502909*T, N = 134.9633964+477198.8675055*T+.0087414*T*T, F = 93.272095+483202.0175233*T-.0036539*T*T, E = 1-.002516*T;
  let l = 0, r = 0, b = 0; for(const q of LR){ const a = q[0]*D+q[1]*M+q[2]*N+q[3]*F, k = q[1] ? E : 1; l += k*q[4]*sn(a); r += k*q[5]*cs(a); } for(const q of B) b += (q[1] ? E : 1)*q[4]*sn(q[0]*D+q[1]*M+q[2]*N+q[3]*F);
  l += 3958*sn(119.75+131.849*T)+1962*sn(L-F)+318*sn(53.09+479264.29*T); b += -2235*sn(L)+382*sn(313.45+481266.484*T)+127*sn(L-N)-115*sn(L+N);
  return ekvator(m360(L+l/1e6), b/1e6, 385000.56+r/1000, egik(T)); }
const yildizSaat = t => { const T = jy(t); return m360(280.46061837+360.98564736629*T*36525+.000387933*T*T); };
const boy = a => Math.hypot(a[0], a[1], a[2]), ic = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], aci = (a, b) => Math.acos(Math.max(-1, Math.min(1, ic(a, b)/boy(a)/boy(b))))/R;
function gozlem(n, t){ const f = 1/298.257, u = Math.atan((1-f)*Math.tan(n.lat*R)), s = yildizSaat(t)+n.lon, c = 6378.137*Math.cos(u); return [c*cs(s), c*sn(s), 6356.752*Math.sin(u)]; }
// ekvatoral yön -> doğu, kuzey, yukarı
function ufka(v, n, t){ const s = yildizSaat(t)+n.lon, x = cs(s)*v[0]+sn(s)*v[1], y = -sn(s)*v[0]+cs(s)*v[1], z = v[2]; return [y, cs(n.lat)*z-sn(n.lat)*x, cs(n.lat)*x+sn(n.lat)*z]; }
const kirilma = al => al < -2 ? 0 : 1.02/Math.tan((al+10.3/(al+5.11))*R)/60;
function gorunen(v, n, t){ const u = ufka(v, n, t), L = boy(u), g = Math.asin(u[2]/L)/R; return {az: m360(Math.atan2(u[0], u[1])/R), gercek: g, al: g+kirilma(g), uzak: L}; }
const YR = {gunes: 695700, ay: 1737.4};
function cisim(ad, n, t){ const p = ad === "ay" ? ay(t) : gunes(t), o = gozlem(n, t), v = p.map((q, i) => q-o[i]), g = gorunen(v, n, t); g.yari = Math.asin(YR[ad]/g.uzak)/R; g.v = v; return g; }
// evre: pay aydınlık oran, dongu 0 yeni ay, 0,5 dolunay
function evre(t){ const a = ay(t), g = gunes(t), T = jy(t)+DT, e = egik(T), bl = v => Math.atan2(v[1]*cs(e)+v[2]*sn(e), v[0])/R, D = m360(bl(a)-bl(g)), i = aci(a.map(q => -q), g.map((q, k) => q-a[k])); return {pay: (1+cs(i))/2, dongu: D/360}; }
/* Güneş tutulması: Güneş'in Ay'la örtülen payı (alan); iki daire */
function ortme(G, A){ const d = aci(G.v, A.v), r = G.yari, m = A.yari; if(d >= r+m) return 0; if(d <= m-r) return 1; if(d <= r-m) return m*m/r/r;
  const a = Math.acos((d*d+r*r-m*m)/2/d/r), b = Math.acos((d*d+m*m-r*r)/2/d/m); return (r*r*(a-Math.sin(2*a)/2)+m*m*(b-Math.sin(2*b)/2))/Math.PI/r/r; }
// Dünya'nın gölgesi Ay'ın uzaklığında: merkez ekvatoral vektör, tam ve yarı gölge yarıçapı (derece; Danjon %1 büyütme)
function golge(t){ const a = ay(t), g = gunes(t), d = boy(a), D = boy(g), pa = Math.asin(6378.137/d)/R, pg = Math.asin(6378.137/D)/R, s = Math.asin(YR.gunes/D)/R, m = g.map(q => -q/D*d); return {merkez: m, tam: 1.01*pa+pg-s, yari: 1.01*pa+pg+s, ayri: aci(a, m), ay: Math.asin(YR.ay/d)/R}; }
// J2000 yıldız yönleri -> tarihin ekvatoru (Lieske)
function presesyon(t){ const T = jy(t), a = (.6406161*T+.0000839*T*T), z = (.6406161*T+.0003041*T*T), h = (.556753*T-.0001185*T*T), ca = cs(a), sa = sn(a), cz = cs(z), sz = sn(z), ch = cs(h), sh = sn(h);
  const M = [ca*ch*cz-sa*sz, -sa*ch*cz-ca*sz, -sh*cz, ca*ch*sz+sa*cz, -sa*ch*sz+ca*cz, -sh*sz, ca*sh, -sa*sh, ch]; return v => [M[0]*v[0]+M[1]*v[1]+M[2]*v[2], M[3]*v[0]+M[4]*v[1]+M[5]*v[2], M[6]*v[0]+M[7]*v[1]+M[8]*v[2]]; }
const yon = (ra, de) => [cs(de)*cs(ra), cs(de)*sn(ra), sn(de)];
kok.BakHesap = {gunes, ay, cisim, evre, ortme, golge, gozlem, ufka, gorunen, presesyon, yon, aci, yildizSaat};
})(typeof window === "undefined" ? module.exports : window);
