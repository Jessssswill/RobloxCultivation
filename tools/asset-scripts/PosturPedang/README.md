# Postur pegang pedang (preview Blender; nomor 2 udah masuk game buat Ice dan Lotus)
Diam, jalan (17 stud/dtk), lari (28 stud/dtk). Pakai rig, boneka, dan pedang v10 dari `../IceCombo`.
- `postur.py` = semua postur ada di tabel `STYLE`. 0 = kira-kira yang sekarang di game (dari angka `WeaponLife`), 1 = bilah rendah ke samping, 2 = bilah tegak di balik lengan, 3 = bilah di bahu.
- Cek angka (bilah kena tanah atau badan, tangan nyampe): `blender -b --factory-startup -P postur.py -- <out> check`
- Gambar: `NICE=1 ... postur.py -- <out> sheet front,cam`
- Video: `NICE=1 ... postur.py -- <frames> frames 1,2` lalu `join.py -- <frames> 1 out.mp4`. Satu proses aja kalau EEVEE: dua barengan jadi 7x lebih lambat. Tanpa `NICE=1` = render cepat buat ngecek gerak.
- Hasil + referensi Pinterest: `ROBLOX/VFX/PosturPedang/` (`pilih_postur.html`). Referensinya jangan masuk repo atau game.
- Bilah 4,75 stud dari genggaman, jadi waktu diturunin paling miring sekitar 25 derajat dari datar. Lebih curam dari itu nembus tanah.
- Kaki di sini cuma contoh, di game pakai animasi jalan dan lari yang udah ada.
