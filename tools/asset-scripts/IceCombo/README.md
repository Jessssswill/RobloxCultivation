# Basic attack pedang es, gerakan baru (preview Blender, belum masuk Roblox)
v2 ala donghua: tebas turun, sabet naik, putar 360 sambil lompat, tusuk. Ancang-ancang pendek, tebasan 5-6 frame, pose ditahan. (v1 ada di git.) Rig dan IK dari `../IceSkill/anim_v3/rig.py`.
- `keys.py` = koreografi, ini yang diedit. Kaki ditulis di koordinat dunia (telapak yang napak nggak geser), tangan kiri dihitung dari bahu kiri.
- `bake.py` = kurva + smoothing. Mata pedang otomatis ngikutin arah ayunan. `old.py` = combo yang sekarang ada di game, buat pembanding.
- Cek angka: `blender -b --factory-startup -P render.py -- <out> check`
- Pose: `... render.py -- <out> sheet 0.3,0.72,1.28,1.86 main,side` (`NICE=1` = EEVEE)
- Video: `... render.py -- <frames> frames 0 88` dan `88 178` (maksimal 2 proses), lalu `encode.py -- <frames> out.mp4`
- Video besar versi baru aja: `... render.py -- <frames> solo`. Pakai `NICE=1` buat video, jejak bilah cuma kelihatan di EEVEE.
- Buka di Blender: `... render.py -- <tmp> blend <file.blend>`
Kontak: 0.30 / 0.72 / 1.28 / 1.86 detik (dihitung dari klik pertama, kalau klik terus). Tiap pukulan kena 1 kali.
Belum ada: akhiran per pukulan kalau pemain berhenti di tengah combo, versi sambil jalan, ekspor ke Lua.
