-- SteedReins: tali kekang yang mengikuti tangan penunggang (dipanggil SteedAnimator tiap frame, hanya di CLIENT).
-- Mesh "Reins" di model kuda = satu tali: mulut kiri -> tangan kiri -> ujung bebas -> tangan kanan -> mulut kanan,
-- dengan tulang ReinL0..10, ReinM1..3, ReinR10..0 (induk tulang Body). Titik mulut & titik istirahat dibaca dari pose diam.
-- Tanpa penunggang: tali terletak di gumba, di depan pelana. Memegang senjata: kedua tali di tangan kiri.
-- Kuda tanpa mesh Reins (model lama) dilewati saja.
local CFG = require(game:GetService("ReplicatedStorage"):WaitForChild("SteedConfig"))
local Reins = {}

local N = 10                      -- ruas tali tiap sisi
local TOTAL = 2 * N + 5           -- semua simpul: 11 kiri, 3 ujung bebas, 11 kanan
local SEG = {"Chest", "Neck", "Neck2", "Neck3", "Head"}
local UP = Vector3.yAxis
local min, max, abs, sqrt, exp, clamp = math.min, math.max, math.abs, math.sqrt, math.exp, math.clamp

local function transport(up, t)   -- arah atas dibawa sepanjang tali tanpa puntiran
	local u = up - t * up:Dot(t)
	return u.Magnitude > 1e-3 and u.Unit or t:Cross(Vector3.xAxis).Unit
end

-- kerangka tiap simpul (posisi + arah tali)
local function frames(P, out)
	local up = UP
	for i = 1, TOTAL do
		local t = P[min(i + 1, TOTAL)] - P[max(i - 1, 1)]
		t = t.Magnitude > 1e-4 and t.Unit or Vector3.zAxis
		up = transport(up, t)
		out[i] = CFrame.lookAlong(P[i], t, up)
	end
	return out
end

-- pose diam sebuah tulang di ruang RootPart, dirunut dari CFrame induknya: tidak terpengaruh animasi yang sedang berjalan
local function restOf(b)
	local cf, p = b.CFrame, b.Parent
	while p:IsA("Bone") do cf, p = p.CFrame * cf, p.Parent end
	return cf
end

function Reins.setup(m, R)
	local B = R.B
	local mesh = m:FindFirstChild("Reins")
	if not mesh then return nil end
	local bones = {}
	for i = 0, N do
		bones[i + 1] = B.Body:FindFirstChild("ReinL" .. i)
		bones[TOTAL - i] = B.Body:FindFirstChild("ReinR" .. i)
	end
	for i = 1, 3 do bones[N + 1 + i] = B.Body:FindFirstChild("ReinM" .. i) end
	for i = 1, TOTAL do if not bones[i] then return nil end end
	local P, C0 = {}, {}
	for i, b in bones do
		C0[i] = restOf(b)
		P[i] = C0[i].Position
	end
	local F, off = frames(P, {}), {}
	for i in bones do off[i] = F[i]:ToObjectSpace(C0[i]) end
	local body, head = restOf(B.Body), restOf(B.Head)
	local rest = {}
	for i = N + 1, N + 5 do rest[i] = body:PointToObjectSpace(P[i]) end
	-- setengah lebar leher per tulang (13 angka tiap 0.3 stud, mulai 1.5 di bawah garis tulang; ukuran model asli,
	-- jadi dikali skala kuda): dari kit/tali.py
	local width = {}
	local text = mesh:GetAttribute("NeckWidth")
	for row in (text or ""):gmatch("[^;]+") do
		local w = {}
		for v in row:gmatch("[%d%.]+") do w[#w + 1] = tonumber(v) end
		width[#width + 1] = w
	end
	return {
		scale = m:GetScale(), bones = bones, off = off, rest = rest, width = #width == 4 and width or nil, k = 0, one = 0,
		bit = {L = head:PointToObjectSpace(P[1]), R = head:PointToObjectSpace(P[TOTAL])},
		len = {}, mid = {}, vel = {}, P = P, F = F, push = table.create(N + 1, 0), raw = table.create(N + 1, 0),
	}
end

local function gripOf(hand)
	local a = hand:FindFirstChild(hand.Name:gsub("Hand", "") .. "GripAttachment")
	return a and a.WorldPosition or hand.Position
end

-- satu sisi tali: lengkung dari mulut (a) ke tangan (b), panjang tali tetap (tangan ditarik = kencang, maju = kendur),
-- tengahnya berayun seperti pegas, dan didorong keluar supaya tidak menembus leher
local function side(R, S, key, a, b, slack, dt, first, dir)
	local C = CFG.Reins
	local d = max((b - a).Magnitude, 0.1)
	local want = d * (1 + slack)
	local L = S.len[key] or want
	L += (want - L) * (1 - exp(-dt * C.Gather))
	L = clamp(L, d * 0.97, d * 1.09)
	S.len[key] = L
	local loose = max(0, L / d - 1)
	local sag = d * sqrt(0.375 * loose)
	-- titik tengah dihitung di ruang kuda supaya tidak tertinggal waktu berlari
	local rpCF = R.rp.CFrame
	local goal = rpCF:PointToObjectSpace((a + b) * 0.5 - UP * sag)
	local mid, vel = S.mid[key] or goal, S.vel[key] or Vector3.zero
	local left = min(dt, 0.1)
	while left > 0 do
		local h = min(left, 1 / 90)
		vel += ((goal - mid) * C.Spring - vel * C.Damp) * h
		mid += vel * h
		left -= h
	end
	local e = mid - goal
	local lim = 0.12 + sag * 0.6
	if e.Magnitude > lim then mid = goal + e.Unit * lim end
	S.mid[key], S.vel[key] = mid, vel
	local c = rpCF:PointToWorldSpace(mid) * 2 - (a + b) * 0.5
	local P, push, raw, w = S.P, S.push, S.raw, S.width
	for i = 0, N do
		local t = i / N
		P[first + dir * i] = a * ((1 - t) * (1 - t)) + c * (2 * t * (1 - t)) + b * (t * t)
		push[i + 1], raw[i + 1] = 0, 0
	end
	if not w then return end
	local sgn = key == "R" and 1 or -1
	local J, X, scale = S.J, S.X, S.scale
	for i = 1, N - 1 do
		local p = P[first + dir * i]
		local best, seg, foot = math.huge, 1, p
		for s = 1, 4 do
			local ab = J[s + 1] - J[s]
			local q = J[s] + ab * clamp((p - J[s]):Dot(ab) / ab:Dot(ab), 0, 1)
			local v = p - q
			v -= X[s] * v:Dot(X[s])
			if v.Magnitude < best then best, seg, foot = v.Magnitude, s, q end
		end
		local v = p - foot
		local o = v:Dot(X[seg]:Cross(J[seg + 1] - J[seg]).Unit) / scale
		local g = clamp((o + 1.5) / 0.3 + 1, 1, 13)
		local g0 = min(12, math.floor(g))
		local need = w[seg][g0] + (w[seg][g0 + 1] - w[seg][g0]) * (g - g0)
		-- di luar ujung ruas atau jauh di bawah leher (dekat mulut) tidak ada kulit yang perlu dihindari
		local along = v:Dot((J[seg + 1] - J[seg]).Unit) / scale
		need *= clamp(1.2 - abs(along) * 1.2, 0, 1) * (seg > 1 and clamp(1 + (o + 1.5) * 1.4, 0, 1) or 1)
		if need > 0.05 then raw[i + 1] = max(0, need * scale + C.Gap - v:Dot(X[seg]) * sgn) end
	end
	-- tali tegang yang bersandar di leher: lurus dari mulut & tangan ke titik sandar (selubung cembung), lalu dihaluskan
	for i = 2, N do
		local best = raw[i]
		for j = 1, i - 1 do
			for k = i + 1, N + 1 do
				best = max(best, raw[j] + (raw[k] - raw[j]) * (i - j) / (k - j))
			end
		end
		push[i] = best
	end
	local prev = 0
	for i = 2, N do
		local cur = push[i]
		push[i] = max(raw[i], (prev + cur * 2 + push[i + 1]) * 0.25)
		prev = cur
	end
	for i = 1, N - 1 do P[first + dir * i] += S.lat * (sgn * push[i + 1]) end
end

function Reins.update(m, R, dt, ch)
	local S = R.reins
	if not S then   -- StreamingEnabled: mesh / tulang tali bisa datang belakangan, coba lagi berkala
		if (R.t or 0) < (R.reinsNext or 0) then return end
		R.reinsNext = (R.t or 0) + 0.5
		S = Reins.setup(m, R)
		R.reins = S
		if not S then return end
	end
	local C, B = CFG.Reins, R.B
	local body, head = B.Body.TransformedWorldCFrame, B.Head.TransformedWorldCFrame
	local lh, rh = ch and ch:FindFirstChild("LeftHand"), ch and ch:FindFirstChild("RightHand")
	local held = lh and rh and true or false
	S.k += ((held and 1 or 0) - S.k) * (1 - exp(-dt * C.Grab))
	if S.k < 0.002 then S.k = 0 elseif S.k > 0.998 then S.k = 1 end
	S.one += ((held and ch:FindFirstChildOfClass("Tool") and 1 or 0) - S.one) * (1 - exp(-dt * C.Grab))
	-- sendi leher & arah samping, dipakai kedua sisi
	local J, X = S.J or {}, S.X or {}
	S.J, S.X = J, X
	for i, n in SEG do
		local cf = B[n].TransformedWorldCFrame
		J[i], X[i] = cf.Position, cf:VectorToWorldSpace(R.AX[n][1])
	end
	S.lat = X[2]
	local restL, restR = body:PointToWorldSpace(S.rest[N + 1]), body:PointToWorldSpace(S.rest[N + 5])
	local gl, gr = restL, restR
	if held then
		S.gl, S.gr = body:PointToObjectSpace(gripOf(lh)), body:PointToObjectSpace(gripOf(rh))
	end
	if S.gl and S.k > 0 then   -- sesudah dilepas, ujungnya kembali dari tempat tangan terakhir
		gl = restL:Lerp(body:PointToWorldSpace(S.gl), S.k)
		gr = restR:Lerp(body:PointToWorldSpace(S.gr:Lerp(S.gl + Vector3.new(0, 0, 0.02), S.one)), S.k)
	end
	local W, slack = R.W, 0
	for g, v in C.Slack do slack += v * (W[g] or 0) end
	local toL, toR = max(0, R.steer or 0) * S.k, max(0, -(R.steer or 0)) * S.k   -- belok: sisi dalam ditarik kencang, sisi luar kendur
	side(R, S, "L", head:PointToWorldSpace(S.bit.L), gl, slack * (1 - toL) + C.TurnSlack * toR, dt, 1, 1)
	side(R, S, "R", head:PointToWorldSpace(S.bit.R), gr, slack * (1 - toR) + C.TurnSlack * toL, dt, TOTAL, -1)
	-- ujung bebas: menggantung di antara kedua tangan, atau melintang di gumba
	local P = S.P
	for i = 1, 3 do
		local t = i / 4
		local hang = gl:Lerp(gr, t) - UP * (C.Loop * 4 * t * (1 - t))
		P[N + 1 + i] = body:PointToWorldSpace(S.rest[N + 1 + i]):Lerp(hang, S.k)
	end
	local F = frames(P, S.F)
	for i, b in S.bones do
		b.Transform = (body * b.CFrame):ToObjectSpace(F[i] * S.off[i])
	end
end

return Reins
