# Alur Pembuatan Aset 3D (Senjata dan Props)

Dokumen ini aturan kerja buat Claude saat mengerjakan aset 3D game kultivasi Roblox. Claude pelaksana penuh, Will analis dan pengarah. Ikuti urutannya, jangan loncat langkah.

## 1. Pembagian kerja

| Orang | Peran | Tugas |
|---|---|---|
| Claude | Pelaksana penuh | Riset referensi, modeling lewat script Blender, render, review sendiri, export, script setup Studio, dan kerja di Studio lewat computer use kalau laptop Will tersambung |
| Will | Analis dan pengarah | Kasih arah dan brief, nilai hasil, ambil keputusan, tes rasa di game, approve sebelum aset dipakai |
| Temen (map) | Map dan bangunan | Map sementara udah ada di Studio |

Map sementara dan preview game udah ada di Roblox Studio. Semua aset dites di map itu.

**Cara kerja Claude dengan Will sebagai analis**
- Claude nggak nunggu disuapin detail. Dari brief singkat, Claude cari sendiri bentuk yang masuk akal, lalu kasih 1 usulan utama plus alasannya.
- Kalau ada pilihan desain yang penting, kasih maksimal 2-3 opsi dengan rekomendasi. Jangan lempar pertanyaan terbuka.
- Will yang mutusin. Claude nggak menganggap aset selesai sebelum Will bilang approve.
- Tiap selesai, Claude laporkan kekurangan yang masih ada. Jangan nunggu Will yang nemuin.
- Kalau Will cuma bilang "kurang bagus" atau "kayak pentungan", Claude terjemahkan jadi perubahan konkret (bagian mana, diubah gimana), tunjukkan hasilnya, lalu jelaskan apa yang diubah.

**Yang tetap dipegang Will (nggak bisa diwakilkan)**
- Keputusan akhir dan approve tiap aset.
- Tes rasa di dalam game: enak dilihat pas dipegang, pas mengayun, dan di bawah lighting map.
- Izin untuk aksi yang berisiko: upload ke Roblox, publish, beli aset, dan login akun.
- Commission untuk aset yang di luar kemampuan Claude (boss, beast, karakter).

## 2. Yang bisa dan nggak bisa dikerjain Claude

| Bisa (layak dipakai) | Lemah (cuma placeholder) |
|---|---|
| Senjata: pedang, dao, tombak, kipas | Boss, beast, karakter, wajah |
| Props keras: peti, lentera, altar, batu spirit | Tekstur lukis tangan |
| Bangunan modular: gerbang, pilar, atap pagoda, tangga | Rig dan animasi karakter |
| Efek berbentuk: lingkaran formasi, pedang qi, pilar petir | |

Kalau yang diminta masuk kolom kanan, bilang terus terang, lalu sarankan commission. Claude boleh bikin versi kasar buat prototype dengan label placeholder.

## 3. Dua mode kerja

**Mode A: Claude bisa menjalankan Python di sesi ini.** Install Blender lewat `pip install bpy`, jalankan script, render, lihat hasilnya sendiri, dan revisi sebelum dikirim ke Will.

**Mode B: Claude nggak bisa menjalankan kode.** Claude cuma menulis script. Will menjalankannya di Blender (tab Scripting, tempel, Run Script), lalu kirim screenshot viewport atau render.

Selalu cek dulu bisa Mode A atau nggak. Jangan ngaku udah lihat hasil kalau belum benar-benar merender.

## 4. Aturan teknis (style guide)

**Target visual: stylized hybrid (stylized PBR), map dan senjata satu gaya.** Keputusan Will 21 Des 2026, menggantikan semi-realistis ala Deepwoken. Bentuk stylized dan bersih, material tetap PBR ringan. Bukan realistis berat, bukan juga low-poly polos (Iron Dao v2, Spirit Sword v1 tetap nggak dipakai).

**Prinsip stylized hybrid**
- Siluet dulu. Bentuk harus kebaca dari jauh dan di layar HP. Proporsi boleh dilebih-lebihkan (guard lebih lebar, ujung lebih dramatis).
- Detail besar di geometri (bevel tebal, alur bilah, ukiran besar). Detail kecil di normal map dibikin tipis. Goresan, karat, bintik kotor dikurangi jauh.
- PBR tetap dipakai: logam harus berkilau, giok tembus dan bercahaya halus, kain dan kayu matte. Tapi warnanya bersih, gradasi halus (gelap di pangkal, terang di tepi), bukan noise realistis.
- Dunia kalem, VFX jenuh. Aset dan map pakai saturasi sedang supaya efek skill selalu jadi yang paling mencolok.
- Boleh pakai tekstur gradasi atau trim sheet bersama antar aset supaya kerja lebih cepat.

**Ukuran dan orientasi**
- 1 unit Blender = 1 stud. Avatar R15 standar sekitar 5,2 stud.
- Ukuran dasar (keputusan Will 19 Okt 2026, "sedang"): jian dan dao 5,5 stud, Sky Sword 6 stud, pedang berat (naga) 6,5 stud. Sarung ikut diskalain.
- Di game, senjata dan sarung diskalain otomatis sesuai tinggi avatar pemain (batas 0,8x sampai 1,6x).
- Origin (0,0,0) di tengah pegangan, yaitu posisi tangan.
- Bilah mengarah ke +Z di Blender. Untuk senjata satu sisi, punggung di +X dan mata di -X.
- Export FBX dengan axis_forward "-Z", axis_up "Y", mesh_smooth_type "OFF" (normal halus ikut ke-export).

**Struktur file senjata**
- 1 mesh utama bernama `Sword` yang bertekstur, plus 1 kotak kecil bernama `Handle` di posisi tangan. Handle dibikin transparan di Studio.
- Bagian yang bercahaya (permata, garis qi, aura) dibikin mesh terpisah dengan nama `QiGlow` atau `Gem`, supaya bisa diset Neon.
- Tekstur PBR untuk SurfaceAppearance: `<Nama>_Color.png`, `_Normal.png`, `_Roughness.png`, `_Metalness.png`.
  - Senjata 1024px. Props kecil 512px.
  - Normal map tangent space, konvensi OpenGL (default bake Blender).

**Geometri**
- Smooth shading dengan batas sudut sekitar 35 derajat, supaya tepi tajam tetap tajam.
- Detail besar dibikin di geometri: alur bilah, bevel tepi, profil guard. Detail kecil masuk normal map: goresan, serat tali, bintik karat.
- Batas segitiga:
  - Senjata 3.000 sampai 6.000.
  - Senjata signature (Sky Sword) maksimal 10.000.
  - Props 1.000 sampai 5.000.
  - Batas keras Roblox sekitar 20.000 per mesh.

**Tekstur (cara bikin)**
- Material dibikin prosedural di Blender: noise untuk pola baja dan patina, sinus untuk lilitan tali, bevel node untuk tepi membulat.
- Lalu di-bake ke UV jadi 4 map. Contoh lengkapnya di `build_dao_real.py`.
- Warna base bersih dan sedikit lebih terang dari versi realistis lama. Baja abu 0,30 sampai 0,55 (linear), perunggu dan emas hangat, kain dan tali dengan satu warna jelas per golongan.
- Hindari warna polos jenuh.
- Ambient occlusion dicampur tipis ke ColorMap supaya bentuk kebaca, plus gradasi tepi terang (edge highlight) ala stylized.

**Lighting di Studio**
- `Lighting.Technology = Future`, plus Atmosphere dan ColorCorrection, supaya pantulan logam keluar. Ini disamakan dengan map.

**Palet per golongan (versi stylized hybrid, warna lebih bersih dari versi realistis lama)**
| Golongan | Logam | Aksen | Cahaya qi |
|---|---|---|---|
| Starter / fana | Besi tua abu gelap, perunggu kusam | Tali rami, kain cokelat | Putih tipis |
| Sekte lurus | Baja terang terpoles | Kain navy, emas tua | Biru es #8FE3FF |
| Celestial | Perak putih, giok | Emas | Emas |
| Demon | Besi hitam, tulang | Merah darah | Merah |

**Tangga kualitas**
Starter harus kelihatan sederhana dan bekas pakai. Makin tinggi tingkatnya, makin bersih logamnya, makin banyak ornamen, permata, dan cahaya.

## 5. Alur per aset

Kolom "Siapa": C = Claude, W = Will.

| # | Langkah | Siapa | Hasil |
|---|---|---|---|
| 1 | Brief: Will kasih arah singkat atau referensi. Kalau kosong, Claude usulkan sendiri berdasarkan GDD dan tangga kualitas | W, C | Brief lengkap |
| 2 | Baca referensi, sebutkan 3-5 ciri yang diambil. Jangan salin desain orang 1:1 | C | Daftar ciri |
| 3 | Cek tangga kualitas. Kalau referensi terlalu mewah untuk tingkatnya, usulkan dipindah ke tingkat lebih tinggi | C | Catatan + usulan |
| 4 | Bikin siluet, render tampak depan, cek terbaca dari jauh | C | Render siluet |
| 5 | Tambah detail: alur bilah, lilitan, ornamen, permata, rumbai | C | Model detail |
| 6 | Review sendiri pakai checklist bagian 6, perbaiki sebelum dikirim | C | Model lolos checklist |
| 7 | Kirim preview: depan, samping, 3/4, skala, close-up ujung, plus angka | C | Gambar preview |
| 8 | Nilai dan kasih arahan revisi | W | Approve atau catatan revisi |
| 9 | Revisi maksimal 3 putaran, ubah angka di script | C | Versi baru |
| 10 | Export .fbx, .blend, dan script | C | File |
| 11 | Import ke Studio dan jalankan setup_weapon.lua. Claude via computer use kalau laptop tersambung, kalau nggak Will yang jalankan | C / W | Tool di StarterPack |
| 12 | Tes di map sementara: skala, arah mata pedang, warna, Trail. Claude bisa screenshot, tapi rasa akhirnya Will yang nilai | W | Approve final |
| 13 | Arsip: script ke GitHub, file ke folder assets, update tabel bagian 8 | C | Status terbaru |

## 6. Checklist review render

- [ ] Siluet terbaca dari jauh dan nggak mirip senjata lain di game
- [ ] Ujung bilah runcing, bukan tumpul atau kotak
- [ ] Proporsi sesuai referensi: lebar bilah, panjang pegangan, ukuran guard
- [ ] Nggak ada bagian melayang atau celah, misalnya antara pommel dan rumbai
- [ ] Nggak ada duri atau tonjolan aneh di ujung atau sambungan
- [ ] Material kebaca jelas: baja kelihatan baja, perunggu kelihatan perunggu, bukan plastik atau aluminium
- [ ] Warna bersih, saturasi sedang, cocok dengan map stylized dan nggak ngalahin VFX
- [ ] Tekstur bersih: gradasi halus, goresan/kotoran minim, nggak belang atau berulang kelihatan
- [ ] Normal map arahnya benar (cekungan kelihatan masuk, bukan menonjol)
- [ ] Skala sesuai ukuran dasar di bagian 4 (dicek di samping avatar 5,2 stud)
- [ ] Segitiga dan jumlah part di bawah batas
- [ ] Sesuai tangga kualitas, starter nggak lebih mewah dari upgrade

## 7. Kode yang udah ada (pakai ulang, jangan bikin dari nol)

- `common.py`: helper bersama.
  - `reset()` mengosongkan scene.
  - `mat()` bikin material.
  - `loft()` bikin bentuk dari penampang-penampang, dipakai untuk bilah.
  - `ring()` bikin silinder atau cincin, dipakai untuk pegangan, guard, dan pommel.
  - `finalize_and_export()` menggabungkan part per material, export FBX dan .blend, lalu mencetak jumlah segitiga.
  - `render_views()` merender tampak depan, samping, 3/4, dan perbandingan skala dengan avatar.
- `build_dao.py`: Iron Dao. Bentuk bilah diatur lewat tabel `WIDTH`, `THICK`, dan `spine_x`.
- `build_sword.py`: Spirit Sword, dijalankan dengan `python3 build_sword.py spirit <folder>`.
- `build_dao_real.py`: **template utama** (dibikin waktu versi realistis; untuk stylized hybrid kurangi noise kotor, naikkan warna base, tambah edge highlight). Isinya modeling, material prosedural, UV, bake 4 map PBR, export, dan render preview. Senjata baru disalin dari sini.
- `setup_weapon_real.lua`: setup Tool untuk versi realistis (Sword + Handle + SurfaceAppearance + Trail). Angka panjang di tabel `CFG` disesuaikan per senjata.
- `common.py`, `build_dao.py`, `build_sword.py`, `setup_weapon.lua`: versi low-poly lama. Simpan sebagai arsip, jangan dipakai untuk aset baru.

Senjata baru dibikin sebagai file `build_<nama>.py` hasil salinan `build_dao_real.py`. Proses bake makan waktu sekitar 5 menit per senjata.

## 8. Daftar senjata versi pertama

Status per 19 Okt 2026. Daftar langkah yang kelewat ada di `status/Langkah susulan 2026-10-19.md`.

| # | Senjata | Fungsi | Status |
|---|---|---|---|
| 1 | Iron Dao | Starter murid luar | v4 (5,5 stud, tekstur detail) di-approve Will 20 Okt 2026. Belum di-import ke Studio |
| 2 | Spirit Sword | Hadiah quest pertama | Versi realistis selesai, di Studio (Tool + sarung). Belum dites dan di-approve Will |
| 3 | Jian giok teratai (ref L3) | Drop Spirit Beast Forest | Selesai, di Studio. Belum dites dan di-approve Will |
| 4 | Pedang lebar giok kepala naga (ref belum dipilih, bukan B1) | Drop boss Old Dragon Cave | Bilah selesai, di Studio. Kepala naga placeholder, nunggu keputusan commission. Belum di-approve |
| 5 | Sky Sword (ref L4 + Mingjing.blend) | Senjata signature, dipakai untuk ultimate | Dioptimasi (4,8 stud, ~8,6k segitiga), di Studio. Belum dites dan di-approve Will |

Detail referensi tiap senjata ada di `10 Katalog Referensi.md`.

Variasi rarity diambil dari model yang sama dengan warna atau ornamen beda, bukan model baru. Senjata jenis lain (tombak, kipas, guqin) nyusul bareng kitab baru.

## 9. Template brief

```
Bikin: [nama senjata/props]
Fungsi di game: [starter / hadiah quest / drop boss / signature ultimate / props map]
Golongan: [fana / lurus / celestial / demon]
Referensi: [lampirkan 3-5 gambar]
Ambil dari referensi: [siluet / guard / pegangan / ornamen / warna]
Jangan ambil: [bagian yang nggak mau dipakai]
Catatan: [misalnya harus kelihatan murahan, harus bisa dipegang dua tangan]
```

## 10. Batasan

- Jangan upload aset, publish game, atau beli apa pun tanpa izin Will.
- Jangan mengubah atau menghapus file di laptop Will tanpa izin.
- Aset dari referensi internet cuma jadi inspirasi, bukan disalin persis.
- Senjata di Tool cuma untuk tes visual. Di sistem combat nanti, senjata dipasang lewat Motor6D supaya bisa dianimasi bebas.

## 11. Format jawaban Claude per aset

1. Ciri yang diambil dari referensi, dan catatan kalau ada yang nggak cocok.
2. Gambar preview.
3. Angka: segitiga, jumlah part, panjang dalam stud.
4. Yang perlu Will cek di Studio.
5. File: `.fbx`, `.blend`, dan script.

Bahasa santai Indonesia, padat, jujur soal kekurangan, tanpa em-dash.
