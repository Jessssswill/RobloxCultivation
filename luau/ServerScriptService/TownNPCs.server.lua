-- TownNPCs: penghuni Azure Cloud Sect, Netherworld, Heavenly Palace, dan Duanyun Valley.
-- Titik-titiknya di workspace.TownNPCs.Spots (dibuat map_fix/TownNPCSpots.lua), rute jalan di workspace.TownNPCs.Routes.
-- Atribut titik: Role (Idle / Guard / Sit / Walk), Look (jenis penampilan), Lines (dialog, dipisah "|"), Route (untuk Walk).
-- Semua bisa diajak bicara lewat QiRemotes.Dialog, sama seperti warga Desa Shiqiao (ShiqiaoVillagers).
local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")
local RS = game:GetService("ReplicatedStorage")
local Dialog = RS:WaitForChild("QiRemotes"):WaitForChild("Dialog")
local root = workspace:WaitForChild("TownNPCs")
local spots = root:WaitForChild("Spots")
local routes = root:WaitForChild("Routes")
local folder = root:FindFirstChild("NPCs") or Instance.new("Folder")
folder.Name = "NPCs"
folder.Parent = root

local GROUP = "TownNPC"
pcall(function() PhysicsService:RegisterCollisionGroup(GROUP) end)
PhysicsService:CollisionGroupSetCollidable(GROUP, GROUP, false)

local ANIM = {idle = "rbxassetid://507766388", walk = "rbxassetid://507777826", sit = "rbxassetid://2506281703"}

-- pakaian katalog yang sama dengan warga Shiqiao (layered clothing, NPC tidak perlu beli)
local A = Enum.AccessoryType
local TUNIC, MUD, FARMER = 91359280176800, 107155319275780, 111756851804219
local WHITE_ROBE, SCHOLAR_ROBE = 79303524577143, 12388431541
local RUQUN_RED, RUQUN_GREEN, RUQUN_PURPLE = 18769796770, 18644142060, 18769803736
local SLEEVE_BLUE, SLEEVE_IVORY = 121743765274589, 138557894176101
local HAIR_M, HAIR_QIN = 12168270604, 94197433224962
local BUN, TWIN_BUN = 123842549837356, 71532166378320
local HAT_BAMBOO, HAT_RICE = 12283471793, 91662445445572
local SKIN = {Color3.fromRGB(234, 192, 160), Color3.fromRGB(214, 168, 132), Color3.fromRGB(196, 150, 112), Color3.fromRGB(226, 182, 148)}
local PANTS = {Color3.fromRGB(58, 48, 40), Color3.fromRGB(44, 46, 52), Color3.fromRGB(70, 60, 46)}
local function pick(t) return t[math.random(#t)] end
local LOOKS = {
	commoner_m = function() return {f = false, clothes = {{pick({TUNIC, MUD, FARMER}), A.Jacket}}, hair = pick({HAIR_M, HAIR_QIN}), hat = math.random() < 0.4 and pick({HAT_BAMBOO, HAT_RICE}) or nil} end,
	commoner_f = function() return {f = true, clothes = {{pick({RUQUN_RED, RUQUN_GREEN, RUQUN_PURPLE}), A.DressSkirt}, {pick({SLEEVE_BLUE, SLEEVE_IVORY}), A.Jacket}}, hair = pick({BUN, TWIN_BUN})} end,
	disciple_m = function() return {f = false, clothes = {{WHITE_ROBE, A.Shirt}}, hair = HAIR_QIN} end,
	disciple_f = function() return {f = true, clothes = {{WHITE_ROBE, A.Shirt}}, hair = pick({BUN, TWIN_BUN})} end,
	elder = function() return {f = false, clothes = {{SCHOLAR_ROBE, A.DressSkirt}}, hair = HAIR_QIN, height = 0.97} end,
	scholar = function() return {f = false, clothes = {{SCHOLAR_ROBE, A.DressSkirt}}, hair = HAIR_M} end,
	guard = function() return {f = false, clothes = {{WHITE_ROBE, A.Shirt}}, hair = HAIR_QIN, height = 1.06, prop = "spear"} end,
	demon = function()
		local f = math.random() < 0.4
		return {f = f, clothes = f and {{RUQUN_PURPLE, A.DressSkirt}, {SLEEVE_IVORY, A.Jacket}} or {{MUD, A.Jacket}}, hair = f and TWIN_BUN or HAIR_QIN,
			skin = pick({Color3.fromRGB(96, 82, 102), Color3.fromRGB(120, 72, 70), Color3.fromRGB(84, 84, 92)}), horns = 0.6, aura = "demon"}
	end,
	demon_guard = function() return {f = false, clothes = {{MUD, A.Jacket}}, hair = HAIR_QIN, skin = Color3.fromRGB(112, 46, 42), height = 1.22, width = 1.15, horns = 1, aura = "demon", prop = "halberd"} end,
	ghost = function() return {f = math.random() < 0.5, clothes = {{pick({TUNIC, FARMER}), A.Jacket}}, hair = HAIR_M, ghost = true} end,
	celestial_m = function() return {f = false, clothes = {{WHITE_ROBE, A.Shirt}}, hair = HAIR_QIN, aura = "celestial"} end,
	celestial_f = function() return {f = true, clothes = {{WHITE_ROBE, A.Shirt}}, hair = TWIN_BUN, aura = "celestial"} end,
	celestial_guard = function() return {f = false, clothes = {{WHITE_ROBE, A.Shirt}}, hair = HAIR_QIN, height = 1.12, aura = "celestial", halo = true, prop = "goldspear"} end,
}

local function makeDesc(look)
	local d = Instance.new("HumanoidDescription")
	local skin = look.skin or pick(SKIN)
	d.HeadColor, d.LeftArmColor, d.RightArmColor = skin, skin, skin
	d.TorsoColor = look.f and Color3.fromRGB(226, 216, 192) or skin
	local pants = pick(PANTS)
	d.LeftLegColor, d.RightLegColor = pants, pants
	local acc = {}
	for i, c in look.clothes do table.insert(acc, {AssetId = c[1], AccessoryType = c[2], IsLayered = true, Order = i}) end
	d:SetAccessories(acc, true)
	if look.hair then d.HairAccessory = tostring(look.hair) end
	if look.hat then d.HatAccessory = tostring(look.hat) end
	d.HeightScale = (look.height or 1) * (look.f and 0.96 or 1 + math.random() * 0.05)
	d.WidthScale = (look.width or 1) * (look.f and 0.9 or 1)
	return d
end

local function weldTo(part, base, cf)
	part.CFrame = base.CFrame * cf
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1 = base, part
	w.Parent = part
	part.Parent = base.Parent
end
local function piece(size, color, mat, shape)
	local p = Instance.new(shape == "wedge" and "WedgePart" or "Part")
	p.Size, p.Color, p.Material = size, color, mat or Enum.Material.SmoothPlastic
	p.CanCollide, p.CanQuery, p.CanTouch, p.Massless, p.CastShadow = false, false, false, true, true
	if shape == "cyl" then p.Shape = Enum.PartType.Cylinder end
	p.CollisionGroup = GROUP
	return p
end
local function decorate(m, look)
	local head, hrp = m:FindFirstChild("Head"), m:FindFirstChild("HumanoidRootPart")
	if look.horns and head then
		local s = look.horns
		for _, side in {-1, 1} do
			local h = piece(Vector3.new(0.22 * s, 0.75 * s, 0.45 * s), Color3.fromRGB(28, 22, 24), Enum.Material.Basalt, "wedge")
			weldTo(h, head, CFrame.new(side * 0.32 * head.Size.X, head.Size.Y * 0.55, 0) * CFrame.Angles(0, math.rad(90), math.rad(side * 18)))
		end
	end
	if look.horns and head then                                            -- mata merah menyala + garis luar: terlihat di kegelapan Netherworld
		for _, side in {-1, 1} do
			local e = piece(Vector3.new(0.16, 0.1, 0.06), Color3.fromRGB(255, 40, 30), Enum.Material.Neon)
			weldTo(e, head, CFrame.new(side * 0.17 * head.Size.X, head.Size.Y * 0.08, -head.Size.Z * 0.5))
		end
		local hl = Instance.new("Highlight")
		hl.FillTransparency, hl.OutlineColor, hl.OutlineTransparency = 1, Color3.fromRGB(255, 70, 55), 0.35
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = m
	end
	if look.halo and head then
		local h = piece(Vector3.new(0.08, 2.4, 2.4), Color3.fromRGB(255, 220, 140), Enum.Material.Neon, "cyl")
		h.Transparency = 0.45
		weldTo(h, head, CFrame.new(0, 0.3, 0.7) * CFrame.Angles(0, math.rad(90), 0))
	end
	if look.prop and hrp then
		local gold = look.prop == "goldspear"
		local shaft = piece(Vector3.new(9, 0.22, 0.22), gold and Color3.fromRGB(230, 190, 110) or Color3.fromRGB(78, 52, 34), gold and Enum.Material.Metal or Enum.Material.Wood, "cyl")
		weldTo(shaft, hrp, CFrame.new(1.7, 1.2, -0.4) * CFrame.Angles(0, 0, math.rad(90)))
		local blade = piece(look.prop == "halberd" and Vector3.new(0.2, 1.8, 1.4) or Vector3.new(0.18, 1.3, 0.5),
			gold and Color3.fromRGB(255, 236, 170) or Color3.fromRGB(150, 150, 160), Enum.Material.Metal, "wedge")
		weldTo(blade, hrp, CFrame.new(1.7, 6.2, -0.4))
	end
	if look.aura == "demon" and hrp then
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Rate, e.Lifetime, e.Speed = "rbxasset://textures/particles/smoke_main.dds", 4, NumberRange.new(1.5, 2.5), NumberRange.new(0.5, 1.5)
		e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 1.5), NumberSequenceKeypoint.new(1, 3)})
		e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 1)})
		e.Color, e.Acceleration = ColorSequence.new(Color3.fromRGB(40, 10, 14)), Vector3.new(0, 1.5, 0)
		e.Parent = hrp
	elseif look.aura == "celestial" and hrp then
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.Rate, e.Lifetime, e.Speed = "rbxasset://textures/particles/sparkles_main.dds", 3, NumberRange.new(1.5, 2.5), NumberRange.new(0.5, 1.2)
		e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 0)})
		e.Color, e.LightEmission, e.SpreadAngle = ColorSequence.new(Color3.fromRGB(255, 226, 150)), 1, Vector2.new(180, 180)
		e.Parent = hrp
		local l = Instance.new("PointLight")
		l.Range, l.Brightness, l.Color = 8, 0.6, Color3.fromRGB(255, 230, 180)
		l.Parent = hrp
	end
	if look.ghost then
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") and p ~= hrp then p.Transparency = math.max(p.Transparency, 0.55) end
		end
		local hl = Instance.new("Highlight")
		hl.FillColor, hl.FillTransparency = Color3.fromRGB(140, 200, 255), 0.65
		hl.OutlineColor, hl.OutlineTransparency = Color3.fromRGB(170, 220, 255), 0.4
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = m
	end
end

local function makeNPC(name, look)
	local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(makeDesc(look), Enum.HumanoidRigType.R15) end)
	if not ok then warn("[TownNPCs] model gagal:", name, m) return nil end
	m.Name = name:gsub("%s+$", "")
	local hum = m:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.WalkSpeed = 6 + math.random() * 2
	hum.BreakJointsOnDeath = false
	for _, st in {Enum.HumanoidStateType.Dead, Enum.HumanoidStateType.Seated, Enum.HumanoidStateType.FallingDown, Enum.HumanoidStateType.Ragdoll} do
		hum:SetStateEnabled(st, false)
	end
	local animate = m:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	for _, p in m:GetDescendants() do if p:IsA("BasePart") then p.CollisionGroup = GROUP end end
	decorate(m, look)
	m:SetAttribute("TownNPC", true)
	return m
end

local function animate(m)
	local hum = m:FindFirstChildOfClass("Humanoid")
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local t = {}
	for k, id in ANIM do
		local a = Instance.new("Animation")
		a.AnimationId = id
		t[k] = animator:LoadAnimation(a)
		t[k].Looped = true
	end
	t.sit.Priority = Enum.AnimationPriority.Action
	t.idle:Play()
	hum.Running:Connect(function(speed)
		if speed > 0.5 then
			if not t.walk.IsPlaying then t.walk:Play(0.2) end
			t.walk:AdjustSpeed(speed / 8)
		elseif t.walk.IsPlaying then
			t.walk:Stop(0.25)
		end
	end)
	return t
end

local function say(m, text, dur)
	local head = m:FindFirstChild("Head")
	if not head then return end
	local old = head:FindFirstChild("Speech")
	if old then old:Destroy() end
	local bb = Instance.new("BillboardGui")
	bb.Name, bb.Size, bb.StudsOffset, bb.MaxDistance, bb.LightInfluence = "Speech", UDim2.fromOffset(240, 60), Vector3.new(0, 2.8, 0), 45, 0
	local lbl = Instance.new("TextLabel")
	lbl.Size, lbl.BackgroundColor3, lbl.BackgroundTransparency = UDim2.fromScale(1, 1), Color3.fromRGB(245, 236, 214), 0.08
	lbl.TextColor3, lbl.Font, lbl.TextScaled, lbl.TextWrapped, lbl.Text = Color3.fromRGB(46, 32, 22), Enum.Font.Merriweather, true, true, text
	Instance.new("UICorner", lbl).CornerRadius = UDim.new(0, 10)
	local pad = Instance.new("UIPadding", lbl)
	pad.PaddingLeft, pad.PaddingRight, pad.PaddingTop, pad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 8), UDim.new(0, 4), UDim.new(0, 4)
	Instance.new("UITextSizeConstraint", lbl).MaxTextSize = 18
	lbl.Parent = bb
	bb.Parent = head
	task.delay(dur or 4, function() if bb.Parent then bb:Destroy() end end)
end

local function face(m, pos)
	local r = m:FindFirstChild("HumanoidRootPart")
	if not r then return end
	local p = r.Position
	local tgt = Vector3.new(pos.X, p.Y, pos.Z)
	if (tgt - p).Magnitude > 0.1 then r.CFrame = CFrame.lookAt(p, tgt) end
end
local function playerNear(pos, dist)
	for _, plr in Players:GetPlayers() do
		local h = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
		if h and (h.Position - pos).Magnitude < dist then return h end
	end
end

local function talkable(m, lines, state)
	local r = m:FindFirstChild("HumanoidRootPart")
	local pp = Instance.new("ProximityPrompt")
	pp.ActionText, pp.ObjectText, pp.MaxActivationDistance, pp.HoldDuration, pp.RequiresLineOfSight = "Talk", m.Name, 9, 0, false
	pp.Parent = r
	pp.Triggered:Connect(function(plr)
		local h = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart")
		state.busyUntil = os.clock() + 5
		local hum = m:FindFirstChildOfClass("Humanoid")
		if h and hum and not state.sitting then
			if not r.Anchored then hum:MoveTo(r.Position) end
			face(m, h.Position)
		end
		Dialog:FireClient(plr, m.Name, lines[math.random(#lines)])
	end)
	task.spawn(function()
		local last = 0
		while m.Parent do
			task.wait(2 + math.random() * 2)
			if os.clock() - last > 25 and r.Parent and playerNear(r.Position, 16) then
				say(m, lines[math.random(#lines)], 4)
				last = os.clock()
			end
		end
	end)
end

local function place(m, cf, anchor, drop)
	local hum = m:FindFirstChildOfClass("Humanoid")
	local r = m:FindFirstChild("HumanoidRootPart")
	m:PivotTo(cf + Vector3.new(0, hum.HipHeight + r.Size.Y / 2 + 0.05 - (drop or 0), 0))
	m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	r.Anchored = anchor
	m.Parent = folder
	if not anchor then pcall(function() r:SetNetworkOwner(nil) end) end
end

local function walkRoute(m, pts, state)
	local hum = m:FindFirstChildOfClass("Humanoid")
	local r = m:FindFirstChild("HumanoidRootPart")
	local i, dir = 1, 1
	local best = math.huge
	for k, p in pts do
		local d = (p - r.Position).Magnitude
		if d < best then best, i = d, k end
	end
	while m.Parent do
		if os.clock() < (state.busyUntil or 0) then
			task.wait(0.5)
		else
			i += dir
			if i > #pts or i < 1 then dir = -dir i += 2 * dir end
			local goal = pts[math.clamp(i, 1, #pts)] + Vector3.new(math.random(-3, 3), 0, math.random(-3, 3))
			hum:MoveTo(goal)
			local reached = false
			local c = hum.MoveToFinished:Connect(function(ok) reached = true end)
			local t0 = os.clock()
			while not reached and os.clock() - t0 < 12 and m.Parent do
				if os.clock() < (state.busyUntil or 0) then hum:MoveTo(r.Position) break end
				task.wait(0.25)
			end
			c:Disconnect()
			if not reached and os.clock() - t0 >= 12 then             -- tersangkut: pindahkan ke titik tujuan
				m:PivotTo(CFrame.new(goal + Vector3.new(0, hum.HipHeight + r.Size.Y / 2 + 0.1, 0)))
			end
			task.wait(1 + math.random() * 3)
		end
	end
end

-- ===== munculkan semua =====
local routePts = {}
for _, f in routes:GetChildren() do
	local list = {}
	for _, p in f:GetChildren() do table.insert(list, {tonumber(p.Name) or 0, p.Position}) end
	table.sort(list, function(a, b) return a[1] < b[1] end)
	local pts = {}
	for _, e in list do table.insert(pts, e[2]) end
	routePts[f.Name] = pts
end
local n = 0
for _, s in spots:GetChildren() do
	local lookFn = LOOKS[s:GetAttribute("Look")] or LOOKS.commoner_m
	local look = lookFn()
	local m = makeNPC(s.Name, look)
	if m then
		local role = s:GetAttribute("Role")
		local lines = string.split(s:GetAttribute("Lines") or "Greetings.", "|")
		local state = {}
		local t = animate(m)
		if role == "Walk" and routePts[s:GetAttribute("Route")] and #routePts[s:GetAttribute("Route")] > 1 then
			place(m, s.CFrame, false)
			task.spawn(walkRoute, m, routePts[s:GetAttribute("Route")], state)
		elseif role == "Sit" then
			state.sitting = true
			m:SetAttribute("Sitting", true)
			place(m, s.CFrame, true, 1.7)
			t.idle:Stop()
			t.sit:Play()
		else
			place(m, s.CFrame + (look.ghost and Vector3.new(0, 0.4, 0) or Vector3.zero), true)
		end
		talkable(m, lines, state)
		n += 1
	end
	task.wait(0.05)
end
print(("[TownNPCs] %d NPC muncul"):format(n))
