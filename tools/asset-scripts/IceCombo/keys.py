# Ice sword basic attack (Moon), new motion. Units: studs / degrees / seconds. x right, y forward (towards the enemy), z up.
# lh = left hand measured from the left shoulder, turned with the chest (so it can never run through its own shoulder).
# Body channels (grip, blade, elbows, hipR/chestR/headR) live in the body frame: origin under the hips, turned by "turn".
# pos = hips over the ground and footR/footL = (x, y, sole height, yaw, heel lift) live in the WORLD, so a planted foot never slides.
# hipR/chestR/headR = (yaw + left, pitch - forward, roll + right). blade = direction only: the edge follows the path of the blade (bake.py).
# One flowing form: the end of every cut is the wind-up of the next. contacts keep the tempo of the old combo.
import math
DUR = 2.9
CONTACT = [.30, .72, 1.28, 1.86]
CHAIN = [.46, .88, 1.46]            # from here the next hit may take over
K = []
def k(t, **d): K.append((t, d))
IDLE = dict(z=2.08, hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.57,.75,2.86), blade=(.47,.06,.88), elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-.25,.95,-1.2), lthumb=(.3,1,.1))
k(0, turn=0, pos=(0,0), **IDLE)
# 1. diagonal cut, right shoulder -> left hip. The hips go first, the blade drops behind the back and whips over; right foot steps in
k(.08, z=1.96, hipR=(-4,-1,0), chestR=(-6,2,0), grip=(1.5,.45,3.45), blade=(.42,-.25,.87), lh=(-.1,1.2,-.8))
k(.155, pos=(.06,-.12), z=1.78, hipR=(-20,3,0), chestR=(-27,9,4), headR=(4,-3,0), grip=(1.1,-.2,4.25), blade=(.12,-.8,.58), lthumb=(-.1,.5,1), elbR=(1,-.3,.1), elbL=(-1,-.2,-.8), lh=(-1.1,1.05,-.1))
k(.215, pos=(.05,.38), z=1.9, hipR=(-8,0,0), chestR=(-22,6,3), grip=(1.02,.2,4.5), blade=(.22,-.96,-.05), lh=(-1,1.1,-.2))
k(.258, pos=(.04,.95), z=1.82, hipR=(8,-4,0), chestR=(-3,-4,0), grip=(.95,1.1,4.35), blade=(.42,-.2,.88), elbR=(1,-.2,-.3), lh=(-.9,1,-.6))
k(.30, pos=(.03,1.5), z=1.58, hipR=(21,-10,0), chestR=(15,-14,-3), headR=(2,-3,0), grip=(.5,1.85,3.3), blade=(.12,.97,.2), lthumb=(-.5,.5,.3), elbR=(.8,-.2,-.8), lh=(-1,.6,-.9))
k(.335, pos=(.02,1.74), z=1.47, hipR=(26,-12,0), chestR=(25,-17,-4), grip=(-.1,1.88,2.68), blade=(-.62,.72,-.32), lh=(-1.15,.1,-.8))
k(.39, pos=(0,1.88), z=1.42, hipR=(28,-12,0), chestR=(31,-17,-4), headR=(6,-3,0), grip=(-.5,1.52,2.42), blade=(-.92,.05,-.36), elbR=(.6,-.1,-1), lh=(-1.25,-.45,-.5))
# 2. the wrist rolls over at the left hip (figure eight, the tip never stops), left foot passes through, backhand left -> right rising
k(.46, pos=(-.02,2.0), z=1.5, hipR=(29,-9,0), chestR=(34,-11,-2), grip=(-.6,1.32,2.55), blade=(-.82,-.55,-.18), lthumb=(.3,.6,.6), lh=(-.75,.5,-.75))
k(.53, pos=(-.04,2.22), z=1.7, hipR=(28,-5,0), chestR=(36,-5,0), headR=(5,-3,0), grip=(-.62,1.25,2.85), blade=(-.5,-.85,.12), elbR=(.4,.3,-1), lh=(-.15,1.05,-.85))
k(.605, pos=(-.06,2.58), z=1.72, hipR=(24,-5,0), chestR=(38,-6,2), grip=(-.56,1.36,3.0), blade=(-.52,-.78,.34), lh=(-.1,1.12,-.8))
k(.665, pos=(-.08,2.9), z=1.58, hipR=(6,-8,0), chestR=(19,-10,2), headR=(0,-3,0), grip=(.05,1.7,3.1), blade=(-.92,-.3,.26), elbR=(.7,0,-.8), lh=(-.35,1.12,-.7))
k(.695, hipR=(-3,-9,0), chestR=(4,-10,2), grip=(.55,1.66,3.2), blade=(-.82,.52,.2))
k(.72, pos=(-.1,3.1), z=1.49, hipR=(-11,-10,0), chestR=(-9,-10,3), grip=(1.0,1.42,3.28), blade=(-.14,.98,.15), lthumb=(-.4,.6,.5), lh=(-.75,1.05,-.6))
k(.745, hipR=(-16,-10,0), chestR=(-17,-9,4), grip=(1.42,1.08,3.35), blade=(.6,.78,.13))
k(.785, pos=(-.12,3.16), z=1.47, hipR=(-20,-9,0), chestR=(-24,-7,4), grip=(1.85,.5,3.38), blade=(.94,.3,.1), elbR=(.6,-.6,-.6), lh=(-1.15,.85,-.25))
k(.84, turn=-6, pos=(-.16,3.06), z=1.56, hipR=(-20,-6,0), chestR=(-22,-4,3), headR=(6,-3,0), grip=(2.02,.12,3.3), blade=(.98,-.12,.06), lh=(-1.25,.75,-.05))
# 3. the backhand carries on into a low 360: body leads, blade trails, then whips past. Left foot is the pivot, the head snaps round last
k(.95, turn=-60, pos=(-.24,3.22), z=1.66, hipR=(-6,-6,0), chestR=(4,-6,2), headR=(46,-3,0), grip=(1.95,.6,2.95), blade=(.95,.2,-.05), lthumb=(.2,.5,1), elbR=(.4,-.6,-.8), lh=(-.5,1.1,-.5))
k(1.06, turn=-126, pos=(-.28,3.34), z=1.52, hipR=(2,-9,0), chestR=(14,-11,2), headR=(62,-3,0), grip=(1.82,.95,2.55), blade=(.87,.47,-.12), lh=(-.1,1.1,-.55))
k(1.15, turn=-180, pos=(-.24,3.5), z=1.42, hipR=(5,-10,0), chestR=(20,-13,2), headR=(20,-2,0), grip=(1.7,1.15,2.45), blade=(.8,.58,-.12), lh=(-.3,1.1,-.5))
k(1.22, turn=-232, pos=(-.12,3.74), z=1.35, hipR=(4,-11,0), chestR=(18,-14,3), headR=(-62,-2,0), grip=(1.75,1.08,2.42), blade=(.82,.56,-.12))
k(1.28, turn=-294, pos=(.02,3.98), z=1.27, hipR=(0,-11,0), chestR=(4,-14,4), headR=(-52,-2,0), grip=(1.9,.75,2.42), blade=(.94,.34,-.08), lthumb=(-.4,.4,1), lh=(-1.1,.6,.1))
k(1.345, turn=-343, pos=(.1,4.12), z=1.26, hipR=(-8,-10,0), chestR=(-18,-11,5), headR=(-10,-3,0), grip=(1.96,.0,2.55), blade=(.9,-.42,-.03), lh=(-1.35,.4,.3))
k(1.43, turn=-358, pos=(.06,4.08), z=1.36, hipR=(-16,-7,0), chestR=(-26,-5,4), headR=(2,-3,0), grip=(1.8,-.45,2.75), blade=(.66,-.74,.1), elbR=(.6,-.8,-.5), lh=(-1.25,.8,.1))
# 4. blade rolls over into the chamber at the right ribs, weight sinks on the back leg, one beat of stillness, then the long thrust
k(1.53, turn=-360, pos=(-.14,3.8), z=1.62, hipR=(-20,-3,0), chestR=(-30,2,3), grip=(1.6,-.42,3.15), blade=(.6,-.1,.8), lthumb=(.1,.4,1), elbR=(.8,-1,-.2), elbL=(-1,-.2,-.7), lh=(-1.15,.97,.05))
k(1.61, pos=(-.3,3.52), z=1.74, hipR=(-23,-1,0), chestR=(-34,4,2), headR=(4,-4,0), grip=(1.32,-.5,3.2), blade=(.2,.88,.42), lh=(-1.27,.82,.1))
k(1.68, pos=(-.36,3.42), z=1.76, hipR=(-24,0,0), chestR=(-36,5,2), grip=(1.22,-.6,3.18), blade=(.04,1,.04))
k(1.755, pos=(-.36,3.42), z=1.7, hipR=(-26,0,0), chestR=(-39,4,2), grip=(1.2,-.72,3.1), blade=(.02,1,.02), lh=(-1.4,.66,.1))
k(1.81, pos=(-.14,4.5), z=1.6, hipR=(-6,-9,0), chestR=(-16,-10,0), grip=(1.12,.8,3.05), blade=(0,1,.03), elbR=(.8,-.6,-.6), lh=(-1.3,.2,-.3))
k(1.86, pos=(0,5.6), z=1.38, hipR=(24,-14,0), chestR=(26,-13,-2), headR=(2,-3,0), grip=(.3,2.6,3.0), blade=(-.03,1,.03), lthumb=(-.6,-.2,.6), elbR=(.5,-.2,-1), elbL=(-.8,-.4,.3), lh=(-1.35,-.25,-.1))
k(1.94, pos=(.02,6.05), z=1.27, hipR=(30,-15,0), chestR=(33,-13,-2), grip=(.2,2.8,2.95), blade=(-.03,1,.03), lthumb=(-.4,-.6,.6), lh=(-1.35,-.5,.35))
k(2.10, pos=(.02,6.1), z=1.29, hipR=(29,-14,0), chestR=(32,-12,-2), grip=(.21,2.77,2.97), blade=(-.02,1,.05), lh=(-1.35,-.5,.33))
# recovery: walk up out of the lunge, roll the wrist once, settle in the idle carry
k(2.26, pos=(.02,6.4), z=1.56, hipR=(16,-9,0), chestR=(14,-8,0), headR=(0,-2,0), grip=(.95,1.75,2.85), blade=(.4,.9,-.12), elbR=(.8,-.5,-.7), elbL=(-1,-.6,-.2), lh=(-1.25,-.1,-.5))
k(2.42, pos=(.02,6.8), z=1.86, hipR=(6,-6,0), chestR=(2,-5,0), grip=(1.7,1.05,2.7), blade=(.88,.42,-.2), lthumb=(-.1,.8,.4), lh=(-.7,.5,-1.1))
k(2.56, pos=(.01,7.0), z=2.0, hipR=(7,-4,0), chestR=(2,-2,0), grip=(1.78,.6,2.74), blade=(.92,-.2,.3))
k(2.72, pos=(0,7.08), z=2.06, hipR=(10,-3,0), chestR=(7,-2,0), grip=(1.6,.72,2.84), blade=(.56,-.02,.83), lh=(-.25,.95,-1.18))
k(DUR, turn=-360, pos=(0,7.1), **IDLE)
# ---- feet
R = [(0,.62,-.35,0,-28,0), (.10,.62,-.35,0,-28,6), (.17,.62,-.2,.08,-24,34), (.235,.6,1.05,.26,-12,14), (.29,.6,2.15,0,-6,-4), (.33,.6,2.15,0,-6,0),
     (.62,.6,2.15,0,-6,0), (.74,.6,2.15,0,-10,16), (.86,.6,2.15,0,-26,34)]
PIV = (-.6, 3.35)                   # left foot: ball of the foot the spin turns on
for t, ang, rad, z, yaw, lift in ((.95,-78,1.45,.16,-78,30), (1.06,-140,1.5,.2,-138,18), (1.15,-196,1.75,.15,-188,8), (1.225,-262,2.0,.08,-250,4), (1.285,-313,2.25,0,-318,0)):
    R.append((t, PIV[0]+rad*math.cos(math.radians(ang)), PIV[1]+rad*math.sin(math.radians(ang)), z, yaw, lift))
_x, _y = R[-1][1:3]
R += [(1.36,_x,_y,0,-346,0), (1.46,_x,_y,0,-352,0), (1.53,.55,4.55,.34,-360,34), (1.62,.36,4.05,.86,-362,40), (1.73,.36,4.02,.92,-362,40), (1.79,.4,5.05,.6,-362,18), (1.845,.42,6.85,.2,-362,-4), (1.885,.42,7.35,0,-362,-5), (1.92,.42,7.35,0,-362,0),
      (2.46,.42,7.35,0,-362,0), (2.54,.5,7.2,.08,-374,22), (2.64,.62,6.75,0,-388,0), (DUR,.62,6.75,0,-388,0)]
L = [(0,-.52,.4,0,8,0), (.14,-.52,.4,0,8,0), (.30,-.52,.4,0,18,30), (.42,-.52,.4,0,24,44), (.48,-.52,.75,.12,20,46), (.57,-.46,2.2,.24,10,18), (.655,PIV[0],PIV[1],0,4,-3), (.70,PIV[0],PIV[1],0,2,0), (.82,PIV[0],PIV[1],0,-6,4),
     (.95,PIV[0],PIV[1],0,-66,14), (1.06,PIV[0],PIV[1],0,-124,16), (1.15,PIV[0],PIV[1],0,-178,16), (1.22,PIV[0],PIV[1],0,-228,16), (1.28,PIV[0],PIV[1],0,-288,14), (1.36,PIV[0],PIV[1],0,-330,8), (1.50,PIV[0],PIV[1],0,-336,0),
     (1.76,PIV[0],PIV[1],0,-336,0), (1.80,-.6,3.42,0,-336,30), (1.88,-.62,3.95,.02,-338,34), (1.96,-.62,4.2,0,-338,26), (2.12,-.62,4.2,0,-338,28), (2.20,-.6,5.3,.12,-342,48), (2.32,-.5,6.7,.22,-350,16), (2.42,-.52,7.5,0,-352,-3), (2.47,-.52,7.5,0,-352,0), (DUR,-.52,7.5,0,-352,0)]
