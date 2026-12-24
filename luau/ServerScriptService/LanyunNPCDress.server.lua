-- Baju untuk NPC utama Sekte Lanyun (World.NPCs): tadinya boneka polos. Memakai pakaian katalog yang sama dengan warga kota.
local A = Enum.AccessoryType
local LOOK = {
	["Elder Yun"] = {clothes = {{12388431541, A.DressSkirt}}, hair = 94197433224962, skin = Color3.fromRGB(226, 182, 148), height = 0.98},
	["Senior Brother Hao"] = {clothes = {{79303524577143, A.Shirt}}, hair = 94197433224962, skin = Color3.fromRGB(234, 192, 160), height = 1.02},
	["Merchant Lin"] = {clothes = {{91359280176800, A.Jacket}}, hair = 12168270604, hat = 91662445445572, skin = Color3.fromRGB(214, 168, 132), height = 1},
}
local npcs = workspace:WaitForChild("World"):WaitForChild("NPCs")
for name, l in LOOK do
	task.spawn(function()
		local m = npcs:WaitForChild(name, 20)
		local h = m and m:FindFirstChildOfClass("Humanoid")
		if not h then return end
		local d = Instance.new("HumanoidDescription")
		d.HeadColor, d.LeftArmColor, d.RightArmColor, d.TorsoColor = l.skin, l.skin, l.skin, l.skin
		d.LeftLegColor, d.RightLegColor = Color3.fromRGB(58, 48, 40), Color3.fromRGB(58, 48, 40)
		local acc = {}
		for i, c in l.clothes do table.insert(acc, {AssetId = c[1], AccessoryType = c[2], IsLayered = true, Order = i}) end
		d:SetAccessories(acc, true)
		d.HairAccessory = tostring(l.hair)
		if l.hat then d.HatAccessory = tostring(l.hat) end
		d.HeightScale = l.height
		local ok, err = pcall(function() h:ApplyDescription(d) end)
		if not ok then warn("[LanyunNPCDress] " .. name .. ": " .. tostring(err)) end
		local hrp = m:FindFirstChild("HumanoidRootPart")
		if hrp and hrp.Anchored then
			local r = RaycastParams.new()
			r.FilterType = Enum.RaycastFilterType.Exclude
			r.FilterDescendantsInstances = {m}
			r.RespectCanCollide = true
			local hit = workspace:Raycast(hrp.Position + Vector3.new(0, 2, 0), Vector3.new(0, -30, 0), r)
			if hit then
				local c, s = m:GetBoundingBox()
				m:PivotTo(m:GetPivot() + Vector3.new(0, hit.Position.Y + s.Y / 2 - c.Y, 0))
			end
		end
	end)
end
