# Cek aturan script combat (23 Des 2026)

Dari agen `pengecek-aturan`. Nomor 1-5 udah dibuka lagi di kodenya. Yang udah dibenerin ditandai BERES.

1. **Data pemain bisa ketimpa kosong: BERES di kode, 23 Des** (`CombatCore.lua`, `CombatServer.server.lua`). Data yang gagal dimuat nggak pernah disimpan. Di server asli muatnya dicoba 4x, kalau tetap gagal pemain dikeluarin dengan pesan suruh masuk lagi. Di Studio tetap bisa main, tapi nggak nyimpen. Simpan pakai `UpdateAsync` + coba ulang, dan server nunggu simpan kelar sebelum mati (maks 25 detik).
   - Dites: 9 skenario pakai DataStore palsu, plus Play di Studio (muat gagal karena akses API Studio mati, pemain tetap bisa main). Belum dites lawan DataStore asli.
   - Belum ada: kunci sesi (satu pemain cuma boleh dipegang satu server). Tanpa itu, pindah server cepat masih bisa balikin progres beberapa menit. Kerjain sebelum ada trade atau item berharga.
2. **Auman naga Skyrim** (`CombatCore.lua:1356, 1360`, dipakai di 1405, 1450, 1949). Wajib diganti sebelum rilis. `ROAR_ID = ""` balik ke suara bawaan Roblox.
3. **Jejak tebasan basic attack = lempengan Neon** (`SwordFX.lua:406-425`). Pedang es BERES 24 Des (pakai mesh bertekstur, `IceComboFX.lua`). Pedang lain masih lempengan Neon, diganti pas gerakannya dirombak.
4. **Skill Z/X/G tanpa tier HP dan banyak Neon** (`WeaponSkillClient.client.lua:70`, `CombatCore.lua:103`).
5. **Cahaya bisa ketinggalan redup: BERES 23 Des** (`IceLotusClient.client.lua`, `domainOn` / `domainOff`). Bug-nya beneran ada: kalau skill V kedua mulai pas cahaya skill pertama lagi dibalikin (detik 6,95 sampai 7,95), nilai setengah redup kesimpan sebagai nilai asli. Di `DemonRealm` brightness nyangkut di 0,246, harusnya 0,8. Di zona yang dipegang `ZonaLookV3` (hutan, desa, sekte) cahayanya pulih sendiri, jadi yang kena cuma tempat kayak `DemonRealm` dan `TrialArena`. Sekarang nilai asli disimpan sampai cahaya selesai balik.
   - Dites di Play: satu cast, cast kedua di detik 3 / 7,05 / 7,6, tiga cast beruntun, tanpa Atmosphere, dan di hutan pakai tombol V. Semua balik ke nilai awal. Pemain kedua masih tiruan (badan kembaran di satu client), belum dites pakai dua pemain asli.

Perlu dicek di Studio / Creator Store (laporan agen, belum dicek ulang):
- Asal dan lisensi `InkM1Assets` (`SwordFX.lua:2-3, 82-83, 286-291`).
- Pembuat ID suara `107073250463751`, `108306323478967`, `9048840285` (`SwordServer.server.lua`) dan `131557850414701` (`DemonFormServer.server.lua:66`).
- Pose lengan monster R15 lewat `Attachment0.CFrame` (`MonsterAI*.server.lua`): beneran gerak atau nggak.

Bersih: nggak ada `require(angka)`, `loadstring`, `HttpService`, secret, atau kode Robux/gacha di `luau/`.

Ketemu pas tes Play 23 Des:
- `StarterPack.QiSword.HitServer` gagal jalan gara-gara sisa tanda di baris 29: **BERES 23 Des** (di Studio; script di dalam Tool, belum ada salinannya di repo). Damage nggak dobel: 7 ayunan di Play = 7 kali damage (15/15/15/35, sekali 23 karena crit).

Ketemu pas ngerjain nomor 5, dicatat aja, belum dikerjain:
- `Workspace` punya dua model `DemonRealm`, masing-masing 2.493 part di posisi yang sama. Kemungkinan dobel, tanya map designer sebelum ada yang dihapus.
- Dari baca kode, belum dites: kalau pemain pindah zona pas skill V orang lain lagi jalan, cahaya bisa balik ke zona lama (`ZoneLighting` cuma nulis sekali pas ganti zona).
