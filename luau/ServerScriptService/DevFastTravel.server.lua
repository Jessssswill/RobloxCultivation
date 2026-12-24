-- ALAT TES SEMENTARA: pad teleport di hub + tombol "Kembali ke Hub". Hapus saat map sudah siap.
local Players = game:GetService("Players")
local folder = workspace:WaitForChild("DevFastTravel")
local remote = game:GetService("ReplicatedStorage"):WaitForChild("DevFastTravel")
local function send(plr, pos)
	local c = plr.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if not (r and pos) then return end
	pcall(function() plr:RequestStreamAroundAsync(pos) end)
	c:PivotTo(CFrame.new(pos))
	r.AssemblyLinearVelocity = Vector3.zero
end
for _, pad in folder:GetChildren() do
	local pp = pad:FindFirstChildOfClass("ProximityPrompt")
	if pp then pp.Triggered:Connect(function(plr) send(plr, pad:GetAttribute("Dest")) end) end
end
local last = {}
remote.OnServerEvent:Connect(function(plr)
	if last[plr] and os.clock() - last[plr] < 1 then return end
	last[plr] = os.clock()
	send(plr, folder:GetAttribute("HubBack"))
end)
Players.PlayerRemoving:Connect(function(plr) last[plr] = nil end)
