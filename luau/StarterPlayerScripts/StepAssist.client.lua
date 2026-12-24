-- StepAssist: bantu karakter naik anak tangga & tepian rendah (maks 3.6 stud).
local RunService = game:GetService("RunService")
local player = game:GetService("Players").LocalPlayer
local MAX_STEP, MIN_STEP, PROBE = 3.6, 0.6, 1.6
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
local last = 0

RunService.Heartbeat:Connect(function()
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = hum and hum.RootPart
	if not root or hum.Health <= 0 or hum.Sit or hum.PlatformStand then return end
	if hum.FloorMaterial == Enum.Material.Air then return end
	local st = hum:GetState()
	if st ~= Enum.HumanoidStateType.Running and st ~= Enum.HumanoidStateType.RunningNoPhysics and st ~= Enum.HumanoidStateType.Landed then return end
	local dir = hum.MoveDirection
	if dir.Magnitude < 0.1 or os.clock() - last < 0.08 then return end
	dir = Vector3.new(dir.X, 0, dir.Z).Unit
	params.FilterDescendantsInstances = {char}
	local footY = root.Position.Y - root.Size.Y / 2 - hum.HipHeight
	local half = root.Size.X / 2 + 0.3
	-- 1) cari pijakan datar di depan kaki (sorot ke bawah: kena anak tangga tertutup, tangga terbuka, maupun tepian)
	local ahead = root.Position + dir * (half + 0.9)
	local top = workspace:Raycast(Vector3.new(ahead.X, footY + MAX_STEP + 0.3, ahead.Z), Vector3.new(0, -(MAX_STEP + 0.6), 0), params)
	if not top or top.Normal.Y < 0.95 or not top.Instance.CanCollide then return end
	local rise = top.Position.Y - footY
	if rise < MIN_STEP or rise > MAX_STEP then return end
	-- 2) ruang kepala cukup?
	local headTop = root.Position.Y + root.Size.Y / 2 + 1.6
	if workspace:Raycast(root.Position, Vector3.new(0, headTop - root.Position.Y + rise, 0), params) then return end
	last = os.clock()
	root.CFrame = root.CFrame + Vector3.new(0, rise + 0.05, 0) + dir * 0.25
	root.AssemblyLinearVelocity = Vector3.new(root.AssemblyLinearVelocity.X, 0, root.AssemblyLinearVelocity.Z)
end)
