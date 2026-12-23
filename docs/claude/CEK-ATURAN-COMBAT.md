# Cek aturan script combat (23 Des 2026)

Dari agen `pengecek-aturan`. Nomor 1-5 udah dibuka lagi di kodenya. Yang udah dibenerin ditandai BERES.

1. **Data pemain bisa ketimpa kosong: BERES di kode, 23 Des** (`CombatCore.lua`, `CombatServer.server.lua`). Data yang gagal dimuat nggak pernah disimpan. Di server asli muatnya dicoba 4x, kalau tetap gagal pemain dikeluarin dengan pesan suruh masuk lagi. Di Studio tetap bisa main, tapi nggak nyimpen. Simpan pakai `UpdateAsync` + coba ulang, dan server nunggu simpan kelar sebelum mati (maks 25 detik).
   - Dites: 9 skenario pakai DataStore palsu, plus Play di Studio (muat gagal karena akses API Studio mati, pemain tetap bisa main). Belum dites lawan DataStore asli.
   - Belum ada: kunci sesi (satu pemain cuma boleh dipegang satu server). Tanpa itu, pindah server cepat masih bisa balikin progres beberapa menit. Kerjain sebelum ada trade atau item berharga.
2. **Auman naga Skyrim** (`CombatCore.lua:1356, 1360`, dipakai di 1405, 1450, 1949). Wajib diganti sebelum rilis. `ROAR_ID = ""` balik ke suara bawaan Roblox.
3. **Jejak tebasan basic attack = lempengan Neon** (`SwordFX.lua:406-425`). Kerjain bareng efek combo baru.
4. **Skill Z/X/G tanpa tier HP dan banyak Neon** (`WeaponSkillClient.client.lua:70`, `CombatCore.lua:103`).
5. **Cahaya bisa ketinggalan redup** (`IceLotusClient.client.lua:384-393, 429-444`) kalau dua pemain es cast beruntun dalam 1 detik. Dari baca kode.

Perlu dicek di Studio / Creator Store (laporan agen, belum dicek ulang):
- Asal dan lisensi `InkM1Assets` (`SwordFX.lua:2-3, 82-83, 286-291`).
- Pembuat ID suara `107073250463751`, `108306323478967`, `9048840285` (`SwordServer.server.lua`) dan `131557850414701` (`DemonFormServer.server.lua:66`).
- Pose lengan monster R15 lewat `Attachment0.CFrame` (`MonsterAI*.server.lua`): beneran gerak atau nggak.

Bersih: nggak ada `require(angka)`, `loadstring`, `HttpService`, secret, atau kode Robux/gacha di `luau/`.

Ketemu pas tes Play 23 Des:
- `StarterPack.QiSword.HitServer` gagal jalan gara-gara sisa tanda di baris 29: **BERES 23 Des** (di Studio; script di dalam Tool, belum ada salinannya di repo). Damage nggak dobel: 7 ayunan di Play = 7 kali damage (15/15/15/35, sekali 23 karena crit).
