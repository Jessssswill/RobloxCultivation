-- SteedConfig: semua angka Kuda Langit di satu tempat. Ubah di sini, tidak perlu menyentuh skrip lain.
-- Satuan: stud, detik, radian. Sudut ditulis rad(derajat) supaya mudah dibaca.
-- Dipakai oleh: SteedAnimator (animasi, client), SteedSpeed (kecepatan menunggang, client).
local rad = math.rad
local C = {}

-- ================================================================ KECEPATAN MENUNGGANG
-- Tanpa Shift: walk -> trot (berderap santai, sedikit di atas orang berjalan 17 supaya enak di dalam desa).
-- Tahan Shift: lanjut canter -> gallop (kecepatan maksimum dari server,
-- CombatCore.baseSpeed: menunggang 57, menunggang + Shift 68). Kecepatan tidak pernah melebihi nilai server.
C.Speed = {
	Walk = 10,           -- jalan santai (stud/detik)
	Trot = 20,           -- derap: batas atas kalau Shift tidak ditahan
	Canter = 36,         -- canter: dilewati menuju gallop saat Shift ditahan
	RampWalk = 0.5,      -- detik bertahan di walk setelah mulai bergerak
	RampTrot = 1.2,      -- detik (sejak mulai bergerak) sampai trot
	RampCanter = 2.0,    -- detik sampai canter
	RampGallop = 3.0,    -- detik sampai gallop penuh (saat Shift ditahan)
	Accel = 18,          -- percepatan maksimum menuju kecepatan target (stud/detik^2)
	Brake = 34,          -- perlambatan saat target turun, misal Shift dilepas (stud/detik^2)
	Jerk = 70,           -- seberapa cepat percepatan boleh berubah (stud/detik^3): kecepatan naik mulus tanpa sentakan
	Catch = 5,           -- mendekati kecepatan target dengan lembut (makin kecil makin halus di ujung)
	BrakeRelease = 55,   -- tombol gerak dilepas: kuda tidak berhenti mendadak, meluncur lurus sambil mengerem sebesar ini
	CoastMin = 3,        -- di bawah kecepatan ini kuda langsung berhenti saat tombol dilepas
	SlowStick = 0.55,    -- joystick HP ditekan kurang dari ini = jalan pelan saja
	WalkKey = Enum.KeyCode.CapsLock,      -- PC: tekan sekali = jalan santai, tekan lagi (atau Shift) = kembali berderap
	TurnSlow = 5.0,      -- laju belok paling cepat saat pelan (rad/detik): kuda berbelok membentuk busur, tidak berputar di tempat
	TurnFast = 2.9,      -- laju belok saat gallop penuh: makin kencang makin lebar beloknya
	TurnEase = 7, TurnJerk = 18,   -- belokan mulai pelan lalu makin cepat (rad/detik^2), melunak menjelang arah tujuan
	TurnDrag = 0.55,     -- berbalik arah: kecepatan turun sampai sebesar ini (0 = tidak melambat)
	HaltMax = 1.6,       -- turun dari kuda yang sedang lari: kuda direm dulu, paling lama sekian detik
}

-- ================================================================ PERGANTIAN GAYA JALAN (berdasar kecepatan nyata kuda)
C.Gait = {
	IdleBelow = 0.6,     -- di bawah ini kuda diam (idle)
	WalkToTrot = 13,     -- batas walk/trot (stud/detik)
	TrotToCanter = 28,   -- batas trot/canter
	CanterToGallop = 46, -- batas canter/gallop
	Hysteresis = 2,      -- jarak supaya tidak bolak-balik di sekitar batas
	BlendTime = 0.4,     -- detik campuran antar gaya jalan (brief: 0.2 - 0.4); kurva S, kaki berganti pola dengan mulus
	StrideGrow = 0.4,    -- langkah memanjang kalau lebih cepat dari RefSpeed: Stride x (kecepatan/RefSpeed)^angka ini
}

-- ================================================================ TIAP GAYA JALAN
-- Stride   : jarak tempuh satu siklus penuh (stud) pada kecepatan RefSpeed. Frekuensi langkah = kecepatan / Stride
--            -> kuku tidak meluncur.
--            Lebih kecil = langkah lebih pendek & cepat. Sudut ayun kaki dihitung otomatis dari panjang kaki.
-- Duty     : bagian siklus kaki menapak (walk 0.62: selalu 2-3 kaki di tanah).
-- Offset   : SAAT kuku itu menapak, sebagai bagian siklus (0..1).
--            Walk: belakang-kiri 0 -> depan-kiri 0.25 -> belakang-kanan 0.5 -> depan-kanan 0.75 (4 ketukan rata).
-- Reach    : porsi langkah di depan bahu/pinggul saat menapak (0.5 = simetris depan/belakang).
-- SwingF   : gerak kaki DEPAN selama mengayun, dicocokkan dengan foto urutan kuda asli (Muybridge, Animal Locomotion 1887,
--            pelat 576 jalan, 596 trot, 620 canter, 626 gallop). Tiap baris satu pose kunci, dicampur halus di antaranya:
--            {saat (0 = kuku terangkat, 1 = menapak), lengan bawah, siku, lutut, fetlock, kuku}
--            lengan bawah: 0 = sudut saat terangkat, 1 = sudut saat menapak; lebih dari 1 = menjangkau lebih jauh lalu
--            ditarik balik sebelum menapak. Sisanya DERAJAT: siku & lutut + = menekuk, fetlock & kuku + = melipat ke belakang.
-- SwingH   : sama untuk kaki BELAKANG: {saat, ayunan paha ke kuku, stifle, hock, fetlock, kuku}. Stifle & hock selalu
--            menekuk bersama (di kuda asli keduanya terhubung urat).
-- Load     : fetlock turun saat menopang beban (kaki "membal").
-- Give     : kaki memendek di tengah menapak (0 = kaku, badan banyak naik-turun; 1 = badan rata).
-- Spring   : pegas tambahan gaya lari (stud): badan paling rendah di tengah menapak, lalu terlempar saat melayang.
-- BreakOver / PreLand : (opsional per gaya jalan) menimpa Body.BreakOver / Body.PreLand untuk gaya jalan itu.
-- StrideGrowLow / StrideMin : (opsional) di bawah RefSpeed langkah memendek dengan pangkat ini (1 = irama kaki tetap),
--            paling pendek StrideMin x Stride. Dipakai supaya irama kaki nyambung saat berganti dari gaya jalan yang
--            lebih lambat (dulu irama anjlok ~25% saat walk -> trot, terasa patah).
-- Bob/BobN : naik-turun badan (stud) dan berapa kali per siklus; paling tinggi di BobShift (dipakai saat fase melayang).
-- Roll     : guling kiri-kanan.  Pitch: ayun depan-belakang (+ = kepala naik), puncaknya di PitchShift + 0.25.
-- HeadNod/HeadN : anggukan kepala & leher dan berapa kali per siklus.  NeckDown: leher memanjang/merendah ke depan.
-- Spine    : badan mengumpul (+) dan meregang (-) per siklus, puncak mengumpul di SpineShift + 0.25.
-- HipRoll / HipYaw : panggul turun di sisi kaki yang mengayun / maju bersama kaki belakang yang menjangkau.
-- Narrow   : kaki merapat ke garis tengah badan saat berjalan (makin cepat makin rapat).
-- Lead     : true = punya kaki pemimpin (canter, gallop). Offset ditulis untuk pemimpin KANAN; pemimpin kiri dicerminkan
--            otomatis dan dipilih menurut arah belok (lihat Body.LeadTurn).
C.Gaits = {
	Walk = {   -- 4 ketukan: belakang-kiri, depan-kiri, belakang-kanan, depan-kanan; selalu 2-3 kaki menapak
		Stride = 6.5, RefSpeed = 6.5, Duty = 0.62, Offset = {HL = 0.00, FL = 0.25, HR = 0.50, FR = 0.75}, Reach = 0.50,
		SwingF = {{0, 0, 0, 0, 0, 0}, {0.16, 0.08, 8, 26, 34, 20}, {0.36, 0.52, 20, 49, 46, 24}, {0.56, 0.93, 20, 37, 26, 10}, {0.76, 1.1, 8, 12, 4, -3}, {0.9, 1.08, 2, 0, -6, -5}, {1, 1, 0, 0, 0, 0}},
		SwingH = {{0, 0, 0, 0, 0, 0}, {0.16, 0.03, 16, 13, 30, 20}, {0.36, 0.36, 34, 33, 42, 22}, {0.56, 0.76, 28, 29, 22, 8}, {0.76, 1.06, 10, 10, 0, -3}, {0.9, 1.07, 1, 1, -6, -5}, {1, 1, 0, 0, 0, 0}},
		Load = rad(9),
		Give = 1.0, Spring = 0, BreakOver = 0.24,   -- badan rata (naik-turun hanya dari Bob), tumit terangkat pelan
		Bob = 0.02, BobN = 2, BobShift = 0.10, Roll = rad(1.6), RollShift = 0.0, Pitch = rad(0.7), PitchShift = 0.15,
		HeadNod = rad(6), HeadN = 2, HeadShift = 0.37, NeckDown = rad(6), Spine = 0,   -- kepala terendah saat kaki depan di tengah menapak
		HipRoll = rad(3), HipRollShift = 0, HipYaw = rad(3.5), HipYawShift = 0.25, Narrow = rad(1.5),
	},
	Trot = {   -- 2 ketukan diagonal (depan-kiri + belakang-kanan, lalu depan-kanan + belakang-kiri), melayang singkat 2x
		Stride = 14.0, RefSpeed = 21, Duty = 0.38, Offset = {FL = 0.00, HR = 0.00, FR = 0.50, HL = 0.50}, Reach = 0.50,
		SwingF = {{0, 0, 0, 0, 0, 0}, {0.13, -0.07, 10, 38, 46, 25}, {0.32, 0.36, 28, 74, 66, 32}, {0.52, 0.9, 34, 72, 48, 20}, {0.72, 1.18, 20, 36, 18, 2}, {0.88, 1.16, 5, 4, -6, -5}, {1, 1, 0, 0, 0, 0}},
		SwingH = {{0, 0, 0, 0, 0, 0}, {0.13, -0.06, 18, 14, 40, 24}, {0.32, 0.24, 46, 44, 62, 32}, {0.52, 0.68, 46, 46, 44, 16}, {0.74, 1.1, 18, 20, 6, -2}, {0.89, 1.13, 3, 4, -6, -5}, {1, 1, 0, 0, 0, 0}},
		Load = rad(10),
		Give = 0.95, Spring = 0.20, StrideGrowLow = 1.0, StrideMin = 0.55,   -- trot pelan: langkah pendek, irama = walk cepat
		Bob = 0.30, BobN = 2, BobShift = 0.38, Roll = rad(1.0), RollShift = 0.0, Pitch = rad(0.6), PitchShift = 0.0,
		HeadNod = rad(1.5), HeadN = 2, HeadShift = 0.63, NeckDown = rad(3), Spine = 0,   -- kepala relatif stabil
		HipRoll = rad(2), HipRollShift = 0.40, HipYaw = rad(2.5), HipYawShift = -0.25, Narrow = rad(2.5),
	},
	Canter = {   -- 3 ketukan (pemimpin kanan): belakang-kiri -> diagonal (belakang-kanan + depan-kiri) -> depan-kanan, melayang
		Stride = 20.0, RefSpeed = 36, Duty = 0.26, Offset = {HL = 0.00, HR = 0.27, FL = 0.30, FR = 0.52}, Reach = 0.52,
		SwingF = {{0, 0, 0, 0, 0, 0}, {0.12, -0.12, 8, 40, 55, 28}, {0.32, 0.3, 28, 86, 72, 34}, {0.52, 0.86, 38, 85, 56, 24}, {0.73, 1.2, 24, 44, 24, 4}, {0.89, 1.18, 5, 5, -6, -6}, {1, 1, 0, 0, 0, 0}},
		SwingH = {{0, 0, 0, 0, 0, 0}, {0.12, -0.12, 20, 15, 48, 26}, {0.32, 0.18, 54, 50, 70, 34}, {0.52, 0.62, 58, 58, 50, 18}, {0.74, 1.08, 26, 28, 10, 0}, {0.89, 1.15, 4, 5, -6, -6}, {1, 1, 0, 0, 0, 0}},
		Load = rad(12),
		Give = 0.9, Spring = 0.22, Lead = true, StrideGrowLow = 1.2, StrideMin = 0.6,   -- irama nyambung dari trot
		Bob = 0.40, BobN = 1, BobShift = 0.39, Roll = rad(1.5), RollShift = 0.25, Pitch = rad(5.0), PitchShift = 0.75,
		HeadNod = rad(7), HeadN = 1, HeadShift = 0.90, NeckDown = rad(9), Narrow = rad(3), Spine = rad(9), SpineShift = 0.64,   -- ayunan & angguk besar
	},
	Gallop = {   -- 4 ketukan (pemimpin kanan): belakang-kiri, belakang-kanan, depan-kiri, depan-kanan, lalu melayang panjang
		Stride = 26.0, RefSpeed = 57, Duty = 0.20, Offset = {HL = 0.00, HR = 0.10, FL = 0.38, FR = 0.48}, Reach = 0.56,
		SwingF = {{0, 0, 0, 0, 0, 0}, {0.12, -0.17, 8, 46, 62, 30}, {0.32, 0.24, 30, 98, 80, 38}, {0.52, 0.82, 44, 100, 62, 26}, {0.73, 1.24, 28, 54, 28, 4}, {0.89, 1.24, 6, 6, -6, -6}, {1, 1, 0, 0, 0, 0}},
		SwingH = {{0, 0, 0, 0, 0, 0}, {0.12, -0.18, 22, 16, 55, 28}, {0.32, 0.14, 62, 56, 78, 36}, {0.52, 0.58, 70, 70, 56, 20}, {0.74, 1.08, 34, 36, 12, 0}, {0.89, 1.18, 5, 6, -6, -6}, {1, 1, 0, 0, 0, 0}},
		Load = rad(14),
		Give = 0.9, Spring = 0.25, Lead = true, StrideGrowLow = 0.9,   -- irama nyambung dari canter
		Bob = 0.50, BobN = 1, BobShift = 0.34, Roll = rad(1.0), RollShift = 0.25, Pitch = rad(5.0), PitchShift = 0.78,
		HeadNod = rad(8), HeadN = 1, HeadShift = 0.78, NeckDown = rad(24), Narrow = rad(4), Spine = rad(16), SpineShift = 0.59,   -- regang lalu kumpul
	},
}

-- ================================================================ IDLE (diam)
C.Idle = {
	BreathPeriod = 3.8,          -- detik satu tarikan napas
	BreathLift = 0.035,          -- dada naik-turun (stud)
	BreathPitch = rad(0.6),      -- badan ikut sedikit mengangguk saat bernapas
	HeadEvery = {5, 11},         -- jeda acak (detik) sebelum kepala bergerak lagi
	HeadHold = {2, 4.5},         -- lama menahan pose kepala
	HeadDown = rad(-24),         -- kepala menunduk (seperti mengendus tanah)
	HeadLook = rad(20),          -- menoleh kiri/kanan
	HeadSpeed = 2.2,             -- kecepatan pegas kepala
	EarEvery = {1.2, 4.5},       -- jeda acak kedutan telinga (tiap telinga sendiri)
	EarTwitch = rad(30),         -- besar kedutan
	EarTime = 0.35,              -- lama satu kedutan
	TailEvery = {3, 8},          -- jeda acak kibasan ekor
	TailSwish = rad(38),         -- besar kibasan (lewat fisika ekor BeastHairPhysics)
	TailTime = 0.9,
	RestEvery = {7, 14},         -- jeda acak sebelum memindahkan berat ke satu kaki belakang
	RestHold = {4, 8},           -- lama mengistirahatkan satu kaki belakang
	RestHock = rad(16),          -- hock kaki yang diistirahatkan menekuk
	RestFetlock = rad(30),       -- kuku kaki itu menjungkit (ujung kuku di tanah)
	RestHipDrop = rad(2.5),      -- pinggul sisi itu turun
	RestSpeed = 2.5,
}

-- ================================================================ GERAK SELURUH TUBUH
C.Body = {
	TurnLean = 0.010,            -- guling ke dalam belokan per (kecepatan x laju belok)
	TurnLeanMax = rad(9),
	TurnHead = 0.45,             -- kepala/leher menoleh duluan ke arah belokan (rad per rad/detik)
	TurnHeadMax = rad(24),
	TurnBend = 0.30,             -- badan ikut melengkung saat belok (bagian dari toleh kepala)
	AccelPitch = rad(0.18),      -- per (stud/detik^2): mempercepat -> badan condong maju & turun
	AccelPitchMax = rad(4),
	AccelLower = 0.006,          -- badan merendah saat mempercepat (stud per stud/detik^2)
	BrakeHeadUp = rad(0.30),     -- mengerem: kepala terangkat (per stud/detik^2)
	BrakeBrace = rad(0.35),      -- mengerem: kaki depan menahan ke depan
	BrakeMax = rad(10),
	SlopeMax = rad(32),          -- kemiringan badan maksimum mengikuti lereng/tangga
	SlopeSpeed = 7,              -- kecepatan mengikuti lereng
	GroundFit = 1,               -- kuku menapak tanah: badan depan/belakang naik-turun & kaki menekuk mengikuti tanah (0 = mati, 1 = penuh)
	IKMax = 1.4,                 -- tinggi maksimum badan naik / kaki menekuk untuk tanah lebih tinggi (stud)
	LiftDown = 1.0,              -- badan depan/belakang boleh turun sejauh ini supaya kuku yang menapak tetap di tanah (stud)
	StanceGive = 0.6,            -- cadangan Give kalau gaya jalan tidak menulis Give sendiri
	LeadTurn = 0.35,             -- laju belok (rad/detik) yang membuat kaki pemimpin canter/gallop pindah ke sisi dalam belokan
	LeadChange = 0.7,            -- detik berbelok ke arah lain sebelum kaki pemimpin berganti di udara (flying change)
	-- kehalusan langkah (supaya tidak patah-patah):
	BreakOver = 0.18,            -- akhir menapak: tumit kuku terangkat duluan, kuku pelan-pelan ikut sudut kaki selama bagian MENAPAK ini
	PreLand = 0.15,              -- akhir ayunan: kuku sudah mendatar sebelum menapak, selama bagian ayunan ini (0 = langsung)
	ContactRamp = 0.12,          -- awal & akhir menapak: kaki itu dihitung pelan-pelan oleh penyelesai kuku (bagian menapak)
	ContactSoft = 0.4,           -- seberapa ringan kuku yang baru menapak / hampir terangkat dihitung (stud, x skala kuda)
	NeutralFit = 1,              -- siklus kaki dipusatkan di sudut "kaki tegak" tiap kaki (diukur otomatis); 0 = berpusat di pose diam
}

-- ================================================================ PERFORMA (jarak dari kamera, stud)
C.LOD = {
	Full = 90,                   -- dekat: animasi penuh + IK kuku tiap frame
	Half = 220,                  -- sedang: tanpa IK, diperbarui tiap 2 frame
	Far = 420,                   -- jauh: diperbarui ~8x per detik; lebih jauh dari ini tidak dianimasikan
}

-- ================================================================ TALI KEKANG (ReplicatedStorage.SteedReins)
C.Reins = {
	Slack = {Idle = 0.020, Walk = 0.018, Trot = 0.010, Canter = 0.012, Gallop = 0.012},   -- kelebihan panjang tali (makin kecil makin kencang)
	Gather = 3,          -- seberapa cepat penunggang menyesuaikan panjang tali (per detik)
	TurnSlack = 0.025,   -- belok: sisi luar sekendur ini, sisi dalam kencang
	Spring = 260, Damp = 11,   -- ayunan tali
	Gap = 0.06,          -- jarak tali dari kulit leher (stud)
	Loop = 0.35,         -- ujung bebas menggantung di antara kedua tangan (stud)
	Grab = 7,            -- kecepatan tali berpindah dari gumba ke tangan & sebaliknya
}

-- ================================================================ PENUNGGANG
C.Rider = {
	Hip = {rad(25.8), 0, rad(77.3)},      -- pose duduk dasar {maju, putar, mengangkang}; kiri memakai tanda kebalikan sumbu Z
	Knee = {rad(-34.4), 0, rad(60.2)},
	Ankle = {rad(17.2), 0, rad(8.0)},
	-- Postur per gaya jalan (dicampur menurut bobot gaya jalan, jadi berganti halus):
	-- Lean   : badan condong ke depan (rad)          Rise  : panggul naik dari pelana = berdiri di sanggurdi (stud)
	-- Post   : trot "posting": naik-turun sekali per langkah, ikut pasangan kaki diagonal (stud)
	-- Absorb : pantulan badan kuda yang diredam kaki penunggang (0 = ikut penuh, 1 = melayang rata)
	-- Hip/Knee : tambahan tekukan pinggul (+ = maju) & lutut (- = menekuk)    Hands : tangan maju ke leher kuda (rad)
	Gaits = {
		Idle   = {Lean = rad(4),  Rise = 0,    Post = 0,    Absorb = 0,    Hip = 0,       Knee = 0,        Hands = 0},
		Walk   = {Lean = rad(3),  Rise = 0,    Post = 0,    Absorb = 0.1,  Hip = 0,       Knee = 0,        Hands = 0},         -- tegak
		Trot   = {Lean = rad(12), Rise = 0.05, Post = 0.45, Absorb = 0.35, Hip = rad(6),  Knee = rad(-6),  Hands = rad(6)},    -- sedikit berdiri
		Canter = {Lean = rad(15), Rise = 0.10, Post = 0,    Absorb = 0.45, Hip = rad(8),  Knee = rad(-8),  Hands = rad(10)},
		Gallop = {Lean = rad(34), Rise = 0.30, Post = 0,    Absorb = 0.70, Hip = rad(20), Knee = rad(-22), Hands = rad(24)},   -- condong ke depan
	},
	PostShift = 0.0,                      -- geser saat naik pada trot posting (bagian siklus)
}

-- ================================================================ MEMANGGIL, NAIK, TURUN (server & client)
-- Urutannya seperti kuda sungguhan: bersiul -> kuda datang melengkung sambil melambat (canter, trot, walk) dan berhenti
-- melintang dengan sisi KIRI di depan pemain -> pemain bertumpu di pelana, kaki kiri di sanggurdi, kaki kanan diayun
-- lewat atas pantat kuda, lalu duduk. Turun kebalikannya: kaki kanan diayun balik, merosot di sisi kiri, lutut meredam.
C.Call = {
	Whistle = 0.65,        -- detik bersiul sebelum kuda muncul
	Run = 40,              -- kecepatan datang (stud/detik)
	Brake = 30,            -- pengereman menjelang berhenti (stud/detik^2)
	Forward = 24, Side = 25,   -- titik muncul relatif tempat berhenti: ke depan & ke samping pemain (stud)
	Stand = 2.6,           -- jarak pemain dari garis tengah kuda saat berdiri di sampingnya
	Overlap = 0.12,        -- pemain mulai naik sekian detik sebelum kuda benar-benar diam
	LeaveAfter = 0.55,     -- setelah ditinggal kuda berdiri sekian detik, lalu berderap pergi
	LeaveRun = 30, LeaveAccel = 20, LeaveTime = 1.7,   -- kecepatan & lama perginya sebelum lenyap ke awan
}
-- Pose kunci gerakan naik & turun. t = bagian gerakan (0..1).
--   X   : jarak ke kiri garis tengah kuda (stud)     U : tinggi (0 = berdiri di tanah, 1 = duduk di pelana)
--   Z   : ke depan (+) / belakang (-)                Yaw : 0 = searah kuda, 90 = menghadap badan kuda
--   Sisanya sudut sendi (derajat). L/R = kiri/kanan. H = pinggul (HX maju, HZ mengangkang), K = lutut (+ = menekuk,
--   KZ = tungkai bawah tegak lagi saat mengangkang), A = pergelangan kaki, W = pinggang (+ = membungkuk),
--   S = bahu (SX ke depan, SZ ke dalam), E = siku.
C.Mount = {
	Time = 1.25,
	Keys = {
		{t = 0.00, X = 2.60, U = 0.00, Z = 0.0, Yaw = 90, LHX = 0, LHZ = 0, LK = 0, LKZ = 0, LA = 0, RHX = 0, RHZ = 0, RK = 0, RKZ = 0, RA = 0, W = 0, LSX = 10, LSZ = 0, LE = 10, RSX = 10, RSZ = 0, RE = 10},
		{t = 0.20, X = 2.30, U = -0.05, Z = 0.0, Yaw = 88, LHX = 52, LHZ = 0, LK = 74, LKZ = 0, LA = 22, RHX = 38, RHZ = 0, RK = 66, RKZ = 0, RA = 26, W = 20, LSX = 110, LSZ = 8, LE = 24, RSX = 104, RSZ = 8, RE = 24},
		{t = 0.42, X = 1.90, U = 0.42, Z = -0.1, Yaw = 86, LHX = 82, LHZ = 4, LK = 84, LKZ = 0, LA = 6, RHX = -12, RHZ = 4, RK = 10, RKZ = 0, RA = -28, W = 20, LSX = 92, LSZ = 8, LE = 40, RSX = 84, RSZ = 8, RE = 40},
		{t = 0.60, X = 1.45, U = 0.86, Z = -0.2, Yaw = 72, LHX = 26, LHZ = 8, LK = 22, LKZ = 4, LA = 6, RHX = -30, RHZ = 34, RK = 14, RKZ = 6, RA = -24, W = 34, LSX = 50, LSZ = 10, LE = 26, RSX = 44, RSZ = 10, RE = 26},
		{t = 0.80, X = 0.55, U = 1.16, Z = -0.2, Yaw = 26, LHX = 14, LHZ = 42, LK = 18, LKZ = 28, LA = 8, RHX = -16, RHZ = 94, RK = 20, RKZ = 24, RA = -10, W = 28, LSX = 44, LSZ = 26, LE = 24, RSX = 40, RSZ = 24, RE = 24},
		{t = 1.00, X = 0.00, U = 1.00, Z = 0.0, Yaw = 0, LHX = 25.8, LHZ = 77.3, LK = 34.4, LKZ = 60.2, LA = 17.2, RHX = 25.8, RHZ = 77.3, RK = 34.4, RKZ = 60.2, RA = 17.2, W = 4, LSX = 45.8, LSZ = 51.6, LE = 31.5, RSX = 45.8, RSZ = 51.6, RE = 31.5},
	},
}
C.Dismount = {
	Time = 1.05,           -- turun dari kuda yang diam
	Fast = 0.6,            -- melompat turun dari kuda yang masih berlari (misal langsung mau menyerang)
	Spot = 2.9,            -- jarak mendarat dari garis tengah kuda (stud)
	Keys = {
		{t = 0.00, X = 0.00, U = 1.00, Z = 0.0, Yaw = 0, LHX = 25.8, LHZ = 77.3, LK = 34.4, LKZ = 60.2, LA = 17.2, RHX = 25.8, RHZ = 77.3, RK = 34.4, RKZ = 60.2, RA = 17.2, W = 4, LSX = 45.8, LSZ = 51.6, LE = 31.5, RSX = 45.8, RSZ = 51.6, RE = 31.5},
		{t = 0.24, X = 0.30, U = 1.15, Z = -0.1, Yaw = 16, LHX = 12, LHZ = 46, LK = 16, LKZ = 30, LA = 8, RHX = -18, RHZ = 92, RK = 20, RKZ = 24, RA = -10, W = 32, LSX = 46, LSZ = 26, LE = 26, RSX = 42, RSZ = 24, RE = 26},
		{t = 0.46, X = 1.35, U = 0.92, Z = -0.2, Yaw = 62, LHX = 8, LHZ = 10, LK = 12, LKZ = 4, LA = 0, RHX = -26, RHZ = 36, RK = 12, RKZ = 6, RA = -22, W = 32, LSX = 60, LSZ = 10, LE = 36, RSX = 54, RSZ = 10, RE = 36},
		{t = 0.64, X = 2.05, U = 0.42, Z = -0.1, Yaw = 86, LHX = 6, LHZ = 2, LK = 14, LKZ = 0, LA = -22, RHX = 2, RHZ = 2, RK = 12, RKZ = 0, RA = -22, W = 12, LSX = 118, LSZ = 6, LE = 16, RSX = 114, RSZ = 6, RE = 16},
		{t = 0.80, X = 2.55, U = -0.08, Z = 0.0, Yaw = 86, LHX = 58, LHZ = 2, LK = 84, LKZ = 0, LA = 28, RHX = 54, RHZ = 2, RK = 80, RKZ = 0, RA = 28, W = 24, LSX = 62, LSZ = 4, LE = 30, RSX = 56, RSZ = 4, RE = 30},
		{t = 1.00, X = 2.90, U = 0.00, Z = 0.0, Yaw = 60, LHX = 0, LHZ = 0, LK = 0, LKZ = 0, LA = 0, RHX = 0, RHZ = 0, RK = 0, RKZ = 0, RA = 0, W = 0, LSX = 6, LSZ = 0, LE = 8, RSX = 6, RSZ = 0, RE = 8},
	},
}

-- ================================================================ SUARA (server & client, 3D di kuku, kepala, pelana)
-- Daftar Ids: angka = asset audio; {id, mulai, akhir} = satu potongan di dalam lembar suara (detik).
-- Empat lembar di bawah diracik dari rekaman kuda asli BigSoundBank.com (Joseph Sardin, lisensi CC0, bebas dipakai);
-- siulan, gema, dan nada rendah kuku dibuat sendiri. Salju: Pro Sound Effects. Air: suara bawaan Roblox.
local VOICE = "136411328348696"     -- SteedVoice: ringkik, panggilan halus, dengus, bibir, napas
local HOOF = "102356890445544"      -- SteedHoof: kuku di batu, tanah, kayu
local TACK = "86862276849788"      -- SteedTack: gemerincing, kain, duduk, mendarat, muncul, lenyap
local WHISTLE = "73230884988331"   -- SteedWhistle: siulan panggil
C.Sound = {
	Enabled = true,
	Volume = 0.9,                         -- volume keseluruhan
	MaxDistance = 110,                    -- derap terdengar sampai jarak ini (stud)
	PitchJitter = 0.06,                   -- variasi nada acak tiap ketukan
	Surfaces = {
		Stone = {Ids = {{HOOF, 0.1, 0.3}, {HOOF, 0.45, 0.65}, {HOOF, 0.8, 1}, {HOOF, 1.15, 1.35}, {HOOF, 1.5, 1.7}, {HOOF, 1.85, 2.05}}, Volume = 0.85, Pitch = 1.0},       -- batu, marmer, beton
		Earth = {Ids = {{HOOF, 2.2, 2.4}, {HOOF, 2.55, 2.75}, {HOOF, 2.9, 3.1}, {HOOF, 3.25, 3.45}, {HOOF, 3.6, 3.8}, {HOOF, 3.95, 4.15}}, Volume = 1.0, Pitch = 1.0},        -- tanah, rumput, pasir
		Snow  = {Ids = {9114127473, 9114127650, {9114127350, 0.11, 0.45}}, Volume = 0.9, Pitch = 1.0},
		Wood  = {Ids = {{HOOF, 4.3, 4.56}, {HOOF, 4.71, 4.97}, {HOOF, 5.12, 5.38}, {HOOF, 5.53, 5.79}, {HOOF, 5.94, 6.2}}, Volume = 0.95, Pitch = 1.0},         -- jembatan, dermaga
		Water = {Ids = {"rbxasset://sounds/impact_water.mp3"}, Volume = 0.45, Pitch = 1.5},
	},
	Gaits = {                             -- per gaya jalan: makin cepat makin keras & berat. Tack = gemerincing perlengkapan
		Walk = {Volume = 0.55, Pitch = 1.0, Tack = 0.35}, Trot = {Volume = 0.7, Pitch = 1.04, Tack = 0.7},
		Canter = {Volume = 0.85, Pitch = 0.97, Tack = 0.8}, Gallop = {Volume = 1.0, Pitch = 0.92, Tack = 0.85},
	},
	VoicePitch = {KudaEmas = 1.04, KudaNagaTinta = 0.9, KudaGiokBunga = 1.0},      -- nada suara tiap kuda (Naga Tinta lebih berat)
	Snort = {Ids = {{VOICE, 11.58, 12.24}, {VOICE, 12.39, 12.86}}, Volume = 0.6},                           -- sesudah berlari & saat melompat
	Idle = {Ids = {{VOICE, 11.58, 12.24}, {VOICE, 12.39, 12.86}, {VOICE, 13.01, 13.44}, {VOICE, 13.59, 14.06}}, Volume = 0.45, Every = {9, 22}},   -- saat diam
	Nicker = {Ids = {{VOICE, 6.57, 7.99}, {VOICE, 8.14, 9.76}, {VOICE, 9.91, 11.43}}, Volume = 0.5, Every = {30, 70}},      -- panggilan halus saat diam
	Neigh = {Ids = {{VOICE, 3.8, 4.82}, {VOICE, 4.97, 6.42}}, Volume = 0.95, OnMount = 1},     -- saat berdiri di dua kaki setelah dinaiki
	Tack = {Ids = {{TACK, 0.1, 0.567}, {TACK, 0.72, 1.187}, {TACK, 1.34, 1.807}}, Volume = 0.45, Leg = "FL"},           -- satu kali tiap langkah penuh
	Breath = {Ids = {{VOICE, 14.21, 14.58}, {VOICE, 14.73, 15.07}}, Volume = 0.35, Leg = "FR"},               -- napas seirama langkah, hanya saat gallop
	-- sekali bunyi saat memanggil, naik, turun (dimainkan server). Voice = ikut VoicePitch, At = detik jeda / bagian gerakan
	Events = {
		Whistle = {Ids = {WHISTLE}, Volume = 0.9, Distance = 260, At = 0.12},     -- pemain bersiul
		Appear  = {Ids = {{TACK, 4.51, 6.21}}, Volume = 0.6, Distance = 200},            -- kuda muncul dari awan
		Answer  = {Ids = {{VOICE, 0.1, 2}, {VOICE, 2.15, 3.65}}, Volume = 1.0, Distance = 260, Voice = true, At = 0.15},   -- ringkik menjawab
		Rustle  = {Ids = {{TACK, 1.96, 2.86}}, Volume = 0.45, Distance = 80, At = 0.05},   -- kain & gesper saat naik / turun
		Seat    = {Ids = {{TACK, 3.01, 3.61}}, Volume = 0.8, Distance = 100},             -- duduk di pelana
		Land    = {Ids = {{TACK, 3.76, 4.36}}, Volume = 0.8, Distance = 100, At = 0.74},   -- kaki pemain mendarat
		Goodbye = {Ids = {{VOICE, 6.57, 7.99}, {VOICE, 8.14, 9.76}, {VOICE, 9.91, 11.43}}, Volume = 0.6, Distance = 120, Voice = true, At = 0.1},   -- kuda pamit
		Vanish  = {Ids = {{TACK, 6.36, 8.06}}, Volume = 0.6, Distance = 200},            -- lenyap ke awan
	},
}

-- ================================================================ EFEK PARTIKEL (client)
C.FX = {
	Enabled = true,
	Distance = 140,                       -- efek & suara hanya untuk kuda sedekat ini dari kamera (stud)
	Burst = {                             -- per kuku menapak: jumlah partikel debu, gumpal awan, cipratan air
		Walk = {Dust = 0, Cloud = 1, Splash = 3}, Trot = {Dust = 4, Cloud = 2, Splash = 5},
		Canter = {Dust = 6, Cloud = 2, Splash = 7}, Gallop = {Dust = 9, Cloud = 3, Splash = 9},
	},
	Dusty = {Earth = 1, Snow = 1.2, Stone = 0.35, Wood = 0.3},   -- seberapa berdebu tiap permukaan
	Cloud = {Rate = 4, RunRate = 18, Color = Color3.fromRGB(214, 232, 255), Transparency = 0.45},   -- awan tipis di kuku (agak biru supaya terlihat di lantai putih)
	Aura = {Enabled = true, Rate = 7, Color = Color3.fromRGB(200, 232, 255), Color2 = Color3.fromRGB(255, 236, 190)},   -- aura qi
}

-- ================================================================ LOMPAT (seperti kuda show jumping)
-- Lompatnya tetap lompat Humanoid biasa (Space / tombol lompat); di sini hanya pose kuda & penunggang selama di udara.
-- Fase lompat 0..1 dihitung dari kecepatan naik/turun: 0 = tolakan, 0.5 = puncak, 1 = siap mendarat.
-- Keys = pose kunci sepanjang fase (dicampur halus di antaranya). Sudut dalam DERAJAT, relatif terhadap badan kuda:
--   Pitch : badan (+ = kepala naik).   Neck : leher & kepala menjulur turun ke depan (+) atau naik (-).
--   F = kaki depan    {skapula, humerus, siku, lutut, fetlock, kuku}  : + = ke depan; lutut - = melipat ke belakang.
--   H = kaki belakang {pelvis, femur, stifle, hock, fetlock, kuku}     : femur + = ke depan; stifle - & hock + = melipat.
--   Penunggang: Lean = condong ke depan terhadap tanah, Rise = panggul naik dari pelana (stud), Hands = tangan maju
--   ke leher kuda, Hip/Knee = tambahan tekukan pinggul & lutut  -> posisi lompat (berdiri di sanggurdi, tangan di leher).
C.Jump = {
	Enabled = true,
	AirHeight = 0.9,       -- dianggap melayang kalau telapak kuku (akar kuda) lebih tinggi dari ini di atas tanah (stud)
	LandHeight = 0.45,     -- mendarat lagi kalau di bawah ini sambil turun
	TakeoffSpeed = 15,     -- kecepatan naik (stud/detik) yang dihitung melompat, bukan sekadar jatuh dari tepi
	FallDelay = 0.18,      -- jatuh tanpa melompat (turun tangga/tebing): pose lompat baru dipakai setelah melayang selama ini
	RefSpeed = 59,         -- kecepatan lompat normal (JumpHeight 9 di game ini = 59 stud/detik); dipakai saat jatuh tanpa melompat
	BlendIn = 0.06,        -- detik masuk ke pose lompat
	BlendOut = 0.22,       -- detik kembali ke gaya jalan setelah mendarat
	PivotLift = 0.9,       -- tolakan: badan berputar di sekitar pinggul (depan terangkat dulu); mendarat: di sekitar kaki depan
	LandSquat = 0.35,      -- badan merendah sesaat waktu mendarat (stud)
	LandTime = 0.3,        -- lama meredam pendaratan (detik)
	LeadReach = 8,         -- kaki depan pemimpin menjulur lebih jauh saat turun; kaki depan satunya menapak duluan (derajat)
	SnortChance = 0.35,    -- peluang dengus saat menolak
	LandBoost = 1.6,       -- derap & debu pendaratan lebih berat dari derap gallop
	Keys = {
		{At = 0.00, Pitch = 22, Neck = -6, F = {12, 30, 40, -115, -40, -20}, H = {-8, -46, 10, -10, 15, 10},
			Lean = 40, Rise = 0.3, Hands = 30, Hip = 22, Knee = -28},    -- tolakan: depan naik, kaki depan terlipat, belakang mendorong
		{At = 0.22, Pitch = 12, Neck = 8, F = {14, 34, 44, -140, -55, -25}, H = {-8, -60, 18, -18, 10, 12},
			Lean = 48, Rise = 0.45, Hands = 40, Hip = 28, Knee = -34},   -- naik: kaki depan terlipat rapat, kaki belakang terjulur ke belakang
		{At = 0.50, Pitch = 0, Neck = 20, F = {14, 34, 44, -145, -55, -25}, H = {6, 10, -45, 70, -30, -15},
			Lean = 50, Rise = 0.5, Hands = 42, Hip = 30, Knee = -36},    -- puncak: leher menjulur turun (bascule), kaki belakang mulai melipat
		{At = 0.78, Pitch = -10, Neck = 14, F = {8, 26, 16, -35, -8, -5}, H = {10, 30, -60, 95, -40, -20},
			Lean = 40, Rise = 0.4, Hands = 36, Hip = 26, Knee = -32},    -- turun: kaki depan membuka, kaki belakang terlipat di bawah perut
		{At = 1.00, Pitch = -14, Neck = 2, F = {4, 28, 2, 0, 12, 5}, H = {10, 34, -50, 80, -30, -15},
			Lean = 22, Rise = 0.2, Hands = 26, Hip = 20, Knee = -30},    -- mendarat: kaki depan lurus menjangkau tanah, kepala naik
	},
}

-- ================================================================ BERDIRI DI DUA KAKI (begitu pemain duduk setelah memanggil kuda)
-- Pose dicocokkan dengan foto kuda berdiri (Muybridge): pinggul merendah, hock menekuk di bawah badan, lengan bawah depan
-- mendatar dengan tulang kaki tergantung, leher melengkung. Hanya gaya: pemain bisa langsung jalan dan gerakannya terpotong halus.
-- Kolom Keys sama dengan C.Jump (sudut derajat, relatif terhadap badan kuda).
C.Rear = {
	Enabled = true,
	Time = 1.55,           -- lama (detik)
	Cancel = 0.22,         -- detik memudar kalau pemain mulai jalan
	Land = 0.90,           -- bagian gerakan saat kaki depan kembali menapak (derap & debu)
	Down = 4,              -- badan boleh turun sejauh ini (stud) supaya kuku belakang tetap menapak
	Paw = 16, PawTimes = 2, -- kaki depan menggapai bergantian (derajat, berapa kali)
	Keys = {
		{At = 0.00, Pitch = 0, Neck = 0, F = {0, 0, 0, 0, 0, 0}, H = {0, 0, 0, 0, 0, 0}, Lean = 4, Rise = 0, Hands = 0, Hip = 0, Knee = 0},
		{At = 0.12, Pitch = -4, Neck = 12, F = {0, 4, 4, -8, 0, 0}, H = {0, 10, -20, 20, 0, -6}, Lean = 8, Rise = 0, Hands = 6, Hip = 2, Knee = -4},    -- menunduk, mengumpulkan tenaga
		{At = 0.36, Pitch = 40, Neck = 2, F = {6, 14, 26, -86, -44, -20}, H = {-4, -26, -34, 36, 0, -12}, Lean = 14, Rise = 0.1, Hands = 26, Hip = 14, Knee = -14},
		{At = 0.54, Pitch = 50, Neck = 8, F = {8, 18, 26, -78, -36, -16}, H = {-6, -36, -30, 32, 0, -10}, Lean = 12, Rise = 0.15, Hands = 32, Hip = 16, Knee = -16},   -- puncak
		{At = 0.74, Pitch = 32, Neck = 6, F = {6, 20, 14, -42, -16, -6}, H = {-4, -20, -32, 34, 0, -10}, Lean = 14, Rise = 0.1, Hands = 24, Hip = 12, Knee = -12},
		{At = 0.90, Pitch = -3, Neck = 14, F = {0, 2, 0, 0, 4, 0}, H = {0, 6, -12, 12, 0, -3}, Lean = 10, Rise = 0, Hands = 10, Hip = 3, Knee = -5},   -- mendarat, meredam
		{At = 1.00, Pitch = 0, Neck = 0, F = {0, 0, 0, 0, 0, 0}, H = {0, 0, 0, 0, 0, 0}, Lean = 4, Rise = 0, Hands = 0, Hip = 0, Knee = 0},
	},
}

-- ================================================================ PILIHAN KUDA (server & client)
-- Id = nama Model di ReplicatedStorage.SteedHorses. Semua kuda memakai nama tulang yang sama, jadi animasinya bersama.
-- Pemain memilih lewat menu (StarterPlayerScripts.SteedMenu); pilihannya disimpan oleh SteedArmor.
C.Horses = {
	Default = "KudaEmas",
	MenuKey = Enum.KeyCode.N,             -- PC: buka/tutup menu kuda
	List = {
		{Id = "KudaEmas", Name = "Golden Steed"},
		{Id = "KudaNagaTinta", Name = "Ink Dragon"},
		{Id = "KudaGiokBunga", Name = "Jade Blossom"},
	},
}

-- ================================================================ ARMOR KUDA (server & client)
-- Model armor ada di ReplicatedStorage.SteedArmorSets dengan nama "<Id set>_<Id kuda>" (misal SisikNaga_KudaEmas), karena
-- tiap armor dibentuk pas ke badan tiap kuda. MeshPart-nya di-skin ke tulang kuda yang sama, jadi ikut setiap gerakan.
C.Armor = {
	DataStore = "SteedArmor_v1",          -- DataStore pilihan & kepemilikan armor (terpisah dari data utama game)
	Default = "Mingguang",                -- set yang dipasang tombol armor kalau pemain belum pernah memilih
	Sets = {                              -- Free = true: dimiliki semua pemain; tanpa Free: harus lewat SteedArmor.grant
		{Id = "Mingguang", Name = "Radiant Mirror", Free = true},
		{Id = "SisikNaga", Name = "Dragon Scale", Free = true},
		{Id = "PhoenixAwan", Name = "Cloud Phoenix", Free = true},
	},
	Cooldown = 1.0,                       -- detik jeda antar pakai/lepas (anti spam)
	Key = Enum.KeyCode.J,                 -- PC: pakai/lepas (G/B/F/Q/R/Z/X/C/V/H/U/M sudah dipakai jurus & meditasi di QiClient)
	SoundOn = {9116685061, 0.7, 1.15},    -- {id, volume, nada}: denting logam saat dipakai (Pro Sound Effects)
	SoundOff = {9116672675, 0.7, 1.0},    -- logam dilepas (Pro Sound Effects)
	Chime = {108306323478967, 0.45, 1.7}, -- denting qi
	Fx = {Count = 30, Color = Color3.fromRGB(190, 240, 210), Color2 = Color3.fromRGB(255, 226, 150), Light = 3, Time = 0.6},
	Stats = false,                       -- murni kosmetik (pilihan Will); tidak menyentuh CombatCore
}

return C
