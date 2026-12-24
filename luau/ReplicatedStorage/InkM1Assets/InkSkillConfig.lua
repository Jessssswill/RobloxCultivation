-- InkSkillConfig (ModuleScript) -> ReplicatedStorage.InkM1Assets.InkSkillConfig
-- Shared by client + server. Tune numbers here.
local Config = {}

Config.Skill = {
	Name = "Ink Crescent",
	Key = Enum.KeyCode.Z,
	Cooldown = 8,
	Duration = 1.25,   -- animation length (s)
	Release = 0.48,    -- when the wave leaves the brush (s)
	Damage = 28,
	Range = 52,
	Speed = 78,
	Width = 15,        -- server hitbox
	Height = 11,
	Tilt = -32,        -- degrees, diagonal angle of the crescent
	Knockback = 55,
}

Config.Ultimate = {
	Name = "Ten Thousand Strokes",
	Key = Enum.KeyCode.X,
	Cooldown = 45,
	Duration = 5.4,
	Invoke = 1.3,      -- dome rises, brush raised
	Strokes = 12,
	StrokeGap = 0.19,
	Radius = 34,       -- ink domain radius
	StrikeRadius = 9,
	StrikeDamage = 7,
	FinishAt = 4.3,    -- final slam lands (s)
	FinishRadius = 32,
	FinishDamage = 55,
	FinishKnockback = 90,
}

-- Distance a straight line can travel before hitting a solid wall.
-- Characters and non-collidable parts are ignored.
function Config.WallDistance(origin, dir, range)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local ignore = {}
	local fx = workspace:FindFirstChild("InkSkillFX")
	if fx then table.insert(ignore, fx) end
	for _ = 1, 12 do
		params.FilterDescendantsInstances = ignore
		local hit = workspace:Raycast(origin, dir * range, params)
		if not hit then return range end
		local model = hit.Instance:FindFirstAncestorOfClass("Model")
		if (model and model:FindFirstChildOfClass("Humanoid")) or not hit.Instance.CanCollide then
			table.insert(ignore, (model and model:FindFirstChildOfClass("Humanoid")) and model or hit.Instance)
		else
			return math.max(3, hit.Distance - 1)
		end
	end
	return range
end

return Config
