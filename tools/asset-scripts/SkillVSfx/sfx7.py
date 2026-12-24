# one moment only (the bloom): every layer is ice; the weight comes from big real ice (blocks, frozen lake), one soft low thump under it
import sys; S,D=sys.argv[-2:]; src=open(S+'/sv/sfx2.py',encoding='utf8').read(); exec(src[:src.index('def ver(h)')]); q=open(S+'/sv/sfx.py',encoding='utf8').read(); exec(q[q.index('def lufs'):q.index('if __name__')]); q=open(S+'/sv/sfx3.py',encoding='utf8').read(); exec(q[q.index('def lead('):q.index('c=clip;')]); q=src; exec(q[q.index('def glue('):q.index('def soft(')])
O=D+'/SkillV/v7_mekar/'; c=clip; ICI='icicles_spell_whoosh__881'; A,B=2.9,6.5
import glob,os
F={os.path.basename(p)[:-4].split('__')[0]:os.path.basename(p)[:-4] for p in glob.glob(S+'/sv/n/*__*.npy')}
M=lambda n:F[n]
def bed(n,db,pre): # music cue already cut so its big chord lands on 4.1; keep only the chord, plus its own reversed tail as the pull into it
    x=np.load(S+'/v/fit_%s.npy'%n).astype(float); C['bed_'+n]=x; C['bedr_'+n]=x[int(4.12*SR):int(5.5*SR)]
    return [clip('bed_'+n,4.08,7.6,4.12,4.1,db,fo=1.6),clip('bedr_'+n,0,1.35,.0,4.03,db+pre,rev=True,fi=.7,fo=.02)]
low=lambda g:[c('749465',.2,2.8,.42,4.15,-15+g,.95,fo=1.5),c('drum_deep_impact__563',.13,1.6,.17,4.1,-15+g,hit=True,fo=.9)]
# big real ice: block on concrete, block struck, ice on ice, hole broken through a frozen lake
blok=lambda g:[c('406220',0,.9,.01,4.1,-9+g,.85,hit=True,fo=.4),pan(c('719169',0,1.5,.07,4.105,-10+g,.8,hit=True,fo=.7),-.3),pan(c('668786',0,.46,.03,4.1,-10+g,.8,hit=True,fo=.2),.3),c('209818',.95,3.8,1.05,4.1,-9+g,hit=True,fo=1.5)]
pecahan=lambda g:[pan(c('677718',7.7,9.6,7.88,4.13,-13+g,.8,hit=True,fo=.9),.4),pan(c('677716',9.95,11.5,10.08,4.2,-14+g,.78,hit=True,fo=.9),-.45),pan(c('719973',0,.9,.04,4.27,-15+g,.75,hit=True),.15)]
danau=lambda g:[pan(c('737896',10.85,13.4,11.04,4.45,-15+g,fi=.05,fo=1.2),.35),pan(c('737896',7.95,10.2,8.7,5.3,-17+g,.9,fi=.2,fo=.9),-.4)] # the lake itself sings: natural long tone, no music
tarik=[c(ICI,.4,1.1,1.03,4.03,-21,.9,fi=.3,fo=.02),c('209818',1.05,2.2,1.05,4.03,-22,rev=True,fi=.6,fo=.02)]
tumbuh=sum(([pan(c('glacial_spikes_08',.14,1.2,.52,t,db,r,hit=True,fo=.5),v)] for t,db,r,v in((3.42,-24,1.05,-.6),(3.66,-22,1,.6),(3.84,-20,.95,-.4),(3.95,-19,.9,.4))),[])
V=[('1','Gletser pecah','bongkahan es segede rumah patah, berat, retakannya jelas',tarik+low(0)+blok(0)+pecahan(0)+danau(0)+rain(4.4,6.2,10,-22,.5,.8,1)),
('2','Kristal raksasa nyembul','duri es muncul beruntun makin cepat, terus meledak jadi satu',tumbuh+low(-1)+blok(-3)+[c('ice_blast_04',.04,1.8,.18,4.1,-12,.8,hit=True,fo=.8),c('glacial_spikes_08',.14,1.8,.52,4.1,-9,.8,hit=True,fo=.8),c('frozen_wall_08',.35,2.45,1.1,4.6,-13,.8,fi=.1,fo=.9)]+[pan(c('719973',0,.6,.04,t,db,r,hit=True,fo=.2),v) for t,db,r,v in((4.36,-17,.8,-.6),(4.55,-18,.72,.6),(4.83,-20,.78,-.2),(5.2,-22,.7,.4))]+danau(-4)[:1]),
('3','Pilihan lu + es gede','Icicles Spell tetap di depan, ditopang bongkahan es dan danau beku',low(-1)+[lead(ICI,4.1,-9)]+blok(-4)+pecahan(-4)+danau(-3))]
def dark(y): # gentle tilt: less 3-10 kHz hiss, more 150-600 Hz body
    f=np.fft.rfftfreq(len(y),1/SR)[:,None]; g=2.0*np.exp(-(np.log2(np.maximum(f,1)/300)/1.1)**2)-3/(1+(4500/np.maximum(f,1))**3); G=10**(g/20)*np.sqrt(1-1/(1+(np.maximum(f,.1)/27)**6)); G[0]=0; return np.fft.irfft(np.fft.rfft(y,axis=0)*G,len(y),axis=0)
clipk=lambda y:np.where(abs(y)>.55,np.sign(y)*(.55+.4*np.tanh((abs(y)-.55)/.4)),y)
src=open(S+'/sv/beda.py',encoding='utf8').read(); exec(src[src.index('def rd('):src.index("for f in 'ab'")])
def out(k,y,isref=False):
    a,b=int((LEAD+A)*SR),int((LEAD+B)*SR); y=y[a:b].copy(); n=int(.35*SR); y[-n:]*=np.linspace(1,0,n)[:,None]; y[:900]*=np.linspace(0,1,900)[:,None]
    for _ in range(3): y=clipk(y*10**((-13-lufs(y))/20)) if not isref else y*10**((-13-lufs(y))/20)
    y*=min(1,.97/abs(y).max()); sv(k+'.wav',y); an(y,4.1-A,k); return lufs(y)
R=''
for k,n,d,p in V:
    y=mix(p); y=y+hall(y,1.8,-17); hu=np.interp(np.arange(N)/SR-LEAD,[4.035,4.05,4.088,4.098],[1,.02,.02,1])[:,None]; y=dark(y*hu); y*=10**((-15-lufs(y))/20); print('LUFS %.1f'%out(k,glue(y,-16,2.2)))
    R+='<li><b>%s</b><span>%s<small>%s</small></span><button data-f="%s.wav" data-t="%.2f">Putar</button></li>'%(k,n,d,k,LEAD+A)
h=open(D+'/SkillV/v2/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); js=h[h.index('<script>'):]
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a]+'<h1>Es meledak mekar</h1><p>Semua lapisannya es. Cuma satu momen dulu, volumenya disamain.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'+R+'</ul>'+js)
