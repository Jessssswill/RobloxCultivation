# Serangan serigala (langkah 4)

Musuh pertama = serigala hutan (`SpiritWolf`), dipilih will 24 Des 2026. **Arah sekarang (will, 27 Des 2026):** reaksi kena pukul cukup standar game Roblox karena serigala cuma buat farming. Yang digarap serangannya, biar interaktif dan nggak ngebosenin. Rencana lama (empat reaksi per tebasan, nunggu klip donghua) batal.

**Status 27 Des 2026: usulan di-OK will, udah dibangun, dites di Play, disave di Studio (versi 810).** **Di-OK will 31 Des 2026, langkah 4 selesai.**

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

**Belum dites:** dua pemain, HP asli, pedang selain pedang es. (Tombol F udah dites 31 Des, lihat bawah.)

## Tes parry pakai tombol F (Play sendirian, 31 Des 2026, place versi 941)

Karakter berdiri diam di tengah 4 serigala, F ditekan tiap sekitar 0,7 detik lewat alat Studio (jalur tombol asli: F -> remote -> server), 44 detik.

- 48 pencetan, 41 serangan, 12 parry (6 terkaman, 6 gigitan). Semua F yang masuk 0,35 detik sebelum kena jadi parry, yang di luar itu nggak ada satu pun. Nggak ada error dari kode serigala.
- Kebanyakan terkaman berangkat dari jarak 9-11 stud dan kena cuma 0,14-0,19 detik sesudah lompat. Jadi kalau pemain nunggu lompatnya baru pencet, udah telat.
- **Tanda buat mencet F itu mata nyala** (arah terkunci, 0,22 detik sebelum lompat). Dari situ ke kena sekitar 0,36-0,41 detik buat terkaman dekat. Pencet pas garis merah baru muncul = kecepetan.
- Hitungan, belum dites: reaksi 0,25-0,3 detik + ping 0,1 detik ke atas (HP) udah mepet atau telat. Kalau will ngerasa parry kesusahan, naikin `TUNE.lock` di `brain.ts` dari 0,22 ke sekitar 0,3.

## Pemain mental terus kebaring (dibenerin 31 Des 2026)

Laporan will: kadang kelempar terus kebaring. Sebabnya bukan serangan serigala, tapi **dash (Q) yang nubruk benda padat**: serigala atau batang pohon. Dash didorong gaya 1 juta, jadi badan kejungkal, mental sampai 212 stud per detik, dan Roblox masuk status tersandung 3 detik.

Obatnya di `QiClient`: gaya dash jadi 60.000 (sama dengan combo), dan status `FallingDown` + `Ragdoll` pemain dimatiin.

| Tes | Sebelum | Sesudah |
|---|---|---|
| Dash ke batang pohon (15 dash, 14 nubruk) | 8 jatuh | 0 |
| Dash di tengah serigala (40 dash) | 7 jatuh dari 16 nubruk | 0 dari 32 nubruk |
| Kecepatan paling tinggi | 212 | 98 |
| Jarak dash di tempat kosong (rata-rata) | 21,9 stud | 21,0 stud |

Skill V dan respawn dicek ulang, normal. Nggak perlu bikin pemain nembus monster: itu sempat dicoba, serigala beres tapi batang pohon tetap bikin jatuh.

## Penanda serangan melayang (dibenerin 27 Des)

`Core.ground` dulu nembak raycast dari 25 stud di atas, jadi atap atau rantai dikira tanah. Sekarang tingginya bisa diatur (`Core.ground(pos, up)`), dan serangan musuh mulai dari dekat badannya. Dipasang di ElderWolf, StoneBoar, MistSerpent, ThunderApe, StormApeKing, DragonGuardian. Dicek di Play buat tiga: Elder Wolf 0,1 stud dari tanah, Stone Boar -0,1 sampai 0,4, Dragon Guardian kebanyakan 0,2 (satu kali -1,1).

## Model baru (diminta will 27 Des 2026)

**Status: KEPASANG di serigala hutan dan disave 28 Des 2026 (place versi 819).** Serigala balok lama udah diganti di `ServerStorage.Monsters.SpiritWolf`; HP, damage, otak, dan kotak tabrakannya nggak berubah. Di-OK will 31 Des.

| Aset (akun will, semua lolos moderasi) | ID |
|---|---|
| Model `SpiritWolf` (FBX, mesh + tulang) | 101435655870390 |
| `SpiritWolf_Color` | 73211093152952 |
| `SpiritWolf_Normal` | 136460997758880 |
| `SpiritWolf_Glow` (topeng cahaya) | 94882415726905 |

Dites di Play 28 Des (satu pemain, PC): semua pose serangan, kawanan nyerang di hutan, dihindarin (kepeleset), ditangkis (pusing), nabrak pohon, ditebas sampai mati, skill V, kualitas HP rendah. Kaki napak pas, mata nempel di kepala, nggak ada error dari kode serigala. Beban diukur di sesi yang sama: 7 ekor nyerang = 17-19 ms per frame (53-60 fps), tanpa serigala 14 ms (68-72 fps), jadi sekitar 0,5 ms per ekor. Laptop will lagi jalanin game lain pas ngukur, jangan dibandingin sama angka 85 fps kemarin.

Diubah pas tes: jejak cakar dilebarin dan jadi cyan (tadinya kelihatan kayak titik-titik), jejak mata merah dipendekin (nongol di belakang badan), nyala tanda qi ikut pudar pas serigalanya tembus pandang di depan kamera.

**Belum dites:** HP beneran, dua pemain, pedang selain pedang es. **Kurangnya:** badannya 10 stud, jadi kalau dua ekor nerkam ke titik yang sama badannya bisa saling nembus sebentar.

- 12.784 segitiga, 29 tulang, tekstur 1024 (warna, normal, cahaya). Kiri-kanan dicerminin biar hemat tekstur.
- Beda dari v1: tanda api di dahi, tiga goresan qi di paha, rumbai telinga, kerutan geram, kaos kaki gelap, cakar melengkung, lapisan bulu halus, lubang di bulu dada ketutup.
- **Mesh v1 kebalik luar-dalam** (di Blender nggak keliatan, di Roblox bakal bolong). `gamemesh.py` sekarang berhenti kalau kejadian lagi.
- Gerakan baru dari tulangnya: punggung melengkung, kaki tiga ruas, ekor tiga ruas yang telat kayak cambuk, surai berdiri dan tanda qi lebih terang pas mau nyerang.
- Referensi dari internet, cuma buat dilihat, nggak ada model orang yang dipakai: serigala lari aaokiji, Stylized Wolf ESOOOO, Eurasian Wolf Nestaeric (Sketchfab).
- Urutan script di `tools/asset-scripts/SpiritWolf/`: `sculpt.py` -> `gamemesh.py` -> `tekstur.py` -> `rangka.py` (tulang + FBX) -> `pose.py` (cek semua pose). `QI_CPU=1` kalau GPU lagi dipakai kerjaan lain.
- Urutan pasang ulang kalau modelnya direvisi: upload FBX + 3 PNG -> insert model, kasih nama `SpiritWolfImport` -> ganti nomor tekstur di `tools/studio/pasang-serigala.lua`, jalanin di Edit -> hapus `SpiritWolfImport` -> tes di Play.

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
