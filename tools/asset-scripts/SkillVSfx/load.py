import aud,sys,glob,os,numpy as np
S=sys.argv[-1]; SR=44100
F=glob.glob(S+'/dl/sv/mk3/*.mp3')+glob.glob(S+'/dl/sv/fs/*.mp3')+glob.glob('C:/Users/Shen/Project/ROBLOX/SFX/ComboEs/pilih_es/mentah/*.mp3')+[p for p in glob.glob('C:/Users/Shen/Project/ROBLOX/SFX/ComboEs/sumber_cc0/*.wav') if any(k in p for k in('gong','icespells','freeze','unsheathe','bell_01','metal-ringing'))]
for p in sorted(F,key=os.path.basename):
    n=os.path.basename(p)[:-4]
    try: s=aud.Sound(p); x=np.array(s.resample(SR,2).data() if s.specs[0]!=SR else s.data())
    except Exception as e: print(n,'GAGAL'); continue
    x=(np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]).astype('f4'); np.save(S+'/sv/n/%s.npy'%n,x)
    m=x.mean(1); e=np.convolve(m**2,np.ones(882)/882,'same')[::441]; pk=int(e.argmax()); P=np.abs(np.fft.rfft(m))**2; q=np.fft.rfftfreq(len(m),1/SR); T=P.sum()+1e-12; b=[100*P[(q>=a)&(q<c)].sum()/T for a,c in((0,120),(120,600),(600,3000),(3000,2e4))]
    r=20*np.log10(np.sqrt(e/e.max())+1e-4); k=max(1,len(r)//22); print('%-38s %5.2fs puncak@%.2f mulai@%.2f sub%2.0f lo%2.0f mid%2.0f hi%2.0f | %s'%(n[:38],len(m)/SR,pk/100,np.argmax(r>-30)/100,*b,' '.join('%d'%-r[i:i+k].max() for i in range(0,len(r),k))))
