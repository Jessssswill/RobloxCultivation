-- FeishengTribulation: tribulasi kesembilan (Feisheng, Bab 18) di Pilar Kesembilan, lalu naik ke Shangjie (Istana Langit).
-- Memakai CombatCore (data pemain, Core.lightning, damage, banner). Tidak mengubah CombatCore.
-- Syarat asli: Inner Heaven Peak (Stage 9) dengan qi penuh, belum pernah Feisheng.
-- TribulationArena.DevBypass = true -> siapa pun boleh mencoba, data ranah tidak diubah (untuk tes).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")
local Core = require(game:GetService("ServerScriptService"):WaitForChild("CombatCore"))
local Remotes = RS:WaitForChild("QiRemotes")
local FR = RS:WaitForChild("FeishengRemote")
local root = workspace:WaitForChild("PilarKesembilan")
local arena = root:WaitForChild("TribulationArena")
local seat = root:WaitForChild("FeishengSeat")

local WHITE = Color3.fromRGB(215, 230, 255)
local GOLD = Color3.fromRGB(255, 214, 120)
local RED = Color3.fromRGB(255, 120, 120)
local CENTER = arena:GetAttribute("Center")
local RADIUS = arena:GetAttribute("Radius")
local FINAL_STAGE = 9

local busy = nil
local function eligible(plr)
	local d = Core.Data[plr]
	if not d then return false, "Your cultivation data has not loaded yet." end
	if d.Ascended then return false, "You have already ascended. The heavens do not call twice." end
	if d.Stage < FINAL_STAGE or d.Qi < Core.qiNeed(FINAL_STAGE) then
		return false, "Your qi has not reached Inner Heaven Peak. This pillar answers only those at the very end of the Lower World."
	end
	return true
end

local function fire(plr, ...) FR:FireClient(plr, ...) end
-- dinding cahaya di batas arena (PilarKesembilan.ArenaBoundary): tampil hanya saat tribulasi berjalan
local function setWalls(t)
	local b = root:FindFirstChild("ArenaBoundary")
	if not b then return end
	for _, w in b:GetChildren() do
		if w.Name == "Wall" then w.Transparency = t end
	end
end
local function fireAll(...) FR:FireAllClients(...) end

-- ===== suara (aset resmi Roblox + bawaan Studio; tidak perlu unggah) =====
local SFX = {
	crack = "rbxassetid://12222019",          -- HalloweenLightning (Roblox)
	thunder = "rbxassetid://12222030",        -- HalloweenThunder (Roblox)
	roar = "rbxassetid://9120031442",         -- Thunder With Lion Roar (Roblox / Pro Sound Effects)
	impact = "rbxasset://sounds/impact_explosion_03.mp3",
	rush = "rbxasset://sounds/action_falling.ogg",
}
local soundHolder = Instance.new("Folder")
soundHolder.Name = "FeishengSounds"
soundHolder.Parent = workspace
local function sound3d(pos, id, vol, speed, maxDist, life)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency = true, false, false, false, 1
	p.Size, p.CFrame = Vector3.new(1, 1, 1), CFrame.new(pos)
	local s = Instance.new("Sound")
	s.SoundId, s.Volume, s.PlaybackSpeed = id, vol, speed or 1
	s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 25, maxDist or 600
	s.Parent = p
	p.Parent = soundHolder
	s:Play()
	task.delay(life or 6, function() p:Destroy() end)
	return s
end
local function boomAt(pos, big)
	sound3d(pos, SFX.crack, big and 2.2 or 1.4, math.random(85, 118) / 100, big and 1200 or 650)
	sound3d(pos, SFX.impact, big and 2 or 1.1, math.random(70, 95) / 100, 400, 3)
	if math.random() < 0.35 then sound3d(pos + Vector3.new(0, 120, 0), SFX.thunder, 0.9, math.random(80, 105) / 100, 1500) end
end

-- ===== efek benturan petir: retakan, hangus, pecahan & debu digambar lokal oleh FeishengClient di tiap pemain =====
local function impactFx(pos, r, big) FR:FireAllClients("impact", pos, r, big) end
local function spearFx(g, dir, L, width) FR:FireAllClients("spearfx", g, dir, L, width) end

local function runFeisheng(plr, real)
	local char = plr.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not (hum and hrp) then return end
	local d = Core.Data[plr]
	local dmg = 30
	local extra = 0
	if d and d.Race == "Celestial" then extra, dmg = 3, math.floor(dmg * (Core.race(plr).trib or 1.2) + 0.5) end

	local failed, outT
	local GRACE = 3                                                       -- detik boleh di luar batas sebelum gagal
	local function check()
		if failed then return true end
		local r = char:FindFirstChild("HumanoidRootPart")
		if hum.Health <= 0 or not char.Parent then failed = "Your body was shattered by heavenly lightning..." return true end
		if not r then failed = "You fled the tribulation..." return true end
		local dist = (Vector3.new(r.Position.X, CENTER.Y, r.Position.Z) - CENTER).Magnitude
		if dist > RADIUS + 70 then failed = "You fled the tribulation..." return true end
		if dist > RADIUS then
			if not outT then outT = os.clock() fire(plr, "outside", GRACE) end
			if os.clock() - outT > GRACE then failed = "You stayed outside the arena too long..." return true end
		elseif outT then
			outT = nil
			fire(plr, "inside")
		end
		return false
	end
	local function clampArena(p)
		local off = Vector3.new(p.X - CENTER.X, 0, p.Z - CENTER.Z)
		if off.Magnitude > RADIUS * 0.95 then off = off.Unit * RADIUS * 0.95 end
		return Vector3.new(CENTER.X + off.X, p.Y, CENTER.Z + off.Z)
	end
	-- sambaran bulat: lingkaran merah lalu petir (Core.lightning) + suara
	local function strike(pos, r, warnT)
		pos = clampArena(pos)
		task.spawn(Core.lightning, pos, r, dmg, warnT, WHITE)
		task.delay(warnT, function() boomAt(pos, r > 6.5) impactFx(pos, r, r > 6.5) end)
	end
	-- membidik ke arah lari: posisi pemain + kecepatan * waktu peringatan
	local function lead(warnT, spread)
		local v = hrp.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
		local s = spread or 0
		return hrp.Position + v * warnT * math.random(70, 105) / 100 + Vector3.new(math.random(-s, s), 0, math.random(-s, s))
	end
	local function inArena(f)
		local a, r = math.random() * math.pi * 2, math.sqrt(math.random()) * RADIUS * (f or 0.85)
		return CENTER + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
	end
	local function waitChecked(t)
		local e = 0
		while e < t do
			e += task.wait(0.05)
			if check() then return false end
		end
		return true
	end
	-- tombak cahaya: garis panjang dari langit, menyapu lurus melewati pemain
	local rpT = RaycastParams.new()
	rpT.FilterType = Enum.RaycastFilterType.Include
	rpT.FilterDescendantsInstances = {workspace.Terrain}
	local function groundY(p)
		local h = workspace:Raycast(p + Vector3.new(0, 60, 0), Vector3.new(0, -200, 0), rpT)
		return h and h.Position.Y or CENTER.Y
	end
	local function spear(through, angle, warnT, width)
		width = width or 5
		local dir = Vector3.new(math.cos(angle), 0, math.sin(angle))
		local g = Vector3.new(through.X, groundY(through), through.Z)
		local L = RADIUS * 2.1
		local cf = CFrame.lookAt(g + Vector3.new(0, 0.25, 0), g + Vector3.new(0, 0.25, 0) + dir)
		local tele = Core.part(Vector3.new(width, 0.3, L), cf, Color3.fromRGB(255, 60, 60), {Transparency = 0.6})
		local core = Core.part(Vector3.new(0.4, 0.35, L), cf, Color3.fromRGB(255, 60, 60), {Transparency = 0.25})
		TS:Create(core, TweenInfo.new(warnT, Enum.EasingStyle.Linear), {Size = Vector3.new(width, 0.35, L)}):Play()
		task.delay(warnT, function()
			tele:Destroy()
			core:Destroy()
			local beam = Core.part(Vector3.new(width * 0.55, width * 0.55, L), cf + Vector3.new(0, 2.5, 0), Color3.new(1, 1, 1), {})
			local glow = Core.part(Vector3.new(width * 1.4, width * 1.4, L), cf + Vector3.new(0, 2.5, 0), WHITE, {Transparency = 0.55})
			Core.fade(beam, 0.35, nil, 0.08)
			Core.fade(glow, 0.45, nil, 0.05)
			for k = -2, 2 do Core.sparks(g + dir * (k * L / 5) + Vector3.new(0, 1, 0), WHITE, 10, 30) end
			sound3d(g, SFX.crack, 2.4, 0.72, 1200)
			sound3d(g, SFX.impact, 1.6, 0.6, 500, 3)
			spearFx(g, dir, L, width)
			for _, p in Players:GetPlayers() do
				local c = p.Character
				local r = c and c:FindFirstChild("HumanoidRootPart")
				if r then
					local off = Vector3.new(r.Position.X - g.X, 0, r.Position.Z - g.Z)
					local along = off:Dot(dir)
					local perp = (off - dir * along).Magnitude
					if math.abs(along) <= L / 2 and perp <= width / 2 + 1.5 and math.abs(r.Position.Y - g.Y) < 14 then
						Core.damagePlayer(c, math.floor(dmg * 1.25), nil, true)
					end
				end
			end
		end)
	end
	-- pola serangan
	local function rain(n, gap, warnT)
		for i = 1, n do
			if check() then return end
			local k = i % 3
			strike(k == 1 and lead(warnT, 2) or k == 2 and lead(warnT * 0.5, 6) or inArena(), 5.5, warnT)
			if i % 4 == 0 then strike(lead(warnT, 9), 5.5, warnT) end          -- sambaran ganda
			if not waitChecked(gap) then return end
		end
	end
	local function ringGap(warnT, rad)
		local c = hrp.Position
		local n, gap = 14, math.random(0, 13)
		for k = 0, n - 1 do
			if k ~= gap then
				local a = k / n * math.pi * 2
				strike(c + Vector3.new(math.cos(a) * rad, 0, math.sin(a) * rad), 4.8, warnT)
			end
		end
		strike(c, 6, warnT + 0.25)                                            -- tengah menyusul: harus keluar lewat celah
		waitChecked(warnT + 0.9)
	end
	local function sweep(warnT, step)
		local a = math.random() * math.pi * 2
		local dir = Vector3.new(math.cos(a), 0, math.sin(a))
		local side = Vector3.new(-dir.Z, 0, dir.X)
		local through = lead(0.6)
		for k = -6, 6 do
			if check() then return end
			strike(through + side * (k * 11) + dir * math.random(-2, 2), 6, warnT)
			task.wait(step or 0.1)
		end
		waitChecked(warnT * 0.6)
	end
	local function spears(n, warnT, gap)
		for i = 1, n do
			if check() then return end
			spear(lead(warnT, 3), math.random() * math.pi, warnT)
			if i % 3 == 0 then spear(lead(warnT, 3), math.random() * math.pi, warnT) end      -- dua tombak bersilang
			if not waitChecked(gap) then return end
		end
	end
	local function cross(warnT)
		local p, a = lead(warnT, 1), math.random() * math.pi
		spear(p, a, warnT, 6)
		spear(p, a + math.pi / 2, warnT, 6)
		waitChecked(warnT + 0.3)
	end

	busy = plr
	arena:SetAttribute("Busy", plr.Name)
	setWalls(0.25)
	fire(plr, "begin")
	Remotes.Fx:FireClient(plr, "Storm", true)
	Remotes.Fx:FireClient(plr, "Banner", "The heavens answer... Feisheng Tribulation", WHITE)
	sound3d(CENTER + Vector3.new(0, 200, 0), SFX.thunder, 2.2, 0.7, 2500, 8)
	if waitChecked(3) then
		-- tiga sambaran pembuka, secepat tiga ketukan palu, membidik ke arah lari
		for i = 1, 3 do
			if check() then break end
			strike(lead(0.6), 6, 0.6)
			task.wait(0.33)
		end
		waitChecked(1.6)
	end
	local WAVES = {
		{"Lightning Rain", function() rain(18 + extra, 0.32, 0.75) end},
		{"Lightning Ring", function() for i = 1, 4 do ringGap(0.85, 12 + i) rain(3 + extra, 0.3, 0.7) end end},
		{"Spears of Light", function() spears(5, 1.0, 0.75) rain(6 + extra, 0.3, 0.7) spears(5 + extra, 0.9, 0.6) end},
		{"Wrath of Heaven", function()
			sweep(0.75, 0.09) cross(0.85) rain(8 + extra, 0.26, 0.65) ringGap(0.75, 13) spears(4, 0.8, 0.5) sweep(0.7, 0.08) cross(0.75)
			rain(10 + extra, 0.24, 0.62)
		end},
	}
	for w, spec in WAVES do
		if check() then break end
		fire(plr, "wave", w, #WAVES, spec[1])
		Remotes.Fx:FireClient(plr, "Banner", ("Wave %d / %d - %s"):format(w, #WAVES, spec[1]), WHITE)
		sound3d(CENTER + Vector3.new(0, 180, 0), SFX.thunder, 1.8, 0.8, 2500, 8)
		if not waitChecked(1.1) then break end
		spec[2]()
		if not waitChecked(1.4) then break end
	end
	-- jeda: langit menahan napas, serpihan memperlihatkan Bai Wuji... lalu satu sambaran senyap
	if not check() then
		fire(plr, "silence")
		waitChecked(4.5)
		if not check() then
			strike(lead(0.5), 8, 0.5)
			waitChecked(1.2)
		end
	end
	-- tirai cahaya: lingkaran emas di kaki pilar menyusut, jalan ke sana dihujani petir
	if not check() then
		local sp = seat.Position
		local y0 = sp.Y - seat.Size.Y / 2 + 0.3
		local R0, R1, T = 14, 7, 6
		local disc = Core.part(Vector3.new(0.4, R0 * 2, R0 * 2), CFrame.new(sp.X, y0, sp.Z) * CFrame.Angles(0, 0, math.rad(90)), GOLD,
			{Shape = Enum.PartType.Cylinder, Transparency = 0.35})
		local beam = Core.part(Vector3.new(160, 1.5, 1.5), CFrame.new(sp.X, sp.Y + 80, sp.Z) * CFrame.Angles(0, 0, math.rad(90)), GOLD,
			{Shape = Enum.PartType.Cylinder, Transparency = 0.8})
		TS:Create(disc, TweenInfo.new(T, Enum.EasingStyle.Linear), {Size = Vector3.new(0.4, R1 * 2, R1 * 2)}):Play()
		fire(plr, "curtain_warn", T)
		Remotes.Fx:FireClient(plr, "Banner", "The clouds collapse! Get inside the golden circle at the pillar's foot!", GOLD)
		sound3d(CENTER + Vector3.new(0, 150, 0), SFX.roar, 2.5, 0.85, 3000, 8)
		local t0 = os.clock()
		while os.clock() - t0 < T and not check() do
			local mid = hrp.Position:Lerp(sp, 0.5)
			strike(mid + Vector3.new(math.random(-10, 10), 0, math.random(-10, 10)), 5, 0.7)
			if not waitChecked(0.45) then break end
		end
		fire(plr, "curtain")
		Core.ring(CENTER + Vector3.new(0, 0.5, 0), RADIUS, WHITE, 1.2, 2)
		sound3d(sp + Vector3.new(0, 40, 0), SFX.roar, 3, 0.6, 3000, 8)
		sound3d(sp, SFX.impact, 3, 0.45, 800, 4)
		boomAt(sp, true)
		impactFx(sp, 12, true)
		if not check() then
			local r = char:FindFirstChild("HumanoidRootPart")
			local inside = r and (Vector3.new(r.Position.X, sp.Y, r.Position.Z) - Vector3.new(sp.X, sp.Y, sp.Z)).Magnitude <= R1 + 1.5
			Core.damagePlayer(char, math.floor(hum.MaxHealth * (inside and 0.2 or 0.85)), nil, true)
			task.wait(0.3)
			check()
		end
		disc:Destroy()
		beam:Destroy()
	end
	Remotes.Fx:FireClient(plr, "Storm", false)

	if failed then
		if real and d then
			d.Qi = math.floor(d.Qi * 0.7)
			Core.sync(plr)
		end
		fire(plr, "fail", failed .. (real and " 30% of your qi was lost." or " (test mode: data unchanged)"))
		Remotes.Fx:FireClient(plr, "Banner", failed, RED)
		sound3d(CENTER + Vector3.new(0, 150, 0), SFX.thunder, 2, 0.6, 2500, 8)
		task.wait(2)
		local back = workspace:FindFirstChild("NinthPillarPortals")
		local pos = back and back:GetAttribute("PillarArrive")
		if pos and char.Parent and hum.Health > 0 then char:PivotTo(CFrame.new(pos)) end
	else
		-- Feisheng: langit terbelah, cahaya turun, tubuh ditarik naik ke Shangjie
		Remotes.Fx:FireClient(plr, "Banner", "FEISHENG", GOLD)
		fire(plr, "ascend")
		local p0 = hrp.Position
		local col = Core.part(Vector3.new(900, 18, 18), CFrame.new(p0 + Vector3.new(0, 450, 0)) * CFrame.Angles(0, 0, math.rad(90)), GOLD,
			{Shape = Enum.PartType.Cylinder, Transparency = 0.55})
		hum.Health = hum.MaxHealth
		local rush = sound3d(p0, SFX.rush, 2.5, 0.55, 800, 8)
		task.spawn(function() for k = 1, 50 do rush.PlaybackSpeed = 0.55 + k * 0.012 task.wait(0.1) end end)
		sound3d(p0 + Vector3.new(0, 60, 0), SFX.roar, 1.6, 1.2, 2000, 8)
		hrp.Anchored = true
		local tw = TS:Create(hrp, TweenInfo.new(5, Enum.EasingStyle.Sine, Enum.EasingDirection.In), {CFrame = hrp.CFrame + Vector3.new(0, 160, 0)})
		tw:Play()
		task.wait(5)
		if real and d then
			d.Ascended = true
			plr:SetAttribute("Ascended", true)
			pcall(Core.save, plr)
		end
		local heaven = workspace:FindFirstChild("HeavenPortals")
		local dest = heaven and heaven:GetAttribute("HeavenArrive")
		if dest then
			pcall(function() plr:RequestStreamAroundAsync(dest) end)
			hrp.Anchored = false
			char:PivotTo(CFrame.new(dest))
			hrp.AssemblyLinearVelocity = Vector3.zero
		else
			hrp.Anchored = false
		end
		pcall(function() hrp:SetNetworkOwner(plr) end)          -- setelah di-anchor server: kendali fisik kembali ke pemain
		col:Destroy()
		fire(plr, "arrived", real)
		Remotes.Fx:FireClient(plr, "Banner", real and "Welcome to the Upper World" or "Upper World (test mode: realm unchanged)", GOLD)
	end
	fire(plr, "finish")
	setWalls(1)
	busy = nil
	arena:SetAttribute("Busy", nil)
end

local prompt = seat:WaitForChild("ProximityPrompt")
prompt.Triggered:Connect(function(plr)
	if busy then
		Remotes.Dialog:FireClient(plr, "The Ninth Pillar", busy == plr and "Your tribulation is already underway." or
			("The heavens are raging at %s. Watch from outside the glass ring."):format(busy.Name))
		return
	end
	local ok, why = eligible(plr)
	local real = ok
	if not ok then
		if arena:GetAttribute("DevBypass") then
			Remotes.Fx:FireClient(plr, "Banner", "Test mode: realm requirement skipped", Color3.fromRGB(180, 200, 255))
		else
			Remotes.Dialog:FireClient(plr, "The Ninth Pillar", why)
			return
		end
	end
	if Core.InTrial and Core.InTrial[plr] then return end
	if Core.InTrial then Core.InTrial[plr] = true end
	local okRun, err = pcall(runFeisheng, plr, real)
	if Core.InTrial then Core.InTrial[plr] = nil end
	if not okRun then
		warn("[Feisheng] error:", err)
		busy = nil
		arena:SetAttribute("Busy", nil)
		setWalls(1)
		fire(plr, "finish")
		Remotes.Fx:FireClient(plr, "Storm", false)
	end
end)
Players.PlayerRemoving:Connect(function(plr) if busy == plr then busy = nil arena:SetAttribute("Busy", nil) end end)
