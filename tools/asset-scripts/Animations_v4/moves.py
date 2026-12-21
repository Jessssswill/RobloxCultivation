# Per-sword combo styles for SwordCombo (source of truth). Generates the Lua STYLES block and feeds the preview sim.
# Conventions (R15 Motor6D.Transform, degrees / studs):
#   LT  = {pitch (-: lean forward), yaw (+: turn LEFT), roll, x, y (-: crouch, +: airborne), z (-: forward)}
#   UT/H = {pitch, yaw, roll}
#   RUA = {pitch (+: arm forward/up, 90 = horizontal forward, 180 = straight up), 0, roll (+: out to the right)}
#   RLA/LLA = {elbow flex}, RH = {pitch (+: tip up/back), 0, roll (+: tip to the right)}
#   LUA = {pitch, 0, roll (-: out to the left)}; RUL/LUL = {hip flex (+: thigh forward)}; RLL/LLL = {knee (-: bend)}
import math, copy

THIGH = SHIN = 1.15

def ext(h, k):
    return THIGH * math.cos(math.radians(h)) + SHIN * math.cos(math.radians(h + k))

def ground_y(p):
    """Root drop that keeps the lower foot on the floor for these leg angles."""
    r = ext(p.get("RUL", [0])[0], p.get("RLL", [0])[0])
    l = ext(p.get("LUL", [0])[0], p.get("LLL", [0])[0])
    return -(THIGH + SHIN - max(r, l))

READY = {"LT": [0, 10, 0, 0, -0.1, 0], "UT": [0, 15, 0], "RUA": [45, 0, 10], "RLA": [35, 0, 0], "RH": [10, 0, 0],
         "LUA": [15, 0, -15], "LLA": [25, 0, 0], "RUL": [10, 0, 0], "RLL": [-10, 0, 0], "LUL": [-8, 0, 0], "LLL": [-6, 0, 0]}
SEAL = [80, 0, -45]

def P(base=None, **kw):
    p = copy.deepcopy(base) if base else {}
    for k, v in kw.items():
        p[k] = list(v)
    return p

def legs(rul, rll, lul, lll):
    return {"RUL": [rul, 0, 0], "RLL": [rll, 0, 0], "LUL": [lul, 0, 0], "LLL": [lll, 0, 0]}

def pose(lt=None, auto_y=True, **kw):
    """lt = [pitch, yaw, roll, x, z] (y filled from the legs) or a full 6-list with auto_y False"""
    p = {k: list(v) for k, v in kw.items() if k not in ("L",)}
    if "L" in kw: p.update(kw["L"])
    if lt is not None:
        if auto_y:
            pitch, yaw, roll, x, z = lt
            p["LT"] = [pitch, yaw, roll, x, round(ground_y(p), 3), z]
        else:
            p["LT"] = list(lt)
    return p

def K(t, p, **flags):
    return {"t": t, "p": p, **flags}

def yawed(p, dy):
    """same pose, turned dy degrees more (for spins: keeps keys continuous past 360)"""
    q = copy.deepcopy(p)
    q["LT"][1] += dy
    return q

def ready_turned(dy):
    return yawed(READY, dy)

# ---------------------------------------------------------------- base jian cuts (v4, ported from SwordCombo.lua)
import sim as _sim

def from_lua(path):
    clips, lag = _sim.load(path)
    out = {}
    for c in clips:
        keys = []
        for k in c["keys"]:
            arr = k["_arr"] if isinstance(k, dict) else k
            fl = {f: k[f] for f in ("snap", "bd", "ease") if isinstance(k, dict) and f in k}
            keys.append(K(arr[0], copy.deepcopy(arr[1]), **fl))
        c2 = {f: c[f] for f in c if f != "keys"}
        c2["keys"] = keys
        out[c["name"]] = c2
    return out

# ---------------------------------------------------------------- new signature moves
def spin(name, stance, arm_pitch, dur=0.9, heavy=False, left_arm=None, lift_leg=False, rise=0.0):
    """full 360 horizontal spin cut (turns right, blade held out to the right). contact when the blade passes the front."""
    st = {"mid": (20, -30, 15, -30), "low": (50, -82, 38, -72), "up": (6, -6, -4, -8)}[stance]
    wide = {"mid": (35, -40, -25, -15), "low": (58, -70, -30, -40), "up": (8, -8, -6, -40 if lift_leg else -8)}[stance]
    la = left_arm or [60, 0, -25]
    lla = 80 if left_arm is None else 45
    s = dur / 0.9
    keys = [
        K(0, READY),
        K(0.14 * s, pose([0, 45, 0, 0, 0.1], RUA=[88, 0, -70], RLA=[40, 0, 0], RH=[0, 0, -15], UT=[0, 35, 4], LUA=la, LLA=[lla, 0, 0],
                         H=[0, -40, 0], L=legs(*st))),
        K(0.2 * s, pose([0, 52, 0, 0, 0.12], RUA=[88, 0, -76], RLA=[44, 0, 0], RH=[0, 0, -18], UT=[0, 40, 5], LUA=la, LLA=[lla, 0, 0],
                        H=[0, -45, 0], L=legs(*st))),
        K(0.3 * s, pose([0, -140, 0, 0, 0], RUA=[arm_pitch, 0, 40], RLA=[14, 0, 0], RH=[0, 0, 8], UT=[0, -15, -4], LUA=la, LLA=[lla, 0, 0],
                        H=[0, -25, 0], L=legs(st[0] * 0.6, st[1] * 0.6, st[2] * 0.4, st[3] * 1.3)), ease="in"),
        K(0.4 * s, pose([0, -322, 0, 0, -0.35], RUA=[arm_pitch, 0, 48], RLA=[6, 0, 0], RH=[0, 0, 14], UT=[-6, -12, -6], LUA=la, LLA=[lla, 0, 0],
                        H=[0, 8, 0], L=legs(*wide))),
        K(0.52 * s, pose([0, -372, 0, 0, -0.4], RUA=[arm_pitch - 4, 0, 80], RLA=[22, 0, 0], RH=[0, 0, 30], UT=[-6, -28, -8], LUA=la, LLA=[lla, 0, 0],
                         H=[0, 25, 0], L=legs(*wide))),
        K(0.72 * s, pose([0, -356, 0, 0, -0.15], RUA=[70, 0, 40], RLA=[30, 0, 0], RH=[5, 0, 10], UT=[0, 6, 0], LUA=[20, 0, -20], LLA=[50, 0, 0],
                         H=[0, -8, 0], L=legs(15, -18, -10, -10))),
        K(dur, ready_turned(-360)),
    ]
    if rise:
        for k in keys[2:5]:
            k["p"]["LT"][4] += rise
    return {"name": name, "dur": dur, "contact": [0.4 * s], "trail": [0.24 * s, 0.56 * s], "lunge": [99, 0],
            "fx": {"roll": 0, "dir": 1, "reach": 7.5, "spin": True}, "heavy": heavy, "plant": True, "aoe": True, "keys": keys}

def leap(name, height, dur=1.0, heavy=True):
    s = dur / 1.0
    crouch = legs(45, -78, 35, -66)
    tuck = legs(65, -105, 35, -85)
    land = legs(62, -56, -32, -18)
    keys = [
        K(0, READY),
        K(0.16 * s, pose([4, -8, 0, 0, 0.15], UT=[10, -10, 0], RUA=[160, 0, 25], RLA=[82, 0, 0], RH=[30, 0, 0], LUA=[60, 0, -30], LLA=[60, 0, 0], L=crouch)),
        K(0.22 * s, pose([5, -9, 0, 0, 0.16], UT=[12, -12, 0], RUA=[164, 0, 25], RLA=[86, 0, 0], RH=[32, 0, 0], LUA=[62, 0, -32], LLA=[62, 0, 0], L=crouch)),
        K(0.32 * s, pose([0, -4, 0, 0, height, -0.2], auto_y=False, UT=[14, -6, 0], RUA=[176, 0, 15], RLA=[48, 0, 0], RH=[40, 0, 0],
                         LUA=[125, 0, -55], LLA=[30, 0, 0], L=tuck), ease="in"),
        K(0.39 * s, pose([-4, 0, 0, 0, height * 0.75, -0.45], auto_y=False, UT=[2, 0, 0], RUA=[158, 0, 8], RLA=[30, 0, 0], RH=[28, 0, 0],
                         LUA=[90, 0, -60], LLA=[30, 0, 0], L=legs(55, -80, 20, -60))),
        K(0.46 * s, pose([-10, 4, 0, 0, -0.75], UT=[-28, 4, 0], RUA=[108, 0, 0], RLA=[4, 0, 0], RH=[-12, 0, 0],
                         LUA=[-30, 0, -55], LLA=[40, 0, 0], L=land), snap=True),
        K(0.6 * s, pose([-11, 5, 0, 0, -0.8], UT=[-30, 5, 0], RUA=[102, 0, -2], RLA=[4, 0, 0], RH=[-16, 0, 0],
                        LUA=[-34, 0, -58], LLA=[40, 0, 0], L=land)),
        K(0.8 * s, pose([-4, 8, 0, 0, -0.35], UT=[-10, 10, 0], RUA=[55, 0, 5], RLA=[25, 0, 0], RH=[0, 0, 0],
                        LUA=[0, 0, -30], LLA=[40, 0, 0], L=legs(35, -32, -18, -12))),
        K(dur, READY),
    ]
    # the land key drops the root a bit lower than the feet need: the knees "absorb" the impact
    return {"name": name, "dur": dur, "contact": [0.46 * s], "trail": [0.34 * s, 0.56 * s], "lunge": [99, 0],
            "fx": {"roll": 90, "dir": -1, "reach": 7, "slam": True}, "heavy": heavy, "plant": True, "keys": keys}

def overhead(name, dur=0.74):
    s = dur / 0.74
    keys = [
        K(0, READY),
        K(0.14 * s, pose([2, -10, 0, 0, 0.15], UT=[8, -10, 0], RUA=[165, 0, 20], RLA=[85, 0, 0], RH=[30, 0, 0], LUA=[70, 0, -30], LLA=[90, 0, 0],
                         L=legs(-5, -10, 15, -22))),
        K(0.18 * s, pose([3, -11, 0, 0, 0.16], UT=[11, -11, 0], RUA=[168, 0, 20], RLA=[90, 0, 0], RH=[33, 0, 0], LUA=[72, 0, -30], LLA=[92, 0, 0],
                         L=legs(-6, -12, 16, -24))),
        K(0.225 * s, {"UT": [-4, -4, 0], "RUA": [132, 0, 10], "RLA": [30, 0, 0], "RH": [26, 0, 0]}, bd=True, ease="in"),
        K(0.27 * s, pose([-6, 5, 0, 0, -0.45], UT=[-22, 5, 0], RUA=[98, 0, 0], RLA=[5, 0, 0], RH=[-10, 0, 0], LUA=[-20, 0, -45], LLA=[40, 0, 0],
                         L=legs(50, -45, -28, -12)), snap=True),
        K(0.36 * s, pose([-7, 6, 0, 0, -0.5], UT=[-26, 6, 0], RUA=[86, 0, -5], RLA=[8, 0, 0], RH=[-18, 0, 0], LUA=[-24, 0, -48], LLA=[42, 0, 0],
                         L=legs(53, -48, -30, -12))),
        K(0.52 * s, pose([-3, 8, 0, 0, -0.25], UT=[-10, 10, 0], RUA=[55, 0, 5], RLA=[28, 0, 0], RH=[0, 0, 0], LUA=[0, 0, -30], LLA=[45, 0, 0],
                         L=legs(30, -28, -15, -10))),
        K(dur, READY),
    ]
    return {"name": name, "dur": dur, "contact": [0.27 * s], "trail": [0.19 * s, 0.4 * s], "lunge": [0.2, 14],
            "fx": {"roll": 90, "dir": -1, "reach": 6.5}, "keys": keys}

def wrap_head(name, dur=0.82):
    """dao 'wrap the head' (chan tou): the blade circles behind the head, comes out on the left and cuts across to the right"""
    s = dur / 0.82
    keys = [
        K(0, READY),
        K(0.12 * s, pose([0, -15, 0, 0, 0.1], UT=[4, -20, 0], RUA=[150, 0, 35], RLA=[105, 0, 0], RH=[40, 0, 0], LUA=[60, 0, -35], LLA=[80, 0, 0],
                         L=legs(5, -12, 12, -20))),
        K(0.22 * s, pose([0, 15, 0, 0, 0.05], UT=[2, 20, 0], RUA=[165, 0, -35], RLA=[110, 0, 0], RH=[40, 0, 0], LUA=[50, 0, -45], LLA=[70, 0, 0],
                         L=legs(12, -22, 8, -24))),
        K(0.3 * s, pose([0, 32, 0, 0, 0], UT=[-2, 40, 6], RUA=[100, 0, -80], RLA=[55, 0, 0], RH=[0, 0, -15], LUA=[30, 0, -25], LLA=[85, 0, 0],
                        L=legs(22, -36, 14, -34)), ease="in"),
        K(0.38 * s, pose([0, -24, 0, 0, -0.35], UT=[-4, -38, -6], RUA=[92, 0, 72], RLA=[8, 0, 0], RH=[0, 0, 16], LUA=[35, 0, -28], LLA=[85, 0, 0],
                         L=legs(30, -30, -18, -18)), snap=True),
        K(0.48 * s, pose([0, -32, 0, 0, -0.4], UT=[-4, -50, -8], RUA=[88, 0, 84], RLA=[26, 0, 0], RH=[0, 0, 32], LUA=[30, 0, -22], LLA=[98, 0, 0],
                         L=legs(32, -32, -20, -18))),
        K(0.62 * s, pose([0, -12, 0, 0, -0.22], UT=[-2, -18, -3], RUA=[70, 0, 45], RLA=[30, 0, 0], RH=[5, 0, 8], LUA=[18, 0, -22], LLA=[65, 0, 0],
                         L=legs(20, -20, -12, -10))),
        K(dur, READY),
    ]
    return {"name": name, "dur": dur, "contact": [0.38 * s], "trail": [0.14 * s, 0.5 * s], "lunge": [0.3, 14],
            "fx": {"roll": 0, "dir": 1, "reach": 6.5}, "keys": keys}

def xcut(name, dur=0.8):
    s = dur / 0.8
    keys = [
        K(0, READY),
        K(0.12 * s, pose([0, -20, 0, 0, 0.22], UT=[10, -36, 7], RUA=[158, 0, 46], RLA=[76, 0, 0], RH=[30, 0, 0], LUA=[58, 0, -28], LLA=[72, 0, 0],
                         L=legs(-7, -15, 19, -23))),
        K(0.16 * s, {"LT": [-2, 12, 0, 0, -0.3, -0.2], "UT": [-6, 12, -3], "RUA": [122, 0, 10], "RLA": [24, 0, 0], "RH": [24, 0, 0]}, bd=True, ease="in"),
        K(0.2 * s, pose([-4, 22, 0, 0, -0.55], UT=[-12, 30, -8], RUA=[72, 0, -40], RLA=[8, 0, 0], RH=[-12, 0, 0], LUA=[-25, 0, -50], LLA=[42, 0, 0],
                        L=legs(48, -42, -28, -12)), snap=True),
        K(0.27 * s, pose([-4, 26, 0, 0, -0.6], UT=[-14, 36, -9], RUA=[48, 0, -62], RLA=[20, 0, 0], RH=[-22, 0, -28], LUA=[-28, 0, -52], LLA=[42, 0, 0],
                         L=legs(50, -44, -29, -12))),
        K(0.36 * s, pose([-2, -20, 0, 0, -0.5], UT=[-6, -35, 6], RUA=[150, 0, 50], RLA=[10, 0, 0], RH=[30, 0, 0], LUA=[40, 0, -30], LLA=[85, 0, 0],
                         L=legs(44, -40, -26, -12)), snap=True),
        K(0.46 * s, pose([-1, -24, 0, 0, -0.45], UT=[-4, -40, 8], RUA=[165, 0, 60], RLA=[20, 0, 0], RH=[35, 0, 0], LUA=[38, 0, -28], LLA=[90, 0, 0],
                         L=legs(42, -38, -24, -12))),
        K(0.62 * s, pose([0, -8, 0, 0, -0.2], UT=[-2, -10, 2], RUA=[90, 0, 30], RLA=[30, 0, 0], RH=[10, 0, 0], LUA=[20, 0, -25], LLA=[50, 0, 0],
                         L=legs(25, -24, -14, -10))),
        K(dur, READY),
    ]
    return {"name": name, "dur": dur, "contact": [0.2 * s, 0.36 * s], "trail": [0.14 * s, 0.5 * s], "lunge": [99, 0],
            "fx": {"roll": -40, "dir": -1, "reach": 6.5}, "heavy": True, "keys": keys}

def blaze_cleave(name, dur=1.1):
    """spinning jump chop: turn, spin 360 while rising, chop down on landing"""
    s = dur / 1.1
    keys = [
        K(0, READY),
        K(0.16 * s, pose([2, 40, 0, 0, 0.1], UT=[6, 30, 0], RUA=[150, 0, -20], RLA=[90, 0, 0], RH=[30, 0, 0], LUA=[60, 0, -30], LLA=[80, 0, 0],
                         H=[0, -35, 0], L=legs(40, -70, 30, -60))),
        K(0.36 * s, pose([0, -150, 0, 0, 1.1, -0.1], auto_y=False, UT=[10, -10, 0], RUA=[172, 0, 20], RLA=[60, 0, 0], RH=[38, 0, 0],
                         LUA=[120, 0, -60], LLA=[30, 0, 0], H=[0, -20, 0], L=legs(60, -100, 30, -80)), ease="in"),
        K(0.48 * s, pose([-2, -320, 0, 0, 0.8, -0.3], auto_y=False, UT=[4, -6, 0], RUA=[160, 0, 10], RLA=[30, 0, 0], RH=[28, 0, 0],
                         LUA=[100, 0, -60], LLA=[30, 0, 0], H=[0, 5, 0], L=legs(55, -85, 20, -60))),
        K(0.56 * s, pose([-10, -354, 0, 0, -0.75], UT=[-28, -6, 0], RUA=[108, 0, 0], RLA=[4, 0, 0], RH=[-12, 0, 0],
                         LUA=[-30, 0, -55], LLA=[40, 0, 0], H=[18, 8, 0], L=legs(62, -56, -32, -18)), snap=True),
        K(0.7 * s, pose([-11, -355, 0, 0, -0.8], UT=[-30, -5, 0], RUA=[102, 0, -2], RLA=[4, 0, 0], RH=[-16, 0, 0],
                        LUA=[-34, 0, -58], LLA=[40, 0, 0], H=[20, 6, 0], L=legs(62, -56, -32, -18))),
        K(0.9 * s, pose([-4, -352, 0, 0, -0.35], UT=[-10, 10, 0], RUA=[55, 0, 5], RLA=[25, 0, 0], RH=[0, 0, 0],
                        LUA=[0, 0, -30], LLA=[40, 0, 0], H=[6, -8, 0], L=legs(35, -32, -18, -12))),
        K(dur, ready_turned(-360)),
    ]
    return {"name": name, "dur": dur, "contact": [0.56 * s], "trail": [0.3 * s, 0.62 * s], "lunge": [99, 0],
            "fx": {"roll": 90, "dir": -1, "reach": 7.5, "slam": True, "spin": True}, "heavy": True, "plant": True, "aoe": True, "keys": keys}

# ---------------------------------------------------------------- styles
def build(lua_path=None):
    """base jian cuts come from base_clips.json (exported once from SwordCombo v4); lua_path only for re-exporting"""
    import json, os
    here = os.path.dirname(os.path.abspath(__file__))
    base = json.load(open(os.path.join(here, "base_clips.json")))
    D, Hz, R, T = base["Diagonal"], base["Horizontal"], base["Rising"], base["Thrust"]
    C = {
        "CloudSweep": spin("CloudSweep", "mid", 92),
        "Pirouette": spin("Pirouette", "up", 100, dur=0.85, left_arm=[150, 0, -35], lift_leg=True, rise=0.15),
        "DragonTail": spin("DragonTail", "low", 76, dur=1.0),
        "DragonDescends": leap("DragonDescends", 1.6, dur=1.1),
        "FallingPetal": leap("FallingPetal", 1.0, dur=0.95),
        "Overhead": overhead("Overhead"),
        "WrapHead": wrap_head("WrapHead"),
        "ThunderX": xcut("ThunderX"),
        "BlazeCleave": blaze_cleave("BlazeCleave"),
    }
    C.update({"Diagonal": D, "Horizontal": Hz, "Rising": R, "Thrust": T})
    # style: element it belongs to, time scale (>1 slower), walk-speed multiplier while swinging, damage per hit, hits
    STYLES = {
        "Moon": {"element": "Ice", "speed": 1.0, "move": 0.6, "dmg": 1.0,
                 "hits": [("Diagonal", {}), ("Horizontal", {}), ("CloudSweep", {}), ("Thrust", {"heavy": True})]},
        "Lightning": {"element": "Thunder", "speed": 0.78, "move": 0.7, "dmg": 0.75,
                      "hits": [("Diagonal", {}), ("Horizontal", {}), ("Rising", {}), ("Thrust", {"heavy": False}), ("ThunderX", {"dmg": 0.55})]},
        "Lotus": {"element": "Lotus", "speed": 0.92, "move": 0.65, "dmg": 1.0,
                  "hits": [("Rising", {}), ("Pirouette", {}), ("Diagonal", {}), ("FallingPetal", {"heavy": True})]},
        "Dragon": {"element": "Jade", "speed": 1.2, "move": 0.45, "dmg": 1.35,
                   "hits": [("Horizontal", {}), ("Diagonal", {}), ("DragonTail", {}), ("DragonDescends", {"heavy": True})]},
        "Blaze": {"element": "Fire", "speed": 1.05, "move": 0.55, "dmg": 1.15,
                  "hits": [("Overhead", {}), ("WrapHead", {}), ("Rising", {}), ("BlazeCleave", {"heavy": True})]},
    }
    return C, STYLES

def scaled(clip, k, over, style_move):
    c = copy.deepcopy(clip)
    c["dur"] = clip["dur"] * k
    c["contact"] = [x * k for x in clip["contact"]]
    c["trail"] = [x * k for x in clip["trail"]]
    if c["lunge"][0] < 90: c["lunge"] = [clip["lunge"][0] * k, clip["lunge"][1]]
    for key in c["keys"]:
        key["t"] = key["t"] * k
    c.update(over)
    if "move" not in over:
        c["move"] = style_move * (0.5 if c.get("heavy") else 1) * (0.6 if c.get("plant") else 1)
    c.pop("bdfilled", None)
    return c

def style_clips(C, STYLES, name):
    st = STYLES[name]
    out = []
    for i, (cn, over) in enumerate(st["hits"]):
        c = scaled(C[cn], st["speed"], over, st["move"])
        c["name"] = f"{name}{i + 1}_{cn}"
        c["dmg"] = over.get("dmg", st["dmg"])
        out.append(c)
    return out

# ---------------------------------------------------------------- Lua emit
ORDER = ["LT", "UT", "H", "RUA", "RLA", "RH", "LUA", "LLA", "LH", "RUL", "RLL", "RF", "LUL", "LLL", "LF"]

def num(v):
    v = round(v, 3)
    if abs(v - round(v)) < 1e-9: return str(int(round(v)))
    return ("%.3f" % v).rstrip("0").rstrip(".")

def lua_pose(p):
    parts = []
    for j in ORDER:
        if j in p:
            vals = list(p[j])
            while len(vals) > 3 and abs(vals[-1]) < 1e-9: vals.pop()
            parts.append(f"{j} = {{ {', '.join(num(x) for x in vals)} }}")
    return "{ " + ", ".join(parts) + " }"

def lua_clip(c, indent="\t\t"):
    head = [f'name = "{c["name"]}"', f'dur = {num(c["dur"])}', "contact = { " + ", ".join(num(x) for x in c["contact"]) + " }",
            "trail = { " + ", ".join(num(x) for x in c["trail"]) + " }", "lunge = { " + ", ".join(num(x) for x in c["lunge"]) + " }"]
    fx = c["fx"]
    fxs = ", ".join(f"{k} = {('true' if v is True else num(v))}" for k, v in fx.items())
    head.append("fx = { " + fxs + " }")
    for f in ("heavy", "plant", "aoe"):
        if c.get(f): head.append(f"{f} = true")
    head.append(f'move = {num(c.get("move", 0.6))}')
    head.append(f'dmg = {num(c.get("dmg", 1))}')
    lines = [indent + "{", indent + "\t" + ", ".join(head) + ",", indent + "\t" + "keys = {"]
    for k in c["keys"]:
        fl = ""
        if k.get("snap"): fl += ", snap = true"
        if k.get("bd"): fl += ", bd = true"
        if k.get("ease"): fl += f', ease = "{k["ease"]}"'
        lines.append(indent + "\t\t" + f"{{ {num(k['t'])}, {lua_pose(k['p'])}{fl} }},")
    lines.append(indent + "\t},")
    lines.append(indent + "},")
    return "\n".join(lines)

def lua_styles(C, STYLES):
    out = ["SwordCombo.STYLES = {"]
    for name, st in STYLES.items():
        out.append(f"\t{name} = {{ -- {st['element']}: speed x{st['speed']}, damage x{st['dmg']}")
        for c in style_clips(C, STYLES, name):
            out.append(lua_clip(c))
        out.append("\t},")
    out.append("}")
    out.append("SwordCombo.ELEMENT_STYLE = { " + ", ".join(f'{st["element"]} = "{n}"' for n, st in STYLES.items()) + " }")
    return "\n".join(out)

if __name__ == "__main__":
    import sys
    C, S = build()
    print(lua_styles(C, S))
