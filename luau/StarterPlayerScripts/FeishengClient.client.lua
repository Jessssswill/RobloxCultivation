-- FeishengClient: tampilan tribulasi Feisheng (layar gelap, penanda gelombang, jeda & penglihatan, tirai cahaya, naik ke Shangjie).
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")
local FR = RS:WaitForChild("FeishengRemote")
local player = Players.LocalPlayer

local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder = "FeishengHUD", false, true, 50
gui.Parent = player:WaitForChild("PlayerGui")
local function label(props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.TextTransparency, t.TextStrokeTransparency = 1, 1, 1
	t.Font, t.TextColor3, t.TextWrapped = Enum.Font.Antique, Color3.fromRGB(235, 240, 255), true
	for k, v in props do t[k] = v end
	t.Parent = gui
	return t
end
local waveL = label({AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 70), Size = UDim2.fromOffset(520, 40), TextSize = 30})
local visionL = label({AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.new(0.7, 0, 0, 140),
	TextSize = 26, Font = Enum.Font.Garamond, TextColor3 = Color3.fromRGB(215, 222, 240)})
local warnL = label({AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 120), Size = UDim2.fromOffset(640, 44), TextSize = 32,
	TextColor3 = Color3.fromRGB(255, 220, 130)})
local white = Instance.new("Frame")
white.Size, white.BackgroundColor3, white.BackgroundTransparency, white.BorderSizePixel = UDim2.fromScale(1, 1), Color3.new(1, 1, 1), 1, 0
white.Parent = gui
local stroke = Instance.new("UIStroke")
stroke.Thickness, stroke.Color, stroke.Transparency = 40, Color3.new(1, 1, 1), 1
stroke.Parent = white

local redF = Instance.new("Frame")
redF.Size, redF.BackgroundTransparency = UDim2.fromScale(1, 1), 1
redF.Parent = gui
local redS = Instance.new("UIStroke")
redS.Thickness, redS.Color, redS.Transparency = 55, Color3.fromRGB(255, 40, 40), 1
redS.Parent = redF
local outL = label({AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromOffset(700, 50), TextSize = 34,
	TextColor3 = Color3.fromRGB(255, 120, 110)})
local cc = Instance.new("ColorCorrectionEffect")
cc.Name = "FeishengCC"
cc.Parent = Lighting
local function tween(o, t, goal) local tw = TS:Create(o, TweenInfo.new(t, Enum.EasingStyle.Sine), goal) tw:Play() return tw end
local function show(l, text, t)
	l.Text = text
	tween(l, 0.4, {TextTransparency = 0, TextStrokeTransparency = 0.5})
	if t then task.delay(t, function() if l.Text == text then tween(l, 0.8, {TextTransparency = 1, TextStrokeTransparency = 1}) end end) end
end
local function hide(l) tween(l, 0.5, {TextTransparency = 1, TextStrokeTransparency = 1}) end


-- ===== suara klien: angin dataran garam, gemuruh jauh, detak jantung saat jeda, bunyi hitung mundur =====
local SoundService = game:GetService("SoundService")
local CENTER = Vector3.new(1900, 20, -2450)
local function snd(id, vol, speed, looped)
	local s = Instance.new("Sound")
	s.SoundId, s.Volume, s.PlaybackSpeed, s.Looped = id, vol, speed or 1, looped or false
	s.Parent = SoundService
	return s
end
local wind = snd("rbxasset://sounds/action_falling.ogg", 0, 0.42, true)
local beatS = snd("rbxasset://sounds/impact_explosion_03.mp3", 0.9, 0.32)
local tickS = snd("rbxasset://sounds/volume_slider.ogg", 0.8, 0.8)
local far = {"rbxassetid://12222030", "rbxassetid://12222019"}
local silent, windTarget = false, 0
task.spawn(function()
	wind:Play()
	local nextRumble = os.clock() + 6
	while true do
		local ch = player.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local d = r and (Vector3.new(r.Position.X, 0, r.Position.Z) - Vector3.new(CENTER.X, 0, CENTER.Z)).Magnitude or 1e9
		local near = d < 700 and r.Position.Y < 600
		windTarget = (near and not silent) and 0.55 or 0
		wind.Volume += (windTarget - wind.Volume) * 0.08
		if near and not silent and os.clock() > nextRumble then
			nextRumble = os.clock() + math.random(5, 11)
			local s = snd(far[math.random(1, 2)], math.random(25, 45) / 100, math.random(55, 80) / 100)
			s:Play()
			task.delay(8, function() s:Destroy() end)
		end
		task.wait(0.1)
	end
end)
local function heartbeat(n)
	task.spawn(function()
		for i = 1, n do
			beatS.PlaybackSpeed = 0.32 beatS:Play()
			task.wait(0.28)
			beatS.PlaybackSpeed = 0.36 beatS:Play()
			task.wait(0.85)
		end
	end)
end

-- ===== efek benturan petir (lokal di tiap klien; server hanya mengirim titik benturan) =====
local RunS = game:GetService("RunService")
local fxFolder = Instance.new("Folder")
fxFolder.Name = "FeishengLocalFx"
fxFolder.Parent = workspace
local rpG = RaycastParams.new()
rpG.FilterType = Enum.RaycastFilterType.Include
rpG.FilterDescendantsInstances = {workspace.Terrain}
local function groundAt(p)
	local h = workspace:Raycast(Vector3.new(p.X, p.Y + 40, p.Z), Vector3.new(0, -140, 0), rpG)
	return h and h.Position or p
end
local HOT, COLD = Color3.fromRGB(205, 230, 255), Color3.fromRGB(32, 32, 38)
local UP = Vector3.new(0, 1, 0)
local function rnd(a, b) return a + math.random() * (b - a) end
local function mk(size, cf, color, material, transp, shape)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material, p.Transparency = size, cf, color, material or Enum.Material.Neon, transp or 0
	if shape then p.Shape = shape end
	p.Parent = fxFolder
	return p
end
local function fadeOut(p, after, t)
	task.delay(after, function()
		if p.Parent then
			TS:Create(p, TweenInfo.new(t), {Transparency = 1}):Play()
			task.delay(t + 0.1, function() p:Destroy() end)
		end
	end)
end
local function crackSeg(a, b, w)
	local mid = (a + b) / 2 + UP * 0.08
	local p = mk(Vector3.new(w, 0.14, (b - a).Magnitude + w * 0.5), CFrame.lookAt(mid, b + UP * 0.08), HOT)
	TS:Create(p, TweenInfo.new(rnd(0.9, 1.5), Enum.EasingStyle.Quad), {Color = COLD}):Play()
	fadeOut(p, rnd(3.5, 5.5), 2)
end
local function crackBranch(g, a, len, w, depth)
	local p = g
	local segs = math.random(2, 3)
	for k = 1, segs do
		a += rnd(-0.55, 0.55)
		local q = groundAt(p + Vector3.new(math.cos(a), 0, math.sin(a)) * (len / segs) * rnd(0.7, 1.3))
		crackSeg(p, q, w * (1 - (k - 1) / segs * 0.55))
		if depth < 1 and k == 2 and math.random() < 0.4 then
			crackBranch(q, a + (math.random() < 0.5 and -1 or 1) * rnd(0.6, 1.1), len * 0.45, w * 0.6, depth + 1)
		end
		p = q
	end
end
-- pecahan kerak garam: lintasan dihitung sendiri (tanpa fisika, tidak bisa mendorong pemain), berhenti di tanah
local flying = {}
RunS.Heartbeat:Connect(function(dt)
	for i = #flying, 1, -1 do
		local f = flying[i]
		f.v += Vector3.new(0, -workspace.Gravity * 0.6, 0) * dt
		local np = f.p.Position + f.v * dt
		if np.Y <= f.gy + f.half then
			np = Vector3.new(np.X, f.gy + f.half, np.Z)
			f.p.CFrame = CFrame.new(np) * (f.p.CFrame - f.p.Position)
			fadeOut(f.p, rnd(0.8, 1.6), 0.6)
			table.remove(flying, i)
		else
			f.p.CFrame = CFrame.new(np) * (f.p.CFrame - f.p.Position) * CFrame.Angles(f.w.X * dt, f.w.Y * dt, f.w.Z * dt)
		end
	end
end)
local function debris(g, n, power)
	for i = 1, n do
		local s = rnd(0.35, 0.95) * (power > 1 and 1.35 or 1)
		local p = mk(Vector3.new(s, s * rnd(0.4, 0.8), s * rnd(0.6, 1.1)), CFrame.new(g + UP * 0.8) * CFrame.Angles(rnd(0, 6), rnd(0, 6), rnd(0, 6)),
			math.random() < 0.7 and Color3.fromRGB(228, 228, 222) or Color3.fromRGB(62, 60, 62), Enum.Material.Slate)
		local a = rnd(0, math.pi * 2)
		table.insert(flying, {p = p, gy = g.Y, half = s * 0.25,
			v = Vector3.new(math.cos(a), 0, math.sin(a)) * rnd(10, 26) * power + UP * rnd(22, 42) * power,
			w = Vector3.new(rnd(-12, 12), rnd(-12, 12), rnd(-12, 12))})
	end
end
local function dust(g, n, size)
	local h = mk(Vector3.new(1, 1, 1), CFrame.new(g + UP), HOT, nil, 1)
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Rate, e.Lifetime, e.Speed = 0, NumberRange.new(1.4, 2.4), NumberRange.new(6, 15)
	e.SpreadAngle, e.Drag, e.Acceleration = Vector2.new(75, 75), 2.2, Vector3.new(0, 3, 0)
	e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, size * 0.5), NumberSequenceKeypoint.new(1, size * 1.6)})
	e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1)})
	e.Color = ColorSequence.new(Color3.fromRGB(226, 223, 216))
	e.RotSpeed, e.Rotation = NumberRange.new(-40, 40), NumberRange.new(0, 360)
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = h
	e:Emit(n)
	local l = Instance.new("PointLight")
	l.Range, l.Brightness, l.Color = size * 6, 7, HOT
	l.Parent = h
	task.delay(0.18, function() l:Destroy() end)
	task.delay(3, function() h:Destroy() end)
end
local function scorch(g, r)
	local s = mk(Vector3.new(0.12, r * 1.4, r * 1.4), CFrame.new(g + UP * 0.05) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(26, 25, 28),
		Enum.Material.SmoothPlastic, 0.35, Enum.PartType.Cylinder)
	local hot = mk(Vector3.new(0.16, r, r), CFrame.new(g + UP * 0.07) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(255, 244, 210), nil, 0.1,
		Enum.PartType.Cylinder)
	TS:Create(hot, TweenInfo.new(0.7), {Transparency = 1, Color = HOT}):Play()
	task.delay(0.8, function() hot:Destroy() end)
	fadeOut(s, rnd(4, 6), 2.5)
end
local function impactFx(pos, r, big)
	local g = groundAt(pos)
	local n = big and 8 or math.random(4, 6)
	local off = rnd(0, math.pi * 2)
	for i = 1, n do crackBranch(g, off + i / n * math.pi * 2 + rnd(-0.25, 0.25), r * (big and 2.6 or 1.8), big and 0.55 or 0.38, big and 0 or 1) end
	scorch(g, r)
	debris(g, big and 12 or 6, big and 1.4 or 1)
	dust(g, big and 28 or 14, big and 9 or 6)
	return g
end
local function spearFx(g, dir, L, width)
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local n = 10
	local prev = groundAt(g - dir * (L / 2))
	for k = 1, n do
		local q = groundAt(g - dir * (L / 2) + dir * (L * k / n) + side * rnd(-width * 0.35, width * 0.35))
		crackSeg(prev, q, width * 0.22)
		if math.random() < 0.45 then crackBranch(q, math.atan2(side.Z, side.X) + (math.random() < 0.5 and 0 or math.pi) + rnd(-0.6, 0.6), width * 1.5, 0.3, 1) end
		prev = q
	end
	for k = -2, 2 do
		local p = groundAt(g + dir * (k * L / 5))
		debris(p, 3, 1)
		dust(p, 8, 6)
	end
end

local warnLoop, outLoop = 0, 0
-- guncangan kamera saat petir jatuh di dekat pemain (meluruh cepat)
local shakeAmp = 0
game:GetService("RunService").RenderStepped:Connect(function(dt)
	local ch = player.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	if shakeAmp > 0.01 then
		hum.CameraOffset = Vector3.new((math.random() - 0.5) * 2, (math.random() - 0.5) * 2, (math.random() - 0.5) * 2) * shakeAmp
		shakeAmp *= math.exp(-dt * 7)
	elseif hum.CameraOffset ~= Vector3.zero then
		hum.CameraOffset = Vector3.zero
		shakeAmp = 0
	end
end)
FR.OnClientEvent:Connect(function(kind, a, b, c, d4)
	if kind == "begin" then
		tween(cc, 3, {Brightness = -0.12, Contrast = 0.25, Saturation = -0.3, TintColor = Color3.fromRGB(220, 226, 240)})
	elseif kind == "wave" then
		show(waveL, ("Feisheng Tribulation  -  Wave %d / %d%s"):format(a, b, c and ("  -  " .. c) or ""))
	elseif kind == "silence" then
		hide(waveL)
		silent = true
		heartbeat(4)
		task.delay(5, function() silent = false end)
		tween(cc, 1.5, {Brightness = -0.22, Saturation = -0.6})
		show(visionL, "The sky falls silent. The wind stops.\n\nThe shard in your chest shows you a swordsman, standing alone before a pillar that pierces the heavens...", 5)
	elseif kind == "curtain_warn" then
		warnLoop += 1
		local my, t0 = warnLoop, os.clock()
		tween(cc, 1, {Brightness = -0.05, Saturation = -0.3})
		task.spawn(function()
			while warnLoop == my and os.clock() - t0 < a do
				local left = math.ceil(a - (os.clock() - t0))
				if warnL.Text ~= "" and not warnL.Text:find(tostring(left) .. "$") then tickS:Play() end
				warnL.Text = ("Get inside the golden circle at the pillar's foot!  %d"):format(left)
				warnL.TextTransparency, warnL.TextStrokeTransparency = 0, 0.4
				stroke.Transparency = 0.55 + 0.35 * math.abs(math.sin((os.clock() - t0) * 4))
				task.wait(0.05)
			end
			if warnLoop == my then hide(warnL) stroke.Transparency = 1 end
		end)
	elseif kind == "curtain" then
		warnLoop += 1
		hide(warnL)
		stroke.Transparency = 1
		white.BackgroundTransparency = 0
		tween(white, 2.2, {BackgroundTransparency = 1})
	elseif kind == "impact" or kind == "spearfx" then
		local strength
		if kind == "impact" then
			impactFx(a, b, c)
			strength = c and 1.6 or 1
		else
			spearFx(a, b, c, d4)
			strength = 1.3
		end
		local ch = player.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		if r and hum then
			local d = (r.Position - a).Magnitude
			local amp = strength * math.clamp(1 - d / 110, 0, 1) * 1.6
			if amp > 0.05 then
				shakeAmp = math.max(shakeAmp, amp)
				if d < 22 then
					white.BackgroundTransparency = math.min(white.BackgroundTransparency, 0.55)
					tween(white, 0.35, {BackgroundTransparency = 1})
				end
			end
		end
	elseif kind == "outside" then
		outLoop += 1
		local my, t0 = outLoop, os.clock()
		task.spawn(function()
			while outLoop == my do
				local left = math.max(0, a - (os.clock() - t0))
				outL.Text = ("Return inside the arena boundary!  %.1f"):format(left)
				outL.TextTransparency, outL.TextStrokeTransparency = 0, 0.3
				redS.Transparency = 0.35 + 0.35 * math.abs(math.sin((os.clock() - t0) * 6))
				task.wait(0.05)
			end
		end)
		tickS:Play()
	elseif kind == "inside" then
		outLoop += 1
		hide(outL)
		redS.Transparency = 1
	elseif kind == "fail" then
		outLoop += 1
		redS.Transparency = 1
		hide(outL)
		hide(waveL)
		show(warnL, a, 4)
	elseif kind == "ascend" then
		hide(waveL)
		tween(cc, 4, {Brightness = 0.35, Contrast = 0, Saturation = 0.1, TintColor = Color3.fromRGB(255, 244, 220)})
		task.delay(2.5, function() tween(white, 2.5, {BackgroundTransparency = 0}) end)
	elseif kind == "arrived" then
		tween(cc, 3, {Brightness = 0, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1)})
		task.delay(0.6, function() tween(white, 3, {BackgroundTransparency = 1}) end)
		show(visionL, a and "Feisheng.\nYou have left the Lower World." or "Feisheng (test mode).", 5)
	elseif kind == "finish" then
		warnLoop += 1
		outLoop += 1
		hide(outL)
		redS.Transparency = 1
		hide(waveL)
		hide(warnL)
		stroke.Transparency = 1
		tween(cc, 3, {Brightness = 0, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1)})
		if white.BackgroundTransparency < 1 then task.delay(1, function() tween(white, 2, {BackgroundTransparency = 1}) end) end
	end
end)
