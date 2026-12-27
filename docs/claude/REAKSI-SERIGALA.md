# Serangan serigala (langkah 4)

Musuh pertama = serigala hutan (`SpiritWolf`), dipilih will 24 Des 2026. **Arah sekarang (will, 27 Des 2026):** reaksi kena pukul cukup standar game Roblox karena serigala cuma buat farming. Yang digarap serangannya, biar interaktif dan nggak ngebosenin. Rencana lama (empat reaksi per tebasan, nunggu klip donghua) batal.

**Status 27 Des 2026: usulan di-OK will, udah dibangun, dites di Play, disave di Studio (versi 810).** Belum dimainin will. Langkah 4 selesai kalau will bilang lawan kawanan bikin dia harus gerak dan nggak bosen habis 10 ekor.

## Cara kerjanya

Cuma serigala biasa. HP (60) dan damage nggak diubah. Elder Wolf dan musuh lain serangannya tetap.

- **Terkaman:** jongkok 0,4 detik sambil ngikutin pemain, arah dikunci 0,22 detik (mata nyala, garis merah di tanah), terus lompat.
  - Dash ke samping: serigalanya nyungsep, kebuka 1,05 detik (1,4 kalau nabrak pohon atau tembok).
  - Block: mental balik, damage berkurang.
  - Parry: pusing 1,6 detik.
  - Lari lurus tetap kena, soalnya dia nebak arah 0,3 detik ke depan.
- **Gantian:** paling banyak 2 yang nyerang, jeda mulai serangan minimal 0,55 detik. Sisanya ngitarin di jarak 10,5-13 stud.
- **Gigitan** jarak dekat tetap ada. Kalau jalur terkaman kehalang, dia nyari celah 2,2 detik, baru lari gigit.
- **Kena pukul:** kaget 0,32 detik + kedorong dikit. Pukulan motong ancang-ancang.

Tekanan totalnya agak lebih ringan dari dulu, karena dulu semua serigala gigit bareng. Kalau kegampangan, naikin jumlah penyerang di `pack.ts` atau kecilin jedanya.

## File

| Isi | File |
|---|---|
| Otak + angka (`TUNE`) | `src/server/beast/brain.ts` |
| Giliran nyerang | `src/server/beast/pack.ts` |
| Pose, kaki napak tanah | `src/client/beast/rig.ts` |
| Garis merah, debu, mata, jejak cakar | `src/client/beast/fx.ts` |
| Penghubung di layar pemain | `src/client/beastPlayer.client.ts` |
| Isi `SpiritWolf.MonsterAI` (tempel manual, Rojo nggak nyinkron) | `luau/dalam_model/MonsterAI_SpiritWolf.server.lua` |
| Penyusun ulang badan template, **udah dijalanin, jangan dijalanin lagi** | `tools/studio/rig-serigala.lua` |

Server mutusin gerak dan kena, terus nulis atribut `Act`, `ActFor`, `ActN`, `Aim`, `Prey` di serigala. Pose dan efek digambar di layar tiap pemain. `HumanoidRootPart` sekarang nggak kelihatan dan tetap jadi hitbox, badannya part `Body`.

## Hasil tes (Play sendirian, 27 Des)

- Semua gerakan kelihatan di video: melolong, jongkok, lompat, nyungsep, mental, pusing, gigit, kaget, mati.
- Diam 24 detik di dua tempat di hutan: 20 serangan (8 terkaman, 11 gigitan), nggak pernah lebih dari 2 penyerang, jeda terpendek 0,56 detik, darah kepotong 102.
- Dash (Q) lolos dari terkaman. Mukul pas ancang-ancang motong serangan 4 dari 4 kali.
- Combo biasa ngabisin 4 serigala sekitar 8,5 detik di `FXQuality` 1, garis merahnya tetap jelas.
- Skill V ke kawanan: semua mati termasuk yang lagi lompat, nggak ada efek yang nyangkut.
- 85 fps di tengah kawanan. Pose makan 14 mikrodetik per serigala per frame.

**Belum dites:** dua pemain, HP asli, parry pakai pencetan F yang pas (yang dites cuma atribut `ParryUntil`, atribut yang sama yang dinyalain F), pedang selain pedang es.

## Penanda serangan melayang (dibenerin 27 Des)

`Core.ground` dulu nembak raycast dari 25 stud di atas, jadi atap atau rantai dikira tanah. Sekarang tingginya bisa diatur (`Core.ground(pos, up)`), dan serangan musuh mulai dari dekat badannya. Dipasang di ElderWolf, StoneBoar, MistSerpent, ThunderApe, StormApeKing, DragonGuardian. Dicek di Play buat tiga: Elder Wolf 0,1 stud dari tanah, Stone Boar -0,1 sampai 0,4, Dragon Guardian kebanyakan 0,2 (satu kali -1,1).

## Model baru (diminta will 27 Des 2026)

**Status: v1 jadi di Blender, nunggu OK will. Belum di-upload, belum masuk Studio.** File + gambar di `ROBLOX/Assets/SpiritWolf_v1/` (di luar repo), script di `tools/asset-scripts/SpiritWolf/`.

- 10.051 segitiga (belum termasuk gigi dan mata), tekstur 1024 (warna, normal, cahaya). Kiri-kanan dicerminin biar hemat tekstur.
- Referensi dari internet, cuma buat dilihat, nggak ada model orang yang dipakai: serigala lari aaokiji (surai panjang ngalir, badan halus), Stylized Wolf ESOOOO (batas warna bergerigi, bibir hitam), Eurasian Wolf Nestaeric (proporsi kepala). Semua di Sketchfab.
- Warna: perak + biru gelap, qi cyan di beberapa helai surai, ekor, tanda di dahi, dan mata.
- Urutan script: `sculpt.py` (pahat) -> `gamemesh.py` (ukuran game) -> `tekstur.py` (warna) -> `pamer.py` (render). Total sekitar 2 menit.
- Yang belum: rangka (satu mesh dengan bone, sendinya nyamain rig sekarang), sudut kaki belakang di `rig.ts`, celah kecil di bulu dada.

## Yang masih kurang

- Damage pemain naik 12% per tingkat realm, jadi HP serigala perlu diatur nanti biar nggak mati sebelum sempat nyerang.

## Kondisi sebelum diganti (dibaca dari kode 24 Des)

- Template: `ServerStorage.Monsters.SpiritWolf`, HP 60, kecepatan 18, 7 ekor di map. Tersusun dari balok, sendinya Motor6D: Neck, Hip1-4, Tail.
- **Badan (torso) = `HumanoidRootPart`.** Nggak ada sendi badan, jadi badannya nggak bisa mental, miring, atau gepeng tanpa ikut nggeser posisi aslinya.
- Yang terjadi pas kena (`CombatCore.dealDamage`): kedip putih 0,09 detik, percikan, angka damage, dorongan 6 (pukulan 1-3) atau 55 (pukulan 4). Nggak ada pose kena.
- Dorongan 6 kecil banget dibanding serigala yang lagi lari 18 ke arah pemain, jadi kemungkinan besar nggak kelihatan.
- **Pukulan nggak motong serangan serigala.** Yang bisa motong cuma `StunUntil`, tapi itu munculin tulisan "STUNNED" dan nambah damage 30%, jadi jangan dipakai buat reaksi biasa.
- Pose serigala digerakin server lewat `C0`, jadi telat sesuai ping dan 30 kali per detik.
- Damage combo di realm awal: 15, 15, 15, 35. Serigala hidup di tiga pukulan pertama dan hampir selalu mati di tusukan. Jadi reaksi pukulan 4 = adegan mati. Sekarang matinya cuma kepala miring terus memudar 1,2 detik.
- Makin tinggi realm, damage naik 12% per tingkat, jadi serigala bakal mati sebelum combo selesai. HP perlu ikut diatur nanti.
