-- Masang versi game kota Lanyun (pelataran + gerbang + pasar) di Studio dari mesh hasil ekspor.py.
-- Dipakai lewat execute_luau / Command Bar di mode Edit: require(game.ServerStorage.LanyunAlat.Pasang)
-- Urutan: kumpul(folder model yang baru masuk) -> tekstur(daftar id) -> pasang() -> cahaya("Lanyun")
local P = {}
local D = require(script.Parent.Data)
local Lighting = game:GetService("Lighting")
local alat = script.Parent

local function temukan(nama)
	return D.mesh[nama]
end

-- Cari arah + skala impor tiap file, dicek lawan ukuran di Blender. Balikin laporan teks.
function P.kumpul(sumber: Instance)
	local lama = alat:FindFirstChild("Mesh")
	local kotak = lama or Instance.new("Folder")
	kotak.Name = "Mesh"
	kotak.Parent = alat
	local isi = {}
	for _, p in sumber:GetDescendants() do
		if p:IsA("MeshPart") then
			local cocok
			for nama in D.mesh do
				if p.Name == nama or (p.Parent and p.Parent.Name == nama) or p.Name:sub(1, #nama + 1) == nama .. "." then
					cocok = nama
				end
			end
			table.insert(isi, { p = p, nama = cocok })
		end
	end
	local hilang = {}
	for _, x in isi do
		if not x.nama then
			table.insert(hilang, x.p:GetFullName())
		end
	end
	if #isi == 0 or #hilang > 0 then
		return ("%s: %d MeshPart, nama nggak dikenal: %s"):format(sumber.Name, #isi, table.concat(hilang, ", "))
	end
	-- skala: diagonal impor / diagonal desain
	local ks, terbaik = 0, nil
	for _, x in isi do
		local m = temukan(x.nama)
		ks += x.p.Size.Magnitude / Vector3.new(m[4], m[5], m[6]).Magnitude
	end
	local k = ks / #isi
	-- insert_asset muterin model ngikutin arah kamera editor, jadi arah part-nya dipakai sebagai titik mulai
	local dasar = isi[1].p.CFrame.Rotation
	for q = 0, 3 do
		local Y = dasar * CFrame.Angles(0, q * math.pi / 2, 0)
		local t = Vector3.zero
		for _, x in isi do
			local m = temukan(x.nama)
			t += x.p.Position - Y * (Vector3.new(m[1], m[2], m[3]) * k)
		end
		t /= #isi
		local err = 0
		for _, x in isi do
			local m = temukan(x.nama)
			err = math.max(err, (x.p.Position - Y * (Vector3.new(m[1], m[2], m[3]) * k) - t).Magnitude)
		end
		if not terbaik or err < terbaik.err then
			terbaik = { err = err, I = CFrame.new(t) * Y, q = q }
		end
	end
	local ukur = 0
	for _, x in isi do
		local m = temukan(x.nama)
		local L = terbaik.I:ToObjectSpace(x.p.CFrame)
		local r = L.Rotation
		-- ukuran kotak di arah desain
		local s = x.p.Size
		local w = Vector3.new(
			math.abs(r.XVector.X) * s.X + math.abs(r.YVector.X) * s.Y + math.abs(r.ZVector.X) * s.Z,
			math.abs(r.XVector.Y) * s.X + math.abs(r.YVector.Y) * s.Y + math.abs(r.ZVector.Y) * s.Z,
			math.abs(r.XVector.Z) * s.X + math.abs(r.YVector.Z) * s.Y + math.abs(r.ZVector.Z) * s.Z
		) / k
		ukur = math.max(ukur, (w - Vector3.new(m[4], m[5], m[6])).Magnitude)
		local c = x.p:Clone()
		for _, a in c:GetChildren() do
			a:Destroy()
		end
		c.Name = x.nama
		c.Size = s / k
		c.CFrame = CFrame.new(L.Position / k) * r
		c.Anchored = true
		c.CanCollide = false
		c.CanTouch = false
		c.CanQuery = false
		c.Material = Enum.Material.SmoothPlastic
		c.Color = Color3.new(1, 1, 1)
		pcall(function()
			c.CollisionFidelity = Enum.CollisionFidelity.Box
		end)
		local dulu = kotak:FindFirstChild(x.nama)
		if dulu then
			dulu:Destroy()
		end
		c.Parent = kotak
	end
	return ("%s: %d mesh, skala impor %.4f, putar %d derajat, meleset letak %.3f stud, meleset ukuran %.3f stud"):format(
		sumber.Name, #isi, k, terbaik.q * 90, terbaik.err, ukur)
end

-- T = { atlas = {warna = id, normal = id, kasar = id, logam = id, nyala = id}, ... }. Satu SurfaceAppearance per bahan, sisanya clone.
function P.tekstur(T)
	local f = alat:FindFirstChild("Bahan") or Instance.new("Folder")
	f.Name = "Bahan"
	f.Parent = alat
	f:ClearAllChildren()
	for nama, t in T do
		local sa = Instance.new("SurfaceAppearance") :: any
		sa.Name = nama
		local id = function(k)
			return "rbxassetid://" .. tostring(t[k])
		end
		sa.ColorMap = id("warna")
		if t.normal then sa.NormalMap = id("normal") end
		if t.kasar then sa.RoughnessMap = id("kasar") end
		if t.logam then sa.MetalnessMap = id("logam") end
		if t.nyala then
			sa.EmissiveMaskContent = Content.fromUri(id("nyala"))
			sa.EmissiveStrength = 1.8
			sa.EmissiveTint = Color3.fromRGB(255, 176, 92)
		end
		if nama:sub(1, 5) == "daun_" then
			sa.AlphaMode = Enum.AlphaMode.Transparency
		end
		sa.Parent = f
	end
end

-- Kotak tabrakan sederhana, arah lokal tiap grup: {x, y, z, sx, sy, sz}. Mesh-nya sendiri nggak nabrak apa-apa.
local function toko(W, dalam, tinggi)
	return {
		{ 0, 0.75, 0, 2 * W + 3, 1.5, 2 * dalam + 3 },
		{ 0, 1.5 + tinggi / 2, 0, 2 * W, tinggi, 2 * dalam },
		{ W - 1.5, 7, -dalam - 6.6, 0.6, 14, 0.6 },
		{ 1.5 - W, 7, -dalam - 6.6, 0.6, 14, 0.6 },
	}
end
local K = {
	Toko_A = toko(14, 11, 32), Toko_B = toko(12, 11, 44), Toko_C = toko(17, 11, 31), Toko_D = toko(13, 10, 32),
	Rumah_12 = { { 0, 6, 0, 24, 12, 18 } },
	Rumah_15 = { { 0, 6, 0, 30, 12, 18 } },
	Tembok_Kota = { { 0, 12, 0.5, 32, 28, 11.5 } },
	Gerbang = { { 25.3, 15, 0, 17.8, 36, 16.6 }, { -25.3, 15, 0, 17.8, 36, 16.6 }, { 0, 31.4, 0, 33, 3.6, 16.6 }, { 0, 48, 0, 52, 30, 13 } },
	Jembatan_Kanal = { { 0, 1.6, 4.3, 10.8, 5, 0.6 }, { 0, 1.6, -4.3, 10.8, 5, 0.6 } },
	Lapak_cl_gr = { { 0, 1.7, -0.6, 8.8, 3.4, 3.6 } },
	Lapak_cl_red = { { 0, 1.7, -0.6, 8.8, 3.4, 3.6 } },
	LampuBatu = { { 0, 0.5, 0, 2.6, 1, 2.6 }, { 0, 4.5, 0, 1.2, 9, 1.2 } },
	Peti = { { 0, 1.15, 0, 2.6, 2.3, 2.6 } },
	Guci = { { 0, 1.45, 0, 2.2, 2.9, 2.2 } },
	Keranjang = { { 0, 0.8, 0, 2.2, 1.6, 2.2 } },
	Pot_Ginkgo = { { 0, 0.75, 0, 5.6, 1.5, 5.6 }, { 0, 5, 0, 1.3, 9, 1.3 } },
	Lantai_Pasar = {
		{ 15.5, -0.7, -203.5, 23, 2, 259 }, { -15.5, -0.7, -203.5, 23, 2, 259 },
		{ 3.55, -0.75, -203.5, 1.1, 3, 259 }, { -3.55, -0.75, -203.5, 1.1, 3, 259 },
		{ 80.5, -0.9, -203.5, 107, 2, 259 }, { -80.5, -0.9, -203.5, 107, 2, 259 },
		{ 0, -3.2, -203.5, 6.4, 2, 259 },
	},
}
K.Tiang_Cincin = { { 0, 0.6, 0, 4.4, 3.8, 4.4 }, { 0, 7.5, 0, 2.1, 12, 2.1 } }
K.Pinus_A = { { 0, 5, 0, 2, 12, 2 } }
K.Pinus_B = { { 0, 5, 0, 2, 12, 2 } }
K.Kepala_Kanal = { { 0, 2, -3.62, 2.9, 4.6, 1.35 }, { 0, -3.2, -1.5, 6, 2, 3.4 } }
-- Pelataran, pusat (0, -396): lantai pulau + dua jembatan. Lantai bundarnya silinder, dibikin di pasang()
K.Pelataran_Lantai = {
	{ 0, -0.7, 41.4, 18.8, 2, 36.6 }, { 0, -0.7, -28, 18.8, 2, 16 }, -- jembatan utara nyambung ke gerbang, jembatan selatan
	{ 0, -0.7, 53, 22, 2, 12.8 }, { 7.45, -0.7, 61.1, 7.1, 2, 3.8 }, { -7.45, -0.7, 61.1, 7.1, 2, 3.8 },
	{ 3.1, -0.7, 60.1, 1.6, 2, 1.8 }, { -3.1, -0.7, 60.1, 1.6, 2, 1.8 },
}
K.Pelataran_Tepi = { { 0, -0.715, -36.5, 18.8, 1.17, 1.15 }, { 0, -0.93, -37.55, 18.8, 0.74, 1.15 } }
K.Pelataran_Pagar = {}
for _, sx in { -1, 1 } do
	for _, b in { { 29.05, 8.9, 3.3 }, { -29.05, 8.9, 3.3 }, { 39.5, 12.2, 0.75 }, { -34.7, 2.6, 0.75 } } do -- batu tepi jembatan + pagarnya
		table.insert(K.Pelataran_Tepi, { sx * 9.95, b[3] / 2 - 0.65, b[1], 1.1, b[3] + 1.3, b[2] })
	end
	for _, z in { 24.6, 33.5, -24.6, -33.5, 45.55, -35.9 } do
		table.insert(K.Pelataran_Pagar, { sx * 9.95, 1.1, z, 2, 4.4, 2 })
	end
end
-- {jari-jari, tebal, atas, bawah, sudut mulai, sudut selesai, jumlah ruas}, dua sisi (kiri + kanan)
local LENGKUNG = {
	Pelataran_Tepi = { { 26.55, 1.1, 0.75, -1.3, -67.5, 67.5, 16 }, { 34.95, 1.2, 0.75, -1.3, -73.5, 73.5, 20 } },
	Pelataran_Pagar = { { 26.55, 0.7, 3.3, 0.7, -68, 68, 8 } },
}

for i = 0, 5 do
	table.insert(K.Jembatan_Kanal, { -5.4 + 10.8 * (i + 0.5) / 6, math.sin(math.pi * (i + 0.5) / 6) + 0.3, 0, 2, 1, 9 })
end

local function kotak(cf: CFrame, s: Vector3, induk: Instance)
	local p = Instance.new("Part")
	p.Name = "Tabrakan"
	p.Anchored = true
	p.Transparency = 1
	p.CastShadow = false
	p.CanTouch = false
	p.Size = s
	p.CFrame = cf
	p.Parent = induk
end

local function lampu(cf: CFrame, jauh: number, kuat: number, induk: Instance)
	local a = Instance.new("Part")
	a.Name = "TitikLampu"
	a.Anchored = true
	a.CanCollide = false
	a.CanQuery = false
	a.CanTouch = false
	a.Transparency = 1
	a.CastShadow = false
	a.Size = Vector3.one * 0.2
	a.CFrame = cf
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 170, 88)
	l.Range = jauh
	l.Brightness = kuat
	l:SetAttribute("Dasar", kuat)
	l.Shadows = false
	l.Parent = a
	a.Parent = induk
end
local L = { -- lokal grup: {x, y, z, jangkauan, terang}
	Toko_A = { { 0, 9, -18, 30, 1.6 } }, Toko_B = { { 0, 9, -18, 30, 1.6 } }, Toko_C = { { 0, 9, -18, 32, 1.6 } }, Toko_D = { { 0, 9, -17, 30, 1.6 } },
	LampuBatu = { { 0, 7.1, 0, 18, 1.2 } },
	Untaian_Lintang = { { 13, -5, 0, 26, 1 }, { -13, -5, 0, 26, 1 } },
	Untaian_Samping = { { 0, -5, 14.5, 24, 0.9 } },
	Gerbang = { { 0, 10, -14, 34, 0.6 }, { 0, 10, 14, 34, 0.6 } }, -- 1,6 bikin giok dan batu di terowongan jadi kuning rata pas malam
}
local TANPA_BAYANGAN = { Peti = true, Keranjang = true, Guci = true, Untaian_Samping = true, Untaian_Lintang = true, Air_Kanal = true, Lantai_Pasar = true, Air_Pelataran = true, Pelataran_Lantai = true, Semak = true }

-- Grup yang memang punya kaca/lampion. Sisanya dicabut tekstur nyalanya, soalnya dari jauh petak tetangga di atlas bocor jadi titik-titik nyala.
local NYALA = { Toko_A = true, Toko_B = true, Toko_C = true, Toko_D = true, Gerbang = true, Paviliun = true, Rumah_12 = true, Rumah_15 = true, LampuBatu = true, Untaian_Lintang = true, Untaian_Samping = true }

-- Air di sumber kanal biar gerak: garis jatuh, percikan, kabut, riak, plus tetes yang malah NAIK (petunjuk kecil soal air terbalik di Cincin Langit).
-- Semua pakai gambar bawaan Roblox (nggak ada upload), sekitar 60 partikel hidup sekaligus.
function P.air(cf: CFrame, induk: Instance)
	local lama = induk:FindFirstChild("AirGerak")
	if lama then
		lama:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = "AirGerak"
	local function sumber(nama: string, pos: Vector3, ukuran: Vector3)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = nama, true, false, false, false, false, 1
		p.Size, p.CFrame, p.Parent = ukuran, cf * CFrame.new(pos), f
		return p
	end
	local NS, NR, N = NumberSequence.new, NumberRange.new, NumberSequenceKeypoint.new
	local function emiter(nama: string, p: Instance, props)
		local e = Instance.new("ParticleEmitter") :: any
		e.Name = nama
		e.Texture = "rbxasset://textures/particles/smoke_main.dds"
		e.LightInfluence = 0.55 -- kalau 1, malam-malam airnya ikut kuning kena lampu gerbang
		for k, v in props do
			e[k] = v
		end
		e.Parent = p
	end
	local KILAU = "rbxasset://textures/particles/sparkles_main.dds"
	local putih = ColorSequence.new(Color3.fromRGB(226, 250, 246))
	-- bibir lubang cincin di z -3,35, jatuh 2,3 stud sampai muka air di z -2,42
	emiter("Garis", sumber("Bibir", Vector3.new(0, 1.98, -3.3), Vector3.new(1.05, 0.05, 0.05)), {
		EmissionDirection = Enum.NormalId.Back, Speed = NR(1.8, 2.2), SpreadAngle = Vector2.new(4, 2), Acceleration = Vector3.new(0, -25, 0), Lifetime = NR(0.33, 0.38), Rate = 55, LightEmission = 0.1, Brightness = 1.1, ZOffset = 0.12,
		Orientation = Enum.ParticleOrientation.VelocityParallel, Size = NS(0.5, 0.65), Squash = NS(-1.4, -2.2), Transparency = NS({ N(0, 0.6), N(0.25, 0), N(1, 0.2) }), Color = putih, -- VelocityParallel: minus = memanjang searah jatuh
	})
	local kaki = sumber("Kaki", Vector3.new(0, -0.3, -2.4), Vector3.new(1.1, 0.05, 0.2))
	emiter("Percik", kaki, { Texture = KILAU, Speed = NR(3, 5.5), SpreadAngle = Vector2.new(38, 38), Acceleration = Vector3.new(0, -25, 0), Lifetime = NR(0.22, 0.36), Rate = 32, Size = NS(0.2, 0.08), Transparency = NS(0, 0.3), LightEmission = 0.4, ZOffset = 0.3, Color = putih })
	emiter("Kabut", kaki, { Speed = NR(0.2, 0.5), SpreadAngle = Vector2.new(50, 50), Lifetime = NR(1, 1.6), Rate = 7, Rotation = NR(0, 360), Size = NS(0.7, 1.7), Transparency = NS({ N(0, 1), N(0.25, 0.45), N(1, 1) }), Brightness = 1.1, ZOffset = 0.2, Color = putih })
	emiter("Riak", kaki, {
		Texture = "rbxasset://textures/particles/explosion01_shockwave_main.dds", Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		Speed = NR(0.05, 0.05), SpreadAngle = Vector2.zero, Lifetime = NR(1.5, 1.9), Rate = 2, Size = NS(0.9, 4.8), Transparency = NS({ N(0, 0), N(0.5, 0.35), N(1, 1) }), LightEmission = 1, Brightness = 1.6, Color = putih,
	})
	emiter("Naik", sumber("MukaAir", Vector3.new(0, -0.3, 1.2), Vector3.new(4.6, 0.05, 6.5)), {
		Texture = KILAU, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NR(0.5, 0.9), SpreadAngle = Vector2.new(3, 3), Acceleration = Vector3.new(0, 1.1, 0), Lifetime = NR(3, 4.4), Rate = 5,
		Size = NS({ N(0, 0.08), N(0.3, 0.16), N(1, 0.06) }), Squash = NS(-0.3, -1), LightEmission = 0.5,
		Transparency = NS({ N(0, 1), N(0.12, 0.1), N(0.7, 0.35), N(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(176, 255, 236)),
	})
	f.Parent = induk
end

function P.pasang(geser: Vector3?)
	local g0 = geser or Vector3.zero
	local bahan, mesh = alat:FindFirstChild("Bahan"), alat.Mesh
	local lama = workspace:FindFirstChild("KotaLanyun")
	if lama then
		lama:Destroy()
	end
	local kota = Instance.new("Folder")
	kota.Name = "KotaLanyun"
	local per = {}
	for _, m in mesh:GetChildren() do
		if not D.mesh[m.Name] then -- sisa revisi lama yang udah nggak dipakai
			m:Destroy()
			continue
		end
		local g = m.Name:match("^(.-)__")
		per[g] = per[g] or {}
		table.insert(per[g], m)
	end
	local jml, seg = 0, 0
	for _, t in D.tempat do
		local g, s = t[1], t[6]
		local cf = CFrame.new(Vector3.new(t[2], t[3], t[4]) + g0) * CFrame.Angles(0, math.rad(t[5]), 0)
		local model = Instance.new("Model")
		model.Name = g
		for _, m in per[g] or {} do
			local c = m:Clone()
			c.Size = m.Size * s
			c.CFrame = cf * (CFrame.new(m.Position * s) * m.CFrame.Rotation)
			c.CastShadow = not TANPA_BAYANGAN[g]
			local set = m.Name:match("__(.+)$")
			if set == "air" then
				c.Color = Color3.fromRGB(28, 140, 128) -- Glass mantulin langit sampai toskanya ilang
				c.Material = Enum.Material.SmoothPlastic
				c.Reflectance = 0.08
				c.Transparency = 0.12
			elseif set == "tirai" then -- air jatuh dari cincin sumber
				c.Color = Color3.fromRGB(176, 226, 220)
				c.Material = Enum.Material.SmoothPlastic
				c.Reflectance = 0.05
				c.Transparency = 0.74 -- yang kebaca airnya partikel dari P.air
			elseif bahan and bahan:FindFirstChild(set) then
				local sa = bahan[set]:Clone()
				if set == "atlas" and not NYALA[g] then
					sa.EmissiveMaskContent = Content.none
				elseif g == "LampuBatu" then -- kacanya lebar dan dekat pemain: setelan toko (1,8) jadi kuning neon di sini
					sa.EmissiveStrength = 1
					sa.EmissiveTint = Color3.fromRGB(255, 163, 80)
				end
				if set == "daun_hijau" then -- bayangan birunya Roblox bikin pinus jadi toska
					sa.Color = Color3.fromRGB(255, 240, 200)
				end
				sa.Parent = c
			end
			if set:sub(1, 5) == "daun_" then
				c.DoubleSided = true
			end
			c.Parent = model
			jml += 1
			seg += D.mesh[m.Name][7]
		end
		for _, b in K[g] or {} do
			kotak(cf * CFrame.new(b[1] * s, b[2] * s, b[3] * s), Vector3.new(b[4], b[5], b[6]) * s, model)
		end
		for _, b in LENGKUNG[g] or {} do
			local r, tebal, atas, bawah, a0, a1, n = table.unpack(b)
			local st = math.rad(a1 - a0) / n
			for sisi = 0, 1 do
				for i = 0, n - 1 do
					local a = math.rad(a0) + st * (i + 0.5) + sisi * math.pi
					kotak(cf * CFrame.Angles(0, a, 0) * CFrame.new(r * math.cos(st / 2), (atas + bawah) / 2, 0), Vector3.new(tebal, atas - bawah, 2 * r * math.sin(st / 2) + 0.15), model)
				end
			end
		end
		if g == "Pelataran_Lantai" then
			local p = Instance.new("Part") -- pulau bundar
			p.Name, p.Shape, p.Anchored, p.CanTouch, p.CastShadow, p.Transparency = "Tabrakan", Enum.PartType.Cylinder, true, false, false, 1
			p.Size = Vector3.new(2, 52.6, 52.6)
			p.CFrame = cf * CFrame.new(0, -0.7, 0) * CFrame.Angles(0, 0, math.pi / 2)
			p.Parent = model
			for _, sx in { -1, 1 } do -- alas tipis di bawah sambungan ke lantai pasar: celah setipis rambut antar mesh kelihatan jadi titik gelap
				local q = Instance.new("Part")
				q.Name, q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = "AlasSambungan", true, false, false, false, false
				q.Material, q.Color = Enum.Material.SmoothPlastic, Color3.fromRGB(150, 141, 126)
				q.Size, q.CFrame = Vector3.new(6.7, 0.1, 0.8), cf * CFrame.new(sx * 7.55, 0.22, 63)
				q.Parent = model
			end
		elseif g == "Kepala_Kanal" then
			P.air(cf, model)
			for i = 0, 7 do
				local a = math.pi * (i + 0.5) / 8
				kotak(cf * CFrame.Angles(0, a, 0) * CFrame.new(3.5, -0.75, 0), Vector3.new(1.1, 3, 1.5), model)
			end
		end
		if g == "Cincin_1" then -- terowongan bundar: potongan kotak keliling, bawah lantai dilewat
			for i = 0, 23 do
				local a = (i + 0.5) * math.pi / 12
				if math.sin(a) > -0.9 then
					kotak(cf * CFrame.Angles(0, 0, a) * CFrame.new(18, 0, 0), Vector3.new(3.2, 5.2, 18.9), model)
				end
			end
		elseif g == "JembatanLengkung" then
			local z = function(i) return 6 * (1 - (2 * i / 12 - 1) ^ 2) end
			for i = 0, 11 do
				local a, b = Vector3.new(-31 + 62 * i / 12, z(i), 0), Vector3.new(-31 + 62 * (i + 1) / 12, z(i + 1), 0)
				kotak(cf * CFrame.lookAt((a + b) / 2, b) * CFrame.new(0, -0.5, 0), Vector3.new(9, 1, (b - a).Magnitude + 0.1), model)
				for _, q in { -4.5, 4.5 } do
					kotak(cf * CFrame.lookAt((a + b) / 2, b) * CFrame.new(q, 1.7, 0), Vector3.new(0.6, 3.6, (b - a).Magnitude + 0.1), model)
				end
			end
		end
		for _, b in L[g] or {} do
			lampu(cf * CFrame.new(b[1], b[2], b[3]), b[4], b[5], model)
		end
		model.WorldPivot = cf
		model.Parent = kota
	end
	kota.Parent = workspace
	return ("%d mesh kepasang, %d segitiga"):format(jml, seg)
end

-- Tanah sementara, cuma buat place tes (di map asli pakai terrain yang udah ada).
function P.tanah()
	local lama = workspace:FindFirstChild("TanahTes")
	if lama then
		lama:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = "TanahTes"
	local function part(nama, s, cf, warna, bahan)
		local p = Instance.new("Part")
		p.Name = nama
		p.Anchored = true
		p.TopSurface = Enum.SurfaceType.Smooth
		p.Size = s
		p.CFrame = cf
		p.Color = warna
		p.Material = bahan
		p.Parent = f
	end
	local hijau = Color3.fromRGB(92, 108, 70)
	for _, s in { -1, 1 } do
		part("Tanah", Vector3.new(500, 6, 900), CFrame.new(s * 253.2, -4, -300), hijau, Enum.Material.Grass)
	end
	part("Tanah", Vector3.new(6.4, 6, 417), CFrame.new(0, -4, -541.5), hijau, Enum.Material.Grass)
	part("Tanah", Vector3.new(6.4, 6, 224), CFrame.new(0, -4, 38), hijau, Enum.Material.Grass)
	-- pelatarannya sekarang mesh sendiri (Pelataran_*). Di map asli tanah di bawah kolam cincin harus digali sampai -1, muka airnya -0,35
	f.Parent = workspace
	local sp = workspace:FindFirstChildOfClass("SpawnLocation") or Instance.new("SpawnLocation")
	sp.Anchored = true
	sp.Size = Vector3.new(8, 0.2, 8)
	sp.CFrame = CFrame.new(0, 0.45, -396) * CFrame.Angles(0, math.pi, 0)
	sp.Transparency = 1
	sp.CanCollide = false
	sp.Duration = 0
	for _, d in sp:GetChildren() do
		d:Destroy()
	end
	sp.Parent = workspace
end

local C = Color3.fromRGB
local function efek(kelas, nama, props)
	local e = Lighting:FindFirstChild(nama) or Instance.new(kelas)
	e.Name = nama
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = Lighting
end
-- "Lanyun" = nilai zona Lanyun di ZonaLookV3 (yang dipakai map sekarang); "desain" = matahari hangat kayak render Blender; "malam".
function P.cahaya(mode: string)
	local L_ = Lighting :: any
	pcall(function() L_.LightingStyle = Enum.LightingStyle.Soft end)
	pcall(function() L_.PrioritizeLightingQuality = true end)
	L_.GeographicLatitude = 30
	L_.GlobalShadows = true
	L_.FogEnd = 100000
	local langit = Lighting:FindFirstChildOfClass("Sky")
	if langit then
		langit:Destroy()
	end
	langit = Instance.new("Sky") -- mode "desain" pakai langit siang bawaan, langit Lanyun kegelapan buat siang. Di map asli Lf dan Rt ketuker (ada garis tegak di langit), di sini udah dibetulin
	for k, v in if mode == "desain" then {} else { SkyboxBk = 78807449502015, SkyboxDn = 116586807824430, SkyboxFt = 89457898331294, SkyboxLf = 138410337810487, SkyboxRt = 78112055660329, SkyboxUp = 125913426212508 } do
		(langit :: any)[k] = "rbxassetid://" .. v
	end
	langit.SunAngularSize = 8
	langit.StarCount = 800
	langit.Parent = Lighting
	local dasar = { ColorShift_Bottom = C(0, 0, 0) }
	if mode == "Lanyun" then
		dasar = { ClockTime = 17.35, Brightness = 2.4, Ambient = C(110, 118, 145), OutdoorAmbient = C(150, 165, 200), ExposureCompensation = 0.35, ShadowSoftness = 0.5, EnvironmentDiffuseScale = 0.6, EnvironmentSpecularScale = 0.6, ColorShift_Top = C(150, 175, 230), ColorShift_Bottom = C(0, 0, 0) }
		efek("Atmosphere", "Atmosphere", { Density = 0.34, Offset = 0.22, Haze = 1.6, Glare = 0, Color = C(176, 204, 230), Decay = C(120, 150, 192) })
		efek("ColorCorrectionEffect", "SectColor", { TintColor = C(244, 246, 255), Saturation = -0.12, Contrast = 0.08, Brightness = 0 })
		efek("BloomEffect", "Bloom", { Intensity = 0.45, Threshold = 1.5, Size = 26 })
		efek("SunRaysEffect", "SunRays", { Intensity = 0.05, Spread = 0.1 })
	elseif mode == "desain" then
		dasar = { Brightness = 2.4, Ambient = C(98, 96, 96), OutdoorAmbient = C(132, 130, 130), ExposureCompensation = -0.05, ShadowSoftness = 0.2, EnvironmentDiffuseScale = 0.4, EnvironmentSpecularScale = 0.6, ColorShift_Top = C(255, 232, 200), ColorShift_Bottom = C(0, 0, 0) }
		efek("Atmosphere", "Atmosphere", { Density = 0.28, Offset = 0.2, Haze = 1.2, Glare = 0.1, Color = C(224, 214, 198), Decay = C(150, 160, 176) })
		efek("ColorCorrectionEffect", "SectColor", { TintColor = C(255, 250, 243), Saturation = 0.05, Contrast = 0.08, Brightness = 0 })
		efek("BloomEffect", "Bloom", { Intensity = 0.6, Threshold = 1.4, Size = 22 })
		efek("SunRaysEffect", "SunRays", { Intensity = 0.04, Spread = 0.3 })
		local mau, bagus = Vector3.new(0.5, 0.69, -0.52).Unit, { -2, 12, 0 }
		for lat = -80, 80, 5 do
			L_.GeographicLatitude = lat
			for jam = 6, 18, 0.25 do
				L_.ClockTime = jam
				local d = Lighting:GetSunDirection():Dot(mau)
				if d > bagus[1] then
					bagus = { d, jam, lat }
				end
			end
		end
		L_.ClockTime, L_.GeographicLatitude = bagus[2], bagus[3]
	else
		dasar = { ClockTime = 21.5, Brightness = 1.2, Ambient = C(52, 60, 88), OutdoorAmbient = C(64, 76, 112), ExposureCompensation = 0.3, ShadowSoftness = 0.5, EnvironmentDiffuseScale = 0.4, EnvironmentSpecularScale = 0.5, ColorShift_Top = C(120, 150, 220), ColorShift_Bottom = C(0, 0, 0) }
		efek("Atmosphere", "Atmosphere", { Density = 0.3, Offset = 0.1, Haze = 1.2, Glare = 0, Color = C(70, 88, 130), Decay = C(40, 50, 84) })
		efek("ColorCorrectionEffect", "SectColor", { TintColor = C(244, 246, 255), Saturation = 0, Contrast = 0.1, Brightness = 0 })
		efek("BloomEffect", "Bloom", { Intensity = 0.6, Threshold = 1.3, Size = 28 })
		efek("SunRaysEffect", "SunRays", { Intensity = 0, Spread = 0.1 })
	end
	for k, v in dasar do
		L_[k] = v
	end
	-- lampu gerbang dipisah: siang hampir mati biar gioknya tetap hijau, malam jadi pusat perhatian
	local kuat = if mode == "desain" then { 0.12, 0.02 } elseif mode == "Lanyun" then { 0.15, 0.25 } else { 0.25, 0.7 }
	for _, d in workspace:GetDescendants() do
		if d:IsA("PointLight") and d.Parent.Name == "TitikLampu" then
			d.Brightness = (d:GetAttribute("Dasar") or 1.5) * kuat[if d.Parent.Parent.Name == "Gerbang" then 2 else 1]
		end
	end
	return mode
end

return P
