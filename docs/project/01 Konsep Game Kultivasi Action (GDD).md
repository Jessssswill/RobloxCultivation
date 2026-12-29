# Konsep Game Kultivasi Action

Oct 17, 2026 · @will · Revisi Draft 1.0: Nov 4, 2026

> **Revisi Draft 1.0 (4 Nov 2026).** GDD ini disesuaikan dengan keputusan 27 Okt: semua nama jadi Mandarin (pinyin di game), semua pemain mulai sebagai manusia fana, jalur Xiandao/Modao dipilih di Bab 10, monetisasi "kecepatan boleh dijual, kemenangan nggak", rig R15. Cerita lengkap ada di Story Draft 1.0 "Debu yang Menantang Langit", alur main per ranah di Alur Game Draft 1.0. Kalau ada yang bertentangan, dua dokumen itu dan bagian "Keputusan terbaru" di 00 Instruksi yang menang. Versi lama: arsip lama/01 GDD sebelum Draft 1.0 (2026-11-04).md

> **Revisi 21 Des 2026.** Gaya visual pindah dari semi-realistis ke **stylized hybrid** (lihat bagian Gaya visual di bawah). Prioritas pengerjaan: combat dan VFX dulu, cerita belakangan.

> **Revisi 24 Des 2026.** Tim jadi berdua, rilis pertama dikecilin jadi **Rilis 1** (lihat "Scope Rilis 1 dan pertanyaan terbuka"). Kata "versi pertama" di bagian lain dokumen ini maksudnya target lengkap ranah 1-3, yang dicicil lewat update. Kalau bertentangan, Scope Rilis 1 yang menang.

> **Revisi 29 Des 2026.** Pemain bikin karakter sendiri di dalam game, bukan lagi memakai avatar Roblox masing-masing (lihat "Tampilan karakter"). Fitur ini masuk setelah Rilis 1.

## Konsep singkat

Game action RPG kultivasi yang memberi pemain kebebasan membentuk kultivator versi mereka sendiri: kekuatan didapat dari bertarung dan pilihan build sendiri, bukan dari AFK. Pemain mulai sebagai anak desa biasa yang desanya dihancurkan, bangkit jadi kultivator lewat Serpihan Tianya, naik ranah lewat tribulasi petir, lalu di Bab 10 memilih jalan Xiandao atau Modao.

- **Target pemain:** pasar global, remaja dan dewasa sebagai target utama (penggemar xianxia, donghua, dan RPG combat seperti Deepwoken dan battlegrounds anime), tetap ramah untuk anak-anak lewat lapisan combat dan visual
- **Bahasa:** semua teks di dalam game bahasa Inggris, nama tempat, tokoh, dan ranah ditulis pinyin (Xiajie, Tiegu, Sekte Lanyun jadi Lanyun Sect). Dokumen internal tim tetap bahasa Indonesia
- **Pembeda utama:** game kultivasi lain di Roblox kebanyakan AFK dan kaku. Di sini progres utama dari combat aktif berbasis timing (parry, dodge, skillshot), build bebas, cerita ala donghua yang bikin pemain peduli, dan uang cuma bisa beli kecepatan, bukan kemenangan
- **Game ini RPG dulu, story kedua:** yang dijual combat, naik ranah, senjata, dan bos. Story jadi daya tarik tambahan, bukan penghalang. Semua cutscene bisa di-skip
- **Inspirasi:** rumus cerita ala Renegade Immortal (anak biasa yang ditolak, keluarga dihancurkan, balas dendam sabar, melawan langit), combat berbasis timing seperti Deepwoken dan Sekiro, perburuan beast ala Monster Hunter, ukuran senjata dan rasa combat ala Blox Fruits. Yang diambil rumus dan filosofinya, isinya dirancang sendiri
- **Aturan IP:** dunia, sekte, karakter, ranah, dan nama jurus bikinan sendiri. Nuansa boleh mirip donghua, nama, adegan, dan benda khas dari judul mana pun tidak boleh dipakai

### Pilar game

Semua keputusan fitur dicek ke empat pilar ini. Fitur yang melemahkan salah satunya ditolak atau ditunda.

1. **Combat yang megah dan memuaskan:** hitstop, knockback, VFX tebal, ultimate dengan cut-in sinematik
2. **Kebebasan jadi kultivator versi sendiri:** pilih jalur, campur kitab teknik, bagi stat bebas, ikuti cerita atau grinding sesuka hati
3. **Momen kultivasi yang dramatis:** breakthrough lewat tribulasi petir, terbang pakai pedang, aura yang makin kuat
4. **Kecepatan boleh dijual, kemenangan nggak:** yang bayar naik lebih cepat dan lebih nyaman, tapi pemain gratis tetap bisa tamat. Bos cerita butuh skill, arena PvP pakai stat setara

### Keputusan yang sudah diambil

- Versi pertama PvE. PvP hanya lewat arena, masuk setelah rilis (lihat bagian PvP arena). Tidak ada PvP bebas di dunia terbuka
- Pay-to-win ringan (keputusan will 27 Okt): Robux boleh membeli kecepatan (2x qi, pil, bahan breakthrough, jimat tribulasi), tidak boleh membeli kemenangan instan. Hook awal harus kuat supaya pemain mau main lama
- Gacha Robux hanya boleh kalau semua itemnya juga bisa didapat lewat main, peluang ditampilkan sebelum beli, dan PolicyService dicek (ArePaidRandomItemsRestricted)
- AFK ada sebagai pelengkap, tidak pernah lebih cepat dari bertarung
- Developer tidak memfasilitasi atau mempromosikan jual-beli item pakai uang asli
- Dunia dibangun sebagai zona-zona terpisah yang dihubungkan jalan kaki, kuda, dan terbang pakai pedang, bukan open world penuh
- Konten tetap aman untuk semua umur: tanpa darah dan finisher sadis, sisa qi musuh yang kalah jadi partikel cahaya. Yang menarik buat dewasa adalah kedalaman cerita dan sistem
- Pemain bikin karakter sendiri di dalam game dan tetap memakai nama Roblox-nya (keputusan will 29 Des, lihat bagian Tampilan karakter). NPC memanggil pemain dengan display name. Rig R15
- Prioritas (keputusan will 21 Des): menang di combat dan VFX dulu, cerita belakangan

### Gaya visual (keputusan 21 Des 2026)

**Stylized hybrid, atau "stylized PBR".** Bentuknya stylized, materialnya tetap PBR ringan. Tujuannya kualitas yang kelihatan mahal tapi bisa dibikin tim kecil, dan bikin efek jadi bintang utama di layar.

- **Kenapa nggak semi-realistis lagi:** terlalu berat dibikin (tiap aset butuh detail kotor, karat, foto referensi), dan karakter pemain bentuknya kotak khas Roblox, jadi dunia realistis malah nggak nyambung sama karakternya
- **Bentuk:** siluet tegas, proporsi sedikit dilebih-lebihkan (atap melengkung lebih dramatis, pedang lebih besar), detail besar di geometri, bukan di tekstur
- **Material:** PBR tetap dipakai supaya logam berkilau, giok tembus cahaya, kayu dan kain kebaca. Teksturnya bersih dan bergradasi halus, bukan goresan dan kotoran realistis
- **Warna:** dunia kalem, saturasi sedang, palet terbatas per zona. VFX paling terang dan paling jenuh. Ini pembeda dari game saingan yang warnanya ramai di mana-mana sampai efeknya tenggelam
- **Lighting:** Future, Atmosphere, Bloom secukupnya, ColorCorrection per zona. Saat ultimate layar boleh masuk "domain" gelap supaya efek meledak
- **Bangunan:** tetap wajib gaya Tiongkok, versi stylized (chunky, bersih, warna pernis merah, genteng abu-biru, giok)
- **Patokan:** game kultivasi saingan = standar minimum. Kita harus lebih rapi warnanya dan lebih kuat di combat dan VFX. VFX ambil rasa dari donghua, semua dibikin sendiri

## Core loop

Satu putaran kira-kira 10-20 menit di awal game, makin lama makin panjang di realm atas.

&#91;embedded content: core loop · 4 tahap, meditasi sebagai pelengkap\]

Lawan musuh, Serpihan Tianya menyerap sisa qi, meditasi, breakthrough, buka bab, zona, dan sistem baru, lalu musuh makin kuat. Bertarung jadi sumber qi utama. Meditasi cuma menambah sedikit, jadi pemain yang aktif selalu lebih cepat naik daripada yang AFK.

## Flow 15 menit pertama

Dalam 10 menit pertama pemain harus sudah merasakan combat, kena emosi cerita, dan qi-nya bangkit. Dalam 30 menit dia harus sudah breakthrough pertama. Kalau belum, kemungkinan besar dia keluar. Pemain langsung masuk Prolog. Layar bikin karakter baru muncul sesudahnya, sebelum Desa Shiqiao, karena di Prolog pemain jadi Bai Wuji. Layarnya harus bisa dilewati cepat lewat tombol Random.

1. **Menit 0-2: Prolog.** Pemain memainkan Bai Wuji (karakter jadi, semua skill terbuka) melawan pasukan langit di Pilar Kesembilan. Ditahan sosok yang diam, pedang patah, serpihannya jatuh. Sekaligus tutorial kontrol.
2. **Menit 2-5: Desa Shiqiao.** Bangun sebagai anak pengrajin batu memakai karakter bikinan sendiri. Bantu ayah memahat, antar barang naik kuda, main dengan Lu Ya dan Xia Lian. Tutorial jalan, lari, kuda.
3. **Menit 5-7: Ujian roh dan combat pertama.** Sekte Lanyun menguji anak desa, Xia Lian lolos, kristal pemain retak, Xue Ming tertawa. Pemain kabur ke hutan, diserang serigala roh, melawan pakai pahat ayah (serangan dasar, block, parry), lalu menemukan Serpihan Tianya.
4. **Menit 7-10: Malam Shiqiao terbakar.** Klan Xue datang, desa dibakar, keluarga mati, Xia Lian diseret. Pemain lari, bukan menang. Bangun di abu, qi bangkit, masuk Ranah 1 Tiegu.
5. **Menit 10-30: Sekte Lanyun.** Masuk sebagai murid pelayan, pilih kitab teknik pertama (Pedang atau Telapak), bagi poin stat pertama, dapat pedang pertama, berburu di Hutan Lingshou, lihat murid senior terbang pakai pedang. Breakthrough pertama (tribulasi mini), aura berubah, banner besar.

Akhir sesi pertama: tahap Tiegu naik cepat, bos kecil (Pan Wei) kalah, ada teaser bab berikutnya. Setelah ini pemain lepas tutorial: bebas ikut main quest, berburu, meditasi, atau ajak teman lawan boss.

## Story

Cerita lengkap: Story Draft 1.0 "Debu yang Menantang Langit" (Notion). Alur main per ranah, bos, dan cutscene: Alur Game Draft 1.0 (Notion). Bagian ini cuma ringkasan aturan.

- **Premis:** anak desa Shiqiao dengan akar roh cacat ditolak Sekte Lanyun, menemukan Serpihan Tianya (pecahan pedang Bai Wuji yang menyerap qi musuh yang dikalahkan). Klan Xue membakar desanya demi serpihan itu. Pemain naik dari murid pelayan sampai menantang penguasa Shangjie, Jing Tianzun
- **Dunia:** Xiajie (dunia bawah, game utama saat rilis), Shangjie (dunia atas, update besar 1), Xingyu (lautan bintang, update besar 2)
- **Struktur:** tiap ranah membuka satu potong cerita, zona, bos, dan sistem baru. Bab berikutnya terbuka kalau ranah dan quest tertentu sudah lewat
- **Pemain = tokoh utama:** di novel namanya Lu Chen, di game pemain memakai karakter bikinan dan nama sendiri. Keluarga, desa, dan Xia Lian sama untuk semua pemain
- **Reward main quest:** kitab teknik baru, akses zona, material langka, bukan cuma qi
- **Gaya penyampaian:** dialog maksimal 2-3 kalimat per NPC, 14 cutscene sinematik 30-90 detik untuk momen besar (bisa di-skip, bisa ditonton ulang di Kuil Ingatan), sisanya lewat lingkungan
- **Pilihan per bab:** tiap bab ada 1 pilihan atau momen bertindak (contoh: bunuh atau ampuni naga tua di Bab 7, ampuni atau hukum Gu Feng di Bab 15)
- **Pilihan jalan:** di Bab 10 (Ranah 3 Neitian, Lembah Duanyun), pemain memilih Xiandao atau Modao (lihat bagian Jalur)

Rilis pertama: Prolog sampai Bab 10 (Fana sampai Neitian, pilih jalur), sekitar 15-20 jam. Bab 11-18 masuk Update 1 dan 2, Shangjie dan Xingyu jadi update besar.

### Lore berlapis

Lore disusun tiga lapis supaya anak-anak tetap senang dan remaja serta dewasa punya sesuatu untuk digali.

| Lapis | Untuk siapa | Isinya |
| --- | --- | --- |
| Permukaan | Semua pemain | Combat, visual punggung ranah, breakthrough, cut-in |
| Cerita | Yang mengikuti main quest | Bab per ranah, cutscene, motivasi tiap bab jelas |
| Dalam | Yang suka menggali | Prasasti tersembunyi, ukiran sembilan lingkaran di jembatan Shiqiao, ingatan Bai Wuji di Serpihan Tianya, rahasia Jiu Tianzhu (Xiajie dijadikan ladang qi oleh Shangjie) |

- **Codex:** semua lore yang ditemukan terkumpul di Codex yang bisa dibuka kapan saja. Ada tanda berapa persen lore tiap zona sudah ditemukan
- **Lore tidak boleh jadi tembok teks:** tetap disampaikan lewat lingkungan, visual, dan dialog pendek
- **Penanggung jawab lore:** satu orang dari tim memegang lore bible (sejarah dunia, sekte, ranah, tokoh) supaya cerita tidak saling bertentangan antar update
- **Efek promosi:** teori pemain tentang lore di Discord dan TikTok jadi promosi gratis

## Sistem kultivasi dan realm

Qi paling banyak didapat dari bertarung: Serpihan Tianya menyerap sisa qi musuh yang dikalahkan. Meditasi tetap ada, tapi cuma pelengkap biar game nggak berubah jadi AFK.

| Sumber qi | Porsi | Catatan |
| --- | --- | --- |
| Kalahkan beast dan boss (diserap Serpihan) | Utama | Makin kuat musuhnya, makin besar qi. Modao menyerap lebih banyak |
| Main quest | Menengah | Plus kitab teknik dan material |
| Pil dan material | Menengah | Dari drop, nanti juga dari alkimia |
| Meditasi AFK di zona aman | Kecil | Pelengkap, lihat bagian AFK |

Sebelum Ranah 1 pemain masih **Fana** (manusia biasa, bukan ranah, sekitar 10 menit). Tangga 9 ranah Xiajie dengan nama pinyin. Tiap ranah punya **9 tahap** (Tahap 1-9, contoh tampilan: Lingquan · Tahap 9). Ranah Shangjie dan Xingyu nanti punya tangga baru sendiri. Rilis pertama hanya ranah 1 sampai 3:

| # | Realm | Arti | Tema | Visual di punggung | Mekanik baru yang terbuka | Target waktu (kumulatif) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tiegu 铁骨 | Tulang Besi | Menempa tubuh | Urat cahaya merah samar | Meditasi, stat, kitab dasar, drop, Serpihan menyerap qi | 1-2 jam (~2 jam) |
| 2 | Lingquan 灵泉 | Mata Air Jiwa | Qi mulai mengalir | Pusaran air bercahaya | Dao, terbang pakai pedang, tunggangan roh | 4-6 jam (~8 jam) |
| 3 | Neitian 内天 | Langit Dalam | Dunia kecil dalam diri | Pulau kecil melayang dengan paviliun | Toko, bounty board, pilih jalur, slot pasif tambahan | 8-12 jam (~20 jam, akhir rilis pertama) |
| 4 | Fuwen 符纹 | Terikat Rune | Mengukir hukum alam | Lingkaran rune berputar | Update | ~35 jam |
| 5 | Zhixing 织星 | Tenun Bintang | Menata kekuatan | Rasi bintang menyala | Update | ~55 jam |
| 6 | Rongri 熔日 | Tempaan Matahari | Api ilahi dalam tubuh | Lidah atau sayap api | Update | ~80 jam |
| 7 | Daoqi 道器 | Wadah Dao | Menyatu dengan Dao | Simbol Dao raksasa | Update | ~110 jam |
| 8 | Zhizun 至尊 | Penguasa | Kehendak yang menekan dunia | Bayangan sosok raksasa | Update | ~150 jam |
| 9 | Feisheng 飞升 | Yang Naik | Puncak, naik ke Shangjie | Gabungan semua fenomena | Update | ~200 jam (tamat Xiajie) |

Target waktu untuk pemain rata-rata yang tidak AFK, disesuaikan setelah playtest. Polanya: awal cepat biar ketagihan, makin atas makin lama dan makin menantang.

Aturan visual punggung:

- Makin tinggi tahap dalam satu ranah, fenomenanya makin besar dan terang
- Punggung sendiri tampil penuh, punya pemain lain diredam, ikut setting Efek Tinggi, Sedang, Rendah
- Bisa disembunyikan di setting
- Dari sisi kode ringan (satu sistem pasang efek per ranah dan tahap), bebannya di VFX
- Peluang monetisasi aman: varian warna fenomena sebagai kosmetik, bukan kekuatan

**Tribulasi petir:** tiap pindah realm, pemain masuk arena kecil dan harus bertahan dari beberapa gelombang petir yang bisa dihindari. Gagal berarti qi berkurang sebagian dan harus coba lagi (Jimat Tribulasi mencegah qi turun). Modao lebih cepat naik tapi lebih sering gagal, Xiandao stabil tapi lambat. Ini momen paling dramatis di game, jadi VFX dan suaranya harus maksimal. Teman bisa nonton dari luar arena. Tribulasi tidak bisa di-AFK.

**Bottleneck di Tahap 9:** untuk breakthrough ke ranah berikutnya, qi penuh saja tidak cukup. Pemain butuh bahan khusus (pil penembus, kristal, inti binatang) dari bos atau dungeon (juga dijual sebagai dev product), dan mulai ranah 3 juga tingkat Pemahaman Dao tertentu (lihat bagian Dao), biar kemajuan besar tetap terasa seperti "tercerahkan", bukan cuma angka penuh.

### AFK

AFK ada karena banyak pemain Roblox suka membiarkan game jalan, tapi tidak boleh lebih cepat dari bertarung.

- **Meditasi hanya di zona aman**, tidak bisa di zona berburu
- **Patokan awal:** AFK 1 jam kira-kira setara 10-15 menit bertarung. Disesuaikan dari data
- **Visual tetap keren:** karakter melayang, aura berputar, qi mengalir masuk. Zona aman jadi terlihat ramai
- **AFK hanya memberi qi.** Material, item langka, kitab teknik, dan Pemahaman Dao tetap dari bermain aktif
- **Progres offline (update nanti, gamepass Meditasi Tingkat Tinggi, cocok dengan bertapa Bab 13):** qi dari waktu offline saat login lagi, dibatasi maksimal sekitar 8 jam
- **Catatan teknis:** Roblox otomatis kick pemain yang diam sekitar 20 menit, pengalaman AFK perlu dites

## Karakter dan build

Identitas pemain dibentuk empat lapis: jalur (dipilih di Bab 10), stat (dibagi sendiri), kitab teknik (skill yang dipelajari), dan Dao (pemahaman yang didalami). Tidak ada kelas tetap dan tidak ada pilih ras.

### Tampilan karakter (keputusan will 29 Des 2026)

Semua pemain memakai badan dasar yang sama, R15 standar yang kotak-kotak khas Roblox, supaya mulainya sama rata. Tinggi dan lebarnya bisa diatur pemain. Avatar Roblox masing-masing tidak dipakai. Rasa donghua datang dari aksesorisnya.

| Yang dipilih pemain | Isi |
| --- | --- |
| Gender | Cowok atau cewek, dengan badan yang sama |
| Tinggi badan | Tiga pilihan: sekitar 5,4, 5,8, dan 6,2 stud |
| Lebar badan | Bisa dibikin slim. Usulan: tiga pilihan, slim, normal, kekar |
| Muka dan rambut | Beberapa pilihan muka, banyak gaya rambut, warna rambut, warna mata, warna kulit |
| Aksesoris | Aksesoris keren gaya donghua. Ini yang jadi "skin" utama |

- **Desain sendiri:** nuansanya boleh donghua, tapi tidak meniru kostum tokoh dari judul mana pun (lihat Aturan IP)
- **Tinggi dan lebar badan cuma soal tampilan:** tidak menambah jangkauan serangan atau kekuatan
- **Rambut dan aksesoris tidak dikunci per gender**
- **Aksesoris dibikin per set,** dan bagiannya bebas dicampur
- **Kapan muncul:** sesudah Prolog, sebelum Desa Shiqiao, dengan tombol Random buat yang mau cepat
- **Kapan dibangun:** setelah Rilis 1. Sampai fitur ini jadi, game masih memakai avatar Roblox pemain

#### Baju dan aksesoris: coba dulu, dapatnya belakangan (keputusan will 29 Des 2026)

Di layar bikin karakter, pemain boleh mencoba semua baju yang dipajang, termasuk yang belum dimiliki. Aturannya supaya pemain tidak merasa dijebak:

1. Ada 3-4 baju awal gratis yang langsung jadi milik pemain dan tetap kelihatan bagus
2. Baju preview diberi label sumbernya, contoh: "Robux", "Shop: 5,000 coins", "Boss drop: Pan Wei"
3. Kalau pemain menekan "Enter world" sambil memakai baju preview, layar memberi tahu bahwa itu cuma preview dan baju apa yang akan dipakai
4. Tidak ada tombol beli di layar ini, cuma tombol simpan ke wishlist. Penawaran muncul di toko, setelah breakthrough pertama

| Sumber baju | Isi |
| --- | --- |
| Robux | Harga tetap, tidak diacak, tidak menambah kekuatan |
| Koin di toserba | Baju bagus buat pemain yang rajin berburu |
| Drop bos | Set khusus yang tidak dijual sama sekali |

- Baju gratisan harus sama kerennya dan jumlahnya lebih banyak dari yang berbayar
- Koin tidak dijual pakai Robux
- Drop bos tidak boleh melibatkan Robux sama sekali (termasuk kunci atau tiket bos). Kalau terlibat, aturan item acak berbayar Roblox berlaku
- Gaya layarnya seperti Naraka: pilih muka jadi, putar karakter, hasilnya langsung kelihatan. Tanpa slider detail
- Syarat teknis: penyimpanan data pemain sudah aman sebelum baju berbayar dijual

### Jalur (pengganti sistem ras)

Semua pemain mulai sebagai **manusia fana** dengan akar roh cacat, sama seperti di cerita. Tidak ada layar pilih ras. Di Bab 10 (Lembah Duanyun, Ranah 3 Neitian), Ling Yao dan Yan Kuang sama-sama datang menawari, dan pemain memilih satu jalan:

| Jalur | Ritual | Kelebihan | Harga yang dibayar | Ciri visual |
| --- | --- | --- | --- | --- |
| Fana (sebelum memilih) | Titik awal semua pemain | Belum ada | Belum punya pasif jalur | Aura polos, transport kuda |
| Xiandao 仙道 (Jalan Dewa) | Menara Cahaya Kekaisaran Yuguan, bersama Ling Yao | Breakthrough stabil, tribulasi lebih jarang gagal, tema cahaya, formasi, hukum | Naik lebih lambat, terikat sumpah pada hukum Kekaisaran (membuka dialog konflik nanti) | Garis emas pucat di lengan, aura emas |
| Modao 魔道 (Jalan Iblis) | Gua Api Wilayah Yanmu, bersama Yan Kuang | Serpihan menyerap qi lebih banyak, serangan lebih ganas, tema api, darah, kebebasan | Tribulasi lebih sering gagal, NPC golongan lurus lebih curiga | Urat bara merah kehitaman di lengan kiri, aura merah gelap |

- Jalur memberi tampilan, pasif, skill jalur, cabang cerita, dan kitab teknik khusus, tapi tidak mengunci build. Stat dan kitab tetap bebas dicampur
- Jalur utama novel adalah Modao, tapi di game dua jalur sama-sama lengkap. Versi Bab 10 untuk Xiandao ada di Lampiran Story Draft 1.0
- Visual jalur lewat aksesori dan efek (tanda di lengan, warna aura), bukan model tubuh berbeda
- **Ganti jalur:** dev product **Path Reset** dengan harga jelas (pilih langsung, bukan acak), ditawarkan setelah Bab 10. Jalur tidak pernah dijual lewat spin atau gacha
- Karena versi pertama PvE, pilihan ini belum memengaruhi pertarungan antar pemain. Nanti dipakai di event perang faksi Yuguan vs Yanmu (Bab 17)

### Build bebas

- **Stat dibagi bebas** ke Fisik, Qi, Kelincahan, Ketahanan, dan Jiwa setiap naik tahap
- **Kitab teknik:** tiap kitab adalah pohon skill satu jalur (Pedang, Telapak, nanti Petir dan lainnya). Pemain boleh mempelajari lebih dari satu dan mencampur skill di 4 slot
- **Reset build** murah di awal, makin mahal di realm atas, supaya pemula berani bereksperimen
- **Rekomendasi build** tersedia buat pemain yang bingung
- **Tingkat kitab:** Fana, Bumi, Langit. Kitab tingkat tinggi didapat dari boss, main quest, atau trading. Ini juga jadi barang berharga di ekonomi

### Dao

Dao adalah lapisan paling dalam dan yang paling membuat game terasa donghua. Kitab teknik memberi skill, Dao mengubah cara skill itu bekerja. Dao berfungsi sebagai sub-class atau mastery tree: pemain boleh memahami banyak Dao, tapi hanya **1 Dao utama + 1 Dao pendamping** yang aktif, supaya build punya identitas dan kombinasinya menarik (contoh Sword Dao + Thunder Dao = tebasan pedang yang memantulkan petir).

Aturan desain: tiap Dao harus mengubah cara main, bukan sekadar menambah angka. Tiap Dao baru berarti VFX baru dan balancing baru, jadi ditambahkan satu atau dua per update.

### Jenis Dao

**Weapon Dao** (terikat ke kitab teknik):

| Dao | Efek khas saat naik tingkat | Kapan |
| --- | --- | --- |
| Sword Dao | Memanipulasi sword qi jarak jauh, pedang bayangan tiap combo kelima, di tingkat tinggi mengendalikan kawanan pedang terbang (8 sampai 12 pedang, dibuat terlihat banyak lewat efek) | Versi pertama |
| Palm Dao | Telapak meninggalkan gelombang kejut, serangan area makin lebar | Versi pertama |
| Spear Dao | Tusukan jarak jauh yang menembus beberapa musuh dalam satu garis | Update |
| Fist Dao | Combo lebih cepat, tiap pukulan menumpuk damage di musuh | Update |

**Elemental Dao** (masuk bersama update spell elemen):

| Dao | Efek khas |
| --- | --- |
| Fire Dao | Semua jurus memicu burn yang membakar HP musuh secara berkala |
| Thunder Dao | Serangan memantul ke musuh terdekat, dash meninggalkan jejak petir |
| Ice Dao | Serangan memperlambat musuh, parry sukses membekukan sesaat |
| Wind Dao | Dash lebih jauh dan lebih sering, serangan mendorong musuh |
| Earth Dao | Block lebih kuat, bisa memunculkan dinding batu |

**Conceptual Dao** (end-game, ranah 6 Rongri ke atas):

| Dao | Efek khas | Batasan |
| --- | --- | --- |
| Space Dao | Serangan memotong ruang (menembus defense), portal teleportasi jarak pendek | Portal tidak bisa dipakai di arena PvP |
| Time Dao | Memperlambat waktu musuh di sekitar, mengembalikan HP ke posisi 5 detik lalu | Cooldown panjang, efek dikurangi di PvP |
| Life Dao | Lifesteal, penyembuhan dan buff untuk party | Lifesteal dibatasi per detik |
| Death Dao | Hidup kembali setelah mati | Sekali per pertarungan boss, tidak berlaku di PvP |
| Slaughter Dao | Makin kuat tiap mengalahkan musuh | Khusus Modao |

### Cara mendapat pemahaman Dao

Pemahaman Dao tidak didapat dari bertapa diam. Kenaikan pelan datang dari pemakaian, lonjakan besar datang dari tantangan aktif.

- **Dari pemakaian:** makin sering memakai teknik dan elemen terkait, makin tinggi pemahamannya. Pemain yang setia ke satu gaya dihargai
- **Uji coba situs Dao:** situs Dao di tiap zona jadi tempat uji coba, bukan tempat meditasi. Contoh untuk Thunder Dao: berdiri di puncak gunung badai dan menahan sambaran petir alam dengan timing. Sistemnya memakai ulang kode tribulasi, jadi paling murah dibuat
- **Ancient Inheritance:** prasasti atau coretan dinding di dungeon tersembunyi dengan puzzle yang harus dipecahkan untuk menyerap ilmunya. Sekaligus jadi bagian lapis lore dalam dan masuk ke Codex
- **Boss avatar Dao:** pertarungan melawan manifestasi Dao di dimensi pikiran untuk menjinakkannya. Paling keren tapi paling mahal karena tiap Dao butuh boss dan arena sendiri, jadi masuk belakangan
- **Pencerahan:** saat naik tingkat Dao, karakter diam sejenak, simbol Dao muncul di sekitarnya, dan ada efek visual besar. Momen ini gampang jadi konten pendek
- **Syarat breakthrough:** ranah atas memakai tingkat pemahaman Dao sebagai syarat

Versi pertama: Sword Dao dan Palm Dao tingkat 1 sampai 3, naik dari pemakaian, plus satu situs uji coba per zona. Elemental Dao menyusul bersama spell elemen, Ancient Inheritance bersama dungeon, Conceptual Dao dan boss avatar di end-game.

## Sistem combat

Combat harus bisa dimainkan di HP dengan tombol sedikit, tapi terasa berat dan megah waktu kena.

Kontrol:

- **Serangan dasar:** combo 4 pukulan, pukulan terakhir ada knockback
- **Dash:** menghindar dengan jeda singkat, bisa nembus serangan kalau timing pas, bisa membatalkan animasi serangan (animation cancel)
- **Parry dan deflect:** tekan tepat saat serangan musuh mengenai untuk menangkis. Parry sukses memberi percikan, musuh terhuyung, dan jendela serangan balik. Bisa memantulkan proyektil qi
- **Block:** tahan untuk mengurangi damage, terlalu lama bikin stamina habis
- **Skillshot:** skill energi (tebasan qi, telapak raksasa) diarahkan manual ke arah kamera atau kursor, bukan otomatis mengunci target
- **4 slot skill + 1 ultimate:** skill dibuka dari ranah dan kitab
- **Tombol PC saat ini (greybox):** klik kiri serang, tahan R block, F parry, tahan Shift lari, K buka gulungan skill. Klik kanan cuma kamera. HP pakai tombol di layar

Yang bikin combat terasa mulus (patokan P1):

- Animasi serangan langsung jalan di client begitu tombol ditekan, server hanya memvalidasi
- Input buffer: tombol yang ditekan sedikit sebelum animasi selesai tetap disambung
- Jendela parry dibuat cukup longgar dan dicek di client dulu, supaya pemain dengan ping 150ms ke atas tidak merasa dirugikan
- Gerakan bebas: dash ke segala arah, lompat, combo di udara, mengejar musuh yang terpental
- Cara belajar: tim memainkan dan merekam 2 sampai 3 game battlegrounds anime, Blox Fruits, dan Deepwoken, putar pelan, catat jeda antar pukulan, kapan dash bisa dipakai, dan reaksi musuh

Kitab teknik versi pertama (skill boleh dicampur di 4 slot):

| Kitab | Gaya main | Contoh skill (nama sementara) | Dao terkait |
| --- | --- | --- | --- |
| Sword Manual | Cepat, jarak menengah, combo panjang | Crescent Qi Slash, Sword Rain, ultimate Sky Sword | Sword Dao |
| Palm Manual | Lambat, area luas, damage besar | Qi Palm, Ground Shock, ultimate Heaven Palm | Palm Dao |

Update berikutnya: spell elemen (api, petir, air) yang bisa jadi penutup combo pedang, contoh combo pedang 3 hit lalu ditutup Fire Blast.

### Senjata

- **Rig avatar R15.** Animasi dan senjata dibuat untuk R15
- **Ukuran senjata besar** supaya terbaca jelas di kamera main, gaya Blox Fruits. Senjata dan sarungnya diskala ke tinggi avatar tiap pemain saat dipakai. Angka panjang final per senjata dipegang doc 09 bagian 4
- **Tiap pedang punya Z/X skill dan G ultimate sendiri** plus efek bawaan (contoh Spirit Sword petir, Sky Sword es, Lotus Jian teratai, Dragon Jade Blade giok). Konsep: assets/Konsep efek senjata.md
- **Grade senjata** dari Mortal sampai Immortal, plus forging +0 sampai +10. Senjata bisa didapat lewat drop, quest, toko, dan gacha (semua item gacha juga bisa didapat lewat main)

Yang bikin combat terasa enak, wajib ada dari awal:

- Hitstop singkat tiap serangan kena
- Camera shake buat skill besar
- Musuh terpental atau terdorong, bukan diam di tempat
- Angka damage dan efek kena yang jelas
- Suara serangan yang berat

### Cut-in sinematik untuk ultimate

Tiap ultimate punya animasi khusus dengan kamera sinematik singkat, biar terasa dramatis dan gampang jadi konten pendek.

Aturan:

- **Durasi 1,5-3 detik**, lebih dari itu pemain bosan kalau dipakai berulang
- **Kamera sinematik hanya buat yang pakai skill.** Pemain lain tetap main normal dan melihat VFX dari sudut biasa
- **Kebal selama cut-in di PvE.** Kalau nanti ada PvP, aturan ini dipikir ulang biar nggak dipakai buat menghindar
- **Opsi skip atau versi pendek** di setting, versi penuh tampil saat pertama kali dipakai
- **Damage dihitung server setelah animasi.** Kamera dan animasi jalan di client, server yang menentukan kena atau tidak

Contoh alur ultimate jalur Pedang (nama sementara: Pedang Langit):

1. Kamera zoom ke wajah karakter, mata bersinar, aura meledak (0,5 detik)
2. Kamera mundur, karakter angkat tangan, pedang qi raksasa terbentuk di langit (1 detik)
3. Kembali ke kamera normal, pedang jatuh, hitstop panjang dan camera shake (0,5 detik)

Versi pertama minimal 2 ultimate kitab (satu per kitab) plus ultimate per pedang. Animasinya kandidat utama buat budget commission kalau belum bisa dikerjakan sendiri. Ultimate "Galaxy Severing Blade" disimpan untuk dunia ketiga (Xingyu).

## Dunia, zona, dan musuh versi pertama

Rilis pertama mencakup zona Prolog sampai Bab 10 di Xiajie. Tiap tempat harus terasa hidup dan bernuansa fantasi Asia. Nama di bawah dipakai di game (pinyin).

| Tempat | Bab | Fungsi | Isi |
| --- | --- | --- | --- |
| Pilar Kesembilan (masa lalu) | Prolog | Arena prolog | Pasukan langit, main sebagai Bai Wuji |
| Desa Shiqiao (utuh, lalu terbakar) | 1-4 | Pembuka, lalu zona permanen dengan makam keluarga | NPC desa, kuda, jembatan batu sembilan lingkaran, prajurit Klan Xue |
| Hutan dekat desa | 2 | Combat pertama | Serigala roh, tempat Serpihan Tianya ditemukan |
| Sekte Lanyun (hub) | 5-8 | Zona aman awal, lalu bermusuhan setelah Bab 8 | Quest murid pelayan, meditasi, kitab dasar, Pan Wei, arena tribulasi |
| Hutan Lingshou | 5-6 | Zona berburu Ranah 1 | Binatang roh, 1 elite beast |
| Gua Laolong | 7 | Dungeon Ranah 2, co-op 1-4 orang | Naga tua dirantai (bunuh atau ampuni), Kolam Sisik |
| Paviliun obat Lanyun (malam) | 8 | Bos | Tetua Mu Song |
| Kota Hongcheng | 9 | Hub kedua, kota pasar bebas | Toko, bounty board harian, trading NPC, Hua Ning, pemburu hadiah |
| Lembah Duanyun | 10 | Zona cerita | Makam Kakek Fang, pilih jalur, ritual di Menara Cahaya Yuguan atau Gua Api Yanmu |

Catatan desain musuh:

- **Spirit beast dengan pola serangan ala Monster Hunter:** tiap beast punya 2 sampai 4 serangan dengan wind-up yang terbaca, jadi pemain belajar kapan dodge dan kapan parry
- Elite beast punya serangan area yang memaksa pemain bergerak
- Boss fase 2 berubah wujud atau memanggil formasi di tanah, ini momen buat konten TikTok
- **Bos cerita butuh skill**, tidak bisa dimenangkan cuma pakai level. Ada versi hard mode untuk drop langka
- **Musuh selalu punya wajah sebelum dilawan** (Xue Ming muncul di Bab 2 sebelum duel Bab 11). Kalah yang diskrip dijelaskan lewat cerita
- **Material dari beast** (inti, kulit, tanduk) jadi bahan barter NPC dan bahan breakthrough sekarang, dan bahan alkimia serta tempa senjata nanti
- **Zona greybox lama di Studio** (Azure Sect hub, Spirit Beast Forest, Dragon Lair, dan lainnya, sebagian dibangun teman tim) dipakai ulang dan cuma diganti nama tampilan: hub jadi Sekte Lanyun, hutan jadi Hutan Lingshou, Dragon Lair jadi Gua Laolong. Desa Shiqiao dibangun baru di area kosong

## Sosial dan monetisasi

Prinsipnya: **kecepatan boleh dijual, kemenangan nggak.** Yang dijual mempercepat progres, bikin lebih nyaman, atau bikin karakter kelihatan keren. Pemain gratis tetap bisa tamat, cuma lebih lama. Game yang ramai pemain gratis juga bikin pemain bayar betah.

Sosial di versi pertama:

- Party sampai 4 orang buat lawan boss bareng
- Teman bisa nonton tribulasi dan pencerahan Dao
- **Kompetisi PvE:** leaderboard ranah tertinggi, waktu tercepat mengalahkan boss (solo dan party), event mingguan
- **Sekte pemain (update):** pemain membuat atau bergabung ke sekte sendiri, dengan kitab eksklusif, tapi build tetap bebas dicampur dengan kitab lain. Raid boss sekte dan event perang faksi Yuguan vs Yanmu menyusul

### PvP arena (update setelah rilis)

PvP hanya di arena khusus, supaya pemain yang tidak suka PvP tidak terganggu dan tidak ada ganking di zona berburu.

1. **Duel 1v1 di zona aman:** ajak pemain lain duel, tanpa matchmaking dan ranking. Jadi bahan tes PvP
2. **Arena setara:** stat dan ranah dinormalisasi, yang menentukan skill main dan pilihan build. Pemain baru langsung bisa ikut, dan top-up tidak merusak PvP
3. **Ranked dan matchmaking:** paling akhir

Finisher:

- Pendek, 2 sampai 3 detik, karena yang kalah ikut menonton
- Tidak sadis: lawan disegel dalam formasi emas, terlempar ke langit, atau dihantam pedang qi lalu pingsan. Tanpa darah
- Variasi finisher jadi kosmetik yang bisa dibuka atau dijual
- Reward arena berupa kosmetik (gelar, aura arena), bukan kekuatan

Yang tetap harus diselesaikan sebelum PvP masuk: balancing antar build dan jalur, keadilan hit detection antar ping, dan anti-exploit. Perang faksi dan zona perebutan sumber daya (Grotto-Heavens, opt-in) masuk paling akhir.

Monetisasi:

| Jenis | Item | Kategori | Kapan ditawarkan |
| --- | --- | --- | --- |
| Developer product | Starter Pack murah (pedang grade Spirit, 3 pil qi, skin) | Progres, sekali beli | Setelah breakthrough pertama |
| Gamepass | 2x qi permanen | Progres | Saat pemain mulai merasa lambat (Lingquan) |
| Gamepass | Meditasi Tingkat Tinggi (qi AFK lebih besar, progres offline) | Progres | Bab 13 (bertapa) |
| Gamepass | Slot artefak tambahan | Progres | Setelah dapat artefak kedua |
| Gamepass | Baju dan aksesoris donghua tertentu, harga tetap, bisa dicoba dulu di layar bikin karakter | Kosmetik | Di toko, setelah breakthrough pertama |
| Gamepass / dev product | Kosmetik: aura, jubah, skin pedang terbang, skin kuda dan tunggangan naga | Kosmetik | Kapan saja |
| Developer product | Pil qi (boost 30 menit), revive di boss | Konsumsi | Kapan saja |
| Developer product | Bahan breakthrough (pil penembus, kristal), juga bisa drop | Konsumsi | Saat mentok di Tahap 9 |
| Developer product | Jimat Tribulasi (qi tidak turun kalau gagal) | Konsumsi | Sebelum tribulasi |
| Developer product | Reset build, Path Reset (pilih jalur langsung, bukan acak) | Konsumsi | Path Reset setelah Bab 10 |
| Gacha senjata | Robux, semua item juga bisa didapat lewat main | Progres | Setelah Kota Hongcheng |
| Battle pass | Musiman, jalur gratis + jalur bayar | Progres dan kosmetik | Tiap update |
| Private server | Server sendiri buat latihan atau raid bareng teman | Sosial | Kapan saja |
| Premium Payouts | Dari waktu main pemain Roblox Premium | Pasif | Otomatis |

Hadiah login harian 7 hari, hari ke-7 dapat skin pedang. Belum ada UGC untuk sekarang.

Batas yang tetap dijaga:

- Cerita utama selalu gratis
- Bos cerita tetap butuh skill, arena PvP pakai stat setara
- Gacha: peluang ditampilkan sebelum beli, cek PolicyService (ArePaidRandomItemsRestricted) dan sembunyikan gacha di negara yang melarang, semua item bisa didapat lewat main
- Baju berbayar tidak diacak dan tidak menambah kekuatan, koin tidak dijual pakai Robux, dan baju preview selalu diberi tanda jelas
- Tidak ada penawaran yang menipu (timer palsu, harga coret palsu). Pemain Roblox banyak anak-anak, dan game bisa kena moderasi

## Ekonomi dan trading

Ekonomi yang hidup membuat item punya nilai di mata pemain, dan itu yang membuat mereka terus balik.

- **Kelangkaan nyata:** Biasa, Langka, Epik, Legendaris, Mitos. Drop rate Mitos benar-benar kecil
- **Item terbatas:** item event atau musiman yang tidak pernah muncul lagi
- **Sink:** mata uang dan item terus terpakai (upgrade, forging, bahan breakthrough, reset build, nanti crafting) supaya harga tidak rusak
- **Item dipakai, bukan cuma disimpan:** pedang dan aura langka terlihat jelas di combat, jadi ada alasan untuk pamer
- **Versi pertama: toko + barter NPC di Kota Hongcheng.** Pemain menukar material hasil berburu ke pedagang NPC untuk item. Tidak ada perpindahan antar akun, jadi aman dari dupe tapi tetap terasa ada ekonomi
- **Trading antar pemain (update setelah rilis):** dibuka mulai realm 2, layar konfirmasi dengan jeda beberapa detik untuk mencegah penipuan, semua transaksi tercatat
- **Item terikat:** beberapa item Mitos tidak bisa ditrade sama sekali, supaya dampak terburuk kalau ada celah tetap terbatas
- **Alkimia pil dan tempa senjata (update setelah rilis):** bahan dari berburu, hasilnya bisa dipakai atau diperdagangkan. Alkimia tidak instan: bahan herbal dimasukkan manual ke tungku, suhu api dijaga dengan qi, dan kalau gagal tungku meledak dan melukai karakter. Buff permanen dari pil dibatasi (tiap jenis pil hanya efektif sekali) supaya ekonomi dan keseimbangan kekuatan tidak rusak

### Anti-dupe

Dupe bisa diatasi dengan 3 lapis pengaman. Didesain sejak sistem inventory pertama dibuat, bukan ditambal belakangan. Penanggung jawab: Will.

| Lapis | Yang dilakukan |
| --- | --- |
| Mencegah | Session locking dengan library teruji (ProfileStore), inventory dikunci selama trade, trade batal kalau salah satu pemain keluar, data disimpan sebelum pindah server, pertukaran atomik, semua divalidasi server |
| Mendeteksi | ID unik untuk item Legendaris dan Mitos, pengecekan otomatis berkala mencari ID kembar, log semua transaksi, peringatan untuk pola aneh |
| Memulihkan | Hapus item hasil dupe berdasarkan ID tanpa reset ekonomi, ban akun yang sengaja mengeksploit berdasarkan log |

Catatan: barter antar pemain tidak menghilangkan risiko dupe, karena dupe muncul dari cara item dipindah dan disimpan, bukan dari ada tidaknya mata uang.

Sikap soal RMT: tidak difasilitasi dan tidak dipromosikan, di game maupun di Discord. Ada aturan komunitas dan fitur report penipuan, dan trading in-game dibuat aman supaya pemain tidak perlu bertransaksi di luar.

## UI dan efek

Tata letak simpel, feedback tebal. Layar bersih saat main biasa, efek besar muncul sebentar sebagai respons aksi pemain lalu hilang.

Yang simpel:

- HUD minimal: HP, bar qi, 4 tombol skill, ultimate, dash. Sisanya di menu. Di PC tombol skill ada di gulungan gaya Cina yang bisa dilipat (kanan bawah, tombol K), di HP tombolnya tetap kelihatan
- Tombol besar di area jempol untuk HP
- Maksimal 2 klik ke fitur apa pun (inventory, kitab teknik, Dao, toko)
- Satu gaya bingkai konsisten (giok, kayu tipis, atau pernis dan emas), tidak ramai ornamen

Yang tebal:

- Angka damage besar dengan efek pop, warna beda untuk biasa, kritikal, dan elemen
- Breakthrough dan pencerahan Dao: layar redup, tulisan kaligrafi besar, kilat, aura meledak
- Drop item: pilar cahaya sesuai kelangkaan, item Mitos punya efek dan suara yang terlihat pemain sekitar
- Tiap tombol dan menu punya animasi kecil dan suara
- Notifikasi penting muncul sebagai banner singkat

Aturan:

1. Efek tidak boleh menutupi tanda serangan musuh
2. Efek sendiri tampil penuh, efek pemain lain diredam
3. Wajib ada setting Efek: Tinggi, Sedang, Rendah untuk HP spesifikasi rendah
4. Kaligrafi hanya untuk momen besar, angka dan menu pakai font yang mudah dibaca

## Scope Rilis 1 dan pertanyaan terbuka

Dikecilin 24 Des 2026 karena tim tinggal berdua. Rilis 1 cuma buat ngebuktiin satu hal: combat-nya bikin orang balik main.

| Bagian | Isi Rilis 1 |
| --- | --- |
| Combat | Pedang es: combo, dash, parry, skill V "Frozen Domain" |
| Area | Satu zona berburu, usulan Hutan Lingshou, dengan titik aman kecil. Bentuknya diputusin B |
| Musuh | 1-2 jenis binatang roh |
| Bos | 1 bos dengan pola serangan. Usulan: Pan Wei, karena badannya manusia, jadi gerakan pedang bisa dipakai ulang dan nggak perlu commission model |
| Progresi | Ranah 1 Tiegu, tahap 1-9. Qi didapat dari ngalahin musuh |
| Data | Progres kesimpan aman pakai session locking |
| Wajib teknis | Bisa dimainin di HP, efek Tinggi/Sedang/Rendah, HUD minimal |

Syarat mulai ngerjain Rilis 1: tes combat ke 3-5 orang lolos (batas 31 Januari 2027, lihat 02 Rencana).

Yang ditunda. Masuk satu per satu setelah Rilis 1, urutannya ngikutin data pemain:

| Urutan | Isi |
| --- | --- |
| Duluan | Pedang kedua, ultimate cut-in, breakthrough dengan tribulasi, ranah 2, terbang pakai pedang, jualan pertama |
| Berikutnya | Palm Manual, Prolog dan Desa Shiqiao, Sekte Lanyun, ranah 3, Gua Laolong dan Mu Song, bikin karakter sendiri |
| Nanti | Cutscene 1-8, Kota Hongcheng dan bounty board, Bab 10 dan pilih jalur, Dao, barter NPC, gacha senjata |

Desain yang udah jadi (pedang lain, cutscene, Ink Brush, layar bikin karakter) disimpan, nggak dibuang.

Cara meringankan beban: beli aset dan VFX pack dari Creator Store, commission bagian tersulit (model boss, animasi ultimate), pakai AI untuk kode rutin dan draft teks lore, dan bagi tugas sesuai pembagian tim.

Perbandingan target lengkap ranah 1-3 (dicicil setelah Rilis 1) dan nanti:

| Target lengkap ranah 1-3 | Nanti |
| --- | --- |
| Fana + ranah 1 sampai 3 (Tiegu, Lingquan, Neitian) | Ranah 4 sampai 9 (Fuwen sampai Feisheng), lalu tangga baru Shangjie dan Xingyu |
| Combat: combo, dash, parry, skillshot | Spell elemen sebagai penutup combo |
| Sword dan Palm Manual, bisa dicampur, skill per pedang | Kitab baru dan kitab eksklusif sekte |
| Beast dengan pola serangan, bos Pan Wei dan Mu Song | Xue Ming, Patriark Xue Tianba (raid), Jing Tianzun (raid akhir) |
| Semua mulai fana, pilih Xiandao atau Modao di Bab 10 | Event perang faksi Yuguan vs Yanmu, New Game+ dengan jalur lain |
| Stat bebas + reset build | Kitab tingkat Bumi dan Langit lebih banyak |
| Dao tingkat 1 sampai 3 (bisa menyusul) | Dao baru dan tingkat lebih tinggi |
| Story Prolog sampai Bab 10, Codex awal | Bab 11-18 (Update 1 dan 2), Shangjie (Bab 19-21), Xingyu (Bab 22-24 + Epilog) |
| Zona Xiajie awal, kuda dan pedang terbang | Zona Xiajie lain, Shangjie, Xingyu |
| Meditasi AFK di zona aman | Progres offline |
| Mata uang, toko, barter NPC, drop dengan kelangkaan, gacha senjata | Trading, alkimia berisiko, tempa senjata |
| PvE, party co-op, leaderboard | Sekte pemain, duel 1v1, arena setara, ranked, raid |

### Ide untuk nanti (belum diputuskan)

Dicatat sekarang supaya arsitektur kode disiapkan dari awal, terutama sistem skill.

- **Rakit teknik sendiri:** gabungkan gerakan dari kitab yang dikuasai jadi jurus sendiri, beri nama, pilih warna aura VFX
- **Jalan hidup non-combat:** alkemis, penempa, atau pedagang yang tetap bisa kuat dan dihormati
- **Gua kultivasi pribadi:** tempat meditasi yang bisa dihias dan dipamerkan
- **Pangkat sekte:** murid pelayan, murid luar, murid dalam, murid inti, tetua. Progresi kedua di luar ranah
- **Iblis batin:** di tribulasi ranah atas, lawan bayangan diri sendiri dengan build yang sama
- **Beast roh pendamping:** dijinakkan dari beast liar, ikut bertarung, bisa naik level
- **Formasi:** pola di tanah sebelum boss untuk buff party atau jebakan
- **Mini-game meridian:** variasi breakthrough di ranah atas, menyusun jalur meridian yang kusut
- **Grotto-Heavens:** area dengan qi dan herbal langka yang diperebutkan, hanya sebagai zona opt-in

Penilaian lengkap tiap ide dan kolom keputusan tim ada di file Penilaian Ide Game Kultivasi.xlsx.

Pertanyaan yang harus dijawab tim:

- [ ] Nama game final? (nama kerja: Qi Cultivation, judul cerita: The Threefold Expanse: Debu yang Menantang Langit)
- [x] Nama dunia: Xiajie, Shangjie, Xingyu (diputuskan 27 Okt 2026)
- [x] Gaya visual: stylized hybrid / stylized PBR (diputuskan 21 Des 2026, menggantikan semi-realistis 19 Okt)
- [x] VFX dan animasi: will ngarahin, Claude ngerjain (sejak C keluar, 24 Des 2026)
- [ ] Berapa budget commission untuk visual tersulit (model boss, animasi ultimate)? Patokan awal 3-5 juta, belum kepakai di Rilis 1
- [ ] Bos Rilis 1: Pan Wei (usulan) atau elite beast Hutan Lingshou?
- [x] Nama realm: Tiegu sampai Feisheng (diputuskan 27 Okt 2026). Nama skill final masih terbuka
- [x] Ras: dihapus, semua pemain mulai fana dan memilih jalur di Bab 10 (diputuskan 27 Okt 2026)
- [x] Premis story dan sekte awal: Story Draft 1.0, Sekte Lanyun (diputuskan 27 Okt 2026)
- [ ] Nama tangga ranah Shangjie dan Xingyu
- [ ] Nama dan efek tiap tingkat Dao Pedang dan Dao Telapak
- [ ] Nama 5 stat final
- [ ] Lore bible: usulan will, dibekuin sampai Rilis 1 keluar
- [ ] Promosi: usulan will rekam klip, B potong dan upload. B belum ditanya

## Rencana pre-produksi

Sebelum masuk tools, konsep dan flow dimatangkan dulu, lalu prototype dibuat untuk menjawab pertanyaan spesifik. Target tahap 1-2 maksimal 2 minggu, karena jawaban terpenting baru keluar dari prototype.

1. **Matangkan konsep jadi GDD:** dokumen ini, dilengkapi angka progresi kasar (lama tiap realm, qi per beast, qi AFK per jam) dan lore. Status: tempo per ranah dan cerita sudah ada di Alur Game dan Story Draft 1.0
2. **Flow:** player journey sampai realm 3, isi satu sesi main 20-30 menit, dan alur layar UI
3. **Prototype dengan greybox** (kotak abu-abu, tanpa aset final), satu pertanyaan per prototype
4. **Baru tools dan arsitektur:** roblox-ts + Rojo, struktur kode, modul, alur data client dan server

| Prototype | Pertanyaan | Kriteria lolos |
| --- | --- | --- |
| P1 Combat feel | Lawan 1 beast pakai combo, dash, parry, 2 skill: enak atau kaku? Parry terasa adil di ping tinggi? | 3 orang di luar tim mau main 5 menit tanpa disuruh, dan parry sukses tanpa merasa dicurangi |
| P2 Loop progresi | Bertarung, Serpihan menyerap qi, tribulasi, breakthrough: bikin pengen lanjut? | Tester minta satu ronde lagi |
| P3 Terbang pakai pedang | Kontrol enak di PC dan HP? | Bisa terbang ke titik tujuan tanpa frustrasi |
| P4 Ultimate cut-in | Dramatis atau mengganggu? | Tester mau lihat lagi, tidak minta skip |
| P5 Build dan Dao | Campur kitab dan naik tingkat Dao terasa berarti? | Dua tester bikin build berbeda dan bisa jelaskan alasannya |
| P6 Hook 30 menit | Prolog, desa, pembakaran, qi bangkit: emosi kena dan pemain lanjut? | Tester tidak skip semua cutscene dan main sampai breakthrough pertama |

Setelah P1 lolos, rekam klip combat, ultimate, dan breakthrough lalu unggah ke TikTok dan YouTube Shorts sebagai tes minat pasar. Komentar seperti "game apa ini" atau "kapan rilis" jadi sinyal bagus.

Catatan teknis lokalisasi: semua teks game disimpan di satu tempat sejak awal (bukan ditulis langsung di kode) supaya bisa diterjemahkan otomatis lewat fitur Roblox.

Preview animasi konsep (2D dan 3D) yang sudah dibuat hanya gambaran alur, timing, kamera, dan feel. Bukan gambaran grafis final. Patokan kualitas visual: game kultivasi saingan di Roblox sebagai standar minimum, plus Blox Fruits dan battlegrounds anime untuk rasa combat dan VFX. Gaya dunia stylized hybrid, bukan realistis.

Kalau P1 tidak lolos, prototype lain ditahan sampai combat terasa enak.
