# Sistem cutscene (roblox-ts)
- PR #1 (player + Prolog greybox) MERGED 2026-11-04. Kode di src/shared|client|server/cutscene. Tes: Play, tunggu, chat `!cs 1`, atau Server: `game.ReplicatedStorage.CutsceneRemote:FireClient(player, "play", "c01_prolog")`.
- PR #4 (branch cutscene-finishing): update 3 (tebasan raksasa gaya donghua, retakan petir, pelat tanah 3D) + update 4 (adegan jepit dua jari).
- 2026-11-10 will: "cutscene nanti aja, karena kita bakal cari reference dlu". JANGAN lanjut sebelum will bawa referensi. Cutscene 2, 4, 5 nunggu Desa Shiqiao; 3, 6, 7, 8 belum mulai.
- Aturan gaya will: nggak ada coretan tinta hitam di cutscene, retakan = celah petir yang bocorin cahaya (inti putih, glow oranye-emas, sinar, pecahan kaca), bukan batang.
- Musik: instrumental Tiongkok (Cezame), nggak boleh lagu Inggris/vokal. Cek SFX Creator Store (creator + durasi) sebelum dipakai: "wind" pernah ternyata lagu 4:51.
- Animasi: spring per sendi + layer hidup. Pose ditulis ke AnimationConstraint.Transform (lihat teknis-studio.md).

## Temuan review 2026-11-10 (BELUM dibenerin)
- Jubah putih Bai jadi gumpalan putih tiap aura nyala (33.3-34.5, 46.2-47.6).
- Sayap kristal kebaca kayak papan krem datar dari dekat, halo berduri dari jauh.
- Wide shot nunjukin pinggiran kotak panel langit; artefak elips abu di ~35.6; fade putih bikin letterbox abu.
- Tebasan, rift, pecahan kaca OK. Close-up muka Bai bagus.
- Jepit 13a: tangan giok kebaca kayak tabung pucat, jari nggak jelas, torso hitam sosoknya menuhin frame. Butuh angle/backdrop lain dari shot referensi.
- Spam console "Asset type does not match requested type" (id 9126229255, 9126099928, 9114858583, 125132253621935, 134397657804669, dst.), sumber belum dilacak.
