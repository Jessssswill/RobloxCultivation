# Rencana Bikin Game Roblox Bertiga

Oct 16, 2026 · @will

## Tujuan dan prinsip

Target 6 bulan pertama: punya 1 game yang retensinya bagus dan mulai menghasilkan Robux rutin, bukan langsung viral. Game pertama dianggap latihan.

Prinsip kerja:

- **Rilis kecil, rilis cepat.** Tiap game pertama maksimal 3-4 minggu dari ide sampai publish.
- **Data di atas selera.** Keputusan lanjut atau ganti game diambil dari angka di Creator Analytics, bukan perasaan.
- **Satu orang, satu tanggung jawab utama.** Biar nggak saling nunggu dan jelas siapa yang pegang apa.
- **Semua tertulis.** Ide, keputusan, dan pembagian hasil dicatat, bukan cuma diobrolin.

## Pembagian peran

Will pegang kode dan combat, satu orang pegang dunia dan UI, satu orang pegang VFX, animasi, dan promosi. Sesuaikan dengan skill masing-masing.

| Area | A: Will (Programmer) | B: World + UI | C: VFX + Animasi + Growth |
| --- | --- | --- | --- |
| Kode | Combat (combo, dash, parry, skillshot), hitbox, skill, ranah, data saving dengan session locking, anti-dupe, shop, anti-exploit, sistem teks untuk lokalisasi | Script ringan buat map dan UI | Trigger VFX di skill bareng A |
| Visual | Review hasil | Map, bangunan sekte, model beast, UI, ikon | VFX skill, aura, visual punggung ranah, tribulasi, cut-in ultimate, animasi serangan |
| Desain game | Bertiga: konsep, loop, balancing, monetisasi | Bertiga | Bertiga |
| Lore | Bertiga, satu orang memegang lore bible (belum ditentukan) | Lore lewat lingkungan: prasasti, reruntuhan | Lore lewat cutscene |
| Rilis | Publish, setting place, analytics | Thumbnail, ikon, judul, deskripsi (bahasa Inggris) | Trailer pendek |
| Promosi | Bantu | Bantu | TikTok/Shorts, iklan Roblox, Discord game. Mulai dari klip P1 |
| Data | Baca analytics, usul perubahan | Feedback soal map dan UI | Feedback pemain dari komentar dan Discord |

Kalau ada yang skill-nya lebih cocok di area lain, tukar aja. Yang penting tiap area punya satu pemilik yang jelas, termasuk lore dan promosi.

Catatan beban kerja: visi lengkap terlalu berat untuk 3 orang. Versi pertama mengikuti prioritas Wajib, Sebaiknya, Menyusul di dokumen konsep, dan kalau minggu 8 belum beres yang dipotong fitur dari bawah, bukan tanggal rilis. Prioritas sejak 21 Des 2026: combat dan VFX dulu, cerita belakangan, dan gaya visual turun dari semi-realistis ke stylized hybrid supaya aset lebih cepat dibikin. Kelemahan terbesar tim ada di visual, jadi pertimbangkan anggota keempat (artist 3D atau animator) dengan bagi hasil, dan siapkan budget commission.

## Kesepakatan sebelum mulai

Sepakati 5 hal ini secara tertulis di minggu pertama, sebelum ada uang masuk. Paling sering tim kecil pecah gara-gara hal ini nggak dibahas di awal.

1. **Bagi hasil.** Default dibagi rata bertiga dari Robux yang masuk, setelah dipotong budget iklan. Tulis juga kalau salah satu keluar di tengah jalan, haknya gimana.
2. **Kepemilikan.** Game di-publish atas nama **Roblox Group** bersama, bukan akun pribadi salah satu orang. Robux masuk ke group, lalu dibagi lewat fitur group payout.
3. **Budget bersama.** Berapa yang disisihkan buat iklan dan aset berbayar, dan siapa yang nalangin di awal.
4. **Komitmen waktu.** Misal masing-masing 10-15 jam per minggu. Tulis juga jadwal sync tetap.
5. **Hak keputusan.** Siapa yang punya keputusan akhir di area masing-masing kalau beda pendapat (A di teknis dan combat, B di dunia dan UI, C di VFX dan promosi). Kalau buntu, voting 2 lawan 1.

Catatan pencairan: DevEx butuh minimal 30.000 Earned Robux per akun yang mau cairin, plus syarat umur dan verifikasi. Cek syarat terbaru di [halaman resmi DevEx](https://create.roblox.com/docs/en-us/production/monetization/developer-exchange.md) sebelum ngatur cara bagi.

## Setup tools

Kode hidup di GitHub, map dan aset hidup di Roblox Studio. Dua jalur ini dipisah biar nggak saling timpa.

| Kebutuhan | Tool | Dipakai siapa |
| --- | --- | --- |
| Editor game, map, UI, VFX | Roblox Studio + Team Create | A, B, C |
| Nulis kode pakai TypeScript | roblox-ts + VS Code | A |
| Sinkron kode dari VS Code ke Studio | Rojo | A |
| Animasi serangan | Animation Editor di Studio (atau Moon Animator) | C |
| Simpan kode + riwayat | GitHub (repo private) | A, B dan C bisa lihat |
| Tugas dan progres | GitHub Projects atau Trello | A, B, C |
| Komunikasi + komunitas pemain | Discord (server tim + server game) | A, B, C |
| Data pemain | Creator Dashboard / Analytics | A, B, C |

Urutan setup di minggu 1:

- [ ] Bikin Roblox Group tim, ketiganya jadi admin
- [ ] Bikin place pertama di bawah group, aktifkan Team Create
- [ ] A setup proyek roblox-ts + Rojo, push ke GitHub
- [ ] Bikin papan tugas dengan kolom: Ide, Minggu ini, Dikerjain, Selesai
- [ ] Bikin server Discord tim

## Fase kerja

Konsep dimatangkan dulu sebelum masuk tools. Versi pertama rilis di minggu 11 (sekitar akhir Desember 2026, masih libur sekolah), lalu 3 minggu iterasi sebelum keputusan lanjut atau ubah arah.

1. **Fase 0: Pre-produksi konsep dan flow (minggu 1-2)**
   - Bertiga: matangkan dokumen konsep jadi GDD, jawab pertanyaan terbuka, susun angka progresi kasar dan lore 1 halaman
   - Bertiga: main 5-10 game combat dan kultivasi di Roblox, catat apa yang enak dan yang kaku
   - A: rancang arsitektur kasar (sistem skill, inventory, data pemain, anti-dupe) di atas kertas
   - B: moodboard visual dunia dan sketsa alur layar UI
   - C: moodboard VFX, aura, dan referensi animasi combat
   - Bertiga: tanda tangani kesepakatan tim
   - Output: GDD final, flow, moodboard, rencana prototype P1-P5
2. **Fase 1: Setup tools (awal minggu 3)**
   - A: setup roblox-ts + Rojo, push ke GitHub
   - Bertiga: Roblox Group, Team Create, papan tugas, Discord
3. **Fase 2: Prototype P1 combat (minggu 3-4)**
   - Greybox, tanpa aset final
   - A: serangan dasar, dash, block, 2 skill, 1 jenis beast
   - B: area tes sederhana
   - C: animasi combo dasar + VFX 2 skill
   - Titik keputusan: kalau combat belum terasa enak, jangan lanjut, perbaiki dulu
4. **Fase 3: Prototype P2-P5 (minggu 5-6)**
   - Loop progresi dan tribulasi, terbang pakai pedang, ultimate cut-in, build dan Dao
   - Tiap prototype dinilai pakai kriteria lolos di dokumen konsep
5. **Fase 4: Bikin versi pertama (minggu 7-10)**
   - A: ras, stat bebas, kitab teknik, Dao, realm dan tribulasi, boss, barter NPC, gamepass, simpan progres dengan session locking
   - B: sekte (hub), Hutan Beast, Lembah Kabut, Gua Naga Tua, situs Dao, UI
   - C: VFX semua skill, aura per realm, tribulasi, pencerahan Dao, 2 ultimate cut-in, aksesori ras
   - Bertiga: story bab 1
   - Akhir minggu 10: playtest bareng 5-10 temen
6. **Fase 5: Rilis (minggu 11)**
   - A: fix bug, publish, pastikan analytics jalan
   - B: thumbnail, ikon, deskripsi
   - C: 3-5 video pendek, trailer, iklan kecil, buka Discord game
7. **Fase 6: Iterasi (minggu 12-14)**
   - Tiap minggu: baca data, pilih 1-2 perubahan terbesar, rilis update
8. **Fase 7: Keputusan (sekitar akhir Januari 2027)**
   - Pakai aturan di bagian berikut: lanjutkan dan tambah konten, atau ubah arah
   - Fase paling berat sebaiknya selesai sebelum Maret 2027, karena waktu Will kemungkinan berkurang mulai internship

## Aturan keputusan

Tiap Minggu malam, cek 4 angka ini di Creator Analytics dan catat di satu sheet. Angka di bawah ini patokan awal buat tim baru, bukan standar resmi Roblox, jadi revisi setelah punya data sendiri.

| Angka | Artinya | Patokan awal |
| --- | --- | --- |
| Retensi D1 | Persen pemain yang balik besoknya | Di atas 15% |
| Retensi D7 | Persen pemain yang balik seminggu kemudian | Di atas 5% |
| Lama sesi | Rata-rata menit per sesi main | Di atas 10 menit |
| Konversi bayar | Persen pemain yang pernah beli sesuatu | Di atas 1% |

Cara pakai di akhir fase iterasi:

- **Lanjut dan tambah iklan:** retensi D1 dan D7 di atas patokan. Fokus tambah konten dan monetisasi.
- **Perbaiki 2 minggu lagi:** retensi lumayan tapi konversi rendah. Masalahnya di apa yang dijual, bukan gamenya.
- **Ganti game:** retensi D1 tetap jauh di bawah patokan setelah 3 update. Simpan sistem yang bisa dipakai ulang (data saving, shop, UI), mulai game kedua.

## Monetisasi dan promosi

Yang dijual harus mempercepat progres atau enak dipamerin, bukan bikin game nggak bisa dimainin tanpa bayar.

Sumber Robux:

- **Gamepass** (beli sekali): VIP, 2x coin, slot inventory tambahan, item kosmetik eksklusif
- **Developer products** (bisa dibeli berulang): boost sementara, coin, revive, spin
- **Premium Payouts**: otomatis dari lama main pemain Roblox Premium, makin bagus retensi makin besar
- **Private server**: kalau gamenya seru dimainin bareng temen

Promosi:

- **Video pendek** (TikTok, YouTube Shorts): 3-5 video per minggu, isinya momen paling seru atau lucu dari gameplay
- **Iklan di Roblox**: mulai budget kecil buat tes, naikkan hanya kalau retensi sudah di atas patokan
- **Discord game**: tempat pengumuman update dan kumpulin feedback
- **Thumbnail dan ikon**: ganti dan bandingkan tiap beberapa minggu, ini yang pertama dilihat orang di halaman Discover

## Ritme mingguan dan checklist rilis

Dua sync per minggu cukup buat tim 3 orang, sisanya kerja masing-masing lewat papan tugas.

| Hari | Kegiatan | Durasi |
| --- | --- | --- |
| Senin | Planning: pilih tugas minggu ini dari papan | 30 menit |
| Kamis | Cek progres dan blocker | 15 menit |
| Minggu | Review angka analytics, playtest, putuskan update | 45 menit |

Checklist sebelum tiap rilis atau update:

- [ ] Playtest dari awal sampai progres tersimpan, keluar, lalu masuk lagi
- [ ] Cek gamepass dan developer product bisa dibeli dan efeknya jalan
- [ ] Cek di HP, karena banyak pemain Roblox main dari mobile
- [ ] Ikon, thumbnail, judul, dan deskripsi sudah update
- [ ] Catat isi update di Discord game
- [ ] Catat angka sebelum update di sheet, biar bisa dibandingkan minggu depan
