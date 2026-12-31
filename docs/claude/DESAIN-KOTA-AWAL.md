# Kota Lanyun (kota awal): desain rev 0, catatan detailing, dan bug map

Dibuat 27 Des 2026. Pembaca: will, dan temen yang pegang map begitu balik liburan.
Status: **rev 0 di-OK will 28 Des 2026, pesannya: "intinya detailingnya aja diperhatiin".** Versi ringan gerbang + pasar + pelataran depan + tangga besar udah kepasang di place tes (tangga: 31 Des, bagian 6). Plaza udah jadi di Blender, nunggu will. Map asli belum diubah.

Yang dimaksud "kota awal" di sini = hub Lanyun (`Workspace.AzureSectHub`), karena `SpawnLocation` ada di situ (1989, 1, -392). Kota Hongcheng nggak disentuh.

**Desa Shiqiao jangan disentuh (will, 27 Des):** temennya yang mau ngerjain sendiri. Temuan soal Shiqiao di bagian 5 cuma bahan buat dia, bukan daftar kerjaan sesi will.

File: `ROBLOX/Map/KotaLanyun_v1/` (gambar, `.blend`, referensi). Script: `tools/asset-scripts/KotaLanyun/`.

Gambar di `gambar/`: `denah_berlabel.png` dan `sebelum_sesudah.jpg` dulu, terus 13 sudut: mulai, pasar, toko, jembatan, tangga, plaza, samping, cincin, atap, belakang (dari arah Shiqiao), udara, atas, malam. Semuanya render Blender, jadi cahaya dan bayangannya lebih halus dari yang bisa dicapai Roblox.

## 1. Ide utamanya

**Sembilan Cincin.** Bentuk khas kota ini lingkaran: cincin giok *bi* (璧), benda upacara Tiongkok kuno lambang langit. Ini nyambung ke cerita yang udah ada: ukiran sembilan lingkaran di jembatan Shiqiao.

1. **Tiga cincin sejajar.** Dari titik mulai, pemain lihat gerbang bulan, cincin plaza, dan Cincin Langit di satu garis lurus. Begitu jalan, garisnya bubar. Ini gambar pertama yang diinget orang.
2. **Air yang jatuh ke atas.** Di tengah Cincin Langit ada air terjun terbalik. Kanal di tengah pasar juga ngalir nanjak ke istana. Warga nganggep itu berkah. Sebenernya itu qi Xiajie yang disedot Shangjie, rahasia yang udah ada di GDD bagian lore lapisan "Dalam".
3. **Cincin Langit patah** di kanan atas, pecahannya melayang. Petunjuk visual kalau ada yang salah sama langit.
4. Enam cincin lain disembunyiin kecil-kecil (sumur, jendela, lantai, taman, kuil tebing, belakang istana). Bisa jadi koleksi Codex.

Kenapa nggak pasaran: pulau melayang, pedang raksasa nancap, dan jalanan sakura pink udah ada di hampir semua game xianxia. Kota ini nggak pakai tiga-tiganya.

## 2. Kenapa hub sekarang belum kerasa megah

| Masalah | Bukti | Obat di desain baru |
|---|---|---|
| Datar, semua di tinggi y = 0 | Balai utama cuma naik beberapa stud dari jalan | Tiga tingkat: pasar 0, plaza +26, balai +44 (lantai balai +53) |
| Gelap dan cokelat semua | Atap, kayu, batu, lampu semuanya mendekati hitam | 60% batu gading + plester, 25% genteng giok-biru, 10% pernis merah tua, 5% emas |
| Nggak ada satu titik yang ditatap | Dari spawn, pandangan ketutup dahan pinus | Sumbu lurus 690 stud dari spawn ke Cincin Langit, dijaga bersih |
| Jendela dan lampion warna rata | Neon oranye polos | Kisi kayu 3 pola di depan kertas hangat, lampion punya rangka |
| Satu tekstur batu diulang di tebing raksasa | Garis-garis ulangannya kelihatan dari udara | Tebing dipahat per lempeng, lumut di permukaan datar, pinus dan kuil di dindingnya |

## 3. Peta

Semua angka stud. Titik (0,0) desain = (1990, 0, 0) di Studio. Rumus: `Roblox = (1990 - x, z, y)` dari koordinat Blender.

| Bagian | Posisi y Blender (= Z Studio) | Tinggi lantai | Isi |
|---|---|---|---|
| Pelataran awal | -431 sampai -349 | 0,3 | Titik mulai. Pulau batu bundar dikelilingi kolam cincin, lantai ukir Sembilan Cincin, empat tiang upacara, sumber air kanal. Rinciannya di bagian 6 |
| Gerbang bulan (cincin 1) | -340 | 0 | Lubang bundar garis tengah 33, gedung dua atap di atasnya, tembok ke tebing |
| Pasar | -333 sampai -74 | 0 | 10 toko (4 bentuk), kanal tengah, jembatan lengkung di atas jalan, 4 lapak dan 4 pohon ginkgo di sela toko |
| Tangga besar | -71 sampai -21 | 0 ke 26 | Lereng ukir naga awan di tengah, airnya nanjak. Dua air terjun biasa + kolam teratai di samping |
| Plaza (cincin 2) | -20 sampai 128 | 26 | Dupa, arena duel (kiri), lingkaran formasi (kanan), perpustakaan, balai obat |
| Balai utama | 128 sampai 262 | 44 | Alas dua susun, 9 ruang, atap dua lapis, dua menara segi delapan, koridor terbang |
| Cincin Langit (cincin 3) | 294 | kolam di 40 | Garis tengah 244, air naik ke awan. Dua tangga turun di kiri-kanannya |
| Gapura ke Shiqiao | 326 sampai 358 | 0 | Jalan belakang, gapura kecil, dua lampu. Kota baru **berhenti di sini** |
| Kuil tebing | nempel di karst kiri-kanan | 92 sampai 146 | Rumah panggung ala Xuankong Si |

**Batas wilayah** (diukur di Studio 27 Des):
- Utara: pohon dan jalan Desa Shiqiao mulai dari z = 361. Di z 330-370 ada celah gunung (x 1960-2060) yang dilewatin jalan batu dari hub ke Shiqiao. Jalan itu nggak boleh ketutup. Rancangan pertama kebablasan sampai z = 420, sekarang berhenti di 358.
- Selatan: hutan `SpiritBeastForestMap` mulai rapat di z = -430.
- Timur-barat: tanah datar kira-kira x 1750 sampai 2250, kotanya makan 1832 sampai 2148. Di luar itu udah ada gunung terrain (sampai 400-an stud), jadi sebagian tebing di desain kemungkinan nggak perlu dibikin lagi.

Fungsi hub yang sekarang (arena merah, lingkaran formasi, dupa, balai, perpustakaan, 10 toko) semuanya ada tempatnya.

## 4. Catatan detailing

Urutan ngecek: siluet dulu, terus bentuk sedang, baru detail kecil. Kalau dari jauh belum enak, jangan nambah ornamen.

**Atap** (yang paling nentuin mewah atau nggak)
- Lengkungnya landai di tepi, makin curam ke bubungan. Jangan segitiga lurus.
- Sudut atap naik *dan* maju keluar. Balai utama naik 5 stud, toko 2 stud. Makin penting bangunannya, makin tinggi.
- Baris genteng bentuk beneran, ujungnya ditutup bulatan. Garis susunan genteng cukup di tekstur.
- Bawah atap harus digarap: kasau, balok lukis, dougong. Di Roblox kamera pemain di bawah, jadi ini yang paling sering kelihatan.
- Sela di antara dougong ditutup papan. Kalau bolong, langit dan lampu dalam tembus jadi garis putih.
- Balkon lantai atas wajib punya tumpuan (dinding + deretan dougong). Jangan ada lantai yang ngambang di atas atap bawahnya.
- Semua ujung bubungan pakai **ikal awan emas**, bukan kepala naga. Ini tanda tangan Lanyun.
- Emas cuma buat bangunan penting. Rumah belakang nggak dapet emas.

**Dinding dan jendela**
- Kisi punya tiga pola: petak, lingkaran, belah ketupat. Lingkaran cuma di bangunan sekte.
- Kertas jendela warnanya nggak rata, dan ada di belakang kisi, bukan nempel.
- Lantai atas selalu lebih kecil dari lantai bawah, dan balkonnya nongol keluar.

**Batu**
- Dinding penahan pakai balok beda ukuran, sela gelap, satu dari empat batu warnanya lebih tua.
- Tiap permukaan datar yang lebar wajib punya tepi: lis, pagar, atau tangga. Nggak ada ujung lantai yang kepotong polos.
- Alas bangunan pakai profil berpinggang (*xumizuo*), bukan kotak.
- Pagar batu lubangnya bundar, ngulang motif cincin.

**Jalan dan barang**
- Tiap toko kelihatan jual apa dari 40 stud: guci giok, kotak, rak isi barang.
- Barang nempel ke dinding. Jalur lari sekitar 10 stud di tiap sisi kanal (9 sampai 19 stud dari sumbu) selalu kosong dari lampu, lapak, dan pot.
- Lampion ikut garis fasad. Di atas sumbu pandang cuma dua tali, sengaja jarang.
- Tulisan papan nama font Ma Shan Zheng (lisensi OFL, boleh dipakai).

**Tumbuhan**
- Ginkgo emas buat dalam kota, pinus gelap buat tebing dan pembingkai. Emas lawan giok-biru itu pasangan warna utamanya.
- Pohon di kota selalu di pot batu, nggak nembus lantai.

**Cahaya**
- Matahari dari kiri depan, setinggi 44 derajat, supaya muka bangunan yang dilihat pemain kena sinar.
- Tempat gelap cuma di kolong atap. Dunia tetap kalem supaya efek pedang es paling terang di layar.
- Kabut rendah di luar tembok, plaza dan balai bersih.
- Malam: lampion tetap kuning-oranye, jangan sampai putih gosong. Yang terang itu lantai dan dinding di sekitarnya.

**Bug = bagian dari detailing**

Desainnya dicek pakai `tools/asset-scripts/KotaLanyun/qa.py` (di bawah 1 menit), dan harus lolos lagi tiap revisi:

| Yang dicek | Hasil awal | Sekarang |
|---|---|---|
| Barang nembus barang lain | 125, terus 2 pohon + 2 lampu di tengah tangga balai | 0 |
| Barang melayang atau amblas | 13 | 0 |
| Jalur dari titik mulai ke balai kehalang | Alas cincin plaza makan jalan 2,5 stud | Bersih di kiri-kanan kanal (12 stud dari sumbu) |
| Lantai putus | Celah 2 stud di ujung atas tangga besar, selokan 3 stud di kaki tangganya | Ketutup |
| Lewat batas wilayah | Pelataran Cincin Langit dan 8 tebing masuk ke Shiqiao | 0 |

Yang belum bisa dicek di Blender: tabrakan karakter, kamera kejepit, dan kedip di HP. Itu dites pas udah di Studio.

## 5. Bug dan beban map sekarang (dicek 27 Des, belum ada yang diubah)

| # | Temuan | Bukti | Saran | Risiko |
|---|---|---|---|---|
| 1 | **`DemonRealm` kepasang dua kali**, persis di tempat yang sama | 2.605 isi x 2, selisih posisi 0 | Hapus salah satu | Rendah, tapi cek dulu script nyari yang mana |
| 2 | Tiap toko di hub mesh-nya sendiri-sendiri | 953 mesh unik dari 2.733 | Modul dipakai ulang (desain baru) | Kerjaan utama |
| 3 | (punya temen) Desa Shiqiao kebanyakan segitiga | 4,87 juta segitiga dan 1.355 draw call di satu sudut pandang | Ringanin pohon (1.976 part) dulu | Sedang |
| 4 | Hub juga di atas patokan | 1,55 juta segitiga, 802 draw call dari spawn (patokan Roblox sekitar 800 ribu dan 600) | Ikut desain baru | Kerjaan utama |
| 5 | Isi `ServerStorage` numpuk backup | 60.660 isi, lebih banyak dari map-nya (45.021). `LembahDuanyunLama2` ada 3 | Pindahin ke file `.rbxm` di laptop, baru hapus | Rendah kalau filenya dicek dulu |
| 6 | Pohon dan batu melayang | Hub 5, Chiyan 1, Lingshou 2, Shiqiao 4 (punya temen). Paling parah pinus hub di (2338, 335, -279), 4,9 stud | Turunin satu-satu | Rendah |
| 7 | Titik NPC numpuk | 6 di hub, 20 total (`TownNPCs.Spots`) | Geser atau hapus dobelnya | Rendah |
| 8 | `Part` lepas tanpa jangkar di (2009, 1293, 5979) | Jatuh terus begitu game mulai | Hapus | Rendah |
| 9 | Bayangan nyala di barang kecil | 237 di hub, 539 di Shiqiao (punya temen), di bawah 3 stud | Matiin `CastShadow` | Rendah |
| 10 | Tabrakan terlalu presisi | DemonRealm 204 x 2, hub 118 | Ganti Box atau Hull | Sedang, cek jalan kaki |
| 11 | Dahan pinus nutupin pandangan spawn | Foto `sebelum_spawn` | Geser pohonnya | Rendah |

Yang dicek dan **aman**: nggak ada lantai hub yang bolong (dites tiap 5 stud), nggak ada permukaan lebar yang tumpang tindih kedip-kedip.
Belum dicek: tembok hantu, area di luar hub dan Shiqiao, HP asli.

Angka diukur di laptop will, mode Play, pakai `SceneAnalysisService`.

**Bukan bug map, tapi kelihatan pas ngecek:** layar "Choose Your Origin" (Mortal / Celestial / Demon) masih muncul pas masuk game. GDD bilang semua pemain mulai fana dan nggak ada layar pilih ras. Will yang mutusin mau dicabut atau GDD-nya yang diubah.

## 6. Versi game: gerbang + pasar (28 Des)

Bandingannya di `gambar/banding_*.jpg` (kiri versi detail, kanan versi game). Hasilnya di `game/`: 43 mesh (`game.blend`), 19 tekstur, dan `pasang.json` (posisi tiap mesh).

| | Versi detail | Versi game |
|---|---|---|
| Segitiga gerbang + pasar kalau semuanya kelihatan | 1,63 juta | 338 ribu |
| Mesh unik | ratusan modul | 43, dipasang 170 kali |
| Mesh terbesar | 98 ribu (nggak bisa masuk Roblox) | 19.062 (batas Roblox 20.000) |

**Yang tetap bentuk asli:** baris genteng, kasau, ikal atap, pagar, siku atap, isi rak toko, lampion. Ini yang bikin siluet.
**Yang pindah ke tekstur:** kisi jendela, bingkai pintu, balok lukis, papan nama, balok batu tembok, ukiran awan gerbang, butir cincin giok. Kedalamannya ikut dipanggang ke normal map, jadi masih kena cahaya.

**Detailing yang ketemu dan dibenerin di tahap ini** (yang bertanda * itu kurang dari desainnya, jadi versi detail ikut dibenerin):

| Masalah | Kenapa penting |
|---|---|
| Segitiga pelana dan separuh kasau mukanya kebalik * | Blender tetap nampilin, Roblox nggak. Atapnya bakal bolong |
| Celah 0,9 stud di kaki pelana atap toko, dan ujung atap tanpa lis * | Langit kelihatan dari bawah teritis |
| Menara segi delapan ada celah di samping tiang dan di atas balok * | Cahaya tembus |
| Kain spanduk depan-belakang saling nembus | Kotak hitam di kain |
| Ujung tembok kota kopong | Kelihatan dari samping |

`game.py` ngecek sendiri tiap jalan: 30 ribu sinar per mesh dari setinggi pemain sampai udara, nyari muka yang kelihatan dari belakang. Yang masih banyak muncul di laporan cuma dua, dan wajar: lubang gerbang (ketutup cincin giok, mesh terpisah) dan kaki jembatan yang ada di bawah tanah. Sisanya kecil, di bawah 0,6% sinar per mesh: sambungan antar ruas tembok, atap lampu batu, sela genteng. Belum dibenerin satu-satu.

**Yang belum terbukti:** semua gambar masih render Blender. Cahaya, draw call, dan tampilan di HP baru bisa diukur pas udah di Studio.

**Catatan buat pasang di Roblox**
- Mesh daun ginkgo wajib `DoubleSided`, dan `SurfaceAppearance`-nya pakai `AlphaMode = Transparency`. Mesh lain jangan, kainnya udah dibikin dua sisi.
- Semua bangunan pakai satu atlas 2048. Jangan bikin `SurfaceAppearance` beda-beda per toko, nanti nggak bisa digabung gambarnya.
- Lampion: teksturnya punya mask nyala. Cahaya ke sekitar tetap butuh `PointLight`, cukup 1 per 2-3 lampion.

**Place tes (28 Des, izin will: "boleh, upload aja terus pasang di place kosong")**

Izinnya cuma buat 43 mesh dan 19 tekstur ini, dan cuma buat place tes. Bukan buat map asli, revisi, atau area lain.

- File: `KotaLanyun_v1/KotaLanyun_tes.rbxl` (lokal, belum pernah di-publish). Isinya tanah, titik mulai, cahaya, dan alat pasang di `ServerStorage.LanyunAlat`.
- `ekspor.py` ngubah `game.blend` jadi 3 GLB (`Lanyun_Toko`, `Lanyun_Bangunan`, `Lanyun_Properti`) plus `pasang_data.lua`. `studio/Pasang.lua` yang masang: nebak arah dan skala impor sendiri, terus dicek lawan ukuran di Blender.
- Udah dicoba pakai kotak pengganti: 170 mesh, 338.349 segitiga, letaknya pas. Jalan kaki lolos dari titik mulai, lewat gerbang, ke ujung pasar, nyebrang jembatan kecil, dan keluar dari kanal. Lantai dicek di 11.524 titik, nggak ada yang bolong.
- **Udah di-upload dan kepasang di place tes (28 Des sore).** 3 model + 19 gambar, semuanya lolos moderasi, nomornya di `tools/asset-scripts/KotaLanyun/aset_id.json`. 170 mesh kepasang, meleset paling jauh 0,001 stud dari desain. Studio muter model yang baru masuk ngikutin arah kamera editor; `Pasang.lua` udah ngatasin itu.
- Tampilan disetel sampai deket sama render Blender: `gambar/studio_vs_blender.jpg`, suasana sore dan malam: `gambar/studio_suasana.jpg`. Ganti suasana: `require(game.ServerStorage.LanyunAlat.Pasang).cahaya("desain" / "Lanyun" / "malam")`.

| Diukur di Play, laptop will, jendela 1542x718 | Draw call (+ bayangan) | Segitiga (+ bayangan) | GPU |
|---|---|---|---|
| Titik mulai | 50 (+32) | 339 ribu (+51 ribu) | 2,2 ms |
| Dalam pasar | 37 | 262 ribu | 2,0 ms |
| Dari ujung pasar ke gerbang | 51 (+16) | 343 ribu (+25 ribu) | 2,2 ms |
| Dari atas | 51 (+16) | 350 ribu (+25 ribu) | 1,9 ms |

144 FPS (mentok di batas layar), tekstur 78 MB. Itu baru gerbang + pasar tanpa NPC, monster, dan bagian kota lain. HP belum dites. Kesepuluh toko udah dites nahan karakter, jalan dari titik mulai ke ujung pasar lancar.

Catatan detailing dari foto di Roblox:

| Yang kelihatan | Status |
|---|---|
| Titik-titik nyala di cincin gerbang (petak tetangga di atlas bocor dari jauh) | Beres di `Pasang.lua`: 12 mesh yang nggak punya kaca atau lampion dicabut tekstur nyalanya |
| Air kanal mantulin langit sampai toskanya ilang | Beres: bahan diganti dari Glass |
| Batu putih kepanasan, bayangan kebiruan, lampion pucat | Beres di setelan cahaya |
| Titik hitam di pinggir umbul-umbul putih | Beres di revisi 2, kepasang di place tes |
| Batu tepi kanal, jembatan kecil, dan kaki lampu polos dari dekat | Beres di revisi 2, kepasang di place tes |
| Dinding dalam cincin giok buram dari dekat, polanya kecermin | Beres di revisi 2, kepasang di place tes |
| Ujung kanal di bawah gerbang kebuka | Beres di pelataran depan, kepasang di place tes |

**Revisi 2 (28 Des malam, folder `game_v2/`, kepasang di place tes)**

Izin will: "boleh, upload aja terus pasang di place tes". 3 model + 11 gambar di-upload, semuanya lolos moderasi, nomornya di `aset_id.json` (14 tekstur lain dipakai ulang). 194 mesh kepasang, meleset paling jauh 0,002 stud dari Blender. Folder `game/` = versi lama. Izin ini cuma buat place tes; map asli dan area lain tetap butuh izin baru.

| Diukur di Play, laptop will, jendela 1258x718 | Draw call (+ bayangan) | Segitiga (+ bayangan) | GPU |
|---|---|---|---|
| Titik mulai | 57 (+32) | 344 ribu (+51 ribu) | 2,7 ms |
| Dalam pasar | 43 | 265 ribu | 2,4 ms |
| Dari ujung pasar ke gerbang | 58 (+16) | 348 ribu (+25 ribu) | 3,0 ms |
| Dari atas | 58 (+16) | 355 ribu (+25 ribu) | 2,6 ms |

140-144 FPS, tekstur 89 MB (dulu 78). Waktu diukur ada dua Studio kebuka, jadi angka GPU nggak bisa dibandingin mentah sama tabel di atas. Tes jalan lolos: gerbang, ujung pasar, nyebrang jembatan kecil, keluar kanal, sepuluh toko nahan karakter, 11.395 titik lantai nggak ada yang bolong. Foto: `gambar/studio_revisi2.jpg`.

Upload dari place lokal: place yang belum di-publish nggak punya izin upload sendiri, jadi upload-nya lewat jendela Studio map asli (isinya nggak diubah), dan tiap folder baru harus ditambahin will di Local file access.

| Yang dibenerin | Caranya |
|---|---|
| Batu polos | Satu lembar tekstur `batu` 1024 (18 x 18 stud, 57 px/stud) isi potongan siap tempel: tepi kanal, tapak jembatan, lis, panel awan, pita pot, muka tiang, kuncup teratai. Semua balok dikasih serong tipis yang warnanya aus. Garis air dan lumut cuma di sisi yang kena air |
| Yang ikut pakai | Tepi kanal, jembatan kecil + pagar, lampu batu, pot ginkgo, umpak umbul-umbul, fondasi toko. Kalau cuma tiga yang diganti, sebelahnya jadi kelihatan paling polos |
| Giok buram + kecermin | Tekstur `giok` sendiri (54-60 px/stud, dulu 24). UV dihitung keliling cincin, jadi nggak ada lagi garis cermin. Ada pita ukiran awan di dua ujung lubang |
| Titik hitam di kain | Celah setipis rambut antar segitiga: sisi belakang kain digeser per segitiga, jadi lipatannya kebuka. Sekarang digeser bareng per titik (`VN` di `rakit()`) |
| Titik hitam di lis putih balok | Piksel paling pinggir petak atlas kena sinar bake yang nyerempet tepi, hasilnya putus-putus. Sekarang piksel pinggir diambil dari sebelah dalamnya (`isi_tepi()`) |
| Warna petak tetangga tumpah | Atlas dipanggang dua gelombang, dan pinggiran gelombang pertama nimpa petak gelombang kedua. Sekarang tiap petak diisi dan dikasih pinggiran 5 px dari warnanya sendiri |
| Cincin di kain putih kebaca kayak penyok | Warnanya biru, dulu putih di atas putih. Sekarang bordiran rata yang ngikutin lipatan kain; dulu pipa bulat, sisi pipanya jadi piksel gelap putus-putus |

Bug bentuk yang ketemu pas motret dari dekat, ikut dibenerin:

| Bug | Sekarang |
|---|---|
| Pagar jembatan kecil cuma punya tiang di satu ujung | Tiang di dua ujung, plus dua tiang tengah |
| Tiang pagarnya gantung 0,4 stud di luar batu jembatan | Berdiri di atas batu |
| Pagar lurus padahal jembatannya melengkung | Pagarnya naik ngikutin lengkung |
| Pojok batu kaki gerbang nongol ke dalam lubang gerbang * | Mulai di luar cincin |
| Muka cincin giok (butir + lis emas) masuk 1,2 stud ke dalam tembok gerbang, jadi nggak pernah kelihatan * | Cincin ditebelin 17,5 jadi 18,9 stud, bidang berbutirnya 1,4 stud di depan tembok |
| Balok emas atas gerbang persis sejajar muka cincin, rawan kedip * | Cincin lewat di depan balok |

Tanda * = salah dari desain awal, jadi versi yang kepasang di place tes juga kena.

Angkanya: 343.145 segitiga (v1 338.349), 50 mesh unik (v1 43), mesh terbesar di bawah 20.000. Tekstur nambah 6 (`batu` + `giok`), atlas turun dari 30 ke 26 px/stud. Gambar sebelum/sesudah: `Map/KotaLanyun_v1/gambar/revisi2_batu.jpg`, `revisi2_gerbang.jpg`, `revisi2_titik_hitam.jpg`, `revisi2_pasar.jpg`.

Sisa revisi 2 (batang ginkgo polos, ujung kanal kebuka, bercak gelap di pucuk panji gerbang) diberesin bareng pelataran depan di bawah. HP belum dites.

**Pelataran depan gerbang (29 Des, folder `game_v3/`, kepasang di place tes)**

Idenya: pemain muncul di dalam cincin pertama. Pulau batu bundar dikelilingi kolam cincin, dan jalannya lurus nunjuk ke gerbang bulan, jadi bentuk cincin kebaca dari detik pertama. Kodenya di `pelataran.py`, tekstur barunya di `tekstur.py`.

| Bagian | Detailing |
|---|---|
| Lantai Sembilan Cincin | Ukiran batu + giok garis tengah 52 stud. Teksturnya seperempat lingkaran yang dipasang 4 kali diputer, jadi tajam tapi cuma satu gambar 1024. Lis logamnya punya peta logam sendiri |
| Kolam cincin + pagar | Bibir batu, pagar berlubang cincin, tiang berkuncup teratai, dua jembatan (depan dan belakang) |
| Empat tiang upacara (huabiao) | Berdiri di kolam, dililit pita emas, papan awan dua sisi, cincin giok di pucuk. Sudutnya 50/130/230/310 derajat biar dari titik mulai nggak nutupin panji gerbang |
| Sumber air | Cincin giok berdiri yang ngeluarin air ke kanal. Ini yang nutup ujung kanal di bawah gerbang, dan ngejelasin airnya datang dari mana |
| Jalan masuk | Batu besar di tengah, pita awan gelap di tepi |
| Tanaman | 8 pinus (2 bentuk) dan 36 semak dari kartu daun, batang pakai tekstur kulit kayu |

Bug yang ketemu dan dibenerin di tahap ini:

| Bug | Sekarang |
|---|---|
| Atap lampu batu dari dekat: baris genteng saling nembus, ikalnya segi enam, ada celah tembus pandang di bawah teritis (bawaan revisi 2) | Kepala lampu dibikin ulang: genteng dari tekstur, ikal halus, balok penutup celah, kisi bercincin |
| Kain panji, umbul-umbul, dan tenda belang segitiga dari dekat * | Kain di model detail dua lapis yang nempel persis, jadi arah cahayanya saling batal dan bake kadang kena sisi belakang yang gelap. Sekarang satu lapis, dan lipatannya sama persis dengan kain ringannya biar nggak ada selisih yang jadi belang |
| Bercak gelap di pucuk panji gerbang | Model detailnya sekarang sama runcing sama kain ringannya |
| Batang ginkgo prisma cokelat polos | Batang bulat bertekstur kulit kayu, sama kayak pinus |
| Celah segitiga di pojok lubang pagar | Sudut lubang dihitung dari lebar petak yang asli |
| Ujung depan jalan masuk kopong, kelihatan garis hitam dari titik datang | Dikasih batu bibir. Pengecek sekarang juga nembakin 60 ribu sinar dari segala arah buat nyari celah yang tembus ke bawah lantai |
| Cincin di umbul-umbul putus di lipatan | Bordiran dihitung dari segitiga kainnya, bukan dari lengkung halusnya |
| Muka emas kebalik di lis cincin dan tepi papan awan | Arah muka ditentuin otomatis (`polos()`) |

Tanda * = salah dari desain awal, jadi versi di place tes juga kena.

Angkanya: seluruh gerbang + pasar + pelataran 400.479 segitiga (revisi 2: 343.145), 72 mesh unik (50), 296 mesh terpasang (194), mesh terbesar 19.028. Pelatarannya sendiri 41 ribu segitiga, sisanya dari lampu dan batang ginkgo yang baru. Anggaran dari titik mulai 800 ribu, jadi masih setengahnya, tapi draw call baru ketahuan pas diukur di Studio.

`cek_pelataran.py` (1-2 detik): 12.204 titik lantai nggak ada yang bolong, 0 sinar tembus ke bawah lantai, 0 barang saling nembus, 0 yang nyemplung ke kolam. Muka kebalik yang kelihatan: 7 dari 60 ribu sinar, sambungan tipis di atap lampu dan cincin sumber air.

Gambar: `gambar/pelataran_*.jpg`.

Rumput di gambar `pelataran_*.jpg` cuma pengganti dari Blender. Buat map asli: tanah di bawah kolam cincin harus digali sampai -1, soalnya permukaan airnya di -0,35.

**Di Studio (29 Des).** Izin will: "boleh, upload aja terus pasang di place tes". 1 model (`Lanyun_Pelataran`, termasuk lampu batu dan pot ginkgo yang berubah) + 15 gambar (11 tekstur baru: `medali`, `kipas`, `kulit`, `daun_hijau`; 4 lembar atlas yang dipanggang ulang), semuanya lolos moderasi, nomornya di `aset_id.json`. Mesh lain nggak diulang, letak petak atlasnya persis sama dengan `game_v2/`. 296 mesh kepasang, meleset paling jauh 0,001 stud. Izin ini cuma buat place tes.

| Diukur di Play, laptop will, jendela 1542x718 | Draw call (+ bayangan) | Segitiga (+ bayangan) | GPU |
|---|---|---|---|
| Titik mulai | 74 (+19) | 372 ribu (+31 ribu) | 2,2 ms |
| Jalan masuk | 76 (+43) | 397 ribu (+60 ribu) | 2,2 ms |
| Dalam pasar | 44 | 268 ribu | 2,2 ms |
| Dari ujung pasar ke gerbang | 79 (+15) | 404 ribu (+24 ribu) | 2,3 ms |
| Dari atas | 79 (+23) | 412 ribu (+36 ribu) | 2,2 ms |

144 FPS (mentok di batas layar), tekstur 67 MB. HP belum dites. Tes jalan lolos: turun-naik tangga depan, lewat gerbang ke pasar dan balik, muter lewat belakang cincin sumber, pagar + tiang + cincin nahan karakter, kecebur kolam bisa lompat keluar. 2.935 titik lantai nggak ada yang bolong. Foto: `gambar/studio_pelataran_*.jpg`.

| Yang ketemu di Studio | Status |
|---|---|
| Nyala lampu batu jadi kuning neon | Beres di `Pasang.lua` (setelan nyala sendiri, lebih hangat) |
| Titik gelap di sambungan lantai pelataran dan pasar | Beres: dikasih alas tipis di bawah sambungannya |
| Garis tegak di langit suasana "Lanyun" | Gambar langit kiri dan kanan ketuker. Asalnya dari map asli, di `ReplicatedStorage.ZoneSkies.LanyunSky` (dipasang `ZonaLookV3`). **Beres di dua-duanya**: place tes 29 Des, map asli 31 Des atas izin will (versi 941, cuma dua gambar itu). Foto: `gambar/langit_lanyun_sebelum_sesudah.jpg` |
| `ShiqiaoSky` di map asli juga patah di sudutnya | **Belum diubah, wilayah temen will.** Penyebabnya sama: dicoba tuker `SkyboxLf` sama `SkyboxRt` di sesi Play, garis tegaknya hilang. Sisa satu sambungan miring di gambar atas (`SkyboxUp`). `HeavenSky` dan `IronSky` dilihat di satu sudut, aman |
| Air di sumber kanal diam | Beres 31 Des di `Pasang.lua` (`P.air`), tanpa upload: garis jatuh, percikan, kabut, riak, sekitar 60 partikel hidup. Beberapa tetes malah naik ke langit, petunjuk kecil soal air terbalik di Cincin Langit. Terukur 84 draw call dan 2,3 ms GPU di depan sumber (laptop will) |
| Malam: giok dan batu di terowongan gerbang jadi kuning rata | Beres 31 Des: lampu gerbang 1,6 dan 1,4 jadi 0,6 |
| Pinus lebih gelap dan kebiruan dari Blender, dari jauh kebaca kayak daun lebar | Baru ditolong pakai pewarna hangat. Beresnya butuh tekstur `daun_hijau` yang lebih terang di upload berikutnya |
| Pagar dan batu tepi jadi tembus pandang pas kamera skill | Itu kerjaan `SkillCameraGuard` (aturan kamera skill), bukan bug. Tapi pagarnya satu mesh, jadi yang pudar sekeliling pulau. Kalau pelataran bakal dipakai berantem, pagarnya perlu dipecah |

**Tangga besar + tembok teras (31 Des, folder `game_v4/`, kepasang di place tes)**

Idenya: satu naga giok nanjak bareng pemain. Ekornya keluar dari ukiran ombak di kaki tangga, badannya nembus cincin giok di bordes, kepalanya nunggu di ujung atas dan nengok ke bawah, ke orang yang lagi naik. Dari jembatan terakhir di pasar, cincin bordes, cincin plaza, dan Cincin Langit sejajar jadi tiga lapis. Kodenya di `tangga.py`, tekstur barunya `tangga()` dan `jeram()` di `tekstur.py`.

| Bagian | Detailing |
|---|---|
| Anak tangga | 2 x 16 anak, naik 0,81 maju 1,28 stud. Hidungnya nonjol 0,1 dan diserong biar tiap anak punya garis bayangan. Karpet batu gelap berukir awan lebar 4,4 di tengah tiap jalur, nyambung sampai plaza |
| Lereng tengah | Papan batu gelap: ombak dan tiga puncak karang di dasar, awan ruyi di atasnya. Dua parit di kiri kanan airnya **nanjak**, ada palang serong di dasarnya biar beriak. Kanal pasar pecah dua di kaki lereng |
| Naga giok | Panjang badan 72 stud. Sisiknya dari tekstur dan ukurannya ikut mengecil ke ekor, perutnya pelat gading, sirip punggung emas, empat kaki bercakar, mata nyala. Mutiara yang biasanya dikejar naga diganti cincin giok, ciri khas Lanyun |
| Pagar | Ikut miring sama tangganya, lubangnya tetap bentuk cincin. Ujung bawahnya batu genderang cincin giok, tiang pojoknya lebih besar |
| Sisi tangga | Batu susun, pita awan ikut nanjak, papan awan + cincin giok di bawah bordes |
| Tembok teras | Modul 16,1 stud: kaki kelopak teratai, tiang berukir awan, papan awan bercincin selang-seling, lis bertingkat, 14 pancuran kepala naga batu di bibir atas |
| Rumah air (2) | Airnya keluar dari lubang cincin giok besar, jatuh dua lapis ke kolam. Atap teritis genteng dengan ujung naik |
| Kolam teratai (2) | Bibir batu berukir, daun berkelompok (bukan disebar rata), 9 bunga termasuk kuncup, batu kali basah di bawah air terjun |

Bug yang ketemu dan dibenerin di tahap ini:

| Bug | Sekarang |
|---|---|
| Segitiga tembok nongol di atas bordes, kelihatan dari samping | Sisi tangga dipotong di garis hidung yang bener |
| Celah 0,4 stud di atas papan cincin rumah air, tembus ke belakang tembok | Ditutup batu, kolong teritis dikasih tutup |
| Tiang pagar dobel di pojok atas tangga | Tiang pagar teras dipasang terpisah, jadi nggak numpuk sama tiang tangga |
| Ukiran awan dan kelopak di lis tembok kepotong tiap sambungan modul | Satu modul pas 6 papan awan dan 14 kelopak utuh |
| Garis gelap tipis melintang di badan naga tiap 10 stud | Warna gambar sebelahnya bocor di sambungan tekstur sisik; sambungannya digeser dari pinggir gambar |
| Emas di cincin besar belang per potong | Mesh baru ngambil bagian tengah contoh warna emas. Mesh lama nggak diubah |
| Pinggir daun teratai bolong dilihat dari samping | Pinggirnya dibikin turun ke air |
| Palang di parit air kebaca kayak panah putih dari jauh | Diganti batu basah gelap yang kerendam, jadi cuma kelihatan beriak |

Angkanya: seluruh gerbang + pasar + pelataran + tangga 540.239 segitiga (sebelumnya 400.479), 115 mesh unik (72), 555 mesh terpasang (296), mesh terbesar 19.028. Set barunya sendiri 114 ribu segitiga di 43 mesh, yang terbesar badan + kepala naga 16.680. **Mesh lama nggak ada yang berubah**, jadi nanti cukup upload 1 model dan 4 gambar. Sisa anggaran ke 800 ribu tinggal 260 ribu buat plaza, balai, Cincin Langit, dan kuil tebing, jadi bagian itu harus lebih hemat, atau tangga dan bagian belakang jangan dimuat bareng.

`cek_tangga.py` (sekitar 15 detik): 9.000 titik lantai nggak ada yang bolong, 70 ribu sinar nggak ada yang tembus ke bawah tangga atau ke belakang tembok, 0 barang saling nembus. Muka kebalik yang kelihatan: 13 dari 90 ribu sinar (kelopak bunga, mulut naga, dahan pinus). Permukaan nempel: 17 dari 90 ribu titik, hampir semuanya di dalam benda yang saling nyatu.

Gambar: `gambar/tangga_*.jpg`. Plaza, balai, cincin besar, tebing, orang, dan semak daun lebar di gambar itu masih versi detail rev 0.

**Di Studio (31 Des).** Will bilang "udah cocok" waktu ditanya boleh upload + pasang di place tes. 1 model (`Lanyun_Tangga`) + 4 gambar (`tangga` warna/normal/kasar, `jeram`), semuanya lolos moderasi, nomornya di `aset_id.json`. 555 mesh kepasang, meleset paling jauh 0,007 stud dari Blender. Izin ini cuma buat place tes.

| Diukur di Play, laptop will, kualitas 21, jendela 1542x718 | Draw call (+ bayangan) | Segitiga (+ bayangan) |
|---|---|---|
| Titik mulai | 160 (+16) | 498 ribu (+25 ribu) |
| Ujung pasar ke tangga | 113 (+24) | 211 ribu (+37 ribu) |
| Kaki tangga | 93 (+24) | 121 ribu (+37 ribu) |
| Kolam teratai | 48 | 44 ribu |
| Puncak tangga ke gerbang | 122 (+24) | 484 ribu (+37 ribu) |
| Dari atas | 134 (+16) | 337 ribu (+25 ribu) |

Tekstur 62 MB, partikel sekitar 210. Angka ini diambil sebelum tiga lampu giok/naga dipasang. **Semua angka di tabel ini sementara, dan waktu GPU + FPS belum keukur**: jendela Studio-nya di belakang jendela lain (will lagi pakai laptopnya), padahal ngukur yang bener harus di depan. HP belum dites. Titik mulai naik dari 84 ke 160 draw call karena tangga kelihatan lewat lubang gerbang; kelihatannya masih aman, tapi ini tempat pertama yang dipangkas kalau HP berat.

Tes jalan lolos: naik dan turun dua sisi, mepet pagar dalam dan luar (nggak pernah melayang), pagar + tembok + sisi tangga nahan karakter, kecebur parit dan kolam bisa lompat keluar. 18.320 titik lantai nggak ada yang bolong.

| Yang dibikin / ketemu di Studio | Status |
|---|---|
| Anak tangga | Tabrakannya lantai miring tak terlihat, jadi jalan dan kameranya nggak kegeruduk tiap anak |
| Air diam | Beres: `arus()` di `Pasang.lua` geser gambar `jeram` di atas Beam. Air terjun jatuh, dua parit di lereng **nanjak**, plus butiran cahaya yang ikut naik, percikan, kabut, riak |
| Pita Beam berdiri tegak (ujungnya kayak cakar) | Beres. Lebar Beam ngikutin sumbu **Y** attachment, bukan menghadap ke Y |
| Palang di dasar parit kebaca kayak panah jalan | Beres: lembar airnya digeser 0,17 stud, palangnya kerendam |
| Malam: kolam gelap total, naganya tenggelam | Beres: cahaya giok dari mata air, lampu hangat di kepala naga, lampu giok di cincin bordes. Siang hampir mati |
| Plaza belum ada | Dulu diganti balok polos `PlazaSementara`; 31 Des sore udah diganti plaza beneran |

Gambar: `gambar/studio_tangga_*.jpg`, airnya gerak di `gambar/studio_tangga_air.mp4`.

Belum: HP, waktu GPU, dan di map asli tanah di bawah kolam + kaki parit harus digali sampai -1.

**Plaza (31 Des, folder `game_v5/`, udah di-upload dan kepasang di place tes)**

Idenya: air dari tangga nggak berhenti di tepi. Dua paritnya masuk plaza lewat bawah ambang batu, jalan lurus nembus cincin kedua, pecah jadi parit bundar yang ngelilingin dupa, terus nyatu lagi ke arah balai. Jadi pemain tinggal ngikutin air. Kiri buat duel, kanan buat formasi, dua balai di ujungnya. Kodenya di `plaza.py`, tekstur barunya `plaza()` dan `pusar()` di `tekstur.py`, huruf prasasti dari `huruf.py`.

| Bagian | Detailing |
|---|---|
| Cincin kedua | Butir giok dan lis emas di dua muka, ukiran awan di dinding dalam dan luar, berdiri di alas teratai dengan batu penjepit berbentuk awan dan ikal emas. Lubang jalannya 25 stud (rev 0: 23) |
| Altar + dupa | Tiga undakan bundar, dupa perunggu yang tingginya hampir 15 stud sampai ujung batang dupanya: pita ukir dengan patina hijau, telinga cincin giok, kaki berikal, tiga batang dupa raksasa yang ujungnya nyala |
| Arena duel (kiri) | Lantai ukir delapan lengan awan berputar ke giok di tengah, alas kelopak teratai, pagar bercincin, tangga di dua sisi, genderang, dua rak senjata, empat panji |
| Lingkaran formasi (kanan) | Delapan trigram susunan Fuxi, garisnya nyala giok, delapan tugu berpuncak cincin. Nggak dipagar, jadi bisa dimasukin dari mana aja |
| Balai Kitab 藏经阁 + Balai Seratus Tempaan 百炼阁 | Dua lantai, atap biru, papan nama emas, teras berpagar. Balai kitab dijaga dua prasasti 九环承天 / 一水归云 ("sembilan cincin menopang langit, satu air pulang ke awan"), balai obat dijaga dua tungku pil yang mulutnya nyala |
| Lampu | 14 lampu batu: cincin giok yang nahan mutiara nyala, jadi beda dari lampion pasar |
| Lantai | Ubin yang arah susunnya ganti tiap petak, pita awan gelap yang ngebagi plaza jadi petak, karpet ukir di sumbu yang nyambung dari tangga |
| Sisanya | 6 ginkgo tua, 4 petak batu + pinus, 8 bangku, tembok samping dengan tiang cincin, 4 pilar pojok |

Beda dari rev 0 (letak dan fungsinya tetap): parit digeser ke tengah biar nyambung sama parit tangga; arena dan formasi dikecilin dari jari-jari 30 jadi 26 dan balai mundur 5 stud, soalnya di rev 0 panggungnya nyenggol tangga balai.

Bug yang ketemu dan dibenerin di tahap ini:

| Bug | Sekarang |
|---|---|
| Arena duel nggak punya tangga, pemain harus lompat * | Tangga di timur dan barat, naik 0,75 per anak |
| Lantai dua balai samping ngambang di atas genteng * | Berdiri di kotak kayu berlis |
| Lampu berdiri pas di ujung jembatan belakang | Digeser ke luar jalur |
| Lantai di bawah tangga balai utama kosong | Lantai diterusin sampai kaki teras |
| Ujung pipi tangga kebuka, kelihatan dari atas panggung | Ditutup, sisi luarnya dikasih pita ukir |
| Sisi kaso atap sebidang sama lengan dougong, rawan kedip | Atap digeser 0,03 stud |
| Dasar dupa dan tungku bolong | Ditutup |
| Garis setipis rambut (0,06 stud) di sela batu jembatan parit, tembus ke bawah. Bibir parit di bawahnya kebuang otomatis karena dianggap nggak kelihatan | Batunya dirapatin. Pengecek sekarang nyisir jembatan tiap 0,01 stud |
| Celah 0,15 stud di sekeliling alas dupa | Lantai altar diterusin ke bawah alasnya |
| Coretan huruf 天 meleber ke bingkai prasasti | Hurufnya dikecilin, `huruf.py` sekarang nolak huruf yang kena tepi |

Tanda * = salah dari desain awal.

Angkanya: seluruh gerbang sampai plaza 682.203 segitiga (sebelumnya 540.239), 183 mesh unik (115), 881 mesh terpasang (555). Plazanya sendiri 142 ribu, mesh terbesarnya 12.798. **Mesh lama nggak ada yang berubah**, jadi nanti cukup upload 1 model (`Lanyun_Plaza`) dan 8 gambar. **Sisa ke batas 800 ribu tinggal 118 ribu**, padahal balai utama, Cincin Langit, dan kuil tebing belum. Batas itu buat yang kelihatan dari titik mulai, jadi sebelum balai dikerjain harus diukur dulu di Studio seberapa banyak plaza yang ikut kegambar dari sana.

`cek_plaza.py` (sekitar 20 detik): 36.798 titik lantai nggak ada yang bolong, 11 jalur kaki langkah tertingginya 0,80 stud, 60 ribu sinar nggak ada yang tembus ke bawah lantai, 0 barang saling nembus. Muka kebalik: 18 dari 90 ribu sinar, semuanya dari kamera yang nyelip di teritis atau papan nama. Permukaan nempel: 5 dari 110 ribu titik, kebanyakan di bawah teritis.

Gambar: `gambar/plaza_*.jpg`. Balai utama, menara, Cincin Langit, tebing, dan orang di gambar itu masih versi detail rev 0.

### Di Studio (31 Des sore)

Will ngizinin upload + pasang set ini di place tes. 1 model + 8 gambar, semuanya lolos moderasi, ID di `aset_id.json`. Kepasang 881 mesh, 682.203 segitiga, sama persis dengan Blender, letaknya meleset 0,001 stud.

| Yang dibikin / ketemu di Studio | Status |
|---|---|
| Tabrakan | Dicocokin sama bentuk mesh di 6.897 titik (tiap 2,6 stud): nggak ada yang bolong. Delapan rute jalan lolos, langkah tertinggi 0,8 stud |
| Kaki ngambang di tanah taman (0,4 stud), pot ginkgo (0,6), tangga balai; pagar arena ketinggian 0,8 | Beres, tabrakannya disamain sama mesh. Pot sekarang bundar, termasuk yang di pasar |
| Air parit | `airPlaza()`: arusnya jalan dari tangga, pecah ngelilingin altar, nyatu lagi. Ada tetes yang naik |
| Dupa | `asapDupa()`: tiga batang ngebul tipis, ujungnya membara |
| Garis formasi | `Neon`. Warnanya harus (62, 191, 110) biar di layar jadi hijau giok, soalnya Neon ngangkat biru kuat |
| Arena gelap total pas malam | Dikasih cahaya bulan tipis |
| Gambar batu di jembatan parit ketarik nyamping, kayak serat kayu | Beres, model `Lanyun_Plaza` di-upload ulang dan gantiin yang lama di place tes (izin will, 31 Des). `balok()` di `game.py` dulu nganggep batunya selalu manjang ke arah y. Yang berubah cuma `Plaza_Kanal__batu`. Model versi pertama (101589391388762) nggak dipakai lagi. Gambar: `gambar/plaza_jembatan_sebelum_sesudah.jpg` |
| Ujung utara plaza | Pijakan polos `BalaiSementara` di `TanahTes`, sampai teras balai utama jadi |

| Dilihat dari | Draw call | Segitiga |
|---|---|---|
| Titik mulai | 221 (sebelum plaza: 160) | 586 ribu (sebelum plaza: 498 ribu) |
| Tengah pasar | 216 | 389 ribu |
| Puncak tangga ke plaza | 89 | 129 ribu |
| Sudut plaza, lihat semuanya | 212 | 578 ribu |
| Altar ke gerbang | 139 | 476 ribu |

Tabel di atas belum ngitung bayangan (jendela Studio-nya di-minimize waktu itu). Angka yang bener ada di tes Play di bawah. Dari titik mulai sisa sekitar 200 ribu segitiga ke batas 800 ribu, dan balai utama + Cincin Langit pasti kelihatan dari sana: dua-duanya harus punya versi ringan buat jarak jauh.

Gambar: `gambar/studio_plaza_*.jpg`.

### Tes Play pakai karakter (31 Des malam)

| Laptop will, kualitas 21, jendela 1542x718, siang | Draw call (+ bayangan) | Segitiga (+ bayangan) | GPU | FPS |
|---|---|---|---|---|
| Titik mulai | 252 (+8) | 592 ribu (+12) | 3,2 ms | 142 |
| Tengah pasar | 223 (+16) | 401 ribu (+25) | 3,0 ms | 142 |
| Puncak tangga ke plaza | 126 (+24) | 170 ribu (+37) | 2,7 ms | 143 |
| Altar | 87 (+32) | 84 ribu (+50) | 2,5 ms | 144 |
| Sudut plaza, lihat semuanya | 243 (+16) | 612 ribu (+25) | 3,0 ms | 143 |
| Utara ke gerbang | 234 (+24) | 628 ribu (+37) | 2,8 ms | 144 |

Bingkai terlama 11 ms. Malam (78 lampu) 137-144 FPS. Tekstur 69 MB. Ini kota kosong: belum ada NPC, monster, atau efek pedang. **HP belum dites.**

| Bug yang cuma ketahuan pas dimainin | Status |
|---|---|
| Pemain bisa ngelangkahin pagar plaza (jatuh dari kota) dan pagar arena | Beres. Karakter Roblox otomatis naik ke apa pun yang tingginya di bawah 2,5-an stud. **Aturan: tabrakan pagar minimal 3,2 stud di atas lantai**, walau mesh-nya lebih pendek. 44 titik pagar dites, nggak ada yang tembus |
| Kamera masuk ke tembok, lantai, atap, dan kepala naga | Beres. Kamera bawaan cuma berhenti di part yang Transparency-nya di bawah 0,25, jadi kotak tabrakan tak terlihat ketembus. Sekarang 378 dari 1.266 kotak nahan kamera (`tahanKamera()`: Transparency 0 + `SpecialMesh` skala nol, tetap nggak kelihatan). Ditambah penahan di atap rumah, tritisan toko dan balai, kepala naga |
| Pemain bisa masuk setengah badan ke pilar toko dan rumah | Beres. Pilarnya nonjol 0,9 stud dari dinding, kotaknya sekarang ikut |

Kamera dicek di 2.450 titik yang bisa diinjak x 48 arah (117.600), pakai segitiga mesh asli: yang nembus benda tebal turun dari 2.742 jadi 434 arah (0,4%). Sisanya tiang lampu, batang pohon, dan pagar, sengaja dibiarin biar kamera nggak loncat tiap lewat benda ramping. Penahan kepala naga dipanjangin lagi sesudah hitungan itu dan dicek dari puncak tangga. Tujuh rute di plaza, dua sisi tangga, lorong belakang toko lancar; kecebur parit bisa lompat keluar.

Gambar: `gambar/studio_plaza_pemain.jpg`, `gambar/kamera_naga_sebelum_sesudah.jpg`.

Ngulang: `blender -b --factory-startup -P game.py -- <folder game>` (2-4 menit). Kalau cuma ganti bentuk yang nggak dipanggang, tambahin `2048 rakit` (10-30 detik). Lihat satu mesh dari dekat: `lihat.py`.

## 7. Urutan masuk Studio

1. Map lama nggak dihapus. Hub baru dibangun di place terpisah dulu, biar map temen aman.
2. Versi game: gerbang + pasar udah kepasang di place tes, pelataran depan juga, tangga besar dan plaza juga (bagian 6). Sisanya nyusul dengan cara yang sama: balai, Cincin Langit, kuil tebing. Seluruh kota versi detail 6,8 juta segitiga, jadi yang belum diringanin **belum** siap masuk game.
3. **Upload mesh dan tekstur butuh izin will.**
4. Pasang gerbang + pasar dulu, ukur, baru plaza dan balai. Batasnya 800 ribu segitiga dan 600 draw call dari titik mulai.
5. Pindahin NPC, portal, spawn, dan toko ke tinggi lantai yang baru. Script yang nyari `AzureSectHub` harus dicek: `SuarLanyun`, `LanyunMist`, `TownNPCs`, `DevFastTravel`.

## 8. Referensi

Gambar referensi cuma buat acuan di laptop, nggak dipakai langsung dan nggak di-upload.

| Yang diambil | Dari mana |
|---|---|
| Tata bertingkat di antara kabut | Referensi Shiqiao `10a6789d...` (punya will), [pin 32510428555538245](https://www.pinterest.com/pin/d2024--32510428555538245/) |
| Istana di atas lengkungan batu + air | Referensi Shiqiao `af1d9a93...` dan `e972556f...` |
| Pasar hangat, jembatan lengkung di atas jalan | Referensi Shiqiao `65b2b26b...` |
| Gerbang bulan | [385480049345715278](https://www.pinterest.com/pin/385480049345715278/), [186758715778291156](https://www.pinterest.com/pin/186758715778291156/), [382806037103260246](https://kr.pinterest.com/pin/382806037103260246/) |
| Kota di tebing, tangga air | [18155204738718523](https://www.pinterest.com/pin/china-xianxia-lok-du--18155204738718523/), [839851030516150615](https://www.pinterest.com/pin/839851030516150615/) |
| Tingkat stylized-nya | [Liyue 1](https://www.pinterest.com/pin/924786104748415846/), [Liyue 2](https://uk.pinterest.com/pin/genshin-impact-liyue-harbor--459156124522797230/), [Chinese Stylized Environment, Andreu Seara Mora](https://www.artstation.com/artwork/Wmw22D) |
| Kuil nempel di tebing, dougong, kanal | Foto Kuil Xuankong, Foguang, dan Lijiang di Wikimedia Commons (sumber dan lisensi per foto di `referensi/wikimedia.json`) |
| Lereng ukir naga di tengah tangga | [Batu naga awan Kota Terlarang](https://www.stdaily.com/web/English/2026-05/25/content_522063.html), [Balai Baohe](https://chinahighlights.com/beijing/forbidden-city/hall-of-preserving-harmony.htm), [Google Arts & Culture](https://artsandculture.google.com/story/FgWRko2bktQ0Vg) |
| Pancuran kepala naga dan pagar teratai | Foto lama teras istana: [pancuran](https://hpcbristol.net/tag/gargoyles), [pagar](https://hpcbristol.net/tag/balusters) |
| Naga di atas ombak | [Relief naga, Dayton Art Institute](https://www.daytonartinstitute.org/do-see/collection-highlights/reliefs-with-design-of-dragons-artists-unknown), [GVSU Digital Collections](https://digitalcollections.library.gvsu.edu/document/52580) |
| Hitungan lengkung atap dan dougong | [Kajian atap lengkung, MDPI Buildings 2025](https://www.mdpi.com/2075-5309/15/14/2582), [Dougong, Wikipedia](https://en.wikipedia.org/wiki/Dougong) |

Nggak diambil: bangunan ikonik Liyue, nama, dan komposisi gambar orang satu banding satu.
