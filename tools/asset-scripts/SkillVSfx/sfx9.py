# whole skill, made to agree with itself: one key (D# major, where will's locked picks already sit), one bass source per hit, supports step aside for the lead, old tails end before a new hit
import sys; S,D=sys.argv[-2:]; s7=open(S+'/sv/sfx7.py',encoding='utf8').read(); exec(s7[:s7.index("src=open(S+'/sv/beda.py'")]); O=D+'/SkillV/v9_selaras/'
s5=open(S+'/sv/sfx5.py',encoding='utf8').read(); exec(s5[s5.index("ISI='Ice"):s5.index('crack=lambda')])
ct=lambda r,cent:r*2**(cent/1200)
def tuned(n,at,db,cent): x=L(n)[:5*SR]; e=env(x,.05); p=e.argmax()/SR; return clip(n,0,min(5,len(x)/SR),p,at,db,ct(1,cent),fo=.3)
R1=ct(.8,108); R2=ct(.78,38); R3=ct(.8,-45); RS=24  # hanging ice 1 -> G/D#, hanging ice 2 -> A#/D#, ice wall -> G#, shing -> D#
G1=lambda t,db,v:pan(c('677718',7.7,9.6,7.88,t,db,R1,hit=True,fo=.9),v)
G2=lambda t,db,v:pan(c('677716',9.95,11.5,10.08,t,db,R2,hit=True,fo=.9),v)
K=lambda t,db,v:pan(c('719973',0,.6,.04,t,db,.75,hit=True,fo=.25),v)          # block crack, D#
SP=lambda t,db,r,v:pan(c('glacial_spikes_08',.14,1.3,.52,t,db,r,hit=True,fo=.5),v)
DN=lambda t,db,v:pan(c('737896',10.85,13.2,11.04,t,db,fi=.06,fo=1),v)
bass=lambda t,db,l:[c('749465',.2,l,.42,t+.03,db,.95,fo=l*.55)]
# every moment: lead / support / bass, and the second it owns from
def full(v):
    two=v=='2'
    return [('qi',0,[c('Ice_casting_55',.1,1.4,.43,.4,-20,.85,fo=.5)],[c('737896',7.95,9.9,8.7,.75,-25,.9,fi=.4,fo=.7)],[]),
     ('usap',.62,([tuned('529019',1.4,-17.5,RS),c('ice_whoosh_22',.15,1.5,.72,1.08,-19,fi=.12,fo=.4)] if two else [clip('fantasy_sword_slide__2798',.02,1.4,.12,.82,-17.5,fo=.5),tuned('529019',1.42,-21,RS),c('ice_whoosh_22',.15,1.5,.72,1.15,-24,fi=.12,fo=.4)]),[],[]),
     ('tebas',1.78,[lead('sword_slash_swoosh__1476',2.12,-11),ok('flesh_1',2.12,-3)],[pan(c('ice_whoosh_09',.35,1.5,.93,1.9,-22,.85,fo=.3),-.4)],[]),
     ('es',2.42,([SP(2.43,-14,.85,-.2)] if two else [c('719169',0,1.4,.07,2.43,-14.5,.8,hit=True,fo=.7,hp=250)]),([SP(2.62,-18,.9,.35),SP(2.84,-21,.8,-.5)] if two else [G1(2.6,-20,.4),K(2.86,-22,-.4)]),[c('drum_deep_impact__563',.13,1.2,.17,2.43,-17,hit=True,fo=.7)]),
     ('lompat',3.2,[sweep(c('flying_fast_swoosh__1469',.25,1.4,.54,3.42,-18,.78,fo=.4,hp=140),-.6,.6)],([SP(t,db,r,p) for t,db,r,p in((3.40,-25,1.05,-.6),(3.64,-23,1,.6),(3.83,-21,.95,-.4),(3.97,-19.5,.9,.4))] if two else [c(ICI,1.03,2.0,1.03,4.03,-20,rev=True,fi=.5,fo=.02)]),[]),
     ('mekar',4.09,([c('glacial_spikes_08',.14,1.8,.52,4.1,-8.5,.8,hit=True,fo=.8),c('209818',.95,3.4,1.05,4.1,-11,hit=True,fo=1.4,hp=110)] if two else [lead(ICI,4.1,-8)]),
        ([c('406220',0,.8,.01,4.1,-14,.85,hit=True,fo=.4),c('frozen_wall_08',.35,2.45,1.1,4.75,-14,R3,fi=.15,fo=.9)]+[K(4.42,-16,-.5),K(4.70,-18,.5),K(5.06,-20,-.25)] if two else [c('209818',.95,3.4,1.05,4.1,-14,hit=True,fo=1.4,hp=110),c('406220',0,.8,.01,4.1,-15,.85,hit=True,fo=.4),G2(4.30,-17,-.45),G1(4.62,-18,.45),K(5.02,-21,0)]),bass(4.1,-11.5,3.0)),
     ('beku',5.2,[DN(5.45,-19,.25)],[K(5.95,-25,.4),K(6.25,-23,-.4),c('209818',1.05,1.8,1.05,6.53,-22,rev=True,fi=.45,fo=.03,hp=150)],[]),
     ('pecah',6.585,[lead(SH,6.6,-10),lead(ISI,6.6,-13)],[G1(6.80,-19,-.45),G2(7.08,-21,.45),K(7.42,-22,-.3),K(7.84,-24,.3),K(8.36,-27,0)],[c('755054',.1,1.7,.21,6.6,-13,.9,hit=True,fo=.9)])]
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); T_=np.arange(N)/SR-LEAD
def tilt(y,hp,dip): # supports: no bass of their own, a dip where the lead speaks
    f=np.fft.rfftfreq(len(y),1/SR)[:,None]; G=np.sqrt(1-1/(1+(np.maximum(f,1)/hp)**6))*10**(-dip*np.exp(-(np.log2(np.maximum(f,1)/1900)/.9)**2)/20); return np.fft.irfft(np.fft.rfft(y,axis=0)*G,len(y),axis=0)
def duck(s,l,depth=9): # sidechain: support drops while the lead is loud, comes back in 130 ms
    e=20*np.log10(env(l,.012)[::44]+1e-6); w=sm((e-e.max()+16)/12); o=np.empty_like(w); h=0.
    for i,v in enumerate(w): h=v if v>h else v+(h-v)*np.exp(-1/130); o[i]=h
    return s*10**(-depth*np.interp(np.arange(len(s)),np.arange(len(o))*44,o)/20)[:,None]
def band(x,t,a,b): s=x[int((LEAD+t-.01)*SR):int((LEAD+t+.12)*SR)].mean(1); P=abs(np.fft.rfft(s*np.hanning(len(s))))**2; q=np.fft.rfftfreq(len(s),1/SR); return 10*np.log10(P[(q>=a)&(q<b)].sum()+1e-9)
SL=[('usap','Diusap',.2,1.85),('tebas','Tebas',1.7,3.2),('mekar','Mekar',3.2,5.4),('beku','Berlutut',4.9,6.55),('pecah','Pecah',6.2,9.4)]
R=''; NM={'2':'Kristal raksasa nyembul','3':'Pilihan lu + es gede'}
for k in '23':
    M_=full(k); y=np.zeros((N,2)); L_all=np.zeros((N,2)); S_all=np.zeros((N,2)); starts=[m[1] for m in M_]
    for i,(m,t0,l,s,b) in enumerate(M_):
        l=mix(l); s=mix(s) if s else np.zeros((N,2)); b=mix(b) if b else np.zeros((N,2)); s=duck(tilt(s,170,4),l); s=s+hall(s,1.6,-15) if s.any() else s; l=l+hall(l,1.6,-19)
        if b.any(): l=tilt(l,75,0)   # the bass layer owns the bottom
        out_=np.ones(N)
        for t,dep in((2.12,14),(2.43,8),(4.1,26),(6.6,20)): # a new hit ends what was still ringing
            if t>t0+.05 and m not in('tebas' if t==2.12 else '',): out_*=10**(-dep*sm((T_-(t-.05))/.05)/20)
        z=(l+s+b)*out_[:,None]; y+=z; L_all+=l*out_[:,None]; S_all+=s*out_[:,None]
    hu=np.interp(T_,[4.03,4.045,4.088,4.098],[1,.03,.03,1])[:,None]; y=dark(y*hu); y*=10**((-17-lufs(y))/20); y=glue(y,-14,1.8)
    for _ in range(3): y=clipk(y*10**((-14.5-lufs(y))/20))
    q=int(1.1*SR); y[-q:]*=np.linspace(1,0,q)[:,None]**1.5; y[:900]*=np.linspace(0,1,900)[:,None]; y*=min(1,.95/abs(y).max()); sv(k+'.wav',y)
    e=20*np.log10(env(y,.05)+1e-5); at=lambda t,w=.12:e[int((LEAD+t-w)*SR):int((LEAD+t+w)*SR)].max()
    print(k,'LUFS %.1f puncak %.2f klip %d | '%(lufs(y),abs(y).max(),(abs(y)>=.999).sum())+' '.join('%s %.0f'%(w,at(t)) for w,t in(('qi',.4),('usap',1.35),('tebas',2.12),('es',2.43+.1),('kosong',3.05),('lompat',3.45),('mekar',4.1),('5.0',5.0),('beku',5.6),('6.4',6.4),('pecah',6.6),('ekor',8.0))))
    print('  utama di atas pendukung (dB) di nada tengah:',' '.join('%s %+.0f'%(n,band(L_all,t,400,4000)-band(S_all,t,400,4000)) for n,t in(('tebas',2.12),('es',2.43),('mekar',4.1),('pecah',6.6))))
    b=''
    for m,l,a,z in SL:
        x=y[int((LEAD+a)*SR):int((LEAD+z)*SR)].copy(); w=int(.2*SR); x[-w:]*=np.linspace(1,0,w)[:,None]; x[:220]*=np.linspace(0,1,220)[:,None]; sv('%s_%s.wav'%(k,m),x); b+='<button data-f="%s_%s.wav" data-t="%.2f">%s</button>'%(k,m,LEAD+a,l)
    R+='<li><b>%s</b><span>%s</span><button data-f="%s.wav" data-t="0">Putar full</button></li><li class="m">%s</li>'%(k,NM[k],k,b)
h=open(D+'/SkillV/v8_full/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); js=h[h.index('<script>'):]
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a]+'<h1>Skill V full, udah diselarasin</h1><p>Putar full dulu. Tombol kecil di bawahnya buat dengerin ulang satu bagian.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'+R+'</ul>'+js)
