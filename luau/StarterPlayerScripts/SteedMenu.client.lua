-- Menu kuda (client): pilih kuda + armor, dengan pratinjau 3D yang bisa diputar. Dibuka lewat tombol "Stable" di sebelah
-- tombol kuda atau tombol N. Daftarnya di ReplicatedStorage.SteedConfig (Horses, Armor.Sets); pilihan dikirim ke server
-- (QiRemotes.SteedArmor "choose") dan divalidasi serta disimpan di modul SteedArmor.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local ContentProvider = game:GetService("ContentProvider")
local player = Players.LocalPlayer
local remote = RS:WaitForChild("QiRemotes"):WaitForChild("SteedArmor")
local CFG = require(RS:WaitForChild("SteedConfig"))
local HORSES = RS:WaitForChild("SteedHorses")
local SETS = RS:WaitForChild("SteedArmorSets")

-- warna gulungan kertas, sama dengan panel lain di QiClient
local PAPER, PAPER_EDGE = Color3.fromRGB(240, 226, 188), Color3.fromRGB(176, 140, 88)
local INK, CINNABAR = Color3.fromRGB(46, 28, 18), Color3.fromRGB(170, 36, 28)
local WOOD, GOLD, IVORY = Color3.fromRGB(88, 48, 26), Color3.fromRGB(212, 170, 80), Color3.fromRGB(246, 234, 204)
local TITLE = Enum.Font.Fondamento
local BODY = Font.fromEnum(Enum.Font.Merriweather)
local BOLD = Font.new(BODY.Family, Enum.FontWeight.Bold)
local W, H = 880, 500
local HEAD, BODY_MID = Vector3.new(0, 11.2, 5.5), Vector3.new(0, 6.8, 1)   -- titik yang dilihat kamera, dari RootPart (di tanah)

local function make(class, props, parent)
	local o = Instance.new(class)
	for k, v in props do o[k] = v end
	o.Parent = parent
	return o
end

-- ================================================================ kuda & armor di dalam ViewportFrame
local function frozen(model)
	local c = model:Clone()
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true end
	end
	return c
end

local function fill(world, horseId, setName)
	world:ClearAllChildren()
	local horse = frozen(HORSES[horseId])
	horse.Parent = world
	local set = setName and SETS:FindFirstChild(setName .. "_" .. horseId)
	if set then
		local c = frozen(set)
		c:PivotTo(horse.RootPart.CFrame * c.RootPart.CFrame:ToObjectSpace(c:GetPivot()))
		c.Parent = world
		local tassels = horse:FindFirstChild("Tassels")
		if tassels then tassels.Transparency = 1 end
	end
	return horse
end

-- kamera melihat titik `at` (relatif RootPart), berputar `angle` dari depan kuda
local function aim(cam, horse, angle, at, dist, height)
	local root = horse.RootPart.CFrame
	local front = Vector3.new(root.ZVector.X, 0, root.ZVector.Z).Unit
	local target = horse.RootPart.Position + front * at.Z + Vector3.new(0, at.Y, 0)
	local dir = CFrame.Angles(0, angle, 0):VectorToWorldSpace(front)
	cam.CFrame = CFrame.lookAt(target + dir * dist + Vector3.new(0, height, 0), target)
end

local function viewport(props, parent)
	local v = make("ViewportFrame", props, parent)
	v.BackgroundTransparency = 1
	v.Ambient, v.LightColor = Color3.fromRGB(170, 165, 155), Color3.fromRGB(255, 246, 228)
	v.LightDirection = Vector3.new(-0.6, -1, -0.5)
	v.CurrentCamera = make("Camera", {FieldOfView = 30}, v)
	return v, make("WorldModel", {}, v)
end

-- ================================================================ panel
local gui = make("ScreenGui", {Name = "SteedMenu", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 30,
	Enabled = false}, player:WaitForChild("PlayerGui"))
local horseId, setName = CFG.Horses.Default, false      -- yang sedang dilihat di menu (belum tentu sudah dipilih)
local angle, dragging = math.rad(50), nil
local world, cam, shown, chooseBtn, nameLabel
local horseCards, armorCards = {}, {}

local function nameOf(list, id)
	for _, v in list do if v.Id == id then return v.Name end end
	return nil
end

local function refresh()
	if not world then return end
	shown = fill(world, horseId, setName)
	nameLabel.Text = nameOf(CFG.Horses.List, horseId)
	for id, card in horseCards do
		card.Stroke.Color, card.Stroke.Thickness = id == horseId and CINNABAR or PAPER_EDGE, id == horseId and 4 or 1.5
	end
	for id, card in armorCards do
		card.Stroke.Color, card.Stroke.Thickness = id == setName and CINNABAR or PAPER_EDGE, id == setName and 4 or 1.5
	end
end

local function refreshButton()
	if not chooseBtn then return end
	local same = player:GetAttribute("SteedHorse") == horseId and (player:GetAttribute("SteedArmor") or false) == setName
	chooseBtn.Text = same and "Chosen" or "Choose"
	chooseBtn.BackgroundColor3 = same and WOOD or CINNABAR
	chooseBtn.AutoButtonColor = not same
end

local function pick(h, s)
	horseId, setName = h, s
	refresh()
	refreshButton()
end

local function card(parent, size, text, order)
	local b = make("TextButton", {Size = size, LayoutOrder = order, Text = "", BackgroundColor3 = IVORY}, parent)
	make("UICorner", {CornerRadius = UDim.new(0, 8)}, b)
	make("UIStroke", {Name = "Stroke", Color = PAPER_EDGE, Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border}, b)
	make("TextLabel", {Size = UDim2.new(1, -4, 0, 40), Position = UDim2.new(0, 2, 1, -42), BackgroundTransparency = 1,
		Text = text, TextColor3 = INK, FontFace = BOLD, TextSize = 17, TextWrapped = true}, b)
	return b
end

local function row(panel, title, y, height)
	make("TextLabel", {Position = UDim2.fromOffset(404, y), Size = UDim2.fromOffset(440, 26), BackgroundTransparency = 1,
		Text = title, TextColor3 = CINNABAR, FontFace = BOLD, TextSize = 20, TextXAlignment = Enum.TextXAlignment.Left}, panel)
	local f = make("Frame", {Position = UDim2.fromOffset(404, y + 30), Size = UDim2.fromOffset(446, height),
		BackgroundTransparency = 1}, panel)
	make("UIListLayout", {FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 10),
		SortOrder = Enum.SortOrder.LayoutOrder}, f)
	return f
end

local function build()
	local panel = make("Frame", {Name = "Panel", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(W, H), BackgroundColor3 = PAPER, Active = true}, gui)
	make("UICorner", {CornerRadius = UDim.new(0, 6)}, panel)
	make("UIStroke", {Color = PAPER_EDGE, Thickness = 2}, panel)
	local scale = make("UIScale", {}, panel)
	local function fit()
		local v = gui.AbsoluteSize
		scale.Scale = math.min(1.15, v.X * 0.94 / W, v.Y * 0.9 / (H + 28))
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	fit()
	for y = 0, 1 do                                          -- batang kayu gulungan di atas & bawah
		local rod = make("Frame", {AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, y),
			Size = UDim2.new(1, 26, 0, 22), BackgroundColor3 = WOOD}, panel)
		make("UICorner", {CornerRadius = UDim.new(1, 0)}, rod)
		for x = 0, 1 do
			local cap = make("Frame", {AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, 0.5),
				Size = UDim2.fromOffset(16, 30), BackgroundColor3 = GOLD}, rod)
			make("UICorner", {CornerRadius = UDim.new(0, 5)}, cap)
		end
	end

	-- kiri: pratinjau
	local stage = make("Frame", {Position = UDim2.fromOffset(24, 28), Size = UDim2.fromOffset(360, 444),
		BackgroundColor3 = Color3.new(1, 1, 1)}, panel)
	make("UICorner", {CornerRadius = UDim.new(0, 8)}, stage)
	make("UIStroke", {Color = GOLD, Thickness = 2}, stage)
	make("UIGradient", {Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(150, 176, 178), Color3.fromRGB(70, 84, 82))}, stage)
	local view
	view, world = viewport({Size = UDim2.fromScale(1, 1), Active = true}, stage)
	cam = view.CurrentCamera
	view.InputBegan:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then
			dragging = i.Position.X
		end
	end)
	nameLabel = make("TextLabel", {Position = UDim2.new(0, 0, 1, -52), Size = UDim2.new(1, 0, 0, 44), BackgroundTransparency = 1,
		Font = TITLE, TextSize = 36, TextColor3 = IVORY, TextStrokeTransparency = 0.5}, stage)

	-- kanan: judul, kartu kuda, kartu armor, tombol
	make("TextLabel", {Position = UDim2.fromOffset(404, 18), Size = UDim2.fromOffset(380, 48), BackgroundTransparency = 1,
		Text = "Stable", Font = TITLE, TextSize = 42, TextColor3 = INK, TextXAlignment = Enum.TextXAlignment.Left}, panel)
	local close = make("TextButton", {AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -24, 0, 20),
		Size = UDim2.fromOffset(48, 44), BackgroundColor3 = WOOD, Text = "X", TextColor3 = IVORY, FontFace = BOLD, TextSize = 22}, panel)
	make("UICorner", {CornerRadius = UDim.new(0, 8)}, close)
	close.Activated:Connect(function() gui.Enabled = false end)

	local horses = row(panel, "Horse", 68, 150)
	for i, h in CFG.Horses.List do
		local b = card(horses, UDim2.fromOffset(142, 150), h.Name, i)
		local v, w = viewport({Size = UDim2.new(1, -8, 1, -44), Position = UDim2.fromOffset(4, 4)}, b)
		aim(v.CurrentCamera, fill(w, h.Id, false), math.rad(40), HEAD, 18, 1)
		b.Activated:Connect(function() pick(h.Id, setName) end)
		horseCards[h.Id] = b
	end
	local armors = row(panel, "Armor", 258, 132)
	local none = card(armors, UDim2.fromOffset(104, 132), "None", 0)
	local bare, bareWorld = viewport({Size = UDim2.new(1, -6, 1, -46), Position = UDim2.fromOffset(3, 3)}, none)
	aim(bare.CurrentCamera, fill(bareWorld, CFG.Horses.Default, false), math.rad(40), HEAD, 18, 1)
	none.Activated:Connect(function() pick(horseId, false) end)
	armorCards[false] = none
	for i, s in CFG.Armor.Sets do
		local b = card(armors, UDim2.fromOffset(104, 132), s.Name, i)
		local v, w = viewport({Size = UDim2.new(1, -6, 1, -46), Position = UDim2.fromOffset(3, 3)}, b)
		aim(v.CurrentCamera, fill(w, CFG.Horses.Default, s.Id), math.rad(40), HEAD, 18, 1)
		b.Activated:Connect(function() pick(horseId, s.Id) end)
		armorCards[s.Id] = b
	end
	chooseBtn = make("TextButton", {Position = UDim2.fromOffset(404, 428), Size = UDim2.fromOffset(446, 48),
		TextColor3 = IVORY, FontFace = BOLD, TextSize = 22}, panel)
	make("UICorner", {CornerRadius = UDim.new(0, 8)}, chooseBtn)
	make("UIStroke", {Color = GOLD, Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border}, chooseBtn)
	chooseBtn.Activated:Connect(function() remote:FireServer("choose", horseId, setName) end)
end

UIS.InputChanged:Connect(function(i)
	if dragging and (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) then
		angle += (i.Position.X - dragging) * 0.012
		dragging = i.Position.X
	end
end)
UIS.InputEnded:Connect(function(i)
	if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then dragging = nil end
end)
RunService.RenderStepped:Connect(function(dt)
	if not (gui.Enabled and shown) then return end
	if not dragging then angle += dt * 0.35 end
	aim(cam, shown, angle, BODY_MID, 44, 4)
end)

-- ================================================================ buka / tutup
local function canUse()
	return player:GetAttribute("Race") == "Mortal"       -- kuda khusus ras Mortal
end

local function toggle()
	if gui.Enabled then gui.Enabled = false return end
	if not canUse() then return end
	if not world then build() end
	pick(player:GetAttribute("SteedHorse") or CFG.Horses.Default, player:GetAttribute("SteedArmor") or false)
	gui.Enabled = true
end

local steedGui = player.PlayerGui:WaitForChild("SteedGui")
local horseBtn = steedGui:WaitForChild("TextButton")
local openBtn = horseBtn:Clone()
openBtn.Name = "StableButton"
openBtn.Position = horseBtn.Position - UDim2.fromOffset(horseBtn.Size.X.Offset + 8, 0)
openBtn.Text = "Stable [" .. CFG.Horses.MenuKey.Name .. "]"
openBtn.Parent = steedGui
openBtn.Activated:Connect(toggle)
UIS.InputBegan:Connect(function(input, gp)
	if not gp and input.KeyCode == CFG.Horses.MenuKey then toggle() end
end)

local function raceChanged()
	openBtn.Visible = canUse()
	if not canUse() then gui.Enabled = false end
end
player:GetAttributeChangedSignal("Race"):Connect(raceChanged)
raceChanged()

-- gambar kuda & armor pilihan dimuat duluan, supaya kudanya tidak putih polos waktu dipanggil
local function preload()
	refreshButton()
	local id, set = player:GetAttribute("SteedHorse"), player:GetAttribute("SteedArmor")
	if not (id and canUse()) then return end
	local list = HORSES[id]:GetDescendants()
	local armor = set and SETS:FindFirstChild(set .. "_" .. id)
	if armor then table.move(armor:GetDescendants(), 1, #armor:GetDescendants(), #list + 1, list) end
	ContentProvider:PreloadAsync(list)
end
for _, name in {"SteedHorse", "SteedArmor", "Race"} do player:GetAttributeChangedSignal(name):Connect(preload) end
preload()
