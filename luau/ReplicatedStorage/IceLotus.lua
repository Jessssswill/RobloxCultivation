-- ModuleScript: ReplicatedStorage.IceLotus  (from tools/asset-scripts/IceSkill/gen_lua.py + clip.py; keep both in step)
-- Sky Sword (Element Ice) skill "Frozen Domain: Thousand Blades" 冰域·千刃绽: pose keys for SwordCombo, root motion, beat times.
local M = {}
M.NAME, M.HAN = "Frozen Domain: Thousand Blades", "冰域·千刃绽"
M.COOLDOWN = 12
M.CLIP = {
	name = "IceLotus", dur = 7.53, contact = { 2.4, 4.1, 6.6 }, trail = { 1.9, 4.08 }, lunge = { 99, 0 }, plant = true,
	keys = {
		{ 0, { LT = { 0, 10, 0, 0, -0.1, 0 }, UT = { 0, 15, 0 }, RUA = { 45, 0, 10 }, RLA = { 35, 0, 0 }, RH = { 10, 0, 0 }, LUA = { 15, 0, -15 }, LLA = { 25, 0, 0 }, RUL = { 10, 0, 0 }, RLL = { -10, 0, 0 }, LUL = { -8, 0, 0 }, LLL = { -6, 0, 0 }, H = { 0, -18.75, 0 } } },
		{ 0.55, { LT = { -4, -8, 0, 0, -0.75, 0 }, UT = { 6, 8, 0 }, H = { 8, 22, 0 }, RUA = { 88, 0, -38 }, RLA = { 30, 0, 0 }, RH = { 0, 0, -70 }, LUA = { 72, 0, 32 }, LLA = { 58, 0, 0 }, LH = { 0, 0, 0 }, RUL = { 38, 0, 22 }, RLL = { -46, 0, 0 }, RF = { 8, 0, 0 }, LUL = { 38, 0, -22 }, LLL = { -46, 0, 0 }, LF = { 8, 0, 0 } } },
		{ 1.4, { LT = { -4, -14, 0, 0, -0.8, 0 }, UT = { 4, 10, 0 }, H = { 10, 40, 0 }, RUA = { 90, 0, -40 }, RLA = { 28, 0, 0 }, RH = { 0, 0, -72 }, LUA = { 86, 0, -62 }, LLA = { 8, 0, 0 }, LH = { 0, 0, 0 }, RUL = { 38, 0, 22 }, RLL = { -46, 0, 0 }, RF = { 8, 0, 0 }, LUL = { 38, 0, -22 }, LLL = { -46, 0, 0 }, LF = { 8, 0, 0 } }, ease = "in" },
		{ 1.62, { LT = { -4, -15, 0, 0, -0.82, 0 }, UT = { 4, 11, 0 }, H = { 10, 42, 0 }, RUA = { 90, 0, -41 }, RLA = { 27, 0, 0 }, RH = { 0, 0, -73 }, LUA = { 88, 0, -66 }, LLA = { 6, 0, 0 }, LH = { 0, 0, 0 }, RUL = { 38, 0, 22 }, RLL = { -46, 0, 0 }, RF = { 8, 0, 0 }, LUL = { 38, 0, -22 }, LLL = { -46, 0, 0 }, LF = { 8, 0, 0 } } },
		{ 1.85, { LT = { -26, 30, 0, 0, -1.1, 0.2 }, UT = { -10, 25, 0 }, H = { 28, -40, 0 }, RUA = { 25, 0, -55 }, RLA = { 40, 0, 0 }, RH = { -60, 0, 0 }, LUA = { 30, 0, 20 }, LLA = { 70, 0, 0 }, RUL = { 60, 0, 6 }, RLL = { -75, 0, 0 }, LUL = { -30, 0, -6 }, LLL = { -30, 0, 0 } } },
		{ 1.9, { LT = { -28, 32, 0, 0, -1.12, 0.22 }, UT = { -11, 27, 0 }, H = { 29, -42, 0 }, RUA = { 24, 0, -57 }, RLA = { 42, 0, 0 }, RH = { -62, 0, 0 }, LUA = { 30, 0, 20 }, LLA = { 72, 0, 0 }, RUL = { 62, 0, 6 }, RLL = { -77, 0, 0 }, LUL = { -31, 0, -6 }, LLL = { -31, 0, 0 } } },
		{ 1.96, { LT = { -22, 0, 0, 0, -1.05, -0.1 }, UT = { -9, -5, 0 }, RUA = { 70, 0, 0 }, RLA = { 25, 0, 0 }, RH = { -20, 0, 0 }, H = { 22.5, 1.5, 0, 0, 0, 0 }, LUA = { 5, 0, -20, 0, 0, 0 }, LLA = { 43.5, 0, 0, 0, 0, 0 }, RUL = { 66, 0, 3, 0, 0, 0 }, RLL = { -68.5, 0, 0, 0, 0, 0 }, LUL = { -35.5, 0, -3, 0, 0, 0 }, LLL = { -25.5, 0, 0, 0, 0, 0 } }, ease = "in" },
		{ 2.02, { LT = { -18, -25, 0, 0, -1, -0.4 }, UT = { -8, -20, 0 }, H = { 16, 45, 0 }, RUA = { 55, 0, 72 }, RLA = { 2, 0, 0 }, RH = { -10, 0, 0 }, LUA = { -20, 0, -60 }, LLA = { 15, 0, 0 }, RUL = { 70, 0, 0 }, RLL = { -60, 0, 0 }, LUL = { -40, 0, 0 }, LLL = { -20, 0, 0 } }, snap = true },
		{ 2.55, { LT = { -20, -28, 0, 0, -1.05, -0.45 }, UT = { -9, -23, 0 }, H = { 18, 50, 0 }, RUA = { 50, 0, 76 }, RLA = { 2, 0, 0 }, RH = { -14, 0, 0 }, LUA = { -24, 0, -64 }, LLA = { 15, 0, 0 }, RUL = { 72, 0, 0 }, RLL = { -62, 0, 0 }, LUL = { -42, 0, 0 }, LLL = { -20, 0, 0 } } },
		{ 2.8, { LT = { 10, 220, 0, 0, 0, 0 }, UT = { 5, 0, 0 }, H = { -10, 0, 0 }, RUA = { 150, 0, 25 }, RLA = { 40, 0, 0 }, RH = { 20, 0, 0 }, LUA = { 150, 0, -20 }, LLA = { 50, 0, 0 }, RUL = { 50, 0, 0 }, RLL = { -90, 0, 0 }, LUL = { 20, 0, 0 }, LLL = { -60, 0, 0 } }, ease = "in" },
		{ 3.08, { LT = { 12, 360, 0, 0, 0, 0 }, UT = { 12, 0, 0 }, H = { -20, 0, 0 }, RUA = { 172, 0, 8 }, RLA = { 25, 0, 0 }, RH = { 30, 0, 0 }, LUA = { 172, 0, -8 }, LLA = { 30, 0, 0 }, RUL = { 40, 0, 0 }, RLL = { -80, 0, 0 }, LUL = { 10, 0, 0 }, LLL = { -50, 0, 0 } } },
		{ 3.24, { LT = { 14, 360, 0, 0, 0, 0 }, UT = { 14, 0, 0 }, H = { -22, 0, 0 }, RUA = { 176, 0, 6 }, RLA = { 22, 0, 0 }, RH = { 32, 0, 0 }, LUA = { 176, 0, -6 }, LLA = { 28, 0, 0 }, RUL = { 38, 0, 0 }, RLL = { -78, 0, 0 }, LUL = { 8, 0, 0 }, LLL = { -48, 0, 0 } } },
		{ 3.42, { LT = { -12, 360, 0, 0, -1.15, -0.3 }, UT = { -12, 0, 0 }, H = { 24, 0, 0 }, RUA = { 62, 0, -6 }, RLA = { 6, 0, 0 }, RH = { 8, 0, 0 }, LUA = { 46, 0, 14 }, LLA = { 10, 0, 0 }, RUL = { 85, 0, 0 }, RLL = { -85, 0, 0 }, RF = { 0, 0, 0 }, LUL = { -15, 0, 0 }, LLL = { -105, 0, 0 }, LF = { 30, 0, 0 } }, snap = true },
		{ 5.85, { LT = { -13, 360, 0, 0, -1.17, -0.32 }, UT = { -14, 0, 0 }, H = { 30, 0, 0 }, RUA = { 63, 0, -6 }, RLA = { 6, 0, 0 }, RH = { 8, 0, 0 }, LUA = { 47, 0, 14 }, LLA = { 10, 0, 0 }, RUL = { 86, 0, 0 }, RLL = { -86, 0, 0 }, LUL = { -15, 0, 0 }, LLL = { -106, 0, 0 }, LF = { 30, 0, 0 } } },
		{ 6.2, { LT = { -6, 375, 0, 0, -0.5, 0 }, UT = { 0, 10, 0 }, H = { 0, -10, 0 }, RUA = { 70, 0, 70 }, RLA = { 20, 0, 0 }, RH = { 0, 0, 30 }, LUA = { 20, 0, -40 }, LLA = { 30, 0, 0 }, RUL = { 30, 0, 0 }, RLL = { -30, 0, 0 }, LUL = { -10, 0, 0 }, LLL = { -20, 0, 0 } }, snap = true },
		{ 6.5, { LT = { 0, 368, 0, 0, -0.2, 0 }, UT = { 0, 15, 0 }, RUA = { 40, 0, 30 }, RLA = { 30, 0, 0 }, RH = { 0, 0, 10 }, LUA = { 15, 0, -15 }, LLA = { 25, 0, 0 }, RUL = { 10, 0, 0 }, RLL = { -10, 0, 0 }, LUL = { -8, 0, 0 }, LLL = { -6, 0, 0 }, H = { 0, -17.25, 0 } } },
		{ 6.85, { LT = { 0, 370, 0, 0, -0.1, 0 }, UT = { 0, 15, 0 }, RUA = { 45, 0, 10 }, RLA = { 35, 0, 0 }, RH = { 10, 0, 0 }, LUA = { 15, 0, -15 }, LLA = { 25, 0, 0 }, RUL = { 10, 0, 0 }, RLL = { -10, 0, 0 }, LUL = { -8, 0, 0 }, LLL = { -6, 0, 0 }, H = { 0, -18.75, 0 } } },
	},
}
-- root motion {t, forward studs, up studs}; forward is scaled by the dash distance the server allowed (walls)
M.ROOT = { { 0, 0, 0 }, { 1.9, 0, 0 }, { 2.02, 20, 0 }, { 2.55, 21, 0 }, { 2.62, 21, 0 }, { 3.02, 23, 10 }, { 3.26, 23.5, 10.5 }, { 3.42, 24, 0 }, { 6.85, 24, 0 } }
M.DASH = 24
-- bloom -> shatter = the kneel (2.5 s); the body motion in IceLotusAnim is baked to the same length (anim_v3/kneel.py)
-- the pass through the enemy runs in slow motion and the held cut lasts longer (will, 22 Dec: "the slash is the satisfying part"):
-- 0.68 s more than the baked motion. EVENTS are real seconds after the cast; M.warp turns them into baked seconds.
M.EVENTS = { charge = 0, wipe = 0.55, wipeEnd = 1.4, hold = 1.45, dash = 1.9, contact = 2.12, cut = 2.4, cutLand = 2.78, leap = 3.3, star = 3.73, plunge = 4, bloom = 4.1, shatter = 6.6, flick = 6.88, finish = 7.53 }
M.STRETCH = 0.68
local WARP = { { 1.9, 1.9 }, { 2.02, 1.966 }, { 2.32, 1.998 }, { 2.4, 2.02 }, { 2.78, 2.2 }, { 3.3, 2.62 } }
local SLOPE = {}
for i = 1, #WARP do
	local a, b, c = WARP[i - 1], WARP[i], WARP[i + 1]
	if not (a and c) then SLOPE[i] = 1
	else
		local d0, d1 = (b[2] - a[2]) / (b[1] - a[1]), (c[2] - b[2]) / (c[1] - b[1])
		SLOPE[i] = 2 * d0 * d1 / (d0 + d1) -- monotone: time never runs backwards
	end
end
function M.warp(t)
	if t <= WARP[1][1] then return t end
	if t >= WARP[#WARP][1] then return t - M.STRETCH end
	for i = 1, #WARP - 1 do
		local a, b = WARP[i], WARP[i + 1]
		if t <= b[1] then
			local h = b[1] - a[1]
			local u = (t - a[1]) / h
			local u2, u3 = u * u, u * u * u
			return (2 * u3 - 3 * u2 + 1) * a[2] + (u3 - 2 * u2 + u) * h * SLOPE[i] + (3 * u2 - 2 * u3) * b[2] + (u3 - u2) * h * SLOPE[i + 1]
		end
	end
	return t - M.STRETCH
end
return M
