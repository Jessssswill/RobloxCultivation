-- Gua Api Yanmu: geser tekstur kerak lava (tag "LavaFlow", atribut SpeedU/SpeedV dalam stud per detik)
local CS = game:GetService("CollectionService")
local RS = game:GetService("RunService")
local t = 0
RS.RenderStepped:Connect(function(dt)
	t += dt
	for _, tx in CS:GetTagged("LavaFlow") do
		local su, sv = tx:GetAttribute("SpeedU") or 0, tx:GetAttribute("SpeedV") or 0
		tx.OffsetStudsU = (t * su * 3.57) % tx.StudsPerTileU
		tx.OffsetStudsV = (t * sv * 3.57) % tx.StudsPerTileV
	end
end)
