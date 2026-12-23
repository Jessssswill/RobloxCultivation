import sys; S,D=sys.argv[-2:]; exec(open(S+'/v/fit.py',encoding='utf8').read().split("if __name__")[0]); O=D+'/SkillV/pilih_musik/'
N=int(LEN*SR); L=lambda n:np.load(S+'/v/%s.npy'%n)
def put(y,x,at,g):
    a=int(at*SR); s=max(0,-a); a=max(0,a); n=min(len(x)-s,len(y)-a); y[a:a+n]+=x[s:s+n]*10**(g/20)
def rs(x,r): i=np.arange(int(len(x)/r))*r; return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def fade(x,a,b): x=x.copy(); A,B=int(a*SR),int(b*SR); x[:A]*=np.linspace(0,1,A)[:,None]; x[-B:]*=np.cos(np.linspace(0,np.pi/2,B))[:,None]**2; return x
# 1 = own arrangement: real guzheng, drop, drum on the slash, reversed swell, bloom, guzheng alone in the kneel, last hit
imp=np.load(S+'/v/fit_imperial.npy').astype(float); gz=rs(L('396868'),2**(-.6/12)); g=2**(-.6/12)
m=(gz**2).mean(1); e=np.sqrt(np.convolve(m,np.ones(441)/441,'same')); on=lambda a:a+int(np.argmax(e[a:]>e[a:a+5*SR].max()*.12))
a=on(int(1.0/g*SR)); print('guzheng mulai %.2f'%(a/SR)); y=np.zeros((N,2)); hit=imp[int(4.09*SR):int(6.4*SR)]
G=gz/np.sqrt(m[a:a+4*SR].mean())*10**(-24/20)
put(y,fade(G[a:a+int(1.62*SR)],.002,.25),.5,0); put(y,fade(hit[:int(1.5*SR)],.002,1.1),2.11,-6); put(y,fade(G[a+int(1.62*SR):a+int(3.1*SR)],.03,.35),2.35,-3)
put(y,fade(hit[:int(.95*SR)][::-1],.7,.012),3.12,-7)
b=imp.copy(); b[:int(4.085*SR)]=0; put(y,b,0,0); c=on(a+int(3.2*SR)); put(y,fade(G[c:c+int(1.9*SR)],.002,.5),4.75,0)
y*=10**((-19-lufs(y))/20); y=np.where(abs(y)>.7,np.sign(y)*(.7+.25*np.tanh((abs(y)-.7)/.25)),y)
A=[(y,'Racikan gua: guzheng asli + Imperial China','Guzheng dari Pufermufin, orkestra dari Shane Ivers')]
for n,t,s in [('imperial','Imperial China Cinematic (asli)','Shane Ivers, CC BY 4.0, wajib credit'),('664200','Karst Mountains','neolein, CC0'),('573972','A Ride Through Chinese Valley','neolein, CC0'),('serpents','Ancient Power of Serpents','Kevin MacLeod, CC0'),('siberian','Siberian Intro','OpenGameArt, CC0'),('transform','Epic Transformation','OpenGameArt, CC0'),('relic','The Relic Under the Ice','OpenGameArt, CC0')]: A.append((np.load(S+'/v/fit_%s.npy'%n).astype(float),t,s))
bank=json.load(open(D+'/ComboEs/suara/bank.json'))
def rw(p): b=open(p,'rb').read(); i=b.index(b'data'); return np.frombuffer(b[i+8:i+8+(len(b)-i-8)//4*4],'<i2').reshape(-1,2)/32768.
R=''
for i,(x,t,s) in enumerate(A,1):
    z=np.zeros((int(10.4*SR),2)); put(z,x,.8,0); 
    for n,gn in(('swing_down',-3),('flesh_1',1)): put(z,rw(D+'/ComboEs/suara/%s.wav'%n),.8+2.12-bank[n]['at'],gn)
    pk=abs(z).max(); z*=min(1,.97/pk); sv(O+'%02d.wav'%i,z)
    lv=lambda a,b:20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6); print(i,t,'LUFS %.1f puncak %.2f klip %d'%(lufs(x),pk,(abs(z)>=.999).sum()),'| usap %.0f tebas %.0f lompat %.0f mekar %.0f lutut %.0f pecah %.0f ekor %.0f'%(lv(.55,1.9),lv(2.1,2.8),lv(3.3,4),lv(4.1,5.1),lv(5.1,6.5),lv(6.6,7.5),lv(8.5,9.5)))
    R+='<li><b>%d</b><span>%s<small>%s</small></span><button data-f="%02d.wav">Putar</button></li>'%(i,t,s,i)
open(O+'DENGERIN.html','w',encoding='utf8').write('''<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Pilih musik skill V</title><style>body{background:#0e1622;color:#e6edf5;font:17px system-ui;max-width:860px;margin:24px auto;padding:0 16px}h1{font-size:24px;margin:0 0 4px}p{color:#9fb2c8;margin:0 0 14px}video{width:100%;display:block;background:#000;border-radius:6px;position:sticky;top:0}ul{list-style:none;padding:0;margin:12px 0}li{display:flex;gap:10px;align-items:center;padding:9px 0;border-top:1px solid #22324a}li b{width:28px;font-size:20px;color:#7cc4ff}span{flex:1}small{display:block;color:#8296ad;font-size:13px}button{background:#1d3350;color:#e6edf5;border:0;border-radius:6px;padding:11px 18px;font:inherit;font-size:15px;cursor:pointer}button:hover{background:#28466d}button.on{background:#2f7fc4}</style><h1>Pilih musik skill V</h1><p>Klik Putar, videonya jalan bareng musiknya. Suara tebasannya yang udah lu setujui. Bilang nomor yang paling mewah.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'''+R+'''</ul><script>
const v=document.querySelector('video'),B=[...document.querySelectorAll('button')];let a=null,cur=null;
const stop=()=>{if(a){a.pause();a=null}v.pause();B.forEach(b=>{b.className='';b.textContent='Putar'});cur=null};
B.forEach(b=>b.onclick=async()=>{const again=cur===b;stop();if(again)return;cur=b;b.className='on';b.textContent='Stop';const n=a=new Audio(b.dataset.f);n.preload='auto';v.currentTime=0;await new Promise(r=>{n.oncanplaythrough=r;n.onerror=r;n.load()});if(a!==n)return;n.onended=stop;await Promise.all([n.play(),v.play()]);});
setInterval(()=>{if(a&&!a.paused&&!v.ended&&Math.abs(v.currentTime-a.currentTime)>.05)v.currentTime=a.currentTime},400);
</script></html>''')
