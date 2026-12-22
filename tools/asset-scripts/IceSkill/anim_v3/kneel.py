# Stretches the kneel so that "sword lands -> ice shatters" lasts KNEEL seconds (will, 2026-12-22: 2.5 s, "Frozen Domain").
# keys.py keeps the original 1.05 s timing because the Blender preview (VFX/IceSkill/bloom_v4/caster_v4.py) stretches it the same way.
import keys, anim
KNEEL = 2.5
PLANT, SHATTER, DEEP = 3.42, 4.47, 3.80  # beats in keys.py: sword in the ground / everything breaks / lowest part of the kneel
def stretch(kneel=KNEEL):
    """everything after the deepest kneel moves back; he stays bowed and only looks up right before the break. Returns the added seconds"""
    x = kneel-(SHATTER-PLANT); mv = lambda t: t+x if t > DEEP+.01 else t
    K = [(mv(t), dict(d)) for t, d in keys.KEYS]
    if x > 1:  # slow breath in the middle so the long hold is not frozen
        i = next(i for i, (t, _) in enumerate(K) if t > DEEP+.01)
        K.insert(i, (DEEP+x*.5, dict(hip=(0,.02,1.08), hipR=(7,-18,0), chestR=(9,-19,0), headR=(0,-31,0), lh=(-1.98,.46,2.36))))
        K.insert(i+1, (DEEP+x*.95, dict(hip=(0,.0,1.12), hipR=(6,-16,0), chestR=(8,-16,0), headR=(0,-28,0), grip=(.4,1.7,2.04), blade=((0,.16,-.98),(1,0,0)), lh=(-2.0,.42,2.4), rev=1, turn=360)))
    keys.KEYS = K; keys.ROOT = [(mv(t), f, u) for t, f, u in keys.ROOT]; keys.DUR += x
    return x
