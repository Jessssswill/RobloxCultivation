-- Script: ServerScriptService.IceLotusServer
-- Sky Sword (Element = Ice) skill "Frozen Domain: Thousand Blades" (冰域·千刃绽), key V (mobile: its own button).
-- The server only checks the cast, picks the dash length (stops at walls), deals damage on the beats and tells every
-- client to play it. Motion + effects are drawn by StarterPlayerScripts.IceLotusClient on each client.
-- Beats (IceLotus.EVENTS, seconds after the cast): cutLand 2.78 the dash cut lands along the path, bloom 4.10 the ice
-- domain rises where the sword is driven into the ground (freeze), shatter 6.60 it breaks (big hit + knockback).
-- Kneel = bloom to shatter, always taken from EVENTS: enemies in the circle are frozen, bosses are only slowed, the caster
-- can't be hurt. PvP does not exist yet (Core.enemiesIn* only see monsters); when it does, players freeze 1.5 s at most.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Core = require(game:GetService("ServerScriptService"):WaitForChild("CombatCore"))
local IceLotus = require(RS:WaitForChild("IceLotus"))
local R = RS:WaitForChild("QiRemotes")
local FxRemote = R:WaitForChild("WeaponFx")

local Remote = R:FindFirstChild("IceLotus")
if not Remote then
	Remote = Instance.new("RemoteEvent")
	Remote.Name = "IceLotus"
	Remote.Parent = R
end

local DMG_MULT = 1.1 -- Ice sword stat, same as WeaponSkills STATS.Ice
local EV = IceLotus.EVENTS -- hit times follow the clip's beats
local HIT = {
	cut = { at = EV.cutLand, dmg = 26 },
	bloom = { at = EV.bloom, dmg = 34, radius = 14 },
	shatter = { at = EV.shatter, dmg = 52, radius = 17, kb = 45 },
}

local KNEEL = EV.shatter - EV.bloom
local BOSS_SPEED = 0.5 -- bosses keep moving and attacking at half walk speed

local busy, nextAt = {}, {}
Players.PlayerRemoving:Connect(function(p) busy[p] = nil; nextAt[p] = nil end)

local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude

local function charOf(plr)
	local c = plr.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if h and r and h.Health > 0 then return c, r, h end
end

local function stun(m, t)
	m:SetAttribute("StunUntil", math.max(m:GetAttribute("StunUntil") or 0, os.clock() + t))
end

-- same attributes as slow() in WeaponSkills, so the two never halve the speed twice
local function slow(m, t)
	local h = Core.alive(m)
	if not h then return end
	local token = os.clock()
	if not m:GetAttribute("FrostSlow") then
		m:SetAttribute("FrostBase", h.WalkSpeed)
		h.WalkSpeed *= BOSS_SPEED
	end
	m:SetAttribute("FrostSlow", token)
	FxRemote:FireAllClients("Frost", m, t)
	task.delay(t, function()
		if m.Parent and m:GetAttribute("FrostSlow") == token then
			m:SetAttribute("FrostSlow", nil)
			-- give back what was taken instead of the old value: a boss gets faster when phase 2 starts
			h.WalkSpeed += (m:GetAttribute("FrostBase") or 0) * (1 - BOSS_SPEED)
		end
	end)
end

-- runs while the caster kneels; ends at the shatter, or early if they die or put the sword away.
-- hurt = who the bloom already hit. Heavy ones and bosses are not lined up, so he lands up to 19 studs past them and the bloom
-- misses them: they take it when they walk into the circle
local function kneel(plr, char, tool, land, hurt)
	local tEnd = os.clock() + KNEEL
	local seen = {}
	while charOf(plr) == char and tool.Parent == char do
		local now = os.clock()
		local left = tEnd - now
		if left <= 0 then break end
		-- short and renewed: a dash overwrites IFrameUntil, and an early end must not leave the caster immune
		char:SetAttribute("IFrameUntil", math.max(char:GetAttribute("IFrameUntil") or 0, now + math.min(left, 0.25)))
		-- 0.05 early: frozen enemies take 1.3x damage, the shatter should not get that by accident
		local t = left - 0.05
		if t > 0.1 then
			for _, m in Core.enemiesInRadius(land, HIT.bloom.radius) do
				if not seen[m] then
					seen[m] = true
					if not hurt[m] then Core.dealDamage(plr, m, HIT.bloom.dmg * DMG_MULT, "sword", 0) end -- before the stun: frozen = 1.3x
					if not Core.alive(m) then continue end
					if m:GetAttribute("Boss") then
						slow(m, t)
					else
						stun(m, t)
						FxRemote:FireAllClients("Freeze", m, t, true)
					end
				end
			end
		end
		task.wait(0.1)
	end
end

local function hitList(plr, list, base, kb)
	for _, m in list do Core.dealDamage(plr, m, base * DMG_MULT, "sword", kb or 0) end
end

-- The wipe breathes frost over everyone in front: normal enemies slide back into a loose group ahead of him and stand still
-- until the cut has landed. Without it they pile up on his body and neither he nor the cut can be seen (will: the enemy has
-- to be visible while it is slashed). Slots: x = to his left, z = ahead; he passes on the +x side, the blade reaches to -x.
local SLOTS = { { 0, 9 }, { -3.8, 10.5 }, { -1.4, 13.8 }, { -5, 14.6 }, { -3, 17.4 } }
local SLIDE = 0.45
local wallRp = RaycastParams.new()
wallRp.FilterType = Enum.RaycastFilterType.Exclude
local function lineUp(char, origin, skip)
	local S = origin * CFrame.Angles(0, math.pi, 0)
	local list = {}
	for _, m in Core.enemiesInRadius(origin.Position, 18) do
		local p = S:PointToObjectSpace(m:GetPivot().Position)
		if not m:GetAttribute("Boss") and not m:GetAttribute("Heavy") and p.Z > -3 and math.abs(p.X) < 10 then
			table.insert(list, { m = m, p = p })
		end
	end
	table.sort(list, function(a, b) return a.p.Z < b.p.Z end)
	wallRp.FilterDescendantsInstances = skip
	for i, slot in SLOTS do
		local e = list[i]
		if not e then break end
		local m, from = e.m, e.m:GetPivot()
		local spot = S * Vector3.new(slot[1], 0, slot[2])
		local floor = Core.ground(spot)
		-- no wall in between and no cliff, roof or hole at the spot; otherwise it just stays where it is
		if not workspace:Raycast(origin.Position, spot - origin.Position, wallRp) and math.abs(floor.Y - Core.ground(origin.Position).Y) < 4 then
			local box, size = m:GetBoundingBox()
			local to = floor + Vector3.new(0, from.Position.Y - (box.Position.Y - size.Y / 2), 0) -- from its own feet: it may stand on another one
			local face = CFrame.lookAt(to, Vector3.new(origin.Position.X, to.Y, origin.Position.Z))
			stun(m, EV.bloom - EV.wipe + 0.1)
			task.spawn(function()
				local t0 = os.clock()
				repeat
					local k = math.min((os.clock() - t0) / SLIDE, 1)
					if not m.Parent or not Core.alive(m) then return end
					m:PivotTo(from:Lerp(face, 1 - (1 - k) ^ 3))
					local r = m:FindFirstChild("HumanoidRootPart") or m.PrimaryPart
					if r then r.AssemblyLinearVelocity = Vector3.zero end
					game:GetService("RunService").Heartbeat:Wait()
				until k >= 1
			end)
		end
	end
end

Remote.OnServerEvent:Connect(function(plr, what, look, at)
	if what ~= "cast" or typeof(look) ~= "Vector3" then return end
	local char, root = charOf(plr)
	if not char or busy[plr] or plr:GetAttribute("Meditating") or plr:GetAttribute("Flying") then return end
	local tool = char:FindFirstChildOfClass("Tool")
	if not (tool and tool:GetAttribute("Element") == "Ice") then return end
	if os.clock() < (nextAt[plr] or 0) then return end
	nextAt[plr] = os.clock() + IceLotus.COOLDOWN - 0.2
	busy[plr] = true

	local dir = Vector3.new(look.X, 0, look.Z)
	if dir.Magnitude < 0.1 or dir.Magnitude ~= dir.Magnitude then dir = root.CFrame.LookVector * Vector3.new(1, 0, 1) end
	dir = dir.Unit
	-- the player's own spot: a runner is seen here ~5 studs behind where he is on his screen and would be pulled back.
	-- Never more than 16 studs away, and not through a wall
	local start = root.Position
	if typeof(at) == "Vector3" and at.Magnitude < 1e5 then -- NaN fails this too
		local d = at - start
		if math.abs(d.Y) < 8 and d.Magnitude > 0.1 then
			if d.Magnitude > 16 then d = d.Unit * 16 end
			rp.FilterDescendantsInstances = { char, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters"), workspace:FindFirstChild("IceLotusFX") }
			if not workspace:Raycast(start, d, rp) then start += d end
		end
	end
	local origin = CFrame.lookAt(start, start + dir)
	-- dash length: stop 3 studs before a wall
	-- the iaido cut passes THROUGH people (players, dummies, NPCs); only walls stop it
	local skip = { char, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters"), workspace:FindFirstChild("IceLotusFX") }
	local res
	for _ = 1, 6 do
		rp.FilterDescendantsInstances = skip
		res = workspace:Raycast(start, dir * (IceLotus.DASH + 3), rp)
		local m = res and res.Instance:FindFirstAncestorOfClass("Model")
		if not (m and m:FindFirstChildOfClass("Humanoid")) and not (res and not res.Instance.CanCollide) then break end
		table.insert(skip, (m and m:FindFirstChildOfClass("Humanoid")) and m or res.Instance)
		res = nil
	end
	local dash = res and math.max(2.4, (res.Position - start).Magnitude - 3) or IceLotus.DASH
	-- right in front of a rock the landing spot would be on top of it: stop in front of it instead
	if res then
		local floor = Core.ground(start).Y
		while dash > 0.6 and Core.ground(start + dir * dash).Y > floor + 3 do dash = math.max(0.5, dash - 0.5) end
	end
	local scale = dash / IceLotus.DASH

	-- caster can't be hurt while leaping/landing (same guard the ultimates use)
	char:SetAttribute("UltGuardUntil", math.max(char:GetAttribute("UltGuardUntil") or 0, os.clock() + EV.bloom + 0.2))
	char:SetAttribute("ComboLockUntil", os.clock() + EV.flick) -- SwordComboServer takes no basic attacks until then
	Remote:FireAllClients("play", plr, origin, scale)

	local cutLen = 20 * scale
	local spot = origin.Position + dir * dash
	local land = Core.ground(spot)
	if land.Y > spot.Y + 2.5 then -- same rule as groundAt in IceLotusClient: he lands under a branch, not on it
		rp.FilterDescendantsInstances = skip
		local low = workspace:Raycast(spot + Vector3.new(0, 2.5, 0), Vector3.new(0, -50, 0), rp)
		if low and land.Y - low.Position.Y > 5.5 then land = low.Position end
	end
	if dash >= 20 then
		task.delay(EV.wipe, function() lineUp(char, origin, skip) end)
	end
	task.delay(EV.dash, function() -- normal enemies in the path stand still while the blade passes in slow motion
		local mid = origin.Position + dir * (cutLen / 2)
		for _, m in Core.enemiesInBox(CFrame.lookAt(mid, mid + dir), Vector3.new(10, 9, cutLen + 4)) do
			if not m:GetAttribute("Boss") then stun(m, HIT.cut.at - EV.dash + 0.1) end
		end
	end)
	task.delay(HIT.cut.at, function()
		local mid = origin.Position + dir * (cutLen / 2)
		local list = Core.enemiesInBox(CFrame.lookAt(mid, mid + dir), Vector3.new(10, 9, cutLen + 4))
		hitList(plr, list, HIT.cut.dmg)
		for _, m in list do if not m:GetAttribute("Boss") then stun(m, EV.bloom - HIT.cut.at + 0.1) else stun(m, 0.5) end end -- they stay where they were cut until the domain takes them
	end)
	task.delay(HIT.bloom.at, function()
		local list = Core.enemiesInRadius(land, HIT.bloom.radius)
		local hurt = {}
		for _, m in list do hurt[m] = true end
		hitList(plr, list, HIT.bloom.dmg)
		Core.shakeNear(land, 0.9, 0.35)
		kneel(plr, char, tool, land, hurt)
	end)
	task.delay(HIT.shatter.at, function()
		local list = Core.enemiesInRadius(land, HIT.shatter.radius)
		hitList(plr, list, HIT.shatter.dmg, HIT.shatter.kb)
		Core.shakeNear(land, 1.2, 0.4)
	end)
	task.delay(IceLotus.CLIP.dur, function() busy[plr] = nil end)
end)
