-- Masang versi game kota Lanyun (pelataran + gerbang + pasar + tangga besar + plaza) di Studio dari mesh hasil ekspor.py.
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
		if nama:sub(1, 5) == "daun_" or nama == "jeram" then
			sa.AlphaMode = Enum.AlphaMode.Transparency
		end
		sa.Parent = f
	end
end

-- Kotak tabrakan sederhana, arah lokal tiap grup: {x, y, z, sx, sy, sz}. Mesh-nya sendiri nggak nabrak apa-apa.
local function toko(W, dalam, tinggi)
	return {
		{ 0, 0.75, 0, 2 * W + 3, 1.5, 2 * dalam + 3 },
		{ 0, 1.5 + tinggi / 2, 0, 2 * W + 1.8, tinggi, 2 * dalam + 1.8 }, -- + 0,9 tiap sisi: pilarnya nonjol dari dinding
		{ W - 1.5, 7, -dalam - 6.6, 0.6, 14, 0.6 },
		{ 1.5 - W, 7, -dalam - 6.6, 0.6, 14, 0.6 },
	}
end
local K = {
	Toko_A = toko(14, 11, 32), Toko_B = toko(12, 11, 44), Toko_C = toko(17, 11, 31), Toko_D = toko(13, 10, 32),
	Rumah_12 = { { 0, 6, 0, 25.8, 12, 19.8 } },
	Rumah_15 = { { 0, 6, 0, 31.8, 12, 19.8 } },
	Tembok_Kota = { { 0, 12, 0.5, 32, 28, 11.5 } },
	Gerbang = { { 25.3, 15, 0, 17.8, 36, 16.6 }, { -25.3, 15, 0, 17.8, 36, 16.6 }, { 0, 31.4, 0, 33, 3.6, 16.6 }, { 0, 48, 0, 52, 30, 13 } },
	Jembatan_Kanal = { { 0, 1.6, 4.3, 10.8, 5, 0.6 }, { 0, 1.6, -4.3, 10.8, 5, 0.6 } },
	Lapak_cl_gr = { { 0, 1.7, -0.6, 8.8, 3.4, 3.6 } },
	Lapak_cl_red = { { 0, 1.7, -0.6, 8.8, 3.4, 3.6 } },
	LampuBatu = { { 0, 0.5, 0, 2.6, 1, 2.6 }, { 0, 4.5, 0, 1.2, 9, 1.2 } },
	Peti = { { 0, 1.15, 0, 2.6, 2.3, 2.6 } },
	Guci = { { 0, 1.45, 0, 2.2, 2.9, 2.2 } },
	Keranjang = { { 0, 0.8, 0, 2.2, 1.6, 2.2 } },
	Pot_Ginkgo = { { 0, 5, 0, 1.3, 9, 1.3 } },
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
-- Tangga besar. z 0 = kaki tangga, naik ke +z, sama kayak y di tangga.py. Lantai miringnya dibikin di tabrakanTangga()
K.Tangga_Lantai = {
	{ 0, 25, 48.73, 90.2, 2, 3.55 }, -- bibir plaza
	{ 26.97, -0.7, -1.5, 38.05, 2, 3 }, { -26.97, -0.7, -1.5, 38.05, 2, 3 }, -- ambang bawah
	{ 26, 12, 22.95, 36.2, 2, 7.01 }, { -26, 12, 22.95, 36.2, 2, 7.01 }, -- bordes
	{ 6.02, -0.75, -3.5, 3.85, 3, 1.1 }, { -6.02, -0.75, -3.5, 3.85, 3, 1.1 }, { 7.4, -0.75, -2.2, 1.1, 3, 3.6 }, { -7.4, -0.75, -2.2, 1.1, 3, 3.6 }, -- tepi parit
}
K.Tangga_Pagar = { { 0, 2, -2.5, 0.9, 4.6, 3.4 } } -- batu genderang; pagar miringnya di tabrakanTangga()
K.Tangga_Sisi = { { 45.35, 5.4, 23.2, 0.8, 13.3, 10.2 }, { -45.35, 5.4, 23.2, 0.8, 13.3, 10.2 } }
K.Cincin_Bordes = { { 0, 13.6, 0, 7.4, 1.1, 3.6 } }
K.Tembok_Teras_A = { { 0, 12.35, 1.6, 16.1, 27.3, 3.8 }, { 0, 27.5, 0.4, 16.1, 3.2, 0.9 }, { 0, 0, -0.5, 16.1, 2.8, 1 } }
K.Tembok_Teras_B = K.Tembok_Teras_A
K.Rumah_Air = { { 0, 12.35, 1.6, 16.1, 27.3, 3.8 }, { 0, 27.5, 0.4, 16.1, 3.2, 0.9 }, { 0, 10.8, -1.65, 14.3, 24.2, 3.3 } }

-- Plaza. Grup lantai, parit, altar, cincin, arena, formasi, balai: y lokal 0 = 25,7 di dunia, muka lantai di 0,3. z = y di plaza.py
K.Plaza_Lantai = {
	{ 0, -0.7, 38.5, 8.6, 2, 118 }, -- jalan tengah
	{ 0, -0.7, 112.75, 313.7, 2, 30.5 }, -- sesudah paritnya habis
	{ 0, -2.3, 38.5, 66, 2, 118 }, -- dasar parit
}
for _, sx in { -1, 1 } do
	table.insert(K.Plaza_Lantai, { sx * 81.875, -0.7, 1.95, 149.95, 2, 44.9 })
	table.insert(K.Plaza_Lantai, { sx * 81.875, -0.7, 92.55, 149.95, 2, 9.9 })
	table.insert(K.Plaza_Lantai, { sx * 94.225, -0.7, 56, 125.25, 2, 63.2 })
	for i = 0, 14 do -- sudut di luar parit melingkar: irisan tipis yang ujungnya selalu ngumpet di bawah bibir parit (jari-jari 31,6 sampai 32,7)
		local d0, d1 = math.sqrt(31.6 ^ 2 * i / 15), math.sqrt(31.6 ^ 2 * (i + 1) / 15)
		local x = math.max(6.9, math.sqrt(31.6 ^ 2 - d0 ^ 2))
		if x < 31.55 then
			for _, sz in { -1, 1 } do
				table.insert(K.Plaza_Lantai, { sx * (x + 31.7) / 2, -0.7, 56 + sz * (d0 + d1) / 2, 31.7 - x, 2, d1 - d0 })
			end
		end
	end
end
K.Plaza_Kanal = {}
for _, sx in { -1, 1 } do
	for _, b in {
		{ 3.75, -0.275, 4.05, 1.1, 2.05, 49.1 }, { 3.75, -0.275, 90.45, 1.1, 2.05, 14.1 }, { 7.45, -0.275, 1.95, 1.1, 2.05, 44.9 }, { 7.45, -0.275, 92.55, 1.1, 2.05, 9.9 }, -- bibir lurus
		{ 5.6, 0.36, 13.5, 5.5, 1, 6.3 }, { 5.6, 0.36, 92.45, 5.5, 1, 4.2 }, { 30.1, 0.36, 56, 5.9, 1, 10.5 }, -- jembatan batu
		{ 5.6, 0.43, -19.95, 5.2, 1.14, 1.1 }, { 5.6, 0.43, 96.95, 5.2, 1.14, 1.1 }, -- ambang
	} do
		table.insert(K.Plaza_Kanal, { sx * b[1], b[2], b[3], b[4], b[5], b[6] })
	end
end
K.Plaza_Cincin = {}
for _, sx in { -19.6, 19.6 } do
	for _, b in { { 1.2, 13.4, 2.8, 9.4 }, { 3.15, 9.6, 1.15, 6.4 }, { 4.85, 8, 2.3, 6.2 } } do
		table.insert(K.Plaza_Cincin, { sx, b[1], 0, b[2], b[3], b[4] })
	end
end
K.Balai_Samping = {
	{ 0, 2.05, 0, 67.1, 4.5, 34.1 }, { 21.7, 5.9, -15.7, 21.9, 3.4, 0.8 }, { -21.7, 5.9, -15.7, 21.9, 3.4, 0.8 }, -- alas + pagar teras
	{ 0, 10.3, 0, 56.2, 12, 24.4 }, { 0, 26, 0, 44, 19.4, 17 },
}
K.Plaza_Tiang_Formasi = { { 0, 0.2, 0, 2.1, 0.7, 2.1 }, { 0, 3.5, 0, 1.25, 6.4, 1.25 } }
K.Plaza_Prasasti = { { 0, 0.4, 0, 5.2, 1, 2.8 }, { 0, 3.8, 0, 4, 5.8, 1.6 } }
K.Plaza_Tungku = { { 0, 0.25, 0, 5.4, 0.7, 5.4 }, { 0, 4, 0, 4.2, 6.8, 4.2 } }
K.Plaza_Lampu = { { 0, 0.3, 0, 2.6, 0.6, 2.6 }, { 0, 0.85, 0, 1.9, 0.5, 1.9 }, { 0, 3.6, 0, 1.1, 5.4, 1.1 } }
K.Plaza_Genderang = { { 0, 3.6, 0, 5.6, 7.2, 4.6 } }
K.Plaza_Rak = { { 0, 2.6, 0, 5.9, 5.2, 1.6 } }
K.Plaza_Umbul = { { 0, 0.4, 0, 1.3, 0.8, 1.3 }, { 0, 7.5, 0, 0.5, 14, 0.5 } }
K.Plaza_Bangku = { { 0, 0.735, 0, 6, 1.67, 1.7 } }
K.Plaza_Taman = { 
	{ 0, 0.35, 0, 26, 0.8, 14 }, { 13, 0.55, 0, 1, 1.1, 15 }, { -13, 0.55, 0, 1, 1.1, 15 }, { 0, 0.55, 7, 27, 1.1, 1 }, { 0, 0.55, -7, 27, 1.1, 1 }, -- tanah + bibir batunya
	{ 4.5, 0.9, 1, 6, 1, 4.6 }, { -5.2, 2.2, 1.6, 2.8, 3.6, 2.8 }, { -7.4, 1.6, 0.2, 2, 2, 2 }, { -3.6, 1.4, 2.9, 1.8, 1.4, 1.8 },
 }
-- Pagar minimal 3,2 stud di atas lantai: di bawah 2,5-an karakter otomatis ngelangkahin, walau mesh-nya lebih pendek
K.Plaza_Tembok = { { 0, 12.7, 0.5, 16.4, 27.4, 1.1 }, { 0, 27.6, 0.4, 16.4, 3.4, 0.9 }, { 0, 0, -0.5, 16.4, 2.8, 1.1 } }
K.Plaza_Tembok_Ujung = { { 0, 12.7, 0.5, 6.4, 27.4, 1.1 }, { 0, 27.6, 0.4, 7.8, 3.4, 0.9 }, { 0, 0, -0.5, 6.4, 2.8, 1.1 } }
K.Plaza_Pilar = { { 0, 14, 0, 4.7, 31, 4.7 }, { 0, 0.2, 0, 6, 3, 6 } }
local SILINDER = { -- lantai bundar: {jari-jari, atas, bawah, z pusat}
	Plaza_Lantai = { { 28.6, 0.3, -1.7, 56 } },
	Pot_Ginkgo = { { 2.7, 1.17, 0, 0 } },
	Plaza_Altar = { { 23.9, 1.1, -0.7, 0 }, { 22.5, 1.9, 0, 0 }, { 21.1, 2.7, 0, 0 } },
	Plaza_Dupa = { { 8.1, 2.3, -0.3, 0 }, { 5.5, 11.5, 2, 0 } },
	Plaza_Arena = { { 26, 3.3, -0.7, 0 } },
	Plaza_Formasi = { { 26, 1.1, -0.7, 0 }, { 24.6, 1.9, 0, 0 } },
}

-- {jari-jari, tebal, atas, bawah, sudut mulai, sudut selesai, jumlah ruas, sekali = true}, dua sisi (kiri + kanan) kecuali sekali
local LENGKUNG = {
	Kolam_Teratai = { { 20.9, 1.2, 0.75, -1.3, -78, 258, 26, true } }, -- kebuka di sisi tembok
	Pelataran_Tepi = { { 26.55, 1.1, 0.75, -1.3, -67.5, 67.5, 16 }, { 34.95, 1.2, 0.75, -1.3, -73.5, 73.5, 20 } },
	Pelataran_Pagar = { { 26.55, 0.7, 3.3, 0.7, -68, 68, 8 } },
	Plaza_Kanal = { { 28.05, 1.1, 0.75, -1.3, -81.3, 81.3, 24, false, 56 }, { 32.15, 1.1, 0.75, -1.3, -77.4, 77.4, 26, false, 56 } }, -- angka terakhir: z pusat
	Pot_Ginkgo = { { 2.92, 0.6, 1.5, 0, -90, 90, 6 } },
	Plaza_Arena = { { 24.75, 0.7, 6.6, 3, 9, 171, 9 } }, -- pagar, kebuka di timur dan barat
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

local function silinder(cf: CFrame, r: number, tinggi: number, induk: Instance)
	local p = Instance.new("Part")
	p.Name, p.Shape, p.Anchored, p.CanTouch, p.CastShadow, p.Transparency = "Tabrakan", Enum.PartType.Cylinder, true, false, false, 1
	p.Size = Vector3.new(tinggi, 2 * r, 2 * r)
	p.CFrame = cf * CFrame.Angles(0, 0, math.pi / 2)
	p.Parent = induk
end

-- Papan miring: muka atasnya lewat titik a = {z, y} sampai b, digeser tegak `atas`.
local function miring(cf: CFrame, x: number, lebar: number, a, b, atas: number, tebal: number, induk: Instance)
	local A, B = Vector3.new(x, a[2] + atas, a[1]), Vector3.new(x, b[2] + atas, b[1])
	kotak(cf * CFrame.lookAt((A + B) / 2, B) * CFrame.new(0, -tebal / 2, 0), Vector3.new(lebar, tebal, (B - A).Magnitude), induk)
end
local GARIS = { { 0, 0.8125 }, { 19.219, 13 }, { 26.219, 13 }, { 46.719, 26 }, { 47.95, 26 } } -- garis hidung, sama kayak garis() di tangga.py
local function garis(z: number): number
	return if z < 19.219 then 0.8125 + z * 13 / 20.5 elseif z < 26.219 then 13 elseif z < 46.719 then 13 + (z - 26.219) * 13 / 20.5 else 26
end
-- sumbu badan naga {x, y, z, jari-jari}, dari JALUR + TEBAL di tangga.py
local NAGA = {
	{ 2.60, 1.49, 1.30, 0.10 }, { 1.60, 3.00, 2.90, 0.26 }, { -0.80, 4.41, 4.70, 0.46 }, { -2.15, 6.18, 7.20, 0.64 }, { -1.00, 8.13, 10.00, 0.80 }, { 1.50, 9.67, 12.20, 0.93 },
	{ 2.00, 12.07, 15.00, 1.02 }, { 0.85, 16.00, 18.60, 1.08 }, { 0.00, 18.15, 22.75, 1.10 }, { -0.75, 19.00, 26.60, 1.10 }, { -2.10, 18.50, 30.20, 1.10 }, { -1.70, 18.80, 33.60, 1.08 },
	{ 0.90, 20.22, 35.90, 1.06 }, { 2.20, 21.89, 38.50, 1.05 }, { 0.90, 23.75, 41.20, 1.04 }, { -1.50, 25.29, 42.60, 1.03 }, { -2.75, 27.40, 44.40, 1.00 }, { -1.95, 29.70, 46.40, 0.97 },
	{ 0.20, 31.30, 46.75, 0.94 }, { 1.75, 32.10, 45.20, 0.92 }, { 1.45, 32.00, 43.00, 0.92 }, { 0.55, 31.20, 41.30, 1.5 }, { 0.3, 30.4, 38.6, 1.2 },
}
-- Tangga kecil di plaza. cf = kaki tangga di lantai, naik ke +z, sama kayak tangga_lurus() di plaza.py
local function tanggaKecil(cf: CFrame, w: number, n: number, naik: number, maju: number, induk: Instance)
	local pj, tg = n * maju, n * naik
	miring(cf, 0, w, { -maju, 0 }, { pj - maju, tg }, -0.3, 1.2, induk)
	kotak(cf * CFrame.new(0, tg - 0.55, pj - maju / 2 - 0.05), Vector3.new(w, 1, maju + 0.1), induk)
	for _, sx in { -1, 1 } do
		local x = sx * (w / 2 + 0.475)
		miring(cf, x, 0.95, { 0.55, 0.8 }, { pj - 0.5, tg + 0.42 }, 0, 2, induk)
		kotak(cf * CFrame.new(x, 0.425, 0.1), Vector3.new(1.2, 1.65, 1.2), induk)
	end
end
local TOKO = { Toko_A = { 14, 11 }, Toko_B = { 12, 11 }, Toko_C = { 17, 11 }, Toko_D = { 13, 10 } } -- sama kayak toko() di atas
local function tabrakanTangga(g: string, cf: CFrame, induk: Instance)
	if g == "Tangga_Lantai" then -- anak tangganya diganti lantai miring, biar kamera dan jalannya nggak kegeruduk tiap anak
		for _, sx in { -26, 26 } do
			miring(cf, sx, 36.2, { -1.5, -0.139 }, { 19.456, 13.15 }, -0.15, 2, induk)
			miring(cf, sx, 36.2, { 26.4, 13.115 }, { 46.955, 26.15 }, -0.15, 2, induk)
		end
	elseif g == "Tangga_Lereng" then
		for i = 1, 4 do
			miring(cf, 0, 8.6, GARIS[i], GARIS[i + 1], 0.15, 2, induk)
			for _, sx in { -5.6, 5.6 } do
				miring(cf, sx, 2.7, GARIS[i], GARIS[i + 1], -0.25, 2, induk)
			end
		end
	elseif g == "Tangga_Pagar" then
		for i = 1, 4 do
			miring(cf, 0, 1.1, GARIS[i], GARIS[i + 1], 3, 3.4, induk)
		end
	elseif g == "Tangga_Sisi" then
		for i = 0, 9 do
			local z = -0.5 + 4.75 * i
			local atas = garis(math.max(z, 0)) - 0.1
			for _, sx in { -44.7, 44.7 } do
				kotak(cf * CFrame.new(sx, (atas - 1.3) / 2, z + 2.375), Vector3.new(0.9, atas + 1.3, 4.75), induk)
			end
		end
	elseif g == "Cincin_Bordes" then
		for i = 0, 11 do
			kotak(cf * CFrame.new(0, 18.15, 0) * CFrame.Angles(0, 0, (i + 0.5) * math.pi / 6) * CFrame.new(3.68, 0, 0), Vector3.new(1.45, 2.3, 1.35), induk)
		end
	elseif g == "Naga_Giok" then
		for i = 1, #NAGA - 1 do
			local a, b = NAGA[i], NAGA[i + 1]
			local A, B, t = Vector3.new(a[1], a[2], a[3]), Vector3.new(b[1], b[2], b[3]), a[4] + b[4]
			kotak(cf * CFrame.lookAt((A + B) / 2, B), Vector3.new(t * 0.92, t * 0.92, (B - A).Magnitude + 0.2), induk)
		end
		kotak(cf * CFrame.new(0.9, 31.6, 42.7), Vector3.new(6, 9, 10.6), induk) -- kepala + surai + lekuk leher
	elseif g == "Plaza_Cincin" then -- lubangnya selebar 25 stud di lantai
		for i = 0, 23 do
			local a = (i + 0.5) * math.pi / 12
			if math.sin(a) > -0.85 then
				kotak(cf * CFrame.new(0, 12.8, 0) * CFrame.Angles(0, 0, a) * CFrame.new(22.75, 0, 0), Vector3.new(8.5, 7.1, 4.9), induk)
			end
		end
	elseif g == "Plaza_Arena" then
		for _, sx in { -1, 1 } do
			tanggaKecil(cf * CFrame.new(sx * 30.85, 0.27, 0) * CFrame.Angles(0, -sx * math.pi / 2, 0), 5.7, 4, 0.75, 1.3, induk)
		end
	elseif g == "Balai_Samping" then
		tanggaKecil(cf * CFrame.new(0, 0.27, -23.4), 20, 5, 0.8, 1.35, induk)
		kotak(cf * CFrame.new(0, 18.6, 0.8), Vector3.new(67, 1, 35), induk) -- tritisan
	elseif g == "Rumah_12" or g == "Rumah_15" then -- atap pelana, biar kamera nggak masuk ke genteng
		local w = if g == "Rumah_12" then 34 else 40
		for _, sz in { -1, 1 } do
			miring(cf, 0, w, { sz * 12.6, 10.6 }, { sz * 4, 15.3 }, 0, 0.9, induk)
			miring(cf, 0, w, { sz * 4, 15.3 }, { 0, 18.8 }, 0, 0.9, induk)
		end
	elseif TOKO[g] then -- tritisan lantai satu + kanopi depan
		local W, d = TOKO[g][1], TOKO[g][2]
		kotak(cf * CFrame.new(0, 14.5, 0), Vector3.new(2 * W + 10, 1, 2 * d + 10), induk)
		miring(cf, 0, 2 * W, { -d - 7, 9.3 }, { -d, 12 }, 0, 0.9, induk)
	elseif g == "Rumah_Air" then -- atap teritis
		miring(cf, 0, 17, { -5.5, 22.9 }, { 0, 26.1 }, 0, 0.8, induk)
	end
end

local function lampu(cf: CFrame, jauh: number, kuat: number, induk: Instance, warna: Color3?)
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
	l.Color = warna or Color3.fromRGB(255, 170, 88)
	l.Range = jauh
	l.Brightness = kuat
	l:SetAttribute("Dasar", kuat)
	l.Shadows = false
	l.Parent = a
	a.Parent = induk
end
local L = { -- lokal grup: {x, y, z, jangkauan, terang, warna}
	Rumah_Air = { { 0, 12, -7.5, 30, 0.75, Color3.fromRGB(150, 232, 212) } }, -- cahaya giok dari mata air, biar kolamnya nggak gelap total pas malam
	Naga_Giok = { { 1.5, 33.5, 35.5, 17, 1.5, Color3.fromRGB(255, 222, 168) }, { 0, 21, 17.5, 15, 1, Color3.fromRGB(170, 240, 214) } }, -- kepala (hangat) dan badan di cincin (giok): naganya jangan tenggelam pas malam
	Toko_A = { { 0, 9, -18, 30, 1.6 } }, Toko_B = { { 0, 9, -18, 30, 1.6 } }, Toko_C = { { 0, 9, -18, 32, 1.6 } }, Toko_D = { { 0, 9, -17, 30, 1.6 } },
	LampuBatu = { { 0, 7.1, 0, 18, 1.2 } },
	Untaian_Lintang = { { 13, -5, 0, 26, 1 }, { -13, -5, 0, 26, 1 } },
	Untaian_Samping = { { 0, -5, 14.5, 24, 0.9 } },
	Plaza_Lampu = { { 0, 8, 0, 20, 1.1, Color3.fromRGB(255, 188, 120) } },
	Balai_Samping = { { 16.2, 12.4, -15.6, 30, 1.4 }, { -16.2, 12.4, -15.6, 30, 1.4 } },
	Plaza_Tungku = { { 0, 3.9, -3.3, 14, 1.1, Color3.fromRGB(255, 136, 66) } },
	Plaza_Dupa = { { 0, 14, 0, 20, 0.8, Color3.fromRGB(255, 170, 110) } },
	Plaza_Arena = { { 0, 10, 0, 42, 0.8, Color3.fromRGB(186, 208, 255) } }, -- cahaya bulan tipis, biar arenanya kebaca pas duel malam
	Plaza_Formasi = { { 0, 4.2, 0, 34, 1.1, Color3.fromRGB(120, 246, 210) } }, -- garis formasinya sendiri Neon, ini cuma pantulannya ke batu
	Gerbang = { { 0, 10, -14, 34, 0.6 }, { 0, 10, 14, 34, 0.6 } }, -- 1,6 bikin giok dan batu di terowongan jadi kuning rata pas malam
}
local TANPA_BAYANGAN = { Peti = true, Keranjang = true, Guci = true, Untaian_Samping = true, Untaian_Lintang = true, Air_Kanal = true, Lantai_Pasar = true, Air_Pelataran = true, Pelataran_Lantai = true, Semak = true,
	Tangga_Undak = true, Tangga_Lantai = true, Tangga_Lereng = true, Air_Tangga = true, Air_Rumah = true, Air_Kolam = true, Kolam_Teratai = true,
	Plaza_Lantai = true, Plaza_Kanal = true, Plaza_Air = true, Plaza_Altar = true, Plaza_Formasi = true }

-- Grup yang memang punya kaca/lampion. Sisanya dicabut tekstur nyalanya, soalnya dari jauh petak tetangga di atlas bocor jadi titik-titik nyala.
local NYALA = { Toko_A = true, Toko_B = true, Toko_C = true, Toko_D = true, Gerbang = true, Paviliun = true, Rumah_12 = true, Rumah_15 = true, LampuBatu = true, Untaian_Lintang = true, Untaian_Samping = true, Naga_Giok = true, Balai_Samping = true, Plaza_Lampu = true, Plaza_Tungku = true }
-- Kacanya lebar atau dekat pemain: setelan toko (1,8) di sini jadi kuning neon. {kuat, warna}
local REDUP = { LampuBatu = { 1, Color3.fromRGB(255, 163, 80) }, Plaza_Lampu = { 0.75, Color3.fromRGB(226, 222, 255) }, Plaza_Tungku = { 1.4, Color3.fromRGB(255, 128, 56) } }

local NS, NR, N = NumberSequence.new, NumberRange.new, NumberSequenceKeypoint.new
local KILAU = "rbxasset://textures/particles/sparkles_main.dds"
local putih = ColorSequence.new(Color3.fromRGB(226, 250, 246))
local JADE = Color3.fromRGB(62, 191, 110) -- Neon ngangkat birunya kuat: di layar jadinya hijau giok
local function titikAir(nama: string, cf: CFrame, ukuran: Vector3, induk: Instance): Part
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = nama, true, false, false, false, false, 1
	p.Size, p.CFrame, p.Parent = ukuran, cf, induk
	return p
end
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

-- Air jalan di tangga besar dan rumah air: gambar jeram digeser di atas Beam (tekstur mesh nggak bisa digeser).
-- arus(): pita dari A ke B, `mukanya` = arah yang dihadapin pita, ulang = berapa kali gambarnya keulang sepanjang pita, laju = putaran per detik.
local function arus(induk: Instance, A: Vector3, B: Vector3, arahA: Vector3, arahB: Vector3, mukanya: Vector3, lebarA: number, lebarB: number, ulang: number, laju: number, props)
	local jeram = alat.Bahan:FindFirstChild("jeram")
	if not jeram then
		return
	end
	local function titik(pos: Vector3, arah: Vector3)
		local a = Instance.new("Attachment")
		a.Parent = induk
		a.WorldCFrame = CFrame.fromMatrix(pos, arah.Unit, arah.Unit:Cross(mukanya).Unit) -- lebar Beam ngikutin sumbu Y attachment
		return a
	end
	local b = Instance.new("Beam") :: any
	b.Name = "Arus"
	b.Attachment0, b.Attachment1 = titik(A, arahA), titik(B, arahB)
	b.CurveSize0, b.CurveSize1 = arahA.Magnitude, arahB.Magnitude
	b.Width0, b.Width1 = lebarA, lebarB
	b.Texture = jeram.ColorMap
	b.TextureMode, b.TextureLength, b.TextureSpeed = Enum.TextureMode.Stretch, ulang, laju
	b.FaceCamera, b.LightEmission, b.LightInfluence, b.Segments = false, 0, 1, 1
	for k, v in props or {} do
		b[k] = v
	end
	b.Parent = induk
end

-- Dua parit di lereng tengah: airnya NANJAK. Plus tetes yang ikut naik.
function P.airTangga(cf: CFrame, induk: Instance)
	local p = titikAir("AirGerak", cf, Vector3.one, induk)
	for _, sx in { -5.58, 5.58 } do
		for i = 1, 4 do
			local a, b = GARIS[i], GARIS[i + 1]
			local A, B = cf * Vector3.new(sx, a[2] - 0.07, a[1]), cf * Vector3.new(sx, b[2] - 0.07, b[1])
			local d = (B - A) / 3
			local pj = (B - A).Magnitude
			arus(p, A, B, d, d, cf:VectorToWorldSpace(Vector3.yAxis), 2.6, 2.6, if pj > 2 then math.round(pj / 7.6) else pj / 7.6, 0.42, { Transparency = NS(0.45), Color = ColorSequence.new(Color3.fromRGB(196, 240, 232)) })
		end
		for i = 1, 3, 2 do
			local a, b = GARIS[i], GARIS[i + 1]
			local A, B = Vector3.new(sx, a[2] - 0.1, a[1]), Vector3.new(sx, b[2] - 0.1, b[1])
			emiter("Naik", titikAir("Tetes", cf * CFrame.lookAt((A + B) / 2, B), Vector3.new(2.2, 0.05, (B - A).Magnitude), p), {
				Texture = KILAU, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NR(0.4, 0.8), SpreadAngle = Vector2.new(4, 4), Acceleration = Vector3.new(0, 1.1, 0), Lifetime = NR(2.4, 3.6), Rate = 5,
				Size = NS({ N(0, 0.08), N(0.3, 0.17), N(1, 0.06) }), Squash = NS(-0.3, -1), LightEmission = 0.5,
				Transparency = NS({ N(0, 1), N(0.12, 0.1), N(0.7, 0.35), N(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(176, 255, 236)),
			})
		end
	end
end

-- Parit plaza: lurus dari tangga, pecah ngelilingin altar, nyatu lagi ke arah balai utama. Plus tetes yang naik di empat sudut parit bundarnya.
function P.airPlaza(cf: CFrame, induk: Instance)
	local p = titikAir("AirGerak", cf, Vector3.one, induk)
	local atas, y, R = cf:VectorToWorldSpace(Vector3.yAxis), -0.28, 30.1
	local a0 = math.asin(5.6 / R)
	local n = 6
	local st = (math.pi - 2 * a0) / n
	local lengan = 4 / 3 * math.tan(st / 4) * R
	local function pita(A: Vector3, B: Vector3, dA: Vector3, dB: Vector3, lebar: number, ulang: number, ruas: number, muncul: boolean, hilang: boolean)
		arus(p, cf * A, cf * B, cf:VectorToWorldSpace(dA), cf:VectorToWorldSpace(dB), atas, lebar, lebar, ulang, 0.2, {
			Segments = ruas, Color = ColorSequence.new(Color3.fromRGB(196, 240, 232)),
			Transparency = NS({ N(0, if muncul then 1 else 0.6), N(0.12, 0.6), N(0.88, 0.6), N(1, if hilang then 1 else 0.6) }),
		})
	end
	for _, sx in { -1, 1 } do
		local x = sx * 5.6
		for _, b in { { -19.9, 25.6, 6, false, true }, { 86.4, 96.9, 2, true, false } } do
			local A, B = Vector3.new(x, y, b[1]), Vector3.new(x, y, b[2])
			pita(A, B, (B - A) / 3, (B - A) / 3, 2.6, b[3], 1, b[4], b[5])
		end
		for i = 0, n - 1 do
			local a, b = a0 + st * i, a0 + st * (i + 1)
			local titik = function(q) return Vector3.new(sx * R * math.sin(q), y, 56 - R * math.cos(q)) end
			local arah = function(q) return Vector3.new(sx * math.cos(q), 0, math.sin(q)) * lengan end
			pita(titik(a), titik(b), arah(a), arah(b), 3, 2, 8, i == 0, i == n - 1)
		end
		for _, q in { 0.25, 0.75 } do
			local a = math.pi * q
			emiter("Naik", titikAir("Tetes", cf * CFrame.new(sx * R * math.sin(a), -0.3, 56 - R * math.cos(a)) * CFrame.Angles(0, sx * (math.pi / 2 - a), 0), Vector3.new(2.6, 0.05, 14), p), {
				Texture = KILAU, Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = NR(0.4, 0.8), SpreadAngle = Vector2.new(4, 4), Acceleration = Vector3.new(0, 1.1, 0), Lifetime = NR(2.4, 3.6), Rate = 4,
				Size = NS({ N(0, 0.08), N(0.3, 0.17), N(1, 0.06) }), Squash = NS(-0.3, -1), LightEmission = 0.5,
				Transparency = NS({ N(0, 1), N(0.12, 0.1), N(0.7, 0.35), N(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(176, 255, 236)),
			})
		end
	end
end

-- Tiga batang dupa raksasa: ujungnya membara, asapnya tipis naik. Sekitar 50 partikel hidup sekaligus.
function P.asapDupa(cf: CFrame, induk: Instance)
	local p = titikAir("Asap", cf, Vector3.one, induk)
	for i, t in { Vector3.new(0.9, 14.2, 0.3), Vector3.new(-0.1, 14.8, -0.5), Vector3.new(-1, 14.4, 0.4) } do
		local u = titikAir("Ujung", cf * CFrame.new(t), Vector3.one * 0.1, p)
		emiter("Asap", u, {
			Speed = NR(1.4, 2), SpreadAngle = Vector2.new(5, 5), Acceleration = Vector3.new(0.16, 0.1, 0.08 * (i - 2)), Lifetime = NR(4.5, 6.5), Rate = 3, Rotation = NR(0, 360), RotSpeed = NR(-14, 14), LightInfluence = 0.8,
			Size = NS({ N(0, 0.3), N(0.35, 1.1), N(1, 3.4) }), Transparency = NS({ N(0, 1), N(0.08, 0.62), N(0.5, 0.8), N(1, 1) }), Color = ColorSequence.new(Color3.fromRGB(222, 226, 230)),
		})
		emiter("Bara", u, { Texture = KILAU, Speed = NR(0, 0), Lifetime = NR(0.8, 1.2), Rate = 2, Size = NS(0.75, 0.55), Transparency = NS({ N(0, 1), N(0.3, 0.2), N(1, 1) }), LightEmission = 1, LightInfluence = 0, Brightness = 2, ZOffset = 0.2, Color = ColorSequence.new(Color3.fromRGB(255, 132, 60)) })
	end
end

-- Air terjun rumah air: lima helai arus di depan lembar mesh, percikan + kabut + riak di kakinya.
function P.airTerjun(cf: CFrame, induk: Instance)
	local p = titikAir("AirGerak", cf, Vector3.one, induk)
	local function helai(x: number, lebar: number, maju: number, laju: number)
		local A, B = cf * Vector3.new(x, 12.93, -4.05), cf * Vector3.new(x * 1.12, -0.33, -4.05 - maju)
		arus(p, A, B, cf:VectorToWorldSpace(Vector3.new(0, 0, -maju * 0.95)), cf:VectorToWorldSpace(Vector3.new(0, -6.2, 0)), cf:VectorToWorldSpace(Vector3.new(0, 0.3, -1)), lebar, lebar * 1.12, 1.5, laju, { Segments = 12 })
	end
	helai(-2.35, 2.5, 2.75, 1.05)
	helai(0, 2.6, 3.35, 1.15)
	helai(2.35, 2.5, 2.75, 1.1)
	helai(-1.2, 2.2, 4.0, 1.3)
	helai(1.25, 2.2, 4.0, 1.25)
	local kaki = titikAir("Kaki", cf * CFrame.new(0, -0.3, -7), Vector3.new(7, 0.05, 1.6), p)
	emiter("Percik", kaki, { Texture = KILAU, Speed = NR(5, 9), SpreadAngle = Vector2.new(32, 32), Acceleration = Vector3.new(0, -28, 0), Lifetime = NR(0.35, 0.6), Rate = 45, Size = NS(0.5, 0.16), Transparency = NS(0, 0.4), LightEmission = 0.35, ZOffset = 0.4, Color = putih })
	emiter("Kabut", kaki, { Speed = NR(0.6, 1.6), SpreadAngle = Vector2.new(55, 55), Lifetime = NR(1.6, 2.6), Rate = 9, Rotation = NR(0, 360), RotSpeed = NR(-12, 12), Size = NS(2, 5.5), Transparency = NS({ N(0, 1), N(0.25, 0.4), N(1, 1) }), Brightness = 1.05, ZOffset = 0.5, Color = putih })
	emiter("Riak", titikAir("Riak", cf * CFrame.new(0, -0.27, -7.6), Vector3.new(5, 0.05, 1), p), {
		Texture = "rbxasset://textures/particles/explosion01_shockwave_main.dds", Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		Speed = NR(0.05, 0.05), SpreadAngle = Vector2.zero, Lifetime = NR(2.2, 3), Rate = 2, Size = NS(2.5, 12), Transparency = NS({ N(0, 0.2), N(0.5, 0.6), N(1, 1) }), LightEmission = 1, Brightness = 1.2, Color = putih,
	})
end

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
		return titikAir(nama, cf * CFrame.new(pos), ukuran, f)
	end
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

-- Kamera bawaan Roblox (Popper) cuma berhenti di part yang Transparency-nya di bawah 0,25, jadi kotak tabrakan tak terlihat ketembus kamera.
-- Yang besar dibikin padat (Transparency 0) dengan SpecialMesh berskala nol: kamera ketahan, gambarnya tetap nggak ada. Yang kecil (pagar, tiang, batang) dibiarin biar kameranya nggak loncat-loncat.
local KAMERA_SEMUA = { Lantai_Pasar = true, Pelataran_Lantai = true, Tangga_Lantai = true, Tangga_Lereng = true, Tangga_Sisi = true, Cincin_1 = true, Plaza_Lantai = true, Naga_Giok = true }
local function tahanKamera(g: string, model: Instance)
	for _, p in model:GetChildren() do
		if p.Name == "Tabrakan" and p:IsA("Part") then
			local u = { p.Size.X, p.Size.Y, p.Size.Z }
			table.sort(u)
			if KAMERA_SEMUA[g] or (u[1] >= 0.8 and u[2] >= 5.5) or (u[1] >= 1.5 and u[2] >= 4) then
				local m = Instance.new("SpecialMesh")
				m.MeshType = Enum.MeshType.Brick
				m.Scale = Vector3.zero
				m.Parent = p
				p.Transparency = 0
			end
		end
	end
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
			if g == "Air_Tangga" then -- mundur 0,17 = airnya naik 0,11 di bagian miring aja: palang di dasar parit jadi kerendam, nggak kebaca kayak panah jalan
				c.CFrame += cf:VectorToWorldSpace(Vector3.new(0, 0, -0.17))
			end
			local set = m.Name:match("__(.+)$")
			if set == "air" then
				c.Color = Color3.fromRGB(28, 140, 128) -- Glass mantulin langit sampai toskanya ilang
				c.Material = Enum.Material.SmoothPlastic
				c.Reflectance = 0.08
				c.Transparency = if g == "Plaza_Air" then 0 else 0.12 -- di bawah air plaza nggak ada apa-apa, jadi jangan tembus
			elseif set == "cahaya" then -- garis formasi
				c.Color = JADE
				c.Material = Enum.Material.Neon
				c.CastShadow = false
			elseif set == "tirai" then -- air jatuh dari cincin sumber
				c.Color = Color3.fromRGB(176, 226, 220)
				c.Material = Enum.Material.SmoothPlastic
				c.Reflectance = 0.05
				c.Transparency = 0.74 -- yang kebaca airnya partikel dari P.air
			elseif bahan and bahan:FindFirstChild(set) then
				local sa = bahan[set]:Clone()
				if set == "atlas" and not NYALA[g] then
					sa.EmissiveMaskContent = Content.none
				elseif set == "atlas" and REDUP[g] then
					sa.EmissiveStrength, sa.EmissiveTint = REDUP[g][1], REDUP[g][2]
				end
				if set == "jeram" then -- lembar diamnya cuma jadi badan air, yang kebaca jalan itu Beam dari arus()
					c.Transparency = if g == "Air_Tangga" then 0.7 else 0.3
				end
				if g == "Naga_Giok" then -- cuma matanya yang nyala
					sa.EmissiveStrength = 1.2
					sa.EmissiveTint = Color3.fromRGB(255, 214, 140)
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
			local r, tebal, atas, bawah, a0, a1, n, sekali = table.unpack(b, 1, 8)
			local pusat = cf * CFrame.new(0, 0, (b[9] or 0) * s)
			r, tebal, atas, bawah = r * s, tebal * s, atas * s, bawah * s
			local st = math.rad(a1 - a0) / n
			for sisi = 0, if sekali then 0 else 1 do
				for i = 0, n - 1 do
					local a = math.rad(a0) + st * (i + 0.5) + sisi * math.pi
					kotak(pusat * CFrame.Angles(0, a, 0) * CFrame.new(r * math.cos(st / 2), (atas + bawah) / 2, 0), Vector3.new(tebal, atas - bawah, 2 * r * math.sin(st / 2) + 0.15), model)
				end
			end
		end
		for _, b in SILINDER[g] or {} do
			silinder(cf * CFrame.new(0, (b[2] + b[3]) / 2 * s, b[4] * s), b[1] * s, (b[2] - b[3]) * s, model)
		end
		tabrakanTangga(g, cf, model)
		if g == "Air_Tangga" then
			P.airTangga(cf, model)
		elseif g == "Air_Rumah" then
			P.airTerjun(cf, model)
		elseif g == "Plaza_Air" then
			P.airPlaza(cf, model)
		elseif g == "Plaza_Dupa" then
			P.asapDupa(cf, model)
		end
		if g == "Pelataran_Lantai" then
			silinder(cf * CFrame.new(0, -0.7, 0), 26.3, 2, model) -- pulau bundar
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
			lampu(cf * CFrame.new(b[1], b[2], b[3]), b[4], b[5], model, b[6])
		end
		tahanKamera(g, model)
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
	-- pijakan sementara di ujung utara plaza, sampai teras balai utama jadi: kakinya di z 128
	part("BalaiSementara", Vector3.new(298, 27, 22), CFrame.new(0, 12.5, 139), Color3.fromRGB(176, 170, 158), Enum.Material.Slate)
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
	-- lampu gerbang + mata air rumah air dipisah: siang hampir mati biar gioknya tetap hijau, malam jadi pusat perhatian
	local kuat = if mode == "desain" then { 0.12, 0.02 } elseif mode == "Lanyun" then { 0.15, 0.25 } else { 0.25, 0.7 }
	local PISAH = { Gerbang = true, Rumah_Air = true, Naga_Giok = true, Plaza_Formasi = true, Plaza_Arena = true }
	for _, d in workspace:GetDescendants() do
		if d:IsA("PointLight") and d.Parent.Name == "TitikLampu" then
			d.Brightness = (d:GetAttribute("Dasar") or 1.5) * kuat[if PISAH[d.Parent.Parent.Name] then 2 else 1]
		end
	end
	return mode
end

return P
