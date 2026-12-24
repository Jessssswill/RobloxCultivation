-- LocalScript: StarterPlayerScripts.IceLotusClient
-- Sky Sword (Element = Ice) skill "Frozen Domain: Thousand Blades" 冰域·千刃绽. Key V, gamepad ButtonY, mobile button.
-- Donghua beat sheet (seconds, v2 timing; the real numbers live in IceLotus.EVENTS):
--   0.00 charge   dark "domain" falls over the world, ice formation opens under the feet, frost is sucked into the blade
--   0.55 wipe     two fingers wipe the blade from guard to tip (until 1.40), frost runs along it, a glint pops at the tip
--                 (caster only: one camera move without cuts for the whole skill, see "cut-in" in play())
--   1.90 dash     blink into the enemy, ice afterimages + frost spikes sprout along the path
--   2.12 contact  slow motion: the blade goes through the enemy, side camera close on it, a cut line stays on the body
--   2.40 cut      he stands past them with the blade out (zanshin), the camera has pulled back: both in the picture...
--   2.78 cutLand  ...a beat later the ice bursts out of everyone he cut
--   3.30 leap     spin up with an ice spiral, 3.73 star: light spears burst from the apex
--   4.10 bloom    sword driven into the ground: the Frozen Domain rises (ReplicatedStorage.FrozenDomain), kneel 2.5 s
--   6.60 shatter  everything breaks, the domain lifts; 6.88 flick, 7.53 finish
-- Effects are textured meshes (ReplicatedStorage.FrozenDomainAssets) + particles + beams. Quality tiers from SwordFX
-- (phone = 1): fewer crystals/particles, no outlines.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Lighting = game:GetService("Lighting")
local CAS = game:GetService("ContextActionService")
local Debris = game:GetService("Debris")

local lp = Players.LocalPlayer
local IceLotus = require(RS:WaitForChild("IceLotus"))
local SwordCombo = require(RS:WaitForChild("SwordCombo"))
local SwordFX = require(RS:WaitForChild("SwordFX"))
local R = RS:WaitForChild("QiRemotes")
local Remote = R:WaitForChild("IceLotus")
local ASSETS = RS:WaitForChild("IceLotusAssets", 10) -- MeshPart templates (meshes can't be set from a script)
local FDA = RS:WaitForChild("FrozenDomainAssets", 10) -- the Frozen Domain pack: meshes + texture ids as attributes
local FrozenDomain = require(RS:WaitForChild("FrozenDomain"))
local BODY = RS:WaitForChild("IceLotusAnim", 10) -- baked v3 motion; without it the old key poses in IceLotus.CLIP play
BODY = BODY and require(BODY)
IceLotus.CLIP.bake = BODY and { -- the baked motion, played on the stretched clock (slow motion through the enemy)
	has = BODY.has,
	joint = function(name, t) return BODY.joint(name, IceLotus.warp(t)) end,
}
SwordCombo.SKILLS.IceLotus = IceLotus.CLIP
local EV = IceLotus.EVENTS

-- textures (uploaded from assets/IceSkill/textures + the older VFX set)
local TEX = {
	-- crystal = textures/crystal_facet.png
	slash = "", ring = "", band = "", ribbon = "", crystal = "", glow = "", burst = "", streak = "", sparkle = "",
	formation = "rbxassetid://135665340346401", frost = "rbxassetid://106494765248742", snow = "rbxassetid://132476517971091",
	smoke = "rbxassetid://128189018436398", flare = "rbxassetid://74917717176224",
}
local cfgTex = ASSETS and ASSETS:FindFirstChild("Textures")
if cfgTex then -- StringValues named like the keys above, so new uploads don't need a code change
	for _, v in cfgTex:GetChildren() do
		if v:IsA("StringValue") and v.Value ~= "" then TEX[v.Name] = v.Value end
	end
end
if FDA then -- the pack fills the slots that never got their own upload
	for slot, name in { glow = "glow", streak = "needle", sparkle = "star" } do
		if TEX[slot] == "" then TEX[slot] = FDA:GetAttribute(name) or "" end
	end
	TEX.formation = FDA:GetAttribute("ground_formation") or TEX.formation
end
local function tex(k, fallback) return (TEX[k] ~= "" and TEX[k]) or fallback or "rbxasset://textures/particles/sparkles_main.dds" end

local C = {
	white = Color3.fromRGB(245, 252, 255),
	pale = Color3.fromRGB(185, 232, 255),
	ice = Color3.fromRGB(120, 200, 255),
	deep = Color3.fromRGB(55, 120, 235),
	glass = Color3.fromRGB(170, 222, 255),
}
local NS, CS, NR = NumberSequence.new, ColorSequence.new, NumberRange.new
local function NSK(t) local k = {} for i, p in t do k[i] = NumberSequenceKeypoint.new(p[1], p[2]) end return NS(k) end

-- load the ice before the first cast, otherwise the swords come out grey and the crystals plain blue
if FDA then
	task.spawn(function()
		local list, holder = FDA:GetDescendants(), {}
		for _, id in FDA:GetAttributes() do
			if typeof(id) == "string" and id:find("^rbxassetid://") then
				local im = Instance.new("ImageLabel")
				im.Image = id
				table.insert(holder, im)
				table.insert(list, im)
			end
		end
		pcall(function() game:GetService("ContentProvider"):PreloadAsync(list) end)
		for _, im in holder do im:Destroy() end
	end)
end

-- PreloadAsync only fetches; the pictures of a mesh are unpacked when it is first drawn. Draw every ice mesh once, nearly
-- invisible, as soon as an ice sword is held, so the first cast already has its textures.
local warmed = false
local function warmUp()
	if warmed or not FDA then return end
	warmed = true
	local m = Instance.new("Model")
	m.Name = "IceWarmUp"
	for _, t in FDA:GetChildren() do
		if t:IsA("BasePart") and t.Name ~= "Crystal_Cores" then
			local p = t:Clone()
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 0.98
			p.Parent = m
		end
	end
	m.Parent = workspace
	local gui = Instance.new("ScreenGui") -- the line art (halo, ground, corona) the same way
	gui.Name, gui.ResetOnSpawn, gui.DisplayOrder = "IceLotusWarmUp", false, -10
	for _, id in FDA:GetAttributes() do
		if typeof(id) == "string" and id:find("^rbxassetid://") then
			local im = Instance.new("ImageLabel")
			im.BackgroundTransparency, im.ImageTransparency, im.Size, im.Image = 1, 0.99, UDim2.fromOffset(256, 256), id
			im.Parent = gui
		end
	end
	gui.Parent = lp:WaitForChild("PlayerGui")
	local t0 = os.clock()
	local conn
	conn = RunService.PreRender:Connect(function()
		local cam = workspace.CurrentCamera
		if os.clock() - t0 > 5 or not cam then conn:Disconnect(); m:Destroy(); gui:Destroy() return end
		for _, p in m:GetChildren() do p.CFrame = cam.CFrame * CFrame.new(0, 0, -45) end
	end)
end

local fxFolder = workspace:FindFirstChild("IceLotusFX") or Instance.new("Folder")
fxFolder.Name = "IceLotusFX"
fxFolder.Parent = workspace

-- ---------------------------------------------------------------- helpers
local function tw(inst, t, props, style, dir, delayT)
	local tween = TweenService:Create(inst, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out, 0, false, delayT or 0), props)
	tween:Play()
	return tween
end

local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
local function groundAt(pos, ignore)
	rp.FilterDescendantsInstances = { fxFolder, ignore, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters") }
	local res = workspace:Raycast(pos + Vector3.new(0, 12, 0), Vector3.new(0, -60, 0), rp)
	if res and res.Position.Y > pos.Y + 2.5 then -- a branch or a roof with room to stand under it: the floor below is meant
		local low = workspace:Raycast(pos + Vector3.new(0, 2.5, 0), Vector3.new(0, -50, 0), rp)
		if low and res.Position.Y - low.Position.Y > 5.5 then res = low end
	end
	return res and res.Position or Vector3.new(pos.X, pos.Y - 3, pos.Z)
end

local function anchorPart(name, cf)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cf
	p.Parent = fxFolder
	return p
end

local function emitter(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	e.LightEmission = 1
	for k, v in props do e[k] = v end
	e.Parent = parent
	return e
end

local function template(name)
	local t = ASSETS and ASSETS:FindFirstChild(name)
	if not t and FDA then -- stand-ins from the pack: one ice chip (pulled long = a spike) and a qi ribbon (= the leap spiral)
		t = FDA:FindFirstChild((name:find("^IceCrystal") or name == "IceShard") and "Shard" or name == "IceHelix" and "QiRibbon_1" or "")
	end
	if not t then return nil end
	local m = t:Clone()
	m.Anchored, m.CanCollide, m.CanQuery, m.CanTouch, m.CastShadow = true, false, false, false, false
	return m
end

-- ---------------------------------------------------------------- mesh animator
-- One loop moves every growing/flying mesh (cheaper than hundreds of tweens and lets crystals grow from their base).
-- item = {part, t0, dur, base (CFrame at the base / pivot), size0, size1, ease, fly = {vel, spin, grav}, fade = {t0, dur, from, to}}
local items = {}
local function easeBack(u) local s = 1.9 u -= 1 return u * u * ((s + 1) * u + s) + 1 end
local function easeOut(u) return 1 - (1 - u) ^ 3 end
RunService.RenderStepped:Connect(function(dt)
	if #items == 0 then return end
	local now = os.clock()
	for i = #items, 1, -1 do
		local it = items[i]
		local p = it.part
		if not p.Parent then table.remove(items, i) continue end
		local age = now - it.t0
		if age >= 0 then
			if it.size1 then
				local u = math.clamp(age / it.dur, 0, 1)
				local e = (it.ease == "back" and easeBack(u)) or easeOut(u)
				local s = it.size0:Lerp(it.size1, e)
				p.Size = s
				if it.base then p.CFrame = it.base * CFrame.new(0, s.Y * (0.5 - (it.sink or 0)), 0) end
			end
			if it.fly then
				local f = it.fly
				f.vel += Vector3.new(0, -(f.grav or 60) * dt, 0)
				p.CFrame = (p.CFrame + f.vel * dt) * CFrame.Angles(f.spin.X * dt, f.spin.Y * dt, f.spin.Z * dt)
			end
			if it.fade then
				local fu = math.clamp((now - it.fade[1]) / it.fade[2], 0, 1)
				if now >= it.fade[1] then p.Transparency = it.fade[3] + (it.fade[4] - it.fade[3]) * fu end
			end
			if it.kill and now >= it.kill then p:Destroy(); table.remove(items, i) end
		end
	end
end)

-- crystal: stylized shard (flat diamond section, painted bright rim texture). base = CFrame at its root, growing along
-- UpVector. Shards are half as deep as wide (DEPTH). Material is a constant so it can be swapped after the Studio test.
local CRYSTAL_MATERIAL = Enum.Material.Neon
local DEPTH = 0.5
local CRYSTALS = { "IceCrystalA", "IceCrystalB", "IceCrystalC" }
local function crystal(model, base, len, width, delayT, growT, tier, opts)
	opts = opts or {}
	local name = CRYSTALS[math.random(#CRYSTALS)]
	local outer = template(name)
	if not outer then return nil end
	base = base * CFrame.Angles(0, math.random() * math.pi * 2, 0)
	local sink
	if outer:FindFirstChildOfClass("SurfaceAppearance") then
		sink, width = 0.22, width * 1.25
	else
		outer.Material = CRYSTAL_MATERIAL
		outer.Color = opts.color or C.white
		outer.Transparency = opts.transparency or 0.15
		outer.TextureID = tex("crystal", "")
	end
	outer.Size = Vector3.new(width, 0.05, width * DEPTH)
	outer.CFrame = base
	outer.Parent = model
	local now = os.clock()
	table.insert(items, { part = outer, t0 = now + delayT, dur = growT, base = base, size0 = Vector3.new(width * 0.3, 0.05, width * 0.3 * DEPTH),
		size1 = Vector3.new(width, len, width * DEPTH), ease = "back", sink = sink })
	local heart
	if opts.heart and tier >= 3 then
		heart = template(name)
		heart.Material = Enum.Material.Neon
		heart.Color = C.ice
		heart.Transparency = 0.45
		heart.Size = Vector3.new(width * 0.5, 0.05, width * 0.5)
		heart.CFrame = base
		heart.Parent = model
		table.insert(items, { part = heart, t0 = now + delayT, dur = growT * 1.1, base = base, size0 = Vector3.new(width * 0.15, 0.05, width * 0.15),
			size1 = Vector3.new(width * 0.5, len * 0.86, width * 0.5), ease = "back" })
	end
	return { outer = outer, heart = heart, base = base, len = len, width = width }
end

-- shatter one crystal into flying chips
local function shatter(c, tier, center)
	if not (c and c.outer.Parent) then return end
	local n = tier >= 3 and 4 or (tier == 2 and 3 or 1)
	for k = 1, n do
		local chip = template("IceShard")
		if not chip then break end
		local along = c.base * CFrame.new(0, c.len * (k - 0.5) / n, 0)
		local s = c.width * math.random(45, 90) / 100
		chip.Size = Vector3.new(s * 0.7, s * 1.4, s * 0.7)
		if not chip:FindFirstChildOfClass("SurfaceAppearance") then
			chip.Material = (k % 2 == 0) and Enum.Material.Neon or Enum.Material.Glass
			chip.Color = (k % 2 == 0) and C.pale or C.glass
			chip.Transparency = 0.1
		end
		chip.CFrame = along * CFrame.Angles(math.random() * 6, math.random() * 6, math.random() * 6)
		chip.Parent = c.outer.Parent
		local out = (along.Position - center) * Vector3.new(1, 0, 1)
		out = out.Magnitude > 0.1 and out.Unit or Vector3.new(math.random() - 0.5, 0, math.random() - 0.5).Unit
		local now = os.clock()
		table.insert(items, { part = chip, t0 = now, fly = { vel = out * math.random(18, 36) + Vector3.new(0, math.random(14, 30), 0),
			spin = Vector3.new(math.random(-12, 12), math.random(-12, 12), math.random(-12, 12)), grav = 70 },
			fade = { now + 0.35, 0.5, 0.1, 1 }, kill = now + 0.9 })
	end
	c.outer:Destroy()
	if c.heart then c.heart:Destroy() end
end

-- textured flat mesh (ring/slash) that scales up and fades
local function flatMesh(name, cf, size0, size1, t, texId, color, trans0, opts)
	opts = opts or {}
	local m = template(name)
	if not m then return nil end
	m.Material = opts.material or Enum.Material.Neon
	m.Color = color
	m.TextureID = texId
	m.Transparency = trans0
	m.Size = size0
	m.CFrame = cf
	m.Parent = fxFolder
	tw(m, t, { Size = size1 }, Enum.EasingStyle.Quint, Enum.EasingDirection.Out, opts.delay)
	tw(m, t * (opts.fadeMul or 1), { Transparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In, opts.delay)
	if opts.spin then tw(m, t, { CFrame = cf * CFrame.Angles(0, math.rad(opts.spin), 0) }, Enum.EasingStyle.Quint, Enum.EasingDirection.Out, opts.delay) end
	Debris:AddItem(m, t + (opts.delay or 0) + 0.1)
	return m
end

-- a line of light that flashes and thins out: p0 -> p1, faces the camera
local function needle(p0, p1, width, color, life, bright, delayT)
	local p = anchorPart("Needle", CFrame.new(p0))
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = p, p
	b.WorldPosition = p1
	local e = Instance.new("Beam")
	e.Attachment0, e.Attachment1 = a, b
	e.Texture, e.TextureMode, e.TextureLength, e.TextureSpeed = tex("streak", ""), Enum.TextureMode.Stretch, 1, 0
	e.FaceCamera, e.Segments, e.LightEmission, e.LightInfluence, e.Brightness = true, 1, 1, 0, bright or 3
	e.Color, e.Width0, e.Width1, e.Transparency, e.Enabled = CS(color), width, width, NS(0), (delayT or 0) <= 0
	e.Parent = p
	task.delay(delayT or 0, function()
		local t0 = os.clock()
		local conn
		conn = RunService.RenderStepped:Connect(function()
			local u = (os.clock() - t0) / life
			if u >= 1 or not p.Parent then conn:Disconnect(); p:Destroy() return end
			e.Enabled = true
			e.Width0, e.Width1 = width * (1 - 0.8 * u), width * (1 - 0.8 * u)
			e.Transparency = NS(u * u)
		end)
	end)
	return p
end

-- flat ring of light racing outward along the ground
local function ring(pos, size0, size1, t, color, thick)
	local p = anchorPart("Ring", CFrame.new(pos))
	p.Size = Vector3.new(size0, 0.05, size0)
	local g = Instance.new("SurfaceGui")
	g.Face, g.LightInfluence, g.Brightness = Enum.NormalId.Top, 0, 1.3
	g.SizingMode, g.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(512, 512)
	g.Parent = p
	local f = Instance.new("Frame")
	f.BackgroundTransparency, f.AnchorPoint, f.Position, f.Size = 1, Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.94, 0.94)
	f.Parent = g
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(1, 0)
	c.Parent = f
	local st = Instance.new("UIStroke")
	st.Color, st.Thickness = color, thick or 7
	st.Parent = f
	tw(p, t, { Size = Vector3.new(size1, 0.05, size1) }, Enum.EasingStyle.Quint)
	tw(st, t, { Transparency = 1, Thickness = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	Debris:AddItem(p, t + 0.1)
end

-- ground decal-like disc that ignores the dark lighting (formation / frost)
local function groundDisc(image, pos, size, t, rot, bright)
	local p = anchorPart("Disc", CFrame.new(pos + Vector3.new(0, 0.08, 0)))
	p.Size = Vector3.new(0.1, 0.05, 0.1)
	local g = Instance.new("SurfaceGui")
	g.Face = Enum.NormalId.Top
	g.LightInfluence = 0
	g.Brightness = bright or 2.5
	g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	g.PixelsPerStud = 20
	g.AlwaysOnTop = false
	g.Parent = p
	local img = Instance.new("ImageLabel")
	img.BackgroundTransparency = 1
	img.Size = UDim2.fromScale(1, 1)
	img.Image = image
	img.ImageColor3 = C.pale
	img.ImageTransparency = 0.05
	img.Parent = g
	tw(p, t, { Size = Vector3.new(size, 0.05, size) }, Enum.EasingStyle.Quint)
	if rot then tw(img, 6, { Rotation = rot }, Enum.EasingStyle.Linear) end
	return p, img
end

local function burst(at, props, n)
	local e = emitter(at, props)
	e:Emit(n)
	return e
end

-- ---------------------------------------------------------------- domain (dark world, only the ice glows)
local domain = { depth = 0, run = 0 }
local function domainOn(strength)
	domain.depth += 1
	if domain.depth > 1 then return end
	domain.run += 1
	local atm = Lighting:FindFirstChildOfClass("Atmosphere")
	-- zone look scripts (ZonaLookV3) re-apply Lighting every frame; this attribute tells them to pause while the domain is up
	Lighting:SetAttribute("FxLightingLock", (Lighting:GetAttribute("FxLightingLock") or 0) + 1)
	-- still fading back from the last domain: the look on screen is half dark, the real one is the one already saved
	local fading = domain.saved ~= nil
	local saved = domain.saved or { Brightness = Lighting.Brightness, Ambient = Lighting.Ambient, OutdoorAmbient = Lighting.OutdoorAmbient,
		EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale, EnvironmentSpecularScale = Lighting.EnvironmentSpecularScale,
		ExposureCompensation = Lighting.ExposureCompensation, ClockTime = Lighting.ClockTime }
	domain.saved = saved
	if fading then
		atm = domain.atm
	elseif atm then
		domain.atmSaved = { Density = atm.Density, Color = atm.Color, Decay = atm.Decay, Glare = atm.Glare, Haze = atm.Haze, Offset = atm.Offset }
	else
		atm = Instance.new("Atmosphere")
		atm.Density, atm.Color, atm.Decay, atm.Glare, atm.Haze = 0, Color3.new(0.6, 0.7, 0.8), Color3.new(0.5, 0.6, 0.7), 0, 0
		atm.Parent = Lighting
		domain.tempAtm = atm
	end
	domain.atm = atm
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "IceDomainCC"
	cc.Parent = Lighting
	local bloom = Instance.new("BloomEffect")
	bloom.Name = "IceDomainBloom"
	bloom.Intensity, bloom.Size, bloom.Threshold = 0, 18, 1.6
	bloom.Parent = Lighting
	domain.cc, domain.bloom = cc, bloom
	local t = 0.35
	-- night: far things fade into the colour of the SKY, so under an afternoon sky the dark Atmosphere still came out as pale
	-- fog behind the ice. With the sky black the ambient can be higher, so he and the enemies stay readable.
	tw(Lighting, t, { Brightness = saved.Brightness * (1 - 0.85 * strength), Ambient = Color3.fromRGB(36, 50, 92),
		OutdoorAmbient = Color3.fromRGB(42, 58, 108), EnvironmentDiffuseScale = 0.15, EnvironmentSpecularScale = 0.4,
		ExposureCompensation = math.min(saved.ExposureCompensation, 0) - 0.15 * strength,
		ClockTime = saved.ClockTime > 12 and 23.99 or 0 })
	tw(atm, t, { Density = 0.62 * strength, Color = Color3.fromRGB(7, 12, 28), Decay = Color3.fromRGB(3, 6, 15), Glare = 0, Haze = 0, Offset = 0 })
	-- the CC is ours alone, so it darkens even if some other script fights the Lighting values
	tw(cc, t, { Brightness = -0.04 * strength, Saturation = -0.1 * strength, Contrast = 0.12 * strength, TintColor = Color3.fromRGB(200, 216, 255) })
	tw(bloom, t, { Intensity = 0.35 * strength })
end
-- the glow of the ice itself: wider and stronger bloom, only while the Frozen Domain stands
local function domainGlow(on, t)
	if domain.bloom and domain.saved then
		tw(domain.bloom, t, on and { Intensity = 1, Size = 28, Threshold = 0.95 } or { Intensity = 0.35, Size = 18, Threshold = 1.6 })
	end
end
local function domainOff(t)
	domain.depth -= 1
	if domain.depth > 0 or not domain.saved then return end
	if domain.saved.ClockTime > 12 then Lighting.ClockTime = 23.99 end -- back the way it came, not through a bright noon
	tw(Lighting, t, domain.saved)
	if domain.atmSaved then tw(domain.atm, t, domain.atmSaved) end
	if domain.tempAtm then tw(domain.tempAtm, t, { Density = 0 }) end
	tw(domain.cc, t, { Brightness = 0, Saturation = 0, Contrast = 0, TintColor = Color3.new(1, 1, 1) })
	local run = domain.run
	task.delay(t + 0.05, function()
		local n = (Lighting:GetAttribute("FxLightingLock") or 1) - 1
		Lighting:SetAttribute("FxLightingLock", n > 0 and n or nil)
		if domain.run ~= run then return end -- someone cast again during the fade: that domain still needs the saved look
		if domain.tempAtm then domain.tempAtm:Destroy() end
		domain.saved, domain.atmSaved, domain.tempAtm = nil, nil, nil
	end)
	tw(domain.bloom, t, { Intensity = 0 })
	Debris:AddItem(domain.cc, t + 0.1)
	Debris:AddItem(domain.bloom, t + 0.1)
end

-- what stands behind the scene in the approved video: a deep blue glow over low banks of mist. One picture that always
-- hangs BACK_DIST studs behind the caster as the camera sees him; it also covers the trees back there.
local BACK_DIST = 30
local function backdrop(root, floorY, life)
	local p = anchorPart("Backdrop", CFrame.new(0, -500, 0))
	p.Size = Vector3.new(200, 74, 0.05)
	local g = Instance.new("SurfaceGui")
	g.Face, g.LightInfluence, g.Brightness = Enum.NormalId.Back, 0, 1.6
	g.SizingMode, g.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(1200, 440)
	g.Parent = p
	local group = Instance.new("CanvasGroup")
	group.BackgroundTransparency, group.Size, group.GroupTransparency = 1, UDim2.fromScale(1, 1), 1
	group.Parent = g
	local function img(image, x, y, w, h, color, transparency)
		local i = Instance.new("ImageLabel")
		i.BackgroundTransparency, i.AnchorPoint, i.Image = 1, Vector2.new(0.5, 0.5), image
		i.Position, i.Size, i.ImageColor3, i.ImageTransparency = UDim2.fromScale(x, y), UDim2.fromScale(w, h), color, transparency
		i.Parent = group
	end
	img(tex("glow"), 0.5, 0.62, 1.15, 1.3, Color3.fromRGB(16, 66, 150), 0.1)
	local puff = FDA and FDA:GetAttribute("puff") or ""
	for i = 0, 7 do
		img(puff, 0.06 + i * 0.125, 0.8 + (i % 3) * 0.03, 0.26, 0.24, Color3.fromRGB(34, 74, 150), 0.55 + (i % 2) * 0.12)
	end
	tw(group, 0.4, { GroupTransparency = 0 })
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local cam = workspace.CurrentCamera
		if not p.Parent then conn:Disconnect() return end
		local look = cam.CFrame.LookVector * Vector3.new(1, 0, 1)
		if look.Magnitude < 0.05 or not root.Parent then return end
		local pos = cam.CFrame.Position
		local at = pos + look.Unit * (math.max(0, (root.Position - pos):Dot(look.Unit)) + BACK_DIST)
		at = Vector3.new(at.X, floorY + 24, at.Z)
		p.CFrame = CFrame.lookAt(at, at + look) -- its Back face looks at the camera
	end)
	task.delay(life, function() tw(group, 0.6, { GroupTransparency = 1 }) end)
	Debris:AddItem(p, life + 0.7)
end

-- impact frame: one white frame, one dark frame (classic anime hit)
local flashGui
local function impactFrame(strong)
	if not flashGui then
		flashGui = Instance.new("ScreenGui")
		flashGui.Name = "IceLotusFlash"
		flashGui.ScreenInsets = Enum.ScreenInsets.None -- edge to edge, also beside a phone's camera hole
		flashGui.DisplayOrder = 50
		flashGui.ResetOnSpawn = false
		local f = Instance.new("Frame")
		f.Name = "F"
		f.Size = UDim2.fromScale(1, 1)
		f.BackgroundTransparency = 1
		f.BorderSizePixel = 0
		f.Parent = flashGui
		flashGui.Parent = lp:WaitForChild("PlayerGui")
	end
	-- fast in, soft out: the old one-frame flash + dark frame read as a blink now that the camera no longer cuts on it
	local f = flashGui.F
	f.BackgroundColor3 = Color3.fromRGB(90, 170, 235)
	tw(f, 0.05, { BackgroundTransparency = strong and 0.68 or 0.84 }, Enum.EasingStyle.Sine)
	tw(f, 0.24, { BackgroundTransparency = 1 }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 0.05)
end

-- camera shake through Humanoid.CameraOffset (doesn't take the camera away from the player)
local shakeUntil, shakeMag = 0, 0
local function shake(mag, dur)
	shakeMag = math.max(shakeMag, mag)
	shakeUntil = math.max(shakeUntil, os.clock() + dur)
end
RunService.RenderStepped:Connect(function()
	local char = lp.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not hum then return end
	local left = shakeUntil - os.clock()
	if left > 0 then
		local m = shakeMag * math.min(1, left * 4)
		hum.CameraOffset = Vector3.new((math.random() - 0.5) * m, (math.random() - 0.5) * m, (math.random() - 0.5) * m * 0.5)
	elseif shakeMag > 0 then
		shakeMag = 0
		hum.CameraOffset = Vector3.zero
	end
end)

local function fov(to, t, style)
	local cam = workspace.CurrentCamera
	if cam then tw(cam, t, { FieldOfView = to }, style or Enum.EasingStyle.Quint) end
end

-- ---------------------------------------------------------------- sound
-- All ids are Roblox Creator Store audio from the licensed libraries Roblox provides for every experience
-- (ProSoundEffects, APMOfficial). No sounds ripped from shows or other games.
-- {id, volume, speed, cut after (s, fades out)}
local SFX = {
	qi = { 9119467693, 0.45, 0.9 }, -- spirit pass-bys: qi gathering as the domain falls
	domain = { 1839901334, 0.3, 1, 1.6 }, -- space chimes (APM): cold shimmer under the domain
	wipe = { 9119742466, 0.7, 1 }, -- sword draw: steel scraping as two fingers wipe the blade
	wipe2 = { 9119749145, 0.45, 1.15 }, -- metal shing at the end of the wipe
	glint = { 9116163448, 0.3, 1.7, 0.7 }, -- tiny chime on the tip glint
	dash = { 9114373678, 0.9, 1 }, -- airy fast pass-by
	cut = { 9126013644, 1, 1 }, -- sharp swish
	cut2 = { 9119749263, 0.75, 0.9 }, -- sword shing
	cutHit = { 9119747120, 0.7, 1.05 }, -- sword impact: the blade landing on the targets
	crackle = { 9114858583, 0.75, 1.1, 1.3 }, -- ice cracking along the path
	leap = { 9125442175, 0.6, 1.1 }, -- cloth whoosh, the spin up
	star = { 9116163448, 0.35, 2.1, 0.6 },
	bloomHit = { 9047207931, 0.85, 1 }, -- APM cinematic hit
	bloomIce = { 9114855870, 0.7, 0.8 },
	creak = { 9114858761, 0.7, 1.2, 0.45 },
	shatter = { 9114856215, 1, 1 },
	shatter2 = { 9119913393, 0.55, 0.85 },
	flick = { 9119742690, 0.5, 1.1, 1.1 }, -- sword clang as the frost is shaken off the blade
}
local function sfx(name, parent)
	local d = SFX[name]
	if not (d and parent and parent.Parent) then return end
	local s = Instance.new("Sound")
	s.SoundId = "rbxassetid://" .. d[1]
	s.Volume = d[2]
	s.PlaybackSpeed = d[3] or 1
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance, s.RollOffMaxDistance = 14, 220
	s.Parent = parent
	s:Play()
	if d[4] then tw(s, 0.25, { Volume = 0 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In, d[4]) end
	Debris:AddItem(s, (d[4] or 6) + 0.4)
end

-- ---------------------------------------------------------------- cut-in (caster only, until the dash)
-- A short donghua cut-in on the caster's own screen while the blade is wiped; the game never pauses and
-- nobody else's camera moves. Players can turn it off with the same attribute as the ult cutscenes.
local letterbox
local function bars(on, t)
	if not letterbox then
		letterbox = Instance.new("ScreenGui")
		letterbox.Name = "IceLotusBars"
		letterbox.ScreenInsets = Enum.ScreenInsets.None
		letterbox.DisplayOrder = 49
		letterbox.ResetOnSpawn = false
		for _, top in { true, false } do
			local f = Instance.new("Frame")
			f.Name = top and "Top" or "Bottom"
			f.BackgroundColor3 = Color3.new(0, 0, 0)
			f.BorderSizePixel = 0
			f.AnchorPoint = Vector2.new(0, top and 0 or 1)
			f.Position = UDim2.fromScale(0, top and 0 or 1)
			f.Size = UDim2.fromScale(1, 0)
			f.Parent = letterbox
		end
		letterbox.Parent = lp:WaitForChild("PlayerGui")
	end
	for _, f in letterbox:GetChildren() do
		tw(f, t or (on and 0.12 or 0.1), { Size = UDim2.fromScale(1, on and 0.11 or 0) }, Enum.EasingStyle.Quad)
	end
end
local function cutInWanted()
	return lp:GetAttribute("UltCutscene") ~= false and lp:GetAttribute("SkillCutIn") ~= false
end

-- blade of the equipped sword: the longest BasePart in the tool and its long axis
local function bladeOf(tool)
	local best, vol
	for _, d in tool:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 0.9 then
			local s = d.Size
			local long = math.max(s.X, s.Y, s.Z)
			if not best or long > vol then best, vol = d, long end
		end
	end
	if not best then return nil end
	local s = best.Size
	local axis = (s.X >= s.Y and s.X >= s.Z) and Vector3.xAxis or ((s.Y >= s.Z) and Vector3.yAxis or Vector3.zAxis)
	local half = math.max(s.X, s.Y, s.Z) / 2
	-- the tip is the end farther from the hand
	local handle = tool:FindFirstChild("Handle")
	if handle and handle ~= best then
		local a = best.CFrame:PointToWorldSpace(axis * half)
		local b = best.CFrame:PointToWorldSpace(-axis * half)
		if (b - handle.Position).Magnitude > (a - handle.Position).Magnitude then axis = -axis end
	end
	return best, axis, half
end

-- ice afterimage of the caster's body
local function afterimage(char, life, tier)
	local m = Instance.new("Model")
	m.Name = "IceGhost"
	for _, p in char:GetDescendants() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.9 and not p:FindFirstAncestorOfClass("Tool") then
			local ok, g = pcall(function()
				local c = p:Clone()
				c:ClearAllChildren()
				return c
			end)
			if ok and g then
				g.Anchored, g.CanCollide, g.CanQuery, g.CanTouch, g.CastShadow = true, false, false, false, false
				g.Material = Enum.Material.Neon
				g.Color = C.ice
				g.Transparency = 0.72
				if g:IsA("MeshPart") then g.TextureID = "" end
				g.Parent = m
				tw(g, life, { Transparency = 1 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
			end
		end
	end
	if tier >= 2 then
		local hl = Instance.new("Highlight")
		hl.FillTransparency = 1
		hl.OutlineColor = C.white
		hl.OutlineTransparency = 0.3
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = m
		tw(hl, life, { OutlineTransparency = 1 })
	end
	m.Parent = fxFolder
	Debris:AddItem(m, life + 0.1)
end

-- ---------------------------------------------------------------- frozen ground
-- Terrain grass is ~2 studs high and hides the feet, the enemy and the kneeling caster, and nothing can fade it. So the grass
-- under the skill freezes over (only the material, only on this client, nothing is saved) and thaws again afterwards.
-- Every cell remembers its own material and how many casts hold it, so two casters side by side never leave ice behind.
local frozen = {}
local GRASS = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }
local function eachCell(center, radius, fn)
	local v = Vector3.new(radius, 10, radius)
	local region = Region3.new(center - v, center + v):ExpandToGrid(4)
	local ok, mats, occ = pcall(workspace.Terrain.ReadVoxels, workspace.Terrain, region, 4)
	if not ok then return end
	local low, size, touched = region.CFrame.Position - region.Size / 2, mats.Size, false
	for x = 1, size.X do
		for z = 1, size.Z do
			local wx, wz = low.X + x * 4 - 2, low.Z + z * 4 - 2
			if (wx - center.X) ^ 2 + (wz - center.Z) ^ 2 <= radius * radius then
				for y = 1, size.Y do
					local m = fn(Vector3.new(wx, low.Y + y * 4 - 2, wz), mats[x][y][z])
					if m then mats[x][y][z] = m; touched = true end
				end
			end
		end
	end
	if touched then workspace.Terrain:WriteVoxels(region, 4, mats, occ) end
end
local function freezeGround(mine, center, radius)
	eachCell(center, radius, function(key, mat)
		if mine[key] then return end
		local f = frozen[key]
		if f then f.n += 1; mine[key] = true; return end
		if not GRASS[mat] then return end
		frozen[key] = { n = 1, mat = mat }
		mine[key] = true
		return Enum.Material.Glacier
	end)
end
local function thawGround(mine, center, radius)
	eachCell(center, radius, function(key)
		if not mine[key] then return end
		mine[key] = nil
		local f = frozen[key]
		f.n -= 1
		if f.n > 0 then return end
		frozen[key] = nil
		return f.mat
	end)
end

-- ---------------------------------------------------------------- the skill
local playing = {}
local function smooth01(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end
-- player attribute SkillLock: basic attacks, dash, parry and every other skill wait until this one is over
-- (read by SwordComboClient, WeaponSkillClient and QiClient)
local lockId = 0
local function lock(seconds)
	lockId += 1
	local id = lockId
	lp:SetAttribute("SkillLock", true)
	task.delay(seconds, function() if id == lockId then lp:SetAttribute("SkillLock", nil) end end)
end
local function unlock() lockId += 1; lp:SetAttribute("SkillLock", nil) end

local function play(caster, origin, scale)
	local char = caster.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) or playing[char] then return end
	local tier = SwordFX.TierFor(char)
	local isMe = caster == lp
	if tier <= 0 and not isMe then return end
	tier = math.max(tier, 1)
	playing[char] = true
	local t0 = os.clock()
	local function at(t, fn) task.delay(math.max(0, t - (os.clock() - t0)), fn) end

	local tool = char:FindFirstChildOfClass("Tool")
	local blade, axis, half
	if tool then blade, axis, half = bladeOf(tool) end
	local function tipPos() return blade and blade.CFrame:PointToWorldSpace(axis * half * 0.95) or root.Position end

	local dir = origin.LookVector
	local g0 = groundAt(origin.Position, char)
	local rootH = origin.Position.Y - g0.Y -- hip height above ground at the cast
	local dashLen = IceLotus.DASH * scale
	local landG = groundAt(origin.Position + dir * dashLen, char)
	-- ground beside the dash line. The ray can end on a branch or a roof, then ice would grow in mid air: keep to the slope he runs on
	local function pathGround(pos)
		local p = groundAt(pos, char)
		local y = g0.Y + (landG.Y - g0.Y) * math.clamp((pos - g0):Dot(dir) / math.max(1, dashLen), 0, 1)
		return p.Y > y + 2.5 and Vector3.new(p.X, y, p.Z) or p
	end
	local flat = CFrame.lookAt(g0, g0 + dir) -- ground frame at the start
	local landCF = CFrame.lookAt(landG, landG + dir)
	local cam = workspace.CurrentCamera
	local near = cam and (cam.CFrame.Position - root.Position).Magnitude < 90
	local model = Instance.new("Model")
	model.Name = "IceLotus_" .. caster.Name
	model.Parent = fxFolder

	-- who gets cut: everything alive on the dash line. x = to his left, z = ahead of him (studs from the start)
	local S = flat * CFrame.Angles(0, math.pi, 0)
	local function inPath()
		local list, mons = {}, workspace:FindFirstChild("Monsters")
		for _, m in mons and mons:GetChildren() or {} do
			local h = m:FindFirstChildOfClass("Humanoid")
			if h and h.Health > 0 then
				local p = S:PointToObjectSpace(m:GetPivot().Position)
				if p.Z > 0.5 and p.Z < dashLen - 2 and math.abs(p.X) < 6 and math.abs(p.Y) < 12 then table.insert(list, { m = m, p = p }) end
			end
		end
		table.sort(list, function(a, b) return a.p.Z < b.p.Z end)
		return list
	end
	local groupZ -- how far the last of them stands
	local aimZ, aimX -- where the blade meets the first of them; the middle of the dash when nobody is there
	local function aim(dt)
		local all = inPath()
		local first, last = all[1], all[#all]
		local far = last and math.min(math.max(last.p.Z, 3), dashLen * 0.7) or dashLen * 0.45 -- no clamp: a wall right ahead makes dashLen < 5
		local z = first and math.clamp(first.p.Z, 3, math.max(3, dashLen - 5)) or dashLen * 0.45
		local x = first and math.clamp(first.p.X, -4, 4) or 0
		local k = aimZ and 1 - math.exp(-9 * dt) or 1
		groupZ = (groupZ or far) + (far - (groupZ or far)) * k
		aimZ, aimX = (aimZ or z) + (z - (aimZ or z)) * k, (aimX or x) + (x - (aimX or x)) * k
	end

	if near then
		local mine, mid = {}, g0:Lerp(landG, 0.5)
		at(0.12, function() freezeGround(mine, g0, 6) end)
		at(0.3, function() freezeGround(mine, g0, 10) end)
		at(EV.wipe, function() freezeGround(mine, mid, dashLen / 2) end) -- under the enemies, before the blade gets there
		at(EV.leap, function() freezeGround(mine, landG, 10) end)
		at(EV.bloom, function() freezeGround(mine, landG, 17) end)
		-- it thaws under the burst of the shatter: in normal daylight the ice would be a glaring white patch
		at(EV.flick + 0.05, function() thawGround(mine, g0, 11) end)
		at(EV.flick + 0.1, function() thawGround(mine, mid, dashLen / 2 + 1) end)
		at(EV.flick + 0.15, function() thawGround(mine, landG, 18) end)
	end

	-- body motion (every client animates every caster)
	SwordCombo.Play(char, "IceLotus", {}, nil)

	-- cut-in: ONE camera move without cuts (approved preview: VFX/IceSkill/gabungan v2). It swings from the player's own
	-- view to the front, closes in on the wipe, pulls back ahead of the dash, stays with the leap, backs off for the
	-- domain, pushes in slowly while he kneels (never in and out again: will) and glides back into the player's camera.
	local cutIn = isMe and cam and cutInWanted()
	local letGo = false -- sword put away: he can walk again, so the camera goes back to the player too
	local domainFx -- FrozenDomain handle
	-- the shots of the approved preview, in the domain's own frame (he faces +Z, the halo stands at -Z behind him).
	-- Angles there are horizontal; Roblox wants vertical.
	local O = landCF * CFrame.Angles(0, math.pi, 0)
	local KNEEL = EV.shatter - EV.bloom
	local function vfov(h)
		local v = cam.ViewportSize
		return math.deg(2 * math.atan(math.tan(math.rad(h) / 2) / math.clamp(v.X / math.max(1, v.Y), 1.2, 1.78)))
	end
	local function ease(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end
	local function smoother(x) x = math.clamp(x, 0, 1) return x * x * x * (x * (6 * x - 15) + 10) end
	local V3 = Vector3.new
	-- every shot: time -> place, target (world), horizontal lens angle. S = ground frame of the cast, O = of the landing; +Z is in front of him
	local function onBlade(u) -- u: 0 guard .. 1 tip
		return blade and blade.CFrame:PointToWorldSpace(axis * half * (-0.8 + 1.75 * u)) or root.Position
	end
	-- Distances: at h = 58 the picture between the bars is about half the distance high and 1.1 times the distance wide, so a
	-- whole person with the blade out needs 16+ studs (will: far enough to see everything, the enemy while it is cut too).
	-- All of them look down a little: from eye height the grass covers the feet and the enemy.
	local WIDE = 1.12
	local function shotCall(t)
		local k = ease(t / EV.wipe)
		return S * V3(5 - 2 * k, 4.4, 16.5 - 2 * k), S * V3(0, 3.5, 0), 56
	end
	local function shotWipe(t)
		local k = ease((t - EV.wipe) / (EV.wipeEnd - EV.wipe))
		local x = S:PointToObjectSpace(onBlade(k)).X
		return S * V3(2.4 + x * 0.35, 4.4, 13.2 - 0.7 * k), S * V3(x * 0.5, 3.6, 0.6), 51
	end
	-- him and the enemy face to face, from the side
	local function shotDuel(t)
		local k = ease((t - EV.wipeEnd) / 0.5)
		local z = groupZ or dashLen * 0.45
		return S * V3(math.max(17, (z + 12) / WIDE) - 0.8 * k, 7.5, z / 2 + 4), S * V3(0, 3, z / 2 + 0.8), 58
	end
	-- the blade goes through: from ahead and above, on the diagonal, so him, the blade and the enemy are all in the picture
	local function shotPass(t)
		local k = ease((t - EV.dash) / (EV.cut - EV.dash))
		local z, x = aimZ or dashLen * 0.45, aimX or 0
		return S * V3(x + 14 + 3 * k, 9.2, z + 13.5 + 4.5 * k), S * V3(x, 2.7, z + 0.6 + 2 * k), 58 -- backs off as he comes at the lens
	end
	-- pulled back: the enemy he cut on one side, him with the blade out on the other; the ice bursts here
	local function shotHold(t)
		local k = ease((t - EV.cut) / (EV.leap - EV.cut))
		local z0, z1 = aimZ or dashLen * 0.45, dashLen * 0.84
		return S * V3(math.max(20, (z1 - z0 + 14) / WIDE) * (1 - 0.05 * k), 8.6, (z0 + z1) / 2 + 5), S * V3(0, 3.6, (z0 + z1) / 2 + 1), 60
	end
	local hill = 0 -- extra height for the domain camera when the ground rises where it stands (see pickSide)
	local function shotLeap(t)
		local k = ease((t - EV.leap) / 0.58)
		local c = O:PointToObjectSpace(root.Position)
		return O * V3(11 - 3 * k, 6.5 + 1.5 * k + hill * 0.55, 19 + 5 * k), O * V3(0, c.Y * 0.7 + 0.9, c.Z), 64
	end
	local function shotDomain(t)
		local u = math.max(0, t - EV.bloom)
		local k = 1 - 0.036 * (u - 0.6 * (1 - math.exp(-u / 0.6))) -- one slow push in, up to the glide back
		return O * (V3(0, 10 + hill, 42) * k), O * V3(0, 7.8, 0), 54 -- far enough for all 12 blades inside the bars, high enough to see him over the grass
	end
	-- neighbours are blended while he moves: { shot, blend from, blend to }
	local CHAIN = {
		{ shotWipe, EV.wipe - 0.27, EV.wipe + 0.40 }, { shotDuel, EV.wipeEnd - 0.12, EV.dash - 0.08 }, { shotPass, EV.dash - 0.10, EV.contact + 0.02 },
		{ shotHold, EV.contact + 0.02, EV.cut + 0.14 }, { shotLeap, EV.cutLand + 0.27, EV.leap + 0.36 }, { shotDomain, EV.star - 0.10, EV.bloom + 0.26 },
	}
	local SWING = 0.90 -- from the player's view round to the front
	local fromPos, fromLook, fromFov
	local side -- which way round, picked once: he is usually seen from exactly behind, where "the shorter way" flips every frame
	if cutIn then
		fromPos, fromFov = cam.CFrame.Position, cam.FieldOfView
		fromLook = fromPos + cam.CFrame.LookVector * math.max(4, (cam.Focus.Position - fromPos).Magnitude)
	end
	local camRay = RaycastParams.new()
	camRay.FilterType = Enum.RaycastFilterType.Exclude
	local function isWall(p) -- big in two directions; a light pillar or a tree trunk is not
		if p.Name:find("^Bark") or p.Name:find("Trunk") then return false end -- the firs are one mesh with their branches: big, but SkillCameraGuard fades them
		local s = p.Size
		return s.X + s.Y + s.Z - math.max(s.X, s.Y, s.Z) - math.min(s.X, s.Y, s.Z) > 9
	end
	-- how much of the way from the target out to the lens is free of walls (0.1 .. 1). wide: only the ground counts
	local function room(from, pos, wide)
		local skip, hit = { fxFolder, char, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters") }, nil
		for _ = 1, 10 do
			camRay.FilterDescendantsInstances = skip
			hit = workspace:Raycast(from, pos - from, camRay)
			local m = hit and hit.Instance:FindFirstAncestorOfClass("Model")
			local person = m and m:FindFirstChildOfClass("Humanoid")
			if not hit or not (person or not hit.Instance.CanCollide or hit.Instance.Transparency > 0.5 or (hit.Instance ~= workspace.Terrain and (wide or not isWall(hit.Instance)))) then break end
			table.insert(skip, person and m or hit.Instance)
			hit = nil
		end
		return hit and math.clamp((hit.Distance - 0.8) / math.max(1, (pos - from).Magnitude), 0.1, 1) or 1
	end
	-- the slash is filmed from ahead of him. With a rock or a wall right there the lens was squeezed onto his back and he ran out
	-- of the picture: then the same three shots are taken from behind, or from his other side, whichever has room
	local SLASH = { [shotDuel] = EV.hold, [shotPass] = EV.contact, [shotHold] = EV.cut }
	local LIFT = { [shotDuel] = 0.25, [shotPass] = 0.5, [shotHold] = 0.75 } -- up or down a hill: the shot goes along, or he leaves it at the top
	local rise = landG.Y - g0.Y
	local flipX, flipZ
	local function flipped(pos, look, x, z)
		local d = S:VectorToObjectSpace(pos - look)
		return look + S:VectorToWorldSpace(V3(d.X * x, d.Y, d.Z * z))
	end
	local function pickSide()
		local best = 0
		flipX, flipZ = 1, 1
		for _, f in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
			local least = 1
			for shot, t in SLASH do
				local pos, look = shot(t)
				local lift = V3(0, rise * LIFT[shot], 0)
				pos, look = pos + lift, look + lift
				least = math.min(least, room(look, flipped(pos, look, f[1], f[2]), false))
			end
			if least > best + 0.15 then best, flipX, flipZ = least, f[1], f[2] end
			if best >= 0.8 then break end
		end
		while hill < 30 and room(O * V3(0, 7.8, 0), O * V3(0, 10 + hill, 42), true) < 0.97 do hill += 5 end
	end
	local function take(shot, t)
		local pos, look, h = shot(t)
		if SLASH[shot] then
			if not flipX then pickSide() end
			local lift = V3(0, rise * LIFT[shot], 0)
			pos, look = flipped(pos, look, flipX, flipZ) + lift, look + lift
		end
		return pos, look, h
	end
	local reach = 1 -- how much of the way out the camera may go before a wall; eased, so it never snaps
	local function cameraAt(t, dt)
		local pos, look, h = shotCall(t)
		for _, c in CHAIN do
			local k = smoother((t - c[2]) / (c[3] - c[2]))
			if k >= 1 then pos, look, h = take(c[1], t)
			elseif k > 0 then
				local p2, l2, h2 = take(c[1], t)
				pos, look, h = pos:Lerp(p2, k), look:Lerp(l2, k), h + (h2 - h) * k
			end
		end
		local f = vfov(h)
		local k = smoother(t / SWING)
		if k < 1 then -- round him on an arc, never through him
			local a, b = S:PointToObjectSpace(fromPos), S:PointToObjectSpace(pos)
			local a0, a1 = math.atan2(a.X, a.Z), math.atan2(b.X, b.Z)
			local turn = (a1 - a0) % (2 * math.pi)
			if side == nil then
				side = turn > math.pi
				if turn > math.pi / 2 and turn < math.pi * 1.5 then -- both ways are fine: take the one without a rock in it
					local function free(way)
						local least = 1
						for _, u in { 0.3, 0.55, 0.8 } do
							local g = a0 + way * u
							least = math.min(least, room(root.Position + V3(0, 1.5, 0), S * V3(math.sin(g) * 13, a.Y + (b.Y - a.Y) * u, math.cos(g) * 13), false))
						end
						return least
					end
					local plus, minus = free(turn), free(turn - 2 * math.pi)
					if math.abs(plus - minus) > 0.15 then side = minus > plus end
				end
			end
			if side and turn > math.pi / 2 or turn > math.pi * 1.5 then turn -= 2 * math.pi end
			local r0, r1 = math.sqrt(a.X * a.X + a.Z * a.Z), math.sqrt(b.X * b.X + b.Z * b.Z)
			local ang, rad = a0 + turn * k, r0 + (r1 - r0) * k
			pos = S * V3(math.sin(ang) * rad, a.Y + (b.Y - a.Y) * k, math.cos(ang) * rad)
			look, f = fromLook:Lerp(look, k), fromFov + (f - fromFov) * k
		end
		-- walls and hills: never look from inside them. Posts, trees and monsters are faded by SkillCameraGuard instead
		local from = look -- not the body: it jumps 20 studs in the dash and would drag the lens along
		local wide = t > EV.leap -- the domain needs the full distance: buildings in the way fade too, only the ground stops the lens
		local free = room(from, pos, wide)
		reach += (free - reach) * (1 - math.exp(-(free < reach and 22 or 5) * dt))
		local lens = from:Lerp(pos, reach)
		if not wide and t > EV.wipeEnd then look = look:Lerp(root.Position, math.clamp((0.6 - reach) / 0.3, 0, 1)) end -- walls all round: at least keep him in the middle
		return CFrame.lookAt(lens, look), f
	end
	if cutIn then
		local Z2, BACK = EV.shatter + 0.35, 1.05 -- after the shatter: one glide back to the player, no cut
		local backFrom, backFov
		local active = true
		-- tells SkillCameraGuard what must stay visible: studs around him, studs behind him; the enemies he cuts never fade
		local kept = {}
		-- loot of the enemies he just killed: its light pillars and names stand right in the picture. Hidden here only, back at the end.
		-- The red attack warnings too (he can't be hurt during the scene); those come back as soon as the player is in control again
		local loot = {}
		local function hideLoot()
			for _, p in workspace:FindFirstChild("FX") and workspace.FX:GetChildren() or {} do
				if p:IsA("BasePart") and loot[p] == nil then
					local tag = p:FindFirstChildOfClass("BillboardGui")
					local pillar = p:IsA("Part") and p.Shape == Enum.PartType.Cylinder and p.Size.X == 16 and p.Size.Y < 0.7
					local warning = math.min(p.Size.X, p.Size.Y) < 0.3 and p.Color.R > 0.9 and p.Color.G < 0.25 and p.Color.B < 0.25
					if pillar or warning or (tag and p.Size.X < 1.5) then
						loot[p] = tag or false
						p.LocalTransparencyModifier = 1
						if tag then tag.Enabled = false end
					end
				end
			end
		end
		local function clear(on, radius, depth)
			lp:SetAttribute("SkillCam", on or nil)
			lp:SetAttribute("SkillCamRadius", radius)
			lp:SetAttribute("SkillCamDepth", depth)
		end
		local function release()
			clear(false)
			lp:SetAttribute("SkillCamSolo", nil)
			for _, m in kept do m:SetAttribute("SkillCamKeep", nil) end
			table.clear(kept)
			for p, tag in loot do
				p.LocalTransparencyModifier = 0
				if tag then tag.Enabled = true end
			end
			table.clear(loot)
		end
		clear(true, 4)
		at(0.2, function() if active then lp:SetAttribute("SkillCamSolo", true) end end) -- the wipe belongs to him and the sword
		at(EV.wipeEnd - 0.12, function() lp:SetAttribute("SkillCamSolo", nil) end)
		at(EV.wipeEnd, function() if active then clear(true, 7) end end)
		for _, when in { EV.wipeEnd - 0.15, EV.hold + 0.2, EV.dash - 0.05 } do -- they walk: look again
			at(when, function()
				for _, e in active and inPath() or {} do
					if not e.m:GetAttribute("SkillCamKeep") then e.m:SetAttribute("SkillCamKeep", true); table.insert(kept, e.m) end
				end
			end)
		end
		at(EV.leap - 0.05, function() if active then clear(true, 13, 9) end end)
		at(EV.leap + 0.4, function()
			for _, m in kept do m:SetAttribute("SkillCamKeep", nil) end
			table.clear(kept)
		end)
		bars(true, 0.35)
		cam.CameraType = Enum.CameraType.Scriptable
		RunService:BindToRenderStep("IceLotusCutIn", Enum.RenderPriority.Camera.Value + 1, function(dt)
			local t = os.clock() - t0
			if letGo then Z2 = math.min(Z2, t) end
			if t >= Z2 + BACK or not root.Parent or hum.Health <= 0 then
				active = false
				RunService:UnbindFromRenderStep("IceLotusCutIn")
				cam.CameraType = Enum.CameraType.Custom
				cam.FieldOfView = 70
				release()
				bars(false)
				return
			end
			if t >= Z2 then
				-- the player's camera is running again underneath; glide from the last shot into it. It keeps the direction we
				-- hand it, so the glide ends in exactly the view the player gets: nothing jumps when we let go
				if not backFrom then
					backFrom, backFov = cam.CFrame, cam.FieldOfView
					for p in loot do if p.Size.Y < 0.3 then p.LocalTransparencyModifier = 0 end end
					cam.CameraType = Enum.CameraType.Custom
					bars(false, BACK * 0.7)
					return
				end
				local goal, focus = cam.CFrame, cam.Focus.Position
				local x = math.clamp((t - Z2) / BACK, 0, 1)
				local k = x * x * x * (x * (6 * x - 15) + 10)
				local flatLook = backFrom.LookVector * Vector3.new(1, 0, 1)
				local look = (flatLook.Unit - Vector3.new(0, 0.2, 0)).Unit
				local to = CFrame.lookAt(focus - look * (goal.Position - focus).Magnitude, focus)
				cam.CFrame = backFrom:Lerp(to, k)
				cam.FieldOfView = backFov + (70 - backFov) * k
				return
			end
			cam.CameraType = Enum.CameraType.Scriptable
			hideLoot()
			local cf, f = cameraAt(t, dt)
			cam.CFrame = cf * CFrame.new(hum.CameraOffset)
			cam.FieldOfView = f
		end)
		task.delay(Z2 + BACK + 1, function()
			-- safety: never leave the camera stuck if the skill was interrupted
			-- (only if our cut-in never finished: never touch another system's cutscene camera)
			if not active then return end
			active = false
			release()
			pcall(function() RunService:UnbindFromRenderStep("IceLotusCutIn") end)
			if cam.CameraType == Enum.CameraType.Scriptable then cam.CameraType = Enum.CameraType.Custom end
			bars(false)
		end)
	end

	-- root motion: only the owner moves its own character (physics ownership), others see it replicated
	local moveConn
	if isMe then
		hum.AutoRotate = false
		lock(EV.finish)
		local ROOT = IceLotus.ROOT
		local function rootAt(t)
			t = IceLotus.warp(t)
			if BODY then return BODY.root(t) end
			for i = 1, #ROOT - 1 do
				local a, b = ROOT[i], ROOT[i + 1]
				if t >= a[1] and t <= b[1] then
					local u = (t - a[1]) / math.max(1e-4, b[1] - a[1])
					local e = (b[3] < a[3]) and u * u or 1 - (1 - u) ^ 3 -- falls accelerate, the rest snaps and settles
					return a[2] + (b[2] - a[2]) * (1 - (1 - u) ^ 3), a[3] + (b[3] - a[3]) * e
				end
			end
			return ROOT[#ROOT][2], ROOT[#ROOT][3]
		end
		-- the dash itself: snap to the enemy, crawl past it while the blade goes through, snap to the end
		local function pass(t)
			local z0, z1 = math.max(0, aimZ - 2.6), math.min(dashLen * 0.8, aimZ + 1.6)
			local T1, T2 = EV.contact - 0.12, EV.cut - 0.1
			local side = math.clamp(aimX + 2.3, -3, 5) -- he passes on its left: the blade is in his right hand
			local a, b = math.clamp((t - EV.dash) / (T1 - EV.dash), 0, 1), math.clamp((t - T2) / (EV.cut - T2), 0, 1)
			if t < T1 then return z0 * (1 - (1 - a) ^ 2), side * a end
			if t < T2 then return z0 + (z1 - z0) * (t - T1) / (T2 - T1), side end
			return z1 + (BODY and BODY.root(2.02) * scale - z1 or 0) * (1 - (1 - b) ^ 2), side * (1 - b)
		end
		-- held from the first moment, not only from the dash: the camera is fixed on the cast spot, and whoever cast it at a run
		-- used to run on, straight out of the picture. He glides onto the spot while the camera swings round, turning to the front.
		local HOLD_END = EV.flick + 0.25 -- the ground has thawed by then (rewriting the terrain can drop him through it)
		local standing = hum.HipHeight + root.Size.Y / 2
		if rootH > standing + 1 then rootH = standing end -- cast in the middle of a jump
		local from, spot = root.CFrame, flat.Rotation + Vector3.new(origin.Position.X, g0.Y + rootH, origin.Position.Z)
		local held, free = false, false
		moveConn = RunService.PreSimulation:Connect(function(dt)
			if os.clock() - t0 < EV.dash then aim(dt) end
			local t = os.clock() - t0
			if free or not root.Parent then return end
			-- putting the sword away or dying lets go at once
			if t > HOLD_END or hum.Health <= 0 or (tool and tool.Parent ~= char) then
				free = true
				letGo = t <= HOLD_END
				hum.PlatformStand = false
				unlock()
				return
			end
			if not held then held = true; hum.PlatformStand = true end
			if t < EV.dash - 0.02 then
				-- the way there slows down like a runner braking (the spot lies a few studs ahead of him, see onAction)
				root.CFrame = from.Rotation:Lerp(spot.Rotation, smooth01(t / 0.45)) + from.Position:Lerp(spot.Position, 1 - (1 - math.clamp(t / 0.45, 0, 1)) ^ 2)
				root.AssemblyLinearVelocity = Vector3.zero
				root.AssemblyAngularVelocity = Vector3.zero
				return
			end
			local fw, up = rootAt(t)
			fw *= scale
			local left = 0
			if BODY and t < EV.cut then fw, left = pass(math.max(t, EV.dash)) end
			local k = math.clamp(fw / math.max(1, dashLen), 0, 1)
			local y = g0.Y + (landG.Y - g0.Y) * k + rootH + up
			local p = origin.Position + dir * fw - flat.RightVector * left
			root.CFrame = CFrame.lookAt(Vector3.new(p.X, y, p.Z), Vector3.new(p.X, y, p.Z) + dir)
			root.AssemblyLinearVelocity = Vector3.zero
			root.AssemblyAngularVelocity = Vector3.zero
		end)
	end

	-- rim light on the caster so he reads against the dark domain
	local rim
	if tier >= 2 then
		rim = Instance.new("Highlight")
		rim.FillColor = C.ice
		rim.FillTransparency = 0.84
		rim.OutlineColor = C.pale
		rim.OutlineTransparency = 0.1
		rim.DepthMode = Enum.HighlightDepthMode.Occluded
		rim.Parent = char
	end

	-- key light: a soft white lamp between him and the camera, so his body and the blade read even in black clothes
	if near then
		local lamp = anchorPart("KeyLight", CFrame.new(root.Position))
		lamp.Parent = model
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(190, 215, 255), 13, 0, false
		l.Parent = lamp
		tw(l, 0.4, { Brightness = 0.8 })
		at(EV.bloom, function() tw(l, 0.3, { Brightness = 0.35 }) end)
		at(EV.shatter + 0.35, function() tw(l, 0.8, { Brightness = 0 }) end)
		local conn
		conn = RunService.RenderStepped:Connect(function()
			if not (lamp.Parent and root.Parent) then conn:Disconnect() return end
			local to = isMe and cam and (cam.CFrame.Position - root.Position) * Vector3.new(1, 0, 1) or root.CFrame.LookVector
			to = to.Magnitude > 0.1 and to.Unit or root.CFrame.LookVector
			lamp.CFrame = CFrame.new(root.Position + to * 7 + Vector3.new(0, 4.5, 0))
		end)
	end

	-- ===== charge
	at(EV.charge, function()
		if near then domainOn(isMe and 1 or 0.8) end
		if isMe then backdrop(root, g0.Y, EV.shatter + 0.3) end
		if near then -- glittering frost hangs in the air over the whole path
			local air = anchorPart("Air", CFrame.new(g0:Lerp(landG, 0.6) + Vector3.new(0, 9, 0)))
			air.Size = Vector3.new(54, 18, 54)
			air.Parent = model
			local e = emitter(air, { Texture = tex("glow"), Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
				Speed = NR(0.2, 0.9), SpreadAngle = Vector2.new(180, 180), Lifetime = NR(1.6, 2.6), Brightness = 1.6, Color = CS(C.white, C.pale),
				Size = NSK({ { 0, 0 }, { 0.2, 0.16 }, { 0.8, 0.13 }, { 1, 0 } }), Transparency = NS(0.1), Rate = 32 * tier })
			e:Emit(30 * tier)
			e.Enabled = true
			at(EV.shatter, function() e.Enabled = false end)
		end
		sfx("qi", root)
		if near then sfx("domain", root) end
		local disc, img = groundDisc(tex("formation"), g0, 13, 0.45, 160, 1.3)
		img.ImageColor3 = C.pale
		disc.Parent = model
		local frost = groundDisc(tex("frost"), g0, 14, 0.6, nil, 0.8)
		frost.Parent = model
		-- frost sucked into the caster
		local suck = Instance.new("Attachment")
		suck.Parent = root
		local e = emitter(suck, { Texture = tex("sparkle", tex("flare")), Shape = Enum.ParticleEmitterShape.Sphere,
			ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
			Speed = NR(14, 20), Lifetime = NR(0.45, 0.6), Size = NSK({ { 0, 0.1 }, { 0.6, 0.35 }, { 1, 0 } }),
			Transparency = NSK({ { 0, 1 }, { 0.2, 0.2 }, { 1, 0.4 } }), Color = CS(C.pale, C.ice), Brightness = 1.5,
			Rate = 70 * tier, Rotation = NR(0, 360) })
		e.Enabled = true
		local e2 = emitter(suck, { Texture = tex("streak", "rbxasset://textures/particles/sparkles_main.dds"), Shape = Enum.ParticleEmitterShape.Sphere,
			ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
			Speed = NR(22, 30), Lifetime = NR(0.35, 0.45), Size = NSK({ { 0, 0.5 }, { 1, 0.1 } }), Squash = NSK({ { 0, 3 }, { 1, 3 } }),
			Orientation = Enum.ParticleOrientation.VelocityParallel, Transparency = NSK({ { 0, 1 }, { 0.3, 0.2 }, { 1, 0.6 } }),
			Color = CS(C.pale), Brightness = 3, Rate = 30 * tier })
		e2.Enabled = true
		task.delay(EV.wipe + 0.1, function() e.Enabled = false; e2.Enabled = false; Debris:AddItem(suck, 0.8) end)
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness = C.ice, 14, 0
		light.Parent = root
		tw(light, 0.4, { Brightness = 0.8 })
		task.delay(EV.finish - 0.2, function() tw(light, 0.4, { Brightness = 0 }); Debris:AddItem(light, 0.5) end)
	end)

	-- ===== wipe: frost runs from the guard to the tip, the blade starts to glow
	at(EV.wipe, function()
		sfx("wipe", root)
		local WIPE_T = EV.wipeEnd - EV.wipe
		task.delay(WIPE_T - 0.15, function() sfx("wipe2", root) end)
		task.delay(WIPE_T + 0.03, function() sfx("glint", root) end)
		if not blade then return end
		local a = Instance.new("Attachment")
		a.Position = -axis * half * 0.8
		a.Parent = blade
		local e = emitter(a, { Texture = tex("glow", tex("flare")), Speed = NR(0.5, 2), Lifetime = NR(0.25, 0.4),
			Size = NSK({ { 0, 0.6 }, { 1, 0 } }), Transparency = NSK({ { 0, 0.5 }, { 1, 1 } }), Color = CS(C.pale, C.ice),
			Brightness = 1, Rate = 40, LockedToPart = false })
		e.Enabled = true
		local snow = emitter(a, { Texture = tex("snow"), Speed = NR(2, 5), Lifetime = NR(0.4, 0.8), SpreadAngle = Vector2.new(180, 180),
			Size = NSK({ { 0, 0.35 }, { 1, 0 } }), Transparency = NSK({ { 0, 0.3 }, { 1, 1 } }), Color = CS(C.pale), Brightness = 1,
			Rate = 12 * tier, Rotation = NR(0, 360), RotSpeed = NR(-120, 120), Drag = 3 })
		snow.Enabled = true
		tw(a, WIPE_T, { Position = axis * half * 0.95 }, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		-- glowing glaze stays on the blade for the whole skill
		local hl = Instance.new("Highlight")
		hl.FillColor = C.pale
		hl.OutlineColor = C.white
		hl.FillTransparency = 1
		hl.OutlineTransparency = 1
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = tool
		tw(hl, 0.35, { FillTransparency = 0.88, OutlineTransparency = 0.45 })
		task.delay(EV.finish - EV.wipe - 0.4, function() tw(hl, 0.4, { FillTransparency = 1, OutlineTransparency = 1 }); Debris:AddItem(hl, 0.5) end)
		task.delay(WIPE_T + 0.03, function()
			e.Enabled = false; snow.Enabled = false
			-- tip glint (kira)
			burst(a, { Texture = tex("sparkle", tex("flare")), Speed = NR(0), Lifetime = NR(0.28), Size = NSK({ { 0, 0 }, { 0.3, 3 }, { 1, 0 } }),
				Transparency = NSK({ { 0, 0 }, { 1, 0.3 } }), Color = CS(C.pale), Brightness = 2.5, LockedToPart = true, Rotation = NR(0), RotSpeed = NR(90) }, 1)
			Debris:AddItem(a, 0.8)
		end)
	end)

	-- ===== sword trail: the arcs of the cut, the spin and the flick
	if blade then
		-- the sword's own trail covers the whole blade and reads as a glass plate here: quiet while the skill draws its own
		for _, d in tool:GetDescendants() do
			if d:IsA("Trail") then
				local was = d.Transparency
				d.Transparency = NS(1)
				at(EV.finish, function() d.Transparency = was end)
			end
		end
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = axis * half * 0.97, axis * half * 0.55 -- only the tip draws: a thin arc, not a plate
		a.Parent, b.Parent = blade, blade
		local trail = Instance.new("Trail")
		trail.Attachment0, trail.Attachment1 = a, b
		trail.Color = CS(C.ice, C.deep)
		trail.Transparency = NSK({ { 0, 0.45 }, { 0.5, 0.75 }, { 1, 1 } })
		trail.WidthScale = NSK({ { 0, 1 }, { 1, 0.1 } })
		trail.LightEmission, trail.LightInfluence, trail.Brightness, trail.Lifetime, trail.MinLength = 0.6, 0, 1, 0.16, 0.05
		trail.FaceCamera, trail.Enabled = false, false
		trail.Parent = blade
		for _, w in { { EV.dash + 0.03, EV.cut + 0.3 }, { EV.leap + 0.05, EV.bloom }, { EV.flick - 0.36, EV.flick + 0.26 } } do
			at(w[1], function() trail.Enabled = true end)
			at(w[2], function() trail.Enabled = false end)
		end
		at(EV.finish, function() a:Destroy(); b:Destroy(); trail:Destroy() end)
	end

	-- ===== hold (stillness before the blink)
	at(EV.hold, function()
		if isMe and not cutIn then fov(60, 0.18) end
	end)

	-- ===== dash
	at(EV.dash, function()
		sfx("dash", root)
		if isMe and not cutIn then fov(82, 0.12, Enum.EasingStyle.Quad) end
		afterimage(char, 0.5, tier)
		task.delay(0.045, function() afterimage(char, 0.45, tier) end)
		if tier >= 2 then task.delay(0.09, function() afterimage(char, 0.4, tier) end) end
		-- speed streaks
		local a = Instance.new("Attachment")
		a.Parent = root
		local e = emitter(a, { Texture = tex("streak", "rbxasset://textures/particles/sparkles_main.dds"), Shape = Enum.ParticleEmitterShape.Box,
			Speed = NR(60, 90), Lifetime = NR(0.12, 0.2), Size = NSK({ { 0, 0.35 }, { 1, 0.1 } }), Squash = NSK({ { 0, 4 }, { 1, 4 } }),
			Orientation = Enum.ParticleOrientation.VelocityParallel, EmissionDirection = Enum.NormalId.Back,
			Transparency = NSK({ { 0, 0.2 }, { 1, 1 } }), Color = CS(C.white, C.pale), Brightness = 3, Rate = 120 * tier })
		e.Enabled = true
		task.delay(0.16, function() e.Enabled = false; Debris:AddItem(a, 0.4) end)
		-- frost spikes sprout along the path as he passes
		local step = tier >= 3 and 2.2 or (tier == 2 and 3 or 5)
		local n = math.floor(dashLen / step)
		for i = 1, n do
			local d = i * step
			local side = (i % 2 == 0) and 1 or -1
			local p = pathGround(origin.Position + dir * d + flat.RightVector * side * math.random(10, 26) / 10)
			local base = CFrame.lookAt(p, p + dir) * CFrame.Angles(math.rad(-20 + math.random(-10, 10)), 0, math.rad(-side * math.random(20, 40)))
			local c = crystal(model, base, math.random(30, 52) / 10, math.random(9, 14) / 10, 0.12 * (d / dashLen), 0.14, tier)
			if c then at(EV.bloom + 0.05, function() shatter(c, 1, p) end) end -- gone when the domain rises, as in the video
		end
	end)

	-- ===== contact: the blade goes through them in slow motion
	local cutOnes = {}
	at(EV.contact, function()
		sfx("cut", root)
		cutOnes = inPath()
		if isMe then shake(0.35, 0.16) end
		if near then impactFrame(false) end
		for i, e in cutOnes do
			if i > 5 then break end
			local c, size = e.m:GetBoundingBox()
			local mid = c.Position
			local w = math.clamp(math.max(size.X, size.Z) * 0.75, 3.5, 9)
			local along = (dir + flat.RightVector * 0.55 + Vector3.new(0, 0.16, 0)).Unit
			-- the cut line stays on the body until the ice bursts out of it
			needle(mid - along * w, mid + along * w, 0.5, C.white, EV.cutLand - EV.contact + 0.05, 2.4)
			needle(mid - along * w * 1.2, mid + along * w * 1.2, 1.7, C.ice, EV.cutLand - EV.contact + 0.05, 1.1)
			flatMesh("IceSlash", CFrame.lookAt(mid, mid + dir) * CFrame.Angles(0, 0, math.rad(9)), Vector3.new(3, 0.05, 3), Vector3.new(w * 2.1, 0.05, w * 2.1), 0.5, tex("slash"), C.white, 0)
			local holder = anchorPart("Contact", CFrame.new(mid))
			holder.Parent = model
			burst(holder, { Texture = tex("sparkle", tex("flare")), Speed = NR(0), Lifetime = NR(0.3), Size = NSK({ { 0, 1 }, { 0.3, 3.6 }, { 1, 0 } }),
				Transparency = NSK({ { 0, 0.05 }, { 1, 0.5 } }), Color = CS(C.pale), Brightness = 2.2, Rotation = NR(0, 45) }, 1)
			burst(holder, { Texture = tex("streak", "rbxasset://textures/particles/sparkles_main.dds"), Speed = NR(18, 42), SpreadAngle = Vector2.new(75, 75),
				EmissionDirection = Enum.NormalId.Front, Lifetime = NR(0.25, 0.55), Drag = 4, Size = NSK({ { 0, 0.45 }, { 1, 0 } }), Squash = NSK({ { 0, 2.5 }, { 1, 1 } }),
				Orientation = Enum.ParticleOrientation.VelocityParallel, Transparency = NSK({ { 0, 0 }, { 1, 0.6 } }), Color = CS(C.white, C.ice), Brightness = 2.5 }, 8 * tier)
			if tier >= 2 then
				local hl = Instance.new("Highlight")
				hl.FillColor, hl.OutlineColor, hl.DepthMode = C.pale, C.white, Enum.HighlightDepthMode.Occluded
				hl.FillTransparency, hl.OutlineTransparency = 0.35, 0
				hl.Adornee, hl.Parent = e.m, model
				tw(hl, 0.35, { FillTransparency = 0.8, OutlineTransparency = 0.2 })
				at(EV.cutLand, function() tw(hl, 0.25, { FillTransparency = 1, OutlineTransparency = 1 }); Debris:AddItem(hl, 0.3) end)
			end
		end
	end)

	-- ===== cut: he is past them, the slash hangs in the air along the whole path
	at(EV.cut, function()
		sfx("cut2", root)
		if isMe then shake(0.5, 0.18) end
		local mid = origin.Position + dir * (dashLen * 0.5)
		local y = root.Position.Y
		local cf = CFrame.lookAt(Vector3.new(mid.X, y + 0.6, mid.Z), Vector3.new(mid.X, y + 0.6, mid.Z) + dir) * CFrame.Angles(0, 0, math.rad(6))
		local p0, p1 = origin.Position + dir * -3, origin.Position + dir * (dashLen - 2)
		p0, p1 = Vector3.new(p0.X, y + 0.2, p0.Z), Vector3.new(p1.X, y + 0.2, p1.Z)
		needle(p0, p1, 0.4, C.pale, EV.cutLand - EV.cut + 0.1, 1.8)
		needle(p0, p1, 1.4, C.deep, 0.3, 1)
		flatMesh("IceSlash", cf, Vector3.new(3, 0.05, dashLen * 0.6), Vector3.new(9, 0.05, dashLen * 1.25), 0.45, tex("slash"), C.white, 0)
		flatMesh("IceSlash", cf * CFrame.new(0, -0.3, 0), Vector3.new(5, 0.05, dashLen * 0.8), Vector3.new(14, 0.05, dashLen * 1.45), 0.6, tex("slash"), C.ice, 0.35)
	end)

	-- ===== cutLand: the delayed cut explodes along the path
	at(EV.cutLand, function()
		sfx("crackle", root); sfx("cutHit", root)
		if isMe then shake(1, 0.3) end
		-- ice breaks out of everyone he cut
		for i, e in cutOnes do
			if i > 5 then break end
			local mid = e.m.Parent and e.m:GetBoundingBox().Position or S * e.p
			local g = pathGround(mid)
			local n = tier >= 3 and 7 or (tier == 2 and 5 or 3)
			for k = 1, n do
				local yaw = (k / n) * math.pi * 2 + math.random() * 0.5
				local out = CFrame.new(g) * CFrame.Angles(0, yaw, 0)
				local c = crystal(model, out * CFrame.new(0, -0.3, -0.7) * CFrame.Angles(math.rad(-math.random(18, 48)), 0, 0), math.random(65, 105) / 10, math.random(15, 23) / 10, k * 0.012, 0.1, tier)
				if c then at(EV.bloom + 0.05, function() shatter(c, tier, g) end) end
			end
			ring(g + Vector3.new(0, 0.25, 0), 3, 17, 0.4, C.white, 8)
			local holder = anchorPart("IceBurst", CFrame.new(mid))
			holder.Parent = model
			burst(holder, { Texture = tex("sparkle", tex("flare")), Speed = NR(0), Lifetime = NR(0.35), Size = NSK({ { 0, 2 }, { 0.25, 9 }, { 1, 0 } }),
				Transparency = NSK({ { 0, 0.1 }, { 1, 0.6 } }), Color = CS(C.pale), Brightness = 2, Rotation = NR(0, 45) }, 1)
			burst(holder, { Texture = tex("snow"), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NR(14, 34), SpreadAngle = Vector2.new(180, 180), Lifetime = NR(0.5, 1),
				Acceleration = Vector3.new(0, -28, 0), Drag = 2, Size = NSK({ { 0, 0.7 }, { 1, 0 } }), Transparency = NSK({ { 0, 0 }, { 1, 1 } }),
				Color = CS(C.white, C.ice), Brightness = 1.6, Rotation = NR(0, 360), RotSpeed = NR(-200, 200) }, 9 * tier)
		end
		local n = tier >= 3 and 6 or (tier == 2 and 4 or 2)
		for i = 1, n do
			local d = dashLen * (i - 0.5) / n
			local p = pathGround(origin.Position + dir * d)
			local holder = anchorPart("Burst", CFrame.new(p + Vector3.new(0, 2, 0)))
			holder.Parent = model
			burst(holder, { Texture = tex("burst", tex("flare")), FlipbookLayout = (TEX.burst ~= "" and Enum.ParticleFlipbookLayout.Grid4x4) or Enum.ParticleFlipbookLayout.None,
				FlipbookMode = Enum.ParticleFlipbookMode.OneShot, Speed = NR(0), Lifetime = NR(0.45), Size = NSK({ { 0, 3 }, { 1, 4.5 } }),
				Transparency = NSK({ { 0, 0.4 }, { 1, 1 } }), Color = CS(C.pale, C.ice), Brightness = 1, Rotation = NR(0, 360) }, 1)
			burst(holder, { Texture = tex("snow"), Speed = NR(10, 22), SpreadAngle = Vector2.new(60, 60), Lifetime = NR(0.5, 0.9),
				Acceleration = Vector3.new(0, -30, 0), Size = NSK({ { 0, 0.5 }, { 1, 0 } }), Transparency = NSK({ { 0, 0 }, { 1, 1 } }),
				Color = CS(C.pale, C.ice), Brightness = 1, Rotation = NR(0, 360), RotSpeed = NR(-200, 200), Drag = 2 }, 4 * tier)
			-- spikes erupting out of the cut line (they shatter when he lands)
			local base = CFrame.lookAt(p, p + dir) * CFrame.Angles(math.rad(math.random(-25, 25)), 0, math.rad(math.random(-30, 30)))
			local c = crystal(model, base, math.random(60, 90) / 10, math.random(13, 20) / 10, (i - 1) * 0.025, 0.12, tier)
			if c then at(EV.bloom + 0.05, function() shatter(c, tier, p) end) end
		end
	end)

	-- ===== leap: shock ring at the take-off + ice spiral around him
	at(EV.leap, function()
		sfx("leap", root)
		local p = groundAt(root.Position, char)
		ring(p + Vector3.new(0, 0.2, 0), 4, 20, 0.45, C.pale)
		for k = 0, (tier >= 2 and 1 or 0) do
			local h = template("IceHelix")
			if h then
				h.Material = Enum.Material.Neon
				h.Color = k == 0 and C.white or C.ice
				h.TextureID = tex("ribbon", "")
				h.Transparency = 0.15
				h.Size = Vector3.new(5, 10, 5)
				h.Parent = model
				local spin0 = os.clock()
				local conn
				conn = RunService.RenderStepped:Connect(function()
					local a = os.clock() - spin0
					if a > 0.5 or not h.Parent then conn:Disconnect(); h:Destroy() return end
					h.CFrame = CFrame.new(root.Position + Vector3.new(0, -1 + a * 4, 0)) * CFrame.Angles(0, a * 22 + k * math.pi, 0)
					h.Transparency = 0.15 + 0.85 * (a / 0.5) ^ 2
				end)
			end
		end
	end)

	-- ===== star: light spears burst out of the apex
	at(EV.star, function()
		sfx("star", root)
		local apex = tipPos()
		local n = tier >= 3 and 14 or (tier == 2 and 9 or 6)
		local face = cam and CFrame.lookAt(apex, cam.CFrame.Position) or CFrame.new(apex)
		for i = 1, n do -- rays in the plane that faces the viewer
			local yaw = (i / n) * math.pi * 2 + (math.random() - 0.5) * 0.2
			local d = face:VectorToWorldSpace(Vector3.new(math.cos(yaw), math.sin(yaw), 0))
			needle(apex + d * 1.2, apex + d * (i % 3 == 0 and 15 or math.random(6, 11)), 0.4, C.pale, 0.34, 1.8)
		end
		local holder = anchorPart("Star", CFrame.new(apex))
		holder.Parent = model
		burst(holder, { Texture = tex("sparkle", tex("flare")), Speed = NR(0), Lifetime = NR(0.35), Size = NSK({ { 0, 1 }, { 0.25, 8 }, { 1, 0 } }),
			Transparency = NSK({ { 0, 0.1 }, { 1, 0.4 } }), Color = CS(C.pale), Brightness = 2, Rotation = NR(0, 45) }, 1)
		if near then impactFrame(false) end
	end)

	-- ===== plunge: a falling beam of light
	at(EV.plunge, function()
		local top = landG + Vector3.new(0, 34, 0)
		needle(top, landG, 3, C.deep, 0.45, 1.2)
		needle(top, landG, 0.8, C.pale, 0.4, 2)
	end)

	-- ===== bloom: the Frozen Domain rises around him
	at(EV.bloom, function()
		sfx("bloomHit", root); sfx("bloomIce", root)
		SwordCombo.HitStop(char, 0.14)
		if near then impactFrame(true) end
		if isMe then
			shake(1.6, 0.45)
			if not cutIn then fov(68, 0.5) end
		elseif near then
			shake(0.7, 0.3)
		end
		ring(landG + Vector3.new(0, 0.25, 0), 4, 34, 0.5, C.white, 9)
		domainFx = FrozenDomain.play({ origin = O, parent = model, tier = tier, hold = KNEEL, landedAt = t0 + EV.bloom })
		if near then domainGlow(true, 0.5) end
		local holder = anchorPart("Bloom", CFrame.new(landG + Vector3.new(0, 1, 0)))
		holder.Parent = model
		burst(holder, { Texture = tex("sparkle", tex("flare")), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NR(20, 45), SpreadAngle = Vector2.new(180, 180),
			Lifetime = NR(0.6, 1.4), Drag = 3, Acceleration = Vector3.new(0, -6, 0), Size = NSK({ { 0, 0.5 }, { 1, 0 } }),
			Transparency = NSK({ { 0, 0.1 }, { 1, 0.4 } }), Color = CS(C.pale, C.ice), Brightness = 2, Rotation = NR(0, 90) }, 14 * tier)
	end)

	-- ===== creak: the ice lights up just before it breaks (FrozenDomain does the light)
	at(EV.shatter - 0.35, function()
		sfx("creak", root)
		if isMe then shake(0.3, 0.35) end
	end)

	-- ===== shatter
	at(EV.shatter, function()
		sfx("shatter", root); sfx("shatter2", root)
		if near then impactFrame(true) end
		if isMe then
			shake(1.3, 0.4)
			if not cutIn then fov(74, 0.6) end
		elseif near then
			shake(0.6, 0.3)
		end
		ring(landG + Vector3.new(0, 0.3, 0), 6, 48, 0.6, C.white, 9)
		local holder = anchorPart("Shatter", CFrame.new(landG + Vector3.new(0, 3, 0)))
		holder.Parent = model
		burst(holder, { Texture = tex("sparkle", tex("flare")), Shape = Enum.ParticleEmitterShape.Sphere, Speed = NR(25, 60), SpreadAngle = Vector2.new(180, 180),
			Lifetime = NR(0.8, 1.8), Drag = 2.5, Acceleration = Vector3.new(0, -8, 0), Size = NSK({ { 0, 0.6 }, { 1, 0 } }),
			Transparency = NSK({ { 0, 0.1 }, { 1, 0.4 } }), Color = CS(C.pale, C.ice), Brightness = 2, Rotation = NR(0, 90), RotSpeed = NR(-90, 90) }, 30 * tier)
		if near then task.delay(0.35, function() domainOff(1) end) end
	end)

	-- ===== flick: frost shaken off the blade
	at(EV.flick, function()
		sfx("flick", root)
		if isMe and not cutIn then fov(70, 0.6) end
		if blade then
			local a = Instance.new("Attachment")
			a.Position = axis * half * 0.5
			a.Parent = blade
			burst(a, { Texture = tex("snow"), Speed = NR(10, 20), SpreadAngle = Vector2.new(35, 35), Lifetime = NR(0.4, 0.8), Drag = 3,
				Size = NSK({ { 0, 0.4 }, { 1, 0 } }), Transparency = NSK({ { 0, 0 }, { 1, 1 } }), Color = CS(C.white, C.pale), Brightness = 4,
				Rotation = NR(0, 360), RotSpeed = NR(-200, 200) }, 14 * tier)
			Debris:AddItem(a, 1)
		end
	end)

	-- ===== end + cleanup (also if he dies or the char is removed mid-skill)
	at(EV.finish, function()
		if rim then tw(rim, 0.4, { FillTransparency = 1, OutlineTransparency = 1 }); Debris:AddItem(rim, 0.5) end
		if moveConn then moveConn:Disconnect() end
		if isMe and hum.Parent then hum.AutoRotate = true; hum.PlatformStand = false end
		playing[char] = nil
		Debris:AddItem(model, 1.2)
	end)
end

Remote.OnClientEvent:Connect(function(what, caster, origin, scale)
	if what == "play" and typeof(caster) == "Instance" and caster:IsA("Player") and typeof(origin) == "CFrame" then
		play(caster, origin, math.clamp(tonumber(scale) or 1, 0.1, 1))
	end
end)

-- ---------------------------------------------------------------- input (only while an Ice sword is held)
local ACTION = "IceLotusCast"
local readyAt = 0
local function iceTool()
	local char = lp.Character
	local t = char and char:FindFirstChildOfClass("Tool")
	return t and t:GetAttribute("Element") == "Ice" and t or nil
end
-- where he comes to a stand: at a run a few studs ahead, not where the server still sees him (that is ~5 studs behind)
local function castSpot()
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	local hum = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
	if not (root and hum) then return nil end
	local function down(p) -- on his feet, also when he casts it in a jump: the hitboxes start at this height
		return Vector3.new(p.X, math.min(p.Y, groundAt(p, lp.Character).Y + hum.HipHeight + root.Size.Y / 2), p.Z)
	end
	local v = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
	if v.Magnitude < 4 then return down(root.Position) end
	local ahead = v.Unit * math.min(v.Magnitude * (0.2 + math.min(lp:GetNetworkPing(), 0.15)), 9)
	local rp = RaycastParams.new()
	rp.FilterDescendantsInstances = { lp.Character, fxFolder, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters") }
	if workspace:Raycast(root.Position, ahead + v.Unit * 2, rp) then return down(root.Position) end -- not into a wall
	if math.abs(groundAt(root.Position + ahead, lp.Character).Y - groundAt(root.Position, lp.Character).Y) > 2.5 then return down(root.Position) end -- not over an edge
	return down(root.Position + ahead)
end
local function onAction(_, state)
	if state ~= Enum.UserInputState.Begin then return Enum.ContextActionResult.Pass end
	if not iceTool() or os.clock() < readyAt then return Enum.ContextActionResult.Pass end
	if lp:GetAttribute("SkillLock") or lp:GetAttribute("Casting") or lp:GetAttribute("Meditating") or lp:GetAttribute("Flying") then
		return Enum.ContextActionResult.Pass
	end
	readyAt = os.clock() + IceLotus.COOLDOWN
	lock(0.8) -- until the server answers; play() then holds it for the whole skill
	local cam = workspace.CurrentCamera
	Remote:FireServer("cast", cam and cam.CFrame.LookVector or Vector3.new(0, 0, -1), castSpot())
	return Enum.ContextActionResult.Sink
end
local bound = false
local function refresh()
	local want = iceTool() ~= nil
	if want then warmUp() end
	if want and not bound then
		bound = true
		CAS:BindAction(ACTION, onAction, true, Enum.KeyCode.V, Enum.KeyCode.ButtonY)
		CAS:SetTitle(ACTION, "冰域")
		CAS:SetPosition(ACTION, UDim2.new(1, -170, 1, -190))
	elseif not want and bound then
		bound = false
		CAS:UnbindAction(ACTION)
	end
end
local function hookChar(char)
	char.ChildAdded:Connect(function(c) if c:IsA("Tool") then refresh() end end)
	char.ChildRemoved:Connect(function(c) if c:IsA("Tool") then refresh() end end)
	refresh()
end
if lp.Character then hookChar(lp.Character) end
lp.CharacterAdded:Connect(hookChar)
