-- SteedArmorServer (Script, ServerScriptService): jembatan RemoteEvent QiRemotes.SteedArmor -> modul SteedArmor.
-- Muat pilihan kuda & armor saat pemain masuk, simpan berkala (10 dtk bila ada perubahan), saat keluar, dan saat server tutup.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Armor = require(script.Parent:WaitForChild("SteedArmor"))

local remotes = RS:WaitForChild("QiRemotes")
local remote = remotes:FindFirstChild("SteedArmor")
if not remote then
	remote = Instance.new("RemoteEvent")
	remote.Name = "SteedArmor"
	remote.Parent = remotes
end

remote.OnServerEvent:Connect(function(plr, action, horseId, setName)
	Armor.request(plr, action, horseId, setName)
end)

local function added(plr)
	task.spawn(function()
		Armor.load(plr)
		if plr.Parent then Armor.sync(plr) else Armor.forget(plr) end
	end)
end
Players.PlayerAdded:Connect(added)
for _, p in Players:GetPlayers() do added(p) end

Players.PlayerRemoving:Connect(function(plr)
	Armor.save(plr)
	Armor.forget(plr)
end)

game:BindToClose(function()
	for _, p in Players:GetPlayers() do Armor.save(p) end
end)

task.spawn(function()
	while true do
		task.wait(10)
		for _, p in Players:GetPlayers() do Armor.save(p) end
	end
end)
