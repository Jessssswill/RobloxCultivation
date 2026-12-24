# the whole skill in the two directions will picked for the bloom (2 and 3 of sfx7); slash = pick 10, shatter = picks 26 + 28 with the glass tail turned down
import sys; S,D=sys.argv[-2:]; s7=open(S+'/sv/sfx7.py',encoding='utf8').read(); exec(s7[:s7.index("src=open(S+'/sv/beda.py'")]); O=D+'/SkillV/v8_full/'
s5=open(S+'/sv/sfx5.py',encoding='utf8').read(); exec(s5[s5.index("ISI='Ice"):s5.index('crack=lambda')])
ice=c
def ledge(t,db,v): return pan(c('719973',0,.6,.04,t,db,.72,hit=True,fo=.25),v)
pecah=lambda:[lead(SH,6.6,-10),lead(ISI,6.6,-13.5),c('755054',.1,1.6,.21,6.6,-14,.9,hit=True,fo=.8),c('406220',0,.9,.01,6.6,-15,.8,hit=True,fo=.4),pan(c('719169',0,1.5,.07,6.605,-16,.75,hit=True,fo=.7),.3),
  pan(c('677718',7.7,9.6,7.88,6.68,-19,.75,hit=True,fo=.9),-.4),ledge(7.02,-20,.5),ledge(7.36,-23,-.6),ledge(7.88,-26,.2),pan(c('737896',10.85,13.4,11.04,7.1,-22,.9,fi=.1,fo=1.3),-.2)]
tebas=lambda:[lead('sword_slash_swoosh__1476',2.12,-11.5),ok('flesh_1',2.12,-2),c('755054',.1,1.2,.21,2.12,-19,hit=True,fo=.7)]
beku=[c('737896',10.85,13.0,11.04,5.35,-21,.95,fi=.1,fo=.9),c('764657',.45,.95,.8,6.36,-21,.8,fo=.1),pan(c('719973',0,.5,.04,5.72,-25,.65,fo=.2),.5),pan(c('719973',0,.5,.04,6.12,-23,.7,fo=.2),-.5),c('209818',1.05,1.9,1.05,6.54,-21,rev=True,fi=.5,fo=.03)]
qi=[c('737896',7.95,9.9,8.7,.55,-23,.85,fi=.4,fo=.7),c('Ice_casting_55',.1,1.4,.43,.4,-20,.85,fo=.5)]
FULL=[('2','Kristal raksasa nyembul',dict(
  qi=qi+[pan(c('glacial_spikes_08',.14,1.1,.52,.62,-25,.95,hit=True,fo=.5),.4)],
  usap=[lead('katana',1.0,-18.5),lead('529019',1.4,-17),lead('ice_whoosh_22',1.15,-25)],
  tebas=[pan(c('ice_whoosh_09',.35,1.6,.93,1.93,-20,.85,fo=.4),-.4)]+tebas()+[pan(c('glacial_spikes_08',.14,1.5,.52,t,db,r,hit=True,fo=.6),v) for t,db,r,v in((2.42,-14,.85,-.3),(2.58,-17,.9,.3),(2.76,-20,.8,.6))]+[c('406220',0,.7,.01,2.42,-17,.85,hit=True,fo=.3)],
  lompat=[sweep(c('flying_fast_swoosh__1469',.25,1.4,.54,3.45,-19,.78,fo=.4),-.6,.6)],
  mekar=V[1][3],beku=beku,pecah=pecah())),
 ('3','Pilihan lu + es gede',dict(
  qi=qi,
  usap=[lead('mix_2639',1.1,-18),lead('ice_blade_08',1.4,-18.5)],
  tebas=[c('meteor_whoosh__3024',.05,1.3,.33,1.94,-20,1.05,fo=.5)]+tebas()+[c('719169',0,1.4,.07,2.42,-15,.78,hit=True,fo=.7),pan(c('677718',7.7,9.0,7.88,2.46,-19,.78,hit=True,fo=.7),.4)],
  lompat=[sweep(c('flying_fast_swoosh__1469',.25,1.4,.54,3.45,-18,.78,fo=.4),-.6,.6)],
  mekar=V[2][3],beku=beku,pecah=pecah()))]
SL=[('usap','Diusap',.2,1.85),('tebas','Tebas',1.7,3.2),('mekar','Mekar',3.2,5.4),('beku','Berlutut',4.9,6.55),('pecah','Pecah',6.2,9.4)]
R=''
for k,n,M_ in FULL:
    st={m:mix(p) for m,p in M_.items()}; hu=np.interp(np.arange(N)/SR-LEAD,[4.035,4.05,4.088,4.098],[1,.02,.02,1])[:,None]
    # the bloom gets the same treatment as on the page he heard: tail runs on under the kneel
    y=sum(st.values()); y=y+hall(y,1.8,-17); y=dark(y*hu); y*=10**((-17-lufs(y))/20); y=glue(y,-15,2.0)
    for _ in range(3): y=clipk(y*10**((-14-lufs(y))/20))
    q=int(1.1*SR); y[-q:]*=np.linspace(1,0,q)[:,None]**1.5; y[:900]*=np.linspace(0,1,900)[:,None]; y*=min(1,.95/abs(y).max()); sv(k+'.wav',y)
    e=20*np.log10(env(y,.05)+1e-5); at=lambda t,w=.12:e[int((LEAD+t-w)*SR):int((LEAD+t+w)*SR)].max()
    print(k,'LUFS %.1f puncak %.2f klip %d | '%(lufs(y),abs(y).max(),(abs(y)>=.999).sum())+' '.join('%s %.0f'%(w,at(t)) for w,t in(('qi',.4),('usap',1.35),('tebas',2.12),('es',2.43),('kosong',3.05),('lompat',3.5),('sunyi',4.07-.12),('mekar',4.1),('5.0',5.0),('beku',5.8),('6.45',6.45),('pecah',6.6),('ekor',8.0))))
    b=''
    for m,l,a,z in SL:
        x=y[int((LEAD+a)*SR):int((LEAD+z)*SR)].copy(); w=int(.2*SR); x[-w:]*=np.linspace(1,0,w)[:,None]; x[:220]*=np.linspace(0,1,220)[:,None]; sv('%s_%s.wav'%(k,m),x); b+='<button data-f="%s_%s.wav" data-t="%.2f">%s</button>'%(k,m,LEAD+a,l)
    R+='<li><b>%s</b><span>%s</span><button data-f="%s.wav" data-t="0">Putar full</button></li><li class="m">%s</li>'%(k,n,k,b)
h=open(D+'/SkillV/v2/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); js=h[h.index('<script>'):]
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a].replace('</style>','.m{border:0;padding:0 0 14px 38px;flex-wrap:wrap}.m button{padding:8px 13px}</style>')+'<h1>Skill V full</h1><p>Putar full dulu. Tombol kecil di bawahnya buat dengerin ulang satu bagian.</p><video src="skillv.mp4" muted playsinline preload="auto"></video><ul>'+R+'</ul>'+js)
