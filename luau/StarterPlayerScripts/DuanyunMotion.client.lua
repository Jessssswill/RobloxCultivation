-- Gerak & suasana Lembah Duanyun (Tahap 9, 2026-11-12). HANYA di klien dan HANYA dekat pemain (aturan Will):
--   perahu bergoyang pelan, lampu lentera berkedip halus, kabut partikel di ngarai & Lembah Tersembunyi,
--   kawanan burung melingkar, kelopak gugur dari pohon emas/maple/bunga, partikel yang jauh dimatikan (hemat HP).
-- Semua benda buatan skrip ini hanya ada di klien (folder workspace.DuanyunGerakLokal); server tidak berubah.
-- Sumber: duanyun_valley/DuanyunMotion.lua (dipasang ke StarterPlayerScripts.DuanyunMotion).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local root = workspace:WaitForChild("LembahDuanyun", 120)
if not root then return end

local REGION = {x0 = 2300, x1 = 4800, z0 = -2620, z1 = -680}
local PETAL_TEX = "rbxassetid://83546418140161"     -- tekstur kelopak PetalPlaza Heaven Palace (tanpa upload)
local noise, sin, cos, pi = math.noise, math.sin, math.cos, math.pi
local V = Vector3.new

local fx = Instance.new("Folder")
fx.Name = "DuanyunGerakLokal"
fx.Parent = workspace

local function myPos()
	local c = player.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	return r and r.Position
end
local function inRegion(p) return p.X > REGION.x0 and p.X < REGION.x1 and p.Z > REGION.z0 and p.Z < REGION.z1 end
local function lpart(props)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in props do p[k] = v end
	return p
end

-- ---------- daftar calon (ikut streaming: DescendantAdded/Removing) ----------
local boats, lights, emitters, trees = {}, {}, {}, {}
local function isBoat(m) return m:IsA("Model") and m.Name:sub(1, 6) == "Perahu" end
local function isTree(m)
	if not m:IsA("Model") then return false end
	local n = m.Name
	return n:sub(1, 9) == "PohonEmas" or n:sub(1, 10) == "PohonMaple" or n == "PohonHalaman"
end
local function consider(d)
	if d:IsA("PointLight") then
		lights[d] = lights[d] or {base = d.Brightness, ph = math.random() * 100}
	elseif d:IsA("ParticleEmitter") then
		emitters[d] = emitters[d] or {on = d.Enabled}
	elseif isBoat(d) then
		boats[d] = boats[d] or {base = d:GetPivot(), rel = {}, ph = math.random() * 10}
	elseif isTree(d) then
		trees[d] = trees[d] or {ph = math.random() * 10}
	end
end
for _, d in root:GetDescendants() do consider(d) end
root.DescendantAdded:Connect(consider)
root.DescendantRemoving:Connect(function(d)
	lights[d], emitters[d], boats[d] = nil, nil, nil
	if trees[d] then
		if trees[d].em then trees[d].em:Destroy() end
		trees[d] = nil
	end
end)

-- ---------- kabut lembah: lembaran bertekstur, hanya dibuat dekat pemain ----------
local MISTS = {
	-- {x, y, z, panjang, lebar, sudut derajat, kecepatan}
	{3110, 8.5, -1122, 260, 70, -21.6, 1.2},    -- ngarai barat (di bawah dek jalan papan y 12.5)
	{3355, 12.5, -1197, 255, 70, -12.4, 1.0},   -- ngarai di bawah Desa Tebing
	{3600, 16.5, -1236, 240, 64, -4.8, 0.9},    -- ngarai timur
	{3200, -12, -1988, 270, 90, 9.6, 0.8},      -- Lembah Tersembunyi barat (di atas kepala, terlihat dari teras pandang)
	{3465, -12, -1990, 280, 90, -10.5, 0.8},    -- Lembah Tersembunyi (penginapan)
}
for _, m in MISTS do m.live = nil end
local function makeMist(m)
	-- kabut partikel lembut (lembaran datar bertepi tegas tampak seperti kaca di ngarai sempit)
	local p = lpart({Name = "KabutLembah", Size = V(m[4], 2, m[5] * 0.6), Transparency = 1,
		CFrame = CFrame.new(m[1], m[2], m[3]) * CFrame.Angles(0, math.rad(m[6]), 0)})
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Rate = 2.6 * m[4] / 260
	e.Lifetime = NumberRange.new(10, 15)
	e.Speed = NumberRange.new(0.2, 0.8)
	e.SpreadAngle = Vector2.new(180, 20)
	e.Acceleration = V(0, 0.05, 0)
	e.Drag = 0.3
	e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 14), NumberSequenceKeypoint.new(1, 26)})
	e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.84), NumberSequenceKeypoint.new(0.75, 0.86), NumberSequenceKeypoint.new(1, 1)})
	e.Color = ColorSequence.new(Color3.fromRGB(234, 240, 236))
	e.LightInfluence = 0.85
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-6, 6)
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Parent = p
	p.Parent = fx
	return {part = p, em = e}
end

-- ---------- kawanan burung: tubuh + 2 sayap mengepak, melingkar di atas ngarai/kota/lembah ----------
local FLOCKS = {
	{3180, 150, -1120, 70, 6},
	{4040, 175, -1260, 90, 7},
	{3420, 70, -1990, 60, 5},
	{2700, 360, -1150, 80, 5},
}
local BIRD_COL = Color3.fromRGB(38, 38, 42)
local function makeFlock(f)
	local birds = {}
	for i = 1, f[5] do
		local body = lpart({Name = "Burung", Size = V(0.45, 0.32, 1.3), Color = BIRD_COL, Material = Enum.Material.SmoothPlastic})
		local wl = lpart({Name = "SayapKiri", Size = V(2.1, 0.08, 0.7), Color = BIRD_COL, Material = Enum.Material.SmoothPlastic})
		local wr = lpart({Name = "SayapKanan", Size = V(2.1, 0.08, 0.7), Color = BIRD_COL, Material = Enum.Material.SmoothPlastic})
		body.Parent, wl.Parent, wr.Parent = fx, fx, fx
		birds[i] = {body = body, wl = wl, wr = wr, a0 = (i / f[5]) * 2 * pi + math.random() * 0.5,
			r = f[4] * (0.7 + 0.5 * math.random()), h = (math.random() - 0.5) * 18, w = 0.18 + 0.08 * math.random(),
			ph = math.random() * 10, dir = (i % 3 == 0) and -1 or 1}
	end
	return birds
end

-- ---------- kelopak gugur: emitter di tajuk pohon emas/maple/bunga dekat pemain ----------
local function petalFor(tree)
	local ok, cf, sz = pcall(function() return tree:GetBoundingBox() end)
	if not ok then return nil end
	local col = Color3.fromRGB(236, 188, 96)
	if tree.Name:find("Maple") then col = Color3.fromRGB(214, 96, 52) elseif tree.Name == "PohonHalaman" then col = Color3.fromRGB(244, 196, 214) end
	local p = lpart({Name = "KelopakGugur", Size = V(sz.X * 0.7, 1, sz.Z * 0.7), Transparency = 1, CFrame = CFrame.new(cf.Position + V(0, sz.Y * 0.15, 0))})
	local e = Instance.new("ParticleEmitter")
	e.Texture = PETAL_TEX
	e.Rate = 2.2
	e.Lifetime = NumberRange.new(6, 9)
	e.Speed = NumberRange.new(0.3, 1.2)
	e.SpreadAngle = Vector2.new(80, 80)
	e.Acceleration = V(0.6, -1.1, 0.3)
	e.Drag = 0.6
	e.Size = NumberSequence.new(0.35)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-90, 90)
	e.Color = ColorSequence.new(col)
	e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0.1), NumberSequenceKeypoint.new(0.85, 0.2), NumberSequenceKeypoint.new(1, 1)})
	e.LightInfluence = 0.8
	e.EmissionDirection = Enum.NormalId.Bottom
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Parent = p
	p.Parent = fx
	return p
end

-- ---------- pemindaian jarak (tiap 1 detik) ----------
local activeBoats, activeLights, flockLive = {}, {}, {}
local R_BOAT, R_LIGHT, R_EMIT, R_TREE, R_MIST, R_FLOCK = 230, 130, 260, 120, 650, 520
local function scan(pos)
	table.clear(activeBoats)
	for m, b in boats do
		if m.Parent and (b.base.Position - pos).Magnitude < R_BOAT then table.insert(activeBoats, {m, b}) end
	end
	table.clear(activeLights)
	for l, s in lights do
		local p = l.Parent
		if p and p:IsA("BasePart") then
			if (p.Position - pos).Magnitude < R_LIGHT then table.insert(activeLights, {l, s}) else l.Brightness = s.base end
		end
	end
	for e, s in emitters do
		local p = e.Parent
		if p and p:IsA("BasePart") and s.on then e.Enabled = (p.Position - pos).Magnitude < R_EMIT end
	end
	for t, s in trees do
		local ok, pv = pcall(function() return t:GetPivot().Position end)
		local near = ok and (pv - pos).Magnitude < R_TREE
		if near and not s.em then s.em = petalFor(t)
		elseif not near and s.em then s.em:Destroy() s.em = nil end
	end
	for _, m in MISTS do
		local near = (V(m[1], m[2], m[3]) - pos).Magnitude < R_MIST
		if near and not m.live then m.live = makeMist(m)
		elseif not near and m.live then m.live.part:Destroy() m.live = nil end
	end
	for i, f in FLOCKS do
		local near = (V(f[1], f[2], f[3]) - pos).Magnitude < R_FLOCK
		if near and not flockLive[i] then flockLive[i] = makeFlock(f)
		elseif not near and flockLive[i] then
			for _, b in flockLive[i] do b.body:Destroy() b.wl:Destroy() b.wr:Destroy() end
			flockLive[i] = nil
		end
	end
end
local function clearAll()
	for _, m in MISTS do if m.live then m.live.part:Destroy() m.live = nil end end
	for i, fl in flockLive do for _, b in fl do b.body:Destroy() b.wl:Destroy() b.wr:Destroy() end flockLive[i] = nil end
	for _, s in trees do if s.em then s.em:Destroy() s.em = nil end end
	for e, s in emitters do if e.Parent then e.Enabled = s.on end end
	for l, s in lights do l.Brightness = s.base end
	table.clear(activeBoats) table.clear(activeLights)
end

-- ---------- langkah per frame ----------
local t, acc, wasIn = 0, 1, false
RunService.Heartbeat:Connect(function(dt)
	t += dt
	acc += dt
	local pos = myPos()
	if acc >= 1 then
		acc = 0
		local isIn = pos and inRegion(pos)
		if isIn then scan(pos) elseif wasIn then clearAll() end
		wasIn = isIn
	end
	if not wasIn then return end
	-- perahu: naik-turun & oleng kecil (setiap part disimpan posisinya relatif pada pivot asal -> aman untuk streaming)
	for _, e in activeBoats do
		local m, b = e[1], e[2]
		local bob = CFrame.new(0, 0.16 * sin(t * 1.25 + b.ph), 0) * CFrame.Angles(0.018 * sin(t * 0.9 + b.ph * 1.7), 0, 0.03 * sin(t * 1.1 + b.ph))
		local target = b.base * bob
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				local rel = b.rel[p]
				if not rel then rel = b.base:ToObjectSpace(p.CFrame) b.rel[p] = rel end
				p.CFrame = target * rel
			end
		end
	end
	-- lampu: kedip halus api lilin
	for _, e in activeLights do
		local l, s = e[1], e[2]
		l.Brightness = s.base * (0.86 + 0.14 * noise(t * 2.3, s.ph, 0.5) + 0.05 * sin(t * 11 + s.ph))
	end
	-- burung: melingkar, naik-turun, mengepak lalu melayang
	for i, fl in flockLive do
		local f = FLOCKS[i]
		for _, b in fl do
			local a = b.a0 + b.dir * b.w * t
			local x, z = f[1] + b.r * cos(a), f[3] + b.r * sin(a)
			local y = f[2] + b.h + 5 * sin(t * 0.4 + b.ph)
			local tx, tz = -sin(a) * b.dir, cos(a) * b.dir
			local cf = CFrame.lookAt(V(x, y, z), V(x + tx, y, z + tz)) * CFrame.Angles(0, 0, -0.35 * b.dir)
			local glide = noise(t * 0.25, b.ph, 1.3) > 0.1
			local flap = glide and 0.08 * sin(t * 2 + b.ph) or 0.65 * sin(t * 9 + b.ph)
			b.body.CFrame = cf
			b.wl.CFrame = cf * CFrame.new(-0.22, 0, 0) * CFrame.Angles(0, 0, flap) * CFrame.new(-1.05, 0, 0)
			b.wr.CFrame = cf * CFrame.new(0.22, 0, 0) * CFrame.Angles(0, 0, -flap) * CFrame.new(1.05, 0, 0)
		end
	end
end)
