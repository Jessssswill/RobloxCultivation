-- Plays other players' jian combo steps (sent by SwordComboRelay) on their characters: body motion, trail, slash FX.
local RS = game:GetService("ReplicatedStorage")
local SwordCombo = require(RS:WaitForChild("SwordCombo"))
local SwordFX = require(RS:WaitForChild("SwordFX"))
local IceComboFX = require(RS:WaitForChild("IceComboFX"))
local SwordSfx = require(RS:WaitForChild("SwordSfx"))
local relay = RS:WaitForChild("SwordComboRelay")
IceComboFX.Start(true) -- this script outlives respawns, the script inside the sword does not
task.spawn(SwordSfx.Preload) -- once per player, for their own sword too

relay.OnClientEvent:Connect(function(char, tool, step)
	if typeof(char) ~= "Instance" or typeof(tool) ~= "Instance" or not char.Parent then return end
	local style = SwordCombo.StyleOf(tool)
	local clip = SwordCombo.Get(step, style)
	if not clip then return end
	-- far away (or on a phone in a crowded fight): don't spend frames animating a character you can barely see
	local root = char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	if not root or (cam and (root.Position - cam.CFrame.Position).Magnitude > 160) then return end
	local trails = {}
	for _, d in ipairs(tool:GetDescendants()) do
		if d:IsA("Trail") then table.insert(trails, d) end
	end
	local ice = clip.chain and IceComboFX.Ready and tool:GetAttribute("Element") == "Ice" -- own effects instead of the ribbon trail
	local sfx = SwordSfx.Track(char, tool, clip)
	SwordCombo.Play(char, step, {
		onStep = sfx and function(t, _, moving) sfx(t, moving) end or nil,
		onTrail = function(on)
			if not ice then
				for _, t in ipairs(trails) do t.Enabled = on end
			end
			if on then SwordFX.Spawn(char, tool, clip, "Swing") end
		end,
		onContact = function()
			SwordFX.Spawn(char, tool, clip, "Contact")
			if not ice or IceComboFX.Target(root, clip) then SwordCombo.HitStop(char, clip.heavy and 0.1 or 0.055) end
		end,
		onEnd = function(chained)
			if not chained then char:SetAttribute("SwordAttacking", false) end
		end,
	}, style)
end)
