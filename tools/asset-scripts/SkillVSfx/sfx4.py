# skill V v3: will's four picks (5, 10, 19, 28) stay the lead; few quiet supports, each one its own stem he can switch off
import sys,base64; S,D=sys.argv[-2:]; src=open(S+'/sv/sfx2.py',encoding='utf8').read(); exec(src[:src.index('def ver(h)')]); O=D+'/SkillV/v4/'; q=open(S+'/sv/sfx.py',encoding='utf8').read(); exec(q[q.index('def lufs'):q.index('if __name__')])
def lead(n,at,db): # same placement as on the picking page: loudest 50 ms on the moment
    x=L(n)[:5*SR].copy(); e=env(x,.05); p=e.argmax()/SR; w=min(len(x)//3,int(.2*SR)); x[-w:]*=np.linspace(1,0,w)[:,None]; return x*10**(db/20)/e.max(),LEAD+at-p
def sweep(p,a,b): x,t=p; v=np.linspace(a,b,len(x)); return x.mean(1)[:,None]*np.stack([np.cos((v+1)*np.pi/4),np.sin((v+1)*np.pi/4)],1)*1.3,t
c=clip; ISI='Ice Spell Impact 1'; SH='shatter_shot_explosion__1693'; ICI='icicles_spell_whoosh__881'
crack=[]
for t in (4.62,4.81,5.19,5.27,5.74,6.02,6.31,6.40): crack+=rain(t,t+.01,1,-24,.65,1.0,1)
P=[('utama','Pilihan lu (5, 10, 19)',[lead('ice_blade_08',1.3,-16),lead('sword_slash_swoosh__1476',2.12,-11),lead(ICI,4.1,-8)]),
('p28','',[lead(ISI,6.6,-9.5)]),('p26','',[lead(SH,6.6,-9.5)]),('p2628','',[lead(SH,6.6,-10.5),lead(ISI,6.6,-14)]),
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
for k in st: st[k]=st[k]*(1.5 if k not in('utama','daging','bass','p28','p26','p2628') else 1)
ALT=('p28','p26','p2628'); full=sum(v for k,v in st.items() if k not in ALT)+st['p2628']; g=10**((-15-lufs(full))/20); pk=abs(full*g).max(); g*=min(1,.93/pk); y=full*g
f=int(.6*SR)
for k in st: st[k]*=g; st[k][-f:]*=np.linspace(1,0,f)[:,None]
base=sum(v for k,v in st.items() if k not in ALT)
for k in ALT:
    y=base+st[k]; e=env(st[k],.05); a=int((LEAD+6.6)*SR); z=st[k][a:a+int(.6*SR)].mean(1); F=abs(np.fft.rfft(z*np.hanning(len(z))))**2; q=np.fft.rfftfreq(len(z),1/SR); m=[100*F[(q>=u)&(q<w)].sum()/F.sum() for u,w in((20,120),(120,400),(400,2000),(2000,6000),(6000,2e4))]
    print(k,'LUFS %.1f puncak %.2f klip %d'%(lufs(y),abs(y).max(),(abs(y)>=.999).sum()),'isi '+' '.join('%.0f'%v for v in m),'level -.3s/0/+.3/+.8/+1.3:',' '.join('%.0f'%(20*np.log10(e[int((LEAD+6.6+d)*SR)]+1e-5)) for d in(-.3,.01,.3,.8,1.3)))
b64={}
for k in st: sv('lapis_%s.wav'%k,st[k]); b64[k]=base64.b64encode(open(O+'lapis_%s.wav'%k,'rb').read()).decode()
h=open(D+'/SkillV/pilih_satuan/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>')
rows=''.join('<li><span>%s</span><label><input type="checkbox" checked value="%s"> nyala</label></li>'%(n,k) for k,n,_ in P if n)
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a].replace('Pilih sound effect skill V','Skill V, pilihan lu + pendukung')+'''<h1>Bagian pecah: 28, 26, atau gabungan?</h1><p>Tiga tombol pertama muter mulai dari sebelum pecah, jadi cepet bandinginnya.</p><div class="top"><video src="skillv.mp4" muted playsinline preload="auto"></video><p><button class="q" data-p="p28">28</button> <button class="q" data-p="p26">26</button> <button class="q" data-p="p2628">26 + 28</button> &nbsp; <button id="le">Full dari awal</button> <button id="po">Full polos</button> <button id="st">Stop</button></p><p>Pecah yang dipakai: <b id="w">28</b></p><p>Yang mati: <b id="p">nggak ada</b></p></div><ul>'''+rows+'''</ul><script>
const DATA='''+json.dumps(b64)+''';
const v=document.querySelector('video'),I=[...document.querySelectorAll('input')],P=document.querySelector('#p'),$=i=>document.getElementById(i);let ctx,buf={},gain={},src=[],pick='p28';const Q=[...document.querySelectorAll('.q')];
const apply=()=>{I.forEach(i=>{if(gain[i.value])gain[i.value].gain.setTargetAtTime(i.checked?1:0,ctx.currentTime,.01)});['p28','p26','p2628'].forEach(k=>gain[k]&&gain[k].gain.setTargetAtTime(k==pick?1:0,ctx.currentTime,.005));$('w').textContent={p28:'28',p26:'26',p2628:'26 + 28'}[pick];P.textContent=I.filter(i=>!i.checked).map(i=>i.closest('li').querySelector('span').textContent).join(', ')||'nggak ada'};
I.forEach(i=>i.onchange=apply);
const init=async()=>{if(ctx)return;ctx=new AudioContext();for(const k in DATA){const b=Uint8Array.from(atob(DATA[k]),c=>c.charCodeAt(0));buf[k]=await ctx.decodeAudioData(b.buffer);gain[k]=ctx.createGain();gain[k].connect(ctx.destination)}};
const stop=()=>{src.forEach(s=>{try{s.stop()}catch(e){}});src=[];v.pause();$('po').className=$('le').className='';Q.forEach(b=>b.classList.remove('on'))};
const play=async(b,all,t0=0)=>{stop();await init();await ctx.resume();if(all!==null)I.forEach(i=>i.checked=all||i.value=='utama'||i.value=='daging');apply();(b.classList?b:$(b)).classList.add('on');
if(Math.abs(v.currentTime-t0)>.001){const s=new Promise(r=>v.addEventListener('seeked',r,{once:true}));v.currentTime=t0;await s}
const go=new Promise(r=>v.addEventListener('playing',r,{once:true}));v.play();await go;const t=ctx.currentTime+.02;for(const k in buf){const s=ctx.createBufferSource();s.buffer=buf[k];s.connect(gain[k]);s.start(t,v.currentTime+.02+(ctx.outputLatency||0));src.push(s)}window.T0=t-v.currentTime-.02};
Q.forEach(b=>b.onclick=()=>{pick=b.dataset.p;play(b,null,6.2)});$('po').onclick=()=>play('po',false);$('le').onclick=()=>play('le',true);$('st').onclick=stop;v.onended=stop;
</script></html>''')
