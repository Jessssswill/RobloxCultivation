import numpy as np,sys
S=sys.argv[-1]; SR=44100; N='C C# D D# E F F# G G# A A# B'.split()
for n in('524215','320521','513739','581594','395364','mix_2586','fantasy_sword_slide__2798','quick_magic_sword_slice__2793','sword_slide_in_a_medieval_bar_fight__2760','ice_blade_07','ice_blade_09','ice_whoosh_16','ice_teleport_in_02','magic_astral_sweep_effect__2629','mix_2639','529019'):
    m=np.load(S+'/sv/n/%s.npy'%n).mean(1)[:3*SR]; W=8192; m=np.r_[m,np.zeros(W)]; q=np.fft.rfftfreq(W,1/SR); P=np.mean([abs(np.fft.rfft(m[i:i+W]*np.hanning(W)))**2 for i in range(0,len(m)-W,1024)],0); L=10*np.log10(P+1e-12); b=np.array([np.median(L[max(0,i-60):i+61]) for i in range(len(L))]); s=L-b; o=[]
    for i in np.argsort(-np.where((s>8)&(q>250)&(q<6000),L,-999))[:200]:
        if s[i]>8 and 250<q[i]<6000 and L[i]>L[(q>250)&(q<6000)].max()-18 and all(abs(np.log2(q[i]/f))>.03 for f in o): o.append(q[i])
        if len(o)==6: break
    bad=sum(.08*1.72*min(a,c)**.65<abs(a-c)<.7*1.72*min(a,c)**.65 for i,a in enumerate(o) for c in o[:i]); C=(np.arange(len(q))*0+q); cen=(q*P).sum()/P.sum()
    print('%-42s gesekan %d pusat %5.0f Hz | %s'%(n,bad,cen,' '.join('%.0f=%s%+.0f'%(f,N[int(round(12*np.log2(f/261.626)))%12],100*((12*np.log2(f/261.626)+.5)%1-.5)) for f in o) or 'nggak bernada'))
