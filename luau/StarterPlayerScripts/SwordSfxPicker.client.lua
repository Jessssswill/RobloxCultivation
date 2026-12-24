-- OFF since 24 Dec 2026: will picked, the sounds are in SwordSfx. Waiting for his OK to delete this file.
-- TEMPORARY listening panel for the ice sword sounds. Studio Play only, place owner only. Delete it once will has picked.
-- Click A/B/C: that sound alone plays over the real combo timing, and it becomes the one used by the ice sword.
-- It wraps SwordFX.Spawn at runtime, so no combat script is changed while the options are being compared.
if true then return end

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local lp = Players.LocalPlayer
if not RunService:IsStudio() or lp.UserId ~= game.CreatorId then return end

local SwordCombo = require(RS:WaitForChild("SwordCombo"))
local SwordFX = require(RS:WaitForChild("SwordFX"))
local SwordSfx = require(RS:WaitForChild("SwordSfx"))
local Monsters = workspace:WaitForChild("Monsters")
local choice = { swing = "A", hit = "A" }

-- same boxes as SwordComboServer, so the hit sound plays exactly when damage would land
local op = OverlapParams.new()
op.FilterType = Enum.RaycastFilterType.Include
op.FilterDescendantsInstances = { Monsters }
local function enemyHit(root, clip)
	local size, cf
	if clip.aoe then
		size, cf = Vector3.new(15, 7, 15), root.CFrame
	else
		size = clip.heavy and Vector3.new(11, 7, 10) or Vector3.new(8, 6, 8)
		cf = root.CFrame * CFrame.new(0, 0, -size.Z / 2 + 0.5)
	end
	local best, bestD
	for _, part in workspace:GetPartBoundsInBox(cf, size, op) do
		local m = part
		while m and m.Parent ~= Monsters do m = m.Parent end
		local hum = m and m:FindFirstChildOfClass("Humanoid")
		local r = m and m:FindFirstChild("HumanoidRootPart")
		if hum and r and hum.Health > 0 then
			local d = (r.Position - root.Position).Magnitude
			if not bestD or d < bestD then best, bestD = r, d end
		end
	end
	return best
end

local iceClips = {}
for _, c in SwordCombo.STYLES.Moon do iceClips[c] = true end
local spawnFx = SwordFX.Spawn
SwordFX.Spawn = function(char, tool, clip, phase)
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root and iceClips[clip] and tool and tool:GetAttribute("Element") == "Ice" then
		if phase == "Swing" then
			SwordSfx.Swing(root, clip, choice.swing)
		elseif phase == "Contact" then
			local target = enemyHit(root, clip)
			if target then SwordSfx.Hit(target, clip, choice.hit) end
		end
	end
	return spawnFx(char, tool, clip, phase)
end

-- the four hits with the real timing of a player who keeps clicking
local demoId = 0
local function demo(swing, hit)
	demoId += 1
	local id = demoId
	local root = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart")
	if not root then return end
	local t = 0
	for i = 1, SwordCombo.Count("Moon") do
		local clip = SwordCombo.Get(i, "Moon")
		if swing then
			task.delay(t + clip.trail[1], function() if id == demoId then SwordSfx.Swing(root, clip, choice.swing) end end)
		end
		if hit then
			task.delay(t + clip.contact[1], function() if id == demoId then SwordSfx.Hit(root, clip, choice.hit) end end)
		end
		t += clip.contact[1] + 0.16
	end
end

local gui = Instance.new("ScreenGui")
gui.Name = "SwordSfxPicker"
gui.ResetOnSpawn = false
gui.DisplayOrder = 60
local frame = Instance.new("Frame")
frame.AnchorPoint = Vector2.new(1, 0.5)
frame.Position = UDim2.new(1, -12, 0.5, 0)
frame.Size = UDim2.fromOffset(250, 0)
frame.AutomaticSize = Enum.AutomaticSize.Y
frame.BackgroundColor3 = Color3.fromRGB(14, 20, 30)
frame.BackgroundTransparency = 0.12
frame.Active = true
frame.Parent = gui
Instance.new("UICorner", frame).CornerRadius = UDim.new(0, 8)
local pad = Instance.new("UIPadding", frame)
pad.PaddingTop, pad.PaddingBottom, pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 10), UDim.new(0, 10), UDim.new(0, 10), UDim.new(0, 10)
local layout = Instance.new("UIListLayout", frame)
layout.Padding, layout.SortOrder = UDim.new(0, 5), Enum.SortOrder.LayoutOrder

local order = 0
local function text(class, str, h)
	order += 1
	local l = Instance.new(class)
	l.LayoutOrder = order
	l.Size = UDim2.new(1, 0, 0, h)
	l.Font = Enum.Font.GothamMedium
	l.TextSize = 14
	l.TextColor3 = Color3.fromRGB(225, 240, 255)
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.TextWrapped = true
	l.Text = str
	l.BackgroundTransparency = 1
	l.Parent = frame
	return l
end
local function button(str, onClick)
	local b = text("TextButton", "  " .. str, 28)
	b.BackgroundTransparency = 0
	b.BackgroundColor3 = Color3.fromRGB(36, 50, 70)
	b.AutoButtonColor = true
	Instance.new("UICorner", b).CornerRadius = UDim.new(0, 5)
	b.Activated:Connect(onClick)
	return b
end
local title = text("TextLabel", "Suara pedang es: memuat...", 20)
local buttons = { swing = {}, hit = {} }
local function refresh()
	for kind, set in buttons do
		for opt, b in set do
			b.BackgroundColor3 = choice[kind] == opt and Color3.fromRGB(40, 120, 175) or Color3.fromRGB(36, 50, 70)
		end
	end
end
for _, row in { { "swing", "Ayunan" }, { "hit", "Kena musuh" } } do
	local kind = row[1]
	text("TextLabel", row[2], 20)
	for _, opt in { "A", "B", "C" } do
		buttons[kind][opt] = button(opt .. "  " .. SwordSfx.OPTIONS[kind][opt].name, function()
			choice[kind] = opt
			refresh()
			demo(kind == "swing", kind == "hit")
		end)
	end
end
text("TextLabel", "Gabungan", 20)
button("Putar ayunan + kena", function() demo(true, true) end)
text("TextLabel", "Pilihan biru juga kepakai pas lu nebas pakai Sky Sword.", 34)
refresh()
gui.Parent = lp:WaitForChild("PlayerGui")

local failed = SwordSfx.Preload()
title.Text = failed == 0 and "Suara pedang es" or ("Suara pedang es (" .. failed .. " gagal dimuat)")
