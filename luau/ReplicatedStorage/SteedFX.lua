-- SteedFX: suara & efek Kuda Langit di CLIENT (setiap pemain mendengar/melihat kuda yang dekat dengannya).
-- Dipanggil SteedAnimator:
--   FX.footfall(m, R, leg, hit) : saat kuku MENAPAK (dipicu fase kaki, bukan timer) -> derap sesuai permukaan & gaya jalan,
--                                 debu sesuai warna tanah, gumpal awan tipis (kuda langit), cipratan di air
--   FX.update(m, R, dt, dist)   : awan tipis di kuku & aura qi (ikut kecepatan), dengus/ringkik sesekali, ringkik saat dinaiki
--   FX.jump(m, R) / FX.land(m, R, leg, hit) : lompat -> kadang dengus saat menolak; derap & debu berat saat mendarat
--   FX.release(R)               : bersihkan
-- Semua angka di ReplicatedStorage.SteedConfig (bagian Sound & FX).
local RS = game:GetService("ReplicatedStorage")
local CFG = require(RS:WaitForChild("SteedConfig"))
local rng = Random.new()
local FX = {}

local GAITS = {"Walk", "Trot", "Canter", "Gallop"}
local LEGS = {"FL", "FR", "HL", "HR"}
-- material -> jenis permukaan untuk suara & debu
local SURFACE = {
	Concrete = "Stone", Brick = "Stone", Cobblestone = "Stone", Granite = "Stone", Marble = "Stone", Slate = "Stone",
	Pebble = "Stone", Rock = "Stone", Basalt = "Stone", Limestone = "Stone", Pavement = "Stone", Asphalt = "Stone",
	CrackedLava = "Stone", Plastic = "Stone", SmoothPlastic = "Stone", Neon = "Stone", Metal = "Stone",
	DiamondPlate = "Stone", CorrodedMetal = "Stone", Foil = "Stone", Glass = "Stone", Ice = "Stone", Glacier = "Stone",
	CeramicTiles = "Stone", ClayRoofTiles = "Stone", RoofShingles = "Stone", Plaster = "Stone", ForceField = "Stone",
	Wood = "Wood", WoodPlanks = "Wood", Cardboard = "Wood",
	Grass = "Earth", LeafyGrass = "Earth", Ground = "Earth", Mud = "Earth", Sand = "Earth", Salt = "Earth",
	Fabric = "Earth", Carpet = "Earth", Rubber = "Earth", Leather = "Earth",
	Snow = "Snow",
}
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local waterRP = RaycastParams.new()
waterRP.FilterType = Enum.RaycastFilterType.Include

local function NS(a, b, c)
	if c then return NumberSequence.new({NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.5, b), NumberSequenceKeypoint.new(1, c)}) end
	return NumberSequence.new({NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(1, b)})
end

-- bobot gaya jalan bergerak (tanpa Idle), dinormalkan
local function moveMix(W, tbl, field)
	local v, tot = 0, 0
	for _, g in GAITS do
		local w = W[g] or 0
		if w > 0 and tbl[g] then
			v += w * (tbl[g][field] or 0)
			tot += w
		end
	end
	return tot > 0 and v / tot or 0
end

-- ================================================================ suara
local function newSound(parent, src, region, maxDist)
	local s = Instance.new("Sound")
	local id, a, b = src, nil, nil
	if type(src) == "table" then id, a, b = src[1], src[2], src[3] end
	if region and not a then a, b = region[1], region[2] end
	s.SoundId = tostring(id):match("^%d+$") and ("rbxassetid://" .. id) or id
	if a then
		s.PlaybackRegionsEnabled = true
		s.PlaybackRegion = NumberRange.new(a, b)
	end
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 8
	s.RollOffMaxDistance = maxDist
	s.Parent = parent
	return s, a or 0
end

-- satu suara dari daftar (dipakai ulang per tempat, dibuat saat pertama dibutuhkan)
local function playFrom(st, holder, key, list, region, vol, pitch, maxDist)
	if not (holder and list and #list > 0) then return end
	local i = rng:NextInteger(1, #list)
	if i == st.last[key] then i = i % #list + 1 end      -- jangan potongan yang sama dua kali berturut-turut
	st.last[key] = i
	st.snd[holder] = st.snd[holder] or {}
	local k = key .. i
	local rec = st.snd[holder][k]
	if not rec then
		local s, t0 = newSound(holder, list[i], region, maxDist)
		rec = {s = s, t0 = t0}
		st.snd[holder][k] = rec
	end
	rec.s.Volume = vol
	rec.s.PlaybackSpeed = pitch
	rec.s.TimePosition = rec.t0
	rec.s:Play()
end

-- suara dari mulut kuda; nada dasarnya beda tiap kuda
local function voice(m, st, R, key, set, vol, maxDist)
	local S = CFG.Sound
	local pitch = (S.VoicePitch[m:GetAttribute("Kuda")] or 1) * rng:NextNumber(0.96, 1.05)
	playFrom(st, R.B.Head, key, set.Ids, nil, S.Volume * set.Volume * (vol or 1), pitch, maxDist or 90)
end

local function jingle(st, R, vol)
	local S = CFG.Sound
	playFrom(st, R.B.Body or R.B.Head, "Tack", S.Tack.Ids, nil, S.Volume * S.Tack.Volume * vol, rng:NextNumber(0.95, 1.06), 70)
end

-- lembar suara diunduh di awal supaya panggilan pertama tidak telat
task.spawn(function()
	local list, seen = {}, {}
	local function walk(v)
		if type(v) == "string" and not seen[v] and v:match("^%d+$") then
			seen[v] = true
			local s = Instance.new("Sound")
			s.SoundId = "rbxassetid://" .. v
			table.insert(list, s)
		elseif type(v) == "table" then
			for _, x in v do walk(x) end
		end
	end
	walk(CFG.Sound)
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(list) end)
	for _, s in list do s:Destroy() end
end)

-- ================================================================ partikel
local function ensure(m, R)
	if R.fx then return R.fx end
	local F = CFG.FX
	local sc = R.scale or 1
	local st = {snd = {}, last = {}, clouds = {}, idleT = rng:NextNumber(table.unpack(CFG.Sound.Idle.Every)),
		nickerT = rng:NextNumber(table.unpack(CFG.Sound.Nicker.Every)), hadRider = m:GetAttribute("Rider") ~= nil, wasRunning = false}
	R.fx = st
	-- titik dunia untuk semburan debu/awan/cipratan (Attachment di Terrain dipindah ke titik kuku)
	local at = Instance.new("Attachment")
	at.Name = "SteedFX_" .. m.Name
	at.Parent = workspace.Terrain
	st.at = at
	local dust = Instance.new("ParticleEmitter")
	dust.Name = "Dust"
	dust.Texture, dust.Rate, dust.LightInfluence = SMOKE, 0, 1
	dust.Size = NS(0.6 * sc, 2.4 * sc)
	dust.Transparency = NS(0.35, 1)
	dust.Lifetime = NumberRange.new(0.55, 1.1)
	dust.Speed = NumberRange.new(2.5 * sc, 6 * sc)
	dust.SpreadAngle = Vector2.new(75, 75)
	dust.EmissionDirection = Enum.NormalId.Top
	dust.Acceleration = Vector3.new(0, -3, 0)
	dust.Drag = 3.5
	dust.RotSpeed = NumberRange.new(-60, 60)
	dust.Rotation = NumberRange.new(0, 360)
	dust.Parent = at
	st.dust = dust
	local puff = Instance.new("ParticleEmitter")
	puff.Name = "CloudPuff"
	puff.Texture, puff.Rate, puff.LightInfluence, puff.LightEmission = SMOKE, 0, 0.6, 0.25
	puff.Color = ColorSequence.new(F.Cloud.Color)
	puff.Size = NS(0.8 * sc, 2.8 * sc)
	puff.Transparency = NS(F.Cloud.Transparency, 1)
	puff.Lifetime = NumberRange.new(0.8, 1.5)
	puff.Speed = NumberRange.new(1 * sc, 3 * sc)
	puff.SpreadAngle = Vector2.new(85, 85)
	puff.EmissionDirection = Enum.NormalId.Top
	puff.Acceleration = Vector3.new(0, 0.8, 0)
	puff.Drag = 2.5
	puff.Rotation = NumberRange.new(0, 360)
	puff.RotSpeed = NumberRange.new(-30, 30)
	puff.Parent = at
	st.puff = puff
	local splash = Instance.new("ParticleEmitter")
	splash.Name = "Splash"
	splash.Texture, splash.Rate, splash.LightInfluence = SMOKE, 0, 1
	splash.Color = ColorSequence.new(Color3.fromRGB(225, 240, 255))
	splash.Size = NS(0.25 * sc, 0.9 * sc)
	splash.Transparency = NS(0.2, 1)
	splash.Lifetime = NumberRange.new(0.4, 0.7)
	splash.Speed = NumberRange.new(7 * sc, 12 * sc)
	splash.SpreadAngle = Vector2.new(35, 35)
	splash.EmissionDirection = Enum.NormalId.Top
	splash.Acceleration = Vector3.new(0, -45, 0)
	splash.Parent = at
	st.splash = splash
	-- awan tipis terus-menerus di keempat kuku (kuda langit berjalan di atas awan)
	for _, leg in LEGS do
		local hoof = R.B[leg .. "_Hoof"]
		local hp = hoof and (hoof:FindFirstChild("HoofPoint") or hoof)
		if hp then
			local c = Instance.new("ParticleEmitter")
			c.Name = "HoofCloud"
			c.Texture, c.LightInfluence, c.LightEmission = SMOKE, 0.4, 0.45
			c.Color = ColorSequence.new(F.Cloud.Color)
			c.Size = NS(0.6 * sc, 1.4 * sc, 2.2 * sc)
			c.Transparency = NS(1, F.Cloud.Transparency, 1)
			c.Lifetime = NumberRange.new(0.9, 1.7)
			c.Speed = NumberRange.new(0.2 * sc, 0.8 * sc)
			c.SpreadAngle = Vector2.new(180, 180)
			c.Acceleration = Vector3.new(0, 0.5, 0)
			c.Drag = 2
			c.Rotation = NumberRange.new(0, 360)
			c.RotSpeed = NumberRange.new(-20, 20)
			c.Rate = 0
			c.Parent = hp
			st.clouds[leg] = c
		end
	end
	-- aura qi: kilau halus naik dari seluruh badan
	local coat = m:FindFirstChild("Coat")
	if F.Aura.Enabled and coat and coat:IsA("BasePart") then
		local a = Instance.new("ParticleEmitter")
		a.Name = "QiAura"
		a.Texture, a.LightEmission, a.LightInfluence = SPARK, 1, 0
		a.Color = ColorSequence.new(F.Aura.Color, F.Aura.Color2)
		a.Size = NS(0.18 * sc, 0.32 * sc, 0)
		a.Transparency = NS(0.35, 1)
		a.Lifetime = NumberRange.new(1.0, 2.0)
		a.Speed = NumberRange.new(0.4 * sc, 1.4 * sc)
		a.EmissionDirection = Enum.NormalId.Top
		a.Shape = Enum.ParticleEmitterShape.Box
		a.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		a.Rate = F.Aura.Rate
		a.Parent = coat
		st.aura = a
	end
	return st
end

-- warna debu: warna material terrain atau warna part, dicampur abu-abu terang
local function dustColor(hit)
	local c
	if hit.Instance == workspace.Terrain then
		local ok, col = pcall(function() return workspace.Terrain:GetMaterialColor(hit.Material) end)
		c = ok and col or Color3.fromRGB(150, 130, 100)
	elseif hit.Instance:IsA("BasePart") then
		c = hit.Instance.Color
	else
		c = Color3.fromRGB(160, 150, 140)
	end
	return c:Lerp(Color3.fromRGB(205, 195, 180), 0.45)
end

-- ================================================================ kuku menapak
-- mixW (opsional) = bobot gaya jalan pengganti untuk volume & jumlah partikel; boost (opsional) = lebih berat (pendaratan)
function FX.footfall(m, R, leg, hit, mixW, boost)
	local S, F = CFG.Sound, CFG.FX
	if not (S.Enabled or F.Enabled) or not hit then return end
	local st = ensure(m, R)
	local W = mixW or R.W
	boost = boost or 1
	local hoof = R.B[leg .. "_Hoof"]
	local hp = hoof and (hoof:FindFirstChild("HoofPoint") or hoof)
	-- air dangkal di atas tanah? (raycast terrain dengan air)
	local surface = SURFACE[hit.Material.Name] or "Stone"
	local water = false
	waterRP.FilterDescendantsInstances = {workspace.Terrain}
	local wHit = workspace:Raycast(hit.Position + Vector3.new(0, 3, 0), Vector3.new(0, -3.05, 0), waterRP)
	if wHit and wHit.Material == Enum.Material.Water then water, surface = true, "Water" end
	-- suara derap
	if S.Enabled then
		local set = S.Surfaces[surface] or S.Surfaces.Stone
		local gv, gp = moveMix(W, S.Gaits, "Volume"), moveMix(W, S.Gaits, "Pitch")
		local pitch = (set.Pitch or 1) * (gp > 0 and gp or 1) * (1 + rng:NextNumber(-S.PitchJitter, S.PitchJitter))
		local vb = 1 + (boost - 1) * 0.5
		playFrom(st, hp, surface, set.Ids, set.Region, S.Volume * (set.Volume or 1) * gv * vb, pitch / math.sqrt(vb), S.MaxDistance)
		if not mixW then
			if leg == S.Tack.Leg then jingle(st, R, moveMix(W, S.Gaits, "Tack")) end
			if leg == S.Breath.Leg and (W.Gallop or 0) > 0.5 then voice(m, st, R, "Breath", S.Breath, W.Gallop, 60) end
		end
	end
	-- debu, awan, cipratan
	if F.Enabled then
		st.at.WorldPosition = hit.Position + Vector3.new(0, 0.15, 0)
		if water then
			st.splash:Emit(math.floor(moveMix(W, F.Burst, "Splash") * boost + 0.5))
		else
			local n = moveMix(W, F.Burst, "Dust") * (F.Dusty[surface] or 0.5) * boost
			if n >= 0.5 then
				st.dust.Color = ColorSequence.new(dustColor(hit))
				st.dust:Emit(math.floor(n + 0.5))
			end
		end
		local c = moveMix(W, F.Burst, "Cloud") * boost
		if c >= 0.5 then st.puff:Emit(math.floor(c + 0.5)) end
	end
end

-- ================================================================ lompat (dipanggil SteedAnimator)
-- tolakan: kadang dengus.  mendarat: derap & debu lebih berat dari gallop (kaki depan dulu, kaki belakang sesaat kemudian)
local LAND_W = {Gallop = 1}
function FX.jump(m, R)
	local S, J = CFG.Sound, CFG.Jump
	if not (S.Enabled and J) or rng:NextNumber() >= (J.SnortChance or 0) then return end
	local st = ensure(m, R)
	voice(m, st, R, "Snort", S.Snort)
end

function FX.land(m, R, leg, hit)
	FX.footfall(m, R, leg, hit, LAND_W, CFG.Jump and CFG.Jump.LandBoost or 1.5)
	if leg == "FL" and hit and CFG.Sound.Enabled then jingle(ensure(m, R), R, 1.3) end
end

-- ================================================================ tiap langkah animasi
function FX.update(m, R, dt, dist)
	local S, F = CFG.Sound, CFG.FX
	local near = dist <= F.Distance
	if not near then
		if R.fx then
			for _, c in R.fx.clouds do c.Rate = 0 end
			if R.fx.aura then R.fx.aura.Enabled = false end
		end
		return
	end
	local st = ensure(m, R)
	local spd = R.spd or 0
	local run = math.clamp(spd / 40, 0, 1)
	-- awan di kuku: sedikit saat diam, makin banyak saat berlari
	local rate = F.Enabled and (F.Cloud.Rate + (F.Cloud.RunRate - F.Cloud.Rate) * run) or 0
	for _, c in st.clouds do c.Rate = rate end
	if st.aura then
		st.aura.Enabled = F.Enabled and F.Aura.Enabled
		st.aura.Rate = F.Aura.Rate * (1 + run)
	end
	if not S.Enabled then return end
	local idle = (R.W.Idle or 0) > 0.7
	-- ringkik saat baru dinaiki: jatuh tepat waktu kuda berdiri di dua kaki belakang
	local hasRider = m:GetAttribute("Rider") ~= nil
	if hasRider and not st.hadRider and rng:NextNumber() < S.Neigh.OnMount then
		task.delay(0.2, function()
			if m.Parent and R.fx == st then voice(m, st, R, "Neigh", S.Neigh, 1, 170) end
		end)
	end
	st.hadRider = hasRider
	-- dengus setelah berlari kencang lalu berhenti
	if spd > 25 then st.wasRunning = true end
	if st.wasRunning and spd < 2 then
		st.wasRunning = false
		if rng:NextNumber() < 0.75 then
			task.delay(rng:NextNumber(0.1, 0.5), function()
				if m.Parent and R.fx == st then voice(m, st, R, "Snort", S.Snort) end
			end)
		end
	end
	-- sesekali saat diam: dengus, bibir bergetar, panggilan halus
	if idle then
		st.idleT -= dt
		if st.idleT <= 0 then
			st.idleT = rng:NextNumber(table.unpack(S.Idle.Every))
			voice(m, st, R, "Idle", S.Idle)
		end
		st.nickerT -= dt
		if st.nickerT <= 0 then
			st.nickerT = rng:NextNumber(table.unpack(S.Nicker.Every))
			voice(m, st, R, "Nicker", S.Nicker)
		end
	end
end

function FX.release(R)
	local st = R.fx
	if not st then return end
	R.fx = nil
	if st.at then st.at:Destroy() end
	for _, c in st.clouds do c:Destroy() end
	if st.aura then st.aura:Destroy() end
	for _, group in st.snd do
		for _, rec in group do rec.s:Destroy() end
	end
end

return FX
