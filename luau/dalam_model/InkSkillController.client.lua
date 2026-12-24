-- InkSkillController (LocalScript) -> StarterPack["Ink Brush"].InkSkillController
-- Z = Ink Crescent (skill), X = Ten Thousand Strokes (ultimate). R15 rigs.
local tool = script.Parent
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local Tween = game:GetService("TweenService")
local CAS = game:GetService("ContextActionService")
local RS = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local assets = RS:WaitForChild("InkM1Assets")
local Rules=require(assets:WaitForChild("InkQiRules"))
local Config = require(assets:WaitForChild("InkSkillConfig"))
local VFX = require(assets:WaitForChild("InkSkillVFX"))
local remote = RS:WaitForChild("InkSkillRemote")

local equipped, active = false, false
local char, hum, root
local cooldownUntil = { Skill = 0, Ultimate = 0 }
local joints, base, bend = {}, {}, {}
local saved
local driver
local token = 0
local gui, slots

---------------------------------------------------------------- pose data
-- Row: {t, pitch, yaw, roll, dx, dy, dz} (degrees). Elbows/knees use pitch as bend amount.
-- Arms: pitch lifts forward, yaw sweeps around the body (+ = left), roll = out to the side.
local function K(t, p, y, r, dx, dy, dz)
	return { t, p or 0, y or 0, r or 0, dx or 0, dy or 0, dz or 0 }
end

local SKILL = {
	RightShoulder = { K(0, 16, 0, 12), K(.14, -20, -35, 40), K(.30, -45, -58, 58), K(.37, 35, -30, 40), K(.46, 120, 20, 18), K(.58, 150, 52, 8), K(.74, 110, 40, 10), K(1, 16, 0, 12) },
	LeftShoulder = { K(0, 14, 0, -12), K(.30, 70, -15, -25), K(.46, -30, 10, -60), K(.70, 10, 0, -20), K(1, 14, 0, -12) },
	Waist = { K(0), K(.30, 6, -36, 2), K(.38, -4, 10, 0), K(.48, -10, 46, -3), K(.72, -4, 28, 0), K(1) },
	Neck = { K(0), K(.30, -4, -16), K(.48, 2, 22), K(1) },
	RightElbow = { K(0, 28), K(.30, 70), K(.40, 15), K(.50, 20), K(1, 28) },
	LeftElbow = { K(0, 22), K(.30, 50), K(.50, 30), K(1, 22) },
	RightHip = { K(0), K(.30, -8, 0, 6), K(.48, -22, 0, 4), K(1) },
	LeftHip = { K(0), K(.30, 10, 0, -6), K(.48, 30, 0, -4), K(1) },
	RightKnee = { K(0), K(.48, 10), K(1) },
	LeftKnee = { K(0), K(.30, 15), K(.48, 32), K(1) },
	Root = { K(0), K(.30, 0, 0, 0, 0, -.2, .15), K(.46, 0, 0, 0, 0, -.38, -.6), K(.75, 0, 0, 0, 0, -.1, -.2), K(1) },
}

local function buildUltimate()
	local U = Config.Ultimate
	local D = U.Duration
	local s0 = U.Invoke
	local P = {}
	for _, n in { "RightShoulder", "LeftShoulder", "Waist", "Neck", "RightElbow", "LeftElbow", "RightHip", "LeftHip", "RightKnee", "LeftKnee", "Root" } do
		P[n] = {}
	end
	local function add(name, sec, ...)
		table.insert(P[name], K(math.clamp(sec / D, 0, 1), ...))
	end
	-- invoke: brush raised overhead, left arm out for balance, head tilted back
	add("RightShoulder", 0, 16, 0, 12) add("RightShoulder", .55, 150, 0, 22) add("RightShoulder", s0 - .15, 168, 0, 10)
	add("LeftShoulder", 0, 14, 0, -12) add("LeftShoulder", .55, 30, 0, -70) add("LeftShoulder", s0 - .15, 40, 0, -80)
	add("Waist", 0) add("Waist", .6, 10) add("Waist", s0 - .15, 14)
	add("Neck", 0) add("Neck", .6, 18) add("Neck", s0 - .15, 22)
	add("RightElbow", 0, 28) add("RightElbow", .55, 8) add("RightElbow", s0 - .15, 5)
	add("LeftElbow", 0, 22) add("LeftElbow", .55, 20) add("LeftElbow", s0 - .15, 20)
	add("RightHip", 0) add("RightHip", .6, 0, 0, 8)
	add("LeftHip", 0) add("LeftHip", .6, 0, 0, -8)
	add("RightKnee", 0) add("LeftKnee", 0)
	add("Root", 0)
	-- rapid alternating strokes
	for i = 1, U.Strokes do
		local sec = s0 + (i - 1) * U.StrokeGap
		local odd = i % 2 == 1
		add("RightShoulder", sec, odd and 95 or 130, odd and 62 or -58, odd and -25 or 38)
		add("LeftShoulder", sec, odd and 20 or 75, odd and -10 or 20, odd and -65 or -30)
		add("Waist", sec, -6, odd and 28 or -28, 0)
		add("Neck", sec, 0, odd and 12 or -12, 0)
		add("RightElbow", sec, odd and 50 or 25)
		add("LeftElbow", sec, 30)
		add("Root", sec, 0, 0, 0, 0, odd and -.25 or -.1, 0)
	end
	-- final slam
	local wind, hit = U.FinishAt - .35, U.FinishAt
	add("RightShoulder", wind, 172, 0, 8) add("RightShoulder", hit, 35, 0, 6) add("RightShoulder", hit + .35, 48, 0, 8) add("RightShoulder", D, 16, 0, 12)
	add("LeftShoulder", wind, 35, 0, -60) add("LeftShoulder", hit, -30, 0, -50) add("LeftShoulder", D, 14, 0, -12)
	add("Waist", wind, 16) add("Waist", hit, -38) add("Waist", hit + .5, -20) add("Waist", D, 0)
	add("Neck", wind, 20) add("Neck", hit, -18) add("Neck", D, 0)
	add("RightElbow", wind, 6) add("RightElbow", hit, 18) add("RightElbow", D, 28)
	add("LeftElbow", wind, 20) add("LeftElbow", hit, 40) add("LeftElbow", D, 22)
	add("RightHip", wind, 0, 0, 8) add("RightHip", hit, 40, 0, 6) add("RightHip", hit + .5, 22) add("RightHip", D, 0)
	add("LeftHip", wind, 0, 0, -8) add("LeftHip", hit, 40, 0, -6) add("LeftHip", hit + .5, 22) add("LeftHip", D, 0)
	add("RightKnee", wind, 0) add("RightKnee", hit, 72) add("RightKnee", hit + .5, 50) add("RightKnee", D, 0)
	add("LeftKnee", wind, 0) add("LeftKnee", hit, 72) add("LeftKnee", hit + .5, 50) add("LeftKnee", D, 0)
	add("Root", wind, 0, 0, 0, 0, 0, 0) add("Root", hit, 0, 0, 0, 0, -1.1, -.3) add("Root", hit + .5, 0, 0, 0, 0, -.6, -.1) add("Root", D, 0)
	return P
end

local function evalKeys(keys, t)
	local n = #keys
	if t <= keys[1][1] then return keys[1] end
	if t >= keys[n][1] then return keys[n] end
	local i = 1
	while keys[i + 1][1] < t do i += 1 end
	local a, b = keys[i], keys[i + 1]
	local p0, p3 = keys[math.max(1, i - 1)], keys[math.min(n, i + 2)]
	local span = b[1] - a[1]
	local u = (t - a[1]) / span
	local out = { t }
	for c = 2, 7 do
		local m0 = i == 1 and 0 or (b[c] - p0[c]) / math.max(1e-4, b[1] - p0[1]) * span
		local m1 = i + 1 == n and 0 or (p3[c] - a[c]) / math.max(1e-4, p3[1] - a[1]) * span
		out[c] = (2 * u ^ 3 - 3 * u ^ 2 + 1) * a[c] + (u ^ 3 - 2 * u ^ 2 + u) * m0 + (-2 * u ^ 3 + 3 * u ^ 2) * b[c] + (u ^ 3 - u ^ 2) * m1
	end
	return out
end

local function poseCF(name, v)
	if name:find("Elbow") or name:find("Knee") then
		return CFrame.Angles((bend[name] or 1) * math.rad(v[2]), 0, 0)
	end
	local rot = CFrame.Angles(0, math.rad(v[3]), 0) * CFrame.Angles(math.rad(v[2]), 0, math.rad(v[4]))
	if name == "Root" then return CFrame.new(v[5], v[6], v[7]) * rot end
	return rot
end

---------------------------------------------------------------- rig helpers
local WANTED = { "Waist", "Neck", "RightShoulder", "LeftShoulder", "RightElbow", "LeftElbow", "RightHip", "LeftHip", "RightKnee", "LeftKnee", "Root" }

local function findJoints()
	joints, base, bend = {}, {}, {}
	for _, d in char:GetDescendants() do
		if (d:IsA("Motor6D") or d:IsA("AnimationConstraint")) and table.find(WANTED, d.Name) then
			joints[d.Name] = d
		end
	end
	local look = root.CFrame.LookVector
	for _, n in { "RightElbow", "LeftElbow", "RightKnee", "LeftKnee" } do
		local j = joints[n]
		if j then
			-- Pick the rotation sign that bends forearms forward and shins backward on this rig.
			local frame, c1
			if j:IsA("Motor6D") then
				frame, c1 = j.Part0.CFrame * j.C0, j.C1
			else
				frame, c1 = j.Attachment0.WorldCFrame, j.Attachment1.CFrame
			end
			local want = frame:VectorToObjectSpace(n:find("Knee") and -look or look)
			local offset = c1:Inverse().Position
			local moved = CFrame.Angles(.3, 0, 0) * offset - offset
			bend[n] = moved:Dot(want) >= 0 and 1 or -1
		end
	end
	for name, j in joints do base[name] = j.Transform end
	return joints.RightShoulder ~= nil and joints.Waist ~= nil
end

local function setGrip(index)
	local data = assets.ComboAnimations:FindFirstChild(tostring(index))
	local grip = char and char:FindFirstChild("InkBrushGrip", true)
	local handName = data and data:GetAttribute("Hand")
	local hand = handName and char:FindFirstChild(handName)
	if grip and hand then
		grip.Part0 = hand
		grip.Parent = hand
		grip.C0 = data:GetAttribute("GripC0")
		grip.C1 = data:GetAttribute("GripC1")
	end
	local remoteHand = tool:FindFirstChild("ChangeBrushHand")
	if remoteHand then remoteHand:FireServer(index == 1 and "Left" or "Right", "Combo" .. index) end
end

local function tipPosition()
	local handle = tool:FindFirstChild("Brush") and tool.Brush:FindFirstChild("Handle")
	return handle and handle.CFrame:PointToWorldSpace(Vector3.new(0, 0, 5.5)) or (root.Position + Vector3.yAxis)
end

local fovTween
local function fov(target, time, style, dir)
	local cam = workspace.CurrentCamera
	if not cam then return end
	if fovTween then fovTween:Cancel() end
	fovTween = Tween:Create(cam, TweenInfo.new(time, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), { FieldOfView = target })
	fovTween:Play()
end

local hipTween
local function hip(target, time, style, dir)
	if hipTween then hipTween:Cancel() end
	hipTween = Tween:Create(hum, TweenInfo.new(time, style or Enum.EasingStyle.Sine, dir or Enum.EasingDirection.Out), { HipHeight = target })
	hipTween:Play()
end

---------------------------------------------------------------- perform
local function finish(my)
	if my and my ~= token then return end
	token += 1
	if driver then driver:Disconnect() driver = nil end
	for name, j in joints do
		if j.Parent and base[name] then j.Transform = base[name] end
	end
	if hipTween then hipTween:Cancel() hipTween = nil end
	if fovTween then fovTween:Cancel() fovTween = nil end
	if hum and hum.Parent and saved then
		hum.WalkSpeed = saved.walk
		hum.JumpPower = saved.jumpPower
		hum.JumpHeight = saved.jumpHeight
		hum.AutoRotate = saved.rotate
		hum.HipHeight = saved.hip
		hum.CameraOffset = Vector3.zero
		local cam = workspace.CurrentCamera
		if cam then cam.FieldOfView = saved.fov end
	end
	saved = nil
	if char and char.Parent and tool.Parent == char then setGrip(1) end
	active = false
	tool:SetAttribute("SkillActive", false)
	tool:SetAttribute("Attacking", false)
	tool:SetAttribute("Skill", "")
end

local function faceCamera()
	local cam = workspace.CurrentCamera
	if not cam then return end
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	if flat.Magnitude > 0.01 then
		root.CFrame = CFrame.lookAt(root.Position, root.Position + flat.Unit)
	end
end

local function onSkillRelease()
	local look = root.CFrame.LookVector
	local dir = Vector3.new(look.X, 0, look.Z).Unit
	local C = Config.Skill
	local origin = root.Position + dir * 2
	local range = Config.WallDistance(origin + Vector3.yAxis, dir, C.Range)
	VFX.Wave(origin, dir, range, C.Speed, C.Tilt)
	VFX.Puff(tipPosition(), 12)
	local cam = workspace.CurrentCamera
	if cam and saved then
		fov(saved.fov + 6, 0.06)
		task.delay(0.08, function() if saved then fov(saved.fov, 0.4) end end)
	end
end

local function perform(kind)
	local cfg = Config[kind]
	local cam = workspace.CurrentCamera
	if hum.RigType ~= Enum.HumanoidRigType.R15 then
		warn("[InkSkill] R15 rig required")
		return
	end
	token += 1
	local my = token
	active = true
	tool:SetAttribute("SkillActive", true)
	tool:SetAttribute("Attacking", true)
	tool:SetAttribute("Skill", kind)

	saved = {
		walk = hum.WalkSpeed, jumpPower = hum.JumpPower, jumpHeight = hum.JumpHeight,
		rotate = hum.AutoRotate, hip = hum.HipHeight, fov = cam and cam.FieldOfView or 70,
	}
	hum.WalkSpeed = 0
	hum.JumpPower = 0
	hum.JumpHeight = 0
	hum.AutoRotate = false
	faceCamera()

	if not findJoints() then
		warn("[InkSkill] could not find R15 joints")
		finish(my)
		return
	end
	setGrip(2)

	local poses = kind == "Skill" and SKILL or buildUltimate()
	local D = cfg.Duration
	local start = os.clock()
	local cues = {}
	VFX.Puff(tipPosition(), 8)

	driver = Run.PreSimulation:Connect(function()
		if my ~= token or not equipped or hum.Health <= 0 or not root.Parent then
			finish(my)
			return
		end
		local el = os.clock() - start
		local t = math.min(el / D, 1)
		local w = math.min(math.clamp(el / 0.12, 0, 1), math.clamp((D - el) / 0.2, 0, 1))
		w = w * w * (3 - 2 * w)
		for name, keys in poses do
			local j = joints[name]
			if j and j.Parent then
				j.Transform = base[name]:Lerp(poseCF(name, evalKeys(keys, t)), w)
			end
		end

		if kind == "Skill" then
			if not cues.release and el >= cfg.Release then
				cues.release = true
				onSkillRelease()
			end
		else
			if not cues.invoke then
				cues.invoke = true
				fov(saved.fov - 14, cfg.Invoke, Enum.EasingStyle.Sine)
				hip(saved.hip + 3.2, 0.9)
			end
			if not cues.grip and el >= cfg.FinishAt - 0.55 then
				cues.grip = true
				setGrip(3)
				fov(saved.fov - 24, 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			end
			if not cues.drop and el >= cfg.FinishAt - 0.3 then
				cues.drop = true
				hip(saved.hip, 0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			end
			if not cues.impact and el >= cfg.FinishAt then
				cues.impact = true
				VFX.Puff(tipPosition(), 20)
				fov(saved.fov + 18, 0.05)
				task.delay(0.07, function() if saved then fov(saved.fov, 0.9, Enum.EasingStyle.Quint) end end)
			end
		end
		if el >= D then finish(my) end
	end)
end

---------------------------------------------------------------- input + HUD
local function cast(kind)
	if not equipped or active or not char or not hum or hum.Health <= 0 or not Rules.CanUse(player) then return end
	if tool:GetAttribute("Attacking") or tool:GetAttribute("SkillActive") then return end
	if os.clock() < cooldownUntil[kind] then return end
	cooldownUntil[kind] = os.clock() + Config[kind].Cooldown
 tool:SetAttribute(kind=="Skill" and "InkCooldownZ" or "InkCooldownX",workspace:GetServerTimeNow()+Config[kind].Cooldown)
	remote:FireServer(kind)
	perform(kind)
end

local castEvent=Instance.new("BindableEvent") castEvent.Name="InkQiCast" castEvent.Parent=tool castEvent.Event:Connect(cast)
local function buildHUD()
	gui = Instance.new("ScreenGui")
	gui.Name = "InkSkillHUD"
 gui.Enabled=not Rules.UseScroll()
	gui.ResetOnSpawn = false
	gui.Parent = player:WaitForChild("PlayerGui")
	local row = Instance.new("Frame")
	row.AnchorPoint = Vector2.new(0.5, 1)
	row.Position = UDim2.fromScale(0.5, 0.81)
	row.Size = UDim2.fromOffset(160, 70)
	row.BackgroundTransparency = 1
	row.Parent = gui
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	layout.Padding = UDim.new(0, 14)
	layout.Parent = row
	slots = {}
	for i, kind in { "Skill", "Ultimate" } do
		local cfg = Config[kind]
		local f = Instance.new("Frame")
		f.Size = UDim2.fromOffset(70, 70)
		f.LayoutOrder = i
		f.BackgroundColor3 = Color3.fromRGB(22, 24, 29)
		f.BackgroundTransparency = 0.12
		f.ClipsDescendants = true
		f.Parent = row
		Instance.new("UICorner", f).CornerRadius = UDim.new(0, 10)
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = 2
		stroke.Color = Color3.fromRGB(157, 149, 169)
		stroke.Parent = f
		local fill = Instance.new("Frame")
		fill.AnchorPoint = Vector2.new(0, 1)
		fill.Position = UDim2.fromScale(0, 1)
		fill.Size = UDim2.fromScale(1, 0)
		fill.BackgroundColor3 = Color3.new(0, 0, 0)
		fill.BackgroundTransparency = 0.4
		fill.BorderSizePixel = 0
		fill.Parent = f
		local key = Instance.new("TextLabel")
		key.BackgroundTransparency = 1
		key.Position = UDim2.fromOffset(6, 4)
		key.Size = UDim2.fromOffset(24, 22)
		key.Font = Enum.Font.GothamBold
		key.TextSize = 20
		key.TextColor3 = Color3.new(1, 1, 1)
		key.TextXAlignment = Enum.TextXAlignment.Left
		key.Text = cfg.Key.Name
		key.Parent = f
		local name = Instance.new("TextLabel")
		name.BackgroundTransparency = 1
		name.AnchorPoint = Vector2.new(0.5, 1)
		name.Position = UDim2.new(0.5, 0, 1, -3)
		name.Size = UDim2.new(1, -6, 0, 26)
		name.Font = Enum.Font.GothamMedium
		name.TextSize = 10
		name.TextWrapped = true
		name.TextColor3 = Color3.fromRGB(200, 204, 214)
		name.Text = cfg.Name
		name.Parent = f
		local timer = Instance.new("TextLabel")
		timer.BackgroundTransparency = 1
		timer.Size = UDim2.fromScale(1, 1)
		timer.Font = Enum.Font.GothamBold
		timer.TextSize = 22
		timer.TextColor3 = Color3.new(1, 1, 1)
		timer.Text = ""
		timer.Parent = f
		slots[kind] = { fill = fill, timer = timer, stroke = stroke }
	end
end

local hudConn
local function bind()
	for _, kind in { "Skill", "Ultimate" } do
		CAS:BindAction("InkSkill_" .. kind, function(_, state)
			if state == Enum.UserInputState.Begin then cast(kind) end
			return Enum.ContextActionResult.Sink
		end, true, Config[kind].Key)
		CAS:SetTitle("InkSkill_" .. kind, kind == "Skill" and "Z" or "X")
	end
	hudConn = Run.Heartbeat:Connect(function()
		if not slots then return end
		for kind, s in slots do
			local remaining = cooldownUntil[kind] - os.clock()
			s.fill.Size = UDim2.fromScale(1, math.clamp(remaining / Config[kind].Cooldown, 0, 1))
			s.timer.Text = remaining > 0 and string.format(remaining >= 10 and "%d" or "%.1f", remaining) or ""
			s.stroke.Color = remaining > 0 and Color3.fromRGB(90, 92, 104) or Color3.fromRGB(235, 238, 250)
		end
	end)
end

tool.Equipped:Connect(function()
	char = player.Character
	hum = char:WaitForChild("Humanoid")
	root = char:WaitForChild("HumanoidRootPart")
	equipped = true
	task.spawn(VFX.Preload)
	buildHUD()
	bind()
end)

local function teardown()
	equipped = false
	if active then finish() end
	CAS:UnbindAction("InkSkill_Skill")
	CAS:UnbindAction("InkSkill_Ultimate")
	if hudConn then hudConn:Disconnect() hudConn = nil end
	if gui then gui:Destroy() gui = nil slots = nil end
end

tool.Unequipped:Connect(teardown)
player.CharacterRemoving:Connect(teardown)


