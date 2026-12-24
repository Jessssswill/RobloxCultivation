-- Command Bar, mode Edit. Pasang warna Sky Sword yang cahayanya udah dilukis (SkySword_v10_ColorLit.png), SESUDAH gambarnya di-upload atas izin will.
-- Sword berubah dari MeshPart jadi Part + SpecialMesh: cuma SpecialMesh yang bisa diterangin (VertexColor > 1), jadi di map senja pun
-- putih dan ukirannya kebaca kayak di Blender. WeaponScale, SwordFX, dan WeaponSkillClient udah ngerti bentuk ini (24 Des 2026).
local TEX = "rbxassetid://105288504407262"
local BRIGHT = Vector3.new(1.7, 1.65, 1.5)
local MESH_SIZE = Vector3.new(113.67672729, 601.68737793, 30.21669769) -- MeshSize rbxassetid://89431082305253
-- Udah dijalanin 24 Des 2026 di StarterPack, ServerStorage.Weapons, dan WeaponRack. Simpan buat kalau pedangnya dipasang ulang.

local function convert(holder)
	local old = holder:FindFirstChild("Sword")
	if not (old and old:IsA("MeshPart")) then return false end
	local s = Instance.new("Part")
	s.Name, s.Size, s.CFrame = "Sword", old.Size, old.CFrame
	s.TopSurface, s.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for _, k in { "Anchored", "CanCollide", "CanQuery", "CanTouch", "CastShadow", "Massless", "Material", "Color", "Transparency", "Reflectance", "CollisionGroup" } do
		s[k] = old[k]
	end
	local m = Instance.new("SpecialMesh")
	m.Name, m.MeshType, m.MeshId, m.TextureId = "Skin", Enum.MeshType.FileMesh, old.MeshId, TEX
	m.Scale, m.VertexColor = old.Size / MESH_SIZE, BRIGHT
	m.Parent = s
	for _, w in holder:GetDescendants() do
		if w:IsA("JointInstance") or w:IsA("WeldConstraint") then
			if w.Part0 == old then w.Part0 = s end
			if w.Part1 == old then w.Part1 = s end
		end
	end
	for k, v in old:GetAttributes() do s:SetAttribute(k, v) end
	for _, c in old:GetChildren() do c.Parent = s end
	s.Parent = holder
	old:Destroy()
	holder.Tassel.TextureID = TEX -- rumbai tetap MeshPart (ada tulangnya)
	return true
end

for _, holder in { game.StarterPack["Sky Sword"], game.ServerStorage.Weapons["Sky Sword"], workspace.WeaponRack["Sky Sword"] } do
	print(holder:GetFullName(), convert(holder) and "jadi" or "dilewatin")
	if holder:IsDescendantOf(workspace) then holder.Sword.Skin.VertexColor = BRIGHT * 0.6 end -- rak: lampion nyorot langsung, 1,7 jadi silau
end
