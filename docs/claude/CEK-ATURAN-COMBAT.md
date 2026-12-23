# Cek aturan script combat (23 Des 2026)

Dari agen `pengecek-aturan`. Nomor 1-5 udah dibuka lagi di kodenya. Belum ada yang dibenerin, belum ada yang dites di Play.

1. **Data pemain bisa ketimpa kosong** (`CombatCore.lua:61-93`). Kalau `GetAsync` gagal, pemain dikasih data awal, lalu `SetAsync` nyimpen data awal itu di atas progres aslinya. Benerin sebelum ada pemain beneran.
2. **Auman naga Skyrim** (`CombatCore.lua:1356, 1360`, dipakai di 1405, 1450, 1949). Wajib diganti sebelum rilis. `ROAR_ID = ""` balik ke suara bawaan Roblox.
3. **Jejak tebasan basic attack = lempengan Neon** (`SwordFX.lua:406-425`). Kerjain bareng efek combo baru.
4. **Skill Z/X/G tanpa tier HP dan banyak Neon** (`WeaponSkillClient.client.lua:70`, `CombatCore.lua:103`).
5. **Cahaya bisa ketinggalan redup** (`IceLotusClient.client.lua:384-393, 429-444`) kalau dua pemain es cast beruntun dalam 1 detik. Dari baca kode.

Perlu dicek di Studio / Creator Store (laporan agen, belum dicek ulang):
- Asal dan lisensi `InkM1Assets` (`SwordFX.lua:2-3, 82-83, 286-291`).
- Pembuat ID suara `107073250463751`, `108306323478967`, `9048840285` (`SwordServer.server.lua`) dan `131557850414701` (`DemonFormServer.server.lua:66`).
- Pose lengan monster R15 lewat `Attachment0.CFrame` (`MonsterAI*.server.lua`): beneran gerak atau nggak.

Bersih: nggak ada `require(angka)`, `loadstring`, `HttpService`, secret, atau kode Robux/gacha di `luau/`.
