-- Pilar Kesembilan: awan tribulasi berputar, kilat merayap di dalam awan, ukiran berdenyut seperti jantung raksasa.
local CS = game:GetService("CollectionService")
local RS = game:GetService("RunService")
local base = {}
local function track(p) base[p] = p.CFrame end
for _, p in CS:GetTagged("PillarCloud") do track(p) end
CS:GetInstanceAddedSignal("PillarCloud"):Connect(track)
CS:GetInstanceRemovedSignal("PillarCloud"):Connect(function(p) base[p] = nil end)
local t = 0
RS.RenderStepped:Connect(function(dt)
	t += dt
	for p, cf in base do
		if p.Parent then p.CFrame = cf * CFrame.Angles(0, t * (p:GetAttribute("Spin") or 0.01), 0) end
	end
	local beat = math.max(math.sin(t * 2.6) ^ 16, math.sin(t * 2.6 - 0.55) ^ 16 * 0.7)    -- dug-dug, jeda
	for _, l in CS:GetTagged("PillarPulse") do l.Brightness = 0.6 + 3.2 * beat end
	for _, r in CS:GetTagged("PillarRune") do r.Transparency = 0.55 - 0.45 * beat end
end)
local rnd = Random.new()
local function bolt(origin, radius)
	local a, d = rnd:NextNumber(0, math.pi * 2), rnd:NextNumber(0.15, 1) * radius
	local p = origin + Vector3.new(math.cos(a) * d, rnd:NextNumber(-20, 20), math.sin(a) * d)
	local dir = Vector3.new(rnd:NextNumber(-1, 1), rnd:NextNumber(-0.15, 0.05), rnd:NextNumber(-1, 1)).Unit
	local f = Instance.new("Folder")
	f.Name = "Bolt"
	for i = 1, rnd:NextInteger(5, 9) do
		local q = p + dir * rnd:NextNumber(25, 60) + Vector3.new(rnd:NextNumber(-12, 12), rnd:NextNumber(-10, 6), rnd:NextNumber(-12, 12))
		local s = Instance.new("Part")
		s.Anchored, s.CanCollide, s.CanQuery, s.CanTouch, s.CastShadow = true, false, false, false, false
		s.Material, s.Color = Enum.Material.Neon, Color3.fromRGB(215, 230, 255)
		s.Size = Vector3.new(0.6, 0.6, (q - p).Magnitude)
		s.CFrame = CFrame.lookAt((p + q) / 2, q)
		s.Parent = f
		if i == 1 then
			local l = Instance.new("PointLight")
			l.Range, l.Brightness, l.Color = 60, 10, Color3.fromRGB(200, 220, 255)
			l.Parent = s
		end
		p = q
	end
	f.Parent = workspace
	task.delay(0.09, function() f:Destroy() end)
end
while true do
	task.wait(rnd:NextNumber(2.5, 7))
	for _, o in CS:GetTagged("PillarStorm") do
		if o.Parent then
			bolt(o.Position, o:GetAttribute("Radius") or 500)
			if rnd:NextNumber() < 0.4 then task.wait(0.12) bolt(o.Position, o:GetAttribute("Radius") or 500) end
		end
	end
end
