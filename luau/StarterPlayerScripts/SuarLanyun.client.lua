-- Suar Lanyun (2026-12-02): cincin awan biru di puncak pagoda Sekte berputar pelan, lentera berdenyut halus.
-- Model AzureSectHub.SuarLanyun bersifat Persistent, jadi selalu ada di klien. Hanya visual.
local RunService = game:GetService("RunService")
local hub = workspace:WaitForChild("AzureSectHub")
local m = hub:WaitForChild("SuarLanyun", 30)
if not m then return end
local ring = m:WaitForChild("CincinAwan")
local core = m:WaitForChild("Suar__Inti")
local light = core:WaitForChild("CahayaSuar")
local base = ring:GetPivot()
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	ring:PivotTo(base * CFrame.Angles(0, t * (math.pi * 2 / 150), 0))
	light.Brightness = 2.3 + 0.4 * math.sin(t * 1.4)
end)
