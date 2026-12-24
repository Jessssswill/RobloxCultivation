import numpy as np,sys
S=sys.argv[-1]; SR=44100; N='C C# D D# E F F# G G# A A# B'.split()
# loudest steady partials of every sound used, with the playback rate it has in the mix
U=[('sword_slash_swoosh__1476',1,0,1.2,'KUNCI tebas'),('icicles_spell_whoosh__881',1,.4,2,'KUNCI mekar'),('shatter_shot_explosion__1693',1,0,1,'KUNCI pecah26'),('Ice Spell Impact 1',1,.3,1.6,'KUNCI pecah28'),('737896',1,10.85,13.4,'danau 1'),('737896',.9,7.95,10.2,'danau 2'),('Ice_casting_55',.85,.1,1.4,'qi'),('529019',1,0,1,'shing'),('593484',1,1.2,2.9,'katana'),('ice_blade_08',1,.1,1.5,'ice blade'),('mix_2639',1,.2,1.5,'sapuan logam'),('ice_whoosh_22',1,.2,1.8,'whoosh es'),('glacial_spikes_08',.9,.14,1.5,'duri'),('frozen_wall_08',.8,.35,2.45,'dinding'),('677718',.8,7.7,9.6,'gantung 1'),('677716',.78,9.95,11.5,'gantung 2'),('719169',.8,0,1.2,'balok 1'),('719973',.75,0,.9,'balok 2'),('406220',.85,0,.6,'bola es'),('ice_blast_04',.8,0,1.5,'blast')]
for n,r,a,b,l in U:
    m=np.load(S+'/sv/n/%s.npy'%n).mean(1)[int(a*SR):int(b*SR)]; W=8192; H=1024; q=np.fft.rfftfreq(W,1/SR)*r
    m=np.r_[m,np.zeros(max(0,W+H-len(m)))]; P=np.mean([abs(np.fft.rfft(m[i:i+W]*np.hanning(W)))**2 for i in range(0,len(m)-W,H)],0); L=10*np.log10(P+1e-12); base=np.array([np.median(L[max(0,i-60):i+61]) for i in range(len(L))]); o=[]; s=L-base
    for i in np.argsort(-(L-0*base)*((s>9)&(q>150)&(q<6000)))[:400]:
        if s[i]>9 and 150<q[i]<6000 and all(abs(np.log2(q[i]/f))>.04 for f,_,_ in o): o.append((q[i],s[i],L[i]))
        if len(o)==4: break
    print('%-15s'%l,' | '.join('%5.0f Hz %s%+3.0fc +%.0fdB'%(f,N[int(round(12*np.log2(f/261.626)))%12],100*((12*np.log2(f/261.626)+.5)%1-.5),d) for f,d,_ in o) or 'nggak bernada')
