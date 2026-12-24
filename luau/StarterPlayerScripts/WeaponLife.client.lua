-- LocalScript: StarterPlayer.StarterPlayerScripts.WeaponLife
-- Makes held swords feel alive instead of statue-stiff. Runs on this client for every character, so everyone sees it.
--  1. Tassel physics: a Tool with a skinned MeshPart "Tassel" (bones T0, T1, ... from the cord down, see
--     assets/Tassel/tassel_rig.py) gets a verlet chain: it lags behind swings, swings when you run, settles slowly,
--     and stays outside the sword body. Same maths as assets/Tassel/tassel_sim.py (the preview video); keep in step.
--  2. Grip sway: the sword lags a little when you turn or accelerate, overshoots and settles, and breathes at rest.
--  3. Stances: while only the default tool-hold animation plays, the sword arm and the sword's angle in the fist follow
--     springs between idle (relaxed, blade up-forward, breathing and small wrist fidgets), walk (arm swings with the
--     stride), run (blade trailing behind) and air. Fades out whenever an attack/skill animation plays.
-- Nothing here replicates; the server never sees these offsets (hitboxes are unaffected).
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")

local camera = workspace.CurrentCamera

local TASSEL = {
	gravity = 40, -- studs/s^2. Roblox's 196 makes cloth look snappy; ~40 reads as real weight at avatar scale
	damp = 0.985, -- per 1/60 s step
	stiff = 0.004, -- pull towards hanging straight down
	iters = 6,
	step = 1 / 60,
	maxSteps = 4, -- per frame, so a hitch doesn't explode the chain
	wind = 2.5, -- studs/s^2 of slow noise so it is never perfectly still
	range = 90, -- studs from the camera; farther tassels freeze, and so does anything behind the camera
	coarse = 35, -- beyond this half the iterations: nobody sees the difference
	bodyLength = 6.3, -- sword body capsule (studs at scale 1), from the pommel up
	bodyRadius = 0.16,
}

local SWAY = {
	yawPerTurn = 0.055, -- radians of lag per radian/s of turning
	pitchPerAccel = 0.004, -- radians per stud/s^2 of forward acceleration
	rollPerSide = 0.003,
	limit = math.rad(14),
	spring = 70, -- stiffness
	damping = 9,
	breathe = math.rad(1.3), -- idle wobble
	breatheHz = 0.28,
}

-- Stances, additive on top of the default "toolnone" hold (arm straight forward, ~79 deg at the shoulder). Degrees,
-- R15 Motor6D axes; X positive swings forward/up. grip = extra turn of the sword in the fist (RightGrip.C0), X positive
-- tips the blade up from the forearm line. Each joint follows its target on a spring, so changes overshoot a little and
-- settle like a real arm carrying weight. All of it fades out while an attack/skill animation plays.
local STANCE = {
	-- blade up-forward at ~40 deg, hand in front of the belly, turned a little outward so it stays off the face
	idle = { shoulder = Vector3.new(18, 0, 12), elbow = Vector3.new(28, 0, 0), grip = Vector3.new(128, -38, 0) },
	-- same carry while walking (the stride swing is added on top); lower would put the tip into the ground
	walk = { shoulder = Vector3.new(12, 0, 14), elbow = Vector3.new(24, 0, 0), grip = Vector3.new(158, -35, 0) },
	-- running: arm hangs back, blade turned behind and ~15 deg up. grip Y twists the sword around the forearm; going
	-- negative swings the blade out to the side on the way, so it never sweeps through the legs or the ground
	run = { shoulder = Vector3.new(-35, 0, 14), elbow = Vector3.new(10, 0, 0), grip = Vector3.new(280, -18, 0) }, -- 280 not -80: the springs then turn the blade over the top, never through the ground
	-- in the air: arm a little up, blade out and back
	air = { shoulder = Vector3.new(-15, 0, 40), elbow = Vector3.new(20, 0, 0), grip = Vector3.new(290, -20, 0) },
}
-- v3 2026-12-21: arm posed absolutely (low relaxed carry, refs K3/K5/P2) + small whole-body touches while standing
local BODY = {
	waist = Vector3.new(-3, -14, 0),
	neck = Vector3.new(0, 12, 0),
	leftShoulder = Vector3.new(-6, 0, -10),
	leftElbow = Vector3.new(18, 0, 0),
}
-- Every kind of sword can have its own posture, picked by the Element attribute of the Tool (will 2026-12-24). No entry = STANCE above.
-- Angles solved for the in-game torso (it leans 17 deg forward while moving) from tools/asset-scripts/PosturPedang, posture 2.
local STYLES = {
	default = { stance = STANCE, body = BODY, swing = 1, loose = 1, gripOffset = Vector3.zero },
	-- blade upright behind the arm, the other hand folded in front of the belly; when sprinting the blade tips back and the left arm runs along
	elegant = {
		stance = {
			idle = { shoulder = Vector3.new(-20, 0, 10), elbow = Vector3.new(8, 0, 0), grip = Vector3.new(215, -16, -75) },
			walk = { shoulder = Vector3.new(0, 0, 11), elbow = Vector3.new(8, 0, 0), grip = Vector3.new(219, -19, -82) },
			run = { shoulder = Vector3.new(-16, 0, 14), elbow = Vector3.new(10, 0, 0), grip = Vector3.new(255, -17, -76) },
			air = { shoulder = Vector3.new(-14, 0, 30), elbow = Vector3.new(14, 0, 0), grip = Vector3.new(246, -35, -57) },
		},
		body = { waist = Vector3.new(3, 6, 0), neck = Vector3.new(-2, -7, 0), leftShoulder = Vector3.zero, leftElbow = Vector3.zero },
		leftHand = { shoulder = Vector3.new(7, -59, 2), elbow = Vector3.new(60, 0, 0) },
		swing = 0.35, -- calm: the sword arm hardly swings
		loose = 0.25, -- and the wrist hardly plays, or the blade would rub through the sleeve
		gripOffset = Vector3.new(0.1, -0.22, 0), -- studs in the fist (right, forward): hilt at the back of the hand, so the blade clears the forearm
	},
}
local STYLE_OF = { Ice = "elegant", Lotus = "elegant" }
local MOTION = {
	spring = 55, -- joint spring stiffness
	damping = 10, -- < 2*sqrt(spring) so it overshoots slightly
	fade = 8, -- per second, hold weight in/out around attacks
	walkFrom = 2, -- studs/s: below this the idle stance
	runFrom = 19, -- studs/s: sprint (walk is 17, sprint 28)
	runFull = 25,
	strideRate = 0.75, -- radians of stride phase per stud moved
	walkSwing = 11, -- degrees of shoulder swing per stride
	runSwing = 6,
	breatheHz = 0.26,
	breathe = Vector3.new(2, 3, 3), -- shoulder, elbow, grip degrees
	wander = 5, -- slow wrist drift, degrees
	fidgetEvery = { 5, 9 }, -- seconds between small wrist turns while idle
	fidget = 22,
}

---------------------------------------------------------------------------------------------------------------------
-- tassel chains
---------------------------------------------------------------------------------------------------------------------
local chains = {} -- [MeshPart] = state

local function rotationBetween(a, b)
	local axis = a:Cross(b)
	local dot = math.clamp(a:Dot(b), -1, 1)
	if axis.Magnitude < 1e-6 then
		return dot > 0 and CFrame.identity or CFrame.fromAxisAngle(Vector3.xAxis, math.pi)
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(dot))
end

local function buildChain(tassel, handle)
	local bones, i = {}, 0
	while true do
		local b = tassel:FindFirstChild("T" .. i, true)
		if not (b and b:IsA("Bone")) then
			break
		end
		bones[#bones + 1] = b
		i += 1
	end
	if #bones < 2 then
		return nil
	end
	local scale = (tassel.Parent and tassel.Parent:GetAttribute("AppliedScale")) or 1
	for _, b in ipairs(bones) do -- back to the imported pose (scaled to the current weapon size) before reading it
		-- as imported; we overwrite bone CFrames. On the bone itself: a weak table forgets it while the sword is in the backpack
		local cf, was = b:GetAttribute("Rest"), b:GetAttribute("RestScale")
		if not cf then
			cf, was = b.CFrame, scale
			b:SetAttribute("Rest", cf)
			b:SetAttribute("RestScale", scale)
		end
		b.CFrame = cf - cf.Position + cf.Position * (scale / was)
	end
	local hcf = handle.CFrame
	local rest, restRot, len = {}, {}, {}
	for k, b in ipairs(bones) do
		rest[k] = hcf:PointToObjectSpace(b.WorldPosition)
		restRot[k] = (hcf:ToObjectSpace(b.WorldCFrame)).Rotation
	end
	local n = #bones
	local tipAttr = tassel:GetAttribute("TipLength") -- studs at scale 1
	local tipLen = tipAttr and tipAttr * scale or (rest[n] - rest[n - 1]).Magnitude
	rest[n + 1] = rest[n] + (rest[n] - rest[n - 1]).Unit * tipLen
	for k = 1, n do
		len[k] = (rest[k + 1] - rest[k]).Magnitude
	end
	local axis = (rest[1] - rest[n + 1]).Unit -- the tassel hangs along the sword axis in the rest pose
	local p, q = {}, {}
	for k = 1, n + 1 do
		p[k] = hcf:PointToWorldSpace(rest[k])
		q[k] = p[k]
	end
	return {
		tassel = tassel,
		handle = handle,
		bones = bones,
		rest = rest,
		restRot = restRot,
		len = len,
		axis = axis,
		z0 = rest[1]:Dot(axis) + 0.02,
		z1 = rest[1]:Dot(axis) + TASSEL.bodyLength * scale,
		radius = TASSEL.bodyRadius * scale,
		p = p,
		q = q,
		acc = 0,
		lastHandle = hcf,
		scale = scale,
		seed = math.random() * 100,
	}
end

-- ground: the tassel may rest on the floor but never sink into it (will 2026-10-31)
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Exclude
local groundAt = 0
local function refreshGroundFilter()
	local ex = {}
	for _, pl in ipairs(game:GetService("Players"):GetPlayers()) do
		if pl.Character then table.insert(ex, pl.Character) end
	end
	groundParams.FilterDescendantsInstances = ex
end
local function groundY(c, from)
	local now = os.clock()
	if not c.groundT or now - c.groundT > 0.1 then
		if now - groundAt > 1 then groundAt = now; refreshGroundFilter() end
		local hit = workspace:Raycast(from, Vector3.new(0, -14, 0), groundParams)
		c.ground = hit and hit.Position.Y or -math.huge
		c.groundT = now
	end
	return c.ground
end

local function stepChain(c, hcf, wind, iters)
	local p, q, len, n = c.p, c.q, c.len, #c.p
	local dt = TASSEL.step
	p[1] = hcf:PointToWorldSpace(c.rest[1])
	q[1] = p[1]
	local pull = (Vector3.new(0, -TASSEL.gravity, 0) + wind) * (dt * dt)
	for k = 2, n do
		local at = p[k]
		local np = at + (at - q[k]) * TASSEL.damp + pull
		q[k] = at
		p[k] = np:Lerp(p[k - 1] - Vector3.yAxis * len[k - 1], TASSEL.stiff)
	end
	-- the sword body (capsule along the axis through the grip origin) in world space, once per step instead of per point
	local o, axis, z0, z1, r = hcf.Position, hcf:VectorToWorldSpace(c.axis), c.z0, c.z1, c.radius
	local gy = groundY(c, p[1]) + 0.08
	for _ = 1, iters do
		for k = 1, n - 1 do
			local d = p[k + 1] - p[k]
			local L = math.max(d.Magnitude, 1e-6)
			local corr = d * ((L - len[k]) / L)
			if k == 1 then
				p[k + 1] -= corr
			else
				p[k] += corr * 0.5
				p[k + 1] -= corr * 0.5
			end
		end
		for k = 2, n do
			local rel = p[k] - o
			local on = axis * math.clamp(rel:Dot(axis), z0, z1)
			local off = rel - on
			local m = off.Magnitude
			if m < r then
				off = m > 1e-5 and off * (r / m) or axis:Cross(hcf.UpVector).Unit * r
				p[k] = o + on + off
			end
			if p[k].Y < gy then
				p[k] = Vector3.new(p[k].X, gy, p[k].Z)
			end
		end
	end
end

local function writeBones(c, hcf)
	local p = c.p
	for k, b in ipairs(c.bones) do
		local restA = hcf:VectorToWorldSpace(c.rest[k + 1] - c.rest[k]).Unit
		local d = p[k + 1] - p[k]
		if d.Magnitude > 1e-5 then
			local rot = rotationBetween(restA, d.Unit) * (hcf.Rotation * c.restRot[k])
			b.WorldCFrame = CFrame.new(p[k]) * rot
		end
	end
end

local function resetChain(c, hcf)
	for k = 1, #c.p do
		c.p[k] = hcf:PointToWorldSpace(c.rest[k])
		c.q[k] = c.p[k]
	end
	for _ = 1, 90 do
		stepChain(c, hcf, Vector3.zero, TASSEL.iters)
	end
end

local track
local function updateTassels(dt, now)
	camera = workspace.CurrentCamera or camera
	local camPos, camLook = camera.CFrame.Position, camera.CFrame.LookVector
	for tassel, c in pairs(chains) do
		local handle = c.handle
		if not (tassel.Parent and handle.Parent and tassel:IsDescendantOf(workspace)) then
			continue
		end
		local hcf = handle.CFrame
		local scale = (tassel.Parent:GetAttribute("AppliedScale")) or 1
		if scale ~= c.scale then -- weapon rescaled for this avatar: rebuild from the new rest pose
			chains[tassel] = nil
			task.defer(track, tassel)
			continue
		end
		local to = hcf.Position - camPos
		local dist = to.Magnitude
		if dist > TASSEL.range or (dist > 12 and to:Dot(camLook) < dist * 0.3) then
			c.asleep = true -- keeps lastHandle: the swords on the rack never move and simply go on where they stopped
			continue
		end
		local moved = (hcf.Position - c.lastHandle.Position).Magnitude
		if moved > 25 or (c.asleep and (moved > 0.2 or hcf.UpVector:Dot(c.lastHandle.UpVector) < 0.98)) then -- teleport/respawn
			resetChain(c, hcf)
			c.lastHandle = hcf
		end
		c.asleep = false
		local wind = Vector3.new(
			math.noise(now * 0.35, c.seed, 0),
			0,
			math.noise(0, c.seed, now * 0.35)
		) * TASSEL.wind
		c.acc += dt
		local n = math.min(math.floor(c.acc / TASSEL.step), TASSEL.maxSteps)
		c.acc = math.min(c.acc - n * TASSEL.step, TASSEL.step)
		for s = 1, n do
			stepChain(c, c.lastHandle:Lerp(hcf, s / n), wind, dist > TASSEL.coarse and TASSEL.iters // 2 or TASSEL.iters)
		end
		c.lastHandle = hcf
		writeBones(c, hcf)
	end
end

function track(tassel)
	if chains[tassel] or not tassel:IsA("BasePart") then
		return
	end
	local tool = tassel:FindFirstAncestorWhichIsA("Tool") or tassel.Parent
	-- sheathed copies (AttachScabbard) have no Handle; the Sword part shares the grip's axes and sits on the blade axis
	local handle = tool and (tool:FindFirstChild("Handle") or tool:FindFirstChild("Sword"))
	if not handle then
		return
	end
	local c = buildChain(tassel, handle)
	if c then
		chains[tassel] = c
		resetChain(c, handle.CFrame)
	end
end

---------------------------------------------------------------------------------------------------------------------
-- grip sway + relaxed hold, per character
---------------------------------------------------------------------------------------------------------------------
local rigs = {} -- [Model] = state

local function heldTool(char)
	local t = char:FindFirstChildWhichIsA("Tool")
	return t and t:FindFirstChild("Handle") and t
end

local function actionPlaying(animator)
	for _, tr in ipairs(animator:GetPlayingAnimationTracks()) do
		local pri = tr.Priority -- Core is the lowest priority but has the highest enum value (1000), so skip it
		if pri ~= Enum.AnimationPriority.Core and pri.Value >= Enum.AnimationPriority.Action.Value and tr.WeightCurrent > 0.1 then
			local name = tr.Animation and tr.Animation.Name or ""
			if name ~= "ToolNoneAnim" then
				return true
			end
		end
	end
	return false
end

local function rigState(char)
	local s = rigs[char]
	if s then
		return s
	end
	s = {
		ang = Vector3.zero, -- pitch, yaw, roll offsets
		vel = Vector3.zero,
		lastLook = nil,
		lastVel = Vector3.zero,
		hold = 0,
		pose = nil, -- { shoulder, elbow, grip } current spring values (degrees)
		poseVel = nil,
		air = 0,
		tool = nil,
		fold = 0, -- 0..1, left hand folded in front of the belly
		stride = 0,
		nextFidget = 0,
		fidgetT = -1,
		joints = {}, -- [joint name] = joint, looked up once
		busyAt = 0, -- next look at the playing animations
		busy = false,
		gripPose = CFrame.identity, -- written by updateHold, applied by updateSway
		phase = math.random() * 10,
		weld = nil,
		baseC0 = nil,
		written = nil,
	}
	rigs[char] = s
	return s
end

local function updateSway(char, s, dt, now)
	local root = char:FindFirstChild("HumanoidRootPart")
	local hand = char:FindFirstChild("RightHand") or char:FindFirstChild("Right Arm")
	local weld = hand and hand:FindFirstChild("RightGrip")
	if not (root and weld) then
		s.weld, s.lastLook = nil, nil
		return
	end
	-- base = the hand's grip attachment (where Roblox puts a fresh tool weld). Rebasing on weld.C0 compounded our own
	-- turn into the base (the sword ended up pointing backwards). If another script writes the weld (cutscene), back off.
	if weld ~= s.weld then
		s.weld, s.written = weld, nil
	end
	local att = hand:FindFirstChild("RightGripAttachment")
	if s.written and weld.C0 ~= s.written then
		s.external = now + 0.5
	end
	if s.external and now < s.external then
		s.written = weld.C0
		return
	end
	s.baseC0 = att and att.CFrame or s.baseC0 or weld.C0
	local look = root.CFrame.LookVector
	local vel = root.AssemblyLinearVelocity
	local target = Vector3.zero
	if s.lastLook and dt > 0 then
		local yawRate = math.atan2(s.lastLook:Cross(look).Y, s.lastLook:Dot(look)) / dt
		local accel = (vel - s.lastVel) / dt
		local fwd = accel:Dot(look)
		local side = accel:Dot(root.CFrame.RightVector)
		target = Vector3.new(-fwd * SWAY.pitchPerAccel, -yawRate * SWAY.yawPerTurn, -side * SWAY.rollPerSide)
		local L = SWAY.limit
		target = Vector3.new(math.clamp(target.X, -L, L), math.clamp(target.Y, -L, L), math.clamp(target.Z, -L, L))
	end
	s.lastLook, s.lastVel = look, vel
	-- damped spring towards the target lag
	local a = (target - s.ang) * SWAY.spring - s.vel * SWAY.damping
	s.vel += a * dt
	s.ang += s.vel * dt
	local b = math.sin((now + s.phase) * math.pi * 2 * SWAY.breatheHz) * SWAY.breathe
	local off = CFrame.Angles(s.ang.X + b, s.ang.Y, s.ang.Z + b * 0.4)
	local c0 = s.baseC0 * s.gripPose * off
	weld.C0 = c0
	s.written = weld.C0 -- read it back: the engine rounds, and a mismatch looked like another script writing (froze 0.5 s, then jumped)
end

local function rad(v)
	return CFrame.Angles(math.rad(v.X), math.rad(v.Y), math.rad(v.Z))
end

local function mix(stance, key, walkT, runT, air)
	return stance.idle[key]:Lerp(stance.walk[key], walkT):Lerp(stance.run[key], runT):Lerp(stance.air[key], air)
end

local function jointOf(char, s, partName, jointName)
	local j = s.joints[jointName]
	if not (j and j.Parent) then
		local part = char:FindFirstChild(partName)
		j = part and part:FindFirstChild(jointName)
		s.joints[jointName] = j
	end
	return j
end

local KEYS = { "shoulder", "elbow", "grip" }

local function updateHold(char, s, dt, now, tool)
	local hum = char:FindFirstChildOfClass("Humanoid")
	local animator = hum and hum:FindFirstChildOfClass("Animator")
	local upper = char:FindFirstChild("RightUpperArm")
	local lower = char:FindFirstChild("RightLowerArm")
	if not (animator and upper and lower) then
		return
	end
	if tool ~= s.tool then -- another sword in the hand: start in its posture instead of swinging over from the last one
		s.tool, s.pose = tool, nil
	end
	local style = STYLES[STYLE_OF[tool:GetAttribute("Element")] or "default"]
	local stance = style.stance
	if now >= s.busyAt then -- listing the animation tracks is the dearest call in here: 20 times a second is plenty
		s.busyAt = now + 0.05
		s.busy = actionPlaying(animator)
	end
	local want = (s.busy or char:GetAttribute("SwordAttacking")) and 0 or 1
	s.hold += (want - s.hold) * math.min(1, dt * MOTION.fade)
	local v = char.PrimaryPart.AssemblyLinearVelocity
	local speed = Vector3.new(v.X, 0, v.Z).Magnitude
	local state = hum:GetState()
	local airborne = state == Enum.HumanoidStateType.Freefall or state == Enum.HumanoidStateType.Jumping
	s.air += ((airborne and 1 or 0) - s.air) * math.min(1, dt * 6)

	-- target stance from speed and air time
	local walkT = math.clamp((speed - MOTION.walkFrom) / 6, 0, 1)
	local runT = math.clamp((speed - MOTION.runFrom) / (MOTION.runFull - MOTION.runFrom), 0, 1)
	local shoulder = mix(stance, "shoulder", walkT, runT, s.air)
	local elbow = mix(stance, "elbow", walkT, runT, s.air)
	local grip = mix(stance, "grip", walkT, runT, s.air)

	-- stride swing, breathing, slow wrist drift, and the odd idle fidget
	s.stride += speed * dt * MOTION.strideRate
	local swing = math.sin(s.stride) * (MOTION.walkSwing * walkT * (1 - runT) + MOTION.runSwing * runT) * (1 - s.air) * style.swing
	local idleT = (1 - walkT) * (1 - s.air)
	local br = math.sin((now + s.phase) * math.pi * 2 * MOTION.breatheHz)
	local b2 = math.sin((now + s.phase) * math.pi * 2 * MOTION.breatheHz + 1.1)
	local wx = math.noise(now * 0.18, s.phase, 1) * MOTION.wander * idleT * style.loose
	local wy = math.noise(now * 0.13, s.phase, 2) * MOTION.wander * idleT * style.loose
	local fid = 0
	if idleT > 0.9 then
		if s.fidgetT < 0 and now > s.nextFidget then
			s.fidgetT = 0
		end
	else
		s.nextFidget = now + MOTION.fidgetEvery[1]
	end
	if s.fidgetT >= 0 then
		s.fidgetT += dt
		local t = s.fidgetT / 1.4
		if t >= 1 then
			s.fidgetT = -1
			s.nextFidget = now + MOTION.fidgetEvery[1] + math.random() * (MOTION.fidgetEvery[2] - MOTION.fidgetEvery[1])
		else
			fid = math.sin(t * math.pi) * MOTION.fidget * style.loose
		end
	end
	shoulder += Vector3.new(swing + br * MOTION.breathe.X * idleT, 0, 0)
	elbow += Vector3.new(-swing * 0.6 + b2 * MOTION.breathe.Y * idleT, 0, 0)
	grip += Vector3.new(swing * 0.8 + br * MOTION.breathe.Z * idleT * style.loose + wx, wy + fid, fid * 0.5)

	-- springs
	if not s.pose then
		s.pose = { shoulder = shoulder, elbow = elbow, grip = grip }
		s.poseVel = { shoulder = Vector3.zero, elbow = Vector3.zero, grip = Vector3.zero }
	end
	local h = math.min(dt, 1 / 30)
	for i, k in KEYS do
		local a = ((i == 1 and shoulder or i == 2 and elbow or grip) - s.pose[k]) * MOTION.spring - s.poseVel[k] * MOTION.damping
		s.poseVel[k] += a * h
		s.pose[k] += s.poseVel[k] * h
	end

	local w = s.hold
	s.gripPose = CFrame.identity:Lerp(CFrame.new(style.gripOffset) * rad(s.pose.grip), w)
	if w < 0.01 then
		return
	end
	local sh = jointOf(char, s, "RightUpperArm", "RightShoulder")
	local el = jointOf(char, s, "RightLowerArm", "RightElbow")
	if sh then
		sh.Transform = sh.Transform:Lerp(rad(s.pose.shoulder), w)
	end
	if el then
		el.Transform = el.Transform:Lerp(rad(s.pose.elbow), w)
	end
	s.fold += ((style.leftHand and (1 - runT) * (1 - s.air) or 0) - s.fold) * math.min(1, dt * 7)
	if style.leftHand and s.fold * w > 0.01 then
		local ls, le = jointOf(char, s, "LeftUpperArm", "LeftShoulder"), jointOf(char, s, "LeftLowerArm", "LeftElbow")
		if ls and le then
			ls.Transform = ls.Transform:Lerp(rad(style.leftHand.shoulder + Vector3.new(br * 1.5 * idleT + swing * 0.5, 0, 0)), s.fold * w)
			le.Transform = le.Transform:Lerp(rad(style.leftHand.elbow + Vector3.new(b2 * 1.5 * idleT, 0, 0)), s.fold * w)
		end
	end
	local body = style.body
	local bw = w * idleT
	if bw > 0.01 then
		local sway = math.noise(now * 0.11, s.phase, 3)
		local add = function(j, v)
			if j then
				j.Transform = j.Transform * CFrame.identity:Lerp(rad(v), bw)
			end
		end
		add(jointOf(char, s, "UpperTorso", "Waist"), body.waist + Vector3.new(br * 1.5, sway * 4, 0))
		add(jointOf(char, s, "Head", "Neck"), body.neck + Vector3.new(-br * 1, -sway * 3 + wy * 0.6, 0))
		add(jointOf(char, s, "LeftUpperArm", "LeftShoulder"), body.leftShoulder + Vector3.new(br * 2, 0, -b2 * 1.5) * (1 - s.fold))
		add(jointOf(char, s, "LeftLowerArm", "LeftElbow"), body.leftElbow + Vector3.new(b2 * 3, 0, 0) * (1 - s.fold))
	end
end

---------------------------------------------------------------------------------------------------------------------
-- discovery + loops
---------------------------------------------------------------------------------------------------------------------
local function scan(inst)
	if inst.Name == "Tassel" and inst:IsA("BasePart") then
		task.defer(track, inst)
	end
end
for _, d in ipairs(workspace:GetDescendants()) do
	scan(d)
end
workspace.DescendantAdded:Connect(scan)
workspace.DescendantRemoving:Connect(function(d)
	chains[d] = nil
	rigs[d] = nil
end)

-- arm pose has to be applied after the Animator writes Transform, which happens before Stepped
RunService.Stepped:Connect(function(_, dt)
	local now = os.clock()
	for _, plr in ipairs(Players:GetPlayers()) do
		local char = plr.Character
		local tool = char and char.PrimaryPart and heldTool(char)
		if tool then
			updateHold(char, rigState(char), dt, now, tool)
		end
	end
end)

-- The lamp of the realm aura (CombatCore.applyAura) hangs on the back, inches from the blade: red on ice made the sword pink
-- (will 2026-12-24: the colours are not the ones from Blender). Off, on this screen only, while a sword with an element is held.
local lampAt = 0
local function auraLamp(char)
	local aura = char:FindFirstChild("QiAura")
	local lamp = aura and aura:FindFirstChildWhichIsA("PointLight", true)
	if lamp then
		local tool = heldTool(char)
		lamp.Enabled = not (tool and tool:GetAttribute("Element"))
	end
end

-- Skin (SpecialMesh with VertexColor > 1, see tools/asset-scripts/SkySword): made bright for the dusk of Lanyun. In a zone that is
-- lit much stronger (Laolong) the same value burns the blade white and the engraving disappears, so it comes down with the light.
local SKIN = { light = 0.62, least = 0.5 } -- light = Ambient x exposure up to which the full value is right (Lanyun 0.59, Shiqiao 0.62, Laolong 1.3)
local function lightLevel()
	local a = Lighting.Ambient
	return (a.R * 0.3 + a.G * 0.59 + a.B * 0.11) * 2 ^ Lighting.ExposureCompensation
end
local function skinLight(char, level)
	local tool = heldTool(char)
	local sword = tool and tool:FindFirstChild("Sword")
	local skin = sword and sword:FindFirstChild("Skin")
	if not skin then return end
	local full = skin:GetAttribute("Full") -- kept on the mesh itself: a weak table forgets instances and the dimming piled up
	if not full then
		full = skin.VertexColor
		skin:SetAttribute("Full", full)
	end
	local k = skin.VertexColor.X / full.X
	local want = math.clamp(SKIN.light / math.max(level, 0.01), SKIN.least, 1)
	if math.abs(want - k) > 0.01 then
		skin.VertexColor = full * (k + (want - k) * 0.5) -- the zones fade into each other, so does this
	end
end
task.spawn(function() -- a SpecialMesh only starts loading when it is drawn: the first draw of the sword was an empty hand for seconds
	local list = {}
	for _, d in game:GetService("StarterPack"):GetDescendants() do
		if d:IsA("SpecialMesh") then table.insert(list, d) end
	end
	if #list > 0 then game:GetService("ContentProvider"):PreloadAsync(list) end
end)

RunService.Heartbeat:Connect(function(dt)
	local now = os.clock()
	local lamps = now >= lampAt
	local level = lamps and lightLevel()
	if lamps then lampAt = now + 0.2 end
	for _, plr in ipairs(Players:GetPlayers()) do
		local char = plr.Character
		if char and lamps then
			auraLamp(char)
			skinLight(char, level)
		end
		if char and heldTool(char) then
			updateSway(char, rigState(char), dt, now)
		end
	end
	updateTassels(dt, now)
end)
