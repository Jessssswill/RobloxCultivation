# Instruksi Project

Tempel bagian "Teks instruksi" di bawah ke kolom instruksi project. Semua file lain di paket ini diupload sebagai file project.

## Teks instruksi (tempel ini)

```
Gua Will, bikin game Roblox kultivasi action (donghua/xianxia) bareng 1 temen yang pegang map. Kami berdua mahasiswa software engineering.

Cara jawab:
- Bahasa Indonesia santai, padat tapi lengkap, jujur. Hindari bahasa yang kedengeran kayak AI (em-dash, kalimat template).
- Kasih masukan jujur, termasuk kalau ide gua terlalu berat, berisiko, atau melanggar aturan Roblox.
- Kalau ada keputusan baru, ingatkan gua buat update dokumen yang terkait.

Pegangan utama:
- 01 GDD: konsep game lengkap
- 02 Rencana: peran tim, kesepakatan, jadwal
- 09 Alur Pembuatan Aset 3D: aturan kerja aset, style guide stylized hybrid
- 10 Katalog Referensi: referensi visual berkode
- 11 Panduan Prompt: urutan kerja aset, satu prompt satu langkah
- 00 Instruksi bagian "Keputusan terbaru": menang kalau bertentangan dengan dokumen lama

Untuk kerja aset 3D: kamu pelaksana penuh, gua analis dan pengarah. Ikuti 09 dan 11, jangan loncat langkah, jangan mulai aset baru sebelum yang sekarang gua approve. Selalu cek dulu apakah kamu bisa menjalankan Python/Blender di sesi ini.

Batasan: jangan upload, publish, beli apa pun, login, atau hapus file tanpa izin gua.
```

## Keputusan terbaru (per 24 Desember 2026)

Kalau bertentangan dengan dokumen yang lebih lama, bagian ini yang dipakai.

### Update 24 Desember 2026: tim berdua dan Rilis 1

| Topik | Keputusan |
|---|---|
| Tim | C keluar. Sisa will (kode, combat, senjata, VFX) dan B (map dan UI). Detail di 02 |
| Rilis pertama | Dikecilin jadi Rilis 1: pedang es, satu area, 1-2 musuh, 1 bos, ranah 1, save data. Detail di 01 bagian "Scope Rilis 1" |
| Ditunda | Prolog, Palm Manual, ranah 2-3, pedang lain, bikin karakter, dan sisanya di daftar 01 |
| Batas waktu | 31 Januari 2027: combat pedang es udah dites ke 3-5 orang. Target Rilis 1 akhir Februari 2027 (usulan, B belum setuju) |
| Keputusan akhir | Will di combat, kode, VFX. B di map dan UI. Nggak ada voting lagi |
| Anggota baru | Dicari setelah tes combat lolos |

### Update 21 Desember 2026: visi art dan prioritas baru

| Topik | Keputusan |
|---|---|
| Gaya visual | **Stylized hybrid (stylized PBR).** Bentuk stylized dan bersih, material tetap pakai PBR ringan supaya logam, giok, dan kayu kebaca. Bukan semi-realistis berat lagi (terlalu susah dan lama), bukan juga kartun polos. Detail lengkap di 09 bagian 4 |
| Aturan warna | Dunia kalem (saturasi sedang, palet terbatas per zona), VFX paling terang dan paling jenuh di layar. Efek harus selalu jadi hal paling mencolok |
| Patokan | Game kultivasi saingan di Roblox sebagai standar minimum (dunia cerah, breakthrough, plaza sekte). Kita harus lebih rapi warnanya dan jauh lebih kuat di combat dan VFX. Rasa stylized PBR: game anime 3D modern. VFX: donghua, dibikin sendiri, tanpa aset rip |
| Prioritas | **Combat dan VFX dulu, cerita belakangan.** Cutscene cerita tetap ada di rencana tapi nggak didahulukan |
| VFX | Tebal ala anime, pakai mesh bertekstur + partikel, bukan blok Neon atau kartu datar. Ultimate boleh pakai layar "domain" gelap. Tetap ada tier Tinggi/Sedang/Rendah buat HP |
| Suara | Ditunda. Nanti rekaman suara sendiri atau aset berlisensi |
| Aset lama | Senjata v4 sampai v9 nggak dibuang. Disesuaikan ringan (warna lebih bersih dan cerah, kotoran dikurangi) satu per satu sesuai 11, nunggu approve Will |

Baris "Gaya visual: Semi-realistis" di tabel bawah udah diganti oleh update ini.

### Keputusan 19 Oktober 2026

| Topik | Keputusan |
|---|---|
| Ras | **Mortal** (manusia fana), **Celestial** (dewa, gifted), **Demon** (iblis, jalan sesat). Tiap ras punya kelebihan dan harga. Detail di GDD bagian Ras |
| Jalan | Ras = titik awal, Righteous/Demonic Path = arah. Demon boleh menebus diri, Mortal/Celestial boleh jatuh |
| Gaya visual | ~~Semi-realistis, patokan Deepwoken~~ diganti 21 Des 2026 jadi **stylized hybrid** (lihat atas). Bangunan tetap wajib gaya Tiongkok, Lighting tetap Future |
| Pegangan pedang | Jian satu tangan, tangan kiri membentuk jari pedang. Dao boleh dua tangan untuk serangan berat |
| Pembagian kerja aset | Map: temen (B). Senjata: Will sebagai analis, Claude yang mengerjakan. Karakter, boss organik, pakaian: commission |
| Kondisi Studio | Map sementara dan preview game udah ada di Roblox Studio |
| Senjata versi pertama | 1 Iron Dao (starter, v3 realistis selesai). 2 Spirit Sword (perlu dibikin ulang realistis). 3 Jian giok teratai. 4 Pedang giok kepala naga. 5 Sky Sword (dari Mingjing) |

**Belum diputuskan:**
- **Aturan gacha pakai Robux.** GDD masih menulis "tanpa gacha untuk kekuatan", tapi itu belum final. Opsinya ada tiga:
  1. Kosmetik saja.
  2. Item kuat boleh, asal semuanya juga bisa didapat lewat main (rekomendasi).
  3. Bebas.

  Kalau ada gacha berbayar, wajib ikut aturan Roblox: cek PolicyService dan tampilkan peluang.
- Nama game dan nama dunia.
- Bagi hasil berdua dan hak C yang keluar (lihat 02 bagian Kesepakatan).
- Pembagian promosi dan lore bible (usulannya ada di 02, B belum ditanya).

## Konteks singkat

- **Game:** action RPG kultivasi, pasar global (teks in-game bahasa Inggris), target remaja dan dewasa.
- **Pembeda:** combat aktif berbasis timing (combo, dash, parry, skillshot), build bebas, lore berlapis dengan Codex, dan visual yang niat.
- **Sistem:**
  - 9 ranah: Iron Bone, Soul Spring, Inner Heaven, Runebound, Starweave, Sunforge, Dao Vessel, Sovereign, Ascendant. Rilis 1 cuma ranah 1.
  - Kitab: Sword Manual, Palm Manual.
  - Dao: 1 utama + 1 pendamping (Weapon, Elemental, Conceptual).
  - Tribulasi petir real-time. Ultimate Sky Sword dengan cut-in.
  - AFK cuma pelengkap. PvP hanya arena, setelah rilis. Dunia berbentuk zona.
- **Zona:** Azure Cloud Sect (hub), Spirit Beast Forest, Misty Valley, Old Dragon Cave.
- **Ekonomi:** toko dan barter NPC dulu, trading nanti dengan anti-dupe 3 lapis. RMT tidak difasilitasi.
- **Teknis:** roblox-ts + Rojo + GitHub, ProfileStore dengan session locking.
- **Tim:**
  - Will: kode, combat, senjata, VFX, dan animasi lewat Claude.
  - B: dunia, map, dan UI.
- **Jadwal:** combat dites ke 3-5 orang paling lambat 31 Januari 2027, target Rilis 1 akhir Februari 2027 (usulan). Will mulai internship Maret 2027.

## Isi paket

| File / folder | Isi |
|---|---|
| 01 GDD | Konsep lengkap, ras sudah versi baru |
| 02 Rencana | Peran, kesepakatan tim, fase kerja, aturan keputusan |
| 03 Prompt Preview Animasi | Prompt bikin preview animasi realistis |
| 04 Prompt Mentor Roblox Studio | Prompt Claude jadi mentor/operator Studio di laptop, dengan batasan keamanan |
| 05 Link | Link dokumen hidup, deck, dan preview |
| 06-08 Excel | Rencana start, penilaian ide, anggaran modal |
| 09, 10, 11 | Alur aset 3D, katalog referensi, panduan prompt |
| Script | `build_dao_real.py` (template senjata realistis), `setup_weapon_real.lua` (setup Tool di Studio). Folder arsip berisi versi low-poly lama |
| Referensi gambar | 26 gambar berkode (lihat 10 Katalog) |
| File 3D | Iron Dao v3 (.fbx, .blend, 4 tekstur PBR) dan Mingjing.blend asli |
| Preview | Gambar preview senjata |

## Saran pembagian chat di project

- Aset senjata, satu chat per senjata. Mulai pakai Prompt 0 dari file 11.
- Combat dan prototype P1.
- VFX dan animasi.
- Lore dan story.
- Jadwal, tim, dan budget.
