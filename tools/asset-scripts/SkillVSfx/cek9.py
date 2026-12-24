import numpy as np,sys
D=sys.argv[-1]; SR=44100; N='C C# D D# E F F# G G# A A# B'.split(); KEY={3,5,7,8,10,0,2}
def rd(p): b=open(p,'rb').read(); i=b.index(b'data'); return np.frombuffer(b[i+8:i+8+(len(b)-i-8)//4*4],'<i2').reshape(-1,2)/32768.
for v in('v8_full','v9_selaras'):
    for k in '23':
        x=rd(D+'/%s/%s.wav'%(v,k)).mean(1); r=[]
        for a,b,l in((.6,1.85,'usap'),(4.15,5.3,'mekar'),(6.7,8.2,'pecah')):
            m=x[int((.8+a)*SR):int((.8+b)*SR)]; W=8192; q=np.fft.rfftfreq(W,1/SR); P=np.mean([abs(np.fft.rfft(m[i:i+W]*np.hanning(W)))**2 for i in range(0,len(m)-W,1024)],0); Lg=10*np.log10(P+1e-12); base=np.array([np.median(Lg[max(0,i-60):i+61]) for i in range(len(Lg))]); s=Lg-base; o=[]
            for i in np.argsort(-Lg*((s>8)&(q>250)&(q<6000))-(-999)*0) if 0 else np.argsort(-np.where((s>8)&(q>250)&(q<6000),Lg,-999))[:200]:
                if s[i]>8 and 250<q[i]<6000 and all(abs(np.log2(q[i]/f))>.03 for f in o): o.append(q[i])
                if len(o)==5: break
            t=[12*np.log2(f/261.626) for f in o]; bad=0
            for i in range(len(o)):
                for j in range(i):
                    d=abs(o[i]-o[j]); c=1.72*(min(o[i],o[j])**.65); bad+=(.08*c<d<.7*c)   # inside one critical band = rough
            r.append('%s: %s | gesekan %d'%(l,' '.join('%s%+.0f'%(N[int(round(z))%12],100*(z-round(z))) for z in t) or '-',bad))
        print(v,k,' || '.join(r))
