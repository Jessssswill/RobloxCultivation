-- SteedArmor (ModuleScript, ServerScriptService): pilihan kuda + pasang & lepas armornya di SERVER, dengan validasi,
-- efek (kilau qi + suara logam), dan simpanan per pemain (DataStore "SteedArmor_v1", terpisah dari data utama game).
-- Dipakai oleh: SteedArmorServer (RemoteEvent QiRemotes.SteedArmor, muat/simpan data) dan SteedServer (memunculkan kuda
-- pilihan + armor pilihan terakhir). Daftar kuda, armor, dan angka di ReplicatedStorage.SteedConfig (Horses, Armor).
-- Set armor = Model "<set>_<kuda>" di ReplicatedStorage.SteedArmorSets; MeshPart di dalamnya di-skin ke tulang kuda yang
-- sama, jadi setelah dipindah ke model kuda (dilas ke RootPart kuda) ia ikut setiap gerak animasi.
-- Atribut pemain untuk client: SteedHorse = kuda pilihan, SteedArmor = armor yang dipakai (nil = polos).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local DSS = game:GetService("DataStoreService")
local Debris = game:GetService("Debris")
local STEED = require(RS:WaitForChild("SteedConfig"))
local CFG, HORSES = STEED.Armor, STEED.Horses
local SETS = RS:WaitForChild("SteedArmorSets")

local setById, horseById = {}, {}
for _, v in CFG.Sets do setById[v.Id] = v end
for _, v in HORSES.List do horseById[v.Id] = v end

local M = {}
-- [player] = {owned = {[set] = true}, equipped = "set" | false, armor = set terakhir dipilih, horse = kuda, loaded = bool}
local data = {}
local dirty, last = {}, {}
local store
do
	local ok, s = pcall(function() return DSS:GetDataStore(CFG.DataStore) end)
	if ok then store = s else warn("[SteedArmor] DataStore tidak tersedia:", s) end
end

local function key(plr)
	return "u_" .. plr.UserId
end

-- ================================================================ data pemain
function M.load(plr)
	local d = {owned = {}, equipped = false, armor = CFG.Default, horse = HORSES.Default, loaded = store == nil}
	data[plr] = d
	if store then
		for attempt = 1, 3 do
			local ok, v = pcall(function() return store:GetAsync(key(plr)) end)
			if ok then
				if type(v) == "table" then
					if type(v.owned) == "table" then
						for k, b in v.owned do
							if b == true and type(k) == "string" then d.owned[k] = true end
						end
					end
					-- set yang sudah tidak ada (GiokLangit, khusus kuda lama) diganti set bawaan
					if type(v.equipped) == "string" then d.equipped = setById[v.equipped] and v.equipped or CFG.Default end
					if setById[v.armor] then d.armor = v.armor elseif d.equipped then d.armor = d.equipped end
					if horseById[v.horse] then d.horse = v.horse end
				end
				d.loaded = true
				break
			end
			warn("[SteedArmor] gagal memuat", plr.Name, v)
			task.wait(1.5 * attempt)
		end
	end
	return d
end

-- simpan hanya kalau data berhasil dimuat (supaya data lama tidak tertimpa nilai bawaan) dan ada perubahan
function M.save(plr)
	local d = data[plr]
	if not (store and d and d.loaded and dirty[plr]) then return end
	dirty[plr] = nil
	local payload = {owned = d.owned, equipped = d.equipped or nil, armor = d.armor, horse = d.horse, v = 2}
	local ok, err = pcall(function()
		store:UpdateAsync(key(plr), function() return payload, {plr.UserId} end)
	end)
	if not ok then
		dirty[plr] = true
		warn("[SteedArmor] gagal menyimpan", plr.Name, err)
	end
end

function M.forget(plr)
	data[plr], dirty[plr], last[plr] = nil, nil, nil
end

function M.equipped(plr)
	local d = data[plr]
	return d and d.equipped or nil
end

-- kuda pilihan pemain (nama Model di ReplicatedStorage.SteedHorses)
function M.horse(plr)
	local d = data[plr]
	return d and d.horse or HORSES.Default
end

-- salin pilihan ke atribut pemain (dibaca menu, teks tombol, dan SteedServer)
function M.sync(plr)
	local d = data[plr]
	if not d then return end
	plr:SetAttribute("SteedArmor", d.equipped or nil)
	plr:SetAttribute("SteedHorse", d.horse)
end

-- pemain memiliki set ini? (set Free dimiliki semua; set lain lewat M.grant, misal dari toko/hadiah nanti)
function M.owns(plr, setName)
	local set = typeof(setName) == "string" and setById[setName]
	if not set then return false end
	if set.Free then return true end
	local d = data[plr]
	return d ~= nil and d.owned[setName] == true
end

function M.grant(plr, setName)
	local d = data[plr]
	if d and setById[setName] then
		d.owned[setName] = true
		dirty[plr] = true
	end
end

-- kuda milik pemain yang sedang dinaiki / dipanggil
function M.horseOf(plr)
	for _, m in workspace:GetChildren() do
		if m:IsA("Model") and m:FindFirstChild("RootPart")
			and (m:GetAttribute("Rider") == plr.UserId or m:GetAttribute("Summoner") == plr.UserId) then
			return m
		end
	end
	return nil
end

-- ================================================================ pasang / lepas
function M.remove(horse)
	for _, p in horse:GetChildren() do
		if p:IsA("BasePart") and p:GetAttribute("SteedArmor") then p:Destroy() end
	end
	local tassels = horse:FindFirstChild("Tassels")
	if tassels then tassels.Transparency = 0 end
	horse:SetAttribute("ArmorSet", nil)
end

-- kloning set, samakan skala & posisi dengan kuda, pindahkan MeshPart-nya ke model kuda dan las ke RootPart kuda.
-- Kuda harus sudah di Workspace (WeldConstraint yang dibuat di luar Workspace tidak menyimpan posisi).
function M.apply(horse, setName)
	local set = SETS:FindFirstChild(setName .. "_" .. tostring(horse:GetAttribute("Kuda")))
	local hrp = horse:FindFirstChild("RootPart")
	if not (set and hrp and horse:IsDescendantOf(workspace)) then return false end
	M.remove(horse)
	local c = set:Clone()
	c:ScaleTo(horse:GetScale())
	local crp = c:FindFirstChild("RootPart")
	c:PivotTo(hrp.CFrame * crp.CFrame:ToObjectSpace(c:GetPivot()))
	for _, p in c:GetChildren() do
		if p:IsA("MeshPart") then
			p.Anchored = false
			p.Massless, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
			p:SetAttribute("SteedArmor", setName)
			p.Parent = horse
			local w = Instance.new("WeldConstraint")
			w.Name = "ArmorWeld"
			w.Part0, w.Part1 = hrp, p
			w.Parent = p
		end
	end
	c:Destroy()
	local tassels = horse:FindFirstChild("Tassels")   -- jumbai dada bawaan kuda menembus armor saat berlari
	if tassels then tassels.Transparency = 1 end
	horse:SetAttribute("ArmorSet", setName)
	return true
end

-- ================================================================ efek: kilau qi di tiap titik pasang + suara logam
local function sound(parent, spec)
	if not spec then return end
	local s = Instance.new("Sound")
	s.SoundId = "rbxassetid://" .. spec[1]
	s.Volume, s.PlaybackSpeed = spec[2] or 0.6, spec[3] or 1
	s.RollOffMaxDistance = 120
	s.Parent = parent
	s:Play()
	Debris:AddItem(s, 4)
end

function M.fx(horse, wearing)
	local rp = horse:FindFirstChild("RootPart")
	if not rp then return end
	local F = CFG.Fx
	local slots = {}
	for _, a in rp:GetDescendants() do
		if a:IsA("Attachment") and a.Name:match("ArmorAttachment") then table.insert(slots, a) end
	end
	local per = math.max(4, math.floor(F.Count / math.max(1, #slots)))
	for _, a in slots do
		local e = Instance.new("ParticleEmitter")
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Color = ColorSequence.new(F.Color, F.Color2)
		e.LightEmission, e.LightInfluence = 1, 0
		e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0)})
		e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1)})
		e.Lifetime = NumberRange.new(0.4, 0.9)
		e.Speed = NumberRange.new(2, 6)
		e.SpreadAngle = Vector2.new(180, 180)
		e.Drag = 3
		e.Rate = 0
		e.Parent = a
		e:Emit(per)
		Debris:AddItem(e, 1.6)
	end
	local glow = Instance.new("PointLight")
	glow.Color, glow.Brightness, glow.Range = F.Color, F.Light, 18
	glow.Parent = horse:FindFirstChild("Coat") or rp
	Debris:AddItem(glow, F.Time)
	sound(rp, wearing and CFG.SoundOn or CFG.SoundOff)
	sound(rp, CFG.Chime)
end

-- ================================================================ permintaan dari client (sudah divalidasi di sini)
-- pakai set ini (false = lepas) dan ingat pilihannya; kalau kudanya sedang ada, langsung dipasang di kuda itu
local function wear(plr, d, setName)
	local horse = M.horseOf(plr)
	if horse and horse:GetAttribute("ArmorSet") ~= (setName or nil) then
		if setName then M.apply(horse, setName) else M.remove(horse) end
		M.fx(horse, setName ~= false)
	end
	d.equipped = setName
	if setName then d.armor = setName end
	dirty[plr] = true
end

-- "toggle"                  : tombol armor, hanya saat kudanya ada
-- "choose", kuda, set|false : tombol Choose di menu, boleh kapan saja
function M.request(plr, action, horseId, setName)
	local d = data[plr]
	if not d then return end
	local now = os.clock()
	if last[plr] and now - last[plr] < CFG.Cooldown then return end
	last[plr] = now
	if action == "toggle" then
		local horse = M.horseOf(plr)
		if not horse then return end
		local want = not horse:GetAttribute("ArmorSet") and d.armor
		if want and not M.owns(plr, want) then return end
		wear(plr, d, want)
	elseif action == "choose" then
		if typeof(horseId) ~= "string" or not horseById[horseId] then return end
		if setName ~= false and not M.owns(plr, setName) then return end
		d.horse = horseId
		wear(plr, d, setName)
	end
	M.sync(plr)      -- SteedServer menukar kuda yang sedang dinaiki kalau SteedHorse berubah
end

return M
