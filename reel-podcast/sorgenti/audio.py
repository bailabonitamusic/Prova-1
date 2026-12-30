# Audio originale sintetizzato (nessun campione, nessun diritto): python3 audio.py <cartella>
import numpy as np,sys,json,re
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=44100;B=60/96;R=np.random.default_rng(7);out=sys.argv[1]
def tt(d):return np.arange(int(d*SR))/SR
def flt(x,f,k='low'):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def add(m,s,t,g=1):
    i=int(t*SR);n=min(len(s),len(m)-i)
    if n>0:m[i:i+n]+=s[:n]*g
def kick():t=tt(.35);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*32))))*np.exp(-t*9)
def snare():t=tt(.2);return flt(R.normal(size=len(t)),[900,7000],'band')*np.exp(-t*24)*.9+np.sin(2*np.pi*210*t)*np.exp(-t*30)*.6
def hat():t=tt(.06);return flt(R.normal(size=len(t)),7500,'high')*np.exp(-t*70)
def bass(f,d):t=tt(d);return np.tanh(1.8*np.sin(2*np.pi*f*t))*np.minimum(1,t*200)*np.exp(-t*2.2)
def pluck(f):t=tt(.5);return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(7+4*h))/h for h in(1,2,3,4))
def pop(f=520):t=tt(.12);return np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*30)
hz=lambda n:440*2**((n-69)/12)
CH=[(45,[69,72,76]),(41,[69,72,77]),(48,[67,72,76]),(43,[67,71,74])] # Am F C G, 2 beat ciascuno
def groove(m,t0,beats,mel=True,g=1):
    for s in range(beats*4):
        t=t0+s*B/4;q=s%16
        if q%4==0:add(m,kick(),t,.95*g)
        if q in(3,6,11,14):add(m,snare(),t,.42*g)
        if q%2==0:add(m,hat(),t,.16*g)
        r,n=CH[(s//8)%4]
        if s%8 in(0,3,6):add(m,bass(hz(r),B*.7),t,.42*g)
        if mel and s%8 in(0,3,6,7):add(m,pluck(hz(n[(s*5//3)%3]+12)),t,.15*g)
def stab(m,t,g=1):
    for n in(57,64,69,72,76,81):add(m,pluck(hz(n)),t,.13*g)
    add(m,kick(),t,1*g)
def save(m,n,d,stereo=.012):
    f=int(.5*SR);m[-f:]*=np.linspace(1,0,f);m=np.tanh(m*1.1);m/=abs(m).max()/.89
    h=flt(m,2500,'high');l=int(stereo*SR);r=m-h*.25+np.concatenate([np.zeros(l),h[:-l]])*.25
    wavfile.write(f'{out}/{n}.wav',SR,(np.stack([m,r],1)*32000).astype('int16'))
# A
D=14.5;m=np.zeros(int(D*SR));c=np.zeros_like(m);groove(c,0,12);T=np.arange(len(m))/SR
muf=flt(flt(c,260),260);k=np.clip((T-1.8)/2.2,0,1);v=np.clip(1-(T-3.5)/3.4,0,1)
m+=(c*(1-k)*.9+muf*1.5*k)*v
add(m,flt(R.normal(size=int(7.2*SR)),[300,900],'band')*np.sin(np.linspace(0,np.pi,int(7.2*SR)))**2,0,.05) # brusio
def buzz(d):t=tt(d);return flt(np.sign(np.sin(2*np.pi*100*t))*(.6+.4*np.sin(2*np.pi*50*t)),[400,5000],'band')
def flick(t0,p,g):
    e=np.repeat([int(x)/9 for x in p],SR//30);add(m,buzz(len(e)/SR)*e,t0,g)
    for i in range(len(p)):
        if int(p[i])>int(p[i-1] if i else 0):add(m,hat(),t0+i/30,.7)
flick(7.6,'907000350000009300700999',.3);flick(8.75,'9005009',.22);flick(9.6,'90080099',.22)
t=tt(6.1);add(m,buzz(6.1)*.03,8.4);stab(m,8.4);groove(m,8.4,10,g=.85);save(m,'a-insegna',D)
# B
D=24*B;m=np.zeros(int(D*SR));groove(m,0,4);stab(m,0,.7);stab(m,2*B,.7)
add(m,kick(),4*B,1.2);sm=tt(.16);add(m,flt(R.normal(size=len(sm)),[1200,5000],'band')*np.sin(np.pi*sm/.16)**2,4*B-.1,.5);add(m,pop(900),4*B+.05,.5)
S=[] # sillabe: inizio(beat), nota
for b,n in((6,62),(6.4,67),(6.8,64),(8,62),(8.45,69),(8.9,60),(10,64),(10.45,69),(12,69),(12.35,72),(12.7,67),(14,72),(14.35,69),(14.7,64)):S.append((b*B,.2,n))
def voce(n,d,i):
    t=tt(d);f=hz(n)*(1+.06*np.sin(np.pi*t/d));x=2*((np.cumsum(f)/SR)%1)-1;y=0
    for a,w,g in(([(750,1),(1200,.7)],0,0),([(420,1),(2000,.6)],0,0),([(480,1),(900,.7)],0,0))[i%3][0:1][0] and [(a,.12,g) for a,g in ([(750,1),(1200,.7)],[(420,1),(2000,.6)],[(480,1),(900,.7)])[i%3]]:y=y+flt(x,[a*(1-w),a*(1+w)],'band')*g
    return y*np.sin(np.pi*t/d)**.6
for i,(s,d,n) in enumerate(S):add(m,voce(n,d,i),s,1.5)
open('sillabe.js','w').write('const SILL='+json.dumps([[round(s,3),d+.05,[1,.75,.9][i%3]] for i,(s,d,n) in enumerate(S)])+';\n')
groove(m,10*B,6,mel=False,g=.55);stab(m,16*B);groove(m,16*B,8);save(m,'b-labbra',D)
# C
T0=10;D=T0+8*B;m=np.zeros(int(D*SR))
for t,f in((.9,620),(5.05,620),(6,480),(7,480),(8.2,430)):add(m,pop(f),t,.8)
x=tt(.15);add(m,np.sin(2*np.pi*880*x)*np.sin(np.pi*x/.15),2.05,.4)
t=2.35 # ticchettio che accelera
while t<4.5:add(m,hat(),t,.9);add(m,pop(300+180*(t-2.3)),t,.25);t+=max(.045,.3*(1-(t-2.3)/2.0))
add(m,pop(1100),4.5,.7);add(m,pop(1400),4.6,.7)
add(m,kick(),8.25,.8);w=tt(.45);add(m,flt(R.normal(size=len(w)),[500,4000],'band')*(w/.45)**2,T0-.45,.5)
stab(m,T0);groove(m,T0,8);save(m,'c-vocale',D)
