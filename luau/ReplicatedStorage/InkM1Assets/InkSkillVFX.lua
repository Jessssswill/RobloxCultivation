-- InkSkillVFX (ModuleScript) -> ReplicatedStorage.InkM1Assets.InkSkillVFX
-- Client-side visuals for the Ink Brush skill + ultimate. Reuses your HybridAccents emitters when present.
local Tween = game:GetService("TweenService")
local Run = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")

local assets = script.Parent
local lp = Players.LocalPlayer
local INK = Color3.fromRGB(15, 12, 22)
local EDGE = Color3.fromRGB(157, 149, 169)
local INK_TEX = "rbxassetid://15398097961"

local VFX = {}
local lib
local building = false
local retryAfter = 0
local staticMeshes = {}


---------------------------------------------------------------- helpers
local function container()
	local f = workspace:FindFirstChild("InkSkillFX")
	if not f then
		f = Instance.new("Folder")
		f.Name = "InkSkillFX"
		f.Parent = workspace
	end
	return f
end

local function groundAt(pos)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { container(), lp.Character }
	local hit = workspace:Raycast(pos + Vector3.yAxis * 4, Vector3.new(0, -60, 0), params)
	return hit and hit.Position or (pos - Vector3.new(0, 3, 0))
end

local function disc(parent, pos, diameter, thickness, color, transparency)
	-- Cylinder whose axis is vertical: Size.X is the height.
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.Color = color
	p.Transparency = transparency
	p.Size = Vector3.new(thickness, diameter, diameter)
	p.CFrame = CFrame.new(pos) * CFrame.Angles(0, 0, math.rad(90))
	p.Parent = parent
	return p
end

local function tween(obj, time, props, style, dir)
	local t = Tween:Create(obj, TweenInfo.new(time, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props)
	t:Play()
	return t
end

---------------------------------------------------------------- mesh building
-- Existing mesh assets keep this kit compatible with experiences without editable APIs.
local function buildAll()
 local function smear(name,color,alpha,size)
  local source=assets.Smears:FindFirstChild("Smear1")
  source=source and source:FindFirstChild("Start")
  assert(source and source:IsA("MeshPart"),"Authored ink smear missing")
  local part=source:Clone()
  part:ClearAllChildren()
  part.Name=name part.Size=size part.Color=color part.Transparency=alpha
  part.Anchored=true part.CanCollide=false part.CanTouch=false part.CanQuery=false
  part.CastShadow=false part.DoubleSided=true part.Material=Enum.Material.SmoothPlastic
  return part
 end
 local L={}
 L.Crescent=smear("Crescent",INK,.05,Vector3.new(1.8,.035,2.4))
 L.CrescentEdge=smear("CrescentEdge",EDGE,.25,Vector3.new(1.86,.03,2.46))
 L.Stroke=smear("Stroke",INK,.04,Vector3.new(.32,.035,2))
 L.StrokeEdge=smear("StrokeEdge",EDGE,.2,Vector3.new(.36,.03,2.05))
 local dome=Instance.new("Part") dome.Name="Dome" dome.Shape=Enum.PartType.Ball
 dome.Size=Vector3.one*2 dome.Color=INK dome.Transparency=.65
 dome.Anchored=true dome.CanCollide=false dome.CanTouch=false dome.CanQuery=false dome.CastShadow=false
 L.Dome=dome
 return L
end

local function build()
	if lib then return lib end
 if os.clock()<retryAfter then return nil end
	if building then
		while building do task.wait() end
		return lib
	end
	building = true
 local firstResource=#staticMeshes
	local ok, result = pcall(buildAll)
	building = false
	if not ok then
  for i=#staticMeshes,firstResource+1,-1 do staticMeshes[i]:Destroy() table.remove(staticMeshes,i) end
  retryAfter=os.clock()+10
		warn("[InkSkillVFX] mesh build failed: " .. tostring(result))
		return nil
	end
	lib = result
	return lib
end
VFX.Preload = build

---------------------------------------------------------------- particles
local function fallbackEmitter(kind)
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Enabled = false
	e.LightEmission = 0
	e.LightInfluence = 0
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(INK, Color3.fromRGB(58, 52, 65))
	e.Rotation = NumberRange.new(-180, 180)
	if kind == "drops" then
		e.Lifetime = NumberRange.new(0.3, 0.7)
		e.Speed = NumberRange.new(14, 30)
		e.SpreadAngle = Vector2.new(70, 70)
		e.Acceleration = Vector3.new(0, -60, 0)
		e.Size = NumberSequence.new(0.5, 0)
		e.Transparency = NumberSequence.new(0.05, 1)
	else
		e.Lifetime = NumberRange.new(0.6, 1.1)
		e.Speed = NumberRange.new(2, 8)
		e.SpreadAngle = Vector2.new(180, 180)
		e.Drag = 2
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5), NumberSequenceKeypoint.new(1, 6) })
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 1) })
	end
	return e
end

local DEFAULT_NAMES = { "InkFragments", "InkWispA", "GroundSmoke" }

local function puff(pos, count, names)
	local host = Instance.new("Part")
	host.Anchored = true
	host.CanCollide = false
	host.CanTouch = false
	host.CanQuery = false
	host.Transparency = 1
	host.Size = Vector3.one
	host.Position = pos
	host.Parent = container()
	Debris:AddItem(host, 4)
	local accents = assets:FindFirstChild("HybridAccents")
	local used = false
	for _, n in names or DEFAULT_NAMES do
		local src = accents and accents:FindFirstChild(n)
		if src and src:IsA("ParticleEmitter") then
			local e = src:Clone()
			e.Enabled = false
			e.Parent = host
			e:Emit(count)
			used = true
		end
	end
	if not used then
		local d = fallbackEmitter("drops")
		d.Parent = host
		d:Emit(count)
		local m = fallbackEmitter("mist")
		m.Parent = host
		m:Emit(math.ceil(count * 0.4))
	end
end
VFX.Puff = puff

---------------------------------------------------------------- camera shake + screen grade
local shakeToken = 0
function VFX.Shake(origin, power, duration)
	local cam = workspace.CurrentCamera
	local hum = lp.Character and lp.Character:FindFirstChildOfClass("Humanoid")
	if not cam or not hum then return end
	power *= math.clamp(1 - (cam.CFrame.Position - origin).Magnitude / 150, 0, 1)
	if power < 0.02 then return end
	shakeToken += 1
	local token = shakeToken
	local t0 = os.clock()
	task.spawn(function()
		while os.clock() - t0 < duration and token == shakeToken and hum.Parent do
			local k = 1 - (os.clock() - t0) / duration
			hum.CameraOffset = Vector3.new((math.random() - 0.5) * power * k, (math.random() - 0.5) * power * k, 0)
			task.wait()
		end
		if token == shakeToken and hum.Parent then hum.CameraOffset = Vector3.zero end
	end)
end

local domes = {}
local flash = 0
local cc, ccConn, weight = nil, nil, 0

local function ensureGrade()
	if ccConn then return end
	cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "InkDomainGrade"
	cc.Parent = Lighting
	ccConn = Run.RenderStepped:Connect(function(dt)
		local cam = workspace.CurrentCamera
		local inside = false
		local now = os.clock()
		for key, d in domes do
			if now > d.untilTime then
				domes[key] = nil
			elseif cam and (cam.CFrame.Position - d.origin).Magnitude < d.radius then
				inside = true
			end
		end
		weight += ((inside and 1 or 0) - weight) * (1 - math.exp(-6 * dt))
		flash = math.max(0, flash - dt * 2.2)
		cc.Saturation = -weight
		cc.Contrast = 0.3 * weight
		cc.Brightness = -0.04 * weight + flash * 0.9
		cc.TintColor = Color3.new(1, 1, 1):Lerp(Color3.fromRGB(215, 208, 225), weight)
		if next(domes) == nil and weight < 0.01 and flash < 0.01 then
			ccConn:Disconnect()
			ccConn = nil
			cc:Destroy()
			cc = nil
		end
	end)
end

local function flashScreen(origin, radius)
	local cam = workspace.CurrentCamera
	if cam and (cam.CFrame.Position - origin).Magnitude < radius then
		flash = 1
		ensureGrade()
	end
end

---------------------------------------------------------------- effects
function VFX.InkHit(pos)
	puff(pos, 10, { "InkFragments", "InkWispA" })
	local ball = Instance.new("Part")
	ball.Shape = Enum.PartType.Ball
	ball.Anchored = true
	ball.CanCollide = false
	ball.CanTouch = false
	ball.CanQuery = false
	ball.CastShadow = false
	ball.Material = Enum.Material.SmoothPlastic
	ball.Color = EDGE
	ball.Transparency = 0.3
	ball.Size = Vector3.one
	ball.Position = pos
	ball.Parent = container()
	tween(ball, 0.18, { Size = Vector3.one * 6, Transparency = 1 })
	Debris:AddItem(ball, 0.3)
end

function VFX.Wave(origin, dir, range, speed, tilt)
	task.spawn(function()
		local L = build()
		if not L then return end
		local fx = container()
		local main, edge = L.Crescent:Clone(), L.CrescentEdge:Clone()
		main.Parent = fx
		edge.Parent = fx
		local base = L.Crescent.Size
		local frame = CFrame.lookAt(origin, origin + dir) * CFrame.new(0, 1.4, 0)
		local roll = CFrame.Angles(0, 0, math.rad(tilt))
		local t0 = os.clock()
		local nextSplat = 0
		VFX.Shake(origin, 0.12, 0.15)
		local conn
		conn = Run.RenderStepped:Connect(function()
			local age = os.clock() - t0
			local travelled = age * speed
			local dist = math.min(travelled, range)
			local radius = 6 + 3.5 * (dist / range)
			local cf = frame * CFrame.new(0, 0, -dist) * roll
			main.CFrame = cf * CFrame.Angles(math.pi/2,0,0)
			edge.CFrame = cf * CFrame.Angles(math.pi/2,0,0)
			main.Size = base * radius
			edge.Size = base * radius
			local fade = math.clamp((travelled - range * 0.75) / (range * 0.25 + 10), 0, 1)
			main.Transparency = 0.04 + 0.96 * fade * fade
			edge.Transparency = 0.2 + 0.8 * fade * fade
			if travelled >= range + 10 then
				conn:Disconnect()
				main:Destroy()
				edge:Destroy()
				return
			end
			if dist < range and age >= nextSplat then
				nextSplat = age + 0.045
				local g = groundAt(cf.Position)
				local d = 2.5 + math.random() * 2.5
				local splat = disc(fx, g + Vector3.yAxis * 0.05, d, 0.06, INK, 0.1)
				tween(splat, 0.55, { Size = Vector3.new(0.06, d * 1.3, d * 1.3), Transparency = 1 })
				Debris:AddItem(splat, 0.7)
				if math.random() < 0.35 then puff(g + Vector3.yAxis * 0.5, 2, { "InkFragments" }) end
			end
		end)
	end)
end

function VFX.UltStart(origin, radius, duration)
	task.spawn(function()
		local L = build()
		if not L then return end
		local fx = container()
		local g = groundAt(origin)
		local seal = disc(fx, g + Vector3.yAxis * 0.06, 1, 0.12, INK, 0.1)
		local ring = disc(fx, g + Vector3.yAxis * 0.04, 1.5, 0.1, EDGE, 0.35)
		tween(seal, 0.9, { Size = Vector3.new(0.12, radius * 2, radius * 2) }, Enum.EasingStyle.Quint)
		tween(ring, 0.9, { Size = Vector3.new(0.1, radius * 2 + 2, radius * 2 + 2) }, Enum.EasingStyle.Quint)

		local dome = L.Dome:Clone()
		local base = L.Dome.Size
		dome.CFrame = CFrame.new(g)
		dome.Size = base * 0.1
		dome.Parent = fx
		tween(dome, 1.0, { Size = base * radius }, Enum.EasingStyle.Quint)

		domes[dome] = { origin = g, radius = radius, untilTime = os.clock() + duration - 0.3 }
		ensureGrade()
		VFX.Shake(g, 0.35, 0.5)

		for i = 1, 10 do
			task.delay(i * 0.06, function()
				local a = math.random() * math.pi * 2
				local r = radius * (0.5 + math.random() * 0.45)
				puff(g + Vector3.new(math.cos(a) * r, 0.5, math.sin(a) * r), 6, { "GroundSmoke", "GroundInk" })
			end)
		end

		task.delay(math.max(0.5, duration - 0.6), function()
			tween(dome, 0.6, { Transparency = 1, Size = base * radius * 1.08 })
			tween(seal, 0.6, { Transparency = 1 })
			tween(ring, 0.6, { Transparency = 1 })
		end)
		Debris:AddItem(dome, duration + 0.2)
		Debris:AddItem(seal, duration + 0.2)
		Debris:AddItem(ring, duration + 0.2)
	end)
end

local function stroke(g, scale, tilt, rng)
	local L = lib
	local fx = container()
	local cam = workspace.CurrentCamera
	local center = g + Vector3.yAxis * (scale * 1.1)
	local toCam = cam and Vector3.new(cam.CFrame.Position.X - g.X, 0, cam.CFrame.Position.Z - g.Z) or Vector3.zAxis
	if toCam.Magnitude < 0.1 then toCam = Vector3.zAxis end
	local frame = CFrame.lookAt(center, center + toCam.Unit) * CFrame.Angles(0, math.rad(rng:NextNumber(-25, 25)), 0) * CFrame.Angles(0, 0, math.rad(tilt))
	local base = L.Stroke.Size
	for _, key in { "Stroke", "StrokeEdge" } do
		local p = L[key]:Clone()
		p.CFrame = frame * CFrame.Angles(math.pi/2,0,0)
		p.Size = base * Vector3.new(scale, scale * 0.2, scale)
		p.Parent = fx
		tween(p, 0.07, { Size = base * scale })
		task.delay(0.14, function()
			tween(p, 0.25, { Transparency = 1 })
		end)
		Debris:AddItem(p, 0.6)
	end
end

function VFX.UltStrike(point, tilt, seed)
	task.spawn(function()
		if not build() then return end
		local rng = Random.new(seed or 1)
		local g = groundAt(point)
		stroke(g, 5.5 + rng:NextNumber(0, 2), tilt, rng)
		local fx = container()
		local blot = disc(fx, g + Vector3.yAxis * 0.05, 3, 0.06, INK, 0.1)
		tween(blot, 0.5, { Size = Vector3.new(0.06, 9, 9), Transparency = 1 })
		Debris:AddItem(blot, 0.7)
		puff(g + Vector3.yAxis * 0.5, 14)
		VFX.Shake(g, 0.3, 0.12)
	end)
end

function VFX.UltFinish(point, radius)
	task.spawn(function()
		if not build() then return end
		local rng = Random.new(os.clock() * 1000)
		local g = groundAt(point)
		local fx = container()
		stroke(g, 16, 14, rng)
		stroke(g, 14, -22, rng)

		local ring1 = disc(fx, g + Vector3.yAxis * 0.3, 4, 0.5, INK, 0.1)
		tween(ring1, 0.55, { Size = Vector3.new(0.5, radius * 2, radius * 2), Transparency = 1 })
		local ring2 = disc(fx, g + Vector3.yAxis * 0.2, 2, 0.3, EDGE, 0.3)
		tween(ring2, 0.4, { Size = Vector3.new(0.3, radius * 1.6, radius * 1.6), Transparency = 1 })
		local blot = disc(fx, g + Vector3.yAxis * 0.05, radius * 1.8, 0.08, INK, 0.15)
		task.delay(0.6, function() tween(blot, 1.4, { Transparency = 1 }) end)
		Debris:AddItem(ring1, 0.7)
		Debris:AddItem(ring2, 0.6)
		Debris:AddItem(blot, 2.2)

		for i = 1, 16 do
			local ang = (i / 16) * math.pi * 2 + rng:NextNumber(-0.2, 0.2)
			local dist = rng:NextNumber(0.18, 0.85) * radius
			local pos = g + Vector3.new(math.cos(ang) * dist, 0, math.sin(ang) * dist)
			local h = rng:NextNumber(6, 14) * (1 - dist / radius * 0.4)
			local d = rng:NextNumber(1.6, 3)
			task.delay(dist / radius * 0.18, function()
				local spike = disc(fx, pos + Vector3.yAxis * 0.25, d, 0.5, INK, 0)
				tween(spike, 0.28, { Size = Vector3.new(h, d * 0.6, d * 0.6), CFrame = CFrame.new(pos + Vector3.yAxis * h / 2) * CFrame.Angles(0, 0, math.rad(90)) }, Enum.EasingStyle.Quint)
				task.delay(0.3, function()
					tween(spike, 0.35, { Transparency = 1, Size = Vector3.new(h * 0.9, d * 0.2, d * 0.2) })
				end)
				Debris:AddItem(spike, 0.8)
				puff(pos + Vector3.yAxis * 0.5, 4, { "InkFragments" })
			end)
		end

		puff(g + Vector3.yAxis * 0.5, 30, { "InkFragments", "GroundPlume", "GroundSmoke", "InkWispA" })
		VFX.Shake(g, 1.5, 0.7)
		flashScreen(g, radius + 30)
	end)
end

---------------------------------------------------------------- network entry point
function VFX.Handle(action, ...)
	local args = { ... }
	if action == "Wave" then
		if args[1] ~= lp then VFX.Wave(args[2], args[3], args[4], args[5], args[6]) end
	elseif action == "UltStart" then
		VFX.UltStart(args[2], args[3], args[4])
	elseif action == "UltStrike" then
		VFX.UltStrike(args[1], args[2], args[3])
	elseif action == "UltFinish" then
		VFX.UltFinish(args[1], args[2])
	elseif action == "Hit" then
		VFX.InkHit(args[1])
	end
end

return VFX