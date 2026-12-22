-- SwordSfx: ice sword basic attack sounds. Three options each for the swing and for the hit; will picks by ear
-- (SwordSfxPicker), then the losing options get deleted and SwordFX/SwordComboClient call this directly.
-- Every id is from Pro Sound Effects on the Creator Store (account ProSoundEffects, 7462895450), nothing uploaded.
-- peak / level were measured with an AudioAnalyzer: peak = second where the sound is loudest, level = how loud it is there.
-- They are used to line the loudest moment up with the blade, and to bring every file to the same loudness.
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")

local SwordSfx = {}

local S = { -- id, peak, level
	-- "Swish, sharp, swords": thin and quick
	thin1 = { 9126013382, 0.11, 0.60 },
	thin2 = { 9126014020, 0.09, 0.68 },
	thin3 = { 9126014008, 0.13, 0.61 },
	thin4 = { 9126013292, 0.15, 0.59 },
	thinWide = { 9126013811, 0.19, 0.53 },
	thinHeavy = { 9126014013, 0.19, 0.66 },
	-- "Sword swishes, metal foil": the blade itself rings a little
	foil1 = { 9119750384, 0.09, 0.44 },
	foil2 = { 9119750447, 0.11, 0.73 },
	foil3 = { 9119750367, 0.11, 0.37 },
	foil4 = { 9119750131, 0.09, 0.34 },
	foilSharp = { 9119749822, 0.06, 0.54 },
	-- "Swish, brass rod, sharp, sword": bright edge / low body
	rod1 = { 9119691895, 0.09, 0.67 },
	rod2 = { 9119691359, 0.13, 0.30 },
	rod3 = { 9119692278, 0.28, 0.62 },
	rod4 = { 9119691520, 0.15, 0.67 },
	low1 = { 9119691982, 0.11, 0.46 },
	low2 = { 9119691969, 0.13, 0.56 },
	wideLow = { 9120629501, 0.21, 0.50 },
	shing = { 9119749145, 0.09, 0.84 },
	-- hits
	thud1 = { 9114482142, 0.06, 0.81 },
	thud2 = { 9114482141, 0.02, 0.81 },
	thud3 = { 9114482569, 0.04, 0.80 },
	thud4 = { 9114482566, 0.04, 0.81 },
	stab1 = { 9114486901, 0.09, 0.41 },
	stab2 = { 9114487427, 0.09, 0.46 },
	body = { 9113524166, 0.06, 0.79 },
	ice1 = { 9114865174, 0.02, 0.60 },
	ice2 = { 9114865191, 0.02, 0.56 },
	ice3 = { 9114864974, 0.02, 0.58 },
	ice4 = { 9114864953, 0.02, 0.56 },
	iceBig1 = { 9114855626, 0.19, 0.58 },
	iceBig2 = { 9114856749, 0.49, 0.64 },
	shards = { 9114601337, 0.38, 0.44 },
	chop1 = { 9116485127, 0.19, 1.00 },
	chop2 = { 9116485130, 0.21, 0.98 },
	chop3 = { 9116485156, 0.32, 0.91 },
	edge1 = { 9119746759, 0.02, 1.00 },
	edge2 = { 9119746598, 0.11, 1.00 },
	edgeBig = { 9119746592, 0.21, 1.00 },
}

-- a layer = { list of sounds (one is picked, never the same twice in a row), loudness, speed, delay }
SwordSfx.OPTIONS = {
	swing = {
		A = { name = "Angin tipis",
			light = { { { "thin1", "thin2", "thin3", "thin4" }, 0.5, 1 } },
			spin = { { { "thinWide" }, 0.55, 0.88 }, { { "thin1", "thin3" }, 0.35, 1, 0.12 } },
			heavy = { { { "thinHeavy" }, 0.65, 0.85 } },
		},
		B = { name = "Bilah baja",
			light = { { { "foil1", "foil2", "foil3", "foil4" }, 0.5, 1 } },
			spin = { { { "foil2" }, 0.55, 0.82 }, { { "foil1", "foil3" }, 0.35, 1, 0.12 } },
			heavy = { { { "foilSharp" }, 0.45, 0.95 }, { { "foil1", "foil3" }, 0.55, 0.8 } },
		},
		C = { name = "Tebal berdesing",
			light = { { { "rod1", "rod2", "rod3", "rod4" }, 0.35, 1 }, { { "low1", "low2" }, 0.5, 1 } },
			spin = { { { "wideLow" }, 0.65, 0.95 }, { { "rod1", "rod4" }, 0.35, 0.9 } },
			heavy = { { { "shing" }, 0.5, 0.95 }, { { "low2" }, 0.65, 0.82 } },
		},
	},
	hit = {
		A = { name = "Hantaman + sayatan",
			light = { { { "thud1", "thud2", "thud3", "thud4" }, 0.6, 0.95 }, { { "stab1", "stab2" }, 0.35, 1.05 }, { { "ice1", "ice3" }, 0.16, 1.15 } },
			heavy = { { { "body" }, 0.75, 0.95 }, { { "thud1", "thud4" }, 0.5, 0.85 }, { { "stab1", "stab2" }, 0.4, 0.9 }, { { "iceBig1" }, 0.3, 1 } },
		},
		B = { name = "Es pecah",
			light = { { { "ice1", "ice2", "ice3", "ice4" }, 0.55, 1.05 }, { { "thud1", "thud2", "thud3" }, 0.4, 0.9 }, { { "shards" }, 0.12, 1.1, 0.04 } },
			heavy = { { { "iceBig2", "iceBig1" }, 0.65, 0.92 }, { { "body" }, 0.65, 0.9 }, { { "shards" }, 0.2, 0.95, 0.06 } },
		},
		C = { name = "Bacokan berat",
			light = { { { "chop1", "chop2", "chop3" }, 0.5, 1.08 }, { { "edge1", "edge2" }, 0.22, 1.05 }, { { "ice1", "ice3" }, 0.14, 1.15 } },
			heavy = { { { "chop1", "chop2" }, 0.75, 0.88 }, { { "edgeBig" }, 0.4, 0.95 }, { { "body" }, 0.55, 0.9 }, { { "iceBig1" }, 0.25, 1 } },
		},
	},
}

local rng = Random.new()
local templates = {}
local lastPick = {}

local function template(key)
	local t = templates[key]
	if not t then
		t = Instance.new("Sound")
		t.Name = "SwordSfx_" .. key
		t.SoundId = "rbxassetid://" .. S[key][1]
		t.RollOffMode = Enum.RollOffMode.InverseTapered
		t.RollOffMinDistance, t.RollOffMaxDistance = 14, 140
		templates[key] = t
	end
	return t
end

-- load every file up front so the first swing is not late or silent. Returns how many failed. Yields.
function SwordSfx.Preload()
	local folder = SoundService:FindFirstChild("SwordSfxBank") or Instance.new("Folder")
	folder.Name = "SwordSfxBank"
	folder.Parent = SoundService
	local list = {}
	for key in S do
		local t = template(key)
		t.Parent = folder
		table.insert(list, t)
	end
	local failed = 0
	ContentProvider:PreloadAsync(list, function(_, status)
		if status ~= Enum.AssetFetchStatus.Success then failed += 1 end
	end)
	return failed
end

local function pick(list)
	local key
	repeat key = list[rng:NextInteger(1, #list)] until #list == 1 or key ~= lastPick[list]
	lastPick[list] = key
	return key
end

-- lead = seconds from now until the loudest moment should be heard
local function play(layers, parent, lead)
	for _, layer in layers do
		local key = pick(layer[1])
		local peak, level = S[key][2], S[key][3]
		local speed = layer[3] * rng:NextNumber(0.96, 1.04)
		local s = template(key):Clone()
		s.Volume = layer[2] / level * rng:NextNumber(0.92, 1.05)
		s.PlaybackSpeed = speed
		s.TimePosition = math.max(0, peak - lead * speed) -- skip the quiet run-up so the sound lands with the blade
		s.Parent = parent
		if layer[4] then
			task.delay(layer[4], function() if s.Parent then s:Play() end end)
		else
			s:Play()
		end
		Debris:AddItem(s, 3.5)
	end
end

-- call when the blade starts moving fast (clip.trail[1]); the whoosh peaks just before the contact
function SwordSfx.Swing(parent, clip, option)
	local o = SwordSfx.OPTIONS.swing[option]
	if not o then return end
	local layers = clip.heavy and o.heavy or (clip.fx and clip.fx.spin and o.spin) or o.light
	play(layers, parent, math.max(0.03, clip.contact[1] - clip.trail[1] - 0.02))
end

-- call at the contact, only when something was really hit
function SwordSfx.Hit(parent, clip, option)
	local o = SwordSfx.OPTIONS.hit[option]
	if not o then return end
	play(clip.heavy and o.heavy or o.light, parent, 0.02)
end

return SwordSfx
