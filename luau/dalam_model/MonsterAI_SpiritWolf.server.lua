-- Serigala hutan. Otaknya di src/server/beast (TypeScript), gerak dan efeknya di src/client/beast.
-- Skrip ini cuma manggil. Angkanya (damage, jeda, jarak) dari attribute di model ini.
local SSS = game:GetService("ServerScriptService")
local beast = SSS:FindFirstChild("Beast") or SSS:WaitForChild("TS"):WaitForChild("beast") -- ice.project.json : default.project.json
require(beast:WaitForChild("brain")).run(script.Parent)
