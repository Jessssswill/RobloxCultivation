-- SteedAnimator: animasi prosedural Kuda Langit di CLIENT, untuk semua kuda yang terlihat pemain ini.
-- Server hanya memindahkan kuda (dilas ke penunggang) dan memberi atribut Rider / Summoner / AnimSpeed.
-- Suara derap, debu & awan di kuku, aura qi: modul ReplicatedStorage.SteedFX (dipanggil saat kuku menapak).
-- Isi: idle (napas, kepala, telinga, ekor, istirahat satu kaki belakang), walk 4 ketukan, trot 2 ketukan diagonal,
-- canter 3 ketukan & gallop 4 ketukan (kaki pemimpin ikut arah belok, fase melayang), campuran antar gaya jalan dengan
-- fase disamakan, gerak badan (pantul, ayun, regang-kumpul, belok, akselerasi, rem, lereng), kuku menapak tanah
-- (badan depan & belakang naik-turun mengikuti kaki yang menapak, kaki seperti pegas, menekuk di tanah lebih tinggi),
-- serta pose & goyang penunggang. Lompat seperti kuda show jumping (tolakan, kaki depan terlipat rapat, leher menjulur,
-- kaki belakang mendorong lalu melipat, kaki depan menjangkau tanah saat mendarat) + posisi lompat penunggang.
-- Semua angka ada di ReplicatedStorage.SteedConfig.
-- Alat uji di Studio:  workspace atribut SteedDebug = true  -> model kuda mendapat atribut DbgPhase, DbgGait, DbgLegs, DbgLift
--                      model kuda atribut DbgFreeze = "Walk:0.25" -> pose dibekukan pada gaya jalan & fase itu
--                      ("Canter:0.5:L" = canter kaki pemimpin kiri; "Jump:0.5" = pose lompat pada fase 0.5)
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local CFG = require(RS:WaitForChild("SteedConfig"))
local Path = require(RS:WaitForChild("SteedPath"))   -- lintasan kuda yang datang / pergi sendiri
local FX = require(RS:WaitForChild("SteedFX"))   -- derap, debu, awan, aura (Tahap 4)
local Reins = require(RS:WaitForChild("SteedReins"))   -- tali kekang mengikuti tangan penunggang
local player = Players.LocalPlayer

local LEGS = {"FL", "FR", "HL", "HR"}
local PAIRS = {F = {"FL", "FR"}, H = {"HL", "HR"}}
local PARTS = {F = {"Scapula", "Humerus", "Radius", "Cannon", "Pastern", "Hoof"}, H = {"Pelvis", "Femur", "Tibia", "Cannon", "Pastern", "Hoof"}}
local UPPER = {F = 0.45, H = 0.15}  -- porsi ayunan kaki di sendi paling atas (skapula / pelvis), sisanya di humerus / femur
-- pola tekukan kaki menapak per satuan sudut: {humerus/femur (dikalibrasi supaya kuku tidak bergeser), radius/tibia, cannon, pastern}.
-- Seperti kuda asli: kaki depan memendek lewat siku & fetlock yang turun (lutut depan tetap lurus),
-- kaki belakang lewat stifle + hock yang menekuk bersama & fetlock yang turun.
local FLEX = {F = {0, 0.6, 0, 0.6}, H = {0, -0.6, 1, 0.4}}
local MIRROR = {FL = "FR", FR = "FL", HL = "HR", HR = "HL"}   -- kaki pemimpin kiri = pola kaki pemimpin kanan dicerminkan
local GAITS = {"Walk", "Trot", "Canter", "Gallop"}
local NECK = {{"Neck", 0.34, 0.20}, {"Neck2", 0.30, 0.30}, {"Neck3", 0.21, 0.30}, {"Head", 0.15, 0.20}}   -- {tulang, porsi angguk, porsi toleh}
local TAU = math.pi * 2
local clamp, sin, cos, abs, min, max, exp, asin = math.clamp, math.sin, math.cos, math.abs, math.min, math.max, math.exp, math.asin
local REF_LEG = 5.0      -- tinggi sendi bahu kuda acuan (pelana 7.9 stud); amplitudo dalam stud diskalakan terhadap ini
local rng = Random.new()

local function smoother(t)
	t = clamp(t, 0, 1)
	return t * t * t * (t * (t * 6 - 15) + 10)
end
local function rr(t) return rng:NextNumber(t[1], t[2]) end
local function damp(cur, target, speed, dt) return cur + (target - cur) * (1 - exp(-speed * dt)) end

-- pose lompat: dua pose kunci di sekitar fase s (0 = tolakan, 1 = mendarat) dan campuran halus di antaranya
local function jumpKeys(s, K)
	if s <= K[1].At then return K[1], K[1], 0 end
	for i = 1, #K - 1 do
		local a, b = K[i], K[i + 1]
		if s <= b.At then
			local u = clamp((s - a.At) / max(b.At - a.At, 1e-3), 0, 1)
			return a, b, u * u * (3 - 2 * u)
		end
	end
	return K[#K], K[#K], 0
end

-- ================================================================ raycast tanah
-- Air diabaikan. Bagian tak terlihat yang tidak bisa ditabrak (zona, pemicu) dilewati; lantai hias yang terlihat tetap dipijak.
local rayP = RaycastParams.new()
rayP.FilterType = Enum.RaycastFilterType.Exclude
rayP.IgnoreWater = true
local function castDown(origin, len)
	for _ = 1, 4 do
		local hit = workspace:Raycast(origin, Vector3.new(0, -len, 0), rayP)
		if not hit then return nil end
		local p = hit.Instance
		if p:IsA("BasePart") and not p.CanCollide and p.Transparency > 0.9 then
			len -= (origin.Y - hit.Position.Y) + 0.02
			origin = hit.Position - Vector3.new(0, 0.02, 0)
			if len <= 0.1 then return nil end
		else
			return hit
		end
	end
	return nil
end

-- ================================================================ penyiapan rig
local rigs, pending = {}, {}

local function boneSet(rp)
	local B = {}
	for _, n in {"Body", "Chest", "Hips", "Neck", "Neck2", "Neck3", "Head"} do
		B[n] = rp:FindFirstChild(n, true)
		if not B[n] then return nil end
	end
	for _, leg in LEGS do
		for _, part in PARTS[leg:sub(1, 1)] do
			local b = rp:FindFirstChild(leg .. "_" .. part, true)
			if not b then return nil end
			B[leg .. "_" .. part] = b
		end
	end
	B.EarL, B.EarR = rp:FindFirstChild("EarL", true), rp:FindFirstChild("EarR", true)
	B.ClothL, B.ClothR = rp:FindFirstChild("ClothL", true), rp:FindFirstChild("ClothR", true)
	return B
end

local function setup(m)
	if rigs[m] then return true end
	local rp = m:FindFirstChild("RootPart")
	local root = rp and rp:FindFirstChild("Root")
	local B = rp and root and boneSet(rp)
	if not B then return false end
	for _, b in B do b.Transform = CFrame.identity end
	root.Transform = CFrame.identity
	local fwdW = B.Neck.WorldPosition - B.Body.WorldPosition
	fwdW = Vector3.new(fwdW.X, 0, fwdW.Z).Unit
	local rightW = fwdW:Cross(Vector3.yAxis).Unit
	local AX = {}
	for n, b in B do
		local w = b.WorldCFrame
		AX[n] = {w:VectorToObjectSpace(rightW).Unit, w:VectorToObjectSpace(Vector3.yAxis).Unit, w:VectorToObjectSpace(fwdW).Unit}
	end
	local gy = root.WorldPosition.Y
	local legLen, hoofH, reach, flexC2, flexL, neutral = {}, {}, {}, {}, {}, {}
	for _, leg in LEGS do
		local k = leg:sub(1, 1)
		local nm = PARTS[k]
		local b1, b2, hoof = B[leg .. "_" .. nm[1]], B[leg .. "_" .. nm[2]], B[leg .. "_Hoof"]
		legLen[leg] = max(1, b2.WorldPosition.Y - gy)
		hoofH[leg] = hoof.WorldPosition.Y - gy
		-- lengan ayun efektif: geser kuku ke depan per radian ayunan (dibagi ke dua sendi atas seperti di legPose)
		local p0 = hoof.TransformedWorldCFrame.Position
		b1.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[1]][1], UPPER[k] * 0.05)
		b2.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[2]][1], (1 - UPPER[k]) * 0.05)
		local p1 = hoof.TransformedWorldCFrame.Position
		b1.Transform, b2.Transform = CFrame.identity, CFrame.identity
		reach[leg] = max(legLen[leg] * 0.8, abs((p1 - p0):Dot(fwdW)) / 0.05)
		-- tekukan menapak: cari koefisien humerus/femur yang membuat kuku naik lurus (tidak maju/mundur),
		-- lalu ukur tinggi angkat kuku -> dipakai mengubah "angkat kuku X stud" menjadi sudut tekuk yang tepat
		local chain = {B[leg .. "_" .. nm[3]], B[leg .. "_" .. nm[4]], B[leg .. "_" .. nm[5]]}
		local function bend(c2, fa)
			b2.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[2]][1], c2 * fa)
			for i, b in chain do b.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[i + 2]][1], FLEX[k][i + 1] * fa) end
			return hoof.TransformedWorldCFrame.Position - p0
		end
		local dA, dB = bend(0, 0.35):Dot(fwdW), bend(0.5, 0.35):Dot(fwdW)
		local c2 = abs(dB - dA) > 1e-4 and clamp(-dA * 0.5 / (dB - dA), -0.6, 1.2) or 0.25
		local rise = bend(c2, 0.35).Y
		b2.Transform = CFrame.identity
		for _, b in chain do b.Transform = CFrame.identity end
		flexC2[leg], flexL[leg] = c2, max(0.3, rise / (1 - cos(0.35)))
		-- sudut netral: sudut ayun yang membuat kuku paling rendah (kaki "tegak" yang sebenarnya). Kaki ini tidak simetris
		-- maju-mundur (kaki depan naik lebih banyak saat maju, kaki belakang saat mundur), jadi siklus kaki dipusatkan di
		-- sudut ini: tinggi kuku yang menapak sama di depan & belakang, badan tidak tersentak saat kaki berganti.
		local best, bestY = 0, math.huge
		for i = -35, 35 do
			local a = i * 0.01
			b1.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[1]][1], UPPER[k] * a)
			b2.Transform = CFrame.fromAxisAngle(AX[leg .. "_" .. nm[2]][1], (1 - UPPER[k]) * a)
			local y = hoof.TransformedWorldCFrame.Position.Y
			if y < bestY then best, bestY = a, y end
		end
		b1.Transform, b2.Transform = CFrame.identity, CFrame.identity
		neutral[leg] = best * (CFG.Body.NeutralFit or 1)
	end
	if workspace:GetAttribute("SteedDebug") then
		local s = {}
		for _, leg in LEGS do s[#s + 1] = string.format("%s r%.2f c2 %.2f L%.2f n%+.2f", leg, reach[leg], flexC2[leg], flexL[leg], neutral[leg]) end
		m:SetAttribute("DbgCalib", table.concat(s, " | "))
	end
	local saddle = {}
	for _, p in m:GetDescendants() do
		if p:IsA("MeshPart") and (p.Name:match("^Tack") or p.Name:match("^Cloth")) then
			p.CanQuery = true
			table.insert(saddle, p)
		end
	end
	local seatRP = RaycastParams.new()
	seatRP.FilterType = Enum.RaycastFilterType.Include
	seatRP.FilterDescendantsInstances = saddle
	rigs[m] = {
		m = m, rp = rp, root = root, B = B, AX = AX, rot0 = rp.CFrame.Rotation, fwd0 = fwdW, foot = rp.Position.Y - gy,
		fwdL = rp.CFrame:VectorToObjectSpace(fwdW), rootLat = root.WorldCFrame:VectorToObjectSpace(rightW).Unit,
		rootUp = root.WorldCFrame:VectorToObjectSpace(Vector3.yAxis).Unit,
		rootRest = rp.CFrame:ToObjectSpace(root.WorldCFrame), bodyRest = rp.CFrame:ToObjectSpace(B.Body.WorldCFrame),
		legLen = legLen, hoofH = hoofH, reach = reach, flexC2 = flexC2, flexL = flexL, neutral = neutral, scale = legLen.FL / REF_LEG,
		half = abs((B.FL_Humerus.WorldPosition - B.HL_Femur.WorldPosition):Dot(fwdW)) / 2,
		seatRP = seatRP, seat = 0,
		W = {Idle = 1, Walk = 0, Trot = 0, Canter = 0, Gallop = 0}, gait = "Idle",
		Wv = {Idle = 0, Walk = 0, Trot = 0, Canter = 0, Gallop = 0},   -- laju perubahan bobot (pegas, lihat step)
		shift = {Walk = 0, Trot = 0, Canter = 0, Gallop = 0},   -- geser fase per gaya jalan (disamakan saat berganti)
		lead = 1, leadW = 0, leadT = 0,                         -- kaki pemimpin canter/gallop: 1 = kanan, -1 = kiri
		phase = 0, spd = 0, prevSpd = 0, acc = 0, pitch = 0, lean = 0, headYaw = 0, t = 0, accDt = 0,
		lift = {F = 0, H = 0}, liftAvg = 0, liftPitch = 0, gm = {},
		pen = {FL = 0, FR = 0, HL = 0, HR = 0}, stanceW = {FL = 1, FR = 1, HL = 1, HR = 1}, contactW = {FL = 1, FR = 1, HL = 1, HR = 1},
		prevSt = {FL = 1, FR = 1, HL = 1, HR = 1}, lastFall = {FL = 0, FR = 0, HL = 0, HR = 0}, hits = {},
		riderDY = 0, riderRise = 0, riderAbsorb = 0,
		-- lompat: air = sedang melayang, s = fase lompat, w = bobot pose lompat, land = detik sejak mendarat
		jump = {air = false, t = 0, v0 = 0, s = 0, w = 0, land = 99}, jumpW = 0, jumpReach = 0,
		jumpLegs = {F = {0, 0, 0, 0, 0, 0}, H = {0, 0, 0, 0, 0, 0}},
		jumpPose = {Pitch = 0, Neck = 0, Lean = 0, Rise = 0, Hands = 0, Hip = 0, Knee = 0},
		idle = {
			headNext = rr(CFG.Idle.HeadEvery), headHold = 0, headP = 0, headY = 0, headTP = 0, headTY = 0,
			ear = {EarL = {next = rr(CFG.Idle.EarEvery), t = 99, dir = 1}, EarR = {next = rr(CFG.Idle.EarEvery), t = 99, dir = 1}},
			tailNext = rr(CFG.Idle.TailEvery), tailT = 99, tailDir = 1,
			restNext = rr(CFG.Idle.RestEvery), restHold = 0, restLeg = nil, rest = {HL = 0, HR = 0},
		},
		bob = 0, bodyPitch = 0, roll = 0,
	}
	return true
end

local function riderOf(m)
	local uid = m:GetAttribute("Rider")
	local pl = uid and Players:GetPlayerByUserId(uid)
	return pl, pl and pl.Character
end

-- kembalikan sendi akar penunggang. Server mengubah skala penunggang saat naik/turun (x1.25), jadi nilai yang dicatat
-- saat naik diskalakan dengan ukuran HumanoidRootPart sekarang (kalau tidak, badan terbenam 0.25 stud setelah turun).
local function restoreRider(R)
	if not (R.motor and R.c0) then
		R.motor = nil
		return
	end
	local c0, h = R.c0, R.c0Hrp
	if h and h.Parent and R.c0Size and R.c0Size > 0 then
		c0 = CFrame.new(c0.Position * (h.Size.Y / R.c0Size)) * c0.Rotation
	end
	pcall(R.motor.set, c0)
	R.motor = nil
end

local function release(m, R)
	restoreRider(R)
	m:SetAttribute("TailSwish", nil)
	FX.release(R)
	rigs[m] = nil
end

local function watch(m)
	if not m:IsA("Model") then return end
	if m:GetAttribute("Rider") or m:GetAttribute("Summoner") then pending[m] = true end
end
for _, m in workspace:GetChildren() do watch(m) end
workspace.ChildAdded:Connect(function(c)
	task.defer(watch, c)         -- kuda yang dipanggil langsung berlari begitu muncul
	task.delay(0.3, watch, c)
end)
task.spawn(function()   -- StreamingEnabled: tulang bisa datang belakangan, coba lagi berkala
	while true do
		for m in pending do
			if not m.Parent then
				pending[m] = nil
			elseif setup(m) then
				pending[m] = nil
			end
		end
		for _, m in workspace:GetChildren() do
			if m:IsA("Model") and not rigs[m] and (m:GetAttribute("Rider") or m:GetAttribute("Summoner")) then pending[m] = true end
		end
		task.wait(0.5)
	end
end)

-- ================================================================ kurva ayunan kaki (SteedConfig: SwingF / SwingH)
-- Tiap kolom pose kunci dijadikan kurva halus lalu disimpan sebagai CN + 1 contoh supaya murah dihitung tiap frame.
-- Kemiringan ujung kolom ayunan menyamai kecepatan kaki menapak: kaki tidak berhenti mendadak saat terangkat (masih
-- terbawa ke belakang) dan sudah bergerak ke belakang secepat tanah saat menapak, seperti kuda asli.
local CN = 48
local CURVES = {}
local function sampled(rows, col, edge)
	local n = #rows
	local tan = {}
	for i = 1, n do
		if i == 1 or i == n then
			tan[i] = edge
		else
			local a, b, c = rows[i - 1], rows[i], rows[i + 1]
			local d0 = (b[col] - a[col]) / (b[1] - a[1])
			local d1 = (c[col] - b[col]) / (c[1] - b[1])
			tan[i] = (d0 * (c[1] - b[1]) + d1 * (b[1] - a[1])) / (c[1] - a[1])
		end
	end
	local out, i = {}, 1
	for k = 0, CN do
		local v = k / CN
		while i < n - 1 and v > rows[i + 1][1] do i += 1 end
		local a, b = rows[i], rows[i + 1]
		local h = b[1] - a[1]
		local t = clamp((v - a[1]) / h, 0, 1)
		local t2 = t * t
		local t3 = t2 * t
		out[k + 1] = (2 * t3 - 3 * t2 + 1) * a[col] + (t3 - 2 * t2 + t) * h * tan[i] + (3 * t2 - 2 * t3) * b[col] + (t3 - t2) * h * tan[i + 1]
	end
	return out
end
for _, g in GAITS do
	local gp = CFG.Gaits[g]
	CURVES[g] = {}
	for _, k in {"F", "H"} do
		local cols = {}
		for c = 1, 5 do
			cols[c] = sampled(gp["Swing" .. k], c + 1, c == 1 and -(1 - gp.Duty) / gp.Duty or 0)
			if c > 1 then for i, x in cols[c] do cols[c][i] = math.rad(x) end end
		end
		CURVES[g][k] = cols
	end
end

-- ================================================================ pose satu kaki
-- p = fase kaki 0..1 (0 = kuku menapak). r = lengan ayun efektif kaki itu (stud).
-- Menapak: kuku bergerak ke belakang relatif badan secara LINEAR sejauh jarak tempuh badan (Duty x Stride),
--          sudut kaki = asin(x / r) -> kuku diam di tanah, tidak meluncur.
-- Mengayun: pose kunci di SteedConfig (campuran gaya jalan menurut bobotnya).
-- Hasil: ayunan, siku/stifle, lutut/hock, fetlock, kuku, menapak, "mengalah", datar, kontak
local function legPose(gp, W, moveW, k, p, r, stride, scale)
	local D = gp.Duty
	local S = D * stride
	local x0 = S * gp.Reach
	local aF, aB = asin(clamp(x0 / r, -0.9, 0.9)), asin(clamp((x0 - S) / r, -0.9, 0.9))
	if p < D then
		local u = p / D
		local th = asin(clamp((x0 - S * u) / r, -0.9, 0.9))
		-- kaki "mengalah" di tengah menapak (seperti fetlock kuda asli yang turun menahan beban), supaya badan tidak
		-- naik-turun & mengangguk terlalu banyak; gaya lari menambah pegas (badan paling rendah di tengah menapak).
		-- give = berapa stud kuku diangkat dengan memendekkan kaki.
		local riseRef = r * (1 - min(cos(aF), cos(aB)))
		local give = gp.Give * max(0, riseRef - r * (1 - cos(th))) + gp.Spring * scale * sin(math.pi * u)
		-- bobot kontak untuk penyelesai kuku: naik pelan di awal menapak & turun pelan di akhir (badan tidak tersentak
		-- saat kaki berganti)
		local cr = CFG.Body.ContactRamp or 0
		local contact = cr > 0 and min(smoother(u / cr), smoother((1 - u) / cr)) or 1
		-- breakover: di akhir menapak tumit kuku terangkat duluan (kuku pelan-pelan ikut sudut kaki), seperti kuda asli,
		-- jadi saat kaki terangkat kuku tidak berputar mendadak
		local bo = gp.BreakOver
		local flat = 1
		if bo > 0 and u > 1 - bo then
			local q = (u - (1 - bo)) / bo
			flat = 1 - q * q * (3 - 2 * q)
		end
		return th, 0, 0, gp.Load * sin(math.pi * u), 0, 1, give, flat, contact
	end
	local v = (p - D) / (1 - D)
	local x = v * CN
	local i = min(math.floor(x), CN - 1)
	local f = x - i
	local sw, prox, mid, fet, toe = 0, 0, 0, 0, 0
	for _, g in GAITS do
		local w = W[g] / moveW
		if w > 0.001 then
			local c = CURVES[g][k]
			sw += w * (c[1][i + 1] + (c[1][i + 2] - c[1][i + 1]) * f)
			prox += w * (c[2][i + 1] + (c[2][i + 2] - c[2][i + 1]) * f)
			mid += w * (c[3][i + 1] + (c[3][i + 2] - c[3][i + 1]) * f)
			fet += w * (c[4][i + 1] + (c[4][i + 2] - c[4][i + 1]) * f)
			toe += w * (c[5][i + 1] + (c[5][i + 2] - c[5][i + 1]) * f)
		end
	end
	-- kuku sudah mendatar lagi sebelum menapak (supaya tidak menjentik dalam satu frame)
	local pl = gp.PreLand
	local flat = 0
	if pl > 0 and v > 1 - pl then
		local q = (v - (1 - pl)) / pl
		flat = q * q * (3 - 2 * q)
	end
	return aB + (aF - aB) * sw, prox, mid, -fet, -toe, 0, 0, flat, 0
end

-- panjang langkah nyata (stud): sedikit memanjang kalau lebih cepat dari kecepatan acuan gaya jalan itu
-- Di bawah RefSpeed boleh pakai pangkat sendiri (StrideGrowLow) supaya irama langkah nyambung dengan gaya jalan yang
-- lebih lambat saat berganti (misal trot pelan melangkah pendek & cepat seperti walk yang dipercepat).
local function strideOf(gp, spd, scale)
	local f = 1
	if spd > 0.1 and gp.RefSpeed then
		local x = spd / gp.RefSpeed
		local e = (x < 1 and gp.StrideGrowLow) or CFG.Gait.StrideGrow or 0
		f = clamp(x ^ e, gp.StrideMin or 0.75, 1.35)
	end
	return gp.Stride * scale * f
end

-- saat kuku leg menapak pada gaya jalan gp (bagian siklus), dengan kaki pemimpin kiri = pola dicerminkan
local function offsetOf(gp, leg, left)
	return gp.Offset[(left and gp.Lead) and MIRROR[leg] or leg]
end

-- samakan fase: pilih geser fase gaya jalan baru supaya fase tiap kaki sedekat mungkin dengan gaya jalan lama,
-- jadi kaki tidak tiba-tiba melompat ke posisi lain saat campuran 0.2-0.4 detik
local function alignShift(R, from, to)
	local A, B = CFG.Gaits[from], CFG.Gaits[to]
	local left = R.leadW > 0.5
	local best, bestE = R.shift[to], math.huge
	for i = 0, 47 do
		local s = i / 48
		local e = 0
		for _, leg in LEGS do
			local pa = (R.phase + R.shift[from] - offsetOf(A, leg, left)) % 1
			local pb = (R.phase + s - offsetOf(B, leg, left)) % 1
			-- selisih fase (melingkar): kaki dicampur lewat rata-rata fase (poseLegs), jadi selisih kecil = perpindahan mulus
			local d = (pb - pa + 0.5) % 1 - 0.5
			e += d * d
		end
		if e < bestE then bestE, best = e, s end
	end
	R.shift[to] = best
end

local ORDER = {"Walk", "Trot", "Canter", "Gallop"}
local function gaitOf(R, spd)
	local G = CFG.Gait
	local cur = R.gait
	if spd < G.IdleBelow * (cur == "Idle" and 1.5 or 1) then return "Idle" end
	local th = {G.WalkToTrot, G.TrotToCanter, G.CanterToGallop}
	local ci = table.find(ORDER, cur) or 1
	for i = 1, 3 do
		-- histeresis: naik gaya jalan sedikit di atas batas, turun sedikit di bawah batas
		if spd < th[i] + (ci > i and -G.Hysteresis or G.Hysteresis) then return ORDER[i] end
	end
	return "Gallop"
end

-- ================================================================ satu langkah animasi satu kuda
local function rot(R, n, pitchA, yawA, rollA, offset)
	local b = R.B[n]
	if not b then return end
	local a = R.AX[n]
	local cf = CFrame.identity
	if offset then cf = CFrame.new(offset) end
	if pitchA and pitchA ~= 0 then cf = cf * CFrame.fromAxisAngle(a[1], pitchA) end
	if yawA and yawA ~= 0 then cf = cf * CFrame.fromAxisAngle(a[2], yawA) end
	if rollA and rollA ~= 0 then cf = cf * CFrame.fromAxisAngle(a[3], rollA) end
	b.Transform = cf
end

-- pose keempat kaki untuk fase badan ph. usePen = pakai tekukan kaki dari penyelesai kuku.
-- parameter kaki yang dicampur saat berganti gaya jalan (lihat poseLegs)
local MORPH = {"Duty", "Reach", "Load", "Give", "Spring", "BreakOver", "PreLand", "Narrow"}
local function morphDefault(f)
	if f == "Give" then return CFG.Body.StanceGive or 0 end
	if f == "BreakOver" then return CFG.Body.BreakOver or 0 end
	if f == "PreLand" then return CFG.Body.PreLand or 0 end
	return 0
end

-- tilt = {F, H}: kemiringan pangkal kaki depan / belakang akibat ayun badan & tulang belakang. Kaki mengayun ke arah
-- kebalikannya, supaya sudut kaki dihitung terhadap TANAH (kuku tidak ikut
-- meluncur saat badan mengangguk atau punggung meregang). hipRoll dibalas dengan cara yang sama di kaki belakang.
local function poseLegs(R, W, ph, strides, I, brace, tilt, hipRoll, usePen)
	local IC = CFG.Idle
	-- Saat berganti gaya jalan yang dicampur adalah PARAMETER kaki (Duty, tekukan, panjang langkah, fase tiap kaki),
	-- bukan pose dua gaya jalan. Jadi setiap kaki selalu punya satu pose utuh (menapak ATAU mengayun): tidak ada kaki
	-- setengah terlipat yang dihitung menapak, penyelesai kuku tidak menurunkan badan tiba-tiba, kuku tidak meluncur.
	local G = R.gm
	local moveW, stride = 0, 0
	for _, g in GAITS do moveW += W[g] end
	if moveW > 0.001 then
		for _, f in MORPH do G[f] = 0 end
		for _, g in GAITS do
			local w = W[g] / moveW
			if w > 0 then
				local gp = CFG.Gaits[g]
				for _, f in MORPH do G[f] += w * (gp[f] or morphDefault(f)) end
				stride += w * strides[g]
			end
		end
	end
	for _, leg in LEGS do
		local k = leg:sub(1, 1)
		local front = k == "F"
		local a1, a2, a3, a4, a5, a6, st, up, fw, cw = 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
		if moveW > 0.001 then
			-- fase kaki = rata-rata melingkar fase kaki itu di tiap gaya jalan (kaki pemimpin kanan/kiri juga), ditimbang
			-- bobotnya; Offset = saat kuku menapak, jadi fase kaki = fase badan + geser - Offset
			local sx, sy = 0, 0
			for _, g in GAITS do
				local wg = W[g]
				if wg > 0.001 then
					local gp = CFG.Gaits[g]
					local lw = gp.Lead and R.leadW or 0
					for side = 0, 1 do
						local w = wg * (side == 0 and (1 - lw) or lw)
						if w > 0.001 then
							local q = TAU * ((ph + R.shift[g] - offsetOf(gp, leg, side == 1)) % 1)
							sx += w * cos(q)
							sy += w * sin(q)
						end
					end
				end
			end
			local p = (math.atan2(sy, sx) / TAU) % 1
			local swing, prox, mid, fet, toe, stance, give, flat, contact = legPose(G, W, moveW, k, p, R.reach[leg], stride, R.scale)
			local w = moveW
			fw += w * flat
			cw += w * contact
			up += w * give
			-- depan: kurva = sudut lengan bawah, jadi siku yang menekuk ke depan dikurangkan dari bahu.
			-- belakang: paha ikut maju setengah tekukan stifle, jadi kuku terangkat hampir lurus ke atas
			swing += front and -prox or prox * 0.5
			swing += R.neutral[leg]   -- siklus kaki berpusat di sudut netral kaki ini (lihat setup)
			a1 += w * UPPER[k] * swing
			a2 += w * (1 - UPPER[k]) * swing
			if front then
				a3 += w * prox
				a4 -= w * mid
			else
				a3 -= w * prox
				a4 += w * mid
			end
			a5 += w * fet
			a6 += w * toe
			st += w * stance
		end
		st += W.Idle
		fw += W.Idle
		cw += W.Idle
		R.stanceW[leg] = st
		R.contactW[leg] = cw
		a2 -= tilt[k] * (1 - R.jumpW)
		-- mengerem: kaki depan menahan ke depan
		if front then a2 += brace end
		-- idle: satu kaki belakang diistirahatkan (hock menekuk, ujung kuku bertumpu)
		local rest = I.rest[leg] or 0
		if rest > 0.001 then
			a2 += rest * math.rad(4)
			a4 += rest * IC.RestHock
			a5 -= rest * IC.RestFetlock
			a6 += rest * IC.RestFetlock * 0.6
		end
		-- tekukan kaki menapak: "mengalah" + kaki yang tanahnya lebih tinggi (atau badan sedang turun untuk kaki lain).
		-- up = stud kuku harus diangkat; sudut dihitung dari kalibrasi kaki ini supaya tepat & kuku tidak bergeser.
		if usePen then up += R.pen[leg] end
		if up > 1e-3 then
			local fa = min(math.acos(clamp(1 - up / R.flexL[leg], -1, 1)), 1.2)
			local fl = FLEX[k]
			a2 += fa * R.flexC2[leg]
			a3 += fa * fl[2]
			a4 += fa * fl[3]
			a5 += fa * fl[4]
		end
		-- lompat: pose kaki lompat menggantikan gaya jalan sesuai bobot (kaki tidak dihitung menapak selama melayang)
		local JW = R.jumpW
		if JW > 0 then
			local ja = R.jumpLegs[k]
			local reach = 0
			if front and R.rearing then
				reach = leg == "FR" and R.paw or -R.paw
			elseif front then
				reach = ((leg == "FR") == (R.lead ~= -1)) and R.jumpReach or -0.3 * R.jumpReach
			end
			a1 += (ja[1] - a1) * JW
			a2 += (ja[2] + reach - a2) * JW
			a3 += (ja[3] + (R.rearing and reach * 0.6 or 0) - a3) * JW
			a4 += (ja[4] + (R.rearing and reach * 1.2 or 0) - a4) * JW
			a5 += (ja[5] - a5) * JW
			a6 += (ja[6] - a6) * JW
			local up_ = (R.rearing and not front) and 0 or JW      -- berdiri: kaki belakang tetap menapak & kukunya datar
			st *= 1 - up_
			fw *= 1 - up_
			cw *= 1 - up_
			R.stanceW[leg] = st
			R.contactW[leg] = cw
		end
		-- kuku tetap datar di tanah selama menapak (bobot halus: mendatar sebelum menapak, menekuk pelan setelah terangkat)
		a6 += -(a1 + a2 + a3 + a4 + a5 + tilt[k]) * fw * (1 - rest)
		local names = PARTS[k]
		local inward = moveW > 0.001 and (leg:sub(2, 2) == "R" and 1 or -1) * G.Narrow * moveW * (1 - JW) or 0
		rot(R, leg .. "_" .. names[1], a1, 0, front and 0 or -hipRoll)
		rot(R, leg .. "_" .. names[2], a2, 0, inward)
		rot(R, leg .. "_" .. names[3], a3, 0, 0)
		rot(R, leg .. "_" .. names[4], a4, 0, 0)
		rot(R, leg .. "_" .. names[5], a5, 0, 0)
		rot(R, leg .. "_" .. names[6], a6, 0, 0)
	end
end

-- ================================================================ kuda berjalan sendiri (lintasan dari server, lihat SteedPath)
local function follow(m, R, dt, ex)
	local t0 = m:GetAttribute("PathT0")
	if not t0 or m:GetAttribute("Rider") then
		-- pemain baru saja duduk di kuda yang datang: kuda berdiri di dua kaki belakang (SteedConfig.Rear)
		if R.path and m:GetAttribute("Rider") and CFG.Rear and CFG.Rear.Enabled then R.rearT, R.rearFade = 0, 1 end
		R.path, R.pathSpd, R.pathYaw = nil, nil, nil
		return
	end
	if not R.path or R.path.t0 ~= t0 then
		R.path = Path.read(m)
		if not R.path then return end
		R.pathY, R.pathDir = nil, nil
	end
	local cv = R.path
	local s, v = Path.speed(cv.L, cv.v0, cv.v1, cv.acc, workspace:GetServerTimeNow() - t0)
	local pos, dir = Path.at(cv, s)
	rayP.FilterDescendantsInstances = ex
	local y = R.pathY or R.rp.Position.Y - R.foot
	local hit = castDown(Vector3.new(pos.X, y + 5, pos.Z), 16)
	if hit then y = R.pathY and damp(y, hit.Position.Y, 14, dt) or hit.Position.Y end
	local yaw = 0
	if R.pathDir and dt > 0 then yaw = asin(clamp(R.pathDir:Cross(dir).Y, -1, 1)) / dt end
	R.pathY, R.pathDir, R.pathSpd, R.pathYaw = y, dir, v, yaw
	R.rp.CFrame = Path.rootAt(R.rot0, R.fwd0, R.foot, Vector3.new(pos.X, y, pos.Z), dir)
end

local function step(m, R, dt, full, chars, dist)
	local IC, BC = CFG.Idle, CFG.Body
	local rp = R.rp
	R.t += dt
	-- pose beku untuk uji (atribut DbgFreeze = "Gaya:fase" atau "Gaya:fase:L" untuk kaki pemimpin kiri)
	local fz = m:GetAttribute("DbgFreeze")
	local fzG, fzP, fzL, fzJump
	if type(fz) == "string" then
		fzG, fzP, fzL = fz:match("^(%a+):([%d%.]+):?(%a?)$")
		fzP = tonumber(fzP)
		if fzG == "Jump" and fzP and CFG.Jump then
			fzJump, fzG, fzP = clamp(fzP, 0, 1), "Gallop", 0
		elseif fzG == "Rear" and fzP and CFG.Rear then
			R.rearT, R.rearFade, fzG = clamp(fzP, 0.001, 0.999) * CFG.Rear.Time, 1, "Idle"
		elseif not (fzG and CFG.Gaits[fzG] and fzP) then
			fzG = nil
		end
	end
	local yawRate = 0
	if fzG then
		for n in R.W do R.W[n], R.Wv[n] = (n == fzG) and 1 or 0, 0 end
		R.gait, R.phase, R.spd, R.prevSpd, R.acc = fzG, fzP % 1, 0, 0, 0
		if fzG ~= "Idle" then R.shift[fzG] = 0 end
		R.lead = fzL == "L" and -1 or 1
		R.leadW = fzL == "L" and 1 or 0
	else
		-- kecepatan, percepatan, laju belok
		local v = rp.AssemblyLinearVelocity
		local raw = R.pathSpd or m:GetAttribute("AnimSpeed") or Vector3.new(v.X, 0, v.Z).Magnitude
		R.spd = R.pathSpd or damp(R.spd, raw, 10, dt)
		local acc = (R.spd - R.prevSpd) / max(dt, 1 / 240)
		R.prevSpd = R.spd
		R.acc = damp(R.acc, clamp(acc, -80, 80), 5, dt)
		-- laju belok diukur dari arah hadap kuda (bukan AssemblyAngularVelocity: 0 kalau arah ditulis langsung oleh SteedSpeed)
		local fw = rp.CFrame:VectorToWorldSpace(R.fwdL)
		local yv = R.prevFw and dt > 0 and clamp(math.atan2(R.prevFw:Cross(fw).Y, R.prevFw:Dot(fw)) / dt, -6, 6) or 0
		R.prevFw = fw
		R.yawV = damp(R.yawV or 0, yv, 14, dt)
		yawRate = R.pathYaw or m:GetAttribute("AnimSpeed") and 0 or R.yawV
		-- kaki pemimpin canter/gallop ikut arah belok (belok kiri = pemimpin kiri). Dipilih saat mulai canter; saat sudah
		-- canter/gallop, berganti di udara kalau berbelok ke arah lain cukup lama (campuran singkat).
		local turnTo = (yawRate > BC.LeadTurn and -1) or (yawRate < -BC.LeadTurn and 1) or nil
		if R.W.Canter + R.W.Gallop < 0.05 then
			if turnTo then R.lead = turnTo end
			R.leadW, R.leadT = R.lead == -1 and 1 or 0, 0
		else
			if turnTo and turnTo ~= R.lead then R.leadT += dt else R.leadT = 0 end
			if R.leadT > BC.LeadChange then R.lead, R.leadT = turnTo, 0 end
			R.leadW = damp(R.leadW, R.lead == -1 and 1 or 0, 10, dt)
		end
		-- gaya jalan + campuran halus; gaya jalan baru disamakan fasenya dengan gaya jalan yang sedang paling dominan
		local newGait = gaitOf(R, R.spd)
		if newGait ~= R.gait and newGait ~= "Idle" then
			local from, fw = nil, 0.05
			for _, g in GAITS do
				if g ~= newGait and R.W[g] > fw then from, fw = g, R.W[g] end
			end
			if from and R.W[newGait] < 0.5 then alignShift(R, from, newGait) end
		end
		R.gait = newGait
		-- bobot gaya jalan mengikuti pegas teredam kritis: mulai pelan, cepat di tengah, pelan di akhir (kurva S). Dulu
		-- kurva eksponensial langsung melompat ~15% di frame pertama -> kaki & kuku melonjak saat mulai berganti.
		local om = 4.74 / CFG.Gait.BlendTime   -- ~95% selesai dalam BlendTime
		local n = math.ceil(dt / 0.02)
		local h = dt / n
		for _ = 1, n do
			for g, w in R.W do
				local v = R.Wv[g]
				v += (om * om * ((g == R.gait and 1 or 0) - w) - 2 * om * v) * h
				R.W[g], R.Wv[g] = clamp(w + v * h, 0, 1), v
			end
		end
		local tot = 0
		for _, w in R.W do tot += w end
		for g, w in R.W do R.W[g] = w / tot end
	end
	local W = R.W
	-- ===== lompat: sedang melayang? fase lompat dari kecepatan naik/turun (0 = tolakan, 0.5 = puncak, 1 = mendarat)
	local JC = CFG.Jump
	local Jm = R.jump
	if fzJump then
		Jm.air, Jm.w, Jm.s, Jm.land = false, 1, fzJump, 99
	elseif JC and JC.Enabled then
		local c = (rp.CFrame * R.rootRest).Position          -- akar kuda = tinggi telapak kuku saat berdiri
		rayP.FilterDescendantsInstances = chars
		local gh = castDown(c + Vector3.new(0, 1.5, 0), 120)
		local h = gh and (c.Y - gh.Position.Y) or 99
		local vy = rp.AssemblyLinearVelocity.Y
		local rplJ, rchJ = riderOf(m)
		local humJ = rplJ == player and rchJ and rchJ:FindFirstChildOfClass("Humanoid")
		local hs = humJ and humJ:GetState()
		local HS = Enum.HumanoidStateType
		if not Jm.air then
			local jumped = hs == HS.Jumping or (hs == HS.Freefall and vy > JC.TakeoffSpeed)
			-- baru mendarat: Humanoid sudah "mendarat" saat kuda masih ~2 stud di atas tanah (HipHeight besar), lalu turun
			-- sendiri; selama itu jangan dianggap jatuh lagi (kalau tidak, kaki melipat lagi saat kembali ke langkah biasa)
			local settling = Jm.land < 0.3 and not jumped
			if jumped or (h > JC.AirHeight * R.scale and not settling) then
				Jm.air, Jm.t, Jm.v0 = true, 0, max(vy, 0)
				if (jumped or vy > JC.TakeoffSpeed) and dist and dist <= CFG.FX.Distance then FX.jump(m, R) end
			end
		else
			Jm.t += dt
			Jm.v0 = max(Jm.v0, vy)
			local grounded = hs == HS.Landed or hs == HS.Running or hs == HS.RunningNoPhysics
			if Jm.t > 0.08 and vy < 4 and (h < JC.LandHeight * R.scale or grounded) then
				Jm.air = false
				if Jm.w > 0.3 then
					Jm.land = 0
					-- langkah pertama setelah lompat: kaki depan yang BUKAN pemimpin menapak duluan, lalu pemimpin, lalu belakang
					local g, gw = nil, 0.25
					for _, gn in GAITS do if W[gn] > gw then g, gw = gn, W[gn] end end
					if g then
						local gp = CFG.Gaits[g]
						local left = gp.Lead and R.leadW > 0.5
						R.phase = (offsetOf(gp, left and "FR" or "FL", left) - R.shift[g] + 0.01) % 1
					end
					-- derap & debu pendaratan (lebih berat dari gallop): kaki depan, sesaat kemudian kaki belakang
					for _, leg in LEGS do
						R.lastFall[leg] = R.t + 0.3     -- derap biasa ditahan sebentar supaya tidak dobel
					end
					if dist and dist <= CFG.FX.Distance then
						for _, leg in LEGS do
							local hp = R.B[leg .. "_Hoof"].TransformedWorldCFrame.Position
							local hit = castDown(hp + Vector3.new(0, 3 * R.scale, 0), 8 * R.scale) or gh
							if hit then
								if leg:sub(1, 1) == "F" then
									FX.land(m, R, leg, hit)
								else
									task.delay(0.12, function() if m.Parent and rigs[m] then FX.land(m, R, leg, hit) end end)
								end
							end
						end
					end
				end
			end
		end
		if Jm.air then
			local v0 = Jm.v0 > JC.TakeoffSpeed and Jm.v0 or JC.RefSpeed
			Jm.s = clamp(0.5 - vy / (2 * v0), 0, 1)
		end
		local want = (Jm.air and (Jm.v0 > JC.TakeoffSpeed or Jm.t > JC.FallDelay)) and 1 or 0
		local tau = want > Jm.w and JC.BlendIn or JC.BlendOut
		Jm.w += (want - Jm.w) * (1 - exp(-dt * 3 / tau))
		if Jm.w < 1e-3 then Jm.w = 0 end
		Jm.land += dt
		if workspace:GetAttribute("SteedDebug") then
			m:SetAttribute("DbgJump", string.format("%s s=%.2f w=%.2f h=%.2f vy=%.1f", Jm.air and "udara" or "tanah", Jm.s, Jm.w, h, vy))
		end
	else
		Jm.w, Jm.air = 0, false
	end
	R.jumpW = Jm.w
	-- ===== berdiri di dua kaki belakang (setelah pemain naik): memakai jalur pose yang sama dengan lompat, tetapi kaki
	-- belakang tetap menapak. Langsung dihentikan kalau pemain mulai jalan atau melompat.
	local RE = CFG.Rear
	local keys, ks = JC.Keys, Jm.s
	R.rearing = false
	if R.rearT then
		if not (fz and fzG == "Idle") then
			R.rearT += dt
			if Jm.air or R.spd > 1.5 or m:GetAttribute("Summoner") then R.rearFade = max(0, R.rearFade - dt / RE.Cancel) end
		end
		if R.rearT >= RE.Time or R.rearFade <= 0 then
			R.rearT = nil
		else
			local p0 = R.rearPrev or 0
			local p = R.rearT / RE.Time
			if p0 < RE.Land and p >= RE.Land and dist and dist <= CFG.FX.Distance then       -- kaki depan turun: derap & debu
				for _, leg in PAIRS.F do
					if R.hits[leg] then FX.land(m, R, leg, R.hits[leg]) end
				end
			end
			R.rearPrev = p
			R.rearing, keys, ks = true, RE.Keys, p
			R.jumpW = smoother(R.rearT / 0.12) * smoother((RE.Time - R.rearT) / 0.15) * R.rearFade
		end
	else
		R.rearPrev = 0
	end
	if R.jumpW > 0 then
		local a, b, u = jumpKeys(ks, keys)
		local function L(f) return (a[f] or 0) + ((b[f] or 0) - (a[f] or 0)) * u end
		local JP = R.jumpPose
		JP.Pitch, JP.Neck = math.rad(L("Pitch")), math.rad(L("Neck"))
		JP.Lean, JP.Rise, JP.Hands = math.rad(L("Lean")), L("Rise"), math.rad(L("Hands"))
		JP.Hip, JP.Knee = math.rad(L("Hip")), math.rad(L("Knee"))
		for k, arr in R.jumpLegs do
			for i = 1, 6 do arr[i] = math.rad(a[k][i] + (b[k][i] - a[k][i]) * u) end
		end
		-- kaki depan pemimpin menjulur lebih jauh saat turun (kaki depan satunya menapak duluan)
		R.jumpReach = R.rearing and 0 or math.rad(JC.LeadReach or 0) * smoother((Jm.s - 0.55) / 0.45)
		-- berdiri: kedua kaki depan menggapai bergantian
		R.paw = R.rearing and math.rad(RE.Paw) * sin(TAU * RE.PawTimes * ks) * sin(math.pi * ks) or 0
	end
	-- fase siklus: frekuensi = kecepatan / panjang langkah (dicampur menurut bobot gaya jalan) -> kuku tidak meluncur
	local strides = {}
	local moveW, strideSum = 0, 0
	for _, g in GAITS do
		strides[g] = strideOf(CFG.Gaits[g], R.spd, R.scale)
		moveW += W[g]
		strideSum += W[g] * strides[g]
	end
	if not fzG and moveW > 0.02 then R.phase = (R.phase + (R.spd / (strideSum / moveW)) * dt) % 1 end
	local dbg = workspace:GetAttribute("SteedDebug")
	if dbg then
		m:SetAttribute("DbgPhase", R.phase)
		m:SetAttribute("DbgGait", R.gait .. (R.lead == -1 and ":L" or ":R"))
		m:SetAttribute("DbgW", string.format("%.2f,%.2f,%.2f,%.2f,%.2f a%.1f", W.Idle, W.Walk, W.Trot, W.Canter, W.Gallop, R.acc))
	end
	-- ===== idle: kepala, telinga, ekor, istirahat kaki
	local I = R.idle
	local idleW = W.Idle
	if idleW > 0.5 then
		if I.headHold > 0 then
			I.headHold -= dt
			if I.headHold <= 0 then
				I.headTP, I.headTY = 0, 0
				I.headNext = rr(IC.HeadEvery)
			end
		else
			I.headNext -= dt
			if I.headNext <= 0 then
				if rng:NextNumber() < 0.45 then
					I.headTP, I.headTY = IC.HeadDown * rng:NextNumber(0.7, 1), rng:NextNumber(-0.3, 0.3) * IC.HeadLook
				else
					I.headTP, I.headTY = rng:NextNumber(-0.12, 0.08), (rng:NextNumber() < 0.5 and -1 or 1) * IC.HeadLook * rng:NextNumber(0.6, 1)
				end
				I.headHold = rr(IC.HeadHold)
			end
		end
		if I.restLeg then
			I.restHold -= dt
			if I.restHold <= 0 then
				I.restLeg = nil
				I.restNext = rr(IC.RestEvery)
			end
		else
			I.restNext -= dt
			if I.restNext <= 0 then
				I.restLeg = rng:NextNumber() < 0.5 and "HL" or "HR"
				I.restHold = rr(IC.RestHold)
			end
		end
		I.tailNext -= dt
		if I.tailNext <= 0 then
			I.tailT, I.tailDir = 0, rng:NextNumber() < 0.5 and -1 or 1
			I.tailNext = rr(IC.TailEvery)
		end
	else
		I.headTP, I.headTY, I.headHold, I.restLeg = 0, 0, 0, nil
	end
	I.headP = damp(I.headP, I.headTP, IC.HeadSpeed, dt)
	I.headY = damp(I.headY, I.headTY, IC.HeadSpeed, dt)
	for _, leg in {"HL", "HR"} do I.rest[leg] = damp(I.rest[leg], I.restLeg == leg and 1 or 0, IC.RestSpeed, dt) end
	I.tailT += dt
	local swish = I.tailT < IC.TailTime and I.tailDir * IC.TailSwish * sin(math.pi * I.tailT / IC.TailTime) * (idleW + W.Walk) or 0
	local sw = abs(swish) > 1e-3 and swish or nil
	if sw ~= R.lastSwish then
		m:SetAttribute("TailSwish", sw)
		R.lastSwish = sw
	end
	-- ===== gerak badan per gaya jalan
	local ph = R.phase
	local bob, roll, bpitch, nod, spine, neckDown, hipRoll, hipYaw = 0, 0, 0, 0, 0, 0, 0, 0
	for _, g in GAITS do
		local w = W[g]
		if w > 0.001 then
			local gp = CFG.Gaits[g]
			local q = ph + R.shift[g]
			local side = gp.Lead and (1 - 2 * R.leadW) or 1   -- guling dicerminkan untuk kaki pemimpin kiri
			bob += w * gp.Bob * R.scale * 0.5 * -cos(TAU * (gp.BobN * q - gp.BobShift))
			roll += w * side * gp.Roll * sin(TAU * (q - gp.RollShift))
			bpitch += w * gp.Pitch * sin(TAU * (q - gp.PitchShift))
			nod += w * gp.HeadNod * sin(TAU * (gp.HeadN * q - gp.HeadShift))
			spine += w * gp.Spine * sin(TAU * (q - (gp.SpineShift or gp.PitchShift)))
			neckDown += w * (gp.NeckDown or 0)
			hipRoll += w * (gp.HipRoll or 0) * sin(TAU * (q - (gp.HipRollShift or 0)))
			hipYaw += w * (gp.HipYaw or 0) * sin(TAU * (q - (gp.HipYawShift or 0)))
		end
	end
	-- napas saat diam
	local breath = sin(TAU * R.t / IC.BreathPeriod)
	bob += idleW * IC.BreathLift * R.scale * breath
	bpitch += idleW * IC.BreathPitch * breath
	-- akselerasi: condong maju & merendah; mengerem: kepala naik, kaki depan menahan
	local accP = clamp(max(R.acc, 0) * BC.AccelPitch, 0, BC.AccelPitchMax)
	local brake = clamp(max(-R.acc, 0), 0, 60) * (1 - idleW)
	bpitch -= accP
	bob -= clamp(max(R.acc, 0) * BC.AccelLower * R.scale, 0, 0.3 * R.scale)
	local headUp = clamp(brake * BC.BrakeHeadUp, 0, BC.BrakeMax)
	local brace = clamp(brake * BC.BrakeBrace, 0, BC.BrakeMax)
	-- belok: guling ke dalam belokan, kepala menoleh duluan
	R.lean = damp(R.lean, clamp(-yawRate * R.spd * BC.TurnLean, -BC.TurnLeanMax, BC.TurnLeanMax), 6, dt)
	roll += R.lean
	local yawT = clamp(yawRate * BC.TurnHead, -BC.TurnHeadMax, BC.TurnHeadMax)
	local rpl, rch = riderOf(m)
	if rpl == player and rch and not fzG then   -- penunggang lokal: kepala mendahului arah joystick/tombol
		local hum = rch:FindFirstChildOfClass("Humanoid")
		local md = hum and hum.MoveDirection
		if md and md.Magnitude > 0.1 then
			local f = rp.CFrame:VectorToWorldSpace(R.fwdL)
			f = Vector3.new(f.X, 0, f.Z).Unit
			local ang = math.atan2(f:Cross(md).Y, f:Dot(md))
			yawT = clamp(yawT + ang * 0.6, -BC.TurnHeadMax, BC.TurnHeadMax)
		end
	end
	R.headYaw = damp(R.headYaw, yawT, 5, dt)
	-- ===== lompat: gerak gaya jalan memudar selama melayang; badan & leher mengikuti pose lompat.
	-- Tolakan (kepala naik): badan berputar di sekitar pinggul, jadi depan terangkat dulu sementara kaki belakang masih
	-- mendorong; turun (kepala turun): berputar di sekitar kaki depan yang menjangkau tanah.
	local gaitBob = bob
	local JW = R.jumpW
	if JW > 0 then
		local g = 1 - JW
		bob, roll, bpitch, nod, spine, neckDown = bob * g, roll * g, bpitch * g, nod * g, spine * g, neckDown * g
		headUp, brace, hipRoll, hipYaw = headUp * g, brace * g, hipRoll * g, hipYaw * g
		local JP = R.jumpPose
		bpitch += JW * JP.Pitch
		neckDown += JW * JP.Neck
		bob += JW * R.half * abs(sin(JP.Pitch)) * (JC.PivotLift or 0)
	end
	local LT = JC and JC.LandTime or 0
	if R.jump.land < LT then   -- meredam pendaratan: badan merendah sesaat, kepala sedikit turun
		local q = sin(math.pi * R.jump.land / LT)
		bob -= q * (JC.LandSquat or 0) * R.scale
		bpitch -= q * math.rad(3)
	end
	R.bob, R.bodyPitch, R.roll = bob, bpitch, roll
	-- ===== lereng: badan mengikuti kemiringan tanah (raycast depan & belakang)
	if full and (R.jump.air or R.jumpW > 0.5 and not R.rearing) then
		R.pitch = damp(R.pitch, 0, BC.SlopeSpeed, dt)   -- melayang: tidak mengikuti tanah di bawah
	elseif full then
		rayP.FilterDescendantsInstances = chars
		local f = rp.CFrame:VectorToWorldSpace(R.fwdL)
		local c = (rp.CFrame * R.rootRest).Position
		local up = Vector3.new(0, 4 * R.scale + 3, 0)
		local hf = castDown(c + f * R.half + up, 14 * R.scale + 10)
		local hb = castDown(c - f * R.half + up, 14 * R.scale + 10)
		local tgt = 0
		if hf and hb then tgt = clamp(math.atan2(hb.Position.Y - hf.Position.Y, 2 * R.half), -BC.SlopeMax, BC.SlopeMax) end
		R.pitch = damp(R.pitch, tgt, BC.SlopeSpeed, dt)
	end
	-- ===== badan, tulang belakang, leher, kepala
	rot(R, "Body", bpitch, 0, roll, R.AX.Body[2] * bob)
	-- belok: tulang belakang ikut melengkung mengikuti busur belokan, bukan badan kaku yang berputar
	local bend = R.headYaw * (BC.TurnBend or 0) * (1 - idleW) * (1 - JW)
	rot(R, "Chest", -spine * 0.5, bend, 0)
	local hipDrop = (I.rest.HL - I.rest.HR) * IC.RestHipDrop
	rot(R, "Hips", spine * 0.5, hipYaw - bend, hipRoll - hipDrop)
	local tilt = {F = bpitch - spine * 0.5, H = bpitch + spine * 0.5}
	-- leher: imbangi ayun badan, angguk per langkah, memanjang ke depan saat lari kencang (kepala tetap agak datar)
	-- (saat lompat leher lebih ikut badan, jadi kepala ikut naik saat tolakan)
	local neckPitch = -bpitch * (0.85 - 0.35 * JW) + nod + I.headP * idleW * (1 - JW) + headUp - neckDown
	for _, nk in NECK do
		local extra = nk[1] == "Head" and (neckDown * 0.6 - nod * 0.5) or 0
		rot(R, nk[1], neckPitch * nk[2] + extra, (R.headYaw + I.headY * idleW) * nk[3], -roll * 0.25 * nk[2])
	end
	-- telinga: kedutan acak (+ tertarik ke belakang saat lari kencang)
	for _, en in {"EarL", "EarR"} do
		local e = I.ear[en]
		e.next -= dt
		if e.next <= 0 then
			e.t, e.dir = 0, rng:NextNumber() < 0.6 and 1 or -1
			e.next = rr(IC.EarEvery) * (idleW > 0.5 and 1 or 1.8)
		end
		e.t += dt
		local tw = e.t < IC.EarTime and e.dir * IC.EarTwitch * sin(math.pi * e.t / IC.EarTime) or 0
		rot(R, en, tw + (W.Canter + W.Gallop) * math.rad(20) * (1 - JW) - JW * math.rad(12), 0, 0)   -- lompat: telinga ke depan
	end
	-- kain pelana berayun ikut langkah
	local sway = 0.04 + 0.5 * abs(gaitBob) / max(0.05, R.scale) + 0.02 * sin(R.t * 1.6)
	rot(R, "ClothL", 0, 0, sway)
	rot(R, "ClothR", 0, 0, -sway)
	-- ===== kaki + penyelesai kuku
	-- Langkah 1 (hanya animasi penuh): pose kaki tanpa koreksi, ukur tinggi telapak tiap kuku di atas tanah.
	-- Langkah 2: badan depan & belakang diturunkan/dinaikkan supaya kuku yang menapak menyentuh tanah, kaki menapak
	--            yang tanahnya lebih tinggi menekuk; lalu pose akhir dipasang. Semua di frame yang sama (tanpa jeda).
	local fit = BC.GroundFit or 1
	local solve = full and fit > 0 and (R.jumpW < 0.5 or R.rearing)   -- melayang: kaki tidak dicocokkan ke tanah
	if solve then
		R.root.Transform = CFrame.fromAxisAngle(R.rootLat, -R.pitch)
		poseLegs(R, W, ph, strides, I, brace, tilt, hipRoll, false)
		rayP.FilterDescendantsInstances = chars
		local e0 = {}
		for _, leg in LEGS do
			local hp = R.B[leg .. "_Hoof"].TransformedWorldCFrame.Position
			local hit = castDown(hp + Vector3.new(0, 2.5 * R.scale, 0), 6 * R.scale)
			e0[leg] = hit and (hp.Y - R.hoofH[leg] - hit.Position.Y) or nil
			R.hits[leg] = hit   -- dipakai efek: material & titik kuku menapak
		end
		local kL, kP = 1 - exp(-dt * 30), 1 - exp(-dt * 40)
		-- kuku yang baru menapak / hampir terangkat dihitung lebih ringan (bobot kontak halus), jadi saat kaki berganti
		-- tinggi badan berubah mulus, tidak melompat ke kuku lain dalam satu frame
		local soft = (BC.ContactSoft or 0) * R.scale
		local down = (R.rearing and CFG.Rear.Down or BC.LiftDown) * R.scale              -- berdiri: pinggul turun jauh, kuku belakang tetap menapak
		if R.rearing then R.lift.F = damp(R.lift.F, R.lift.H, 20 * R.jumpW, dt) end      -- badan depan ikut poros pinggul
		for pair, legs in PAIRS do
			local float, any = -math.huge, false
			for _, leg in legs do
				local c = R.contactW[leg] * (1 - (I.rest[leg] or 0))
				if e0[leg] and c > 0.02 then
					any = true
					float = max(float, e0[leg] - (1 - c) * soft)
				end
			end
			if any then
				R.lift[pair] += (clamp(-float, -down, BC.IKMax * R.scale) * fit - R.lift[pair]) * kL
			else
				R.lift[pair] = damp(R.lift[pair], 0, 2, dt)   -- melayang (gallop): kembali pelan ke tinggi normal
			end
			if R.rearing and pair == "F" and e0.FL and e0.FR then      -- berdiri: kuku depan tidak boleh menembus tanah
				R.lift.F = max(R.lift.F, min(-min(e0.FL, e0.FR), BC.IKMax * R.scale))
			end
			for _, leg in legs do
				local tgt = 0
				local c = R.contactW[leg] * (1 - (I.rest[leg] or 0))
				if e0[leg] and c > 0.02 then
					tgt = c * clamp(-(e0[leg] + R.lift[pair]), 0, BC.IKMax * R.scale) * fit
				end
				R.pen[leg] += (tgt - R.pen[leg]) * kP
			end
		end
	else
		-- berdiri di dua kaki dilihat dari jauh (tanpa hitungan kuku): pinggul turun kira-kira sebanyak hasil hitungan dekat
		local drop = R.rearing and -(0.6 + 1.2 * max(0, R.jumpPose.Pitch)) * R.jumpW or 0
		for pair in R.lift do R.lift[pair] = damp(R.lift[pair], drop, R.rearing and 20 or 3, dt) end
		for _, leg in LEGS do R.pen[leg] = damp(R.pen[leg], 0, 5, dt) end
	end
	R.liftAvg = (R.lift.F + R.lift.H) * 0.5
	R.liftPitch = math.atan2(R.lift.F - R.lift.H, 2 * R.half)
	R.root.Transform = CFrame.new(R.rootUp * R.liftAvg) * CFrame.fromAxisAngle(R.rootLat, R.liftPitch - R.pitch)
	poseLegs(R, W, ph, strides, I, brace, tilt, hipRoll, true)
	-- ===== kuku menapak -> derap & debu, dipicu FASE KAKI (bobot menapak naik melewati 0.5), bukan timer
	local moving = 1 - (W.Idle or 0)
	for _, leg in LEGS do
		local s = R.stanceW[leg]
		if s >= 0.5 and R.prevSt[leg] < 0.5 and moving > 0.3 and solve and dist and dist <= CFG.FX.Distance
			and R.t - R.lastFall[leg] > 0.08 then
			R.lastFall[leg] = R.t
			FX.footfall(m, R, leg, R.hits[leg])
		end
		R.prevSt[leg] = s
	end
	if dist then FX.update(m, R, dt, dist) end
	if dbg then
		m:SetAttribute("DbgLift", Vector3.new(R.lift.F, R.lift.H, R.pitch))
		local sw = R.stanceW
		m:SetAttribute("DbgLegs", string.format("%.2f,%.2f,%.2f,%.2f", sw.FL, sw.FR, sw.HL, sw.HR))
	end
end

-- ================================================================ penunggang ikut goyang badan kuda (sendi akar, lokal)
local function riderFollow(m, R, dt)
	local rpl, rc = riderOf(m)
	local hrp = rc and rc:FindFirstChild("HumanoidRootPart")
	local joint = rc and ((rc:FindFirstChild("LowerTorso") and rc.LowerTorso:FindFirstChild("Root")) or (hrp and hrp:FindFirstChild("RootJoint")))
	local motor
	if joint and joint:IsA("Motor6D") then
		motor = {get = function() return joint.C0 end, set = function(cf) joint.C0 = cf end, id = joint}
	elseif joint and joint:IsA("AnimationConstraint") then
		local att = (joint.Attachment0 and joint.Attachment0.Parent == hrp) and joint.Attachment0 or joint.Attachment1
		if att and att.Parent == hrp then
			motor = {get = function() return att.CFrame end, set = function(cf) att.CFrame = cf end, id = att}
		end
	end
	if not (motor and hrp) then return end
	if not R.motor or R.motor.id ~= motor.id then
		restoreRider(R)
		R.motor, R.c0, R.c0Hrp, R.c0Size = motor, motor.get(), hrp, hrp.Size.Y
	end
	local f = R.rp.CFrame:VectorToWorldSpace(R.fwdL)
	f = Vector3.new(f.X, 0, f.Z).Unit
	local right = f:Cross(Vector3.yAxis).Unit
	local pg = (R.rp.CFrame * R.rootRest).Position
	local pb = (R.rp.CFrame * R.bodyRest).Position
	local Xw = CFrame.new(pg + Vector3.new(0, R.liftAvg, 0)) * CFrame.fromAxisAngle(right, R.liftPitch - R.pitch) * CFrame.new(-pg)
		* CFrame.new(pb + Vector3.new(0, R.bob, 0)) * CFrame.fromAxisAngle(right, R.bodyPitch) * CFrame.fromAxisAngle(f, R.roll) * CFrame.new(-pb)
	local hc = hrp.CFrame
	local lt = rc:FindFirstChild("LowerTorso")
	if lt and (R.jumpW or 0) < 0.3 then   -- tinggi duduk: panggul menempel permukaan pelana (badan kuda miring jauh: jangan diukur ulang)
		local bottom = lt.Position - Vector3.new(0, lt.Size.Y * 0.5, 0)
		local hit = workspace:Raycast(bottom + Vector3.new(0, 1.2, 0), Vector3.new(0, -9, 0), R.seatRP)
		if hit and hit.Normal.Y > 0.55 then
			-- riderRise dikurangi dulu: kalau tidak, gerak berdiri di sanggurdi (trot naik-turun, gallop) terhapus lagi di sini
			R.seat = clamp(R.seat + ((hit.Position.Y + 0.1) - (bottom.Y - (R.riderRise or 0))) * 0.35, -4, 3)
		end
	end
	-- kaki penunggang meredam pantulan (Absorb per gaya jalan): gerak naik-turun cepat badan kuda hanya diteruskan sebagian
	local dy = (Xw * hc).Position.Y - hc.Position.Y
	-- (selama lompat ikut rapat, supaya setelah mendarat tidak ada sisa redaman yang membuat penunggang melayang)
	R.riderDY += (dy - R.riderDY) * (1 - exp(-(dt or 1 / 60) * (4 + 40 * (R.jumpW or 0))))
	R.riderCorr = (R.riderDY - dy) * (R.riderAbsorb or 0)
	-- berdiri di sanggurdi (Rise): panggul naik & sedikit maju ke atas gumba
	local rise = R.riderRise or 0
	R.motor.set((hc:Inverse() * CFrame.new(0, R.riderCorr, 0) * Xw * hc) * CFrame.new(0, R.seat + rise, -rise * 0.35) * R.c0)
end

-- ================================================================ loop utama + LOD
local frame = 0
RunService.RenderStepped:Connect(function(dt)
	dt = min(dt, 0.25)   -- jangan dibatasi terlalu kecil: di fps rendah siklus kaki harus tetap secepat gerak kuda
	frame += 1
	local cam = workspace.CurrentCamera
	local camPos = cam and cam.CFrame.Position or Vector3.zero
	local chars
	for m in pending do      -- kuda baru: siap di frame yang sama
		if m.Parent and setup(m) then pending[m] = nil end
	end
	for m, R in rigs do
		if not m.Parent or not (m:GetAttribute("Rider") or m:GetAttribute("Summoner")) or not R.rp.Parent then
			release(m, R)
			continue
		end
		if not chars then
			chars = {}
			for _, pl in Players:GetPlayers() do if pl.Character then table.insert(chars, pl.Character) end end
		end
		local ex = table.clone(chars)
		table.insert(ex, m)
		follow(m, R, dt, ex)
		local d = (R.rp.Position - camPos).Magnitude
		local L = CFG.LOD
		R.accDt += dt
		local due = d <= L.Full or (d <= L.Half and frame % 2 == 0) or (d <= L.Far and R.accDt >= 0.125)
		if due and d <= L.Far then
			step(m, R, R.accDt, d <= L.Full, ex, d)
			R.accDt = 0
		elseif d > L.Far then
			R.accDt = 0
			FX.update(m, R, dt, d)   -- matikan awan & aura kuda yang jauh
		end
		if m:GetAttribute("Rider") then
			riderFollow(m, R, dt)
		elseif R.motor then   -- penunggang turun (kuda masih ada sebentar): kembalikan sendi akarnya
			restoreRider(R)
		end
		if due and d <= L.Half then   -- paling akhir: kepala kuda & tangan penunggang sudah di posisi frame ini
			local _, ch = riderOf(m)
			Reins.update(m, R, d <= L.Full and dt or dt * 2, ch)
		end
	end
end)

-- ================================================================ pose penunggang (duduk mengapit pelana, memegang kendali)
-- ditulis di PreSimulation (setelah animator bawaan) supaya menimpa animasi bawaan, untuk semua penunggang yang terlihat
local JOINTS = {Waist = "UpperTorso", Neck = "Head", LeftHip = "LeftUpperLeg", RightHip = "RightUpperLeg", LeftKnee = "LeftLowerLeg",
	RightKnee = "RightLowerLeg", LeftAnkle = "LeftFoot", RightAnkle = "RightFoot", LeftShoulder = "LeftUpperArm",
	RightShoulder = "RightUpperArm", LeftElbow = "LeftLowerArm", RightElbow = "RightLowerArm", LeftWrist = "LeftHand", RightWrist = "RightHand"}
local function joint(ch, n)
	local part = ch:FindFirstChild(JOINTS[n])
	local j = part and part:FindFirstChild(n)
	if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then return j end
end
local A_ = CFrame.Angles
RunService.PreSimulation:Connect(function()
	local RC = CFG.Rider
	local RG = RC.Gaits or {}
	for m, R in rigs do
		local _, ch = riderOf(m)
		if ch and m.Parent and ch:FindFirstChild("UpperTorso") then
			local W = R.W
			local function mix(field)   -- postur per gaya jalan, dicampur menurut bobot gaya jalan
				local v = 0
				for g, w in W do
					local p = RG[g]
					if p and w > 0 then v += w * (p[field] or 0) end
				end
				return v
			end
			local Wk, T, G = W.Walk, W.Trot, W.Canter + W.Gallop
			local ph = R.phase * TAU
			-- trot posting: naik saat satu pasangan diagonal menapak, duduk saat pasangan lainnya (sekali per langkah)
			local q = (R.phase + (R.shift and R.shift.Trot or 0) - (RC.PostShift or 0)) % 1
			local post = W.Trot * (RG.Trot and RG.Trot.Post or 0) * (q < 0.5 and sin(math.pi * q / 0.5) ^ 2 or 0)
			-- lompat: posisi lompat (berdiri di sanggurdi, condong ke depan, tangan maju di leher kuda); penunggang ikut
			-- badan kuda penuh (tanpa redam) supaya tidak terpisah dari pelana saat tolakan
			local JW, JP = R.jumpW or 0, R.jumpPose
			R.riderRise = (mix("Rise") + post) * (1 - JW) + JW * JP.Rise
			R.riderAbsorb = mix("Absorb") * (1 - JW)
			local yaw = R.yawV or 0
			R.steer = (R.steer or 0) + (clamp(yaw / 2.2, -1, 1) - (R.steer or 0)) * 0.15
			local st = R.steer
			local tl, tr = max(0, st), max(0, -st)   -- belok kiri, belok kanan
			-- condong (walk tegak, trot sedikit, gallop condong ke depan) + ikut ayun badan kuda
			local lean = -(mix("Lean") + post * 0.2) + (R.bodyPitch or 0) * 0.9
			local hands = 0.06 * Wk * sin(2 * ph + 0.4) + 0.08 * T * sin(2 * ph) + 0.16 * G * sin(ph + 1.2) + mix("Hands")
			-- pinggul & lutut: postur gaya jalan; lutut ikut meredam pantulan (riderCorr) dan meluruskan saat posting naik
			local dH = mix("Hip")
			local dK = mix("Knee") + post * 0.6 + (R.riderCorr or 0) * 0.5
			if JW > 0 then
				-- condong lompat diukur terhadap tanah: badan kuda sudah memutar penunggang, jadi dikurangi pitch kuda
				lean = lean * (1 - JW) + JW * (-JP.Lean - (R.bodyPitch or 0))
				hands = hands * (1 - JW) + JW * JP.Hands
				dH = dH * (1 - JW) + JW * JP.Hip
				dK = dK * (1 - JW) + JW * JP.Knee
			end
			local H, K, An = RC.Hip, RC.Knee, RC.Ankle
			local pose = {
				Waist = A_(lean, 0.12 * st, 0), Neck = A_(-lean * 0.6, 0.15 * st, 0),
				LeftHip = A_(H[1] + dH, -H[2], -H[3]), RightHip = A_(H[1] + dH, H[2], H[3]),
				LeftKnee = A_(K[1] + dK, 0, K[3]), RightKnee = A_(K[1] + dK, 0, -K[3]),
				LeftAnkle = A_(An[1] - dK * 0.5, 0, An[3]), RightAnkle = A_(An[1] - dK * 0.5, 0, -An[3]),
				-- belok: tangan sisi dalam menarik kendali ke pinggang, tangan sisi luar maju memberi kelonggaran
				LeftShoulder = A_(0.8 + hands - 0.8 * tl + 0.25 * tr, 0, 0.9 - 0.15 * (tl + tr)),
				RightShoulder = A_(0.8 + hands - 0.8 * tr + 0.25 * tl, 0, -0.9 + 0.15 * (tl + tr)),
				LeftElbow = A_(0.55 + 0.9 * tl - 0.15 * tr, 0, 0), RightElbow = A_(0.55 + 0.9 * tr - 0.15 * tl, 0, 0),
				LeftWrist = A_(0.2, 0, 0), RightWrist = A_(0.2, 0, 0),
			}
			if ch:FindFirstChildOfClass("Tool") then   -- memegang senjata: tangan kanan pose menyerbu, tebasan tidak ditimpa
				pose.LeftShoulder = A_(0.8 + hands - 0.4 * tl + 0.15 * tr, 0, 1.25 - 0.25 * tl)
				pose.LeftElbow = A_(0.55 + 0.5 * tl, 0, 0)
				local hum_ = ch:FindFirstChildOfClass("Humanoid")
				local anim_ = hum_ and hum_:FindFirstChildOfClass("Animator")
				local attacking = false
				if anim_ then
					for _, tr in anim_:GetPlayingAnimationTracks() do
						if not tr.Looped and tr.Priority.Value >= Enum.AnimationPriority.Action.Value then attacking = true break end
					end
				end
				if attacking then
					pose.RightShoulder, pose.RightElbow, pose.RightWrist = nil, nil, nil
				else
					local bob = 0.05 * T * sin(2 * ph) + 0.1 * G * sin(ph + 0.9) + 0.03 * sin((R.t or 0) * 1.3)
					pose.RightShoulder = A_(0.55 + 0.15 * G + bob, 0, 0.55 + 0.1 * max(0, -st))
					pose.RightElbow = A_(0.45 - 0.1 * G, 0, 0)
					pose.RightWrist = A_(1.3 - 0.5 * bob, 0, 0)
				end
			end
			local tune = workspace:GetAttribute("RideTune")   -- uji: "Joint=x,y,z;..." menimpa pose
			if tune then
				for n, x, y, z in tune:gmatch("(%a+)=([%-%d%.]+),([%-%d%.]+),([%-%d%.]+)") do pose[n] = A_(tonumber(x), tonumber(y), tonumber(z)) end
			end
			for n, cf in pose do
				local j = joint(ch, n)
				if j then j.Transform = cf end
			end
		end
	end
end)
