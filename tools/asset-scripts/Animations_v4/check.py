import sys, numpy as np, math
sys.path.insert(0,'.')
import sim, moves
T=sim.T
C,S=moves.build('/home/user/robloxcultivation/luau/ReplicatedStorage/SwordCombo.lua')
def blade(tr):
    LT=T(0,2.8,0)@tr['LT']; UT=LT@T(0,0.4,0)@tr['UT']
    ua=UT@T(0.95,1.0,0)@tr['RUA']; la=ua@T(0,-1.1,0)@tr['RLA']; h=la@T(0,-1.0,0)@tr['RH']
    gr=h@T(0,-0.3,0)
    lua=UT@T(-0.95,1.0,0)@tr['LUA']; lla=lua@T(0,-1.1,0)@tr['LLA']; lh=lla@T(0,-1.0,0)
    # feet
    out={}
    for s,sx in (("R",1),("L",-1)):
        hp=LT@T(sx*0.45,-0.2,0)@tr[s+'UL']; kn=hp@T(0,-1.15,0)@tr[s+'LL']; an=kn@T(0,-1.15,0)
        out[s]=(an@np.array([0,-0.27,0,1]))[1]
    return (gr@np.array([0,0,0,1]))[:3], (gr@np.array([0,-5,0,1]))[:3], (lh@np.array([0,0,0,1]))[:3], out
for st in S:
    clips=[dict(c, keys=[dict({"_arr":[k["t"],k["p"]]}, **{f:k[f] for f in ("snap","bd","ease") if f in k}) for k in c["keys"]]) for c in moves.style_clips(C,S,st)]
    sim.prep(clips, True)
    for c in clips:
        for ct in c["contact"]:
            tr={j: sim.cf(*[sim.sample(c,j,i,max(0,ct-0.0),True) for i in range(6)]) for j in sim.JOINTS}
            g,t,lh,ft=blade(tr)
            d=t-g; elev=math.degrees(math.asin(d[1]/np.linalg.norm(d)))
            # yaw of blade relative to forward (-z): + = left
            ang=math.degrees(math.atan2(-d[0],-d[2]))
            print(f"{c['name']:<22} t={ct:.2f} tip=({t[0]:5.1f},{t[1]:4.1f},{t[2]:5.1f}) elev={elev:5.0f} dir={ang:5.0f} feet R{ft['R']:5.2f} L{ft['L']:5.2f}")
