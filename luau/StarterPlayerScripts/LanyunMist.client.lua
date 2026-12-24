-- Kabut lapisan Sekte Lanyun bergeser pelan. Hanya berjalan kalau pemain dekat.
local RunService = game:GetService("RunService")
local player = game:GetService("Players").LocalPlayer
local hub = workspace:WaitForChild("AzureSectHub")
local fx = hub:WaitForChild("Effects")
local tex, t = {}, 0
local function scan()
	table.clear(tex)
	for _, p in fx:GetChildren() do
		if p.Name == "MistSheet" then
			for _, x in p:GetChildren() do
				if x:IsA("Texture") then table.insert(tex, {x, p:GetAttribute("Speed") or 1.5}) end
			end
		end
	end
end
scan()
fx.ChildAdded:Connect(function() task.defer(scan) end)
while true do
	local dt = task.wait(0.1)
	local c = player.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if r and r.Position.X > 900 and r.Position.X < 3300 and r.Position.Z > -900 and r.Position.Z < 900 then
		t += dt
		for _, e in tex do
			e[1].OffsetStudsU = t * e[2]
			e[1].OffsetStudsV = t * e[2] * 0.4
		end
	end
end
