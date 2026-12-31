-- Pasang mesh serigala hutan ke ServerStorage.Monsters.SpiritWolf. Jalanin di Edit (Command Bar), aman diulang.
-- Sebelumnya: insert model 101435655870390 (hasil upload SpiritWolf.fbx) ke workspace, kasih nama "SpiritWolfImport".
-- Skala dan arah hasil impor nggak bisa dipegang, jadi dua-duanya dihitung dari posisi tulangnya.
-- Yang nggak disentuh: HumanoidRootPart (kotak tabrakan + hitbox), Humanoid, MonsterAI, attribute.
local COLOR, NORMAL, GLOW = 73211093152952, 136460997758880, 94882415726905
local GLOW_STRENGTH = 2.2

local t = game:GetService("ServerStorage").Monsters.SpiritWolf
local src = assert(workspace:FindFirstChild("SpiritWolfImport"), "model impornya belum ada")
assert(COLOR > 0 and NORMAL > 0 and GLOW > 0, "nomor tekstur belum diisi")
local root, head = t.HumanoidRootPart, t.Head

local function find(name)
	for _, d in src:GetDescendants() do if d:IsA("MeshPart") and d.Name:find(name, 1, true) == 1 then return d end end
	error("nggak ketemu " .. name)
end
local mesh, eyeL, eyeR = find("Wolf"), find("EyeL"), find("EyeR")

-- impor lewat Open Cloud naruh tulangnya di RootPart; pindahin ke mesh-nya biar ikut ke mana pun mesh itu dipasang
local top = mesh:FindFirstChild("Root")
if not top then
	top = assert(src:FindFirstChild("Root", true), "tulangnya nggak ada")
	local at = mesh.CFrame:ToObjectSpace(top.Parent.CFrame) * top.CFrame
	top.Parent = mesh
	top.CFrame = at
end

-- posisi tulang di ruang mesh
local function bones()
	local at = {}
	local function walk(p, cf)
		for _, b in p:GetChildren() do
			if b:IsA("Bone") then at[b.Name] = (cf * b.CFrame).Position; walk(b, cf * b.CFrame) end
		end
	end
	walk(mesh, CFrame.new())
	return at
end
-- posisi yang seharusnya di ruang root (tools/asset-scripts/SpiritWolf/rangka.py: x dibalik, tinggi dikurang 2.75)
local WANT = { Neck = Vector3.new(0, 0.75, -2.30), Tail3 = Vector3.new(0, 0.01, 4.20), Hip1 = Vector3.new(-0.62, 0, -1.66), Hip2 = Vector3.new(0.62, 0, -1.66), Jaw = Vector3.new(0, 0.67, -3.25), Paw3 = Vector3.new(-0.66, -2.35, 1.87) }
local at = bones()
for n in WANT do assert(at[n], "tulang nggak ada: " .. n) end
src:ScaleTo(src:GetScale() * (WANT.Neck - WANT.Tail3).Magnitude / (at.Neck - at.Tail3).Magnitude)
at = bones()
local function frame(p)
	local z = (p.Tail3 - p.Neck).Unit
	local y = z:Cross(p.Hip2 - p.Hip1).Unit
	return CFrame.fromMatrix(p.Neck, y:Cross(z), y, z)
end
local hold = frame(WANT) * frame(at):Inverse()
local worst = 0
for n, p in WANT do worst = math.max(worst, (hold * at[n] - p).Magnitude) end
assert(worst < 0.03, "tulangnya nggak pas, meleset " .. worst)

-- badan lama dilepas
for _, d in t:GetChildren() do if d:IsA("BasePart") and d ~= root and d ~= head then d:Destroy() end end
for _, p in { root, head } do for _, d in p:GetChildren() do if d:IsA("JointInstance") or d:IsA("WeldConstraint") then d:Destroy() end end end
local function weld(a, b, c0, name)
	local w = Instance.new("Weld")
	w.Name, w.Part0, w.Part1, w.C0, w.Parent = name, a, b, c0, b
end
local function dress(p, name)
	p = p:Clone()
	for _, d in p:GetChildren() do if d:IsA("JointInstance") or d:IsA("SurfaceAppearance") then d:Destroy() end end
	p.Name, p.Anchored, p.Massless, p.CanCollide, p.CanTouch = name, false, true, false, false
	p.Parent = t
	return p
end

-- kepala nggak kelihatan: tempat nempel mata, gerak bareng tulang Neck
head.Transparency, head.CastShadow = 1, false
local rest = CFrame.new(0, 0.83, -3.16)
local neck = Instance.new("Motor6D")
neck.Name, neck.Part0, neck.Part1 = "Neck", root, head
neck.C0 = CFrame.new(WANT.Neck)
neck.C1 = rest:Inverse() * neck.C0
neck.Parent = root

local wolf = dress(mesh, "Wolf")
wolf.CFrame = root.CFrame * hold
weld(root, wolf, hold, "Hold")
wolf.Color = Color3.new(1, 1, 1)
wolf.Material = Enum.Material.SmoothPlastic
pcall(function() wolf.CollisionFidelity = Enum.CollisionFidelity.Box end)
wolf.TextureID = "rbxassetid://" .. COLOR -- cadangan kalau SurfaceAppearance-nya gagal dimuat
local sa = Instance.new("SurfaceAppearance")
sa.Name = "Fur"
sa.ColorMap, sa.NormalMap = "rbxassetid://" .. COLOR, "rbxassetid://" .. NORMAL
sa.EmissiveMaskContent = Content.fromUri("rbxassetid://" .. GLOW)
sa.EmissiveStrength = GLOW_STRENGTH
sa.Parent = wolf

for _, e in { eyeL, eyeR } do
	local eye = dress(e, "Eye")
	for _, d in eye:GetChildren() do d:Destroy() end
	eye.TextureID = ""
	eye.Material, eye.Color, eye.CastShadow, eye.CanQuery = Enum.Material.Neon, Color3.fromRGB(110, 230, 255), false, false
	local inRoot = hold * mesh.CFrame:ToObjectSpace(e.CFrame)
	eye.CFrame = root.CFrame * inRoot
	weld(head, eye, rest:ToObjectSpace(inRoot), "Hold")
end
head.CFrame = root.CFrame * rest
game:GetService("ChangeHistoryService"):SetWaypoint("Serigala hutan: mesh baru")
return string.format("ok, meleset %.4f, ukuran %s, anak %d", worst, tostring(wolf.Size), #t:GetDescendants())
