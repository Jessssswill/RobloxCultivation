-- Pilar Kesembilan: portal Lembah Duanyun <-> dataran garam; jatuh dari pulau = kembali ke titik datang.
local Players = game:GetService("Players")
local folder = workspace:WaitForChild("NinthPillarPortals")
local function send(plr, pos)
	local c = plr.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if not r or not pos then return end
	pcall(function() plr:RequestStreamAroundAsync(pos) end)
	c:PivotTo(CFrame.new(pos))
	r.AssemblyLinearVelocity = Vector3.zero
end
local function hook(name, attr)
	local m = folder:FindFirstChild(name)
	if not m then warn("[NinthPillarPortals] portal hilang: " .. name) return end
	m:WaitForChild("Pad"):WaitForChild("ProximityPrompt").Triggered:Connect(function(plr) send(plr, folder:GetAttribute(attr)) end)
end
hook("ToDuanyun", "DuanyunArrive")
hook("ToNinthPillar", "PillarArrive")
while true do
	local lo, hi = folder:GetAttribute("IslandMin"), folder:GetAttribute("IslandMax")
	for _, plr in Players:GetPlayers() do
		local c = plr.Character
		local r = c and c:FindFirstChild("HumanoidRootPart")
		local h = c and c:FindFirstChildOfClass("Humanoid")
		if r and h and h.Health > 0 then
			local p = r.Position
			if p.X > lo.X and p.X < hi.X and p.Z > lo.Z and p.Z < hi.Z and p.Y < hi.Y and p.Y > hi.Y - 800 then
				h:TakeDamage(10)
				send(plr, folder:GetAttribute("PillarArrive"))
			end
		end
	end
	task.wait(0.3)
end
