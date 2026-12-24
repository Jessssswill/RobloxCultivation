-- InkSkillReplicator (LocalScript) -> StarterPlayer.StarterPlayerScripts.InkSkillReplicator
-- Plays skill effects broadcast by the server (so everyone sees them).
local RS = game:GetService("ReplicatedStorage")
local remote = RS:WaitForChild("InkSkillRemote")
local VFX = require(RS:WaitForChild("InkM1Assets"):WaitForChild("InkSkillVFX"))
task.spawn(VFX.Preload)
remote.OnClientEvent:Connect(function(action, ...)
	VFX.Handle(action, ...)
end)
