local Combat=require(script.Parent:WaitForChild("InkQiCombat"))
-- InkSkillServer (Script) -> ServerScriptService.InkSkillServer
-- Validates casts, applies damage/knockback, and tells every client which effects to play.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")

local Config = require(RS:WaitForChild("InkM1Assets"):WaitForChild("InkSkillConfig"))

local remote = RS:FindFirstChild("InkSkillRemote") or Instance.new("RemoteEvent")
remote.Name = "InkSkillRemote"
remote.Parent = RS

local state = {}

local function friendly(casterPlayer, model)
	local other = Players:GetPlayerFromCharacter(model)
	return other ~= nil and other ~= casterPlayer and casterPlayer.Team ~= nil and other.Team == casterPlayer.Team
end

local function victimsFrom(parts, casterPlayer, seen)
	local out = {}
	for _, part in parts do
		local cur = part.Parent
		while cur and cur ~= workspace do
			if cur:IsA("Model") and cur:FindFirstChildOfClass("Humanoid") then break end
			cur = cur.Parent
		end
		if cur and cur ~= workspace and not seen[cur] then
			local h = cur:FindFirstChildOfClass("Humanoid")
			if h and h.Health > 0 and not friendly(casterPlayer, cur) and Combat.CanHit(casterPlayer,cur) then
				seen[cur] = true
				table.insert(out, { hum = h, model = cur, root = cur:FindFirstChild("HumanoidRootPart") })
			end
		end
	end
	return out
end

local function overlap(char)
	local p = OverlapParams.new()
	p.FilterType = Enum.RaycastFilterType.Exclude
	p.FilterDescendantsInstances = { char }
	return p
end

local function hurt(player,victim, damage, direction, speed)
 if not Combat.Damage(player,victim.model,damage,damage>=40 and "ult" or "sword",0) then return end
 if victim.model:GetAttribute("Heavy") then speed*=.12 end
	local r = victim.root
	if r then
		if speed > 0 and not r.Anchored then
			r:ApplyImpulse(direction * speed * r.AssemblyMass)
		end
		remote:FireAllClients("Hit", r.Position)
	end
end

local function flat(v)
	local f = Vector3.new(v.X, 0, v.Z)
	return f.Magnitude > 0.01 and f.Unit or Vector3.new(0, 0, -1)
end

local function runSkill(player, char, hum, root)
	local C = Config.Skill
	task.wait(C.Release)
	if hum.Health <= 0 or not root.Parent or not char:FindFirstChild("Ink Brush") then return end
	local dir = flat(root.CFrame.LookVector)
	local origin = root.Position + dir * 2
	local range = Config.WallDistance(origin + Vector3.yAxis, dir, C.Range)
	remote:FireAllClients("Wave", player, origin, dir, range, C.Speed, C.Tilt)

	local ov = overlap(char)
	local seen = {}
	local t0 = os.clock()
	while true do
		local dist = math.min((os.clock() - t0) * C.Speed, range)
		local center = origin + dir * dist + Vector3.yAxis * 1.5
		local parts = workspace:GetPartBoundsInBox(CFrame.lookAt(center, center + dir), Vector3.new(C.Width, C.Height, 4), ov)
		for _, v in victimsFrom(parts, player, seen) do
			hurt(player,v, C.Damage, (dir + Vector3.yAxis * 0.5).Unit, C.Knockback)
		end
		if dist >= range or hum.Health <= 0 then break end
		Run.Heartbeat:Wait()
	end
end

local function runUltimate(player, char, hum, root)
	local C = Config.Ultimate
	local t0 = os.clock()
	local fwd = flat(root.CFrame.LookVector)
	local center = root.Position
	local ov = overlap(char)
	local rng = Random.new()
	remote:FireAllClients("UltStart", player, center, C.Radius, C.Duration)

	local function waitUntil(sec)
		local d = sec - (os.clock() - t0)
		if d > 0 then task.wait(d) end
	end

	for i = 1, C.Strokes do
		waitUntil(C.Invoke + (i - 1) * C.StrokeGap)
		if hum.Health <= 0 or not root.Parent or not char:FindFirstChild("Ink Brush") then return end
		local victims = victimsFrom(workspace:GetPartBoundsInRadius(center, C.Radius, ov), player, {})
		local point
		local target = #victims > 0 and victims[(i - 1) % #victims + 1]
		if target and target.root then
			point = target.root.Position + Vector3.new(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2))
		else
			local a = rng:NextNumber(-math.rad(80), math.rad(80))
			local d = rng:NextNumber(8, C.Radius - 6)
			point = center + (CFrame.Angles(0, a, 0) * fwd) * d
		end
		remote:FireAllClients("UltStrike", point, rng:NextNumber(-70, 70), rng:NextInteger(1, 1000000))
		for _, v in victimsFrom(workspace:GetPartBoundsInRadius(point, C.StrikeRadius, ov), player, {}) do
			hurt(player,v, C.StrikeDamage, Vector3.yAxis, 18)
		end
	end

	waitUntil(C.FinishAt)
	if hum.Health <= 0 or not root.Parent or not char:FindFirstChild("Ink Brush") then return end
	local point = center + fwd * 10
	remote:FireAllClients("UltFinish", point, C.FinishRadius)
	for _, v in victimsFrom(workspace:GetPartBoundsInRadius(point, C.FinishRadius, ov), player, {}) do
		local away = v.root and flat(v.root.Position - point) or fwd
		hurt(player,v, C.FinishDamage, (away + Vector3.yAxis * 0.8).Unit, C.FinishKnockback)
	end
end

remote.OnServerEvent:Connect(function(player, kind)
	if kind ~= "Skill" and kind ~= "Ultimate" then return end
 if not Combat.CanBegin(player) then return end
 if player.Character and player.Character:GetAttribute("InkDanceCasting") then return end
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not hum or hum.Health <= 0 or not root or not char:FindFirstChild("Ink Brush") then return end
	local s = state[player]
	if not s then
		s = { Skill = 0, Ultimate = 0, busy = 0 }
		state[player] = s
	end
	local now = os.clock()
	if now < s.busy or now < s[kind] - 0.25 then return end
	local C = Config[kind]
	s[kind] = now + C.Cooldown
	s.busy = now + C.Duration
 Combat.Busy(player,C.Duration)
 char:SetAttribute("InkSkillBusyUntil",s.busy)
	task.spawn(kind == "Skill" and runSkill or runUltimate, player, char, hum, root)
end)

Players.PlayerRemoving:Connect(function(p) state[p] = nil end)


