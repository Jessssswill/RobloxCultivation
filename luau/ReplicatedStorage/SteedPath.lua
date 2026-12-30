-- SteedPath: hitungan bersama server & client untuk kuda yang bergerak sendiri (datang saat dipanggil, pergi setelah
-- ditinggal) dan untuk gerakan naik / turun kuda. Murni hitungan, tidak mengubah apa pun di Workspace.
-- Kuda yang bergerak sendiri: server hanya menulis lintasan sekali di atribut model, lalu TIAP CLIENT menjalankannya
-- sendiri tiap frame dari jam server (GetServerTimeNow). Jadi langkahnya mulus, tidak patah-patah mengikuti kiriman server.
local P = {}
local abs, min, max, sqrt = math.abs, math.min, math.max, math.sqrt
local UP = Vector3.yAxis

local function flat(v)
	v = Vector3.new(v.X, 0, v.Z)
	return v.Magnitude > 1e-4 and v.Unit or Vector3.zAxis
end
P.flat = flat

-- ================================================================ lintasan melengkung (Bezier kubik, datar)
local N = 40
function P.curve(a, b, c, d)
	local pts, len = {a}, {0}
	for i = 1, N do
		local t = i / N
		local u = 1 - t
		pts[i + 1] = a * (u * u * u) + b * (3 * u * u * t) + c * (3 * u * t * t) + d * (t * t * t)
		len[i + 1] = len[i] + (pts[i + 1] - pts[i]).Magnitude
	end
	return {p = {a, b, c, d}, pts = pts, len = len, L = len[N + 1]}
end
-- posisi & arah hadap setelah menempuh jarak s; lewat ujung = lurus terus
function P.at(cv, s)
	local p = cv.p
	if s >= cv.L then
		local dir = flat(p[4] - p[3])
		return p[4] + dir * (s - cv.L), dir
	end
	s = max(s, 0)
	local len = cv.len
	local i = 1
	while i < N and len[i + 1] < s do i += 1 end
	local t = (i - 1 + (s - len[i]) / max(len[i + 1] - len[i], 1e-5)) / N
	local u = 1 - t
	local pos = p[1] * (u * u * u) + p[2] * (3 * u * u * t) + p[3] * (3 * u * t * t) + p[4] * (t * t * t)
	local tan = (p[2] - p[1]) * (u * u) + (p[3] - p[2]) * (2 * u * t) + (p[4] - p[3]) * (t * t)
	return pos, flat(tan)
end

-- ================================================================ kecepatan di sepanjang lintasan: dari v0 ke v1
-- melambat (v1 < v0): lari tetap v0 dulu, lalu mengerem rata sampai v1 tepat di ujung lintasan
-- dipercepat (v1 >= v0): dari v0 dipercepat sampai v1, lalu tetap
function P.speed(L, v0, v1, acc, t)
	t = max(t, 0)
	if v1 < v0 then
		local brake = min((v0 * v0 - v1 * v1) / (2 * acc), L)
		acc = (v0 * v0 - v1 * v1) / (2 * brake)
		local t1 = (L - brake) / v0
		if t < t1 then return v0 * t, v0 end
		local q = min(t - t1, (v0 - v1) / acc)
		return L - brake + v0 * q - 0.5 * acc * q * q, v0 - acc * q
	end
	local q = min(t, (v1 - v0) / acc)
	return v0 * q + 0.5 * acc * q * q + v1 * (t - q), v0 + acc * q
end
function P.time(L, v0, v1, acc)
	if v1 < v0 then
		local brake = min((v0 * v0 - v1 * v1) / (2 * acc), L)
		return (L - brake) / v0 + 2 * brake / (v0 + v1)
	end
	local q = (v1 - v0) / acc
	local s = v0 * q + 0.5 * acc * q * q
	if s >= L then return (sqrt(v0 * v0 + 2 * acc * L) - v0) / acc end
	return q + (L - s) / v1
end

-- CFrame RootPart supaya kuda berdiri tegak di titik tanah pos dan kepalanya menghadap dir.
-- rot0, fwd0, foot = putaran RootPart, arah kepala, dan tinggi RootPart di atas telapak kuku saat model diam & tegak
function P.rootAt(rot0, fwd0, foot, pos, dir)
	return CFrame.new(pos + UP * foot) * CFrame.lookAt(Vector3.zero, flat(dir)) * CFrame.lookAt(Vector3.zero, flat(fwd0)):Inverse() * rot0
end

-- ================================================================ atribut model
function P.write(m, cv, v0, v1, acc, t0)
	for i = 1, 4 do m:SetAttribute("PathP" .. i, cv.p[i]) end
	m:SetAttribute("PathV", Vector3.new(v0, v1, acc))
	m:SetAttribute("PathT0", t0)                            -- ditulis terakhir: tanda lintasan lengkap
end
function P.clear(m)
	m:SetAttribute("PathT0", nil)
end
function P.read(m)
	local t0, v = m:GetAttribute("PathT0"), m:GetAttribute("PathV")
	if not (t0 and v) then return nil end
	local p = {}
	for i = 1, 4 do
		p[i] = m:GetAttribute("PathP" .. i)
		if not p[i] then return nil end
	end
	local cv = P.curve(p[1], p[2], p[3], p[4])
	cv.t0, cv.v0, cv.v1, cv.acc = t0, v.X, v.Y, v.Z
	return cv
end

-- ================================================================ gerakan naik / turun (pose kunci di SteedConfig)
-- keys: daftar {t = 0..1, kolom = angka}; tiap kolom dicampur halus (kemiringan nol di kedua ujung)
function P.pose(keys, t)
	t = math.clamp(t, 0, 1)
	local n = #keys
	local i = 1
	while i < n - 1 and t > keys[i + 1].t do i += 1 end
	local a, b = keys[i], keys[i + 1]
	local h = b.t - a.t
	local q = math.clamp((t - a.t) / h, 0, 1)
	local q2 = q * q
	local q3 = q2 * q
	local out = {}
	local function slope(j, f)
		if j <= 1 or j >= n then return 0 end
		local x, y, z = keys[j - 1], keys[j], keys[j + 1]
		local d0 = ((y[f] or 0) - (x[f] or 0)) / (y.t - x.t)
		local d1 = ((z[f] or 0) - (y[f] or 0)) / (z.t - y.t)
		if d0 * d1 <= 0 then return 0 end                   -- puncak / lembah: tidak melewati angka kuncinya
		return (d0 * (z.t - y.t) + d1 * (y.t - x.t)) / (z.t - x.t)
	end
	for f in a do
		if f ~= "t" then
			out[f] = (2 * q3 - 3 * q2 + 1) * (a[f] or 0) + (q3 - 2 * q2 + q) * h * slope(i, f)
				+ (3 * q2 - 2 * q3) * (b[f] or 0) + (q3 - q2) * h * slope(i + 1, f)
		end
	end
	return out
end

-- kerangka naik/turun: titik tanah tepat di bawah pelana, menghadap arah kuda.
-- side = -1 naik/turun dari kiri kuda (kebiasaan aslinya), 1 = kanan (kalau kiri terhalang)
function P.seatFrame(groundPos, dir)
	return CFrame.lookAt(groundPos, groundPos + flat(dir), UP)
end
function P.body(frame, q, yStand, ySeat, side)
	side = side or -1
	return frame * CFrame.new(side * q.X, yStand + (ySeat - yStand) * q.U, -q.Z) * CFrame.Angles(0, math.rad(side * q.Yaw), 0)
end

return P
