-- Kuda Langit (client): tombol T / tombol layar, mematikan animasi bawaan saat menunggang, lompat naik & turun kuda,
-- pose tangan saat memanggil. Animasi kuda & pose penunggang: SteedAnimator. Suara & efek: ReplicatedStorage.SteedFX.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local remote = RS:WaitForChild("QiRemotes"):WaitForChild("Steed")
local armorRemote = RS:WaitForChild("QiRemotes"):WaitForChild("SteedArmor", 20)
local CFG = require(RS:WaitForChild("SteedConfig"))

local function toggle() remote:FireServer() end
-- armor: pakai/lepas lewat server (divalidasi di SteedArmor)
local function toggleArmor()
	if armorRemote and player:GetAttribute("Mounted") then armorRemote:FireServer("toggle") end
end
UIS.InputBegan:Connect(function(input, gp)
	if gp then return end
	if input.KeyCode == Enum.KeyCode.T and (player:GetAttribute("Race") == "Mortal" or player:GetAttribute("Mounted")) then toggle() end
	if input.KeyCode == CFG.Armor.Key then toggleArmor() end
end)

-- tombol layar (HP & PC)
local gui = Instance.new("ScreenGui")
gui.Name = "SteedGui"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")
local btn = Instance.new("TextButton")
btn.Size, btn.Position, btn.AnchorPoint = UDim2.fromOffset(120, 44), UDim2.new(1, -16, 1, -96), Vector2.new(1, 1)
btn.BackgroundColor3, btn.BackgroundTransparency = Color3.fromRGB(110, 14, 18), 0.1
btn.TextColor3, btn.Font, btn.TextSize = Color3.fromRGB(255, 225, 160), Enum.Font.GothamBold, 16
btn.Text = "🐎 Horse [T]"
btn.Parent = gui
Instance.new("UICorner", btn).CornerRadius = UDim.new(0, 10)
local stroke = Instance.new("UIStroke", btn)
stroke.Color, stroke.Thickness = Color3.fromRGB(214, 168, 80), 1.5
btn.Activated:Connect(toggle)
-- tombol armor (muncul hanya saat menunggang), di atas tombol kuda
local abtn = btn:Clone()
abtn.Name = "ArmorButton"
abtn.Size = UDim2.fromOffset(150, 40)
abtn.Position = UDim2.new(1, -16, 1, -146)
abtn.TextSize = 15
abtn.Visible = false
abtn.Parent = gui
abtn.Activated:Connect(toggleArmor)

-- pose duduk penunggang
local sitTrack
local function updateSit()
	local mounted = player:GetAttribute("Mounted") == true
	btn.Text = mounted and "🐎 Dismount [T]" or "🐎 Horse [T]"
	btn.Visible = mounted or player:GetAttribute("Race") == "Mortal"   -- kuda khusus ras Mortal
	abtn.Visible = mounted and armorRemote ~= nil
	local key = CFG.Armor.Key and CFG.Armor.Key.Name or ""
	abtn.Text = (player:GetAttribute("SteedArmor") and "🛡 Remove Armor" or "🛡 Wear Armor") .. (key ~= "" and (" [" .. key .. "]") or "")
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	-- pose menunggang dibuat prosedural (lihat RIDE di bawah): animasi bawaan dimatikan selama naik kuda
	local animate = char and char:FindFirstChild("Animate")
	local animator = hum and hum:FindFirstChildOfClass("Animator")
	if mounted and hum and not sitTrack then
		sitTrack = true
		if animate then animate.Disabled = true end
		if animator then for _, tr in animator:GetPlayingAnimationTracks() do tr:Stop(0.15) end end
	elseif not mounted and sitTrack then
		sitTrack = nil
		if animate then animate.Disabled = false end
		for _, d in (char and char:GetDescendants() or {}) do
			if d:IsA("Motor6D") or d:IsA("AnimationConstraint") then pcall(function() d.Transform = CFrame.identity end) end
		end
	end
end
player:GetAttributeChangedSignal("Mounted"):Connect(updateSit)
player:GetAttributeChangedSignal("Race"):Connect(updateSit)
player:GetAttributeChangedSignal("SteedArmor"):Connect(updateSit)
task.defer(updateSit)
player.CharacterAdded:Connect(function() sitTrack = nil task.wait(0.5) updateSit() end)

-- animasi kuda, goyang & pose penunggang: lihat StarterPlayerScripts.SteedAnimator (Tahap 2, nilai di ReplicatedStorage.SteedConfig)

-- ===== naik & turun kuda: lompatan melengkung (dikirim server). Naik: kaki membuka menuju pose duduk.
-- Turun: lompat ke samping kuda, kaki merapat kembali ke pose berdiri.
local hopPose   -- {t0, dur, from, to}: campuran pose duduk (1) <-> berdiri (0) selama lompatan
local function hop(target, dur, arc, poseFrom, poseTo)
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp then return end
	local start = hrp.CFrame
	local t0 = os.clock()
	if CFG.Rider.LeapPose then hopPose = {t0 = t0, dur = dur, from = poseFrom, to = poseTo} end
	while os.clock() - t0 < dur do
		local a = (os.clock() - t0) / dur
		local e = a * a * (3 - 2 * a)
		local p = start.Position:Lerp(target.Position, e) + Vector3.new(0, arc * math.sin(math.pi * a), 0)
		hrp.CFrame = CFrame.new(p) * start.Rotation:Lerp(target.Rotation, e)
		hrp.AssemblyLinearVelocity = Vector3.zero
		RunService.RenderStepped:Wait()
	end
	hrp.CFrame = target
	hrp.AssemblyLinearVelocity = Vector3.zero
	hopPose = nil
end
remote.OnClientEvent:Connect(function(kind, target, dur)
	if kind == "leap" then
		hop(target, dur, 5, 0, 1)
	elseif kind == "dismount" then
		hop(target, dur, 2.5, 1, 0)
	end
end)
-- sendi untuk pose memanggil kuda & pose lompat
local CALL_JOINTS = {RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm", LeftShoulder = "LeftUpperArm",
	LeftElbow = "LeftLowerArm", LeftHip = "LeftUpperLeg", RightHip = "RightUpperLeg", LeftKnee = "LeftLowerLeg",
	RightKnee = "RightLowerLeg", LeftAnkle = "LeftFoot", RightAnkle = "RightFoot"}
local function joint(ch, n)
	local part = ch:FindFirstChild(CALL_JOINTS[n])
	local j = part and part:FindFirstChild(n)
	if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then return j end
end
local A_ = CFrame.Angles
RunService.PreSimulation:Connect(function()
	-- pose selama lompat naik/turun (ditulis setelah animator bawaan supaya menimpanya)
	local hp = hopPose
	local ch0 = player.Character
	if hp and ch0 then
		local a = math.clamp((os.clock() - hp.t0) / hp.dur, 0, 1)
		local k = hp.from + (hp.to - hp.from) * (a * a * (3 - 2 * a))
		local H, K, An = CFG.Rider.Hip, CFG.Rider.Knee, CFG.Rider.Ankle
		local tuck = math.sin(math.pi * a) * 0.35   -- lutut ditekuk lebih di puncak lompatan
		local pose = {
			LeftHip = A_(H[1] * k + tuck, -H[2] * k, -H[3] * k), RightHip = A_(H[1] * k + tuck, H[2] * k, H[3] * k),
			LeftKnee = A_(K[1] * k - tuck, 0, K[3] * k), RightKnee = A_(K[1] * k - tuck, 0, -K[3] * k),
			LeftAnkle = A_(An[1] * k, 0, An[3] * k), RightAnkle = A_(An[1] * k, 0, -An[3] * k),
			LeftShoulder = A_(0.8 * k + 0.4 * (1 - k), 0, 0.9 * k), RightShoulder = A_(0.8 * k + 0.4 * (1 - k), 0, -0.9 * k),
			LeftElbow = A_(0.55 * k, 0, 0), RightElbow = A_(0.55 * k, 0, 0),
		}
		for n, cf in pose do
			local j = joint(ch0, n)
			if j then j.Transform = cf end
		end
	end
	for _, pl in Players:GetPlayers() do
		local ch = pl.Character
		if ch and pl:GetAttribute("SteedCalling") and not pl:GetAttribute("Mounted") then
			local s = joint(ch, "RightShoulder")
			if s then s.Transform = A_(2.7, 0, -0.2) end
			local e = joint(ch, "RightElbow")
			if e then e.Transform = A_(0.35, 0, 0) end
		end
	end
end)
