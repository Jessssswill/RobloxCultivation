# Rencana Bikin Game Roblox Berdua

Oct 16, 2026 · @will · Revisi tim berdua: 24 Des 2026

> **Revisi 24 Des 2026.** Anggota C keluar, tim sekarang will (A) dan temen yang pegang map (B). Peran, kesepakatan, fase kerja, dan ritme mingguan di bawah udah disesuaiin. Nama file sengaja tetap biar link lama nggak putus. Yang ditandai **(usulan)** belum disepakati will dan B.

## Tujuan dan prinsip

Target 6 bulan pertama: punya 1 game yang retensinya bagus dan mulai menghasilkan Robux rutin, bukan langsung viral. Game pertama dianggap latihan.

Prinsip kerja:

- **Rilis kecil, rilis cepat.** Tiap game pertama maksimal 3-4 minggu dari ide sampai publish.
- **Data di atas selera.** Keputusan lanjut atau ganti game diambil dari angka di Creator Analytics, bukan perasaan.
- **Satu orang, satu tanggung jawab utama.** Biar nggak saling nunggu dan jelas siapa yang pegang apa.
- **Semua tertulis.** Ide, keputusan, dan pembagian hasil dicatat, bukan cuma diobrolin.

## Pembagian peran

Will pegang kode, combat, dan VFX. B pegang dunia dan UI. Kerjaan C (VFX, animasi, promosi) dibagi ke dua orang ini, sebagian besar dipotong lewat scope Rilis 1.

| Area | A: Will | B: World + UI |
| --- | --- | --- |
| Kode | Combat, hitbox, skill, ranah, data saving dengan session locking, anti-exploit | Script ringan buat map dan UI |
| Visual | Senjata, VFX, dan animasi (will ngarahin, Claude ngerjain) | Map, bangunan, props, UI, ikon |
| Desain game | Combat, progresi, monetisasi | Bentuk dunia dan alur area |
| Lore | Pemegang lore bible (usulan). Beku sampai Rilis 1 keluar | Lore lewat lingkungan |
| Rilis | Publish, setting place, analytics | Thumbnail, ikon, judul, deskripsi bahasa Inggris (usulan) |
| Promosi | Rekam klip combat | Potong dan upload klip (usulan) |
| Data | Baca analytics, usul perubahan | Feedback soal map dan UI, komentar pemain |

**Yang nggak dikerjain sendiri:** karakter, bos organik, dan pakaian lewat commission per item, dan cuma kalau Rilis 1 beneran butuh.

**Cari pengganti C:** nanti, setelah tes ke 3-5 orang lolos (batas 31 Januari 2027). Klip combat yang udah enak jadi bahan buat ngajak orang.

## Kesepakatan tim berdua

Yang lama ditulis buat bertiga, jadi perlu disepakati ulang secara tertulis sebelum ada uang masuk.

1. **Bagi hasil (usulan).** Dibagi rata berdua setelah dipotong budget iklan dan aset. Kalau nanti ada anggota baru, bagiannya disepakati sebelum dia mulai kerja.
2. **Hak anggota yang keluar.** Belum diputusin. Obrolin langsung sama C, lalu tulis: karya mana yang tetap dipakai, dan ada bagi hasil atau nggak.
3. **Kepemilikan.** Game di-publish atas nama **Roblox Group** bersama, bukan akun pribadi. Robux masuk ke group, lalu dibagi lewat group payout.
4. **Budget bersama.** Berapa yang disisihkan buat iklan dan commission, dan siapa yang nalangin di awal.
5. **Komitmen waktu.** Tulis jam per minggu yang realistis buat masing-masing, termasuk setelah will mulai internship Maret 2027.
6. **Hak keputusan.** Will final di combat, kode, dan VFX. B final di map dan UI. Voting 2 lawan 1 udah nggak berlaku. Kalau buntu di hal yang kena dua-duanya (scope, uang, tanggal rilis), pilih opsi yang lebih kecil dan gampang dibatalin, lalu tes ke pemain.

Catatan pencairan: DevEx butuh minimal 30.000 Earned Robux per akun yang mau cairin, plus syarat umur dan verifikasi. Cek syarat terbaru di [halaman resmi DevEx](https://create.roblox.com/docs/en-us/production/monetization/developer-exchange.md) sebelum ngatur cara bagi.

**Serah terima dari C:**

- [ ] Minta file kerja yang masih ada di C dan cek asal asetnya
- [ ] Cek aset yang di-upload dari akun C, catat mana yang masih dipakai game
- [ ] Rapiin akses C di Team Create, Roblox Group, dan GitHub
- [ ] Tulis hasil obrolan poin 2 dan simpan di Notion

## Setup tools

Kode hidup di GitHub, map dan aset hidup di Roblox Studio. Dua jalur ini dipisah biar nggak saling timpa.

| Kebutuhan | Tool | Dipakai siapa |
| --- | --- | --- |
| Editor game, map, UI, VFX | Roblox Studio + Team Create | A, B |
| Nulis kode pakai TypeScript | roblox-ts + VS Code | A |
| Sinkron kode dari VS Code ke Studio | Rojo | A |
| Senjata, animasi serangan, dan VFX | Blender lewat Claude | A |
| Simpan kode + riwayat | GitHub (repo private) | A, B |
| Tugas dan progres | GitHub Projects atau Trello | A, B |
| Komunikasi + komunitas pemain | Discord (server tim + server game) | A, B |
| Data pemain | Creator Dashboard / Analytics | A, B |

Checklist setup:

- [ ] Bikin Roblox Group tim, will dan B jadi admin
- [ ] Bikin place pertama di bawah group, aktifkan Team Create
- [ ] A setup proyek roblox-ts + Rojo, push ke GitHub
- [ ] Bikin papan tugas dengan kolom: Ide, Minggu ini, Dikerjain, Selesai
- [ ] Bikin server Discord tim

## Fase kerja

Jadwal lama (rilis akhir Desember 2026, dikerjain bertiga) udah nggak berlaku. Tanggal di bawah usulan sampai B setuju.

| Fase | Batas | A: Will | B | Lolos kalau |
| --- | --- | --- | --- | --- |
| 1. Combat seru | 31 Januari 2027 | Langkah 1-5 di `docs/claude/KESIMPULAN-DAN-FOKUS.md` | Satu area tarung yang rapi | 3-5 orang main tanpa dijelasin dan mau main lagi tanpa disuruh |
| 2. Rilis 1 | 28 Februari 2027 | Save data, ranah 1, bos, tampilan HP | Rapiin area, HUD, thumbnail, ikon | Checklist rilis di bawah beres |
| 3. Iterasi | Maret 2027 | 1-2 perubahan terbesar per update | Sama | Angka di "Aturan keputusan" kebaca |
| 4. Keputusan | Akhir Maret 2027 | Lanjut, perbaiki, atau ganti game | Sama | Keputusannya ditulis |

- Isi Rilis 1 ada di GDD bagian "Scope Rilis 1". Kalau waktunya mepet, isinya dipotong lagi, bukan tanggalnya yang mundur terus.
- Fase 1 nggak lolos: perbaiki gerakan atau reaksi musuh, jangan mulai Fase 2.
- Februari itu mepet. Fase paling berat harus kelar sebelum waktu will berkurang karena internship Maret 2027.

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

Rilis 1 keluar tanpa jualan dulu (usulan). Jualan masuk setelah retensi kebaca, jadi angka konversi baru dinilai dari situ.

Yang dijual harus mempercepat progres atau enak dipamerin, bukan bikin game nggak bisa dimainin tanpa bayar.

Sumber Robux:

- **Gamepass** (beli sekali): VIP, 2x coin, slot inventory tambahan, item kosmetik eksklusif
- **Developer products** (bisa dibeli berulang): boost sementara, coin, revive, spin
- **Premium Payouts**: otomatis dari lama main pemain Roblox Premium, makin bagus retensi makin besar
- **Private server**: kalau gamenya seru dimainin bareng temen

Promosi:

- **Video pendek** (TikTok, YouTube Shorts): 1 video per minggu mulai setelah Fase 1 lolos, isinya momen paling seru atau lucu dari gameplay
- **Iklan di Roblox**: mulai budget kecil buat tes, naikkan hanya kalau retensi sudah di atas patokan
- **Discord game**: tempat pengumuman update dan kumpulin feedback
- **Thumbnail dan ikon**: ganti dan bandingkan tiap beberapa minggu, ini yang pertama dilihat orang di halaman Discover

## Ritme mingguan dan checklist rilis

Dua sync singkat per minggu cukup buat berdua, sisanya kerja masing-masing lewat papan tugas.

| Hari | Kegiatan | Durasi |
| --- | --- | --- |
| Kamis | Cek progres dan blocker | 15 menit |
| Minggu | Main bareng, lihat angka kalau udah rilis, pilih tugas minggu depan (satu per orang) | 45 menit |

Checklist sebelum tiap rilis atau update:

- [ ] Playtest dari awal sampai progres tersimpan, keluar, lalu masuk lagi
- [ ] Kalau udah ada jualan: cek gamepass dan developer product bisa dibeli dan efeknya jalan
- [ ] Cek di HP, karena banyak pemain Roblox main dari mobile
- [ ] Ikon, thumbnail, judul, dan deskripsi sudah update
- [ ] Catat isi update di Discord game
- [ ] Catat angka sebelum update di sheet, biar bisa dibandingkan minggu depan
