-- Suasana Heaven Palace di klien: empat bangau terbang pelan mengitari istana, dan kain banner berkibar.
-- Hanya berjalan saat pemain berada di zona Heaven; posisi di server tidak berubah.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local HP = workspace:WaitForChild("HeavenPalace", 120)
if not HP then return end
local V2 = HP:WaitForChild("V2", 60)
if not V2 then return end
local cranes = V2:WaitForChild("Cranes", 60)
local banners = V2:WaitForChild("Banners", 60)
local CENTER = Vector3.new(2010, 0, 5900)
-- r jari-jari, y tinggi, w kecepatan sudut (rad/detik, tanda = arah putar), fase awal, ayunan naik-turun
local PATHS = {
	Fly1 = {r = 430, y = 2150, w = 0.020, phase = 0.0, bob = 6},
	Fly2 = {r = 470, y = 2195, w = -0.016, phase = 1.9, bob = 8},
	Fly4 = {r = 360, y = 2125, w = 0.023, phase = 3.6, bob = 5},
	Fly6 = {r = 680, y = 2250, w = -0.012, phase = 5.0, bob = 9},
}
local function inHeaven(p)
	return p.X >= 300 and p.X <= 4000 and p.Z >= 3200 and p.Z <= 8000
end

-- kain banner: tulang K<kolom>_<urutan> di bawah RootPart rig "Kain"; sumbu ayun = arah lebar kain
local cloths = {}
local function prep(m)
	local kain = m:FindFirstChild("Kain")
	local root = kain and kain:FindFirstChild("RootPart")
	if not root then return nil end
	local bones = {}
	local byName = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Bone") then
			d.Transform = CFrame.identity
			byName[d.Name] = d
		end
	end
	local l, r, top, bot = byName.K0_0, byName.K2_0, byName.K1_0, byName.K1_5
	if not (l and r and top and bot) then return nil end
	local width = (r.WorldPosition - l.WorldPosition).Unit
	local down = (bot.WorldPosition - top.WorldPosition).Unit
	for name, b in byName do
		local j, i = name:match("^K(%d)_(%d)$")
		if j then
			local wcf = b.WorldCFrame
			bones[#bones + 1] = {bone = b, i = tonumber(i), j = tonumber(j), as = wcf:VectorToObjectSpace(width), at = wcf:VectorToObjectSpace(down)}
		end
	end
	local p = top.WorldPosition
	return {bones = bones, pos = p, phase = (p.X * 0.013 + p.Z * 0.007) % (2 * math.pi)}
end
local function wave(c, t)
	for _, b in c.bones do
		local amp = 0.045 * (0.6 + 0.4 * b.i / 5)
		local sw = amp * math.sin(1.6 * t + c.phase - 0.7 * b.i + 0.5 * b.j)
		local tw = 0.035 * math.sin(2.1 * t + c.phase * 1.3 - 0.9 * b.i + 1.2 * b.j)
		b.bone.Transform = CFrame.fromAxisAngle(b.as, sw) * CFrame.fromAxisAngle(b.at, tw)
	end
end

local t = 0
RunService.Heartbeat:Connect(function(dt)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root or not inHeaven(root.Position) then return end
	t += dt
	if cranes then
		for name, s in PATHS do
			local m = cranes:FindFirstChild(name)
			if m and m:IsA("Model") then
				local a = s.phase + s.w * t
				local pos = CENTER + Vector3.new(math.cos(a) * s.r, s.y + math.sin(t * 0.35 + s.phase) * s.bob, math.sin(a) * s.r)
				local dir = Vector3.new(-math.sin(a), 0, math.cos(a)) * math.sign(s.w)
				-- miring ke arah pusat putaran
				local bank = -math.rad(9) * math.sign(s.w)
				m:PivotTo(CFrame.lookAt(pos, pos + dir) * CFrame.Angles(0, 0, bank))
			end
		end
	end
	if banners then
		local cam = workspace.CurrentCamera
		local cp = cam and cam.CFrame.Position or root.Position
		for _, m in banners:GetChildren() do
			local c = cloths[m]
			if c and (not c.bones[1] or not c.bones[1].bone.Parent) then
				c = nil
				cloths[m] = nil
			end
			if not c then
				c = prep(m)
				cloths[m] = c
			end
			if c and (c.pos - cp).Magnitude < 260 then wave(c, t) end
		end
	end
end)
