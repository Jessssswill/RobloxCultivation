-- Kuda Langit: panggil + naik (toggle). Panggil: pemain bersiul, kuda muncul dari awan emas di kejauhan, datang melengkung
-- sambil melambat dan berhenti melintang dengan sisi kiri di depan pemain, lalu pemain naik lewat sanggurdi kiri; kuda dilas
-- ke HumanoidRootPart dan HipHeight dinaikkan supaya kuku menyentuh tanah.
-- Turun: kaki kanan diayun balik, merosot di sisi kiri; kuda berdiri sebentar lalu berderap pergi dan lenyap ke awan.
-- Server hanya menentukan lintasan, waktu, dan hasil akhirnya; gerak kuda & pemain dijalankan tiap client
-- (SteedAnimator, SteedClient) dari jam server. Semua angka & pose: SteedConfig bagian Call, Mount, Dismount.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local CS = game:GetService("CollectionService")
local Core = require(script.Parent:WaitForChild("CombatCore"))
local FX = require(script.Parent:WaitForChild("MountFX"))   -- efek panggil setara wujud iblis
local Armor = require(script.Parent:WaitForChild("SteedArmor"))   -- pilihan kuda & armor pemain
local CFG = require(RS:WaitForChild("SteedConfig"))
local Path = require(RS:WaitForChild("SteedPath"))
local remote = RS:WaitForChild("QiRemotes"):WaitForChild("Steed")
local HORSES = RS:WaitForChild("SteedHorses")          -- Model tiap kuda; daftarnya di SteedConfig.Horses
local SIT = 1.4           -- pusat HumanoidRootPart di atas titik pelana (studs, skala penunggang 1)
local HORSE_K = 0.576     -- kuda diperkecil supaya proporsinya seperti kuda & orang sungguhan (gumba setinggi bahu orang)
local RIDER_K = 1.0       -- penunggang TIDAK diperbesar lagi (Will 2026-11-12: dulu 1.25 + kuda 0.72, bangunan jadi terlihat kecil)
local COOLDOWN = 1.5
local active, last, calling = {}, {}, {}

-- bunyi sekali dari SteedConfig.Sound.Events; at = jeda (detik), kuda = Id kuda untuk nada suaranya
local function sound(parent, name, at, kuda)
	local S = CFG.Sound
	local E = S.Events[name]
	if not (S.Enabled and E) then return end
	if at then
		task.delay(at, function() if parent:IsDescendantOf(workspace) then sound(parent, name, nil, kuda) end end)
		return
	end
	local src = E.Ids[math.random(#E.Ids)]
	local s = Instance.new("Sound")
	s.Name = "Steed" .. name
	if type(src) == "table" then
		s.SoundId = "rbxassetid://" .. src[1]
		s.PlaybackRegionsEnabled, s.PlaybackRegion = true, NumberRange.new(src[2], src[3])
	else
		s.SoundId = "rbxassetid://" .. src
	end
	s.Volume = S.Volume * E.Volume
	s.PlaybackSpeed = (0.97 + math.random() * 0.06) * (E.Voice and S.VoicePitch[kuda] or 1)
	s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 10, E.Distance
	s.Parent = parent
	s:Play()
	Debris:AddItem(s, 5)
end

local function puff(pos, name)            -- name = "Appear" (muncul) / "Vanish" (lenyap)
	local a = Instance.new("Part")
	a.Anchored, a.CanCollide, a.CanQuery, a.CanTouch, a.Transparency, a.Size = true, false, false, false, 1, Vector3.one
	a.Position = pos
	a.Parent = workspace
	local c = Instance.new("ParticleEmitter")
	c.Texture = "rbxasset://textures/particles/smoke_main.dds"
	c.Color = ColorSequence.new(Color3.fromRGB(255, 250, 240))
	c.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 4), NumberSequenceKeypoint.new(1, 11)})
	c.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1)})
	c.Lifetime, c.Speed, c.SpreadAngle, c.Drag = NumberRange.new(0.8, 1.4), NumberRange.new(8, 16), Vector2.new(180, 180), 4
	c.Rate = 0
	c.Parent = a
	c:Emit(28)
	local s = Instance.new("ParticleEmitter")
	s.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	s.Color = ColorSequence.new(Color3.fromRGB(255, 220, 140))
	s.LightEmission, s.Size = 1, NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0)})
	s.Lifetime, s.Speed, s.SpreadAngle, s.Rate = NumberRange.new(0.6, 1), NumberRange.new(10, 20), Vector2.new(180, 180), 0
	s.Parent = a
	s:Emit(40)
	sound(a, name)
	Debris:AddItem(a, 2.5)
end

-- tanah di bawah titik (abaikan karakter & kuda)
local groundRP = RaycastParams.new()
groundRP.FilterType = Enum.RaycastFilterType.Exclude
groundRP.RespectCanCollide = true
local function groundY(pos, ignore, fallback)
	groundRP.FilterDescendantsInstances = ignore
	local hit = workspace:Raycast(pos + Vector3.new(0, 25, 0), Vector3.new(0, -80, 0), groundRP)
	return hit and hit.Position.Y or fallback
end

local flat = Path.flat
local function now() return workspace:GetServerTimeNow() end

-- titik mendarat saat turun: samping kiri kuda; kalau terhalang dinding coba kanan; kalau tetap terhalang: nil (turun di tempat)
local wallRP = RaycastParams.new()
wallRP.FilterType = Enum.RaycastFilterType.Exclude
wallRP.RespectCanCollide = true
local function landingSpot(m, hrp)
	local ignore = {m}
	for _, p in Players:GetPlayers() do if p.Character then table.insert(ignore, p.Character) end end
	wallRP.FilterDescendantsInstances = ignore
	groundRP.FilterDescendantsInstances = ignore
	local fwd = flat(hrp.CFrame.LookVector)
	local right = fwd:Cross(Vector3.yAxis).Unit
	for _, side in {-1, 1} do
		local dir = right * side
		local low = hrp.Position - Vector3.new(0, 3, 0)
		if not workspace:Raycast(hrp.Position, dir * 6.5, wallRP) and not workspace:Raycast(low, dir * 6.5, wallRP) then
			local spot = hrp.Position + dir * CFG.Dismount.Spot
			local hit = workspace:Raycast(spot + Vector3.new(0, 2, 0), Vector3.new(0, -40, 0), wallRP)
			if hit and hit.Normal.Y > 0.5 then return hit.Position, fwd, side end
		end
	end
	return nil, fwd
end

-- lintasan kuda di atas tanah: aman kalau tidak menembus dinding dan tidak ada anak tangga / jurang curam
-- (cv = kurva SteedPath, y = tinggi tanah di awal; hasil: tinggi tanah di ujung, atau nil)
local function pathGround(cv, y, ignore)
	wallRP.FilterDescendantsInstances = ignore
	local prev
	for i = 0, 12 do
		local p = Path.at(cv, cv.L * i / 12)
		local hit = workspace:Raycast(Vector3.new(p.X, y + 6, p.Z), Vector3.new(0, -14, 0), wallRP)
		if not hit or hit.Normal.Y < 0.6 or hit.Material == Enum.Material.Water or (prev and math.abs(hit.Position.Y - y) > 3) then return nil end
		y = hit.Position.Y
		local q = Vector3.new(p.X, y + 4, p.Z)
		if prev and workspace:Raycast(prev, q - prev, wallRP) then return nil end
		prev = q
	end
	return y
end

local function act(plr, kind, t0, dur, side)      -- gerakan badan pemain, dianimasikan semua client
	plr:SetAttribute("SteedAct", kind)
	plr:SetAttribute("SteedActDur", dur)
	plr:SetAttribute("SteedActSide", side)
	plr:SetAttribute("SteedActT0", t0)
end

-- kuda ditinggal: berdiri sebentar (atau terus berlari kalau pemain turun sambil jalan), berderap pergi, lenyap ke awan
local function leave(m, info, spd)
	local C = CFG.Call
	local rp = m.RootPart
	local ignore = {m}
	for _, p in Players:GetPlayers() do if p.Character then table.insert(ignore, p.Character) end end
	local dir = info.dir
	local right = dir:Cross(Vector3.yAxis).Unit
	local a = Vector3.new(rp.Position.X, 0, rp.Position.Z)
	local y = rp.Position.Y - info.foot
	local moving = spd > 8
	if not moving then sound(rp, "Goodbye", CFG.Sound.Events.Goodbye.At, m:GetAttribute("Kuda")) end
	local v1 = moving and spd or C.LeaveRun
	local cv
	for _, k in {{34, 5}, {34, -5}, {30, 16}, {20, 0}} do      -- lurus ke depan agak menjauh; kalau terhalang cari arah lain
		local d = a + dir * k[1] + right * k[2]
		local c = Path.curve(a, a + dir * k[1] * 0.4, d - (dir * 2 + right * k[2] * 0.1).Unit * k[1] * 0.35, d)
		if pathGround(c, y, ignore) then cv = c break end
	end
	if not cv then
		task.wait(C.LeaveAfter + 0.6)
	else
		if not moving then task.wait(C.LeaveAfter) end
		if not m.Parent then return end
		local v0 = moving and spd or 0
		local t = math.min(C.LeaveTime, Path.time(cv.L, v0, v1, C.LeaveAccel))
		Path.write(m, cv, v0, v1, C.LeaveAccel, now())
		task.wait(t)
		if not m.Parent then return end
		local p, d = Path.at(cv, (Path.speed(cv.L, v0, v1, C.LeaveAccel, t)))
		rp.CFrame = Path.rootAt(info.rot0, info.fwd0, info.foot, Vector3.new(p.X, groundY(Vector3.new(p.X, y, p.Z), ignore, y), p.Z), d)
	end
	puff(rp.Position, "Vanish")
	m:Destroy()
end

-- turun: smooth = turun lewat sisi kuda; tidak smooth = langsung (meditasi, mati)
local function dismount(plr, smooth, still)
	local a = active[plr]
	if not a then return end
	active[plr] = nil
	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local m = a.model
	local rp = m and m.Parent and m:FindFirstChild("RootPart")
	local spot, fwd, side
	if smooth and rp and hum and hrp and hum.Health > 0 and char.Parent then spot, fwd, side = landingSpot(m, hrp) end
	local spd = 0
	if spot then
		local v = hrp.AssemblyLinearVelocity
		spd = still and 0 or math.min(Vector3.new(v.X, 0, v.Z).Magnitude, 70)
		-- lepas las penunggang; kuda tetap dianimasikan client (atribut Summoner)
		local w = rp:FindFirstChild("RiderWeld")
		if w then w:Destroy() end
		rp.Anchored = true
		m:SetAttribute("Summoner", plr.UserId)
		m:SetAttribute("AnimSpeed", 0)
		m:SetAttribute("Rider", nil)
		local D = CFG.Dismount
		local dur = spd > 8 and D.Fast or D.Time
		local seat = hrp.Position
		local ground = Vector3.new(seat.X, spot.Y, seat.Z)
		act(plr, "Dismount", now(), dur, side)
		remote:FireClient(plr, "Dismount", Path.seatFrame(ground, fwd), hrp.Size.Y / 2 + a.hip, seat.Y - spot.Y, now(), dur, side)
		sound(hrp, "Rustle")
		sound(hrp, "Land", dur * CFG.Sound.Events.Land.At)
	end
	plr:SetAttribute("Mounted", nil)
	if hum then
		-- ScaleTo dulu (ia ikut mengalikan HipHeight), baru HipHeight asli dipasang: kalau terbalik karakter tenggelam
		if a.scale and char and char.Parent then pcall(function() char:ScaleTo(a.scale) end) end
		hum.HipHeight = a.hip
		hum.WalkSpeed = Core.baseSpeed(plr)   -- ScaleTo ikut mengalikan WalkSpeed: setel ulang dari CombatCore
	end
	if spot then
		task.spawn(leave, m, {dir = fwd, rot0 = a.rot0, fwd0 = a.fwd0, foot = a.foot}, spd)
	elseif m and m.Parent then
		puff(m.RootPart.Position, "Vanish")
		m:Destroy()
	end
end

-- kloning kuda pilihan pemain (belum di Workspace): model, posisi pelana relatif RootPart, tinggi pelana dari tanah
local function build(plr)
	local id = Armor.horse(plr)
	local m = HORSES[id]:Clone()
	m:ScaleTo(m:GetScale() * HORSE_K)
	m.Name = "Steed_" .. plr.Name
	m:SetAttribute("Kuda", id)
	m:SetAttribute("PhysProfile", "Steed")               -- surai & ekor pakai fisika pegas (BeastHairPhysics)
	CS:AddTag(m, "HairPhysics")
	local rel = m:GetAttribute("SeatRel")
	-- pose diam: putaran RootPart, arah kepala, tinggi RootPart di atas telapak kuku (dipakai SteedPath.rootAt)
	local rp = m.RootPart
	local root, body, neck = rp:FindFirstChild("Root"), rp:FindFirstChild("Body", true), rp:FindFirstChild("Neck", true)
	local rest = {rot0 = rp.CFrame.Rotation, fwd0 = flat(neck.WorldPosition - body.WorldPosition), foot = rp.Position.Y - root.WorldPosition.Y}
	return m, CFrame.new(rel.Position * HORSE_K) * rel.Rotation, m:GetAttribute("Drop") * HORSE_K, rest
end

local function dress(plr, m)              -- armor sesuai pilihan terakhir (kuda harus sudah di Workspace)
	local set = Armor.equipped(plr)
	if set and Armor.owns(plr, set) then Armor.apply(m, set) end
end

local function weldRider(hrp, rp)
	local w = Instance.new("WeldConstraint")
	w.Name = "RiderWeld"
	w.Part0, w.Part1 = hrp, rp
	w.Parent = rp
end

-- tukar kuda yang sedang dinaiki kalau pemain memilih kuda lain di menu
local function swap(plr)
	local a = active[plr]
	local hrp = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
	if not (a and hrp and a.model.Parent) or a.model:GetAttribute("Kuda") == Armor.horse(plr) then return end
	local m, rel, _, rest = build(plr)
	local rp = m.RootPart
	a.rot0, a.fwd0, a.foot = rest.rot0, rest.fwd0, rest.foot
	m:SetAttribute("Rider", plr.UserId)
	a.model:Destroy()
	a.model = m
	m.Parent = workspace
	-- posisi dipasang SESUDAH masuk Workspace: di luar Workspace las belum aktif, jadi bagian lain tidak ikut pindah
	rp.CFrame = hrp.CFrame * CFrame.new(0, -SIT * RIDER_K, 0) * rel:Inverse()
	weldRider(hrp, rp)
	dress(plr, m)
	puff(rp.Position, "Appear")
end

local function mount(plr)
	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not (hum and hrp) or hum.Health <= 0 or plr:GetAttribute("Meditating") then return end
	if plr:GetAttribute("DemonForm") or plr:GetAttribute("DemonCharging") then return end
	if plr:GetAttribute("Race") ~= "Mortal" then return end   -- kuda khusus ras Mortal
	calling[plr] = true
	hum.Sit = false
	local C = CFG.Call
	-- 1) bersiul: berhenti, tangan ke mulut, kilau emas
	plr:SetAttribute("SteedCalling", true)
	hum.WalkSpeed = 0
	local hand = char:FindFirstChild("RightHand") or hrp
	local at = Instance.new("Attachment")
	at.Parent = hand
	local glint = Instance.new("ParticleEmitter")
	glint.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	glint.Color = ColorSequence.new(Color3.fromRGB(255, 235, 170), Color3.fromRGB(255, 190, 90))
	glint.LightEmission, glint.Rate = 1, 60
	glint.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0)})
	glint.Lifetime, glint.Speed, glint.SpreadAngle = NumberRange.new(0.4, 0.8), NumberRange.new(2, 5), Vector2.new(180, 180)
	glint.Parent = at
	local gl = Instance.new("PointLight")
	gl.Color, gl.Range, gl.Brightness = Color3.fromRGB(255, 220, 150), 14, 2
	gl.Parent = at
	Debris:AddItem(at, C.Whistle + 0.6)
	task.delay(C.Whistle, function() glint.Enabled = false end)
	sound(hrp, "Whistle", CFG.Sound.Events.Whistle.At)
	FX.charge(hrp, "Steed", C.Whistle + 0.9, hrp.Position - Vector3.new(0, hrp.Size.Y / 2 + hum.HipHeight, 0))
	task.wait(C.Whistle)
	local function abort(m)
		calling[plr] = nil
		plr:SetAttribute("SteedCalling", nil)
		act(plr, nil, nil, nil, nil)
		if m then m:Destroy() end
		if hum.Parent and hum.Health > 0 then hum.WalkSpeed = Core.baseSpeed(plr) end
	end
	if not (char.Parent and hum.Health > 0) then return abort() end
	-- 2) tempat berhenti: di samping kiri kuda ada pemain. Pilihan pertama melintang di depan pemain (kuda datang dari
	-- depan-kanan); kalau tempat atau jalannya terhalang: sejajar di kanan, di kiri, lalu di belakang pemain.
	local m, rel, drop, rest = build(plr)
	local rp = m.RootPart
	local ignore = {m}
	for _, p in Players:GetPlayers() do if p.Character then table.insert(ignore, p.Character) end end
	local hip = hum.HipHeight
	local stand = hrp.Size.Y / 2 + hip
	local here = Vector3.new(hrp.Position.X, 0, hrp.Position.Z)
	local y0 = groundY(hrp.Position - Vector3.new(0, 20, 0), ignore, hrp.Position.Y - stand)
	local look = flat(hrp.CFrame.LookVector)
	local right = look:Cross(Vector3.yAxis).Unit
	local function seatAt(dir) return Path.rootAt(rest.rot0, rest.fwd0, rest.foot, Vector3.zero, dir) * rel end
	local cv, dir, yEnd
	for _, scale in {1, 0.6} do
		for _, d in {-right, look, -look, right} do
			local toHorse = d:Cross(Vector3.yAxis).Unit                         -- arah dari pemain ke kuda (sisi kiri kuda = pemain)
			local s0 = seatAt(d).Position
			local stop = here + toHorse * C.Stand - Vector3.new(s0.X, 0, s0.Z)   -- pelana tepat di depan pemain
			local from = stop - d * C.Side * scale + toHorse * C.Forward * scale
			local c = Path.curve(from, from + (d * 0.35 - toHorse * 0.65).Unit * 13 * scale, stop - d * 16 * scale, stop)
			local rev = Path.curve(stop, c.p[3], c.p[2], from)                -- diperiksa dari pemain ke luar
			local far = pathGround(rev, y0, ignore)
			if far and not workspace:Raycast(Vector3.new(stop.X, y0 + 4, stop.Z), d * 7, wallRP) then
				cv, dir, yEnd = c, d, groundY(Vector3.new(stop.X, y0 - 18, stop.Z), ignore, y0)
				break
			end
		end
		if cv then break end
	end
	if not cv then      -- tempat sempit: kuda muncul dekat dan hanya melangkah maju
		dir, yEnd = -right, y0
		local s0 = seatAt(dir).Position
		local stop = here + look * C.Stand - Vector3.new(s0.X, 0, s0.Z)
		local from = stop - dir * 9
		cv = Path.curve(from, from + dir * 3, stop - dir * 3, stop)
	end
	local run = math.min(C.Run, math.sqrt(2 * C.Brake * cv.L * 0.8))
	local travel = Path.time(cv.L, run, 0, C.Brake)
	local first, d0 = Path.at(cv, 0)
	local yStart = groundY(Vector3.new(first.X, y0, first.Z), ignore, y0)
	rp.Anchored = true
	m:SetAttribute("Summoner", plr.UserId)
	m:SetAttribute("AnimSpeed", 0)
	m.Parent = workspace
	rp.CFrame = Path.rootAt(rest.rot0, rest.fwd0, rest.foot, Vector3.new(first.X, yStart, first.Z), d0)
	local t0 = now()
	Path.write(m, cv, run, 0, C.Brake, t0)
	dress(plr, m)
	puff(rp.Position, "Appear")
	sound(rp, "Answer", CFG.Sound.Events.Answer.At, m:GetAttribute("Kuda"))
	FX.impact(rp.Position, "Steed", 16, Vector3.new(first.X, yStart, first.Z))
	local trail = Instance.new("ParticleEmitter")
	trail.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	trail.Color = ColorSequence.new(Color3.fromRGB(255, 230, 160))
	trail.LightEmission, trail.Rate = 1, 40
	trail.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 0)})
	trail.Lifetime, trail.Speed, trail.SpreadAngle = NumberRange.new(0.5, 1), NumberRange.new(1, 3), Vector2.new(60, 60)
	trail.Parent = rp
	task.delay(travel * 0.6, function() trail.Enabled = false end)
	-- 3) naik: waktunya sudah pasti, jadi dikirim di awal; semua client memulainya di detik yang sama
	local stop = cv.p[4]
	local final = Path.rootAt(rest.rot0, rest.fwd0, rest.foot, Vector3.new(stop.X, yEnd, stop.Z), dir)
	local seat = (final * rel).Position + Vector3.new(0, SIT * RIDER_K, 0)
	local dur = CFG.Mount.Time
	local tUp = t0 + travel - C.Overlap
	act(plr, "Mount", tUp, dur, -1)
	remote:FireClient(plr, "Mount", Path.seatFrame(Vector3.new(seat.X, yEnd, seat.Z), dir), y0 - yEnd + stand, seat.Y - yEnd, tUp, dur, -1)
	local landed, rustle = false, false      -- rustle: gesekan kain & gesper sudah dibunyikan
	while now() < tUp + dur do
		RunService.Heartbeat:Wait()
		if not (char.Parent and hum.Health > 0 and m.Parent) then return abort(m) end
		if not landed and now() >= t0 + travel then
			landed = true
			rp.CFrame = final                             -- posisi akhir yang sama dengan hitungan client
		end
		if not rustle and now() >= tUp + dur * CFG.Sound.Events.Rustle.At then
			rustle = true
			sound(hrp, "Rustle")
		end
	end
	calling[plr] = nil
	plr:SetAttribute("SteedCalling", nil)
	-- 4) duduk di pelana: las, lepas anchor
	local scale0 = char:GetScale()
	if RIDER_K ~= 1 then pcall(function() char:ScaleTo(scale0 * RIDER_K) end) end
	hum.HipHeight = drop + SIT * RIDER_K - hrp.Size.Y / 2
	rp.CFrame = final
	hrp.CFrame = final * rel * CFrame.new(0, SIT * RIDER_K, 0)
	rp.Anchored = false
	weldRider(hrp, rp)
	sound(rp, "Seat")
	hrp.AssemblyLinearVelocity = Vector3.zero
	m:SetAttribute("Rider", plr.UserId)          -- Rider dulu, baru Summoner dihapus (client tidak kehilangan rig animasi)
	m:SetAttribute("AnimSpeed", nil)
	m:SetAttribute("Summoner", nil)
	Path.clear(m)
	plr:SetAttribute("Mounted", true)
	hum.WalkSpeed = Core.baseSpeed(plr)
	active[plr] = {model = m, hip = hip, scale = scale0, rot0 = rest.rot0, fwd0 = rest.fwd0, foot = rest.foot}
	swap(plr)                                 -- pemain sempat memilih kuda lain selama kuda ini berlari datang
end

remote.OnServerEvent:Connect(function(plr, still)      -- still = true: kuda sudah direm sampai berhenti (hanya memilih gaya turun)
	if calling[plr] then return end
	if last[plr] and os.clock() - last[plr] < COOLDOWN then return end
	last[plr] = os.clock()
	if active[plr] then dismount(plr, true, still == true) else mount(plr) end
end)

local function added(plr)
	plr:GetAttributeChangedSignal("SteedHorse"):Connect(function() swap(plr) end)
	plr.CharacterRemoving:Connect(function()
		local a = active[plr]
		active[plr], calling[plr] = nil, nil
		plr:SetAttribute("Mounted", nil)
		plr:SetAttribute("SteedCalling", nil)
		act(plr, nil, nil, nil, nil)
		if a and a.model then a.model:Destroy() end
	end)
end
Players.PlayerAdded:Connect(added)
for _, p in Players:GetPlayers() do added(p) end
Players.PlayerRemoving:Connect(function(plr)
	local a = active[plr]
	if a and a.model then a.model:Destroy() end
	active[plr], last[plr], calling[plr] = nil, nil, nil
end)
-- turun otomatis saat meditasi
while true do
	for plr in active do
		if plr:GetAttribute("Meditating") then dismount(plr) end
	end
	task.wait(0.5)
end
