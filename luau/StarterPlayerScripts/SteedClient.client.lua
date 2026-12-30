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
local Path = require(RS:WaitForChild("SteedPath"))

-- turun dari kuda yang sedang berlari: kuda direm dulu sampai hampir berhenti (SteedSpeed membaca SteedHalt), baru turun
local halting = false
local function toggle()
	if halting then return end
	local hrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if player:GetAttribute("Mounted") and hrp then
		halting = true
		player:SetAttribute("SteedHalt", true)
		local t0 = os.clock()
		while player:GetAttribute("Mounted") and hrp.Parent and os.clock() - t0 < CFG.Speed.HaltMax
			and (hrp.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude > 3 do
			RunService.Heartbeat:Wait()
		end
		-- true = kuda sudah berhenti di layar pemain (kecepatan yang dibaca server telat sedikit)
		if player:GetAttribute("Mounted") then remote:FireServer((hrp.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude <= 3) end
		task.delay(0.5, function()
			player:SetAttribute("SteedHalt", nil)
			halting = false
		end)
	else
		remote:FireServer()
	end
end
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

-- ===== memanggil, naik, turun (pose kunci: SteedConfig.Mount / Dismount)
-- Semua client menganimasikan sendi SEMUA pemain dari atribut SteedAct + SteedActT0 (jam server). Hanya pemain itu
-- sendiri yang memindahkan HumanoidRootPart-nya; pemain lain menerimanya lewat replikasi biasa.
local acts = {}          -- [player] = {keys, t0, dur, side}
local function readAct(pl)
	local kind, t0, dur = pl:GetAttribute("SteedAct"), pl:GetAttribute("SteedActT0"), pl:GetAttribute("SteedActDur")
	local set = kind and CFG[kind]
	acts[pl] = set and t0 and dur and {keys = set.Keys, t0 = t0, dur = dur, side = pl:GetAttribute("SteedActSide") or -1} or nil
end
local function follow(pl)
	pl:GetAttributeChangedSignal("SteedActT0"):Connect(function() readAct(pl) end)
	readAct(pl)
end
Players.PlayerAdded:Connect(follow)
for _, pl in Players:GetPlayers() do follow(pl) end
Players.PlayerRemoving:Connect(function(pl) acts[pl] = nil end)

local moving = 0
remote.OnClientEvent:Connect(function(kind, frame, yStand, ySeat, t0, dur, side)
	local set = CFG[kind]
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not (set and hrp) then return end
	moving += 1
	local id = moving
	while workspace:GetServerTimeNow() < t0 do RunService.PreSimulation:Wait() end
	-- turun: mulai dari saat pesan diterima, supaya awal gerakannya tidak terpotong jeda jaringan
	if kind == "Dismount" then t0 = workspace:GetServerTimeNow() end
	local first = Path.body(frame, Path.pose(set.Keys, 0), yStand, ySeat, side)
	local gap = hrp.CFrame.Position - first.Position         -- pemain tidak selalu tepat di titik awal: selisihnya memudar
	local turn = first.Rotation:Inverse() * hrp.CFrame.Rotation
	while id == moving and hrp.Parent do
		local t = (workspace:GetServerTimeNow() - t0) / dur
		local fade = 1 - math.clamp(t / 0.35, 0, 1)
		fade = fade * fade * (3 - 2 * fade)
		local cf = Path.body(frame, Path.pose(set.Keys, t), yStand, ySeat, side)
		hrp.CFrame = CFrame.new(gap * fade) * cf * CFrame.identity:Lerp(turn, fade)
		hrp.AssemblyLinearVelocity, hrp.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
		if t >= 1 or (kind == "Mount" and player:GetAttribute("Mounted")) then break end
		RunService.PreSimulation:Wait()
	end
end)

local JOINTS = {RightShoulder = "RightUpperArm", RightElbow = "RightLowerArm", LeftShoulder = "LeftUpperArm",
	LeftElbow = "LeftLowerArm", LeftHip = "LeftUpperLeg", RightHip = "RightUpperLeg", LeftKnee = "LeftLowerLeg",
	RightKnee = "RightLowerLeg", LeftAnkle = "LeftFoot", RightAnkle = "RightFoot", Waist = "UpperTorso", Neck = "Head"}
local function joint(ch, n)
	local part = ch:FindFirstChild(JOINTS[n])
	local j = part and part:FindFirstChild(n)
	if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then return j end
end
-- k = bobot pose (1 = penuh); sisanya animasi bawaan yang sudah ditulis lebih dulu di frame ini
local function put(ch, n, cf, k)
	local j = joint(ch, n)
	if j then j.Transform = k >= 1 and cf or j.Transform:Lerp(cf, k) end
end
local rad = math.rad
local function A_(x, y, z) return CFrame.Angles(rad(x), rad(y), rad(z)) end
local function ease(x)
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function bodyPose(ch, q, side, k)
	local L, R = "Left", "Right"
	if side == 1 then L, R = R, L end                        -- naik / turun dari kanan: kiri-kanan ditukar
	local m = L == "Left" and 1 or -1
	put(ch, L .. "Hip", A_(q.LHX, 0, -m * q.LHZ), k)
	put(ch, R .. "Hip", A_(q.RHX, 0, m * q.RHZ), k)
	put(ch, L .. "Knee", A_(-q.LK, 0, m * q.LKZ), k)
	put(ch, R .. "Knee", A_(-q.RK, 0, -m * q.RKZ), k)
	put(ch, L .. "Ankle", A_(q.LA, 0, 0), k)
	put(ch, R .. "Ankle", A_(q.RA, 0, 0), k)
	put(ch, L .. "Shoulder", A_(q.LSX, 0, m * q.LSZ), k)
	put(ch, R .. "Shoulder", A_(q.RSX, 0, -m * q.RSZ), k)
	put(ch, L .. "Elbow", A_(q.LE, 0, 0), k)
	put(ch, R .. "Elbow", A_(q.RE, 0, 0), k)
	put(ch, "Waist", A_(-q.W, 0, 0), k)
	put(ch, "Neck", A_(q.W * 0.5, 0, 0), k)
end
local callT = {}         -- [player] = saat mulai memanggil (os.clock)
RunService.PreSimulation:Connect(function()
	local now = workspace:GetServerTimeNow()
	for _, pl in Players:GetPlayers() do
		local ch = pl.Character
		local act = acts[pl]
		if ch and act and now >= act.t0 and not pl:GetAttribute("Mounted") then
			local t = (now - act.t0) / act.dur
			if t < 1.25 then      -- sedikit lebih lama: menahan pose duduk sampai SteedAnimator mengambil alih
				local k = act.keys == CFG.Dismount.Keys and 1 - ease((t - 0.88) / 0.12) or ease(t / 0.12)
				if k > 0 then bodyPose(ch, Path.pose(act.keys, t), act.side, k) end
			end
		end
		if ch and pl:GetAttribute("SteedCalling") then
			callT[pl] = callT[pl] or os.clock()
			local t = os.clock() - callT[pl]
			if not (act and now >= act.t0) then
				-- bersiul: tangan kanan ke mulut, dada sedikit mengembang, lalu turun lagi dan menunggu kuda datang
				local W = CFG.Call.Whistle
				local k = ease(t / 0.22) * (1 - ease((t - W) / 0.35))
				if k > 0 then
					put(ch, "RightShoulder", A_(74, 0, -34), k)
					put(ch, "RightElbow", A_(122, 0, 0), k)
					put(ch, "Waist", A_(5 * ease(t / 0.3), 0, 0), k)
					put(ch, "Neck", A_(8, 0, 0), k)
				end
				-- mata mengikuti kuda yang datang
				local m = workspace:FindFirstChild("Steed_" .. pl.Name)
				local head, rp = ch:FindFirstChild("Head"), m and m:FindFirstChild("RootPart")
				local hrp = ch:FindFirstChild("HumanoidRootPart")
				if head and rp and hrp and t > W then
					local d = hrp.CFrame:PointToObjectSpace(rp.Position)
					local yaw = math.clamp(math.deg(math.atan2(-d.X, -d.Z)), -65, 65)
					put(ch, "Neck", A_(0, yaw, 0), ease((t - W) / 0.3))
				end
			end
		else
			callT[pl] = nil
		end
	end
end)
