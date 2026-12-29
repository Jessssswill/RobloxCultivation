-- Tampilan zona Desa Shiqiao & Sekte Lanyun. Skrip ini sengaja terpisah dari ZoneLighting supaya tidak tertimpa sinkron Rojo.
-- Selama pemain di dalam zona, nilainya ditulis setiap frame (mengalahkan tween ZoneLighting versi apa pun); saat keluar, ZoneLighting kembali memegang kendali.
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Terrain = workspace:WaitForChild("Terrain")
local player = Players.LocalPlayer
local C = Color3.fromRGB
local atm = Lighting:FindFirstChildOfClass("Atmosphere")
local cc = Lighting:FindFirstChild("SectColor") or Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
local rays = Lighting:FindFirstChildOfClass("SunRaysEffect")
local skies = ReplicatedStorage:WaitForChild("ZoneSkies", 10)
local clouds = Terrain:FindFirstChildOfClass("Clouds")
local FADE = 3.5

local ZONES = {
	{
		-- Heaven (Kerajaan Awan): matahari sore rendah dari barat daya (bayangan panjang), kabut putih kebiruan,
		-- emas lembut. QiColor (QiClient) sudah menambah saturasi +0.15 dan kontras +0.08, jadi nilai cc di sini
		-- dikurangi supaya totalnya saturasi -0.07 dan kontras +0.12.
		name = "Heaven", x0 = 300, x1 = 4000, z0 = 3200, z1 = 8000, sky = "HeavenSky", clouds = true, lat = 57,
		cloudProps = {Cover = 0.5, Density = 0.5, Color = C(255, 252, 248)},
		-- air kolam Heaven (Terrain Water): hijau giok jernih, dikembalikan saat keluar zona
		terrain = {},
		water = {color = C(62, 128, 124), transparency = 0.5, reflectance = 0.4},
		props = {
			[Lighting] = {ClockTime = 16.2, Brightness = 1.9, Ambient = C(112, 110, 114), OutdoorAmbient = C(150, 156, 170), ExposureCompensation = -0.2,
				ShadowSoftness = 0.22, EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.7, ColorShift_Top = C(255, 226, 186), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.35, Offset = 0.3, Haze = 1.5, Glare = 0.3, Color = C(224, 234, 248), Decay = C(246, 228, 186)},
			[cc] = {TintColor = C(255, 246, 234), Saturation = -0.22, Contrast = 0.04, Brightness = -0.01},
			[bloom] = {Intensity = 0.4, Threshold = 1.9, Size = 28},
			[rays] = {Intensity = 0.12, Spread = 0.55},
		},
	},
	{
		-- Desa Shiqiao (2026-12-29, pilihan Yupri): langit biru lembut, matahari sore hangat, kabut tipis di kaki gunung.
		-- Warna kabut ikut gambar langit, jadi ShiqiaoSky (mendung) diganti ShiqiaoSkyCerah. Suasana mendung lama dipakai desa terbakar (TesDesaTerbakar).
		name = "Shiqiao", x0 = 1520, x1 = 2480, z0 = 372, z1 = 1320, sky = "ShiqiaoSkyCerah", clouds = true,
		cloudProps = {Cover = 0.58, Density = 0.4, Color = C(255, 250, 242)},
		props = {
			[Lighting] = {ClockTime = 15.4, Brightness = 3, Ambient = C(122, 124, 128), OutdoorAmbient = C(164, 168, 174), ExposureCompensation = 0.26,
				ShadowSoftness = 0.35, EnvironmentDiffuseScale = 0.35, EnvironmentSpecularScale = 0.5, ColorShift_Top = C(255, 226, 184), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.27, Offset = 0.2, Haze = 1.4, Glare = 0.1, Color = C(226, 230, 232), Decay = C(210, 210, 208)},
			[cc] = {TintColor = C(255, 250, 240), Saturation = -0.06, Contrast = 0.1, Brightness = 0},
			[bloom] = {Intensity = 0.22, Threshold = 1.8, Size = 22},
			[rays] = {Intensity = 0.06, Spread = 0.6},
		},
		terrain = {Grass = C(100, 130, 60), LeafyGrass = C(86, 118, 54), Ground = C(100, 84, 66), Rock = C(128, 128, 124), Mud = C(84, 74, 60), Slate = C(120, 118, 112), Cobblestone = C(130, 130, 116)},
		water = {color = C(38, 104, 96), transparency = 0.62, reflectance = 0.5},
	},
	{
		name = "Lanyun", x0 = 1150, x1 = 2960, z0 = -460, z1 = 372, sky = "LanyunSky",
		props = {
			[Lighting] = {ClockTime = 17.35, Brightness = 2.4, Ambient = C(110, 118, 145), OutdoorAmbient = C(150, 165, 200), ExposureCompensation = 0.35, ShadowSoftness = 0.5,
				EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.6, ColorShift_Top = C(150, 175, 230)},
			[atm] = {Density = 0.34, Offset = 0.22, Haze = 1.6, Glare = 0, Color = C(176, 204, 230), Decay = C(120, 150, 192)},
			[cc] = {TintColor = C(244, 246, 255), Saturation = -0.12, Contrast = 0.08},
			[bloom] = {Intensity = 0.45, Threshold = 1.5, Size = 26},
			[rays] = {Intensity = 0.05},
		},
	},
	{
		-- Lembah Duanyun (Sekte Lanyun baru): ngarai karst hijau berkabut, siang mendung lembut, batu kapur kelabu
		-- dengan lumut & rumput hijau, kabut lembah putih kehijauan (foto standar Will: ngarai Wulong & Tianmen).
		name = "Duanyun", x0 = 2420, x1 = 3000, z0 = -2420, z1 = -700, sky = "IronSky", clouds = true,
		-- Tahap 9 (2026-11-12): ShiqiaoSky diganti IronSky (kelabu rata) + awan mendung putih. Muka ShiqiaoSky tidak serasi
		-- (muka timur biru malam, muka atas terang) -> garis sambungan & semburat ungu di cakrawala ngarai.
		cloudProps = {Cover = 0.88, Density = 0.45, Color = C(236, 240, 238)},
		props = {
			[Lighting] = {ClockTime = 14.2, Brightness = 2.1, Ambient = C(118, 128, 120), OutdoorAmbient = C(160, 172, 160), ExposureCompensation = 0.25,
				ShadowSoftness = 0.85, EnvironmentDiffuseScale = 0.8, EnvironmentSpecularScale = 0.45, ColorShift_Top = C(240, 244, 236), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.33, Offset = 0.22, Haze = 1.7, Glare = 0, Color = C(206, 220, 212), Decay = C(132, 152, 142)},
			[cc] = {TintColor = C(246, 252, 246), Saturation = -0.04, Contrast = 0.12, Brightness = -0.01},
			[bloom] = {Intensity = 0.25, Threshold = 1.8, Size = 22},
			[rays] = {Intensity = 0.03},
		},
		terrain = {Rock = C(100, 104, 98), Slate = C(84, 88, 82), Limestone = C(98, 104, 94), Ground = C(74, 92, 56), Grass = C(70, 102, 52),
			LeafyGrass = C(62, 94, 48), Mud = C(78, 74, 58), Pavement = C(128, 126, 118), Cobblestone = C(116, 114, 104)},
		water = {color = C(52, 104, 92), transparency = 0.55, reflectance = 0.45},
	},
	{
		-- Lembah Chiyan (2026-11-28, pilihan Will "Hijau, aksen merah" + "Siang cerah berkabut tipis"): lembah hijau, tebing batu abu
		-- dengan pita batu merah-oranye (Sandstone) dan lumut, jalan tanah merah (Ground), air toska jernih, langit biru berawan tipis.
		-- QiColor (QiClient) sudah menambah saturasi +0.15 dan kontras +0.08.
		name = "Chiyan", x0 = 3006, x1 = 4050, z0 = -944, z1 = 144, clouds = true,
		cloudProps = {Cover = 0.55, Density = 0.35, Color = C(255, 255, 255)},
		props = {
			[Lighting] = {ClockTime = 13.4, Brightness = 2.7, Ambient = C(118, 122, 126), OutdoorAmbient = C(160, 168, 176), ExposureCompensation = 0.12,
				ShadowSoftness = 0.35, EnvironmentDiffuseScale = 0.8, EnvironmentSpecularScale = 0.5, ColorShift_Top = C(255, 244, 228), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.27, Offset = 0.28, Haze = 1.1, Glare = 0.12, Color = C(204, 220, 238), Decay = C(146, 170, 196)},
			[cc] = {TintColor = C(252, 252, 255), Saturation = -0.05, Contrast = 0.06, Brightness = 0},
			[bloom] = {Intensity = 0.28, Threshold = 1.7, Size = 24},
			[rays] = {Intensity = 0.07, Spread = 0.6},
		},
		terrain = {Grass = C(92, 128, 58), LeafyGrass = C(74, 110, 48), Rock = C(122, 120, 114), Slate = C(96, 98, 94),
			Sandstone = C(160, 90, 62), Ground = C(128, 86, 60), Mud = C(88, 76, 60), Cobblestone = C(128, 124, 114)},
		water = {color = C(36, 118, 106), transparency = 0.5, reflectance = 0.35},
	},
	{
		-- Hutan Lingshou (2026-12-02, prioritas #7): siang redup di bawah kanopi, kabut hijau, sinar matahari menembus daun.
		name = "Lingshou", x0 = 1686, x1 = 2272, z0 = -963, z1 = -460,
		props = {
			[Lighting] = {ClockTime = 15.0, Brightness = 1.9, Ambient = C(96, 112, 96), OutdoorAmbient = C(128, 150, 128), ExposureCompensation = 0.05,
				ShadowSoftness = 0.6, EnvironmentDiffuseScale = 0.7, EnvironmentSpecularScale = 0.4, ColorShift_Top = C(230, 240, 210), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.36, Offset = 0.18, Haze = 2.0, Glare = 0.05, Color = C(170, 200, 180), Decay = C(100, 130, 110)},
			[cc] = {TintColor = C(240, 252, 240), Saturation = -0.02, Contrast = 0.08, Brightness = 0},
			[bloom] = {Intensity = 0.3, Threshold = 1.7, Size = 24},
			[rays] = {Intensity = 0.12, Spread = 0.7},
		},
		terrain = {Grass = C(70, 104, 52), LeafyGrass = C(58, 92, 44), Ground = C(78, 66, 48), Mud = C(70, 60, 46), Rock = C(92, 100, 90), Slate = C(80, 88, 80)},
		water = {color = C(40, 88, 72), transparency = 0.6, reflectance = 0.4},
	},
	{
		-- Gua Laolong (2026-12-02, prioritas #7): gua gelap dingin kebiruan, lava oranye (beda dari Gua Api Yanmu yang merah-ungu).
		-- Diterangkan 2026-12-02: versi pertama hitam total di Play (tanah hampir semua Basalt).
		name = "Laolong", x0 = 1637, x1 = 2271, z0 = -1723, z1 = -963,
		props = {
			[Lighting] = {ClockTime = 0.5, Brightness = 1.2, Ambient = C(175, 185, 215), OutdoorAmbient = C(175, 185, 215), ExposureCompensation = 0.85,
				ShadowSoftness = 0.5, EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.6, ColorShift_Top = C(0, 0, 0), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.25, Offset = 0.05, Haze = 1.3, Glare = 0, Color = C(70, 78, 100), Decay = C(110, 56, 30)},
			[cc] = {TintColor = C(248, 240, 236), Saturation = 0, Contrast = 0.18, Brightness = 0},
			[bloom] = {Intensity = 0.7, Threshold = 1.3, Size = 30},
			[rays] = {Intensity = 0},
		},
		terrain = {Basalt = C(96, 94, 102), CrackedLava = C(255, 110, 40), Slate = C(104, 102, 108), Rock = C(110, 108, 114)},
		water = {color = C(30, 70, 76), transparency = 0.6, reflectance = 0.5},
	},
	{
		-- Gua Api Yanmu (2026-12-02, prioritas #7): kawah iblis merah-ungu, api magenta (beda dari lava oranye Gua Laolong).
		-- Diterangkan 2026-12-02: gua tertutup di pulau y ~1400, cahaya hanya dari ambient; versi pertama hitam total.
		name = "GuaApiYanmu", x0 = 7624, x1 = 8376, z0 = 1360, z1 = 2452,
		props = {
			[Lighting] = {ClockTime = 0, Brightness = 1.0, Ambient = C(220, 160, 190), OutdoorAmbient = C(220, 160, 190), ExposureCompensation = 0.9,
				ShadowSoftness = 0.5, EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.6, ColorShift_Top = C(0, 0, 0), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.25, Offset = 0.05, Haze = 1.2, Glare = 0, Color = C(120, 50, 80), Decay = C(150, 60, 30)},
			[cc] = {TintColor = C(255, 236, 240), Saturation = 0.05, Contrast = 0.2, Brightness = 0},
			[bloom] = {Intensity = 0.8, Threshold = 1.2, Size = 32},
			[rays] = {Intensity = 0},
		},
		terrain = {Basalt = C(92, 78, 90), CrackedLava = C(230, 60, 90)},
		water = {color = C(40, 20, 30), transparency = 0.5, reflectance = 0.3},
	},
	{
		-- Pilar Kesembilan (2026-12-02, prioritas #7): badai abadi di atas dataran garam. ZoneLighting tidak punya preset "Tribulation".
		name = "PilarKesembilan", x0 = 1272, x1 = 2528, z0 = -3076, z1 = -1824, sky = "IronSky", clouds = true,
		cloudProps = {Cover = 0.95, Density = 0.7, Color = C(110, 112, 128)},
		props = {
			[Lighting] = {ClockTime = 14.0, Brightness = 1.2, Ambient = C(84, 88, 104), OutdoorAmbient = C(110, 116, 136), ExposureCompensation = 0.1,
				ShadowSoftness = 0.9, EnvironmentDiffuseScale = 0.7, EnvironmentSpecularScale = 0.5, ColorShift_Top = C(200, 210, 235), ColorShift_Bottom = C(0, 0, 0)},
			[atm] = {Density = 0.42, Offset = 0.2, Haze = 2.2, Glare = 0, Color = C(120, 124, 144), Decay = C(70, 72, 90)},
			[cc] = {TintColor = C(236, 240, 255), Saturation = -0.18, Contrast = 0.16, Brightness = 0},
			[bloom] = {Intensity = 0.45, Threshold = 1.5, Size = 26},
			[rays] = {Intensity = 0.02},
		},
		terrain = {Salt = C(232, 228, 220), Limestone = C(200, 196, 188), Rock = C(96, 98, 108), Slate = C(84, 86, 96)},
		water = {color = C(70, 80, 96), transparency = 0.6, reflectance = 0.5},
	},
}

-- Duanyun timur (perluasan 2026-11-10): sama dengan Duanyun, kotaknya berhenti di z -960 supaya tidak menimpa Lembah Chiyan
for _, z in ZONES do
	if z.name == "Duanyun" then
		local e = table.clone(z)
		e.name, e.x0, e.x1, e.z0, e.z1 = "DuanyunTimur", 3000, 4600, -2420, -960
		table.insert(ZONES, e)
		break
	end
end

local function lerp(a, b, t)
	if typeof(a) == "number" then return a + (b - a) * t end
	return a:Lerp(b, t)
end

local baseTerrain, baseWater = nil, nil
local function applyTerrain(z)
	if z and z.terrain then
		if not baseTerrain then
			baseTerrain = {}
			for k in z.terrain do baseTerrain[k] = Terrain:GetMaterialColor(Enum.Material[k]) end
			baseWater = {color = Terrain.WaterColor, transparency = Terrain.WaterTransparency, reflectance = Terrain.WaterReflectance}
		end
		for k, v in z.terrain do Terrain:SetMaterialColor(Enum.Material[k], v) end
		Terrain.WaterColor, Terrain.WaterTransparency, Terrain.WaterReflectance = z.water.color, z.water.transparency, z.water.reflectance
	elseif baseTerrain then
		for k, v in baseTerrain do Terrain:SetMaterialColor(Enum.Material[k], v) end
		Terrain.WaterColor, Terrain.WaterTransparency, Terrain.WaterReflectance = baseWater.color, baseWater.transparency, baseWater.reflectance
	end
end

local stash, mySky = nil, nil
local function applySky(name)
	if mySky then
		mySky.Parent = nil
		mySky = nil
	end
	local want = name and skies and skies:FindFirstChild(name)
	if want then
		if not stash then
			stash = {}
			for _, s in Lighting:GetChildren() do
				if s:IsA("Sky") then
					table.insert(stash, s)
					s.Parent = nil
				end
			end
		else
			for _, s in Lighting:GetChildren() do
				if s:IsA("Sky") then s.Parent = nil end
			end
		end
		mySky = want:Clone()
		mySky.Parent = Lighting
	elseif stash then
		for _, s in stash do s.Parent = Lighting end
		stash = nil
	end
end

local current, fromVals, t0 = nil, nil, 0
local baseLat = Lighting.GeographicLatitude
local dof = Lighting:FindFirstChildOfClass("DepthOfFieldEffect")
local dofOn = dof and dof.Enabled
local cloudsBase = clouds and clouds.Enabled
local cloudsSaved = nil

local function setZone(z)
	current = z
	t0 = os.clock()
	fromVals = {}
	if z then
		for inst, props in z.props do
			if inst then
				fromVals[inst] = {}
				for k in props do fromVals[inst][k] = inst[k] end
			end
		end
	end
	applySky(z and z.sky)
	Lighting.GeographicLatitude = (z and z.lat) or baseLat
	if dof then
		if z and z.name == "Heaven" then dof.Enabled = false else dof.Enabled = dofOn end
	end
	applyTerrain(z)
	if clouds then
		if z and z.clouds == false then
			clouds.Enabled = false
		elseif z and z.clouds == true then
			clouds.Enabled = true
		else
			clouds.Enabled = cloudsBase
		end
		-- awan langit khusus zona; nilai aslinya dikembalikan saat keluar zona
		if z and z.cloudProps then
			if not cloudsSaved then cloudsSaved = {Cover = clouds.Cover, Density = clouds.Density, Color = clouds.Color} end
			for k, v in z.cloudProps do clouds[k] = v end
		elseif cloudsSaved then
			for k, v in cloudsSaved do clouds[k] = v end
			cloudsSaved = nil
		end
	end
end

local function inside(z, p, m)
	return p.X >= z.x0 - m and p.X <= z.x1 + m and p.Z >= z.z0 - m and p.Z <= z.z1 + m
end

local acc = 0
RunService.RenderStepped:Connect(function(dt)
	acc += dt
	if acc > 0.25 then
		acc = 0
		local char = player.Character
		local root = char and char:FindFirstChild("HumanoidRootPart")
		if root then
			local found
			for _, z in ZONES do
				if inside(z, root.Position, z == current and 12 or 0) then
					found = z
					break
				end
			end
			if current and found ~= current and inside(current, root.Position, 12) then found = current end
			if found ~= current then setZone(found) end
		end
	end
	if current and not Lighting:GetAttribute("FxLightingLock") then -- skill domains (IceLotus) take over Lighting briefly
		local a = math.clamp((os.clock() - t0) / FADE, 0, 1)
		a = a * a * (3 - 2 * a)
		for inst, props in current.props do
			if inst then
				local from = fromVals[inst]
				for k, v in props do
					inst[k] = lerp(from[k], v, a)
				end
			end
		end
	end
end)
