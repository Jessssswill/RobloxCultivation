-- Rakit badan ServerStorage.Monsters.SpiritWolf biar bisa dianimasiin src/client/beast. Jalanin sekali di Edit (Command Bar).
-- HumanoidRootPart tetap jadi kotak tabrakan dan hitbox (ukuran sama, nggak kelihatan). Badan yang kelihatan jadi part "Body"
-- dengan sendi sendiri, kaki dipecah dua ruas + telapak, moncong dipecah jadi atas + rahang, telinga dapat sendi.
local m = game:GetService("ServerStorage").Monsters.SpiritWolf
assert(not m:FindFirstChild("Body"), "udah dirakit")
local root, head = m.HumanoidRootPart, m.Head
local FUR, DARK = root.Color, m.Leg1.Color
local NOSE, FANG = Color3.fromRGB(38, 42, 54), Color3.fromRGB(240, 244, 250)

local function part(name, size, cf, color, class)
	local p = Instance.new(class or "Part")
	p.Name, p.Size, p.CFrame, p.Color = name, size, root.CFrame * cf, color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.CanCollide, p.CanTouch, p.Massless = false, false, true
	p.Parent = m
	return p
end
local function weld(a, b)
	local w = Instance.new("WeldConstraint")
	w.Part0, w.Part1, w.Parent = a, b, b
end
-- sendi di titik `at` (ruang root), dua part tetap di tempatnya
local function joint(name, a, b, at)
	local j = Instance.new("Motor6D")
	local w = root.CFrame * at
	j.Name, j.Part0, j.Part1 = name, a, b
	j.C0, j.C1 = a.CFrame:ToObjectSpace(w), b.CFrame:ToObjectSpace(w)
	j.Parent = a
	return j
end
local function drop(p)
	for _, d in p:GetDescendants() do if d:IsA("WeldConstraint") then d:Destroy() end end
	p:Destroy()
end

-- badan
local body = part("Body", root.Size, CFrame.new(), FUR)
body.CastShadow = true
root.Transparency = 1
joint("Body", root, body, CFrame.new())
for _, n in { "Neck", "Tail" } do
	local j = root[n]
	j.Part0, j.Parent = body, body
end
for _, d in m.Mane:GetChildren() do if d:IsA("WeldConstraint") then d.Part0 = body end end
for _, d in root:GetChildren() do if d:IsA("WeldConstraint") and d.Part1 == m.Mane then d.Part0 = body; d.Parent = m.Mane end end
part("Chest", Vector3.new(2, 1.5, 1.5), CFrame.new(0, -0.5, -1.75), DARK)
weld(body, m.Chest)

-- kaki: 1-2 depan, 3-4 belakang
for i = 1, 4 do
	local old, front = m["Leg" .. i], i <= 2
	local x, z = (i % 2 == 1) and -0.86 or 0.86, front and -1.75 or 1.8
	root["Hip" .. i]:Destroy()
	drop(old)
	local up = part("Thigh" .. i, front and Vector3.new(0.78, 1.35, 0.95) or Vector3.new(0.86, 1.5, 1.35), CFrame.new(x, -1.05, z), FUR)
	local lo = part("Shin" .. i, Vector3.new(0.56, 1.05, 0.58), CFrame.new(x, -2.1, z), DARK)
	local paw = part("Foot" .. i, Vector3.new(0.7, 0.3, 0.98), CFrame.new(x, -2.6, z - 0.16), DARK)
	joint("Hip" .. i, body, up, CFrame.new(x, -0.725, z))
	joint("Knee" .. i, up, lo, CFrame.new(x, -1.7, z))
	joint("Paw" .. i, lo, paw, CFrame.new(x, -2.62, z))
end

-- moncong, rahang, taring, hidung
drop(m.Snout)
local snout = part("Snout", Vector3.new(1.04, 0.5, 1.15), CFrame.new(0, 0.63, -4.45), DARK)
weld(head, snout)
local nose = part("Nose", Vector3.new(0.42, 0.26, 0.2), CFrame.new(0, 0.78, -5.05), NOSE)
weld(head, nose)
local jaw = part("Jaw", Vector3.new(0.84, 0.24, 1.2), CFrame.new(0, 0.24, -4.3), DARK)
joint("Jaw", head, jaw, CFrame.new(0, 0.32, -3.8))
for _, s in { -1, 1 } do
	local up = part("Fang", Vector3.new(0.13, 0.32, 0.15), CFrame.new(0.4 * s, 0.28, -4.86), FANG)
	weld(head, up)
	local lo = part("Fang", Vector3.new(0.11, 0.24, 0.12), CFrame.new(0.3 * s, 0.42, -4.76), FANG)
	weld(jaw, lo)
end

-- telinga
local left
for _, e in m:GetChildren() do
	if e.Name == "Ear" then
		for _, d in e:GetDescendants() do if d:IsA("WeldConstraint") then d:Destroy() end end
		for _, d in head:GetChildren() do if d:IsA("WeldConstraint") and d.Part1 == e then d:Destroy() end end
		local at = root.CFrame:PointToObjectSpace(e.Position)
		e.Material = Enum.Material.SmoothPlastic
		e.Name = at.X < 0 and "EarL" or "EarR"
		joint(e.Name, head, e, CFrame.new(at.X, at.Y - 0.45, at.Z))
	end
end

m.Humanoid.RequiresNeck = false
return "ok " .. #m:GetDescendants()
