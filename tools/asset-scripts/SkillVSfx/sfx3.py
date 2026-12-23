# skill V v3: will's four picks (5, 10, 19, 28) stay the lead; few quiet supports, each one its own stem he can switch off
import sys,base64; S,D=sys.argv[-2:]; src=open(S+'/sv/sfx2.py',encoding='utf8').read(); exec(src[:src.index('def ver(h)')]); O=D+'/SkillV/v3/'; q=open(S+'/sv/sfx.py',encoding='utf8').read(); exec(q[q.index('def lufs'):q.index('if __name__')])
def lead(n,at,db): # same placement as on the picking page: loudest 50 ms on the moment
    x=L(n)[:5*SR].copy(); e=env(x,.05); p=e.argmax()/SR; w=min(len(x)//3,int(.2*SR)); x[-w:]*=np.linspace(1,0,w)[:,None]; return x*10**(db/20)/e.max(),LEAD+at-p
def sweep(p,a,b): x,t=p; v=np.linspace(a,b,len(x)); return x.mean(1)[:,None]*np.stack([np.cos((v+1)*np.pi/4),np.sin((v+1)*np.pi/4)],1)*1.3,t
c=clip; ISI='Ice Spell Impact 1'; ICI='icicles_spell_whoosh__881'
crack=[]
for t in (4.62,4.81,5.19,5.27,5.74,6.02,6.31,6.40): crack+=rain(t,t+.01,1,-24,.65,1.0,1)
P=[('utama','Pilihan lu (5, 10, 19, 28)',[lead('ice_blade_08',1.3,-16),lead('sword_slash_swoosh__1476',2.12,-11),lead(ICI,4.1,-8),lead(ISI,6.6,-9.5)]),
('daging','Bacokan kena musuh (yang udah disetujui)',[ok('flesh_1',2.12,-1)]),
('qi','Qi ngumpul di awal',[c('Ice_casting_55',.1,1.4,.43,.4,-24,.9,fo=.5),c('freezing_gush_08',.2,2.4,.94,.6,-30,.9,fi=.4,fo=1)]),
('gerak','Angin pas melesat dan lompat',[pan(c('ice_whoosh_09',.35,1.6,.93,1.93,-21,.9,fo=.4),-.5),sweep(c('flying_fast_swoosh__1469',.25,1.4,.54,3.45,-21,.8,fo=.4),-.6,.6)]),
('sedot','Kesedot sebelum mekar dan pecah',[c(ICI,1.03,2.0,1.03,4.0,-20,rev=True,fi=.45,fo=.03),c(ISI,.49,1.15,.49,6.52,-21,rev=True,fi=.4,fo=.03)]),
('bass','Bass pendek di hantaman',[c('755054',.1,1.2,.21,2.12,-19,hit=True,fo=.7),c('749465',.2,2.6,.42,4.12,-12.5,.95,fo=1.5),c('755054',.1,1.6,.21,6.6,-14,.9,hit=True,fo=.8)]),
('rambat','Es merambat kiri ke kanan',[c('glacial_spikes_08',.14,1.6,.52,2.43,-20,hit=True,fo=.7),sweep(c('frozen_wall_08',.35,2.45,1.1,4.75,-19,.95,fi=.15,fo=.8),-.8,.8)]),
('retak','Berderak pas berlutut',crack+[c('764657',.45,.95,.8,6.33,-23,fo=.1),c('737896',10.9,12.4,11.04,5.45,-26,fi=.2,fo=.7)]),
('serpih','Serpihan jatuh sesudah pecah',rain(6.78,8.7,30,-19,.7,1.3,1.7))]
st={k:mix(p) for k,_,p in P}
for k in('sedot','serpih','retak','rambat'): st[k]+=hall(st[k],1.6,-13)
for k in st: st[k]=st[k]*(1.5 if k not in('utama','daging','bass') else 1)
full=sum(st.values()); g=10**((-15-lufs(full))/20); pk=abs(full*g).max(); g*=min(1,.93/pk); y=full*g
f=int(.6*SR)
for k in st: st[k]*=g; st[k][-f:]*=np.linspace(1,0,f)[:,None]
sv('lengkap.wav',y); sv('polos.wav',st['utama']+st['daging'])
lv=lambda x,t,w=.12:20*np.log10(env(x,.05)[int((LEAD+t-w)*SR):int((LEAD+t+w)*SR)].max()+1e-5)
print('LUFS %.1f puncak %.2f klip %d'%(lufs(y),abs(y).max(),(abs(y)>=.999).sum()))
sup=sum(v for k,v in st.items() if k not in('utama','daging')); nob=sup-st['bass']
for n,t in(('usap',1.3),('tebas',2.12),('mekar',4.1),('pecah',6.6)): print('%-6s utama %.0f pendukung tanpa bass %.0f bass %.0f'%(n,lv(st['utama'],t),lv(nob,t),lv(st['bass'],t)))
print('sela:',' '.join('%.1fs %.0f'%(t,lv(y,t)) for t in(.4,3.0,3.45,5.0,5.5,6.1,7.4,8.3)))
b64={}
for k in st: sv('lapis_%s.wav'%k,st[k]); b64[k]=base64.b64encode(open(O+'lapis_%s.wav'%k,'rb').read()).decode()
h=open(D+'/SkillV/pilih_satuan/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>')
rows=''.join('<li><span>%s</span><label><input type="checkbox" checked value="%s"> nyala</label></li>'%(n,k) for k,n,_ in P)
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a].replace('Pilih sound effect skill V','Skill V, pilihan lu + pendukung')+'''<h1>Pilihan lu + pendukung</h1><p>Bandingin dua tombol ini dulu. Di bawah, tiap lapisan bisa dimatiin, langsung kedengeran walau lagi diputar.</p><div class="top"><video src="skillv.mp4" muted playsinline preload="auto"></video><p><button id="po">Polos</button> <button id="le">Pakai pendukung</button> <button id="st">Stop</button></p><p>Yang mati: <b id="p">nggak ada</b></p></div><ul>'''+rows+'''</ul><script>
const DATA='''+json.dumps(b64)+''';
const v=document.querySelector('video'),I=[...document.querySelectorAll('input')],P=document.querySelector('#p'),$=i=>document.getElementById(i);let ctx,buf={},gain={},src=[],mode='';
const apply=()=>{I.forEach(i=>{if(gain[i.value])gain[i.value].gain.setTargetAtTime(i.checked?1:0,ctx.currentTime,.01)});P.textContent=I.filter(i=>!i.checked).map(i=>i.closest('li').querySelector('span').textContent).join(', ')||'nggak ada'};
I.forEach(i=>i.onchange=apply);
const init=async()=>{if(ctx)return;ctx=new AudioContext();for(const k in DATA){const b=Uint8Array.from(atob(DATA[k]),c=>c.charCodeAt(0));buf[k]=await ctx.decodeAudioData(b.buffer);gain[k]=ctx.createGain();gain[k].connect(ctx.destination)}};
const stop=()=>{src.forEach(s=>{try{s.stop()}catch(e){}});src=[];v.pause();$('po').className=$('le').className=''};
const play=async(b,all)=>{stop();await init();await ctx.resume();I.forEach(i=>i.checked=all||i.value=='utama'||i.value=='daging');apply();$(b).className='on';
if(v.currentTime>.001){const s=new Promise(r=>v.addEventListener('seeked',r,{once:true}));v.currentTime=0;await s}
const go=new Promise(r=>v.addEventListener('playing',r,{once:true}));v.play();await go;const t=ctx.currentTime+.02;for(const k in buf){const s=ctx.createBufferSource();s.buffer=buf[k];s.connect(gain[k]);s.start(t,v.currentTime+.02+(ctx.outputLatency||0));src.push(s)}window.T0=t-v.currentTime-.02};
$('po').onclick=()=>play('po',false);$('le').onclick=()=>play('le',true);$('st').onclick=stop;v.onended=()=>{$('po').className=$('le').className=''};
</script></html>''')
