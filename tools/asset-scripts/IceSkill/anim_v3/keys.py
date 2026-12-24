# Ice Lotus v3 choreography. Units: studs / degrees / seconds. x right, y forward, z up, ground z=0, body frame spun by "turn".
# Each key only lists what it changes; a channel is interpolated between the keys that name it.
#  hip pos, hipR/chestR (yaw+ left, pitch- lean forward, roll+ to the right), headR = where the face points (body frame)
#  grip = sword hand, blade = (direction, edge); lh = left hand; two = left hand on the hilt; rev = blade out of the pinky side
#  roll = sword spun about its own blade (hidden in the spiral, so the clip ends with the same edge facing it began with)
#  footR/footL = (x, y, z of the sole, yaw, heel lift); beats match IceLotus.EVENTS so the VFX stays in sync
DUR = 5.4
# first and last key = WeaponLife's idle carry (blade up), measured in the place, so the skill starts and ends in it
KEYS = [
 (0.00, dict(turn=0, hip=(0,0,2.08), hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.57,.75,2.86), blade=((.47,.06,.88),(-.2,-.95,.2)),
    elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-1.45,.55,2.7), lthumb=(.3,1,.1), two=0, rev=0, kneeR=0, kneeL=0,
    footR=(.62,-.35,0,-28,0), footL=(-.52,.4,0,8,0))),
 # A. present the blade across the body, two fingers wipe guard -> tip
 (0.28, dict(hip=(.08,-.12,1.95), grip=(1.5,1.0,3.0), blade=((-.35,.85,.45),(.2,-.4,.9)), lh=(-1.0,1.0,2.8), headR=(4,-6,0))),
 (0.55, dict(hip=(.12,-.1,1.72), hipR=(-14,-4,0), chestR=(-12,3,0), headR=(8,-6,-3), grip=(1.4,1.3,3.3), blade=((-.97,.22,.08),(.08,0,1)),
    elbR=(1,-.6,-.1), elbL=(-1,-.1,-.9), lh=(.1,1.72,3.3), lthumb=(-.2,.4,1),
    footR=(1.05,-.65,0,-48,0), footL=(-.95,.75,0,14,0))),
 (1.00, dict(hip=(.05,-.08,1.66), hipR=(-16,-4,0), chestR=(-10,3,0), headR=(18,-5,-4), lh=(-1.0,1.75,3.42), grip=(1.42,1.25,3.3))),
 (1.40, dict(hip=(.18,-.14,1.62), hipR=(-20,-4,0), chestR=(-12,4,0), headR=(28,-3,-5), grip=(1.46,1.15,3.32), blade=((-.96,.27,.1),(.1,0,1)),
    lh=(-2.1,1.4,3.6), lthumb=(-.2,.3,1), elbL=(-1,-.3,-.8))),
 (1.58, dict(hip=(.2,-.16,1.6), headR=(24,-3,-4), lh=(-2.3,1.1,3.7), grip=(1.46,1.12,3.34), blade=((-.95,.3,.12),(.1,0,1)), hipR=(-18,-4,0), chestR=(-12,4,0),
    footR=(1.05,-.65,0,-48,0), footL=(-.95,.75,0,14,0))),
 # B. iai: sink and coil at the left hip, blink, one long horizontal draw-cut, hold past the enemy
 (1.74, dict(hip=(.0,.0,1.5), hipR=(12,-14,0), chestR=(18,-10,0), headR=(4,-4,0), grip=(.25,1.35,2.9), blade=((-.92,-.35,-.05),(-.3,.9,0)), lh=(-1.5,.9,3.0),
    footR=(.75,.7,.25,-10,10), footL=(-.85,-.1,0,30,12))),
 (1.88, dict(hip=(-.05,.15,1.34), hipR=(26,-22,0), chestR=(26,-14,0), headR=(0,2,0), grip=(-.42,1.18,2.45), blade=((-.5,-.86,-.12),(-.86,.5,0)), lh=(-.95,.85,2.35), lthumb=(-.2,-.6,-.2),
    elbR=(.7,-.2,-.6), elbL=(-1,-.8,.1), footR=(.55,1.45,0,-4,0), footL=(-.7,-1.2,0,28,38))),
 (1.95, dict(grip=(.0,2.1,2.6), blade=((-.88,.46,-.04),(.46,.88,0)), hipR=(14,-22,0), chestR=(12,-12,0))),
 (2.02, dict(hip=(.05,.3,1.32), hipR=(-2,-20,0), chestR=(-6,-9,0), headR=(0,-2,0), grip=(1.45,1.95,2.9), blade=((.3,.95,.0),(.95,-.3,0)), lh=(-1.4,.95,2.15), lthumb=(-.5,-.2,.1), elbR=(.6,-.4,-.8))),
 (2.10, dict(hipR=(-14,-18,0), chestR=(-18,-5,0), grip=(2.5,.75,3.05), blade=((.95,.3,.04),(.3,-.95,0)))),
 (2.22, dict(hip=(.1,.34,1.3), hipR=(-20,-17,2), chestR=(-22,-2,4), headR=(4,-3,-2), grip=(2.74,-.12,2.95), blade=((.96,-.26,.1),(-.26,-.96,0)), lh=(-1.85,.7,2.05), lthumb=(-.7,.3,.3), elbR=(.3,-.5,-1), elbL=(-.7,-.8,.1),
    footR=(.7,1.5,0,-10,0), footL=(-.85,-1.25,0,34,34))),
 (2.46, dict(hip=(.1,.36,1.34), hipR=(-22,-16,2), chestR=(-24,0,4), headR=(2,-2,-2), grip=(2.72,-.24,2.99), blade=((.94,-.32,.12),(-.32,-.94,0)), lh=(-1.88,.64,2.1), turn=0, rev=0, two=0)),
 # C. gather, spiral up with the sword trailing low; apex: sword hand high with the point down, left hand aims at the target; stab
 (2.62, dict(roll=0, hip=(0,.2,1.2), hipR=(-22,-22,0), chestR=(-20,-14,0), headR=(4,6,0), grip=(2.05,-.5,2.15), blade=((.72,-.6,-.12),(-.6,-.72,0)), lh=(-1.45,.7,2.1), lthumb=(-.6,.4,.6), elbL=(-1,-.4,-.4), turn=6,
    footR=(.6,.75,0,-18,8), footL=(-.62,-.5,0,20,25))),
 (2.78, dict(hip=(0,.1,2.15), hipR=(4,2,0), chestR=(-10,4,0), headR=(14,12,0), grip=(2.2,.15,3.4), blade=((.86,-.3,.4),(-.3,-.9,0)), lh=(-1.35,1.05,3.8), lthumb=(-.2,.5,1), turn=95, elbR=(.8,-.6,-.4), rev=0,
    footR=(.5,.2,.05,-10,50), footL=(-.45,-.35,.1,10,60))),
 (2.94, dict(roll=180, hip=(0,.03,2.2), hipR=(4,6,0), chestR=(-6,8,0), headR=(8,-4,0), grip=(1.95,.6,4.85), blade=((.55,.8,.2),(.3,-.2,.9)), lh=(-1.0,1.4,4.2), lthumb=(.2,.2,1), turn=250, rev=.5,
    footR=(.5,.6,1.0,0,40), footL=(-.45,-.8,.75,0,75))),
 (3.12, dict(hip=(0,0,2.2), hipR=(-8,8,0), chestR=(-14,12,0), headR=(6,-20,0), grip=(1.4,.45,5.15), blade=((-.12,.5,-.86),(1,0,-.1)), turn=352, rev=1, elbR=(1,-.5,.1), elbL=(-1,-.3,-.5), lh=(-.85,1.55,3.8),
    footR=(.5,.55,1.3,0,30), footL=(-.45,-1.35,1.1,0,85))),
 (3.27, dict(hip=(0,-.05,2.22), hipR=(-12,12,0), chestR=(-18,15,0), headR=(8,-27,0), grip=(1.45,.28,5.15), blade=((-.14,.55,-.82),(1,0,-.1)), lh=(-.85,1.55,3.7), turn=360,
    footR=(.5,.4,1.25,0,35), footL=(-.45,-1.5,1.35,0,95))),
 (3.35, dict(hip=(0,-.02,1.75), hipR=(-2,-4,0), chestR=(-2,-3,0), grip=(1.0,1.6,3.9), blade=((-.08,.34,-.94),(1,0,-.05)), lh=(-1.2,1.35,3.25))),
 (3.43, dict(hip=(0,.0,1.12), hipR=(8,-20,0), chestR=(12,-20,0), headR=(0,-20,0), grip=(.4,1.72,2.15), blade=((0,.16,-.98),(1,0,0)), elbR=(1,-.5,-.5), rev=1, lh=(-1.6,.95,2.65), elbL=(-.9,-.6,-.3),
    footR=(.55,1.0,0,-6,0), footL=(-.5,-1.3,0,8,62))),
 # D. kneel, breathe while the ice blooms, lift the eyes, pull the sword out, flick the frost off
 (3.54, dict(hip=(0,.05,1.04), hipR=(10,-23,0), chestR=(14,-23,0), headR=(0,-32,0), grip=(.4,1.72,1.98), lh=(-1.85,.6,2.35), lthumb=(-.6,.3,.5))),
 (3.80, dict(hip=(0,.0,1.12), hipR=(6,-16,0), chestR=(8,-16,0), headR=(0,-28,0), grip=(.4,1.7,2.04), lh=(-2.0,.42,2.4))),
 (4.14, dict(hip=(0,-.02,1.17), hipR=(2,-12,0), chestR=(4,-12,0), headR=(0,-12,0), lh=(-2.05,.65,2.85), lthumb=(-.2,.3,1), elbL=(-.8,-.6,-.6), grip=(.4,1.66,2.08), blade=((0,.16,-.98),(1,0,0)))),
 (4.34, dict(hip=(0,.03,1.13), hipR=(0,-15,0), chestR=(2,-16,0), headR=(0,4,0), grip=(.4,1.66,2.06), blade=((0,.16,-.98),(1,0,0)), rev=1, two=0, turn=360, lh=(-2.0,.75,2.9),
    footR=(.55,1.0,0,-6,0), footL=(-.5,-1.3,0,8,62), elbR=(1,-.5,-.5), elbL=(-1,-.5,-.7))),
 (4.50, dict(hip=(.02,.1,1.55), hipR=(8,-9,0), chestR=(10,-4,0), headR=(0,2,0), grip=(.3,1.6,3.95), blade=((-.4,.35,-.85),(.9,.1,-.4)), rev=.7, lh=(-1.7,.8,2.95),
    footL=(-.6,-.95,0,14,35))),
 (4.64, dict(grip=(.25,1.5,3.95), blade=((-.88,.42,.1),(.3,-.3,.9)), rev=0, hipR=(12,-6,0), chestR=(16,2,0))),
 (4.75, dict(grip=(1.1,1.65,3.45), blade=((.05,.98,.12),(.4,-.1,.9)))),
 (4.86, dict(hip=(.05,.12,1.86), hipR=(-10,-6,0), chestR=(-14,-4,0), headR=(-6,-4,0), grip=(1.95,.85,2.8), blade=((.74,.58,-.32),(.4,-.1,.9)), lh=(-1.45,.5,2.7), lthumb=(-.2,1,.2), elbR=(1,-.6,-.4), elbL=(-1,-.6,-.4))),
 (4.98, dict(hip=(.05,.08,1.92), hipR=(-16,-4,0), chestR=(-18,-2,0), headR=(-8,-3,0), grip=(1.98,.25,2.55), blade=((.72,.42,-.4),(.4,-.1,.9)), lh=(-1.5,.4,2.65), footR=(.62,.35,.18,-14,12), footL=(-.56,-.7,0,18,14))),
 (5.12, dict(hip=(.02,.02,2.02), hipR=(-2,-3,0), chestR=(-4,-2,0), headR=(-2,-1,0), grip=(1.8,.5,2.65), blade=((.72,.6,.1),(.4,-.1,.9)), footR=(.62,-.25,0,-26,0), footL=(-.52,.3,.05,8,0))),
 (5.40, dict(turn=360, hip=(0,0,2.08), hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.57,.75,2.86), blade=((.47,.06,.88),(-.2,-.95,.2)),
    elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-1.45,.55,2.7), lthumb=(.3,1,.1), two=0, rev=0, footR=(.62,-.35,0,-28,0), footL=(-.52,.4,0,8,0))),
]
# root motion (t, forward, up)
ROOT = [(0,0,0),(1.86,0,0),(1.93,4,0),(2.02,20,0),(2.12,21,0),(2.6,21.2,0),(2.68,21.3,1.2),(2.84,22.2,6.4),(3.05,23.2,9.9),(3.2,23.6,10.5),(3.3,23.7,9.6),(3.42,24,0),(5.4,24,0)]
# follow-through: these channels trail the hips by a few ms
LAG = dict(chestR=.02, headR=.05, lh=.05, elbL=.05, elbR=.02)
