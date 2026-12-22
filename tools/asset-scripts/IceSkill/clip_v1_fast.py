# Ice Lotus: Thousand Blades (冰莲·千刃绽) -- pose keys for SwordCombo-style procedural animation.
# Pose per joint: {pitchX, yawY, rollZ (deg), x, y, z (studs)}. Conventions: LT yaw + = turn left, pitch - = lean forward,
# RUA pitch + = arm forward/up, roll + = arm out to the right; blade runs along the forearm (RH tilts it).
# ROOT = root motion of the whole character (forward studs, up studs) the client applies to HumanoidRootPart.
READY = dict(LT=[0, 10, 0, 0, -0.1, 0], UT=[0, 15, 0], RUA=[45, 0, 10], RLA=[35, 0, 0], RH=[10, 0, 0],
             LUA=[15, 0, -15], LLA=[25, 0, 0], RUL=[10, 0, 0], RLL=[-10, 0, 0], LUL=[-8, 0, 0], LLL=[-6, 0, 0])
HORSE = dict(RUL=[38, 0, 22], RLL=[-46, 0, 0], RF=[8, 0, 0], LUL=[38, 0, -22], LLL=[-46, 0, 0], LF=[8, 0, 0])
def P(**kw):
    d = {}
    for k, v in kw.items(): d[k] = list(v)
    return d
KEYS = [
    # --- A: 抹剑 present the blade, two fingers wipe it from guard to tip (frost runs along the blade)
    (0.00, P(**READY)),
    (0.20, P(LT=[-4, -8, 0, 0, -0.75, 0], UT=[6, 8, 0], H=[8, 22, 0], RUA=[88, 0, -38], RLA=[30, 0, 0], RH=[0, 0, -70],
             LUA=[72, 0, 32], LLA=[58, 0, 0], LH=[0, 0, 0], **HORSE)),
    (0.52, P(LT=[-4, -14, 0, 0, -0.8, 0], UT=[4, 10, 0], H=[10, 40, 0], RUA=[90, 0, -40], RLA=[28, 0, 0], RH=[0, 0, -72],
             LUA=[86, 0, -62], LLA=[8, 0, 0], LH=[0, 0, 0], **HORSE), {"ease": "in"}),
    (0.66, P(LT=[-4, -15, 0, 0, -0.82, 0], UT=[4, 11, 0], H=[10, 42, 0], RUA=[90, 0, -41], RLA=[27, 0, 0], RH=[0, 0, -73],
             LUA=[88, 0, -66], LLA=[6, 0, 0], LH=[0, 0, 0], **HORSE)),
    # --- B: 瞬斩 crouch, blink forward, one horizontal draw-cut; end held past the enemy (the cut lands a beat later)
    (0.78, P(LT=[-26, 30, 0, 0, -1.1, 0.2], UT=[-10, 25, 0], H=[28, -40, 0], RUA=[25, 0, -55], RLA=[40, 0, 0], RH=[-60, 0, 0],
             LUA=[30, 0, 20], LLA=[70, 0, 0], RUL=[60, 0, 6], RLL=[-75, 0, 0], LUL=[-30, 0, -6], LLL=[-30, 0, 0])),
    (0.80, P(LT=[-28, 32, 0, 0, -1.12, 0.22], UT=[-11, 27, 0], H=[29, -42, 0], RUA=[24, 0, -57], RLA=[42, 0, 0], RH=[-62, 0, 0],
             LUA=[30, 0, 20], LLA=[72, 0, 0], RUL=[62, 0, 6], RLL=[-77, 0, 0], LUL=[-31, 0, -6], LLL=[-31, 0, 0])),
    (0.86, P(LT=[-22, 0, 0, 0, -1.05, -0.1], UT=[-9, -5, 0], RUA=[70, 0, 0], RLA=[25, 0, 0], RH=[-20, 0, 0]), {"bd": True, "ease": "in"}),
    (0.92, P(LT=[-18, -25, 0, 0, -1.0, -0.4], UT=[-8, -20, 0], H=[16, 45, 0], RUA=[55, 0, 72], RLA=[2, 0, 0], RH=[-10, 0, 0],
             LUA=[-20, 0, -60], LLA=[15, 0, 0], RUL=[70, 0, 0], RLL=[-60, 0, 0], LUL=[-40, 0, 0], LLL=[-20, 0, 0]), {"snap": True}),
    (1.14, P(LT=[-20, -28, 0, 0, -1.05, -0.45], UT=[-9, -23, 0], H=[18, 50, 0], RUA=[50, 0, 76], RLA=[2, 0, 0], RH=[-14, 0, 0],
             LUA=[-24, 0, -64], LLA=[15, 0, 0], RUL=[72, 0, 0], RLL=[-62, 0, 0], LUL=[-42, 0, 0], LLL=[-20, 0, 0])),
    # --- C: 腾空 leap with a full turn, both hands raise the sword overhead, then drive it down into the ground
    (1.30, P(LT=[10, 220, 0, 0, 0, 0], UT=[5, 0, 0], H=[-10, 0, 0], RUA=[150, 0, 25], RLA=[40, 0, 0], RH=[20, 0, 0],
             LUA=[150, 0, -20], LLA=[50, 0, 0], RUL=[50, 0, 0], RLL=[-90, 0, 0], LUL=[20, 0, 0], LLL=[-60, 0, 0]), {"ease": "in"}),
    (1.52, P(LT=[12, 360, 0, 0, 0, 0], UT=[12, 0, 0], H=[-20, 0, 0], RUA=[172, 0, 8], RLA=[25, 0, 0], RH=[30, 0, 0],
             LUA=[172, 0, -8], LLA=[30, 0, 0], RUL=[40, 0, 0], RLL=[-80, 0, 0], LUL=[10, 0, 0], LLL=[-50, 0, 0])),
    (1.64, P(LT=[14, 360, 0, 0, 0, 0], UT=[14, 0, 0], H=[-22, 0, 0], RUA=[176, 0, 6], RLA=[22, 0, 0], RH=[32, 0, 0],
             LUA=[176, 0, -6], LLA=[28, 0, 0], RUL=[38, 0, 0], RLL=[-78, 0, 0], LUL=[8, 0, 0], LLL=[-48, 0, 0])),
    (1.78, P(LT=[-12, 360, 0, 0, -1.15, -0.3], UT=[-12, 0, 0], H=[24, 0, 0], RUA=[62, 0, -6], RLA=[6, 0, 0], RH=[8, 0, 0],
             LUA=[46, 0, 14], LLA=[10, 0, 0], RUL=[85, 0, 0], RLL=[-85, 0, 0], RF=[0, 0, 0], LUL=[-15, 0, 0], LLL=[-105, 0, 0], LF=[30, 0, 0]), {"snap": True}),
    # --- D: 绽放 kneel and hold while the ice lotus blooms, rise as it shatters, flick the frost off the blade
    (2.55, P(LT=[-13, 360, 0, 0, -1.17, -0.32], UT=[-14, 0, 0], H=[30, 0, 0], RUA=[63, 0, -6], RLA=[6, 0, 0], RH=[8, 0, 0],
             LUA=[47, 0, 14], LLA=[10, 0, 0], RUL=[86, 0, 0], RLL=[-86, 0, 0], LUL=[-15, 0, 0], LLL=[-106, 0, 0], LF=[30, 0, 0])),
    (2.85, P(LT=[-6, 375, 0, 0, -0.5, 0], UT=[0, 10, 0], H=[0, -10, 0], RUA=[70, 0, 70], RLA=[20, 0, 0], RH=[0, 0, 30],
             LUA=[20, 0, -40], LLA=[30, 0, 0], RUL=[30, 0, 0], RLL=[-30, 0, 0], LUL=[-10, 0, 0], LLL=[-20, 0, 0]), {"snap": True}),
    (3.10, P(LT=[0, 368, 0, 0, -0.2, 0], UT=[0, 15, 0], RUA=[40, 0, 30], RLA=[30, 0, 0], RH=[0, 0, 10],
             LUA=[15, 0, -15], LLA=[25, 0, 0], RUL=[10, 0, 0], RLL=[-10, 0, 0], LUL=[-8, 0, 0], LLL=[-6, 0, 0])),
    (3.40, P(**{**READY, "LT": [0, 370, 0, 0, -0.1, 0]})),
]
DUR = 3.4
CONTACT = [0.92, 1.78, 2.62]
# root motion: (t, forward, up) linear between points, eased per segment in the game
ROOT = [(0, 0, 0), (0.80, 0, 0), (0.92, 20, 0), (1.14, 21, 0), (1.18, 21, 0), (1.45, 23, 10), (1.66, 23.5, 10.5), (1.78, 24, 0), (3.4, 24, 0)]
EVENTS = {  # times the client fires VFX/SFX beats
    "charge": 0.0, "wipe": 0.2, "hold": 0.6, "dash": 0.8, "cut": 0.92, "cutLand": 1.06, "leap": 1.18,
    "star": 1.5, "plunge": 1.7, "bloom": 1.78, "shatter": 2.62, "flick": 2.85, "finish": 3.4,
}
