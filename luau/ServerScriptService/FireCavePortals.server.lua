-- Gua Api Yanmu: portal Kerajaan Iblis <-> pelataran mulut gua; magma melukai & mengembalikan pemain.
local Players = game:GetService("Players")
local folder = workspace:WaitForChild("FireCavePortals")
local function send(plr, pos)
	local c = plr.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if not r then return end
	pcall(function() plr:RequestStreamAroundAsync(pos) end)
	c:PivotTo(CFrame.new(pos) * CFrame.Angles(0, math.pi, 0))
	r.AssemblyLinearVelocity = Vector3.zero
end
local function hook(name, attr)
	local pad = folder:WaitForChild(name):WaitForChild("Pad")
	pad:WaitForChild("ProximityPrompt").Triggered:Connect(function(plr) send(plr, folder:GetAttribute(attr)) end)
end
hook("ToFireCave", "CaveArrive")
hook("ToDemonRealm", "RealmArrive")
local pools = {}
for s in string.gmatch(folder:GetAttribute("Pools") or "", "[^;]+") do
	local x, z, r, y = string.match(s, "([^,]+),([^,]+),([^,]+),([^,]+)")
	table.insert(pools, {tonumber(x), tonumber(z), tonumber(r), tonumber(y)})
end
local function within(p, lo, hi)
	return p.X > math.min(lo.X, hi.X) and p.X < math.max(lo.X, hi.X) and p.Y > math.min(lo.Y, hi.Y) and p.Y < math.max(lo.Y, hi.Y)
		and p.Z > math.min(lo.Z, hi.Z) and p.Z < math.max(lo.Z, hi.Z)
end
while true do
	local rlo, rhi = folder:GetAttribute("RiverMin"), folder:GetAttribute("RiverMax")
	local ilo, ihi = folder:GetAttribute("IslandMin"), folder:GetAttribute("IslandMax")
	for _, plr in Players:GetPlayers() do
		local c = plr.Character
		local r = c and c:FindFirstChild("HumanoidRootPart")
		local h = c and c:FindFirstChildOfClass("Humanoid")
		if r and h and h.Health > 0 then
			local p = r.Position
			if within(p, rlo, rhi) then                                    -- tercebur sungai magma
				h:TakeDamage(35)
				send(plr, folder:GetAttribute("SafeArrive"))
			elseif p.X > ilo.X and p.X < ihi.X and p.Z > ilo.Z and p.Z < ihi.Z and p.Y < ihi.Y and p.Y > ihi.Y - 800 then
				h:TakeDamage(10)                                            -- jatuh dari pulau
				send(plr, folder:GetAttribute("CaveArrive"))
			else
				for _, q in pools do                                        -- menginjak kolam magma kecil
					if (Vector2.new(p.X, p.Z) - Vector2.new(q[1], q[2])).Magnitude < q[3] and p.Y < q[4] + 4 and p.Y > q[4] - 12 then
						h:TakeDamage(8)
						break
					end
				end
			end
		end
	end
	task.wait(0.3)
end
