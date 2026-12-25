/* Üç ay birden Güneş'in önünde: on binlerce yıl ileri yürütüp sayar. Kullanım uretim/gok/README.md; veri.h'yi ornek.js yazar.
   ./uclu KOL YIL 0   KOL 0 aylar.json'un kendisi, 1..3 ayların hızında milyonda birkaç farkla başlayan kollar.
   Çıktı: UCLU (geçiş var), SEC (üç karaltı ayrı ayrı seçiliyor; 2399 adım öncesinin durumuyla), ARA (bin yılda bir sayım). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "veri.h"
static const double A[7]={0.0792036964311957,0.353172906049774,-0.0420650803577195,0.21937695575349958,-0.0420650803577195,0.353172906049774,0.0792036964311957};
static const double B[6]={0.209515106613362,-0.143851773179818,0.434336666566456,0.434336666566456,-0.143851773179818,0.209515106613362};
static double x[15],v[15];
static void ivme(double*a){memset(a,0,15*sizeof(double));
 for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){int I=3*i,J=3*j;double dx=x[J]-x[I],dy=x[J+1]-x[I+1],dz=x[J+2]-x[I+2],r2=dx*dx+dy*dy+dz*dz,q=1/(r2*sqrt(r2)),gi=GM[i]*q,gj=GM[j]*q;
  a[I]+=gj*dx;a[I+1]+=gj*dy;a[I+2]+=gj*dz;a[J]-=gi*dx;a[J+1]-=gi*dy;a[J+2]-=gi*dz;
  if(!i){double z=dx*KUT[0]+dy*KUT[1]+dz*KUT[2],w=-1.5*J2R2*q/r2,u=1-5*z*z/r2,fx=w*(u*dx+2*z*KUT[0]),fy=w*(u*dy+2*z*KUT[1]),fz=w*(u*dz+2*z*KUT[2]);
   a[J]+=GM[0]*fx;a[J+1]+=GM[0]*fy;a[J+2]+=GM[0]*fz;a[0]-=GM[j]*fx;a[1]-=GM[j]*fy;a[2]-=GM[j]*fz;}}}
static void adim(double h){double a[15];for(int p=0;p<7;p++){for(int i=0;i<15;i++)x[i]+=h*A[p]*v[i];if(p==6)break;ivme(a);for(int i=0;i<15;i++)v[i]+=h*B[p]*a[i];}}
typedef struct{double c[2],r,z;}G;
/* temel düzlemde gölge merkezi, yarı gölge yarıçapı */
static int golge(const double*M,const double*S,G*g){double sr=sqrt(S[0]*S[0]+S[1]*S[1]+S[2]*S[2]),u[3]={S[0]/sr,S[1]/sr,S[2]/sr},z=M[0]*u[0]+M[1]*u[1]+M[2]*u[2];if(z<=0)return 0;double k=sr/(sr-z),q=hypot(u[0],u[1]),e1[3]={-u[1]/q,u[0]/q,0},e2[3]={u[1]*e1[2]-u[2]*e1[1],u[2]*e1[0]-u[0]*e1[2],u[0]*e1[1]-u[1]*e1[0]};
 g->c[0]=k*(M[0]*e1[0]+M[1]*e1[1]+M[2]*e1[2]);g->c[1]=k*(M[0]*e2[0]+M[1]*e2[1]+M[2]*e2[2]);g->z=z;g->r=k;return 1;}
static double D(const double*a,const double*b){return hypot(a[0]-b[0],a[1]-b[1]);}
/* n dairenin ortak noktası var mı */
static int ortak(double c[][2],double*r,int n){double P[2];
 #define ICTE ({int ok=1;for(int k=0;k<n&&ok;k++)ok=D(P,c[k])<=r[k]+1e-6;ok;})
 for(int i=0;i<n;i++){P[0]=c[i][0];P[1]=c[i][1];if(ICTE)return 1;for(int j=i+1;j<n;j++){double d=D(c[i],c[j]);if(d>=r[i]+r[j])return 0;if(d<=fabs(r[i]-r[j])||d<1e-9)continue;double a=(d*d+r[i]*r[i]-r[j]*r[j])/(2*d),h=sqrt(fmax(0,r[i]*r[i]-a*a)),ux=(c[j][0]-c[i][0])/d,uy=(c[j][1]-c[i][1])/d;
  for(int s=-1;s<=1;s+=2){P[0]=c[i][0]+a*ux-s*h*uy;P[1]=c[i][1]+a*uy+s*h*ux;if(ICTE)return 1;}}}return 0;}
#define HL 2400
static double HAL[HL][24];
int main(int ac,char**av){int k0=atoi(av[1]);double yil=atof(av[2]),sure=atof(av[3]);memcpy(x,X0,sizeof x);memcpy(v,V0,sizeof v);
 for(int i=0;i<3;i++){double e=k0*(i==0?1.3e-6:i==1?-2.1e-6:3.7e-6);for(int q=0;q<3;q++)v[3+3*i+q]+=e*(v[3+3*i+q]-v[q]);}
 const double h=.025;long N=(long)(yil*365.25/h);double on[24],si[24];long sonT=-99999,sonIB=-99999,sonOB=-99999,sonIO=-99999,sonTm=-99999;int nT=0,nT2=0,nIB=0,nOB=0,nIO=0,nY=0,eskiY=0;(void)sure;
 for(long n=0;n<=N;n++){for(int i=0;i<4;i++)for(int q=0;q<3;q++){si[6*i+q]=x[3+3*i+q]-x[q];si[6*i+3+q]=v[3+3*i+q]-v[q];}
  memcpy(HAL[n%HL],si,sizeof si);
  if(n){G g[3];int var[3];const double es[3]={16000,14000,16000};for(int i=0;i<3;i++){double*M=si+6*i;var[i]=golge(M,si+18,&g[i])&&hypot(g[i].c[0],g[i].c[1])<es[i];}
   int yb=golge(si+12,si+18,&g[2])&&g[2].c[0]>0;if(yb&&!eskiY&&fabs(g[2].c[0])<60000)nY++;eskiY=yb;
   if(var[0]+var[1]+var[2]>=2)for(int m=0;m<72;m++){double w=m/72.,w2=w*w,w3=w2*w,a=2*w3-3*w2+1,b=(w3-2*w2+w)*h,d=3*w2-2*w3,e=(w3-w2)*h,Y[4][3];
     for(int i=0;i<4;i++)for(int q=0;q<3;q++)Y[i][q]=a*on[6*i+q]+b*on[6*i+3+q]+d*si[6*i+q]+e*si[6*i+3+q];
     double sr=sqrt(Y[3][0]*Y[3][0]+Y[3][1]*Y[3][1]+Y[3][2]*Y[3][2]);int t[3];double c[4][2],r[4];for(int i=0;i<3;i++){t[i]=golge(Y[i],Y[3],&g[i]);if(t[i])g[i].r=RM[i]*g[i].r+RS*g[i].z/(sr-g[i].z);}
     #define KUR(j,i) {c[j][0]=g[i].c[0];c[j][1]=g[i].c[1];r[j]=g[i].r;}
     c[0][0]=c[0][1]=0;r[0]=R;
     int ib=0,ob=0,io=0;if(t[0]&&t[2]){KUR(1,0)KUR(2,2)ib=ortak(c,r,3);}if(t[1]&&t[2]){KUR(1,1)KUR(2,2)ob=ortak(c,r,3);}if(t[0]&&t[1]){KUR(1,0)KUR(2,1)io=ortak(c,r,3);}
     if(ib&&n-sonIB>40)nIB++;if(ib)sonIB=n;if(ob&&n-sonOB>40)nOB++;if(ob)sonOB=n;if(io&&n-sonIO>40)nIO++;if(io)sonIO=n;
     if(ib&&ob&&io){KUR(1,0)KUR(2,1)KUR(3,2)if(ortak(c,r,4)){
       if(n-sonT>40){nT++;printf("UCLU %d %.1f\n",k0,(n-1+w)*h/365.25);fflush(stdout);}sonT=n;
       /* seçilebilir: iki küçük ay Güneş diskinin içinde ve büyük ayın karaltısının dışında */
       double ts=RS/sr;int ok=0;double eq[2],em=-1;for(int i=0;i<400;i++){double rr=g[0].r*sqrt((i+.5)/400),f=i*2.399963,Q[2]={g[0].c[0]+rr*cos(f),g[0].c[1]+rr*sin(f)};double q2=Q[0]*Q[0]+Q[1]*Q[1];if(q2>R*R)continue;double zz=sqrt(R*R-q2),o[3][2],th[3];for(int k=0;k<3;k++){double l=g[k].z-zz;o[k][0]=(g[k].c[0]-Q[0])/l;o[k][1]=(g[k].c[1]-Q[1])/l;th[k]=RM[k]/l;}
         double pay=fmin(fmin(ts-th[0]-hypot(o[0][0],o[0][1]),ts-th[1]-hypot(o[1][0],o[1][1])),fmin(fmin(D(o[0],o[2])-th[0]-th[2],D(o[1],o[2])-th[1]-th[2]),fmin(ts+th[2]-hypot(o[2][0],o[2][1]),D(o[0],o[1])-th[0]-th[1])));
         if(pay>em){em=pay;eq[0]=Q[0];eq[1]=Q[1];}}
       ok=em>0;if(ok){printf("SEC %d %ld %.6f pay %.5f Q %.0f %.0f DURUM",k0,n,w,em*57.29578,eq[0],eq[1]);if(n>HL){double*E=HAL[(n-2399+HL)%HL];for(int q=0;q<24;q++)printf(" %.10g",E[q]);}printf("\n");fflush(stdout);}
       if(ok){if(n-sonTm>40)nT2++;sonTm=n;}}}}}
  memcpy(on,si,sizeof on);
  if(n%14610000==0&&n){printf("ARA %d yil %.0f yeniay %d ib %d ob %d io %d uclu %d secilir %d a_ic %.0f\n",k0,n*h/365.25,nY,nIB,nOB,nIO,nT,nT2,sqrt(si[0]*si[0]+si[1]*si[1]+si[2]*si[2]));fflush(stdout);}
  adim(h);}
 return 0;}
