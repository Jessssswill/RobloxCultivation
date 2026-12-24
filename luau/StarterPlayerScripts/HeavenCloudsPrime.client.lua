-- Isi awal awan Heaven Palace: setiap emitter yang punya atribut Prime langsung diberi partikel saat pertama kali
-- muncul di klien (termasuk lewat streaming), supaya lautan awan tidak kosong ketika pemain baru tiba.
local HP = workspace:WaitForChild("HeavenPalace", 120)
if not HP then return end
local primed = setmetatable({}, {__mode = "k"})
local function prime(e)
	if primed[e] or not e:IsA("ParticleEmitter") then return end
	local n = e:GetAttribute("Prime")
	if not n or n <= 0 then return end
	primed[e] = true
	task.delay(1, function()
		if e.Parent then e:Emit(n) end
	end)
end
for _, d in HP:GetDescendants() do prime(d) end
HP.DescendantAdded:Connect(prime)
