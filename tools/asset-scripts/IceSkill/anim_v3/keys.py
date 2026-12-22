# Ice Lotus v3 choreography. Units: studs / degrees / seconds. x right, y forward, z up, ground z=0, body frame spun by "turn".
# Each key only lists what it changes; a channel is interpolated between the keys that name it.
#  hip pos, hipR/chestR (yaw+ left, pitch- lean forward, roll+ to the right), headR = where the face points (body frame)
#  grip = sword hand, blade = (direction, edge); lh = left hand; two = left hand on the hilt; rev = blade out of the pinky side
#  footR/footL = (x, y, z of the sole, yaw, heel lift); beats match IceLotus.EVENTS so the VFX stays in sync
DUR = 5.4
KEYS = [
 (0.00, dict(turn=0, hip=(0,0,2.08), hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.45,.55,2.55), blade=((.15,.9,-.35),(0,.35,.9)),
    elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-1.35,.35,2.45), lthumb=(.3,1,.1), two=0, rev=0, kneeR=0, kneeL=0,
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
 (1.95, dict(grip=(.1,1.85,2.75), blade=((-.9,.42,-.02),(.42,.9,0)), hipR=(12,-22,0), chestR=(8,-12,0))),
 (2.02, dict(hip=(.05,.3,1.34), hipR=(-10,-20,0), chestR=(-14,-8,0), headR=(0,-2,0), grip=(1.2,2.05,3.0), blade=((.25,.97,.02),(.97,-.25,0)), lh=(-1.75,.75,2.3), lthumb=(-.5,-.6,.2), elbR=(.8,-.4,-.7))),
 (2.09, dict(hipR=(-24,-18,0), chestR=(-28,-5,0), grip=(2.15,.95,3.2), blade=((.93,.34,.08),(.34,-.93,0)))),
 (2.20, dict(hip=(.08,.34,1.36), hipR=(-32,-17,0), chestR=(-34,-2,3), headR=(-6,-3,2), grip=(2.2,.0,3.15), blade=((.98,-.12,.16),(-.12,-.98,0)), lh=(-1.75,.75,2.95), lthumb=(-.3,.6,.5), elbR=(.5,-1,-.4), elbL=(-.6,-.6,-.7),
    footR=(.6,1.5,0,-8,0), footL=(-.78,-1.2,0,34,34))),
 (2.44, dict(hip=(.08,.36,1.4), hipR=(-34,-16,0), chestR=(-35,0,3), headR=(-10,-2,2), grip=(2.18,-.12,3.18), blade=((.96,-.2,.18),(-.2,-.96,0)), lh=(-1.75,.7,3.0), turn=0, rev=0, two=0)),
 # C. gather, spiral up with the sword trailing low, both hands raise it point-down, hang, stab
 (2.60, dict(hip=(0,.2,1.22), hipR=(-26,-22,0), chestR=(-24,-14,0), headR=(4,6,0), grip=(1.85,-.45,2.1), blade=((.72,-.6,-.12),(-.6,-.72,0)), lh=(-1.2,.9,2.2), turn=6,
    footR=(.6,.75,0,-18,8), footL=(-.62,-.5,0,20,25))),
 (2.76, dict(hip=(0,.1,2.15), hipR=(6,2,0), chestR=(-14,4,0), headR=(18,14,0), grip=(2.0,.0,3.3), blade=((.88,-.4,.15),(-.4,-.88,0)), lh=(-1.4,1.0,4.2), turn=95, elbR=(.7,-.9,-.3), rev=0,
    footR=(.5,.2,.05,-10,50), footL=(-.45,-.35,.1,10,60))),
 (2.92, dict(hipR=(8,4,0), chestR=(4,8,0), grip=(1.3,1.45,4.6), blade=((.7,.3,.65),(.3,-.95,0)), lh=(-.8,1.2,4.7), turn=250, rev=.35, two=.35, elbL=(-1,-.2,-.5),
    footR=(.5,.55,.95,0,45), footL=(-.45,-.8,.7,0,75))),
 (3.10, dict(hip=(0,0,2.2), hipR=(0,8,0), chestR=(0,12,0), headR=(0,-22,0), grip=(.12,.95,5.1), blade=((0,.3,-.95),(1,0,0)), turn=352, rev=1, two=1, elbR=(1,-.1,-.2), elbL=(-1,-.1,-.2), lh=(-.2,.9,5.3),
    footR=(.5,.45,1.15,0,40), footL=(-.45,-1.35,1.1,0,85))),
 (3.27, dict(hip=(0,-.05,2.22), hipR=(0,12,0), chestR=(0,16,0), headR=(0,-28,0), grip=(.12,.85,5.15), blade=((0,.38,-.92),(1,0,0)), turn=360,
    footR=(.5,.3,1.0,0,45), footL=(-.45,-1.5,1.35,0,95))),
 (3.345, dict(grip=(.12,1.95,3.95))),
 (3.42, dict(hip=(0,.0,1.12), hipR=(0,-20,0), chestR=(0,-22,0), headR=(0,-20,0), grip=(.12,1.62,2.15), blade=((0,.16,-.98),(1,0,0)), elbR=(1,-.5,-.7), elbL=(-1,-.5,-.7), rev=1, two=1,
    footR=(.55,1.0,0,-6,0), footL=(-.5,-1.3,0,8,62))),
 # D. kneel, breathe while the lotus blooms, lift the eyes, pull the sword out, flick the frost off
 (3.50, dict(hip=(0,.05,1.04), hipR=(0,-23,0), chestR=(0,-26,0), headR=(0,-34,0), grip=(.12,1.62,1.98), two=1, lh=(-.9,1.3,2.5), lthumb=(0,.4,1), elbL=(-1,-.5,-.7))),
 (3.72, dict(hip=(0,.0,1.14), hipR=(0,-15,0), chestR=(0,-17,0), headR=(0,-30,0), grip=(.12,1.6,2.05), two=.12, lh=(-1.6,1.15,2.55))),
 (4.10, dict(hip=(0,-.02,1.17), hipR=(0,-12,0), chestR=(0,-12,0), headR=(0,-14,0), two=0, lh=(-2.0,.95,2.85), lthumb=(-.2,.3,1), elbL=(-.8,-.6,-.6), grip=(.12,1.58,2.08), blade=((0,.16,-.98),(1,0,0)))),
 (4.36, dict(hip=(0,.03,1.13), hipR=(-2,-15,0), chestR=(-2,-16,0), headR=(0,4,0), grip=(.12,1.58,2.06), blade=((0,.16,-.98),(1,0,0)), rev=1, two=0, turn=360, lh=(-1.95,1.0,2.95),
    footR=(.55,1.0,0,-6,0), footL=(-.5,-1.3,0,8,62), elbR=(1,-.5,-.7), elbL=(-1,-.5,-.7))),
 (4.55, dict(hip=(.02,.1,1.62), hipR=(10,-8,0), chestR=(14,-2,0), headR=(0,2,0), grip=(-.1,1.45,4.15), blade=((-.6,.35,-.7),(.8,.2,-.5)), rev=.6, lh=(-1.6,.95,3.0),
    footL=(-.6,-.95,0,14,35))),
 (4.67, dict(grip=(.0,1.4,3.95), blade=((-.85,.35,.35),(.3,-.3,.9)), rev=0, two=0, hipR=(14,-6,0), chestR=(20,2,0))),
 (4.77, dict(hip=(.05,.12,1.86), hipR=(-10,-6,0), chestR=(-14,-4,0), headR=(-6,-4,0), grip=(1.75,1.0,2.9), blade=((.72,.62,-.32),(.4,-.1,.9)), lh=(-1.45,.5,2.7), lthumb=(-.2,1,.2), elbR=(1,-.6,-.4), elbL=(-1,-.6,-.4))),
 (4.92, dict(hip=(.05,.08,1.92), hipR=(-16,-4,0), chestR=(-18,-2,0), headR=(-8,-3,0), grip=(1.98,.25,2.55), blade=((.72,.42,-.4),(.4,-.1,.9)), lh=(-1.5,.4,2.65), footR=(.62,.35,.18,-14,12), footL=(-.56,-.7,0,18,14))),
 (5.12, dict(hip=(.02,.02,2.02), hipR=(-2,-3,0), chestR=(-4,-2,0), headR=(-2,-1,0), grip=(1.7,.4,2.5), blade=((.4,.75,-.4),(.2,.3,.9)), footR=(.62,-.25,0,-26,0), footL=(-.52,.3,.05,8,0))),
 (5.40, dict(turn=360, hip=(0,0,2.08), hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), grip=(1.45,.55,2.55), blade=((.15,.9,-.35),(0,.35,.9)),
    elbR=(1,-.8,-.4), elbL=(-1,-.7,-.3), lh=(-1.35,.35,2.45), lthumb=(.3,1,.1), two=0, rev=0, footR=(.62,-.35,0,-28,0), footL=(-.52,.4,0,8,0))),
]
# root motion (t, forward, up)
ROOT = [(0,0,0),(1.86,0,0),(1.93,4,0),(2.02,20,0),(2.12,21,0),(2.6,21.2,0),(2.68,21.3,1.2),(2.84,22.2,6.4),(3.05,23.2,9.9),(3.2,23.6,10.5),(3.3,23.7,9.6),(3.42,24,0),(5.4,24,0)]
# follow-through: these channels trail the hips by a few ms
LAG = dict(chestR=.02, headR=.05, lh=.05, elbL=.05, elbR=.02)
