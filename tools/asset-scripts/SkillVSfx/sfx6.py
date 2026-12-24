# one moment only (the bloom): dark heavy blast + a tuned bed under it, next to the TikTok reference hit at the same loudness
import sys; S,D=sys.argv[-2:]; src=open(S+'/sv/sfx2.py',encoding='utf8').read(); exec(src[:src.index('def ver(h)')]); q=open(S+'/sv/sfx.py',encoding='utf8').read(); exec(q[q.index('def lufs'):q.index('if __name__')]); q=open(S+'/sv/sfx3.py',encoding='utf8').read(); exec(q[q.index('def lead('):q.index('c=clip;')]); q=src; exec(q[q.index('def glue('):q.index('def soft(')])
O=D+'/SkillV/v6_mekar/'; c=clip; ICI='icicles_spell_whoosh__881'; A,B=2.9,6.5
import glob,os
F={os.path.basename(p)[:-4].split('__')[0]:os.path.basename(p)[:-4] for p in glob.glob(S+'/sv/n/*__*.npy')}
M=lambda n:F[n]
def bed(n,db,pre): # music cue already cut so its big chord lands on 4.1; keep only the chord, plus its own reversed tail as the pull into it
    x=np.load(S+'/v/fit_%s.npy'%n).astype(float); C['bed_'+n]=x; C['bedr_'+n]=x[int(4.12*SR):int(5.5*SR)]
    return [clip('bed_'+n,4.08,7.6,4.12,4.1,db,fo=1.6),clip('bedr_'+n,0,1.35,.0,4.03,db+pre,rev=True,fi=.7,fo=.02)]
blast=lambda g:[c(M('short_explosion'),0,1.2,.05,4.1,-9+g,.9,hit=True,fo=.3),c(M('blast_hit_with_echo'),.02,2.4,.14,4.1,-9+g,.9,hit=True,fo=1),c(M('explosion_with_rocks_debris'),.03,4,.07,4.1,-9+g,.92,hit=True,fo=2),c(M('drum_deep_impact'),.13,2.2,.17,4.1,-9+g,.9,hit=True,fo=1),c(M('masive_explosion_in_battle'),0,3.6,.04,4.12,-11+g,.9,fo=2.4)]
pull=[c('cinematic_trailer_riser__790',1.1,2.55,2.54,4.03,-19,fi=.4,fo=.015),pan(c('ice_whoosh_16',.25,1.6,.69,3.42,-24,.85,fo=.5),-.3)]
ice=lambda g:[c('677716',9.95,11.2,10.08,4.13,-20+g,.8,hit=True,fo=.7),sweep(c('frozen_wall_08',.35,2.45,1.1,4.85,-19+g,.8,fi=.2,fo=.8),-.7,.7)]+rain(4.5,6.2,9,-21+g,.5,.85,1)
V=[('1','Ledakan game','dentuman gelap, es cuma jadi detail',pull+blast(0)+ice(0)+[lead(ICI,4.1,-17)]),
('2','Ledakan game + nada','sama kayak 1, ditambah nada panjang di bawahnya kayak di TikTok',pull[1:]+blast(-1)+ice(-1)+[lead(ICI,4.1,-18)]+bed('imperial',-12,-3)),
('3','Dingin dan megah','suara pilihan lu tetap di depan, ditopang guntur dan nada',pull[1:]+[lead(ICI,4.1,-11),c(M('strong_close_thunder_explosion'),.2,4.5,.5,4.15,-12,.85,fo=2),c(M('hard_horror_hit_drum'),.04,2,.07,4.1,-9,hit=True,fo=1),c('749465',.2,3.4,.42,4.16,-13,.9,fo=1.6)]+ice(1)+bed('transform',-13,-3)+bed('imperial',-16,-4)[:1])]
def dark(y): # gentle tilt: less 3-10 kHz hiss, more 150-600 Hz body
    f=np.fft.rfftfreq(len(y),1/SR)[:,None]; g=2.0*np.exp(-(np.log2(np.maximum(f,1)/300)/1.1)**2)-4.5/(1+(3200/np.maximum(f,1))**3); G=10**(g/20)*np.sqrt(1-1/(1+(np.maximum(f,.1)/27)**6)); G[0]=0; return np.fft.irfft(np.fft.rfft(y,axis=0)*G,len(y),axis=0)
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
for k,t in(('a',2.88),('b',2.93)):
    x=rd(S+'/ref/%s.wav'%k); m=np.abs(x[int((t-.06)*SR):int((t+.12)*SR)]).max(1); t=t-.06+m.argmax()/SR; y=np.zeros((N,2)); o=int((LEAD+4.1-t)*SR); z=x[:N-o] if o>=0 else x[-o:N-o]; y[max(0,o):max(0,o)+len(z)]=z; print('LUFS %.1f'%out('patokan_'+k,y,True))
    R+='<li><b>%s</b><span>Patokan: video TikTok %s<small>cuma pembanding di laptop lu, nggak dipakai di game</small></span><button data-f="patokan_%s.wav" data-t="%.2f">Putar</button></li>'%('T'+('1' if k=='a' else '2'),'1' if k=='a' else '2',k,LEAD+A)
x=rd(D+'/SkillV/v3/lengkap.wav'); print('LUFS %.1f'%out('kemarin',x)); R+='<li><b>K</b><span>Yang kemarin<small>buat pembanding</small></span><button data-f="kemarin.wav" data-t="%.2f">Putar</button></li>'%(LEAD+A)
h=open(D+'/SkillV/v2/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); js=h[h.index('<script>'):]
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a]+'<h1>Es meledak mekar: 3 arah baru</h1><p>Cuma satu momen, biar gampang dinilai. Volumenya udah disamain semua, termasuk patokan TikTok.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'+R+'</ul>'+js)
