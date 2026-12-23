# Basic attack pedang es, gerakan baru (preview Blender, belum masuk Roblox)
v2 ala donghua: tebas turun, sabet naik, putar 360 sambil lompat, tusuk. Ancang-ancang pendek, tebasan 5-6 frame, pose ditahan. (v1 ada di git.) Rig dan IK dari `../IceSkill/anim_v3/rig.py`.
- `keys.py` = koreografi, ini yang diedit. Kaki ditulis di koordinat dunia (telapak yang napak nggak geser), tangan kiri dihitung dari bahu kiri.
- `bake.py` = kurva + smoothing. Mata pedang otomatis ngikutin arah ayunan. `old.py` = combo yang sekarang ada di game, buat pembanding.
- Cek angka: `blender -b --factory-startup -P render.py -- <out> check`
- Pose: `... render.py -- <out> sheet 0.3,0.72,1.28,1.86 main,side` (`NICE=1` = EEVEE)
- Video: `... render.py -- <frames> frames 0 88` dan `88 178` (maksimal 2 proses), lalu `encode.py -- <frames> out.mp4`
- Video besar versi baru aja: `... render.py -- <frames> solo`. Pakai `NICE=1` buat video, jejak bilah cuma kelihatan di EEVEE.
- Buka di Blender: `... render.py -- <tmp> blend <file.blend>`
## Efek es
- `tex.py` = tekstur bikinan sendiri (`ROBLOX/VFX/BasicAttack/tex/`): `slash_ice` dan `thrust_ice` isinya 4 baris (utuh, retak, pecah, serpihan), `frost_sweep` = cincin jarum beku.
- `fx.py` = efeknya: lembar es per tebasan (mesh tetap dari jalur bilah, melengkung kayak mangkuk biar kebuka ke kamera belakang), garis + bintang kecil di titik kena, serpihan kristal, embun di kaki, kilau bilah sebelum tusuk, duri es + cincin beku + jalur kristal di tusukan. Sisanya pakai tekstur dan kristal dari `VFX/IceSkill/roblox_pack` (udah ada di Roblox). `TIER=1/2/3` = Rendah/Sedang/Tinggi.
- Cek gambar: `NICE=1 ... render.py -- <out> fxsheet 21,25,54,89,129 main,side` (nomor frame yang diputar, termasuk hit-stop)
- Video: `NICE=1 VIEW=main ... render.py -- <frames> fx`, sekali lagi `VIEW=side` ke folder lain, lalu `encode.py -- <main> out.mp4 <side>`
- Lihat langsung di Blender: `ROBLOX/VFX/BasicAttack/buka_basic_attack.bat`
- Boneka latihan, lantai, dan warna latar cuma buat preview.

Kontak: 0.30 / 0.72 / 1.28 / 1.86 detik (dihitung dari klik pertama, kalau klik terus). Tiap pukulan kena 1 kali.
## Penutup kalau pemain berhenti klik
`END` di `keys.py`, dipilih pakai `END=1/2/3` di depan perintah `render.py` (check, fxsheet, fx, live). Sampai titik potong (`CHAIN`) gerakannya salinan persis combo penuh, habis itu baru titik kunci penutup. Berhenti di tempat, balik ke pose siaga, dan boleh dipotong klik berikutnya.
1. habis tebas turun (0,70 dtk): kibas salju dari bilah. 2. habis sabet naik (0,74 dtk): bilah muter sekali di samping badan. 3. habis putaran (1,0 dtk): bilah tegak di depan wajah. Pukulan 4 udah punya penutup sendiri.
`join.py` = gabungin beberapa folder frame jadi satu video.

## Ke Roblox
`blender -b --factory-startup --python-exit-code 1 -P export.py` nulis `luau/ReplicatedStorage/IceComboAnim.lua` (gerakan 60 fps, titik efek, ukuran mesh; bagian pembacanya di `reader.lua`) dan `VFX/BasicAttack/IceSlash_Pack.fbx` (33 mesh: langkah sabit, tahap pecah, tombak). Efeknya dimainin `IceComboFX.lua`.
Boneka Blender pinggulnya 2,193 stud dari lantai. Avatar yang kakinya beda panjang disesuaiin sendiri (`SwordCombo.LegScale`): turunnya pinggul, langkah maju, dan tinggi sabit.
Nambah script ke `ice.project.json` waktu Rojo lagi nyambung bikin salinan kedua di Studio, bukan nimpa. Cek dobel habis itu.
Mesh bertekstur di Roblox jangan pakai `Transparency` 0: bagian transparan teksturnya diabaikan dan mesh jadi papan biru. Paling kecil 0.02.
Cahaya sabit dan tombak: tiap mesh di `IceSlashAssets` punya SurfaceAppearance `Glow` (tekstur yang sama dipakai sebagai peta cahaya, EmissiveStrength 4). Ini cuma ada di place, nggak ada di repo: kalau mesh diimpor ulang, pasang lagi.
Aturan dari will 24 Des: basic attack nggak ada es di tanah. Tes efek di hutan dengan kamera main (10,6 stud, FOV 78), bukan di lantai kota: tusukan sejajar arah pandang, jadi yang kebaca cuma yang mekar ke samping dan atas.

## Serangan sambil lari
Diatur di gaya Moon di `SwordCombo.lua`, nggak perlu bake ulang:
- `plant = {dari, sampai}`: kaki cuma ngikutin gerakan pukulan di rentang itu, sisanya kaki tetap lari.
- `pace = {{detik, bagian}...}`: kecepatan lari selama pukulan (1 = penuh). Kecilin kalau pemain jadi terlalu gampang mukul sambil kabur.
- `dash = {dari, sampai, kali}`: terjangan tusukan pas lari, berhenti sendiri di depan musuh.
- `SwordCombo.Lean` = geseran dada waktu lari, dipakai `IceComboFX` biar sabit tetap nempel di bilah.
Percikan yang terbang (`VelocityParallel`) jalannya searah LEBAR gambar, jadi Squash harus negatif. Kalau positif jadi balok putih melintang.
Tekstur `Glow` telat masuk di awal sesi dan mesh jadi papan putih. Makanya sabit baru digambar setelah teksturnya kedownload, dan baru menyala setelah sekitar 10 detik. Sebelum itu tampil versi polos.
