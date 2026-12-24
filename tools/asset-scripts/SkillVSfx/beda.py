import numpy as np,sys
S,D=sys.argv[-2:]; SR=44100
def rd(p): b=open(p,'rb').read(); i=b.index(b'data'); return np.frombuffer(b[i+8:i+8+(len(b)-i-8)//4*4],'<i2').reshape(-1,2)/32768.
def an(x,t,n):
    m=x.mean(1); o=int(t*SR); s=m[o:o+int(.9*SR)]; k=88
    e=np.sqrt(np.convolve(m[max(0,o-SR//2):o+SR]**2,np.ones(k)/k,'same')); d=20*np.log10(e+1e-5); i=max(0,o-max(0,o-SR//2)); pk=d[i-900:i+4400].max()
    W=4096; q=np.fft.rfftfreq(W,1/SR); T=[];
    for a in range(int(.12*SR),len(s)-W,2048):
        P=abs(np.fft.rfft(s[a:a+W]*np.hanning(W)))**2; r=[]
        for u,w in((120,500),(500,2000),(2000,8000)):
            z=P[(q>=u)&(q<w)]+1e-14; r.append(10*np.log10(np.exp(np.log(z).mean())/z.mean()))
        T.append(r)
    lv=lambda a:20*np.log10(np.sqrt((s[int(a*SR):int((a+.05)*SR)]**2).mean())+1e-5)
    # rise time of the attack and crest of the first 60 ms
    c=s[:int(.08*SR)]; f=np.fft.rfftfreq(int(.03*SR),1/SR); j=max(0,int(np.argmax(abs(c)))-300); h=abs(np.fft.rfft(m[o+j:o+j+int(.03*SR)]*np.hanning(int(.03*SR))))**2; cen=(f*h).sum()/h.sum()
    print('%-22s puncak %5.1f | sebelum(-80ms) %5.1f | crest %4.1f dB | terang awal %5.0f Hz | bernada (makin minus makin bernada) %s | luruh 0/.2/.4/.8: %s'%(n,pk,d[i-3528],20*np.log10(abs(c).max()/np.sqrt((c**2).mean())),cen,' '.join('%5.1f'%v for v in np.mean(T,0)),' '.join('%.0f'%lv(a) for a in(.02,.2,.4,.8))))
for f in 'ab':
    x=rd(S+'/ref/%s.wav'%f); m=x.mean(1); k=441; e=np.sqrt(np.add.reduceat(m**2,np.arange(0,len(m),k))/k); d=20*np.log10(e+1e-5); r=np.array([d[i:i+4].max()-d[max(0,i-8):i-1].mean() if i>8 else 0 for i in range(len(d))]); u=[]
    for i in np.argsort(-(r+.6*d)):
        if d[i:i+4].max()>-16 and all(abs(i-j)>80 for j in u) and i*k+SR<len(m): u.append(i)
        if len(u)==5: break
    for i in sorted(u): an(x,i*k/SR,'TikTok %s @%.2f'%(f,i*k/SR))
for p,n in((D+'/SkillV/v2/A.wav','v2 A'),(D+'/SkillV/v4/lengkap.wav','v4'),(D+'/SkillV/v3/lengkap.wav','v3 (pilihan lu)')):
    try: x=rd(p)
    except Exception: continue
    for t,l in((4.1,'mekar'),(6.6,'pecah')): an(x,.8+t,n+' '+l)
