# Kota Lanyun (kota awal): desain rev 0, catatan detailing, dan bug map

Dibuat 27 Des 2026. Pembaca: will, dan temen yang pegang map begitu balik liburan.
Status: **desain di Blender, belum di-OK will, belum ada yang diubah di Studio.**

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
| Pelataran awal | -430 sampai -362 | 0 | Titik mulai, cincin giok di lantai, pinus pembingkai |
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

## 6. Kalau di-OK, urutan masuk Studio

1. Map lama nggak dihapus. Hub baru dibangun di place terpisah dulu, biar map temen aman.
2. Bikin versi game modulnya: genteng, dougong, dan daun diringanin, tekstur dibakar ke beberapa lembar bareng. Yang di Blender sekarang versi detail: 410 modul unik, 835 ribu segitiga unik, 8.933 kali dipasang, total 6,8 juta segitiga kalau semuanya kelihatan. Itu **belum** siap masuk game.
3. **Upload mesh dan tekstur butuh izin will.**
4. Pasang gerbang + pasar dulu, ukur, baru plaza dan balai. Batasnya 800 ribu segitiga dan 600 draw call dari titik mulai.
5. Pindahin NPC, portal, spawn, dan toko ke tinggi lantai yang baru. Script yang nyari `AzureSectHub` harus dicek: `SuarLanyun`, `LanyunMist`, `TownNPCs`, `DevFastTravel`.

## 7. Referensi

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
| Hitungan lengkung atap dan dougong | [Kajian atap lengkung, MDPI Buildings 2025](https://www.mdpi.com/2075-5309/15/14/2582), [Dougong, Wikipedia](https://en.wikipedia.org/wiki/Dougong) |

Nggak diambil: bangunan ikonik Liyue, nama, dan komposisi gambar orang satu banding satu.
