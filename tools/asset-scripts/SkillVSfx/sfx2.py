# skill V sound effects v2: dense layers from game-ready ice packs, measured against the TikTok reference will gave
import sys; S,D=sys.argv[-2:]; exec(open(S+'/sv/sfx.py',encoding='utf8').read().split("bank=json")[0]); O=D+'/SkillV/v2/'
def env(x,w=.01):
    c=np.r_[0,np.cumsum((x**2).mean(1))]; k=int(w*SR)//2; i=np.arange(len(x)); return np.sqrt(np.maximum(c[np.minimum(i+k,len(x))]-c[np.maximum(i-k,0)],0)/(2*k))
exec("bank=json"+open(S+'/sv/sfx.py',encoding='utf8').read().split("bank=json")[1].split("slash=")[0])
pan=lambda p,v:(p[0]*np.array([np.cos((v+1)*np.pi/4),np.sin((v+1)*np.pi/4)])*1.25,p[1])
# single ice chips cut from the real recordings, thrown around the stereo field
def chips():
    R=[]
    for n in('677716','677717','677718','329744','719973'):
        x=L(n); e=env(x,.006); th=np.percentile(e,97); i=0
        while i<len(x)-int(.4*SR):
            if e[i]>th and e[i]>4*e[max(0,i-int(.03*SR))]: R.append(x[max(0,i-60):i+int(.32*SR)]); i+=int(.25*SR)
            else: i+=110
    return R
CH=chips(); print('serpihan',len(CH))
def rain(t0,t1,n,db,lo=.8,hi=1.5,curve=2.):
    P=[]
    for k in range(n):
        x=CH[rng.integers(len(CH))]; r=rng.uniform(lo,hi); i=np.arange(0,len(x)-1,r); x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1); u=rng.random()**curve; w=int(len(x)*.7); x=x*np.r_[np.ones(len(x)-w),np.linspace(1,0,w)**2][:,None]
        P.append(pan((x/env(x,.02).max()*10**((db-9*u-rng.uniform(0,5))/20),LEAD+t0+u*(t1-t0)),rng.uniform(-.8,.8)))
    return P
def ver(h): # h = 0 sharp anime, 1 heavy
    r=1-.14*h; b=2*h; s=-2.5*h; c=clip
    return dict(
     qi=[c('Ice_casting_55',.1,1.5,.43,.4,-17+b,r,fo=.5),c('freezing_gush_08',.2,2.6,.94,.55,-22,r,fi=.3,fo=1),pan(c('frozen_armor_10',.15,1.6,.82,.5,-27+s,fo=.6),.4)]+rain(.1,1.2,14,-31,1,1.8,1),
     usap=[c('395364',.2,1.5,1.22,1.36,-18+s,r,fo=.2),c('ice_whoosh_22',.15,1.7,.72,1.05,-22+s,r,fi=.1,fo=.5),c('ice_blade_08',.1,1.3,.47,1.43,-17+s,r,hit=True,fo=.7),c('Ice_casting_58',.1,1.2,.31,1.42,-18+b,r,fo=.5)]+rain(.7,1.6,12,-30,1.1,1.9,1),
     lesat=[c('ice_teleport_in_04',.1,.9,.38,1.88,-17,r,fi=.05,fo=.2),pan(c('ice_whoosh_09',.35,1.9,.93,1.97,-14,r,fo=.5),-.35),pan(c('flying_fast_swoosh__1469',.25,1.4,.54,2.0,-14,r,fo=.4),.35),c('meteor_whoosh__3024',.05,1.3,.33,1.96,-16+b,1.1*r,fo=.5),
        ok('swing_down',2.12,1),ok('flesh_1',2.12,3),c('ice_blade_09',.45,2.4,1.16,2.12,-12+s,r,hit=True,fo=.8),c('755054',.1,1.7,.21,2.12,-11+b,r,hit=True,fo=.8),c('samurai_sword_impact__2789',.03,.8,.19,2.12,-16,r,hit=True,fo=.4),
        c('glacial_spikes_08',.12,1.8,.52,2.43,-10,r,hit=True,fo=.7),c('719973',0,.9,.04,2.42,-14,r,hit=True),c('Crystallize_06',.15,1.9,.9,2.75,-20+s,r,fi=.1,fo=.5),c('drum_deep_impact__563',.13,1.6,.17,2.42,-14+b,r,hit=True,fo=.9)]+rain(2.42,3.2,26,-22),
     lompat=[pan(c('ice_whoosh_16',.25,1.6,.69,3.42,-16,r,fo=.5),-.3),pan(c('flying_fast_swoosh__1469',.25,1.4,.54,3.45,-17,.85*r,fo=.4),.3),c('ice_teleport_out_04',.3,1.3,.65,3.74,-16,r,fo=.3),c('ice_casting_14',1.05,1.98,1.9,4.0,-14,1,fi=.3,fo=.02),c('cinematic_trailer_riser__790',1.4,2.55,2.54,4.02,-16+b,fi=.3,fo=.015),c('forst_nova_short_01',.1,1.0,.18,4.02,-18,rev=True,fi=.3,fo=.015)],
     mekar=[c('space_impact__774',.03,4.5,.07,4.1,-8+b,.85*r,hit=True,fo=2.2),c('749465',.2,3.6,.42,4.16,-10+b,r,fo=1.6),c('drum_deep_impact__563',.13,2.2,.17,4.1,-9,r,hit=True,fo=1),c('forst_nova_short_01',.05,1.5,.18,4.1,-8+s,r,hit=True,fo=.6),c('ice_blast_04',.04,1.8,.18,4.1,-8,r,hit=True,fo=.6),c('Ice Spell Impact 3',.4,1.9,.51,4.1,-10,r,hit=True,fo=.6),c('Ice Spell Impact 1',.4,1.8,.49,4.12,-13,r,fo=.6),
        c('677716',9.95,11.4,10.08,4.1,-12,r,hit=True,fo=.8),pan(c('frozen_wall_08',.35,2.45,1.1,4.55,-11,r,fi=.1,fo=.8),-.25),pan(c('frozen_wall_09',.25,1.9,.93,4.8,-14,r,fi=.1,fo=.6),.4),c('freezing_gush_16',.25,2.2,.82,4.4,-14,r,fi=.1,fo=1)]+rain(4.15,5.5,60,-17,.7,1.4),
     beku=[pan(c('Crystallize_14',.16,1.8,.7,5.25,-22+s,r,fi=.1,fo=.5),.5),pan(c('Crystallize_02',.2,2.0,.46,5.7,-25+s,r,fi=.1,fo=.5),-.5),c('737896',10.7,12.6,11.04,5.3,-20,1,fi=.15,fo=.8),c('freezing_gush_01',.3,3.6,1.15,5.5,-25,.9*r,fi=.6,fo=1.4),c('764657',.45,.95,.8,6.4,-17,fo=.1),c('forst_nova_short_05',.1,1.1,.24,6.55,-19,rev=True,fi=.4,fo=.015)]+rain(4.9,6.5,22,-27,.7,1.5,1),
     pecah=[c('cinematic_impact_waves__781',.05,3.6,.19,6.6,-9+b,r,hit=True,fo=2),c('755054',.1,1.7,.21,6.6,-10+b,.9*r,hit=True,fo=.8),c('forst_nova_short_08',.05,1.3,.16,6.6,-9+s,r,hit=True,fo=.6),c('ice_blast_04',.04,1.8,.18,6.6,-10,1.12*r,hit=True,fo=.6),c('329744',4.9,6.6,5.02,6.6,-10,r,hit=True,fo=.8),c('Ice Spell Impact 5',.05,1.7,.28,6.6,-11,r,hit=True,fo=.6),c('719973',0,.9,.04,6.6,-11,.8*r,hit=True),pan(c('677718',7.75,9.6,7.88,6.62,-13,r,hit=True,fo=.9),-.4),pan(c('677716',5.8,8.4,6.3,6.8,-16,r,fi=.05,fo=1.4),.4),
        c('sword_blade_swish__1506',.2,1.2,.58,6.93,-19,r),pan(c('ice_whoosh_22',.15,1.9,.72,6.98,-20+s,r,fo=.8),.3)]+rain(6.62,8.6,95,-15,.75,1.6,1.6))
def lufs(x):
    q=np.fft.rfftfreq(len(x),1/SR); K=1/np.sqrt(1+(38/np.maximum(q,1))**4)*10**(4/20*(1/(1+(1500/np.maximum(q,1))**2))); k=np.fft.irfft(np.fft.rfft(x,axis=0)*K[:,None],len(x),axis=0); w=int(.4*SR); g=np.array([(k[i:i+w]**2).mean(0).sum() for i in range(0,len(k)-w,w//4)]); g=g[g>1e-7]; g=g[g>g.mean()*.1]; return -.691+10*np.log10(g.mean())
lim=lambda y:np.where(abs(y)>.6,np.sign(y)*(.6+.35*np.tanh((abs(y)-.6)/.35)),y)
def sv(p,x): d=np.round(np.clip(x,-1,1)*32767).astype('<i2').tobytes(); open(O+p,'wb').write(b"RIFF"+struct.pack("<I",36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,SR,SR*4,4,16)+b"data"+struct.pack("<I",len(d))+d)
def glue(y,th=-17,ratio=2.6): # bus compressor: 8 ms attack, 140 ms release
    e=env(y,.01)[::44]; L_=20*np.log10(e+1e-6); g=np.minimum(0,(th-L_)*(1-1/ratio)); o=np.empty_like(g); s=0.
    for i,v in enumerate(g): k=np.exp(-1/(8 if v<s else 140)); s=v+(s-v)*k; o[i]=s
    return y*10**(np.interp(np.arange(len(y)),np.arange(len(o))*44,o)/20)[:,None]
def soft(y): # tame the painful region a little, keep the sparkle
    f=np.fft.rfftfreq(len(y),1/SR)[:,None]; g=-2.5*np.exp(-(np.log2(np.maximum(f,1)/4200)/.9)**2)-4/(1+(7500/np.maximum(f,1))**4); G=10**(g/20)*np.sqrt(1-1/(1+(f/26)**6))*(f>8); z=np.fft.irfft(np.fft.rfft(y,axis=0)*G,len(y),axis=0); z[:1323]*=np.linspace(0,1,1323)[:,None]; return z
clipk=lambda y:np.where(abs(y)>.55,np.sign(y)*(.55+.4*np.tanh((abs(y)-.55)/.4)),y)
def bands(x,t):
    s=x[int(t*SR):int((t+.6)*SR)].mean(1); P=abs(np.fft.rfft(s*np.hanning(len(s))))**2; f=np.fft.rfftfreq(len(s),1/SR); return ' '.join('%3.0f'%(100*P[(f>=a)&(f<b)].sum()/P.sum()) for a,b in((20,120),(120,400),(400,2000),(2000,6000),(6000,2e4)))
b=open(S+'/sv/ref_b.wav','rb').read(); ref=np.frombuffer(b[44:44+(len(b)-44)//4*4],'<i2').reshape(-1,2)/32768.
print('TikTok LUFS %.1f | hantaman 2.85: %s | 6.35: %s | 22.05: %s'%(lufs(ref[20*SR:26*SR]) if 0 else -10.2,bands(ref,2.85),bands(ref,6.35),bands(ref,22.05))) if len(ref)>23*SR else None
MOM=[('qi','Qi ngumpul',0,1.3),('usap','Bilah diusap',.4,1.9),('lesat','Melesat + tebas',1.75,3.2),('lompat','Lompat + tahan napas',2.7,4.06),('mekar','Es meledak mekar',3.95,5.6),('beku','Berlutut di dalam es',4.8,6.5),('pecah','Es pecah',6.3,8.6)]
R='';T={m[0]:'' for m in MOM}
for k,(nm,ds,h,sec,wet) in dict(A=('Tajam','kristal dan retakannya tegas, gaya anime',0,1.5,-17),B=('Berat','lebih rendah, lebih gelap, bassnya tebal',1,2.1,-15)).items():
    M=ver(h); st={m:mix(p)*(.66 if m=='lesat' else 1) for m,p in M.items()}; st={m:y+hall(y,sec,wet) for m,y in st.items()}; n=sum(map(len,M.values()))
    hu=np.interp(np.arange(N)/SR-LEAD,[4.02,4.035,4.085,4.097],[1,.03,.03,1])[:,None]; hp=np.interp(np.arange(N)/SR-LEAD,[6.555,6.565,6.588,6.597],[1,.08,.08,1])[:,None]
    full=soft(sum(st.values())*hu*hp); pre=10**((-15-lufs(full))/20); y=glue(full*pre); g=10**((-11.8-lufs(y))/20); y=clipk(y*g); y*=10**((-12-lufs(y))/20) if lufs(y)>-12 else 1; q=int(1.0*SR); y[-q:]*=np.linspace(1,0,q)[:,None]**1.5; sv(k+'.wav',y)
    e=20*np.log10(env(y,.05)+1e-5); at=lambda t:e[int((LEAD+t-.02)*SR):int((LEAD+t+.15)*SR)].max(); ef=env(y,.003); on=lambda t:1000*((lambda z:int(np.argmax(z>z.max()*.5)))(ef[int((LEAD+t-.03)*SR):int((LEAD+t+.08)*SR)])/SR-.03)
    print(k,nm,'%d lapis LUFS %.1f puncak %.2f klip %d'%(n,lufs(y),abs(y).max(),(abs(y)>=.999).sum()),'|',' '.join('%s %.0f'%(w,at(t)) for w,t in(('qi',.4),('usap',1.4),('tebas',2.12),('es',2.43),('lompat',3.5),('mekar',4.1),('beku',5.6),('pecah',6.6),('ekor',8.2))),'| mulai tebas %+.0f mekar %+.0f pecah %+.0f ms'%(on(2.12),on(4.1),on(6.6)),'| isi mekar',bands(y,LEAD+4.1),'| pecah',bands(y,LEAD+6.6))
    R+='<li><b>%s</b><span>%s<small>%s</small></span><button data-f="%s.wav" data-t="0">Putar</button></li>'%(k,nm,ds,k)
    for m,_,a,b_ in MOM:
        z=clipk(glue(soft(st[m])*pre)*g)[int((LEAD+a)*SR):int((LEAD+b_)*SR)].copy(); q=int(.25*SR); z[-q:]*=np.linspace(1,0,q)[:,None]; z[:220]*=np.linspace(0,1,220)[:,None]; sv('%s_%s.wav'%(k,m),z); T[m]+='<button data-f="%s_%s.wav" data-t="%.2f">%s</button>'%(k,m,LEAD+a,k)
# the packs' own sounds, untouched, on the two big moments
RAW=[('forst_nova_short_01','Frost Nova 1'),('forst_nova_short_08','Frost Nova 8'),('ice_blast_04','Ice Blast'),('glacial_spikes_08','Glacial Spikes'),('frozen_wall_08','Frozen Wall 8'),('ice_bolt_07','Ice Bolt 7'),('ice_blade_09','Ice Blade 9'),('Ice Spell Impact 3','Ice Spell Impact 3'),('Ice Spell Impact 5','Ice Spell Impact 5')]; W=''
for i,(n,t) in enumerate(RAW,1):
    x=L(n); e=env(x,.05); x=x*min(.22/e.max(),.95/abs(x).max()); sv('mentah_%d.wav'%i,x); W+='<li><b>%d</b><span>%s</span><button data-f="mentah_%d.wav" data-t="%.2f">Putar</button></li>'%(i,t,i,LEAD+4.1-e.argmax()/SR)
H=''.join('<li><span>%s</span>%s</li>'%(n,T[m]) for m,n,_,_ in MOM); h=open(D+'/SkillV/pilih_sfx/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); vtag=h[h.index('<video'):h.index('</video>')+8]; js=h[h.index('<script>'):]
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a]+'<h1>Sound effect skill V, versi 2</h1><p>Tanpa gong, tanpa musik. Pakai headset kalau ada.</p>'+vtag+'<ul>'+R+'</ul><h2>Per momen</h2><ul>'+H+'</ul><h2>Suara asli dari paketnya</h2><p>Belum gua apa-apain, diputar pas es mekar. Kalau ada yang langsung kena, sebut nomornya.</p><ul>'+W+'</ul>'+js)
