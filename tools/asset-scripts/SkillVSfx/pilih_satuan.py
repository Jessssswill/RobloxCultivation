# single untouched sounds per moment, will picks by number (the way the flesh hit was picked)
import numpy as np,struct,sys
S,D=sys.argv[-2:]; O=D+'/pilih_satuan/'; SR=44100; LEAD=.8
C=[('Bilah diusap',1.3,[('395364','Cabut pedang 1',None),('581594','Cabut pedang 2',None),('sword_slide_in_a_medieval_bar_fight__2760','Bilah digeser',None),('fantasy_sword_slide__2798','Bilah digeser, gaya fantasi',None),('ice_blade_08','Ice Blade 8',None),('ice_whoosh_22','Ice Whoosh 22',None)]),
('Tebasan',2.12,[('ice_blade_07','Ice Blade 7',None),('ice_blade_09','Ice Blade 9',None),('quick_magic_sword_slice__2793','Tebasan pedang sihir',None),('sword_slash_swoosh__1476','Tebasan berat',None),('glacial_spikes_08','Glacial Spikes',None),('ice_bolt_07','Ice Bolt 7',None)]),
('Es meledak mekar',4.1,[('forst_nova_short_01','Frost Nova 1',None),('forst_nova_short_08','Frost Nova 8',None),('ice_blast_04','Ice Blast',None),('frozen_wall_08','Frozen Wall 8',None),('Ice Spell Impact 3','Ice Spell Impact 3',None),('Ice Spell Impact 5','Ice Spell Impact 5',None),('icicles_spell_whoosh__881','Icicles Spell',None),('880760','Ice Spell Freeze',None)]),
('Es pecah',6.6,[('329744','Es dipecahin',(4.7,7.2)),('677718','Es gantung dipatahin',(7.4,9.8)),('719973','Balok es patah',None),('608685','Hantam lalu pecah',None),('789213','Kaca besar pecah',(0,4)),('shatter_shot_explosion__1693','Ledakan pecah',None),('fantasy_explosion_and_debris__1684','Ledakan + serpihan',None),('Ice Spell Impact 1','Ice Spell Impact 1',None)])]
H='';i=0
for m,at,L in C:
    H+='<h2>%s</h2><ul>'%m
    for n,t,c in L:
        i+=1; x=np.load(S+'/sv/n/%s.npy'%n).astype(float); x=x[int(c[0]*SR):int(c[1]*SR)].copy() if c else x[:int(5*SR)].copy(); k=int(.025*SR); q=np.r_[0,np.cumsum((x**2).mean(1))]; j=np.arange(len(x)); e=np.sqrt((q[np.minimum(j+k,len(x))]-q[np.maximum(j-k,0)])/(2*k)); p=e.argmax()/SR
        x*=min(.2/e.max(),.95/abs(x).max()); w=min(len(x)//3,int(.2*SR)); x[-w:]*=np.linspace(1,0,w)[:,None]; x[:88]*=np.linspace(0,1,88)[:,None]
        d=np.round(x*32767).astype('<i2').tobytes(); open(O+'%02d.wav'%i,'wb').write(b"RIFF"+struct.pack("<I",36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,2,SR,SR*4,4,16)+b"data"+struct.pack("<I",len(d))+d)
        H+='<li><b>%d</b><span>%s</span><label><input type="checkbox" value="%d"> suka</label><button data-f="%02d.wav" data-t="%.3f">Putar</button></li>'%(i,t,i,i,LEAD+at-p)
    H+='</ul>'
h=open(D+'/v2/DENGERIN.html',encoding='utf8').read(); a=h.index('<h1>'); js=h[h.index('<script>'):].replace('</script>',"const I=[...document.querySelectorAll('input')],P=document.querySelector('#p');I.forEach(i=>i.onchange=()=>{P.textContent=I.filter(i=>i.checked).map(i=>i.value).join(', ')||'belum ada'});\n</script>")
css='label{color:#9fb2c8;font-size:15px;cursor:pointer}.top{position:sticky;top:0;background:#0e1622;padding:8px 0;z-index:1}.top video{max-height:42vh}.top p{margin:8px 0 0}</style>'
open(O+'DENGERIN.html','w',encoding='utf8').write(h[:a].replace('</style>',css)+'<h1>Pilih suara satu-satu</h1><p>Semuanya rekaman polos, nggak ditumpuk. Centang yang lu suka. Kalau satu bagian jelek semua, bilang aja.</p><div class="top"><video src="skillv.mp4" muted playsinline preload="auto"></video><p>Pilihan lu: <b id="p">belum ada</b></p></div>'+H+js); print(i,'suara')
