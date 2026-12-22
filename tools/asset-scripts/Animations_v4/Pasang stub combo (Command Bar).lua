local SES = game:GetService("ScriptEditorService")
local CLIENT = 'require(game:GetService("ReplicatedStorage"):WaitForChild("SwordComboClient"))(script.Parent)'
local SERVER = 'require(game:GetService("ServerScriptService"):WaitForChild("SwordComboServer"))(script.Parent)'
local SPIRIT = 'local SSS = game:GetService("ServerScriptService")\nlocal Glow = require(SSS:WaitForChild("SpiritRadianceGlow"))\nrequire(SSS:WaitForChild("SwordComboServer"))(script.Parent, {\n\tonHit = function(tool) Glow.pulse(tool, 1, 0.6) end,\n})'
local function set(s, src)
	if not pcall(function() SES:UpdateSourceAsync(s, function() return src end) end) then s.Source = src end
end
local n = 0
for _, folder in { game.ServerStorage:FindFirstChild("Weapons"), game.StarterPack } do
	for _, tool in folder:GetChildren() do
		local c, s = tool:FindFirstChild("WeaponCombo"), tool:FindFirstChild("ComboServer")
		if c and c:IsA("LocalScript") then set(c, CLIENT); n += 1 end
		if s and s:IsA("Script") then
			local spirit = s.Source:find("SpiritRadianceGlow") or tool.Name:find("Spirit")
			set(s, spirit and SPIRIT or SERVER); n += 1
		end
	end
end
print("SwordCombo stubs:", n)
