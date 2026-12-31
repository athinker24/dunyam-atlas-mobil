"""Gaea çıktısından renk ve ağaç haritası (4096, kuzey yukarıda). Yöntem: README.md.

    python3 uretim/arazi/renk.py kaynak_sirasi

Girdi: uretim/arazi/_gaea/<yer>/ (izlenmez): Combine_Out.exr (sıkıştırmasız, tek kanal 32 bit), Flow.zip, Wear.zip, Deposits.zip (sahibinin
bilgisayarında küçültülmüş; biçim `katman()` içinde) ve paketin maskeleri. Çıktı: <yer>/blender/renk.jpg, maske.png (K orman, Y nem, M nehir).
"""
import json
import os
import sys
import zipfile
from heapq import heappush, heappop

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

BURASI=os.path.dirname(os.path.abspath(__file__));YER=sys.argv[1]
S=os.path.join(BURASI,"_gaea",YER,"");D=os.path.join(BURASI,YER,"");n=4096
with open(D+"konum.json",encoding="utf-8") as f:BILGI=json.load(f)
px=BILGI["km"]*1000/n


def exr(ad):
    b=open(ad,"rb").read();bas=len(b)-n*(8+n*4);q=np.frombuffer(b,np.uint8,offset=bas).reshape(n,8+n*4)
    assert (q[:,:4].copy().view("<i4").ravel()==np.arange(n)).all(),"beklenen: sıkıştırmasız tek kanal 32 bit EXR"
    return q[:,8:].copy().view("<f4").astype(np.float64)


def katman(ad):
    # karekök, 16 bit, satırda fark (zigzag), üst ve alt baytlar ayrı
    b=np.frombuffer(zipfile.ZipFile(S+ad+".zip").read(ad+".bin"),np.uint8);d=(b[:n*n].astype(np.uint16)<<8)|b[n*n:]
    d=(d>>1)^np.where(d&1,65535,0).astype(np.uint16);return (np.cumsum(d.reshape(n,n),1,dtype=np.uint16)/65535.).astype(np.float32)


z=exr(S+"Combine_Out.exr")*(BILGI["beyaz_m"]-BILGI["siyah_m"])+BILGI["siyah_m"]
gy,gx=np.gradient(nd.gaussian_filter(z,.7),px);eg=np.degrees(np.arctan(np.hypot(gx,gy)))
fl,de=katman('Flow'),katman('Deposits')  # Wear vadi tabanını gösteriyor, kaya eğimden
rg=np.random.default_rng(7)
def gur(*bs):
    t=np.zeros((n,n),np.float32)
    for b in bs:
        k=max(4,int(n/b)+3);q=rg.standard_normal((k,k)).astype(np.float32);c=np.arange(n)/b;t+=nd.map_coordinates(q,np.meshgrid(c,c,indexing='ij'),order=1)
    return t/t.std()
g1=gur(6,14,40);g2=gur(60,160,420)
def mas(a):return np.asarray(Image.fromarray((np.asarray(Image.open(D+a+'.png'))/65535.).astype(np.float32)).resize((n,n),Image.BICUBIC)).clip(0,1)
def adim(x,a,b):t=((x-a)/(b-a)).clip(0,1);return t*t*(3-2*t)
C=lambda *c:np.array(c,np.float32)/255
nem=nd.gaussian_filter(fl,6);nem=(nem/np.percentile(nem,97)).clip(0,1);kuz=(gy/np.maximum(np.hypot(gx,gy),1e-6))*adim(eg,4,18)  # + : kuzeye bakan (satir asagi=guney, z guneye artiyor)
r=np.empty((n,n,3),np.float32)
t=(.5+.22*g2+.12*g1)[...,None].clip(0,1);r[:]=C(150,139,84)*(1-t)+C(124,126,70)*t      # bozkir
def bin_(m,c,k=1.):
    global r
    r+=(c-r)*(m*k)[...,None]
bin_(nem*adim(eg,14,3),C(98,114,56),.55)
bin_(adim(nd.gaussian_filter(mas('yari_col'),90)+.16*g2-.25*nem,.1,.8),C(172,150,108),.65)
tu=nd.gaussian_filter(mas('tundra'),50)+.1*g2+(z-1900)/3000+adim(z,2050,2300);bin_(adim(tu,.35,.65),C(121,117,86),.85);bin_(adim(tu,.35,.65)*(.5+.5*np.tanh(g1)),C(140,132,112),.35)
bin_(adim(de,.03,.12)*adim(eg,30,12),C(158,146,118),.45)
# kaya: egimden (Wear vadi tabanini gosteriyor)
ka=adim(eg+2.5*g1,29,42);bin_(ka,(C(118,111,102)+0*r)+(.05*g1+.02*g2)[...,None],.9)
# orman: atlasin payi korunur, yer nemli ve kuzeye bakan yamaca toplanir
p=mas('orman');sk=.9*nem+.5*kuz+.28*g2+.12*g1-.03*np.maximum(eg-28,0)
al=p>.02;P=nd.gaussian_filter(p,20);bol=nd.gaussian_filter(p,60).clip(0,1);genis=adim(bol,.03,.5)
es=np.quantile(sk[genis>.3][::7],1-min(.95,p.sum()/max(genis.sum(),1)));or_=adim(sk-es+ (genis-1)*2.2,-.12,.12)*adim(genis,.02,.1)
bin_(or_,C(44,62,36)+(.012*g1)[...,None],.95)
# kar: maskesi kucuk, yuksek ve az dik yerde
ks=mas('kar');ks=nd.gaussian_filter(ks,25)*2+(z-2500)/500-.03*np.maximum(eg-30,0)+.25*kuz+.08*g2;e=np.quantile(ks[::4,::4],1-float(mas('kar').mean()));ks=ks-e+.95;bin_(adim(ks,.75,1.15),C(238,241,245))
print('pay orman',p.mean(),or_.mean(),'kaya',ka.mean(),'kar',mas('kar').mean(),adim(ks,.75,1.15).mean())
# nehir: atlasin yolu yerine arazinin kendi vadisi (en dusuk maliyetli yol), 60 m
iz=np.argwhere(np.asarray(Image.open(D+'nehir.png'))>0);bas,son=iz[0],iz[-1]  # atlastaki yolun kuzey ve güney ucu
m=512;q=n//m;zk=z.reshape(m,q,m,q).min((1,3));fk=fl.reshape(m,q,m,q).max((1,3))
def yol(a,b):
    U=np.full((m,m),1e18);G={};U[a]=0;h=[(0,a)]
    while h:
        d,u=heappop(h)
        if u==b:break
        if d>U[u]:continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                v=(u[0]+i,u[1]+j)
                if (i or j) and 0<=v[0]<m and 0<=v[1]<m:
                    c=d+(i*i+j*j)**.5*(1+3*(1-fk[v])+.6*max(0,zk[v]-zk[u]))
                    if c<U[v]:U[v]=c;G[v]=u;heappush(h,(c,v))
    y=[b]
    while y[-1]!=a:y.append(G[y[-1]])
    return y[::-1]
Yn=yol(tuple(int(v)//2 for v in bas),tuple(int(v)//2 for v in son));Y=np.array(Yn,float)
Y=np.c_[nd.gaussian_filter1d(Y[:,0],1.5,mode='nearest'),nd.gaussian_filter1d(Y[:,1],1.5,mode='nearest')]*q+q/2
I=Image.new('L',(n,n));d=ImageDraw.Draw(I);d.line([(b,a) for a,b in Y],fill=255,width=6,joint='curve');nh=nd.gaussian_filter(np.asarray(I)/255.,.8)
ny=nd.gaussian_filter((nh>.5).astype(np.float32),14);bin_((ny/ny.max()).clip(0,1),C(84,106,52),.7);bin_(nh.clip(0,1),C(62,92,104))
os.makedirs(D+"blender",exist_ok=True)
Image.fromarray((r.clip(0,1)*255).astype(np.uint8)).save(D+"blender/renk.jpg",quality=92,subsampling=0)
m3=np.stack([or_,nem*adim(eg,16,5),np.maximum(nh.clip(0,1)*.5+.5*(nh>.02),0)],-1)
Image.fromarray((m3.clip(0,1)*255).astype(np.uint8)).resize((2048,2048),Image.BOX).save(D+"blender/maske.png",optimize=True)
