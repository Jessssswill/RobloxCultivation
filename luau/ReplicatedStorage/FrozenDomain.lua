-- ModuleScript: ReplicatedStorage.FrozenDomain  (client only)
-- The ice of the Sky Sword skill "Frozen Domain: Thousand Blades": crystals punch out of the ground around the kneeling
-- caster, a formation opens behind them, 12 ice swords ride the wheel, then everything shatters.
-- Shapes = ReplicatedStorage.FrozenDomainAssets (design: VFX/IceSkill/bloom_v4, layout matched in roblox_pack/studio_preview.luau).
-- Motion = the curves of the approved Blender preview (bloom_v3/frozen_domain_anim.py), same numbers, same time axis:
--   t = 0.20 sword lands, 0.48 halo opens, 0.60 swords come out, 0.95 wheel turns, 0.20 + hold = shatter.
-- Tiers from SwordFX: 3 = all, 2 = fewer lights and particles, 1 (phone) = no rim crystals, no trails, few particles.
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local M = {}
M.HIT, M.SPIN = 0.20, 0.95
local HC = CFrame.new(0, 8.3, -7.5) -- halo centre
local TURN = CFrame.Angles(0, math.pi, 0) -- Roblox turned every mesh 180 degrees on import
local TOP = CFrame.Angles(0, -math.pi / 2, 0) -- the Top face reads an image turned 90 degrees
local FADE = 1.7 -- seconds after the shatter until the last chip is gone

-- ---------------------------------------------------------------- curves (names as in the Blender script)
local function cl(x) return math.clamp(x, 0, 1) end
local function smooth(x) x = cl(x) return x * x * (3 - 2 * x) end
local function expo(x) return x >= 1 and 1 or 1 - 2 ^ (-10 * cl(x)) end
local function back(x, s) s = s or 1.9 x = cl(x) - 1 return 1 + (s + 1) * x ^ 3 + s * x * x end

local function bare(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	return p
end
local function seq(v) return NumberSequence.new(v) end
local function seqK(t) local k = {} for i, p in t do k[i] = NumberSequenceKeypoint.new(p[1], p[2]) end return NumberSequence.new(k) end

-- origin = ground point under the caster's root, caster faces its +Z (a character faces -Z: ground CFrame * Angles(0, pi, 0))
-- opts: origin, parent, tier 1-3, hold (seconds from landing to shatter), landedAt (os.clock of the landing)
-- returns a handle: setClose(bool) keeps things out of a close camera, stop() removes everything
function M.play(opts)
	local A = RS:FindFirstChild("FrozenDomainAssets")
	if not A then warn("FrozenDomain: FrozenDomainAssets missing, no ice drawn") return nil end
	local O, tier, hold = opts.origin, opts.tier or 3, opts.hold
	local BREAK = M.HIT + hold
	local folder = Instance.new("Model")
	folder.Name = "FrozenDomain"
	local rng = Random.new(4)
	local function tex(n) return A:GetAttribute(n) or "" end

	-- mesh scaled around the domain centre: k = sideways, ky = up
	local function mesh(name)
		local t = A:FindFirstChild(name)
		if not t then return nil end
		local p = bare(t:Clone())
		p.Transparency = 1
		p.Parent = folder
		return { part = p, size = p.Size, centre = p:GetAttribute("Centre") or Vector3.zero, sa = p:FindFirstChildOfClass("SurfaceAppearance") }
	end
	local function put(m, frame, k, ky)
		ky = ky or k
		local s = Vector3.new(math.max(k, 0.01), math.max(ky, 0.01), math.max(k, 0.01))
		m.part.Size = m.size * s
		m.part.CFrame = O * frame * CFrame.new(m.centre * s) * TURN
	end
	local function card(img, size, faces, bright, color, tr)
		local top = faces[1] == Enum.NormalId.Top
		local p = bare(Instance.new("Part"))
		p.Transparency = 1
		p.Parent = folder
		local ims = {}
		for _, f in faces do
			local g = Instance.new("SurfaceGui")
			g.Face, g.LightInfluence, g.Brightness = f, 0, bright
			g.SizingMode, g.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, tier == 1 and Vector2.new(512, 512) or Vector2.new(1024, 1024)
			g.Parent = p
			local im = Instance.new("ImageLabel")
			im.BackgroundTransparency, im.Size, im.Image = 1, UDim2.fromScale(1, 1), tex(img)
			im.ImageColor3, im.ImageTransparency = color or Color3.new(1, 1, 1), 1
			im.Parent = g
			table.insert(ims, im)
		end
		local c = { tr = tr or 0 }
		function c.set(cf, k, alpha)
			local s = math.max(0.05, size * k)
			p.Size = top and Vector3.new(s, 0.05, s) or Vector3.new(s, s, 0.05)
			p.CFrame = O * cf * (top and TOP or CFrame.identity)
			local v = 1 - (1 - c.tr) * cl(alpha)
			for _, im in ims do im.ImageTransparency = v end
		end
		return c
	end

	-- ===== ice: waves that start at the sword {mesh, delay, time}
	local crystals = {}
	for _, d in { { "Crystals_Inner", 0.10, 0.26 }, { "Crystals_Mid", 0.20, 0.26 }, { "Crystals_Low", 0.30, 0.26 }, { "Crystals_Rim", 0.45, 0.3 } } do
		if not (tier == 1 and d[1] == "Crystals_Rim") then
			local m = mesh(d[1])
			if m then m.delay, m.time = d[2], d[3]; table.insert(crystals, m) end
		end
	end
	local shells = {}
	for i = 1, tier do
		local m = mesh("Shatter_" .. i)
		if m then m.turn = (i - 2) * 0.35; table.insert(shells, m) end
	end
	local ribbons = {}
	for i = 1, tier == 1 and 1 or 3 do
		local m = mesh("QiRibbon_" .. i)
		if m then m.speed = 2.1 + i * 0.5; table.insert(ribbons, m) end
	end

	-- ===== line art
	local TOPF, BOTH, BACK = { Enum.NormalId.Top }, { Enum.NormalId.Back, Enum.NormalId.Front }, { Enum.NormalId.Back }
	local ground = card("ground_formation", 26, TOPF, 3)
	local cracks = tier >= 2 and card("ground_cracks", 34, TOPF, 1.6) or nil
	local halo = card("halo_formation", 14.6, BOTH, 3.4)
	local corona = tier >= 2 and card("corona", 21.1, BACK, 2.4, nil, 0.15) or nil
	local glow = card("glow", 34, BACK, 1, Color3.fromRGB(12, 62, 180), 0.35)

	-- ===== the 12 swords
	local swords = {}
	for i = 0, 11 do
		local m = mesh("HaloSword")
		if not m then break end
		m.part.Color = Color3.fromRGB(90, 160, 235) -- until the texture is there
		if m.sa then m.sa.EmissiveStrength = 0.9 end -- not higher, so the blue edge and the guard stay readable
		local big = i % 2 == 0
		m.k = 0.88 * (big and 1 or 0.815)
		m.r = 0.88 * (big and 5.6 or 5.3) + 1.5169 * m.k
		m.a0, m.delay = math.rad(30 * i + 15), 0.60 + i * 0.028
		if tier >= 2 then -- swept light behind the blade; its length follows the wheel speed by itself
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.Position, b.Position = Vector3.new(0, m.size.Y * m.k * 0.5, 0.5), Vector3.new(0, m.size.Y * m.k * 0.2, 0.5) -- behind the blades
			a.Parent, b.Parent = m.part, m.part
			local t = Instance.new("Trail")
			t.Attachment0, t.Attachment1 = a, b
			t.Color = ColorSequence.new(Color3.fromRGB(110, 200, 255), Color3.fromRGB(20, 90, 255))
			t.Transparency = seqK({ { 0, 0.8 }, { 1, 1 } })
			t.LightEmission, t.LightInfluence, t.Brightness, t.Lifetime, t.MinLength = 0.6, 0, 1, 0.09, 0.05
			t.FaceCamera, t.Enabled = false, false
			t.Parent = m.part
			m.trail = t
		end
		table.insert(swords, m)
	end

	-- ===== air: light pillars, snow, glitter, mist
	local air = bare(Instance.new("Part"))
	air.Name, air.Transparency, air.Size, air.CFrame = "Air", 1, Vector3.new(30, 12, 30), O * CFrame.new(0, 6.5, 0)
	air.Parent = folder
	local pillars = {}
	local n = tier == 3 and 16 or tier == 2 and 8 or 4
	for i = 1, n do
		local th, h = math.pi * 2 * (i - 0.5) / n, rng:NextNumber(5, 13)
		local p = Vector3.new(12.6 * math.cos(th), -6.4, 12.6 * math.sin(th))
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = p, p + Vector3.new(0, h, 0)
		a.Parent, b.Parent = air, air
		local e = Instance.new("Beam")
		e.Attachment0, e.Attachment1 = a, b
		e.Texture, e.TextureMode, e.TextureLength, e.TextureSpeed = tex("needle"), Enum.TextureMode.Stretch, 1, 0
		e.Width0, e.Width1, e.FaceCamera, e.Segments = 0.62, 0.62, true, 1
		e.Color = ColorSequence.new(Color3.fromRGB(130, 212, 255))
		e.LightEmission, e.LightInfluence, e.Brightness, e.Transparency = 1, 0, 2.2, seq(1)
		e.Parent = air
		table.insert(pillars, { beam = e, alpha = i % 3 == 1 and 0.45 or 0.8 })
	end
	local function emitter(props)
		local e = Instance.new("ParticleEmitter")
		e.Enabled, e.LightInfluence, e.LightEmission = false, 0, 1
		e.Shape, e.ShapeInOut = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeInOut.Outward
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		for k, v in props do e[k] = v end
		e.Parent = air
		return e
	end
	local NR = NumberRange.new
	local snow = emitter({ Texture = tex("snowflake"), Size = seqK({ { 0, 0.1 }, { 0.15, 0.8 }, { 1, 0.7 } }), Transparency = seqK({ { 0, 1 }, { 0.15, 0.05 }, { 0.8, 0.1 }, { 1, 1 } }),
		Lifetime = NR(1.4, 2.2), Speed = NR(0.4, 1.2), SpreadAngle = Vector2.new(180, 180), Rotation = NR(0, 360), RotSpeed = NR(-40, 40), Brightness = 1.6, Rate = 4 * tier })
	local dots = emitter({ Texture = tex("glow"), Size = seqK({ { 0, 0 }, { 0.2, 0.22 }, { 1, 0 } }), Transparency = seq(0),
		Lifetime = NR(0.9, 1.8), Speed = NR(0.5, 2), SpreadAngle = Vector2.new(180, 180), Brightness = 1.6, Rate = 24 * tier, Color = ColorSequence.new(Color3.fromRGB(215, 242, 255)) })
	local mist = emitter({ Texture = tex("puff"), Size = seqK({ { 0, 5 }, { 1, 9 } }), Transparency = seqK({ { 0, 1 }, { 0.3, 0.72 }, { 0.7, 0.78 }, { 1, 1 } }),
		Lifetime = NR(1.4, 2.2), Speed = NR(0.5, 1.5), SpreadAngle = Vector2.new(180, 20), Rotation = NR(-15, 15), LightEmission = 0.4, Brightness = 1,
		Color = ColorSequence.new(Color3.fromRGB(60, 120, 210)), Rate = 3 * tier, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ZOffset = -2 })
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = Color3.fromRGB(120, 200, 255), 45, 0, false
	light.Parent = air
	folder.Parent = opts.parent

	-- ===== one loop poses everything
	local handle, conn = {}, nil
	local close, wheel, last, emitOn, broken = false, 0, 0, false, false
	local function omega(t) -- degrees per second: eases in, cruises, winds up before the break
		if t < M.SPIN then return 0 end
		return (190 * smooth((t - M.SPIN) / 0.45) + 350 * smooth((t - BREAK + 0.95) / 0.75)) * (1 - smooth((t - BREAK + 0.15) / 0.05))
	end
	function handle.stop()
		if conn then conn:Disconnect(); conn = nil end
		folder:Destroy()
	end
	function handle.setClose(v)
		if v == close then return end
		close = v
		for _, m in ribbons do m.part.LocalTransparencyModifier = v and 1 or 0 end
		snow.Enabled = emitOn and not v
		if v then snow:Clear() end
	end
	function handle.pose(t)
		local b = t - BREAK
		local alive, out = b < 0, cl(b / 0.55)
		while last < t do -- fixed steps, so the wheel stands the same on every client
			local step = math.min(1 / 60, t - last)
			wheel += math.rad(omega(last)) * step
			last += step
		end
		local pre = smooth((t - BREAK + 0.35) / 0.35)
		-- ground
		local g, fade = expo((t - M.HIT) / 0.45), 1 - smooth((b - 0.15) / 0.8)
		local lit = t >= M.HIT and fade or 0
		ground.set(CFrame.new(0, 0.10, 0) * CFrame.Angles(0, (1 - g) * -1.2, 0), g, lit)
		if cracks then cracks.set(CFrame.new(0, 0.14, 0), expo((t - M.HIT - 0.05) / 0.6), lit) end
		-- crystals: each wave punches up and overshoots; they light up when born and right before they break
		local em = 0.85 + 0.3 * math.max(0, 1 - math.abs(t - 0.6) / 0.3) + 0.6 * pre * pre
		for _, m in crystals do
			local u = (t - M.HIT - m.delay) / m.time
			local show = alive and u > 0
			m.part.Transparency = show and 0 or 1
			if show then
				put(m, CFrame.identity, 0.8 + 0.2 * smooth(u), back(u))
				if m.sa and math.abs((m.em or 0) - em) > 0.03 then m.em = em; m.sa.EmissiveStrength = em end
			end
		end
		-- halo
		local h = t > 0.48 and back((t - 0.48) / 0.34, 1.2) or 0
		local hf = h > 0 and 1 - smooth(b / 0.30) or 0
		halo.set(HC * CFrame.Angles(0, 0, -wheel * 0.45 + (1 - smooth((t - 0.48) / 0.45)) * 1.5), h * (1 + 0.35 * out), hf)
		if corona then corona.set(HC * CFrame.new(0, 0, -0.3), h * (1 + 0.35 * out), hf * smooth((t - 0.5) / 0.4)) end
		glow.set(HC * CFrame.new(0, 0, -0.8), 1, smooth((t - 0.35) / 0.6) * (1 - 0.85 * smooth((b - 0.3) / 0.9)) * (b > 1.2 and 1 - smooth((b - 1.2) / 0.4) or 1))
		-- swords: out of the centre one by one, ride the wheel, fly off along their own point
		local spin = alive and omega(t) > 60
		for _, m in swords do
			local k = t > m.delay and back((t - m.delay) / 0.22, 1.5) or 0
			local fly = alive and 0 or 34 * b * (1 + b * 1.5)
			local s = cl(k) * (1 - smooth((b - 0.25) / 0.35))
			local show = s > 0.01
			m.part.Transparency = show and 0 or 1
			if show then
				m.part.Size = m.size * m.k * Vector3.new(s, s * (1 + math.min(1.2, math.max(0, b) * 4)), s)
				m.part.CFrame = O * HC * CFrame.Angles(0, 0, wheel + m.a0) * CFrame.new(0, m.r * k + fly, 0.06) * TURN
			end
			if m.trail then m.trail.Enabled = spin and show end
		end
		-- qi ribbons orbit the caster
		local q = smooth((t - 0.5) / 0.5) * (1 - out)
		for _, m in ribbons do
			m.part.Transparency = q > 0.02 and 1 - 0.85 * q or 1
			if q > 0.02 then put(m, CFrame.Angles(0, -t * m.speed, 0), q) end
		end
		-- chips: three shells frozen mid-flight, blown up around the centre while they fall and fade
		if not alive then
			local e = 1 - math.exp(-2.2 * b)
			for _, m in shells do
				m.part.Transparency = smooth((b - 0.45) / 0.9)
				put(m, CFrame.new(0, -4 * b * b, 0) * CFrame.Angles(0, m.turn * e, 0), 0.55 + 1.35 * e, 0.6 + 1.1 * e)
				if m.sa then m.sa.EmissiveStrength = 0.35 + 0.6 * math.exp(-b * 7) end
			end
		end
		-- air
		local bm = smooth((t - 0.45) / 0.5) * (1 - out)
		for _, p in pillars do p.beam.Transparency = seq(1 - p.alpha * bm) end
		light.Brightness = 1.4 * smooth((t - M.HIT) / 0.2) * (1 + pre) * (1 - smooth(b / 0.8))
		if not emitOn and alive and t >= M.HIT then
			emitOn = true
			dots:Emit(20 * tier)
			dots.Enabled, mist.Enabled, snow.Enabled = true, true, not close
		elseif not broken and not alive then
			broken, emitOn = true, false
			dots.Enabled, mist.Enabled, snow.Enabled = false, false, false
		end
	end
	local t0 = opts.landedAt - M.HIT
	if not opts.manual then -- manual = a test poses it by hand
		conn = RunService.RenderStepped:Connect(function()
			local t = os.clock() - t0
			if t > BREAK + FADE or not folder.Parent then handle.stop() return end
			handle.pose(t)
		end)
	end
	return handle
end

return M
