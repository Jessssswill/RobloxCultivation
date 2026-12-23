# Ice sword basic attack (Moon), v2 "donghua": flash cuts, wide poses that are held for a beat, a spinning leap, short steps (~3.5 studs in all).
# Units: studs / degrees / seconds. x right, y forward (towards the enemy), z up.
# lh = left hand measured from the left shoulder, turned with the chest (so it can never run through its own shoulder).
# Body channels (grip, blade, elbows, hipR/chestR/headR) live in the body frame: origin under the hips, turned by "turn".
# pos = hips over the ground and footR/footL = (x, y, sole height, yaw, heel lift) live in the WORLD, so a planted foot never slides.
# hipR/chestR/headR = (yaw + left, pitch - forward, roll + right). blade = direction only: the edge follows the path of the blade (bake.py).
# Every hit: coil (short hold) -> cut in 5-6 frames -> pose held with a slow drift -> that drift is already the next coil.
import math
DUR = 2.9
CONTACT = [.30, .72, 1.28, 1.86]
CHAIN = [.46, .88, 1.46]            # from here the next hit may take over
K = []
def k(t, **d): K.append((t, d))
IDLE = dict(z=2.08, hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.57,.75,2.86), blade=(.47,.06,.88), elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-.25,.95,-1.2), lthumb=(.3,1,.1))
k(0, turn=0, pos=(0,0), **IDLE)
# 1. FALLING CUT, high right -> low left. Sword-fingers aim at the enemy while the blade hangs down the back
k(.07, z=1.94, hipR=(-6,0,0), chestR=(-10,3,0), grip=(1.5,.35,3.5), blade=(.4,-.35,.85), lh=(-.6,1.2,-.5))
k(.15, pos=(.05,-.2), z=1.86, hipR=(-24,5,2), chestR=(-30,12,6), headR=(6,-2,0), grip=(1.05,-.35,4.4), blade=(.05,-.88,.45), lh=(-1.15,.97,.1), lthumb=(-.1,.5,1), elbR=(1,-.3,.2), elbL=(-1,-.2,-.8))
k(.225, pos=(.06,-.12), z=1.9, hipR=(-26,6,2), chestR=(-32,13,6), grip=(.95,-.3,4.58), blade=(-.05,-.95,-.3), lh=(-1.2,1.0,.12))
k(.258, pos=(.05,.2), z=1.78, hipR=(0,-3,0), chestR=(-14,0,2), grip=(1.0,.65,4.55), blade=(.58,-.4,.71), lh=(-1.2,.75,-.3), elbR=(1,-.2,-.3))
k(.282, hipR=(14,-10,0), chestR=(4,-10,-2), grip=(.8,1.4,4.0), blade=(.7,.42,.58))
k(.30, pos=(.03,.55), z=1.5, hipR=(22,-14,-2), chestR=(16,-15,-4), headR=(-2,-2,0), grip=(.45,1.72,3.2), blade=(.14,.98,.12), lh=(-1.25,.2,-.5), lthumb=(-.5,.5,.3), elbR=(.8,-.2,-.8))
k(.32, hipR=(28,-17,-3), chestR=(28,-18,-5), grip=(-.1,1.7,2.7), blade=(-.62,.7,-.28))
k(.345, pos=(0,.76), z=1.3, hipR=(32,-18,-3), chestR=(36,-20,-6), headR=(2,-2,3), grip=(-.5,1.42,2.36), blade=(-.9,.05,-.32), lh=(-1.35,-.4,.0), elbR=(.6,-.1,-1))
k(.43, pos=(-.02,.84), z=1.24, hipR=(34,-18,-3), chestR=(40,-20,-6), grip=(-.58,1.36,2.3), blade=(-.86,-.36,-.28), lh=(-1.35,-.62,.15))
# 2. RISING CUT, low left -> high right. Uncoils out of the low pose, chest opens, the left arm is thrown back, up on the toes
k(.52, pos=(-.06,1.0), z=1.42, hipR=(34,-15,-2), chestR=(44,-16,-4), headR=(6,-2,0), grip=(-.6,1.34,2.42), blade=(-.48,-.84,-.24), lh=(-.6,.8,-.5), lthumb=(.3,.6,.6), elbR=(.4,.3,-1))
k(.61, pos=(-.08,1.18), z=1.4, hipR=(34,-14,0), chestR=(46,-15,-2), grip=(-.62,1.34,2.46), blade=(-.36,-.91,-.2), lh=(-.05,1.1,-.75))
k(.66, pos=(-.08,1.3), z=1.5, hipR=(16,-10,0), chestR=(26,-10,0), headR=(0,-2,0), grip=(-.1,1.5,2.4), blade=(-.72,-.52,-.46), lh=(-.5,1.0,-.75), elbR=(.7,0,-.8))
k(.695, hipR=(-2,-5,0), chestR=(4,-5,2), grip=(.55,1.65,2.7), blade=(-.78,.5,-.37))
k(.72, pos=(-.06,1.44), z=1.8, hipR=(-14,-1,0), chestR=(-12,0,4), headR=(0,4,0), grip=(1.05,1.4,3.3), blade=(-.12,.99,.05), lh=(-1.15,.5,-.8), lthumb=(-.4,.6,.5))
k(.742, hipR=(-20,2,0), chestR=(-22,5,5), grip=(1.4,.85,4.0), blade=(.52,.7,.49))
k(.77, pos=(-.04,1.56), z=1.97, hipR=(-25,5,2), chestR=(-30,11,6), headR=(8,6,0), grip=(1.42,.2,4.72), blade=(.66,.02,.75), lh=(-1.35,-.2,-.6), elbR=(1,-.3,-.2))
k(.86, pos=(-.04,1.6), z=1.99, hipR=(-28,6,2), chestR=(-34,13,6), grip=(1.2,-.08,4.78), blade=(.52,-.42,.74), lh=(-1.35,-.5,-.4))
# 3. SPINNING LEAP: drops, takes off, a full turn in the air with the blade trailing, lands wide and low as it whips round
k(.93, turn=-22, pos=(-.06,1.56), z=1.68, hipR=(-14,-6,0), chestR=(-14,-4,3), headR=(18,-2,0), grip=(1.95,.1,3.7), blade=(.93,-.2,.3), lh=(-.8,.9,-.4), lthumb=(.2,.5,1), elbR=(.4,-.6,-.6))
k(1.01, turn=-84, pos=(-.08,1.62), z=2.3, hipR=(2,-6,3), chestR=(10,-8,4), headR=(56,-2,0), grip=(1.85,.85,3.5), blade=(.86,.5,-.02), lh=(-.15,1.1,-.45))
k(1.10, turn=-154, pos=(-.08,1.74), z=2.66, hipR=(6,-8,5), chestR=(20,-12,6), headR=(58,-3,0), grip=(1.68,1.12,3.62), blade=(.78,.62,-.08), lh=(-.1,1.08,-.45))
k(1.19, turn=-206, pos=(-.05,1.9), z=2.3, hipR=(8,-10,4), chestR=(26,-14,5), headR=(-40,-3,0), grip=(1.5,1.28,3.15), blade=(.72,.69,-.1), lh=(-.3,1.05,-.4))
k(1.24, turn=-248, pos=(-.02,2.0), z=1.78, hipR=(6,-12,2), chestR=(18,-17,4), headR=(-62,-3,0), grip=(1.68,1.1,2.72), blade=(.78,.61,-.12), lh=(-.9,.8,-.1))
k(1.28, turn=-298, pos=(.01,2.08), z=1.36, hipR=(0,-14,2), chestR=(0,-18,6), headR=(-44,-3,0), grip=(1.92,.62,2.4), blade=(.92,.38,-.07), lh=(-1.3,.4,.25), lthumb=(-.4,.4,1))
k(1.315, turn=-340, pos=(.03,2.1), z=1.2, hipR=(-10,-13,2), chestR=(-20,-16,8), headR=(-10,-2,0), grip=(1.9,-.15,2.4), blade=(.84,-.54,-.02))
k(1.36, turn=-356, pos=(.03,2.08), z=1.18, hipR=(-18,-12,2), chestR=(-32,-13,8), headR=(4,-2,0), grip=(1.55,-.75,2.5), blade=(.5,-.86,.08), lh=(-1.4,.55,.45))
k(1.45, turn=-360, pos=(0,2.0), z=1.22, hipR=(-22,-10,2), chestR=(-36,-10,7), grip=(1.42,-.86,2.6), blade=(.36,-.92,.18), lh=(-1.4,.72,.4), elbR=(.6,-.8,-.5))
# 4. FLYING THRUST: knee up, blade levelled at the ribs, one still beat, then the whole body becomes one line
k(1.54, pos=(-.22,1.6), z=1.7, hipR=(-26,-1,0), chestR=(-36,4,3), headR=(4,-3,0), grip=(1.5,-.62,3.2), blade=(.62,-.25,.75), lh=(-1.42,.75,.15), lthumb=(.1,.4,1), elbR=(.8,-1,-.1), elbL=(-1,-.2,-.7))
k(1.62, pos=(-.34,1.42), z=1.84, hipR=(-28,2,0), chestR=(-38,7,2), grip=(1.22,-.72,3.38), blade=(.16,.92,.36), lh=(-1.45,.68,.12))
k(1.69, pos=(-.38,1.34), z=1.86, hipR=(-29,3,0), chestR=(-39,8,2), grip=(1.12,-.84,3.34), blade=(.03,1,.03))
k(1.775, pos=(-.38,1.3), z=1.8, hipR=(-30,3,0), chestR=(-41,8,2), grip=(1.1,-.94,3.28), blade=(.01,1,.01), lh=(-1.46,.62,.1))
k(1.82, pos=(-.18,1.95), z=1.62, hipR=(-6,-10,0), chestR=(-14,-10,0), headR=(0,-3,0), grip=(1.08,.8,3.1), blade=(0,1,.02), lh=(-1.35,.15,-.25), elbR=(.8,-.6,-.6))
k(1.86, pos=(-.02,2.95), z=1.3, hipR=(28,-18,0), chestR=(30,-17,-3), headR=(2,2,0), grip=(.28,2.62,2.8), blade=(-.03,1,.03), lh=(-1.35,-.35,.0), lthumb=(-.6,-.2,.6), elbR=(.5,-.2,-1), elbL=(-.8,-.4,.3))
k(1.92, pos=(.02,3.2), z=1.12, hipR=(34,-21,0), chestR=(36,-19,-3), grip=(.14,2.86,2.62), blade=(-.03,1,.04), lh=(-1.35,-.6,.5))
k(2.14, pos=(.02,3.3), z=1.15, hipR=(33,-20,0), chestR=(35,-18,-3), grip=(.15,2.84,2.66), blade=(-.02,1,.05), lh=(-1.35,-.6,.52))
# recovery: rises out of the lunge, one turn of the wrist, idle carry
k(2.30, pos=(.02,3.32), z=1.5, hipR=(20,-12,0), chestR=(18,-10,0), headR=(0,-2,0), grip=(.95,1.75,2.75), blade=(.42,.9,-.12), lh=(-1.3,-.15,-.3), elbR=(.8,-.5,-.7), elbL=(-1,-.6,-.2))
k(2.45, pos=(.02,3.42), z=1.84, hipR=(8,-6,0), chestR=(4,-5,0), grip=(1.7,1.05,2.7), blade=(.88,.42,-.2), lh=(-.75,.45,-1.05), lthumb=(-.1,.8,.4))
k(2.58, pos=(.01,3.48), z=2.0, hipR=(7,-4,0), chestR=(2,-2,0), grip=(1.78,.6,2.74), blade=(.92,-.2,.3))
k(2.73, pos=(0,3.5), z=2.06, hipR=(10,-3,0), chestR=(7,-2,0), grip=(1.6,.72,2.84), blade=(.56,-.02,.83), lh=(-.25,.95,-1.18))
k(DUR, turn=-360, pos=(0,3.5), **IDLE)
# ---- feet
def _at(t, name):
    P = [(a, d[name]) for a, d in K if name in d]
    for (a, x), (b, y) in zip(P, P[1:]):
        if a <= t <= b: u = (t-a)/(b-a); return [p+(q-p)*u for p, q in zip(x, y)] if hasattr(x, "__len__") else x+(y-x)*u
def air(t, x, y, z, yaw, lift):     # a foot in the air, given in the body frame
    a = _at(t, "turn"); p = _at(t, "pos"); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return (t, p[0]+x*c-y*s, p[1]+x*s+y*c, z, yaw+a, lift)
R = [(0,.62,-.35,0,-28,0), (.09,.62,-.35,0,-28,8), (.15,.64,-.28,.14,-26,36), (.23,.66,.85,.34,-10,14), (.30,.66,1.92,0,-4,-4), (.335,.66,1.92,0,-4,0),
     (.60,.66,1.92,0,-6,4), (.66,.72,1.2,.05,-20,22), (.72,.78,.5,0,-34,30), (.80,.78,.38,0,-36,38), (.90,.78,.38,0,-44,30), (.965,.76,.42,.02,-60,52),
     air(1.03,.62,-.55,.75,-14,62), air(1.11,.8,-.75,1.25,-14,74), air(1.19,.95,-.6,.85,-10,40), (1.27,1.0,3.15,0,-318,-4), (1.31,1.0,3.15,0,-334,0),
     (1.44,1.0,3.15,0,-344,4), (1.53,.6,2.6,.4,-356,34), (1.62,.34,2.02,1.05,-362,42), (1.755,.34,1.98,1.1,-362,44), (1.805,.38,2.9,.7,-362,18), (1.85,.42,4.2,.2,-362,-6), (1.885,.42,4.62,0,-362,-5), (1.92,.42,4.62,0,-362,0),
     (2.16,.42,4.62,0,-362,0), (2.28,.5,4.0,.2,-370,20), (2.42,.62,3.15,0,-388,8), (2.48,.62,3.15,0,-388,0), (DUR,.62,3.15,0,-388,0)]
L = [(0,-.52,.4,0,8,0), (.15,-.52,.4,0,8,0), (.23,-.54,.05,.05,20,10), (.30,-.6,-.62,0,34,14), (.36,-.62,-.78,0,38,10), (.45,-.62,-.78,0,36,24), (.50,-.6,-.4,.12,28,44), (.58,-.5,1.2,.3,12,18), (.665,-.55,2.4,0,2,-4), (.70,-.55,2.4,0,0,0),
     (.86,-.55,2.4,0,-4,2), (.93,-.55,2.4,0,-22,8), (.985,-.55,2.4,.02,-62,46), air(1.05,-.42,.25,.7,-4,50), air(1.12,-.42,.3,1.0,-2,46), air(1.20,-.6,.15,.55,0,26), (1.275,-.8,1.0,0,-306,6), (1.32,-.82,.95,0,-322,4),
     (1.42,-.82,.95,0,-330,0), (1.50,-.7,1.02,.05,-334,6), (1.56,-.58,1.12,0,-336,0), (1.77,-.58,1.12,0,-336,0), (1.82,-.58,1.14,0,-336,30), (1.88,-.62,1.45,.02,-336,30), (1.95,-.62,1.5,0,-336,18), (2.14,-.62,1.5,0,-336,20),
     (2.24,-.6,1.9,.12,-342,46), (2.38,-.52,3.3,.22,-350,14), (2.48,-.52,3.9,0,-352,-3), (2.52,-.52,3.9,0,-352,0), (DUR,-.52,3.9,0,-352,0)]
# ---- endings: the player stops clicking after hit 1, 2 or 3 (hit 4 already has its own recovery above). Each starts from the held pose and
# settles on the spot in the idle carry; the next click may cut it off at any time. Same units, times count on from the first click.
END = {
 1: dict(dur=1.16, K=[   # shakes the snow off: a short flick from low left to low right, a beat, then up into the carry
  (.53, dict(pos=(-.02,.86), z=1.36, hipR=(31,-14,-2), chestR=(37,-15,-4), headR=(4,-2,1), grip=(-.5,1.46,2.42), blade=(-.8,.42,-.34), lh=(-1.3,-.5,-.1), elbR=(.6,-.1,-1))),
  (.60, dict(pos=(-.01,.92), z=1.58, hipR=(18,-9,0), chestR=(20,-9,0), headR=(0,-2,0), grip=(.55,1.75,2.62), blade=(-.05,.92,-.38), lh=(-1.2,-.1,-.5), lthumb=(-.1,.8,.4))),
  (.66, dict(z=1.72, hipR=(4,-6,0), chestR=(-2,-5,0), headR=(4,-3,0), grip=(1.5,1.2,2.66), blade=(.80,.45,-.40), lh=(-1.05,.3,-.75), elbR=(.9,-.4,-.7), elbL=(-1,-.5,-.3))),
  (.78, dict(pos=(0,.98), z=1.80, hipR=(2,-5,0), chestR=(-6,-3,1), headR=(6,-3,0), grip=(1.62,1.0,2.66), blade=(.88,.24,-.40), lh=(-.9,.5,-.9))),
  (.92, dict(pos=(0,1.0), z=1.97, hipR=(6,-4,0), chestR=(1,-2,0), headR=(2,-1,0), grip=(1.68,.82,2.76), blade=(.84,.02,.42), lh=(-.45,.85,-1.1), elbR=(1,-.7,-.5))),
  (1.03, dict(z=2.05, hipR=(9,-3,0), chestR=(6,-2,0), grip=(1.6,.77,2.83), blade=(.55,.04,.82)))],
  pos=(0,1.0), turn=0,
  R=[(.60,.66,1.92,0,-6,0), (.70,.66,1.92,0,-10,12), (.78,.65,1.35,.10,-18,20), (.87,.62,.65,0,-27,4), (.91,.62,.65,0,-28,0)],
  L=[(.47,-.62,-.78,0,36,28), (.53,-.6,-.35,.14,28,40), (.61,-.55,.9,.22,12,14), (.68,-.52,1.4,0,8,-3), (.72,-.52,1.4,0,8,0)]),
 2: dict(dur=1.62, K=[   # comes down off the toes; the wrist rolls the blade once round beside the body, back, under and up
  (.96, dict(pos=(-.03,1.58), z=1.93, hipR=(-23,5,1), chestR=(-28,10,4), headR=(6,3,0), grip=(1.42,-.02,4.5), blade=(.46,-.80,.36), lh=(-1.3,-.2,-.6))),
  (1.05, dict(pos=(-.02,1.52), z=1.80, hipR=(-14,0,0), chestR=(-16,3,2), headR=(4,0,0), grip=(1.72,.2,3.85), blade=(.34,-.86,-.36), lh=(-1.2,.2,-.8), lthumb=(-.1,.8,.5), elbR=(1,-.5,-.4))),
  (1.13, dict(z=1.76, hipR=(-6,-3,0), chestR=(-6,-2,0), grip=(1.78,.55,3.3), blade=(.82,-.20,-.50), elbR=(1,-.6,-.5))),
  (1.20, dict(pos=(-.01,1.47), z=1.80, hipR=(1,-4,0), chestR=(-1,-4,0), headR=(0,-2,0), grip=(1.72,.85,2.95), blade=(.62,.66,-.40), lh=(-.85,.6,-.98))),
  (1.29, dict(z=1.90, hipR=(6,-4,0), chestR=(4,-3,0), grip=(1.62,.95,2.76), blade=(.38,.86,.30), lh=(-.55,.8,-1.1), elbR=(1,-.7,-.5))),
  (1.40, dict(pos=(0,1.45), z=2.00, hipR=(9,-3,0), chestR=(7,-2,0), grip=(1.56,.82,2.80), blade=(.44,.36,.82))),
  (1.50, dict(z=2.06, grip=(1.56,.76,2.85), blade=(.47,.02,.88)))],
  pos=(0,1.45), turn=0,
  R=[(.92,.78,.38,0,-44,26), (.98,.76,.5,.08,-40,30), (1.08,.64,1.02,.08,-32,8), (1.14,.62,1.1,0,-28,0)],
  L=[(.98,-.55,2.4,0,2,0), (1.16,-.55,2.4,0,4,0), (1.22,-.54,2.3,.05,5,14), (1.30,-.52,1.92,.05,7,6), (1.36,-.52,1.85,0,8,0)]),
 3: dict(dur=2.46, K=[   # rises out of the wide stance, the blade comes round the front and stands upright before the face, a still beat, then the carry
  (1.56, dict(pos=(0,2.0), z=1.34, hipR=(-16,-9,1), chestR=(-28,-8,5), headR=(5,-2,0), grip=(1.72,-.35,2.62), blade=(.86,-.48,.10), lh=(-1.35,.75,.1), elbR=(.8,-.7,-.5))),
  (1.66, dict(pos=(0,2.03), z=1.58, hipR=(-6,-7,0), chestR=(-12,-6,2), headR=(2,-2,0), grip=(1.72,.75,2.72), blade=(.92,.36,.10), lh=(-1.1,.95,-.2), lthumb=(.1,.5,1), elbR=(1,-.6,-.4))),
  (1.76, dict(pos=(0,2.06), z=1.80, hipR=(2,-4,0), chestR=(0,-3,0), headR=(-2,-1,0), grip=(1.25,1.38,2.82), blade=(.50,.66,.56), lh=(-.5,1.15,-.35))),
  (1.87, dict(pos=(0,2.09), z=1.96, hipR=(5,-2,0), chestR=(6,-1,0), headR=(-3,-2,0), grip=(.62,1.55,3.02), blade=(.06,.16,.98), lh=(.32,1.18,-.42), lthumb=(.3,.2,1), elbR=(1,-.3,-.6), elbL=(-1,-.2,-.6))),
  (2.03, dict(pos=(0,2.1), z=2.03, hipR=(6,-2,0), chestR=(7,-1,0), headR=(-3,-1,0), grip=(.58,1.56,3.06), blade=(.03,.10,1), lh=(.36,1.18,-.32))),
  (2.17, dict(z=2.06, hipR=(9,-3,0), chestR=(8,-2,0), headR=(-1,0,0), grip=(1.15,1.2,2.94), blade=(.26,.12,.95), lh=(.05,1.1,-.85), elbR=(1,-.7,-.5), elbL=(-1,-.6,-.4))),
  (2.31, dict(z=2.08, grip=(1.5,.82,2.87), blade=(.45,.06,.89), lh=(-.22,.96,-1.17)))],
  pos=(0,2.1), turn=-360,
  R=[(1.62,1.0,3.15,0,-346,0), (1.80,1.0,3.15,0,-350,6), (1.86,.92,2.9,.08,-358,20), (1.95,.68,1.95,.08,-380,8), (2.01,.62,1.75,0,-388,0)],
  L=[(1.52,-.82,.95,0,-332,8), (1.59,-.78,1.15,.12,-336,30), (1.70,-.58,2.3,.14,-350,8), (1.76,-.52,2.5,0,-352,-2), (1.80,-.52,2.5,0,-352,0)])}
def ending(n):      # -> cut time, K, R, L, DUR: up to the cut the full combo is copied as it is (bake.py), these keys come after it
    e = END[n]; d = e["dur"]; end = lambda T: T+[(d, *T[-1][1:])]
    return CHAIN[n-1], e["K"]+[(d, dict(turn=e["turn"], pos=e["pos"], **IDLE))], end(e["R"]), end(e["L"]), d
