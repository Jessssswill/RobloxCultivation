-- SteedSpeed: kecepatan menunggang naik bertahap supaya walk, trot, canter, gallop benar-benar terlihat.
-- Mulai walk -> trot (berderap santai); tahan Shift = canter -> gallop (kecepatan maksimum server);
-- Caps Lock ditekan sekali (PC) atau joystick HP ditekan sedikit = jalan santai. Caps Lock lagi atau Shift = kembali.
-- Tombol gerak dilepas: kuda tidak berhenti mendadak, tetapi meluncur lurus sambil mengerem (gallop -> canter -> trot ->
-- walk -> diam). Ditekan lagi saat meluncur: kecepatan lanjut dari kecepatan saat itu.
-- Skrip ini hanya MENURUNKAN WalkSpeed lokal di bawah nilai server (CombatCore.baseSpeed), tidak pernah melebihinya.
-- Angka di ReplicatedStorage.SteedConfig (bagian Speed). Uji di Studio: workspace atribut SteedTestSpeed = angka
-- -> kecepatan tetap itu selama tombol gerak ditahan.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local CFG = require(RS:WaitForChild("SteedConfig"))
local GameSettings = UserSettings():GetService("UserGameSettings")
local player = Players.LocalPlayer

local hum, conn
local serverMax, written
local cur, holdT = 0, 0
local accNow = 0   -- percepatan saat ini (naik/turun bertahap, lihat Speed.Jerk)
local coastDir   -- arah meluncur (nil = tidak meluncur)
local heading    -- arah jalan kuda sekarang (menyusul arah tombol sedikit demi sedikit)
local offTurn = 0   -- selisih arah tombol dengan arah kuda (rad)
local turnV = 0     -- laju putar sekarang (rad/detik), naik & turun bertahap
local walkMode = false   -- jalan santai dipilih dengan Speed.WalkKey
local HST = Enum.HumanoidStateType
local GROUND_STATES = {[HST.Running] = true, [HST.RunningNoPhysics] = true, [HST.Landed] = true, [HST.Jumping] = true, [HST.Freefall] = true}

-- input mentah (supaya bisa membedakan tombol ditekan dengan arah meluncur kita sendiri):
-- 1) PlayerModule baru (StarterPlayer.PlayerModule, sistem Input Action): player.InputContexts.CharacterContext.MoveAction
-- 2) PlayerModule lama di PlayerScripts: GetControls():GetMoveVector()
local moveAction, controls
local function findMoveAction()
	local spm = game:GetService("StarterPlayer"):FindFirstChild("PlayerModule")
	for _, holder in {player, spm} do
		local ic = holder and holder:FindFirstChild("InputContexts")
		local cc = ic and ic:FindFirstChild("CharacterContext")
		local ma = cc and cc:FindFirstChild("MoveAction")
		if ma and ma:IsA("InputAction") then return ma end
	end
	return nil
end
task.spawn(function()
	local pm = player:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 15)
	if not pm then return end
	local ok, mod = pcall(require, pm)
	if ok and type(mod) == "table" and mod.GetControls then
		local ok2, c = pcall(mod.GetControls, mod)
		if ok2 then controls = c end
	end
end)
local function inputVector()
	if not (moveAction and moveAction.Parent) then moveAction = findMoveAction() end
	if moveAction then
		local ok, v = pcall(moveAction.GetState, moveAction)
		if ok and typeof(v) == "Vector2" then return Vector3.new(v.X, 0, v.Y) end
	end
	if controls then
		local ok, v = pcall(controls.GetMoveVector, controls)
		if ok and typeof(v) == "Vector3" then return v end
	end
	return nil
end

local function bind(char)
	hum = char:WaitForChild("Humanoid")
	serverMax, written = hum.WalkSpeed, nil
	cur, holdT, coastDir, accNow = 0, 0, nil, 0
	if conn then conn:Disconnect() end
	-- perubahan WalkSpeed dari server (bukan tulisan skrip ini) = batas atas baru.
	-- Saat menunggang, nilai kita langsung ditulis ulang supaya kuda tidak melonjak satu frame ke kecepatan server
	-- (misal saat Shift ditekan server langsung memberi 68).
	conn = hum:GetPropertyChangedSignal("WalkSpeed"):Connect(function()
		if written == nil or math.abs(hum.WalkSpeed - written) > 0.01 then
			serverMax = hum.WalkSpeed
			if written and player:GetAttribute("Mounted") then
				written = math.min(written, serverMax)
				hum.WalkSpeed = written
			end
		end
	end)
end
if player.Character then task.spawn(bind, player.Character) end
player.CharacterAdded:Connect(bind)

UIS.InputBegan:Connect(function(input, gp)
	if gp or input.KeyCode ~= CFG.Speed.WalkKey or UIS:GetFocusedTextBox() then return end
	if player:GetAttribute("Mounted") then walkMode = not walkMode end
end)

local function ramp(t, sprint, maxS)
	local S = CFG.Speed
	if t < S.RampWalk then return S.Walk end
	if t < S.RampTrot then return S.Walk + (S.Trot - S.Walk) * (t - S.RampWalk) / (S.RampTrot - S.RampWalk) end
	if not sprint then return math.min(S.Trot, maxS) end
	if t < S.RampCanter then return S.Trot + (S.Canter - S.Trot) * (t - S.RampTrot) / (S.RampCanter - S.RampTrot) end
	if t < S.RampGallop then return S.Canter + (maxS - S.Canter) * (t - S.RampCanter) / (S.RampGallop - S.RampCanter) end
	return maxS
end
-- kebalikan ramp: waktu tahan yang sesuai dengan kecepatan v (dipakai saat tombol ditekan lagi ketika meluncur)
local function rampTime(v, sprint, maxS)
	local t = 0
	while t < CFG.Speed.RampGallop + 0.5 do
		if ramp(t, sprint, maxS) >= v - 0.5 then return t end
		t += 0.05
	end
	return t
end

-- arah gerak ditimpa SETELAH modul kontrol bawaan menulis inputnya:
-- meluncur = lurus ke arah hadap kuda; tombol ditekan = arah kuda berputar menyusul arah tombol dengan laju terbatas, jadi
-- kuda berbelok membentuk busur seperti kuda asli (makin kencang makin lebar), tidak berbalik di tempat.
RunService:BindToRenderStep("SteedCoast", Enum.RenderPriority.Input.Value + 1, function(dt)
	local root = hum and hum.Parent and hum.RootPart
	if not (root and player:GetAttribute("Mounted")) then
		heading, offTurn, turnV = nil, 0, 0
		return
	end
	if coastDir then
		heading, offTurn, turnV = coastDir, 0, 0
		hum:Move(coastDir, false)
		return
	end
	local want = hum.MoveDirection
	want = Vector3.new(want.X, 0, want.Z)
	if want.Magnitude < 0.05 then
		heading, offTurn, turnV = nil, 0, 0
		return
	end
	local lv = root.CFrame.LookVector
	local from = heading or Vector3.new(lv.X, 0, lv.Z)
	if from.Magnitude < 0.05 then from = want end
	local a = math.atan2(from:Cross(want).Y, from:Dot(want))
	local S = CFG.Speed
	local k = math.clamp(cur / 68, 0, 1)
	local lim = S.TurnSlow + (S.TurnFast - S.TurnSlow) * k
	offTurn = math.abs(a)
	-- mulai berbelok pelan lalu makin cepat, dan melunak menjelang arah tujuan
	local goal = math.clamp(a * S.TurnEase, -lim, lim)
	turnV += math.clamp(goal - turnV, -S.TurnJerk * dt, S.TurnJerk * dt)
	local d = turnV * dt
	if math.abs(d) > math.abs(a) and d * a >= 0 then d, turnV = a, 0 end
	heading = (CFrame.Angles(0, d, 0) * from).Unit
	-- badan kuda selalu menghadap arah larinya (Humanoid sendiri telat ~20 derajat: kuda tampak berlari menyamping).
	-- Tidak dipakai saat skill mengunci arah (AutoRotate mati), kamera shift-lock, atau berenang/memanjat (badan ikut miring).
	if hum.AutoRotate and GROUND_STATES[hum:GetState()] and GameSettings.RotationType ~= Enum.RotationType.CameraRelative and not root.Anchored
		and math.abs(math.atan2(lv:Cross(heading).Y, lv:Dot(heading))) > 0.004 then
		root.CFrame = CFrame.lookAlong(root.Position, heading)
	end
	hum:Move(heading * math.min(want.Magnitude, 1), false)
end)

RunService.Heartbeat:Connect(function(dt)
	if not hum or not hum.Parent then return end
	if not player:GetAttribute("Mounted") or hum.Health <= 0 then
		if written then   -- turun dari kuda: kembalikan nilai server
			written = nil
			if serverMax then hum.WalkSpeed = serverMax end
		end
		cur, holdT, coastDir, accNow, walkMode = 0, 0, nil, 0, false
		return
	end
	local S = CFG.Speed
	local maxS = serverMax or hum.WalkSpeed
	local raw = inputVector()
	local mv = raw and raw.Magnitude or hum.MoveDirection.Magnitude
	if player:GetAttribute("SteedHalt") then      -- mau turun: tombol gerak diabaikan, kuda direm sambil tetap lurus
		raw, mv = raw or Vector3.zero, 0
	end
	local sprint = player:GetAttribute("Sprinting") == true
	if sprint then walkMode = false end      -- Shift selalu menang: langsung lari lagi
	local target
	if mv < 0.05 then
		target, holdT = 0, 0
		-- tombol dilepas: meluncur lurus ke arah hadap kuda sambil mengerem (hanya kalau input mentah bisa dibaca)
		if raw and cur > S.CoastMin then
			if not coastDir then
				local root = hum.RootPart
				local lv = root and root.CFrame.LookVector
				coastDir = lv and Vector3.new(lv.X, 0, lv.Z).Magnitude > 0.1 and Vector3.new(lv.X, 0, lv.Z).Unit or nil
			end
		else
			coastDir = nil
		end
		if not coastDir then cur = 0 end   -- tidak meluncur: Humanoid memang langsung berhenti
	else
		if coastDir or (holdT == 0 and cur > S.Walk) then holdT = rampTime(cur, sprint, maxS) end   -- lanjut dari kecepatan saat ini
		coastDir = nil
		holdT += dt
		local slow = walkMode or (mv < S.SlowStick and UIS.TouchEnabled)
		target = slow and S.Walk or ramp(holdT, sprint, maxS)
		if slow then holdT = math.min(holdT, S.RampWalk) end   -- keluar dari jalan santai: naik lagi dari walk
		local test = workspace:GetAttribute("SteedTestSpeed")
		if type(test) == "number" then target = test end
		target *= 1 - S.TurnDrag * math.clamp((offTurn - 0.6) / 2, 0, 1)      -- berbalik arah: melambat dulu
	end
	target = math.min(target, maxS)
	if target > cur then
		-- percepatan naik/turun bertahap (Jerk) dan melambat lembut saat mendekati target (Catch), jadi kecepatan tidak
		-- tertahan lalu melonjak (dulu percepatan meloncat 0 -> 18 di akhir walk, badan ikut tersentak)
		local need = math.min(S.Accel, (target - cur) * (S.Catch or 1e9))
		local j = (S.Jerk or 1e9) * dt
		accNow += math.clamp(need - accNow, -j, j)
		cur = math.min(target, cur + math.max(accNow, 0) * dt)
	else
		accNow = 0
		cur = math.max(target, cur - (target == 0 and S.BrakeRelease or S.Brake) * dt)
	end
	local ws = math.clamp(math.max(cur, (mv > 0.05 or coastDir) and 2 or 0), 0, maxS)
	written = ws
	hum.WalkSpeed = ws
end)
