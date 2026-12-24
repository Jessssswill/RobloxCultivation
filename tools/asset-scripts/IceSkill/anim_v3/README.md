# Ice Lotus v3: animasi lewat IK di Blender
- `keys.py` = koreografi (posisi pinggul, kaki, tangan, arah bilah). Ini yang diedit.
- `rig.py` = rig R15 (offset sendi dari Studio) + IK + sudut pedang di genggaman (GRIP). `anim.py` = interpolasi + smoothing. `old.py` = v2 buat pembanding.
- `kneel.py` = manjangin fase berlutut waktu ekspor (2,5 detik). `keys.py` sendiri tetap 1,05 detik karena preview Blender manjangin sendiri. Kalau angkanya diganti, `EVENTS` + `CLIP.dur` di `IceLotus.lua` ikut diganti.
- Cek angka: `blender -b --factory-startup -P render.py -- <out> check`
- Pose: `... render.py -- <out> poses 1.0,2.1,3.2,4.1` (env `NICE=1` = EEVEE, `SHEET=file.png`)
- Video: `... render.py -- <frames> video 0 41` (bagi rentang 0-163 ke maksimal 4 proses), lalu `encode.py -- <frames> out.mp4`
- Buka di Blender: `... render.py -- <tmp> blend <file.blend>` (keyframe 60 fps + marker tiap beat). Edit gerakan tetap di `keys.py`, bukan di .blend.
- Ekspor: `blender -b --factory-startup -P export.py` -> `luau/ReplicatedStorage/IceLotusAnim.lua` (30 fps, dipakai SwordCombo + IceLotusClient).
