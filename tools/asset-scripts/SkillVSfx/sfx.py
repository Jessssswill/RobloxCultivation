# skill V sound effects: three complete versions out of ready recordings, cut to the skill's clock
import numpy as np,struct,sys,json
S,D=sys.argv[-2:]; O=D+'/SkillV/pilih_sfx/'; SR=44100; LEAD=.8; N=int(10.4*SR); rng=np.random.default_rng(4)
C={}
def L(n):
    if n not in C: C[n]=np.load(S+'/sv/n/%s.npy'%n).astype(float)
    return C[n]
env=lambda x,w=.01:np.sqrt(np.convolve((x**2).mean(1),np.ones(int(w*SR))/int(w*SR),'same'))
def clip(n,a,b,mark,at,db,rate=1.,fi=.004,fo=.15,hit=False,rev=False,lp=None,hp=None):
    """piece a..b of recording n; its moment `mark` (file seconds) lands on skill second `at`; db = loudest 50 ms"""
    x=L(n); i=np.arange(a*SR,min(b*SR,len(x)-1),rate); x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1); m=(mark-a)/rate
    if hit: # land the attack, not the middle of the peak
        e=env(x,.003); j0,j1=max(0,int((m-.12)*SR)),int((m+.12)*SR); p=j0+int(e[j0:j1].argmax()); q=p
        while q>max(0,p-int(.05*SR)) and e[q]>e[p]*.3: q-=1
        m=q/SR
    if rev: x=x[::-1]; m=len(x)/SR-m
    if lp or hp:
        X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR)[:,None]
        if lp: X/=np.sqrt(1+(f/lp)**4)
        if hp: X*=np.sqrt(1-1/(1+(f/hp)**4))
        x=np.fft.irfft(X,len(x),axis=0)
    A,B=min(len(x)//2,int(fi*SR)),min(len(x)//2,int(fo*SR)); x[:A]*=np.sin(np.linspace(0,np.pi/2,A))[:,None]**2; x[-B:]*=np.cos(np.linspace(0,np.pi/2,B))[:,None]**2
    x*=10**(db/20)/env(x,.05).max(); return x,LEAD+at-m
def mix(parts,n=N):
    y=np.zeros((n,2))
    for x,t in parts:
        a=int(t*SR); s=max(0,-a); a=max(0,a); k=min(len(x)-s,n-a)
        if k>0: y[a:a+k]+=x[s:s+k]
    return y
def hall(y,sec,wet,lp=5000):
    n=int(sec*2*SR); t=np.arange(n)/SR; h=rng.normal(size=(n,2))*np.exp(-6.9*t/sec)[:,None]*np.clip(t/.02,0,1)[:,None]; H=np.fft.rfft(h,len(y)+n,axis=0); f=np.fft.rfftfreq(len(y)+n,1/SR)[:,None]; H*=1/np.sqrt(1+(f/lp)**4)*np.sqrt(1-1/(1+(f/180)**4))
    w=np.fft.irfft(np.fft.rfft(y,len(y)+n,axis=0)*H,len(y)+n,axis=0)[:len(y)]; return w*10**(wet/20)*np.sqrt((y**2).mean()/((w**2).mean()+1e-12))
bank=json.load(open(D+'/ComboEs/suara/bank.json'))
def ok(n,at,g):
    b=open(D+'/ComboEs/suara/%s.wav'%n,'rb').read(); i=b.index(b'data'); return np.frombuffer(b[i+8:i+8+(len(b)-i-8)//4*4],'<i2').reshape(-1,2)/32768.*10**(g/20),LEAD+at-bank[n]['at']
slash=lambda:[ok('swing_down',2.12,-2),ok('flesh_1',2.12,0)]
MOM=[('qi','Qi ngumpul',0,1.3),('usap','Bilah diusap',.4,1.9),('lesat','Melesat + tebas',1.75,3.2),('lompat','Lompat + tahan napas',2.7,4.06),('mekar','Es meledak mekar',3.95,5.6),('beku','Berlutut di dalam es',4.8,6.5),('pecah','Es pecah',6.3,8.6)]
V={}
V['A']=('Berat','bass dalam, es sebagai tekstur, paling dekat ke rasa Elden Ring',dict(
 qi=[clip('cinematic_whoosh_magic_gust__2343',.9,4.2,2.75,.45,-25,fi=.6,fo=1.2)],
 usap=[clip('395364',.2,1.6,1.22,1.4,-21,fo=.25)],
 lesat=[clip('flying_fast_swoosh__1469',.2,1.5,.54,1.98,-19)]+slash()+[clip('cinematic_whoosh_deep_impact__1143',.45,2.4,.56,2.12,-14,hit=True,fo=.9),clip('719973',0,.9,.04,2.42,-20,hit=True)],
 lompat=[clip('swirling_whoosh__1493',.75,2.05,1.97,3.8,-23,fi=.3,fo=.06),clip('cinematic_trailer_riser__790',1.1,2.55,2.54,4.0,-19,fi=.3,fo=.02)],
 mekar=[clip('space_impact__774',.03,4.5,.07,4.1,-8.5,.88,hit=True,fo=2),clip('677716',9.95,11.4,10.08,4.11,-15,hit=True,fo=.8),clip('880760',.05,2.3,.26,4.22,-20,fo=1)],
 beku=[clip('737896',10.7,12.6,11.04,5.05,-23,fo=.7,fi=.15),clip('strong_wild_wind_in_a_storm__2407',4,7.2,5.4,5.3,-34,fi=.8,fo=1)],
 pecah=[clip('764657',.45,.9,.8,6.5,-22,fo=.08),clip('677718',7.75,9.4,7.88,6.6,-13,hit=True,fo=.9),clip('cinematic_impact_waves__781',.05,3,.19,6.6,-13,hit=True,fo=1.8),clip('fantasy_explosion_and_debris__1684',.3,2.1,.85,6.95,-24,fo=1),clip('sword_blade_swish__1506',.2,1.2,.58,6.95,-24)]),(1.6,-15))
V['B']=('Es beneran','rekaman es danau dan es gantung jadi bintangnya, paling nyata',dict(
 qi=[clip('oga__freeze',.2,1.9,1.01,.7,-25,fi=.4,fo=.6)],
 usap=[clip('sword_slide_in_a_medieval_bar_fight__2760',.03,1.05,.48,.95,-21,.9,fo=.4)],
 lesat=[clip('sword_slash_swoosh__1476',.05,1.2,.33,1.98,-18)]+slash()+[clip('719169',0,1.2,.07,2.14,-15,.9,hit=True,fo=.6),clip('406220',0,.5,.01,2.42,-19,hit=True)],
 lompat=[clip('icicles_spell_whoosh__881',.3,1.5,1.03,3.6,-21,fi=.2,fo=.4)],
 mekar=[clip('209818',.95,4.2,1.05,4.1,-10,hit=True,fo=1.6),clip('drum_deep_impact__563',.13,2.6,.17,4.1,-11,.85,hit=True,fo=1.2),clip('677717',10.0,12.0,10.15,4.12,-14,hit=True,fo=1)],
 beku=[clip('677717',7.6,8.9,8.0,5.1,-29,.8,fo=.5,fi=.1),clip('737896',7.9,9.7,8.7,5.5,-26,fi=.3,fo=.6)],
 pecah=[clip('329744',4.9,6.4,5.02,6.6,-13,hit=True,fo=.8),clip('677716',5.6,8.6,6.3,6.85,-20,fi=.1,fo=1.6),clip('719973',0,.9,.04,6.6,-14,.8,hit=True),clip('drum_deep_impact__563',.13,1.8,.17,6.6,-15,hit=True,fo=1),clip('sword_blade_swish__1506',.2,1.2,.58,6.95,-25)]),(1.2,-18))
V['C']=('Donghua','dengung gong rendah ala singing bowl, gema panjang, paling megah',dict(
 qi=[clip('sfx100__gong_02',0,1.18,.08,.05,-23,.45,hit=True,fo=1.4),clip('886823',.05,2.0,.36,.3,-30,.8,fi=.3,fo=.9)],
 usap=[clip('581594',.28,1.9,.47,.6,-21,.7,fo=1),clip('sfx100__gong_01',0,1.4,.03,1.42,-27,.6,hit=True,fo=.9)],
 lesat=[clip('meteor_whoosh__3024',.05,1.6,.33,1.95,-18,1.2,fo=.6)]+slash()+[clip('sfx100__gong_02',0,1.18,.08,2.12,-21,.5,hit=True,fo=1.3),clip('719973',0,.9,.04,2.42,-21,hit=True)],
 lompat=[clip('sfx100__gong_01',.02,.8,.03,4.0,-23,.6,rev=True,fi=.5,fo=.012),clip('magic_spell_mystery_whoosh__2345',.6,2.3,1.82,3.8,-24,fi=.3,fo=.05)],
 mekar=[clip('space_impact__774',.03,3,.07,4.1,-10,.75,hit=True,fo=2),clip('epic_impact_afar_explosion__2782',.0,2.2,.02,4.1,-15,.92,fo=2),clip('sfx100__gong_02',0,1.18,.08,4.1,-19,.4,hit=True,fo=1.6),clip('677718',7.75,9.6,7.88,4.12,-15,hit=True,fo=1),clip('icespells__coldsnap',0,1.6,.01,4.35,-26,fo=.8)],
 beku=[clip('sfx100__gong_01',.02,1.4,.03,4.95,-27,.4,fi=.4,fo=1.6),clip('677716',2.2,3.7,2.9,5.5,-31,.8,fi=.2,fo=.6)],
 pecah=[clip('608685',0,1.2,.04,6.6,-13,hit=True,fo=.6),clip('677717',10.0,12.3,10.15,6.62,-14,hit=True,fo=1.3),clip('sfx100__gong_02',0,1.18,.08,6.6,-21,.5,hit=True,fo=1.4),clip('quick_magic_sword_slice__2793',.05,1.6,.22,6.95,-26,fo=.8)]),(2.4,-15))
def lufs(x):
    q=np.fft.rfftfreq(len(x),1/SR); K=1/np.sqrt(1+(38/np.maximum(q,1))**4)*10**(4/20*(1/(1+(1500/np.maximum(q,1))**2))); k=np.fft.irfft(np.fft.rfft(x,axis=0)*K[:,None],len(x),axis=0); w=int(.4*SR); g=np.array([(k[i:i+w]**2).mean(0).sum() for i in range(0,len(k)-w,w//4)]); g=g[g>1e-7]; g=g[g>g.mean()*.1]; return -.691+10*np.log10(g.mean())
lim=lambda y:np.where(abs(y)>.6,np.sign(y)*(.6+.35*np.tanh((abs(y)-.6)/.35)),y)
def sv(p,x): d=np.round(np.clip(x,-1,1)*32767).astype('<i2').tobytes(); open(O+p,'wb').write(b"RIFF"+struct.pack("<I",36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,SR,SR*4,4,16)+b"data"+struct.pack("<I",len(d))+d)
if __name__=='__main__':
    R='';T={m[0]:'' for m in MOM}
    for k,(nm,ds,M,(sec,wet)) in V.items():
        st={m:mix(p) for m,p in M.items()}; hush=np.ones(N); a,b=int((LEAD+4.015)*SR),int((LEAD+4.092)*SR) # a breath of silence right before the bloom
        hush[a:b]=.06; hush=np.convolve(hush,np.ones(220)/220,'same'); hush[b-60:]=1
        st={m:(y if m in('mekar','beku','pecah') else y*hush[:,None]) for m,y in st.items()}
        wet_={m:hall(y,sec,wet if m in('mekar','beku','pecah') else wet-5) for m,y in st.items()}; full=sum(st.values())+sum(wet_.values()); g=10**((-17-lufs(full))/20); y=lim(full*g); f=int(1.2*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
        sv(k+'.wav',y); e=20*np.log10(env(y,.05)+1e-5); at=lambda t:e[int((LEAD+t-.02)*SR):int((LEAD+t+.15)*SR)].max()
        n1=lambda t:(lambda s:1000*(int(np.argmax(np.diff(env(s,.004)[int((LEAD+t-.08)*SR):int((LEAD+t+.12)*SR)][::44])))*44/SR-.08))(y)
        print(k,nm,'gain %+.1f LUFS %.1f puncak %.2f klip %d'%(20*np.log10(g),lufs(y),abs(y).max(),(abs(y)>=.999).sum()),'| '+' '.join('%s %.0f'%(n,at(t)) for n,t in(('qi',.4),('usap',1.3),('lesat',1.95),('tebas',2.12),('tahan',3.85),('sunyi',4.0),('mekar',4.1),('beku',5.5),('pecah',6.6),('ekor',8.2))),'| serang tebas %+.0f mekar %+.0f pecah %+.0f ms'%(n1(2.12),n1(4.1),n1(6.6)))
        R+='<li><b>%s</b><span>%s<small>%s</small></span><button data-f="%s.wav" data-t="0">Putar</button></li>'%(k,nm,ds,k)
        for m,_,a,b in MOM:
            z=lim((st[m]+wet_[m])*g)[int((LEAD+a)*SR):int((LEAD+b)*SR)].copy(); q=int(.25*SR); z[-q:]*=np.linspace(1,0,q)[:,None]; z[:220]*=np.linspace(0,1,220)[:,None]; sv('%s_%s.wav'%(k,m),z); T[m]+='<button data-f="%s_%s.wav" data-t="%.2f">%s</button>'%(k,m,LEAD+a,k)
    H=''.join('<li><span>%s</span>%s</li>'%(n,T[m]) for m,n,_,_ in MOM)
    open(O+'DENGERIN.html','w',encoding='utf8').write('''<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Pilih sound effect skill V</title><style>body{background:#0e1622;color:#e6edf5;font:17px system-ui;max-width:860px;margin:24px auto;padding:0 16px}h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:22px 0 0}p{color:#9fb2c8;margin:0 0 14px}video{width:100%;display:block;background:#000;border-radius:6px}ul{list-style:none;padding:0;margin:10px 0}li{display:flex;gap:10px;align-items:center;padding:9px 0;border-top:1px solid #22324a}li b{width:28px;font-size:20px;color:#7cc4ff}span{flex:1}small{display:block;color:#8296ad;font-size:13px}button{background:#1d3350;color:#e6edf5;border:0;border-radius:6px;padding:11px 18px;font:inherit;font-size:15px;cursor:pointer}button:hover{background:#28466d}button.on{background:#2f7fc4}</style><h1>Sound effect skill V</h1><p>Tanpa musik. Dengerin tiga versinya dulu, pakai headset kalau ada.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'''+R+'''</ul><h2>Per momen, kalau mau dicampur</h2><p>Contoh jawaban: "usap A, mekar C, pecah B".</p><ul>'''+H+'''</ul><script>
const v=document.querySelector('video'),B=[...document.querySelectorAll('button')];let a=null,cur=null,t0=0;
const stop=()=>{if(a){a.pause();a=null}v.pause();B.forEach(b=>b.classList.remove('on'));cur=null};
B.forEach(b=>b.onclick=async()=>{const again=cur===b;stop();if(again)return;cur=b;b.classList.add('on');t0=+b.dataset.t;const n=a=new Audio(b.dataset.f);n.preload='auto';v.currentTime=t0;await new Promise(r=>{n.oncanplaythrough=r;n.onerror=r;n.load()});if(a!==n)return;n.onended=stop;await Promise.all([n.play(),v.play()]);});
setInterval(()=>{if(a&&!a.paused&&!v.ended&&Math.abs(v.currentTime-t0-a.currentTime)>.05)v.currentTime=t0+a.currentTime},400);
</script></html>''')
