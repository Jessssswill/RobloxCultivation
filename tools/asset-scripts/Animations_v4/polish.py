import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n, (s.count(a), a[:90]); s=s.replace(a,b)
# 2. Horizontal: no T-pose. Left hand comes in to the chest (sword-finger), right elbow keeps a little bend.
rep('''RUA = { 92, 0, 72 }, RLA = { 4, 0, 0 }, RH = { 0, 0, 16 },
				LUA = { 30, 0, -60 }, LLA = { 25, 0, 0 }''','''RUA = { 92, 0, 72 }, RLA = { 8, 0, 0 }, RH = { 0, 0, 16 },
				LUA = { 35, 0, -28 }, LLA = { 85, 0, 0 }''')
rep('''RUA = { 90, 0, 88 }, RLA = { 10, 0, 0 }, RH = { 0, 0, 22 },
				LUA = { 34, 0, -66 }, LLA = { 22, 0, 0 }''','''RUA = { 88, 0, 84 }, RLA = { 26, 0, 0 }, RH = { 0, 0, 32 },
				LUA = { 30, 0, -22 }, LLA = { 98, 0, 0 }''')
rep('''RUA = { 70, 0, 45 }, RLA = { 28, 0, 0 }, RH = { 5, 0, 8 },
				LUA = { 20, 0, -35 }, LLA = { 30, 0, 0 }''','''RUA = { 70, 0, 45 }, RLA = { 30, 0, 0 }, RH = { 5, 0, 8 },
				LUA = { 18, 0, -22 }, LLA = { 65, 0, 0 }''')
# 1. Diagonal: rear arm counterbalances with a soft elbow instead of a straight stick
rep('''LUA = { -25, 0, -50 }, LLA = { 20, 0, 0 }, RUL = { 48, 0, 0 }''','''LUA = { -25, 0, -50 }, LLA = { 42, 0, 0 }, RUL = { 48, 0, 0 }''')
rep('''LUA = { -32, 0, -56 }, LLA = { 18, 0, 0 }, RUL = { 52, 0, 0 }''','''LUA = { -32, 0, -56 }, LLA = { 40, 0, 0 }, RUL = { 52, 0, 0 }''')
# 3. Rising: finish with a bent elbow and the rear hand drawing an arc, not a stiff pointing-at-the-sky arm
rep('''RUA = { 165, 0, 18 }, RLA = { 8, 0, 0 }, RH = { 25, 0, 0 },
				LUA = { -30, 0, -55 }, LLA = { 15, 0, 0 }''','''RUA = { 165, 0, 18 }, RLA = { 12, 0, 0 }, RH = { 25, 0, 0 },
				LUA = { -30, 0, -55 }, LLA = { 40, 0, 0 }''')
rep('''RUA = { 178, 0, -8 }, RLA = { 14, 0, 0 }, RH = { 35, 0, 0 },
				LUA = { -36, 0, -60 }, LLA = { 15, 0, 0 }''','''RUA = { 172, 0, -8 }, RLA = { 26, 0, 0 }, RH = { 40, 0, 0 },
				LUA = { -36, 0, -60 }, LLA = { 45, 0, 0 }''')
# 4. Thrust: classic jian bow-stance thrust, rear hand arcs up over the head (sword-finger), instead of hanging back
rep('''RUA = { 94, 0, 4 }, RLA = { 0, 0, 0 }, RH = { -4, 0, 0 },
				LUA = { -35, 0, -60 }, LLA = { 10, 0, 0 }, RUL = { 62, 0, 0 }, RLL = { -50, 0, 0 }, LUL = { -38, 0, 0 }, LLL = { -8, 0, 0 } }, snap = true },''','''RUA = { 94, 0, 4 }, RLA = { 0, 0, 0 }, RH = { -4, 0, 0 },
				LUA = { 150, 0, -42 }, LLA = { 45, 0, 0 }, RUL = { 62, 0, 0 }, RLL = { -50, 0, 0 }, LUL = { -38, 0, 0 }, LLL = { -8, 0, 0 } }, snap = true },''', 2)
rep('''RUA = { 96, 0, 2 }, RLA = { 0, 0, 0 }, RH = { -4, 0, 0 },
				LUA = { -38, 0, -63 }, LLA = { 10, 0, 0 }, RUL = { 64, 0, 0 }, RLL = { -52, 0, 0 }, LUL = { -40, 0, 0 }, LLL = { -8, 0, 0 } } },''','''RUA = { 96, 0, 2 }, RLA = { 0, 0, 0 }, RH = { -4, 0, 0 },
				LUA = { 155, 0, -40 }, LLA = { 48, 0, 0 }, RUL = { 64, 0, 0 }, RLL = { -52, 0, 0 }, LUL = { -40, 0, 0 }, LLL = { -8, 0, 0 } } },''', 2)
open(p,'w').write(s)
print("ok")
s=open(p).read()
# 4b. Thrust/SkillZ aim: coil by turning RIGHT (right side pulled back, left sword-finger aimed at the target), then
# unwind LEFT so the right shoulder drives forward; arm raised to cancel the forward lean so the tip lands at chest height.
rep('''{ LT = { 6, 38, 0, 0, -0.36, 0.42 }, UT = { 8, 34, 0 }, RUA = { 8, 0, 32 }, RLA = { 108, 0, 0 }, RH = { -18, 0, 0 },
				LUA = { 88, 0, -4 }, LLA = { 3, 0, 0 }''','''{ LT = { 6, -30, 0, 0, -0.36, 0.42 }, UT = { 8, -26, 0 }, RUA = { 8, 0, 32 }, RLA = { 108, 0, 0 }, RH = { -18, 0, 0 },
				LUA = { 86, 0, -50 }, LLA = { 3, 0, 0 }''', 2)
rep('''{ LT = { 4, 35, 0, 0, -0.3, 0.35 }, UT = { 6, 30, 0 }, RUA = { 15, 0, 30 }, RLA = { 100, 0, 0 }, RH = { -15, 0, 0 },
				LUA = { 85, 0, -5 }, LLA = { 5, 0, 0 }''','''{ LT = { 4, -27, 0, 0, -0.3, 0.35 }, UT = { 6, -23, 0 }, RUA = { 15, 0, 30 }, RLA = { 100, 0, 0 }, RH = { -15, 0, 0 },
				LUA = { 84, 0, -46 }, LLA = { 5, 0, 0 }''')
rep('''{ LT = { -8, -18, 0, 0, -0.55, -1.0 }, UT = { -14, -25, 0 }, RUA = { 94, 0, 4 }''','''{ LT = { -8, 6, 0, 0, -0.55, -1.0 }, UT = { -14, 6, 0 }, RUA = { 112, 0, 6 }''', 2)
rep('''{ LT = { -9, -20, 0, 0, -0.6, -1.08 }, UT = { -16, -28, 0 }, RUA = { 96, 0, 2 }''','''{ LT = { -9, 7, 0, 0, -0.6, -1.08 }, UT = { -16, 7, 0 }, RUA = { 114, 0, 4 }''', 2)
rep('''{ 0.34, { LT = { 0, 8, 0, 0, -0.5, -0.3 }, UT = { -4, 0, 0 }, RUA = { 60, 0, 14 }''','''{ 0.34, { LT = { 0, -10, 0, 0, -0.5, -0.3 }, UT = { -4, -8, 0 }, RUA = { 66, 0, 14 }''')
open(p,'w').write(s)
print("ok2")
