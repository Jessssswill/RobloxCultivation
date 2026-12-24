-- WeaponCombo v4 (jian/dao): attack while walking (slowed walk, legs keep walking, upper body swings; will 2026-11-04).
-- Each sword has its own combo style (SwordCombo.StyleOf: Thunder = Lightning 5 fast hits, Ice = Moon, Lotus = Lotus,
-- Jade = Dragon heavy, Fire = Blaze dao) and its own element effects (SwordFX).
-- v3: 4-hit combo, whole body driven by ReplicatedStorage.SwordCombo (no uploaded animation needed),
-- thick element slash effects from ReplicatedStorage.SwordFX, hit-stop, lunge. Other players see it via SwordComboRelay.
-- Damage stays on the server (ComboServer in this tool, remote "Hit").
-- Module: every sword Tool runs it through a one-line LocalScript stub (WeaponCombo), so a change here reaches
-- all swords at once (Rojo-synced: luau/ReplicatedStorage/SwordComboClient.lua).
return function(tool)
	local Players = game:GetService("Players")
	local RS = game:GetService("ReplicatedStorage")
	local Debris = game:GetService("Debris")
	local SwordCombo = require(RS:WaitForChild("SwordCombo"))
	local SwordFX = require(RS:WaitForChild("SwordFX"))
	local IceComboFX = require(RS:WaitForChild("IceComboFX"))
	local SwordSfx = require(RS:WaitForChild("SwordSfx"))
	local relay = RS:WaitForChild("SwordComboRelay")
	local player = Players.LocalPlayer
	local remote = tool:WaitForChild("Hit")

	local trails = {}
	for _, d in ipairs(tool:GetDescendants()) do
		if d:IsA("Trail") then table.insert(trails, d) end
	end
	local function setTrail(on)
		for _, t in ipairs(trails) do t.Enabled = on end
	end

	local function lunge(root, speed)
		local att = Instance.new("Attachment")
		att.Parent = root
		local lv = Instance.new("LinearVelocity")
		lv.Attachment0 = att
		lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Line
		lv.LineDirection = root.CFrame.LookVector
		lv.LineVelocity = speed
		lv.MaxForce = 60000
		lv.RelativeTo = Enum.ActuatorRelativeTo.World
		lv.Parent = root
		Debris:AddItem(lv, 0.12)
		Debris:AddItem(att, 0.12)
	end

	-- The steps forward that are part of a baked clip. Only while the player is not steering (clip.dash: also on the
	-- run, further), and never into the enemy.
	local function stepper(root, clip)
		local att = Instance.new("Attachment")
		att.Name = "ComboStep"
		att.Parent = root
		local lv = Instance.new("LinearVelocity")
		lv.Attachment0 = att
		lv.VelocityConstraintMode = Enum.VelocityConstraintMode.Line
		lv.RelativeTo = Enum.ActuatorRelativeTo.World
		lv.MaxForce = 60000
		lv.Enabled = false
		lv.Parent = root
		local legs, went, was = SwordCombo.LegScale(root.Parent), 0, root.Position
		local brake = 0
		local target = IceComboFX.Target(root, clip)
		return function(t, dt, moving)
			local now = clip.bake.root(t) * legs
			local look = (root.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit
			-- steer by what the body has really covered, so it does not coast past the step
			went += (root.Position - was):Dot(look)
			was = root.Position
			local v = dt > 0 and (now - went) / dt or 0
			local dash = clip.dash
			local dashing = moving and dash and t >= dash[1] and t < dash[2]
			if dashing then
				-- a lunge out of the run: the speed of the clip's own step, stretched
				v = math.max(clip.bake.root(t + 0.017) - clip.bake.root(t), 0) / 0.017 * legs * dash[3]
				went = now
			end
			if target and target.Parent then
				local gap = (target.Position - root.Position) * Vector3.new(1, 0, 1)
				if gap:Dot(look) > 0 and gap.Magnitude - math.max(target.Size.X, target.Size.Z) / 2 < 3.6 then v, went = 0, now end
			end
			if moving and not dashing then went = now end
			-- after a step hold still for a moment: the Humanoid alone lets the body slide on
			if v > 0.3 then brake = 0.15 else v, brake = 0, brake - dt end
			lv.Enabled = (not moving or dashing) and brake > 0 or false
			if lv.Enabled then
				lv.LineDirection = look
				lv.LineVelocity = math.min(v, dashing and 48 or 30)
			end
		end, function()
			lv:Destroy()
			att:Destroy()
		end
	end

	local function blocked()
		return player:GetAttribute("Meditating") or player:GetAttribute("Flying") or player:GetAttribute("Casting")
			or player:GetAttribute("SkillLock") -- the ice sword's V
	end

	-- walk speed at time t of a clip with its own pace
	local function paceAt(pace, t)
		for n = 2, #pace do
			local a, b = pace[n - 1], pace[n]
			if t < b[1] then return a[2] + (b[2] - a[2]) * math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1) end
		end
		return pace[#pace][2]
	end

	local step, lastEnd, current, queued, chainAt = 0, 0, nil, false, 0
	local savedSpeed
	local ownChain = false -- true only while this script starts its own next hit (see onEnd)

	local function restoreSpeed(hum)
		if savedSpeed and hum and hum.Parent then hum.WalkSpeed = savedSpeed end
		savedSpeed = nil
	end

	local attack
	attack = function()
		local char = tool.Parent
		local hum = char and char:FindFirstChildOfClass("Humanoid")
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if not (hum and root) or hum.Health <= 0 or blocked() then return end
		if current and os.clock() < chainAt then
			queued = true
			return
		end
		queued = false
		if os.clock() - lastEnd > 0.6 and not current then step = 0 end
		-- a long closing move is still playing: a click that comes this late starts the combo over
		if current and os.clock() - chainAt > 0.9 then step = 0 end
		local style = SwordCombo.StyleOf(tool)
		local count = SwordCombo.Count(style)
		step = step % count + 1
		local i = step
		local clip = SwordCombo.Get(i, style)
		relay:FireServer(tool, i)
		savedSpeed = savedSpeed or hum.WalkSpeed
		-- keep walking while swinging, just slower (light hits ~60 %, the finisher ~30 %), Ink Brush / Type Soul style
		hum.WalkSpeed = savedSpeed * (clip.move or 0.6) -- each style sets its own (Dragon heavy = slow, Lightning = fast)
		-- clicks before this hit has landed are queued; chainAt opens once its last contact has really happened (below),
		-- not at a fixed time: on a slow phone the clip runs behind the clock and a timer would cut the hit off before it lands
		chainAt = math.huge
		local mine
		-- the ice sword: motion baked in Blender with its own steps forward, own effects, no ribbon trail (IceComboFX)
		local ice = clip.chain and IceComboFX.Ready and tool:GetAttribute("Element") == "Ice"
		local push, endPush = nil, nil
		if clip.chain then push, endPush = stepper(root, clip) end
		local sfx = SwordSfx.Track(char, tool, clip)
		ownChain = true
		mine = SwordCombo.Play(char, i, {
			onTrail = function(on)
				if not ice then setTrail(on) end
				if on then SwordFX.Spawn(char, tool, clip, "Swing") end
			end,
			onLunge = nil, -- no lunge: the attacker stays in place
			moving = clip.chain and function()
				return hum.MoveDirection.Magnitude > 0.1 or hum.FloorMaterial == Enum.Material.Air
			end or nil,
			onStep = push and function(t, dt, moving)
				push(t, dt, moving)
				if sfx then sfx(t, moving) end
				if clip.pace and savedSpeed and current == mine then hum.WalkSpeed = savedSpeed * paceAt(clip.pace, t) end
			end,
			onChain = function()
				if current ~= mine then return end
				chainAt = os.clock()
				if queued and tool.Parent == char then attack() end
			end,
			onRelease = function()
				if current == mine then restoreSpeed(hum) end
			end,
			onContact = function(_, contactIndex)
				remote:FireServer(i, contactIndex)
				SwordFX.Spawn(char, tool, clip, "Contact")
				-- the ice sword only bites when there is something to bite
				if not ice or IceComboFX.Target(root, clip) then SwordCombo.HitStop(char, clip.heavy and 0.1 or 0.055) end
				if clip.chain then return end -- onChain opens the next hit
				if contactIndex == #clip.contact and current == mine then
					-- next hit a little after this one lands, so the combo flows without cutting the follow-through short
					chainAt = os.clock() + 0.16
					task.delay(0.16, function()
						if queued and current == mine and tool.Parent == char then attack() end
					end)
				end
			end,
			onEnd = function(chained)
				if endPush then endPush() end
				if current == mine then current = nil end
				-- chained into our own next hit: that hit keeps the slow walk and the combo count going. Anything else
				-- (clip finished, unequip, a Z/X/G skill taking over the body) must give the walk speed back, or the
				-- player stays slowed after casting a skill in the middle of a combo.
				if chained and ownChain then return end
				restoreSpeed(hum)
				lastEnd = os.clock()
				if i == count then step = 0 end
			end,
		}, style)
		ownChain = false
		current = mine
	end

	tool.Activated:Connect(attack)
	tool.Unequipped:Connect(function()
		local char = player.Character
		if char then SwordCombo.Stop(char) end
		setTrail(false)
		restoreSpeed(char and char:FindFirstChildOfClass("Humanoid"))
		queued, current = false, nil
	end)
end
