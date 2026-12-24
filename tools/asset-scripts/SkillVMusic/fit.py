import numpy as np,struct,sys,json
S,D=sys.argv[-2:]; O=D+'/SkillV/pilih_musik/'; SR=44100; LEN=9.6; EV=dict(kontak=2.12,mekar=4.1,pecah=6.6)
C=[('imperial',34.4,.97),('664200',41.0,1.04),('573972',.3,.98),('swords',13.9,1.0),('serpents',72.1,.96),('transform',67.5,.98),('siberian',33.1,1.03),('pursuit',14.1,.95),('unexplored',.1,.95),('choirchords',10.6,.97),('legend',50.9,1.07),('relic',33.9,1.0)]
f=lambda n:np.fft.rfftfreq(n,1/SR)
def lufs(x):
    q=f(len(x)); K=1/np.sqrt(1+(38/np.maximum(q,1))**4)*10**(4/20*(1/(1+(1500/np.maximum(q,1))**2))); k=np.fft.irfft(np.fft.rfft(x,axis=0)*K[:,None],len(x),axis=0); w=int(.4*SR); L=np.array([(k[i:i+w]**2).mean(0).sum() for i in range(0,len(k)-w,w//4)]); g=L[L>1e-7]; g=g[g>g.mean()*.1]; return -.691+10*np.log10(g.mean())
def onset(x):
    m=x.mean(1); W,H=1024,220; i=np.arange(0,len(m)-W,H); M=np.log1p(20*np.abs(np.fft.rfft(m[i[:,None]+np.arange(W)]*np.hanning(W),axis=1))); r=np.maximum(M[2:]-M[:-2],0).mean(1); return np.r_[0,r,0]/(r.std()+1e-9),H/SR,W/2/SR
t=np.arange(int(LEN*SR))/SR
env=10**(np.interp(t,[0,1.9,3.3,3.75,4.06,4.1,5.0,6.2,6.56,6.6,9.6],[-4,-2,-2,-6,-7,0,-1,-3.5,-3.5,0,0])/20)*np.clip(t/.05,0,1)*np.where(t<7,1,np.cos(np.clip((t-7)/2.4,0,1)*np.pi/2)**1.5)
def fit(n,o,r,al=1):
    x=np.load(S+'/v/%s.npy'%n); y=lambda o:np.stack([np.interp((o+t*r)*SR,np.arange(len(x)),x[:,c],0,0) for c in(0,1)],1)
    z=y(o); on,h,c=onset(z); a=int((4.1-.22-c)/h); b=int((4.1+.22-c)/h); p=(a+on[a:b].argmax())*h+c+.004; z=y(o+(p-4.1)*r) ; on,h,c=onset(z)
    pk=lambda T:(lambda a,b:((a+on[a:b].argmax())*h+c-T,on[a:b].max()))(int((T-.12-c)/h),int((T+.12-c)/h)); z=z*env[:,None]; z*=10**((-19-lufs(z))/20); m=abs(z).max(); z=np.where(abs(z)>.7,np.sign(z)*(.7+.25*np.tanh((abs(z)-.7)/.25)),z)
    return z,m,{k:'%+.0fms/%.1f'%(1000*pk(T)[0],pk(T)[1]) for k,T in EV.items()},(lambda e:' '.join('%.0f'%(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-6)) for a,b in e))([(0,.55),(.55,1.9),(1.9,2.8),(2.8,4),(4.1,5.1),(5.1,6.5),(6.6,7.5),(7.5,9)])
def sv(p,x): d=np.round(np.clip(x,-1,1)*32767).astype('<i2').tobytes(); open(p,'wb').write(b"RIFF"+struct.pack("<I",36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,SR,SR*4,4,16)+b"data"+struct.pack("<I",len(d))+d)
if __name__=='__main__':
    for n,o,r in C:
        z,m,k,l=fit(n,o,r); np.save(S+'/v/fit_%s.npy'%n,z.astype('f4')); print('%-12s puncak %.2f %s | %s'%(n,m,k,l))
