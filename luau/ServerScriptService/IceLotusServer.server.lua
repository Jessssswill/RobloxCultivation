-- Script: ServerScriptService.IceLotusServer
-- Sky Sword (Element = Ice) skill "Ice Lotus: Thousand Blades" (冰莲·千刃绽), key V (mobile: its own button).
-- The server only checks the cast, picks the dash length (stops at walls), deals damage on the beats and tells every
-- client to play it. Motion + effects are drawn by StarterPlayerScripts.IceLotusClient on each client.
-- Beats (IceLotus.EVENTS, seconds after the cast): cutLand 2.36 the dash cut lands along the path, bloom 3.42 the ice
-- lotus blooms where the sword is driven into the ground (freeze), shatter 4.47 the lotus shatters (big hit + knockback).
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
	bloom = { at = EV.bloom, dmg = 34, radius = 14, freeze = 1.0 },
	shatter = { at = EV.shatter, dmg = 52, radius = 17, kb = 45 },
}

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

local function hitList(plr, list, base, kb)
	for _, m in list do Core.dealDamage(plr, m, base * DMG_MULT, "sword", kb or 0) end
end

Remote.OnServerEvent:Connect(function(plr, what, look)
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
	local origin = CFrame.lookAt(root.Position, root.Position + dir)
	-- dash length: stop 3 studs before a wall
	-- the iaido cut passes THROUGH people (players, dummies, NPCs); only walls stop it
	local skip = { char, workspace:FindFirstChild("FX"), workspace:FindFirstChild("Monsters"), workspace:FindFirstChild("IceLotusFX") }
	local res
	for _ = 1, 6 do
		rp.FilterDescendantsInstances = skip
		res = workspace:Raycast(root.Position, dir * (IceLotus.DASH + 3), rp)
		local m = res and res.Instance:FindFirstAncestorOfClass("Model")
		if not (m and m:FindFirstChildOfClass("Humanoid")) and not (res and not res.Instance.CanCollide) then break end
		table.insert(skip, (m and m:FindFirstChildOfClass("Humanoid")) and m or res.Instance)
		res = nil
	end
	local dash = res and math.max(4, (res.Position - root.Position).Magnitude - 3) or IceLotus.DASH
	local scale = dash / IceLotus.DASH

	-- caster can't be hurt while leaping/landing (same guard the ultimates use)
	char:SetAttribute("UltGuardUntil", math.max(char:GetAttribute("UltGuardUntil") or 0, os.clock() + EV.bloom + 0.2))
	Remote:FireAllClients("play", plr, origin, scale)

	local cutLen = 20 * scale
	local land = Core.ground(origin.Position + dir * dash)
	task.delay(HIT.cut.at, function()
		local mid = origin.Position + dir * (cutLen / 2)
		local list = Core.enemiesInBox(CFrame.lookAt(mid, mid + dir), Vector3.new(10, 9, cutLen + 4))
		hitList(plr, list, HIT.cut.dmg)
		for _, m in list do stun(m, 0.5) end
	end)
	task.delay(HIT.bloom.at, function()
		local list = Core.enemiesInRadius(land, HIT.bloom.radius)
		hitList(plr, list, HIT.bloom.dmg)
		for _, m in list do
			stun(m, HIT.bloom.freeze)
			FxRemote:FireAllClients("Freeze", m, HIT.bloom.freeze)
		end
		Core.shakeNear(land, 0.9, 0.35)
	end)
	task.delay(HIT.shatter.at, function()
		local list = Core.enemiesInRadius(land, HIT.shatter.radius)
		hitList(plr, list, HIT.shatter.dmg, HIT.shatter.kb)
		Core.shakeNear(land, 1.2, 0.4)
	end)
	task.delay(IceLotus.CLIP.dur, function() busy[plr] = nil end)
end)
