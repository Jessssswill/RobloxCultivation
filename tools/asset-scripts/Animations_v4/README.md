# Combo pedang v4 (2026-11-04)

Kode game ada di GitHub, branch `claude/project-thread-4vlh1t`:
- `luau/ReplicatedStorage/SwordCombo.lua`: combo 4 hit, sekarang bisa sambil jalan (kaki ikut animasi jalan, badan atas yang nebas), sambungan antar hit nyambung dari pose terakhir, ayunan lewat "breakdown key" biar melengkung.
- `luau/dalam_model/SwordWeapon/WeaponCombo.client.lua`: pas nebas jalan tetap jalan (60% speed, finisher 30%).
- `luau/ReplicatedStorage/SwordFX.lua`: tier kualitas VFX (HP / grafik rendah = tier 1), efek pemain lain 1 tier di bawah dan hilang di atas 140 stud, batas jumlah part per 0,25 detik. Atribut player `FXQuality` (1-3) buat menu setting nanti.
- `luau/StarterPlayerScripts/SwordComboRemote.client.lua`: karakter yang jauh (>160 stud) nggak dianimasiin.

Belum dipasang di Studio (laptop offline waktu dikerjain). Cara pasang: ganti Source 4 script itu lewat Studio MCP, playtest, baru Ctrl+S.

Preview: `Combo v4 preview.mp4` / `.gif` di folder ini. Mannequin kayu di Blender, gerakan dihitung pakai rumus yang sama dengan SwordCombo (`sim.py`), jadi mirip tapi bukan rekaman Studio. Jalan ulang:
`python render_preview.py SwordCombo_v3.lua SwordCombo.lua frames` (bpy 5.2.2), lalu `python compose.py frames out` + ffmpeg.

## Gaya per pedang (2026-11-04)
Sumber gerakan: `moves.py` (+ `base_clips.json` buat 4 tebasan dasar). Jalankan `python moves.py > styles.lua`, lalu tempel isinya
gantiin blok `SwordCombo.STYLES ... ELEMENT_STYLE` di `SwordCombo.lua`. `check.py` ngecek ujung pedang pas kena (nggak nembus tanah).
- Spirit (Thunder) = Lightning: 5 hit cepat, finisher X-cut 2 kali kena.
- Sky (Ice) = Moon: diagonal, backhand, putaran 360 (Cloud Sweep), tusukan.
- Lotus Jian (Lotus) = Lotus: rising, pirouette, diagonal, lompat tebas ringan (Falling Petal).
- Dragon Jade Blade (Jade) = Dragon: lambat berat, putaran rendah (Dragon Tail), lompat tebas (Dragon Descends).
- Iron Dao (Fire) = Blaze: bacok atas, muter kepala (chan tou), rising, putar-lompat-bacok.
Ganti gaya manual: atribut Tool `ComboStyle` = Moon/Lightning/Lotus/Dragon/Blaze.
