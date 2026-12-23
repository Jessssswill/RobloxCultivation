-- Catmull-Rom on even frames: joint speed stays continuous from frame to frame
local function clip(raw)
	local N = raw.N
	local DATA, SIZE = {}, {}
	for name, s in raw do
		if name ~= "N" then
			local t = {}
			for n in string.gmatch(s, "%S+") do table.insert(t, tonumber(n) / 10000) end
			DATA[name], SIZE[name] = t, #t / N
		end
	end
	local function read(name, t)
		local d, size = DATA[name], SIZE[name]
		local f = math.clamp(t * FPS, 0, N - 1)
		local i = math.min(math.floor(f), N - 2)
		local u = f - i
		local u2, u3 = u * u, u * u * u
		local w0, w1 = 0.5 * (-u + 2 * u2 - u3), 0.5 * (2 - 5 * u2 + 3 * u3)
		local w2, w3 = 0.5 * (u + 4 * u2 - 3 * u3), 0.5 * (u3 - u2)
		local a, b, c, e = math.max(i - 1, 0) * size, i * size, (i + 1) * size, math.min(i + 2, N - 1) * size
		local function at(k) return d[a + k] * w0 + d[b + k] * w1 + d[c + k] * w2 + d[e + k] * w3 end
		return at(1), size > 1 and at(2) or 0, size > 2 and at(3) or 0, size > 3 and at(4) or 0
	end
	local C = { DURATION = (N - 1) / FPS }
	function C.has(name) return DATA[name] ~= nil end
	-- x, y, z, qx, qy, qz, qw: feed straight into CFrame.new
	function C.joint(name, t)
		local x, y, z, w = read(name, t)
		local l = 1 / math.sqrt(x * x + y * y + z * z + w * w)
		local px, py, pz = 0, 0, 0
		if name == "LT" then px, py, pz = read("HIP", t) end
		return px, py, pz, x * l, y * l, z * l, w * l
	end
	-- studs forward since the start of the clip
	function C.root(t) return (read("ROOT", t)) end
	return C
end
local M = {}
for i, raw in RAW do M[i] = clip(raw) end
M.FX = {
--FX--
}
M.MESH = {
--MESH--
}
return M
