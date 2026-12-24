# Katalog Referensi Visual

Semua referensi dari Will, sudah dikelompokkan dan diberi kode. Dipakai bersama `09 Alur Pembuatan Aset 3D.md`. Kalau ada yang menyebut kode (misal "pakai L3"), artinya file di folder ini.

**Aturan umum:** semua referensi ini cuma inspirasi. Banyak yang karya orang atau dari donghua tertentu (Renegade Immortal, Against the Gods, merchandise). Ambil bentuk dan nuansanya, lalu ubah minimal 3 ciri utama supaya jadi desain sendiri. D4 bertuliskan 禁止拿图 ("dilarang ambil gambar"), jadi cuma boleh dipakai sebagai gambaran jenis senjata (pedang rantai), bukan desainnya.

## 1. Model jadi

| Kode | File | Catatan |
|---|---|---|
| Mingjing | `Mingjing.blend` | Model jian putih perak dengan crystal, garis glow, pegangan lilit, untaian mutiara, dan rumbai. Kualitasnya di atas starter, cocok jadi **Sky Sword** |

Masalah teknis Mingjing yang harus dibereskan sebelum masuk Roblox:
- Panjang 7 stud, padahal avatar 5 stud. Skala turunkan ke sekitar 4,8 stud.
- 13.900 segitiga, sebagian besar di part `Mingjing_silver` (9.960). Turunkan ke sekitar 6.000 lewat Decimate atau modeling ulang bagian ornamen.
- Ada 8 part dengan nama `Mingjing_*`. Ganti ke nama standar (Blade, Guard, Grip, Gem, QiGlow, Tassel, Band) supaya `setup_weapon.lua` bisa membacanya.
- Origin harus dipindah ke tengah pegangan.

## 2. Senjata, dipetakan ke daftar versi pertama

| # | Senjata versi pertama | Referensi | Status |
|---|---|---|---|
| 1 | Iron Dao (starter) | dao museum, guard bulat, pegangan tali | v3 semi-realistis selesai |
| 2 | Spirit Sword (quest pertama) | L1 | Perlu dibikin ulang versi realistis |
| 3 | Drop Spirit Beast Forest | **L3** jian giok teratai: hijau giok cocok dengan hutan | Belum |
| 4 | Drop boss Old Dragon Cave | Referensi belum dipilih. **B1 bukan buat pedang ini** (dikoreksi will 23 Des 2026) | Belum |
| 5 | Sky Sword (signature ultimate) | **L4** Mingjing + model `Mingjing.blend` | Model ada, perlu dioptimasi |

**Cadangan untuk update berikutnya:**

| Golongan | Kode | Catatan |
|---|---|---|
| Lurus | L2 jian perunggu emas | Senjata tetua sekte atau hadiah peringkat |
| Demon | D1 pedang lebar merah berukir | Senjata jalan sesat tingkat tinggi |
| Demon | D2 dao kembar api | Butuh sistem dua senjata (dual wield). Nyusul bareng kitab baru |
| Demon | D3 pedang naga api | Bisa jadi senjata boss iblis |
| Demon | D4 pedang rantai | Jenis senjata baru (rantai/cambuk), animasinya beda total. Paling akhir |
| Elemen | E1 pedang petir ungu | Untuk Dao Petir, atau aura saat tribulasi |
| Celestial | C1, C2, C3 | Gaya fantasi Barat (sayap, gaya D&D). Harus "di-xianxia-kan": sayap diganti motif awan atau burung bangau, gaya ornamen Tiongkok |

**Catatan tangga kualitas:** Starter dan Spirit Sword polos. Senjata drop pakai satu ciri khas yang kuat (giok, kepala naga). Sky Sword boleh paling ramai: crystal, glow, untaian mutiara.

## 3. Kuda-kuda dan cara megang

| Kode | Isi | Dipakai untuk |
|---|---|---|
| K1 | Dao, kuda-kuda rendah lebar | Idle dao, posisi siap serangan berat |
| K2 | Dao satu tangan diangkat maju, badan condong | Idle combat dao |
| K3 | Jian satu tangan di samping, santai | Idle di luar combat (jalan di sekte) |
| K4 | Jian satu tangan melintang di atas kepala | Ancang-ancang serangan berat dari atas |
| K5 | Tangan kiri membentuk "jari pedang" (telunjuk dan jari tengah lurus) | **Ciri khas xianxia.** Tangan kosong saat pakai jian selalu dalam pose ini |

**Kesimpulan gaya pegangan:**
- **Jian dipegang satu tangan.** Tangan kiri membentuk jari pedang (K5). Ini yang membedakan game kita dari game katana.
- **Dao boleh dua tangan** untuk serangan berat, dan satu tangan untuk serangan cepat.

**B1** (`urf5mm9kmr1g1.png`): referensi **pedang terbang**, buat pose karakternya nanti (will, 23 Des 2026). Bukan referensi desain Dragon Jade Blade.

## 4. Gerakan battle

| Kode | Isi | Diambil |
|---|---|---|
| G1 | 7 kuda-kuda pedang Eropa (long, high, back, inside, close, hanging, guarding) | Sudut dan posisi pedang. Hanging dan guarding untuk pose **parry** |
| G2 | Rangkaian jurus jian wushu: tusukan, putaran, tebasan melingkar | Inti gaya serangan jian: tusukan lurus dan tebasan melingkar |
| G3 | So Giri, 8 arah tebasan kenjutsu | Arah tebasan untuk combo dasar dao |

G1 dan G3 bukan gaya Tiongkok. Pakai untuk arah dan sudut tebasan saja. Gayanya tetap dibikin Tiongkok: putaran pergelangan, satu tangan, dan jari pedang.

**Daftar animasi untuk prototype combat (P1), diturunkan dari referensi:**

| Animasi | Referensi | Keterangan |
|---|---|---|
| Idle santai | K3 | Pedang di samping, badan tegak |
| Idle combat jian | K2 + K5 | Pedang maju miring, tangan kiri jari pedang |
| Idle combat dao | K1 | Kuda-kuda rendah |
| Combo ringan 1 | G3 | Tebasan diagonal turun |
| Combo ringan 2 | G3 | Tebasan horizontal |
| Combo ringan 3 | G2 | Tebasan naik melingkar |
| Combo ringan 4 (penutup) | G2 | Tusukan lurus sambil melangkah |
| Serangan berat | K4 + G1 high | Dari atas kepala ke bawah |
| Parry | G1 hanging/guarding | Pedang miring menangkis, durasi pendek |
| Skillshot tusukan | G2 baris tusukan | Melesat maju, pedang lurus |
| Skill putaran (AoE) | G2 baris putaran | Tebasan 360 derajat |
| Cabut dan sarungkan | P2 | Saat equip dan unequip |

## 5. Map

| Kode | Isi | Yang diambil | Yang jangan diambil |
|---|---|---|---|
| M1 | Hutan realistis: pinus, willow, semak lebat | Kepadatan dan susunan pohon untuk **Spirit Beast Forest** | Gaya realistis (sejak 21 Des map stylized) |
| M2 | Desa stylized ala Genshin, warna cerah | Gaya visual utama sejak 21 Des: stylized, cahaya hangat (saturasi diturunin sedikit) | Rumah kayu gaya Eropa |
| M3 | Pasar malam dengan lentera dan bunga sakura | Suasana malam, lentera merah, cahaya oranye, bisa jadi area pasar sosial | Torii dan detail Jepang |
| K1 (latar) | Halaman kuil Tiongkok: bata abu, pilar merah, atap melengkung | **Arsitektur Azure Cloud Sect** | |

**Keputusan tim (21 Des 2026): map stylized hybrid**, menggantikan "map realistis". Jadi patokannya begini:
- **M2** sekarang patokan gaya: stylized, bersih, cahaya hangat. Saturasinya diturunin sedikit supaya VFX tetap menonjol.
- **M1** dipakai untuk kerapatan dan susunan pohon saja, gayanya dibikin stylized.
- **M3** diambil suasana malamnya (lentera merah, cahaya oranye).
- **K1** (foto halaman kuil asli) jadi patokan arsitektur Azure Cloud Sect: bata abu, pilar merah, atap genteng melengkung, lantai batu.
- Bangunan wajib gaya Tiongkok, bukan Eropa (M2) atau Jepang (M3).
- Senjata dan props ikut aturan stylized hybrid di `09 Alur Pembuatan Aset 3D.md` bagian 4: PBR ringan, tekstur bersih, lighting Future.

## 6. Karakter dan pakaian

| Kode | Isi | Dipakai untuk |
|---|---|---|
| P1 | Jubah hitam, armor bahu, caping bambu, dao kembar | Pakaian golongan Demon atau pengembara |
| P2 | Jubah hitam panjang, sabuk kulit, jian bersarung di pinggang | Posisi sarung pedang di pinggang kiri. Pakaian murid sekte |
| K3, K4 | Jubah putih longgar, lengan lebar, sabuk hitam | Pakaian murid sekte lurus |

Pakaian di Roblox pakai **layered clothing** atau aksesori. Ini di luar kemampuan Claude untuk kualitas bagus, jadi masuk daftar commission. Claude boleh bikin sarung pedang (model keras, gampang) dan caping bambu.

## 7. Urutan kerja Claude dari referensi ini

1. Bikin ulang Spirit Sword versi semi-realistis, pakai `build_dao_real.py` sebagai template.
2. Optimasi `Mingjing.blend` jadi Sky Sword: skala, segitiga, origin, gabung jadi 1 mesh Sword + QiGlow, lalu bake tekstur PBR.
3. Bikin L3 (jian giok teratai), drop Spirit Beast Forest.
4. Bikin Dragon Jade Blade, drop boss Old Dragon Cave (referensinya belum dipilih, bukan B1).
5. Sarung pedang untuk Iron Dao dan Spirit Sword (lihat P2), dipasang di pinggang kiri.
6. Animasi P1 sesuai tabel bagian 4. Mulai dari idle combat jian, combo ringan 1-3, dan parry.
7. Props map gaya Tiongkok untuk temen yang pegang map: lentera, pilar merah, gerbang sekte (lihat K1 dan M3).

## 8. Cutscene dan VFX (kode baru, 10 Nov 2026)

Huruf baru dari `referensi/Daftar referensi yang dibutuhkan.md`: **Z** cutscene, **V** video gerakan combat, **X** VFX, **N** karakter dan NPC, **H** hewan roh dan monster, **R** bos, **A** area map selain Shiqiao, **T** tekstur dan material, **U** UI, **Y** audio. Z1 sampai Z8 dan X1 sampai X9 di daftar itu masih dicari (belum dikirim), jadi referensi cutscene yang udah masuk mulai dari Z9.

| Kode | File (folder `Referensi gambar`) | Isi | Dipakai untuk | Yang diambil | Yang jangan diambil |
|---|---|---|---|---|---|
| Z9a | `Z9a Saint Painter (Tales of Herding Gods).mp4` | Klip ultimate "Saint Painter" dari donghua Tales of Herding Gods | Cutscene ult Ink Brush (tombol G), **Hundred Demons Scroll** (shot plan v1, 8 shot, 7,5 detik) | Gaya lukisan tinta, close-up kuas di depan wajah (0:03.5), sudut kamera, ritme potongan shot | Tokoh, wajah, kostum, dan desain makhluknya. Mata, iblis, dan naga digambar sendiri |
| Z9b, Z9c | `Z9b badai tinta 1.png`, `Z9c badai tinta 2.png` | Screenshot badai tinta di langit | Langit badai tinta di cutscene yang sama | Bentuk dan kepadatan badai tinta | Komposisi persis |
