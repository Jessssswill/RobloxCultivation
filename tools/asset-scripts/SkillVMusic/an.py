import aud,sys,glob,os,numpy as np
S=sys.argv[-1]; SR=44100; H=441
def rd(p):
    s=aud.Sound(p); x=np.array(s.resample(SR,2).data() if s.specs[0]!=SR else s.data()); return (np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]).astype('f4')
W=2048; fr=np.fft.rfftfreq(W,1/SR); win=np.hanning(W)
for p in sorted(glob.glob(S+'/dl/v/mus/*.*')+glob.glob(S+'/dl/v/fs/*.mp3')):
    n=os.path.basename(p).split('.')[0]
    try: x=rd(p)
    except Exception as e: print(n,'GAGAL',e); continue
    np.save(S+'/v/%s.npy'%n,x); m=x.mean(1); idx=np.arange(0,len(m)-W,H); M=np.abs(np.fft.rfft(m[idx[:,None]+np.arange(W)]*win,axis=1))
    lg=np.log1p(M*20); fl=np.maximum(lg[2:]-lg[:-2],0); lo=fl[:,(fr<180)].mean(1); al=fl.mean(1); on=np.r_[0,0,lo/lo.std()+1.2*al/al.std()]
    pw=(M**2).sum(1); E=np.convolve(pw,np.ones(40)/40,'same'); bass=(M[:,fr<150]**2).sum()/pw.sum(); T=len(on); best=[]
    pk=lambda t: np.max(on[np.clip(np.round(t).astype(int)[:,None]+np.arange(-3,4),0,T-1)],1)
    cs=np.r_[0,np.cumsum(pw)]
    for r in np.arange(.93,1.075,.01):
        o=np.arange(0,max(1,T-int(9.2*100*r)),2.); q=lambda t:o+t*100*r
        avg=lambda a,b:(cs[np.clip(q(b).astype(int),0,T)]-cs[np.clip(q(a).astype(int),0,T)])/((b-a)*100*r)
        rise=np.log10((avg(4.1,5.6)+1e-9)/(avg(3.3,4.05)+1e-9)); build=np.log10((avg(4.1,6.6)+1e-9)/(avg(0,1.9)+1e-9))
        sc=1.6*pk(q(4.1))+1.0*pk(q(6.6))+.8*np.maximum(pk(q(2.12)),pk(q(2.4)))+.4*pk(q(1.9))+2.5*np.clip(rise,-1,1.2)+1.5*np.clip(build,-1,1.2)+1.2*np.log10((avg(4.1,6.6)+1e-9)/pw.mean())
        for i in np.argsort(-sc)[:3]: best.append((sc[i],o[i]/100,r,rise[i],build[i]))
    best.sort(reverse=True); u=[]
    for b in best:
        if all(abs(b[1]-c[1])>3 for c in u): u.append(b)
        if len(u)==3: break
    print('%-12s %6.1fs bass %.2f | '%(n,len(x)/SR,bass)+' | '.join('%.1f @%.1f x%.2f naik%.1f bangun%.1f'%b for b in u))
