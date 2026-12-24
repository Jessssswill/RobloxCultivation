-- SwordSfx: ice sword basic attack sounds (will's pick, 24 Dec 2026): one swing per hit, one flesh cut when a monster is
-- really hit, and a soft "back to ready" after the thrust. Mixed by tools/asset-scripts/SwordSfx, uploaded to will's account.
-- Balance and timing are copied from the video will approved (ComboEs_v11.mp4): the swings are not to be changed, and the
-- flesh cut gets no extra layers. License: the flesh cut is by Will Leamon (OGA-BY 3.0). The game MUST show the credit
-- "Additional Sound FX by Will Leamon". The other sources are listed in docs/claude/SUARA-PEDANG-ES.md.
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local RS = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local IceComboFX = require(RS:WaitForChild("IceComboFX"))

local SwordSfx = {}

local S = { -- asset id, second in the file where the blade lands
	swing_down = { 122119626412623, 0.24 },
	swing_up = { 96325126377215, 0.24 },
	swing_spin = { 119565346933951, 0.40 },
	swing_thrust = { 91377885478405, 0.40 },
	recover = { 103449624907407, 0.33 },
	flesh = { 93000659052379, 0.0785 }, -- the blade hisses in first, then the flesh
}

-- { sound, clip time where it lands, volume, speed, when }. The files start before the landing (steps, cloth, the blade
-- picking up speed), so each one starts early enough for its landing to fall on the hit.
-- when: "hit" = only with a monster in reach, "still" = only when the player is not walking out of the closing move
local CUES = {
	Moon1_Fall = { { "swing_down", 0.3, 0.53, 1 }, { "flesh", 0.3, 0.94, 1, "hit" } },
	Moon2_Rise = { { "swing_up", 0.2533, 0.53, 1 }, { "flesh", 0.2533, 0.94, 1.06, "hit" } },
	Moon3_LeapSpin = { { "swing_spin", 0.3967, 0.53, 1 }, { "flesh", 0.3967, 0.94, 0.95, "hit" } },
	Moon4_Thrust = { { "swing_thrust", 0.3933, 0.53, 1 }, { "flesh", 0.3933, 1, 0.84, "hit" }, { "recover", 1.128, 0.45, 1, "still" } },
}

local templates = {}
for name, s in S do
	local t = Instance.new("Sound")
	t.Name = "SwordSfx_" .. name
	t.SoundId = "rbxassetid://" .. s[1]
	t.RollOffMode = Enum.RollOffMode.InverseTapered
	t.RollOffMinDistance, t.RollOffMaxDistance = 14, 140
	templates[name] = t
end

-- load every file up front so the first swing is not late or silent. Returns the names that failed. Yields.
function SwordSfx.Preload()
	local folder = SoundService:FindFirstChild("SwordSfxBank") or Instance.new("Folder")
	folder.Name = "SwordSfxBank"
	folder.Parent = SoundService
	local list, failed = {}, {}
	for _, t in templates do
		t.Parent = folder
		table.insert(list, t)
	end
	ContentProvider:PreloadAsync(list, function(id, status)
		if status ~= Enum.AssetFetchStatus.Success then table.insert(failed, id) end
	end)
	return failed
end

-- late = seconds of clip time since the file should have started
local function play(cue, parent, late)
	local s = templates[cue[1]]:Clone()
	s.Volume, s.PlaybackSpeed = cue[3], cue[4]
	s.TimePosition = late * cue[4]
	s.Parent = parent
	s:Play()
	Debris:AddItem(s, 3)
end

-- Sounds for one hit of the combo. Returns step(t, moving), to be called every frame with the clip time (hook onStep of
-- SwordCombo.Play), or nil when this clip has no sounds. Follows the clip and not a timer, so it stays with the blade on a
-- slow phone, and an attack that is cut off plays nothing more.
function SwordSfx.Track(char, tool, clip)
	local cues = CUES[clip.name]
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (cues and root) or tool:GetAttribute("Element") ~= "Ice" then return nil end
	local done = {}
	return function(t, moving)
		for i, cue in cues do
			local late = t - (cue[2] - S[cue[1]][2] / cue[4])
			if done[i] or late < 0 then continue end
			done[i] = true
			if cue[5] == "hit" then
				-- one cut per swing, no matter how many monsters. Not parented to the monster: a killing hit would cut it off
				local target = IceComboFX.Target(root, clip)
				if target then
					local at = Instance.new("Attachment")
					at.Name = "SwordSfxHit"
					at.Position = target.Position -- Terrain sits at the origin
					at.Parent = workspace.Terrain
					Debris:AddItem(at, 3)
					play(cue, at, late)
				end
			elseif cue[5] ~= "still" or not moving then
				play(cue, root, late)
			end
		end
	end
end

return SwordSfx
