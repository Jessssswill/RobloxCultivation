-- ModuleScript: ReplicatedStorage.IceComboFX
-- Ice effects of the Sky Sword's basic attack, rebuilt from the Blender preview (tools/asset-scripts/IceCombo/fx.py).
-- Client only, drawn by every client for every attacker (SwordFX.Spawn hands over to this module when Element = Ice).
--  * slash sheets: meshes baked along the real path of the blade (ReplicatedStorage.IceSlashAssets). One mesh at a time is
--    visible: 5-9 steps while the blade travels, then three stages of the sheet breaking up. No Neon plates per frame.
--  * the body and the effects share one clock (SwordCombo.Clock), so hit-stop holds both.
-- Tiers: 3 = everything, 2 = fewer pieces and no depth sheet, 1 = sheet + impact only.
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Anim = require(RS:WaitForChild("IceComboAnim"))
local FX, MESH = Anim.FX, Anim.MESH
if not game:IsLoaded() then game.Loaded:Wait() end
local assets = RS:FindFirstChild("IceSlashAssets")
local pack = RS:FindFirstChild("FrozenDomainAssets") -- crystals and particle textures shared with skill V

local M = { Ready = assets ~= nil } -- without the meshes SwordFX falls back to its own slash

local TURN = CFrame.Angles(0, math.pi, 0) -- Roblox turned every mesh 180 degrees on import
local ICE, WHITE = Color3.fromRGB(150, 210, 255), Color3.fromRGB(235, 250, 255)
local TEX = {
	glow = "rbxassetid://107392445124888", star = "rbxassetid://89312170203971", puff = "rbxassetid://110726256021385",
	flake = "rbxassetid://93447765392061", ring = "rbxassetid://120638941464407",
}
local FROST = assets and assets:GetAttribute("frost_sweep")
local HIP_HEIGHT = 2.193 -- of the rig the motion was made for (SwordCombo.LegScale)

local function NS(...)
	local k = {}
	for _, p in { ... } do table.insert(k, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0)) end
	return NumberSequence.new(k)
end
local NR = NumberRange.new
-- Streaks are a round glow pulled long along its flight. With VelocityParallel the flight runs along the WIDTH of the picture,
-- so the squash has to be negative; positive draws bars across the flight (tested in Studio, 2026-12-24).
local STREAK = NumberSequence.new(-1.7)
local V3 = Vector3.new
local function flat(v) return v * V3(1, 0, 1) end
local function bare(p)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	return p
end
local function ease(t) t = math.clamp(t, 0, 1) return t * t * (3 - 2 * t) end

local home -- workspace folder for everything that stays around (pooled meshes)
local function getHome()
	if not (home and home.Parent) then
		home = Instance.new("Folder")
		home.Name = "IceComboFX"
		home.Parent = workspace
	end
	return home
end

-- ---------------------------------------------------------------- where things go
-- The ground point under the root, facing like the root, with the step the body has already taken removed: the origin the
-- meshes and points in IceComboAnim were baked from. First value: raised by however much longer this body's legs are, for
-- everything that belongs to the blade. Second value: the floor itself.
local function originOf(root, hum, clip, t, legs)
	local up = root.Size.Y / 2 + hum.HipHeight
	local _, yaw = root.CFrame:ToEulerAnglesYXZ()
	local floor = CFrame.new(root.Position - V3(0, up, 0)) * CFrame.Angles(0, yaw, 0) * CFrame.new(0, 0, clip.bake.root(t) * legs)
	local _, drop = clip.bake.joint("LT", clip.contact[1])
	local blade = floor + V3(0, (legs - 1) * (HIP_HEIGHT + drop), 0)
	local lean = require(RS.SwordCombo).Lean(root.Parent, clip) -- attacking on the run: follow the real chest
	if lean then blade = root.CFrame * lean * root.CFrame:Inverse() * blade end
	return blade, floor
end

local Monsters
-- the enemy this hit is about to land on: nearest one in front, or all around for the spin. Same reach as SwordComboServer.
function M.Target(root, clip)
	Monsters = Monsters or workspace:FindFirstChild("Monsters")
	if not (Monsters and root) then return nil end
	local best, bestD
	for _, m in Monsters:GetChildren() do -- not every descendant: this runs four times per hit
		local h = m:FindFirstChildOfClass("Humanoid")
		if h and h.Health > 0 then
			local r = h.RootPart or m:FindFirstChild("HumanoidRootPart")
			if r then
				local rel = root.CFrame:PointToObjectSpace(r.Position)
				local half = math.max(r.Size.X, r.Size.Z) / 2
				local reach, side = clip.aoe and 7.5 or clip.heavy and 9.5 or 7.5, clip.aoe and 7.5 or clip.heavy and 5.5 or 4
				local inside = math.abs(rel.X) < side + half and math.abs(rel.Y) < 3.5 + r.Size.Y / 2
					and -rel.Z < reach + half and (clip.aoe and rel.Z < reach + half or rel.Z < half)
				local d = flat(rel).Magnitude
				if inside and (not bestD or d < bestD) then best, bestD = r, d end
			end
		end
	end
	return best
end

-- ---------------------------------------------------------------- moving pieces (one loop for all of them)
local live, loop = {}, nil
local clk = 0 -- effect time; follows the debug attribute SwordComboTimeScale, so slow motion slows body and effects alike
-- A connection dies with the script that made it, and the sword's script is destroyed when its owner respawns. So a script
-- that lives as long as the player (SwordComboRemote) starts the loop; anything else only starts it when it is not running.
function M.Start(own)
	if loop and loop.Connected and not own then return end
	if loop then loop:Disconnect() end
	loop = RunService.RenderStepped:Connect(function(dt)
		if #live == 0 then return end
		clk += dt * (workspace:GetAttribute("SwordComboTimeScale") or 1)
		for i = #live, 1, -1 do
			local e = live[i]
			local a = clk - e.at
			if a >= e.life then
				live[i] = live[#live]
				live[#live] = nil
				if e.done then e.done() end
			elseif a >= 0 then
				e.step(a, a / e.life)
			end
		end
	end)
end
local function track(life, step, done) -- step(age, 0..1) every frame
	table.insert(live, { at = clk, life = life, step = step, done = done })
	M.Start()
end

-- A sheet whose picture is not there yet is drawn as a solid, blinding white slab. So: nothing until the pictures are
-- downloaded (ready), then plain Neon, and the glowing surface only once it has been on screen for a while (glowing).
-- The engine loads the pictures of a SurfaceAppearance on its own path and does not report when they are in.
local ready, glowing = false, false
local glowOf = {} -- [part] = its SurfaceAppearance, taken off while not glowing

local free = {} -- [name] = { parked parts }
local function take(name)
	if name ~= "Shard" and not ready then return nil end
	local list = free[name]
	local p = list and table.remove(list)
	if not (p and p.Parent) then
		local src = name == "Shard" and pack and pack:FindFirstChild("Shard") or assets and assets:FindFirstChild(name)
		if not src then return nil end
		p = bare(src:Clone())
		p.Name = name
		p.Transparency = 1
		glowOf[p] = p:FindFirstChild("Glow")
		p.Destroying:Once(function() glowOf[p] = nil end)
		p.Parent = getHome()
	end
	local g = glowOf[p]
	if g and (g.Parent ~= nil) ~= glowing or g and p:GetAttribute("Lit") == nil then
		g.Parent = glowing and p or nil
		p.Material = glowing and Enum.Material.SmoothPlastic or Enum.Material.Neon
		p:SetAttribute("Lit", glowing)
	end
	return p
end
local function give(p)
	if not p.Parent then return end
	p.Transparency = 1
	free[p.Name] = free[p.Name] or {}
	table.insert(free[p.Name], p)
end

-- one ice crystal: long axis along `dir`, `len` studs long
local function crystal(p, pos, dir, len, wide, spin)
	len = math.max(len, 0.02)
	p.Size = V3(0.309 * wide, len, 0.247 * wide)
	local side = math.abs(dir.Y) > 0.95 and Vector3.xAxis or Vector3.yAxis
	p.CFrame = CFrame.lookAt(pos, pos + dir, side) * CFrame.Angles(-math.pi / 2, 0, 0) * CFrame.Angles(0, spin, 0)
end

local function chips(pos, n, vel, spread, g, small, big)
	for _ = 1, n do
		local p = take("Shard")
		if not p then return end
		local v = vel * (0.3 + math.random() * 0.9) + V3(math.random() - 0.5, math.random() - 0.3, math.random() - 0.5) * spread
		local size, spin = small + math.random() * (big - small), (math.random() - 0.5) * 26
		local axis = Random.new():NextUnitVector()
		local floor = pos.Y - 6
		p.Transparency = 0
		track(0.3 + math.random() * 0.35, function(a, q)
			local e = (1 - math.exp(-1.6 * a)) / 1.6
			local at = pos + v * e - V3(0, g * 0.5 * a * a, 0)
			local s = size * (1 - q ^ 4)
			crystal(p, V3(at.X, math.max(at.Y, floor), at.Z), (CFrame.fromAxisAngle(axis, a * spin) * CFrame.Angles(spin, spin * 2, 0)).UpVector, s, s * 0.9, a * spin)
		end, function() give(p) end)
	end
end

-- flat picture in the world (both sides)
local function plate(f, tex, cf, size, life, glow, step)
	local p = bare(Instance.new("Part"))
	p.Transparency = 1
	p.Size = V3(size, size, 0.05)
	p.CFrame = cf
	local ds = {}
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local d = Instance.new("Decal")
		d.Texture, d.Face, d.Color3 = tex, face, glow
		d.Parent = p
		table.insert(ds, d)
	end
	p.Parent = f
	track(life, function(a, q)
		local s, tr, c = step(a, q)
		p.Size = V3(s, s, 0.05)
		if c then p.CFrame = c end
		for _, d in ds do d.Transparency = tr end
	end, function() p:Destroy() end)
end

-- ---------------------------------------------------------------- slash sheets
local function headAt(h, t)
	local n = #h.head
	local f = math.clamp((t - h.t0) / (h.t1 - h.t0), 0, 1) * (n - 1)
	local i = math.min(math.floor(f), n - 2)
	return h.head[i + 1] + (h.head[i + 2] - h.head[i + 1]) * (f - i)
end

local function put(p, name, full, O, swell, tr)
	-- grows around the middle of the finished sheet, so the steps stay on the same path
	local c, size = MESH[name][1], MESH[name][2]
	p.Size = size * swell
	p.CFrame = O * CFrame.new(full + (c - full) * swell) * TURN
	p.Transparency = tr
end

-- the sheet of hit `i`; delay = how far it runs behind the blade (0..1 of the path), scale/dim for the depth copy
local function sheet(i, origin, clock, delay, scale, dim)
	local h = FX[i]
	local pre = "Slash" .. i .. "_"
	local full = MESH[pre .. "B1"][1]
	local shown, shownName
	local function show(name)
		if shownName == name then return shown end
		if shown then give(shown) end
		shown, shownName = take(name), name
		return shown
	end
	local endAt
	local O
	track(1.2, function()
		local t = clock()
		if not endAt then
			if t and t < h.t0 then return end
			local head = t and headAt(h, t) - delay or 1
			if not t or t >= h.t1 then endAt = clk end
			if t or not O then O = origin(t or h.t1) end -- moves with the body until the cut is done, then stays in the world
			if head <= 0.02 and not endAt then return end
			local name = pre .. math.clamp(math.ceil(head * h.steps - 0.35), 1, h.steps)
			local p = show(name)
			if p then put(p, name, full, O, scale, dim) end
			return
		end
		local a = clk - endAt
		if a > 0.27 then
			if shown then give(shown) shown = nil shownName = "" end
			return
		end
		local stage = a < 0.035 and h.steps or a < 0.085 and "B1" or a < 0.15 and "B2" or "B3"
		local name = pre .. stage
		local p = shownName ~= "" and show(name)
		if p then put(p, name, full, O, scale * (1 + 0.05 * ease(a / 0.25)), dim + (1 - dim) * ease((a - 0.17) / 0.1)) end
	end, function() if shown then give(shown) end end)
end

-- cold light points and small chips left on the edge, let go as the blade passes
local function edgeDust(f, i, origin, clock, tier)
	local h = FX[i]
	local host = bare(Instance.new("Part"))
	host.Transparency, host.Size = 1, V3(0.2, 0.2, 0.2)
	host.Parent = f
	local list = {}
	for n, e in h.edge do
		if tier == 3 or n % 2 == 0 then
			local att = Instance.new("Attachment")
			att.CFrame = CFrame.lookAt(e[2], e[2] + e[3]) * CFrame.Angles(-math.pi / 2, 0, 0) -- particles leave along +Y
			att.Parent = host
			local g = Instance.new("ParticleEmitter")
			g.Enabled, g.LightInfluence, g.LightEmission, g.Texture = false, 0, 1, TEX.glow
			g.Color, g.Brightness = ColorSequence.new(WHITE, ICE), 2
			g.Size = NS({ 0, 0.2, 0.08 }, { 1, 0 })
			g.Lifetime, g.Speed, g.SpreadAngle = NR(0.25, 0.7), NR(1, 7), Vector2.new(25, 25)
			g.Drag, g.Acceleration = 3.5, V3(0, -2.5, 0)
			g.Parent = att
			local c = g:Clone()
			c.Squash, c.Orientation, c.Size = STREAK, Enum.ParticleOrientation.VelocityParallel, NS({ 0, 0.3, 0.1 }, { 1, 0.06 })
			c.Speed, c.Acceleration, c.Drag, c.Lifetime = NR(3, 11), V3(0, -16, 0), 2.2, NR(0.25, 0.5)
			c.Parent = att
			table.insert(list, { u = e[1], g = g, c = c, n = tier == 3 and 4 or tier == 2 and 5 or 3 })
		end
	end
	track(0.8, function()
		local t = clock()
		local O = origin(t or h.t1)
		host.CFrame = O
		local head = t and (t < h.t0 and -1 or headAt(h, t)) or 1
		for _, e in list do
			if not e.done and head >= e.u then
				e.done = true
				e.g:Emit(e.n)
				if tier > 1 then e.c:Emit(2) end
			end
		end
	end)
end

-- ---------------------------------------------------------------- the thrust
-- blades of ice that shoot past the attacker on both sides and overhead and meet in the target. The lance itself runs along
-- the line of sight, so behind the attacker's back it is hardly seen: these are what the player sees of the thrust.
local function volley(from, dir, tier)
	local face = CFrame.lookAt(from, from + dir)
	local meet = from + dir * 8.5
	local n = ({ 2, 4, 6 })[tier]
	for j = 1, n do
		local p = take("Spear_1")
		if not p then return end
		local ang = 0.08 + (math.pi - 0.16) * (j - 1) / (n - 1) -- from the right, over the head, to the left; none below the hip
		local a0 = face * V3(math.cos(ang) * 3.1, math.sin(ang) * 2.3 + 0.9, 1.2)
		local way = (meet - a0).Unit
		local late = 0.014 * math.abs(j - (n + 1) / 2)
		local s = MESH.Spear_1[2]
		track(0.35 + late, function(a)
			a -= late
			if a < 0 then return end
			local front = 14 * (1 - math.exp(-(a + 0.01) / 0.045))
			local back = 13 * ease((a - 0.09) / 0.22)
			local L = math.max(front - back, 0.2)
			local w = 1.5 * (1 - 0.6 * ease((a - 0.08) / 0.2))
			p.Size = V3(s.X * w, s.Y * w, L)
			local mid = a0 + way * (back + L / 2)
			p.CFrame = CFrame.lookAt(mid, mid + way) * TURN
			p.Transparency = math.max(0.02, ease((a - 0.25) / 0.1))
		end, function() give(p) end)
	end
end

local function spear(f, origin, clock, tier, lib)
	local h = FX[4]
	local started, O, shown, coat, shownName
	local rings
	local function park()
		if shown then give(shown) end
		if coat then give(coat) end
		shown, coat = nil, nil
	end
	track(1, function()
		local t = clock()
		if not started then
			if t and t < h.t0 then return end
			if not t then started = -1 return end -- cut off before the thrust came out
			started = clk
		end
		if started < 0 then return end
		local a = clk - started
		if t and a < 0.06 or not O then O = origin(t or h.t0) end
		local at = O * CFrame.new(h.grip)
		local dir = O:VectorToWorldSpace(h.dir)
		if not rings then
			rings = true
			volley(at.Position, dir, tier)
			for j, r in { { 0.02, 5, 0.8, 4.2 }, { 0, 1.6, 0.5, 2.4 }, { 0.06, 9.5, 0.8, 5.4 } } do
				if j <= tier then
					task.delay(r[1] + 0.02, function()
						plate(f, TEX.ring, CFrame.lookAt(at.Position + dir * r[2], at.Position + dir * 20), r[3] * 2, 0.28, Color3.new(1.8, 2.6, 3.2), function(_, q)
							local z = r[3] + (r[4] - r[3]) * (1 - (1 - q) ^ 3)
							return z * 2, 1 - 0.95 * (1 - q) ^ 1.2, CFrame.lookAt(at.Position + dir * (r[2] + 1.6 * q), at.Position + dir * 20)
						end)
					end)
				end
			end
			-- lines of speed: seen from behind they fan out from the target
			lib.burst(f, CFrame.lookAt(at.Position + dir, at.Position + dir * 9) * CFrame.Angles(-math.pi / 2, 0, 0), ({ 5, 9, 14 })[tier], {
				Texture = TEX.glow, Color = ColorSequence.new(WHITE, ICE), LightEmission = 1, Brightness = 3,
				Orientation = Enum.ParticleOrientation.VelocityParallel, Size = NS({ 0, 0.8 }, { 1, 0.4 }), Squash = STREAK,
				Transparency = NS({ 0, 0.2 }, { 1, 1 }), Speed = NR(34, 60), SpreadAngle = Vector2.new(24, 24), Lifetime = NR(0.12, 0.22) })
			lib.burst(f, CFrame.lookAt(at.Position + dir * 3, at.Position + dir * 9) * CFrame.Angles(-math.pi / 2, 0, 0), ({ 10, 20, 32 })[tier], {
				Texture = TEX.glow, Color = ColorSequence.new(WHITE), LightEmission = 1, Brightness = 2, Size = NS({ 0, 0.2, 0.08 }, { 1, 0 }),
				Speed = NR(8, 28), SpreadAngle = Vector2.new(22, 22), Drag = 3.2, Lifetime = NR(0.2, 0.55) })
		end
		if a >= 0.3 then
			park()
			return
		end
		local name = "Spear_" .. (a < 0.1 and 1 or a < 0.16 and 2 or a < 0.23 and 3 or 4)
		if name ~= shownName then
			park()
			shown, coat, shownName = take(name), tier > 1 and take(name) or nil, name
		end
		if shown then
			-- the front shoots out, then the back end follows it: the lance goes through, it does not stand there and fade
			local front = 17 * (1 - math.exp(-(a + 0.012) / 0.026))
			local back = 14 * ease((a - 0.09) / 0.2)
			local L = math.max(front - back, 0.3)
			local w = 3.8 * (1 - 0.6 * ease((a - 0.06) / 0.22))
			local s = MESH[name][2]
			shown.Size = V3(s.X * w, s.Y * w, L)
			local mid = at.Position + dir * (0.9 + back + L / 2)
			shown.CFrame = CFrame.lookAt(mid, mid + dir) * TURN
			-- never fully 0: an opaque part ignores the clear areas of its texture and turns into a solid blue slab
			shown.Transparency = math.max(0.02, ease((a - 0.22) / 0.08))
			if coat then -- a second, slightly bigger copy: one alone is too faint against the night
				coat.Size, coat.CFrame = shown.Size * 1.006, shown.CFrame
				coat.Transparency = math.max(0.15, shown.Transparency)
			end
		end
	end, park)
end

-- the thrust comes out behind whoever was run through: a flash of frost and ice splinters flying on along the thrust.
-- Nothing grows from or lands on the ground: in tall grass, or on a low monster, that reads as ice popping up at random
-- (will, 2026-12-24).
local function pierce(f, at, look, tier, lib)
	local face = CFrame.lookAt(at, at + look)
	plate(f, FROST or TEX.ring, face * CFrame.new(0, 0, 0.6), 1, 0.24, Color3.new(2.2, 2.2, 2.2), function(a, q)
		return 8.5 * (1 - math.exp(-(a + 0.01) / 0.03)), ease((q - 0.25) / 0.75), face * CFrame.new(0, 0, 0.6 - 1.6 * q) * CFrame.Angles(0, 0, 0.3 + q * 0.25)
	end)
	for _ = 1, ({ 7, 13, 20 })[tier] do
		local p = take("Shard")
		if not p then break end
		local a0, o = -0.35 + math.random() * (math.pi + 0.7), 0.45 + 0.6 * math.random()
		local side = V3(math.sin(o) * math.cos(a0), math.sin(o) * math.sin(a0), -math.cos(o))
		local dir = face:VectorToWorldSpace(side).Unit
		local from = at + face:VectorToWorldSpace(V3(side.X, side.Y, 0)) * 0.8
		local far, len, spin = 3.5 + math.random() * 6, 1.4 + math.random() * 1.9, math.random() * 6
		p.Transparency = 0
		track(0.22 + math.random() * 0.16, function(a, q)
			local s = (1 - math.exp(-(a + 0.008) / 0.02)) * (1 - q ^ 3)
			crystal(p, from + dir * far * (1 - math.exp(-a / 0.09)), dir, len * s, 1.3 * s, spin)
		end, function() give(p) end)
	end
	lib.burst(f, CFrame.lookAt(at, at + look) * CFrame.Angles(-math.pi / 2, 0, 0), ({ 3, 5, 8 })[tier], { Texture = TEX.puff, Color = ColorSequence.new(WHITE, ICE), LightEmission = 0.4,
		Size = NS({ 0, 0.8 }, { 1, 3 }), Transparency = NS({ 0, 0.6 }, { 1, 1 }), Speed = NR(8, 26), SpreadAngle = Vector2.new(16, 16), Drag = 6,
		Rotation = NR(0, 360), Lifetime = NR(0.25, 0.5) })
end

-- ---------------------------------------------------------------- one-off bursts
local function snow(f, pos, n, speed, lib) -- a low puff of snow under a foot
	if n < 1 then return end
	lib.burst(f, CFrame.new(pos), n, { Texture = TEX.puff, Color = ColorSequence.new(WHITE, ICE), LightEmission = 0.3, Size = NS({ 0, 0.7 }, { 1, 2 }),
		Transparency = NS({ 0, 0.7 }, { 0.3, 0.75 }, { 1, 1 }), Speed = NR(speed * 0.6, speed * 1.3), SpreadAngle = Vector2.new(82, 82), Drag = 4,
		Rotation = NR(0, 360), RotSpeed = NR(-50, 50), Lifetime = NR(0.35, 0.7) })
end

local function impact(f, pos, cut, i, tier, lib)
	local heavy = i == 4
	lib.burst(f, CFrame.new(pos), 1, { Texture = TEX.star, Color = ColorSequence.new(WHITE), LightEmission = 1, Brightness = 3, ZOffset = 1.5,
		Size = NS({ 0, heavy and 2.2 or 1.4 }, { 0.25, heavy and 3 or 1.9 }, { 1, heavy and 1.3 or 0.8 }), Transparency = NS({ 0, 0 }, { 0.6, 0.35 }, { 1, 1 }),
		Rotation = NR(({ 28, -23, 11, 0 })[i]), Lifetime = NR(0.16) })
	local along = CFrame.lookAt(pos, pos + cut, math.abs(cut.Y) > 0.95 and Vector3.xAxis or Vector3.yAxis) * CFrame.Angles(-math.pi / 2, 0, 0)
	if not heavy then -- a thin line of light across the target, the way the blade went
		for _, s in { 0, math.pi } do
			lib.burst(f, along * CFrame.Angles(s, 0, 0) * CFrame.new(0, 0.9, 0), 1, { Texture = TEX.glow, Squash = STREAK, Color = ColorSequence.new(WHITE), LightEmission = 1,
				Brightness = 3, ZOffset = 1, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NR(4), Size = NS({ 0, 0.6 }, { 0.4, 1.5 }, { 1, 1.6 }),
				Transparency = NS({ 0, 0 }, { 1, 1 }), Lifetime = NR(0.16) })
		end
	end
	local n = ({ 10, 10, 14, 24 })[i] * ({ 0.35, 0.65, 1 })[tier]
	chips(pos, math.floor(n), cut * (heavy and 14 or 9), heavy and 16 or 9, 26, 0.18, heavy and 0.75 or 0.5)
	lib.burst(f, along, math.floor(n * 1.6), { Texture = TEX.glow, Color = ColorSequence.new(WHITE, ICE), LightEmission = 1, Brightness = 2,
		Size = NS({ 0, 0.24, 0.1 }, { 1, 0 }), Speed = NR(3, 20), SpreadAngle = Vector2.new(45, 45), Drag = 4, Acceleration = V3(0, -8, 0), Lifetime = NR(0.18, 0.5) })
	lib.burst(f, along, ({ 2, 3, 5 })[tier], { Texture = TEX.puff, Color = ColorSequence.new(WHITE, ICE), LightEmission = 0.4, Size = NS({ 0, 1.2 }, { 1, 2.8 }),
		Transparency = NS({ 0, 0.75 }, { 1, 1 }), Speed = NR(0.5, 3), SpreadAngle = Vector2.new(60, 60), Drag = 2.5, Rotation = NR(0, 360), Lifetime = NR(0.35, 0.7) })
	if tier == 3 then
		lib.burst(f, CFrame.new(pos), 3, { Texture = TEX.flake, Color = ColorSequence.new(WHITE), LightEmission = 0.8, Size = NS({ 0, 0.45, 0.1 }, { 1, 0.3 }),
			Transparency = NS({ 0, 0.2 }, { 1, 1 }), Speed = NR(1, 3), SpreadAngle = Vector2.new(180, 180), Drag = 2, Acceleration = V3(0, -3, 0),
			Rotation = NR(0, 360), RotSpeed = NR(-170, 170), Lifetime = NR(0.5, 0.95) })
	end
end

-- a glint at the tip of the blade: the still beat before the thrust, and the blade held before the face after hit 3
local function glint(tool)
	local tip = tool and tool:FindFirstChild("BladeTip", true)
	if not (tip and tip:IsA("Attachment")) then return end
	local e = Instance.new("ParticleEmitter")
	e.Enabled, e.LightInfluence, e.LightEmission, e.Brightness, e.LockedToPart = false, 0, 1, 3, true
	e.Texture, e.Speed, e.Lifetime, e.Color = TEX.star, NR(0), NR(0.18), ColorSequence.new(WHITE)
	e.Size, e.Transparency, e.ZOffset = NS({ 0, 0.3 }, { 0.4, 2.6 }, { 1, 0.4 }), NS({ 0, 0 }, { 0.7, 0.2 }, { 1, 1 }), 1
	e.Parent = tip
	e:Emit(1)
	Debris:AddItem(e, 0.5)
end

-- things that happen at a moment of the clip: { time, function(f, floor, tier, lib, tool) }
local function step(x, fwd, n, speed)
	return function(f, O, tier, lib) snow(f, O * V3(x, 0.15, -fwd), math.floor(n * ({ 0.4, 0.7, 1 })[tier] + 0.5), speed, lib) end
end
local BEATS = {
	{ { 0.3, step(0.66, 1.7, 4, 2.4) } },
	{ { 0.198, step(-0.55, 1.35, 4, 2) } },
	{ { 0.387, step(0.1, 0.7, 12, 6) },
		{ 1.02, function(_, _, _, _, tool) glint(tool) end } },
	{ { 0.195, function(_, _, _, _, tool) glint(tool) end }, { 0.353, step(-0.6, -0.9, 6, 4) }, { 0.418, step(0.42, 2.5, 7, 3.4) } },
}

local function beats(f, i, origin, clock, tier, lib, tool)
	local list = table.clone(BEATS[i])
	track(1.6, function()
		local t = clock()
		if not t then table.clear(list) return end
		for n = #list, 1, -1 do
			local b = list[n]
			if t >= b[1] then
				table.remove(list, n)
				local _, floor = origin(t)
				b[2](f, floor, tier, lib, tool)
			end
		end
	end)
end

-- ---------------------------------------------------------------- entry point (called by SwordFX.Spawn)
function M.Spawn(char, tool, clip, phase, tier, lib)
	local root, hum = char:FindFirstChild("HumanoidRootPart"), char:FindFirstChildOfClass("Humanoid")
	if not (root and hum and assets) then return end
	local SwordCombo = require(RS.SwordCombo)
	local i = clip.fx.ice
	local h = FX[i]
	local legs = SwordCombo.LegScale(char)
	local function origin(t) return originOf(root, hum, clip, t, legs) end
	if phase == "Swing" then
		local f = lib.folder()
		local function clock() return root.Parent and SwordCombo.Clock(char, clip) end
		if i < 4 then
			sheet(i, origin, clock, 0, 1, 0.02)
			if tier > 1 and i < 3 then sheet(i, origin, clock, 0, 1.006, 0.15) end -- seen at a flat angle: a second coat, or it looks thin
			if tier == 3 then sheet(i, origin, clock, 0.1, 0.93, 0.62) end
			edgeDust(f, i, origin, clock, tier)
		else
			spear(f, origin, clock, tier, lib)
		end
		beats(f, i, origin, clock, tier, lib, tool)
	elseif phase == "Contact" then
		local f = lib.folder()
		local O = origin(clip.contact[1])
		local target = M.Target(root, clip)
		local cut = O:VectorToWorldSpace(h.cut).Unit
		local look = flat(root.CFrame.LookVector).Unit
		local pos
		if target then
			-- on the near side of the enemy, at the height the blade passes
			local to = flat(target.Position - root.Position)
			local dir = to.Magnitude > 0.1 and to.Unit or look
			local d = math.max(to.Magnitude - math.max(target.Size.X, target.Size.Z) * 0.5, 0.8)
			local y = math.clamp(O.Y + h.height, target.Position.Y - target.Size.Y, target.Position.Y + target.Size.Y)
			pos = V3(root.Position.X, y, root.Position.Z) + dir * d
			impact(f, pos, i == 4 and look or cut, i, tier, lib)
		end
		if i == 4 and target then pierce(f, pos + look * math.max(target.Size.X, target.Size.Z), look, tier, lib) end
		-- shake only when the hit lands; no white flash (will, 2026-12-22: it reads as a flashbang)
		if target then lib.feel(char, i == 4 and 0.9 or 0.35, i == 4, true) end
	end
end

-- textures and meshes must be in memory before the first swing, or the first sheets come out blank
if assets then
	task.spawn(function()
		local list = { assets }
		local function picture(id) -- as a Decal: the bare id of frost_sweep reports Failure, the same id on a Decal loads
			local d = Instance.new("Decal")
			d.Texture = id
			table.insert(list, d)
		end
		for _, id in TEX do picture(id) end
		if FROST then picture(FROST) end
		for _ = 1, 5 do -- a failed download is tried again
			pcall(function() ContentProvider:PreloadAsync(list) end)
			ready = true
			for _, id in { assets:GetAttribute("slash_ice"), assets:GetAttribute("thrust_ice") } do
				ready = ready and ContentProvider:GetAssetFetchStatus(id) == Enum.AssetFetchStatus.Success
			end
			if ready then break end
			task.wait(3)
		end
		if not ready then return end
		for name in MESH do
			local p = take(name)
			if p then
				p.CFrame = CFrame.new(0, 2000, 0)
				give(p)
			end
		end
		-- a downloaded picture only reaches the graphics card once something draws it: draw one of each with the glowing surface
		-- (as good as invisible) in front of the camera. They stay for good, tiny, so the pictures are never thrown out again.
		local warm = {}
		for j, name in { "Slash1_B1", "Spear_1" } do
			local p = bare(assets[name]:Clone())
			local s = MESH[name][2]
			p.Name, p.Transparency = "Warm", 0.98
			p.Size = s * (6 / math.max(s.X, s.Y, s.Z))
			if p:FindFirstChild("Glow") then p.Glow.EmissiveStrength = 0 end
			p.Parent = getHome()
			warm[p] = j
		end
		RunService:BindToRenderStep("IceComboWarm", Enum.RenderPriority.Camera.Value + 1, function()
			for p, j in warm do
				p.CFrame = workspace.CurrentCamera.CFrame * CFrame.new(j * 8 - 12, 0, -14) * CFrame.Angles(0.9, 0.6, 0)
			end
		end)
		task.wait(10)
		local late = os.clock() + 30
		while ContentProvider.RequestQueueSize > 0 and os.clock() < late do task.wait(0.25) end
		glowing = true
		for p in warm do p.Size *= 0.05 end
	end)
end

return M
