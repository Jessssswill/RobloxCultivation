# Panduan Prompt: Urutan Kerja dengan Claude

Cara pakai: kirim prompt sesuai urutan. **Satu prompt = satu langkah.** Jangan lanjut ke prompt berikutnya sebelum "Selesai kalau" terpenuhi. Kalau bingung lagi di mana, pakai Prompt S (status).

File yang harus ada di project sebelum mulai:
- `09 Alur Pembuatan Aset 3D.md`
- `10 Katalog Referensi.md`
- `11 Panduan Prompt.md` (file ini)
- Folder referensi (gambar)
- `build_dao_real.py`
- `setup_weapon_real.lua`
- `Mingjing.blend`

---

## Prompt harian

### Prompt 0: Buka sesi (kirim di awal setiap chat baru)
```
Baca 09 Alur Pembuatan Aset 3D, 10 Katalog Referensi, dan 11 Panduan Prompt.
Lalu jawab singkat:
1. Kamu bisa menjalankan Python/Blender di sesi ini atau nggak (Mode A atau B)?
2. Status tiap aset di tabel bagian 8 dokumen 09.
3. Langkah berikutnya menurut urutan di Panduan Prompt.
Jangan mulai kerja dulu sebelum gua bilang lanjut.
```
**Selesai kalau:** Claude menyebut mode kerjanya, status aset, dan langkah berikutnya dengan benar.

### Prompt S: Cek status (kapan aja kalau lupa lagi di mana)
```
Kita lagi di langkah mana di Panduan Prompt? Apa yang udah selesai, apa yang belum, dan apa yang lagi nunggu keputusan gua?
```

### Prompt T: Lapor hasil tes Studio
```
Hasil tes [nama aset] di Studio:
- Skala: [pas / kegedean / kekecilan]
- Arah mata pedang: [benar / miring ke ...]
- Tekstur: [kebaca benar / ada yang aneh: ...]
- Rasa pas dipegang dan diayun: [...]
[lampirkan screenshot]
Perbaiki yang perlu, terus update status di tabel bagian 8.
```

### Prompt R: Revisi (maksimal 3 kali per aset)
```
Revisi [nama aset]: [yang kurang, boleh bahasa bebas, misal "ujungnya kayak pentungan"].
Terjemahkan jadi perubahan konkret, tunjukkan sebelum/sesudah, dan sebutkan sisa kekurangannya.
```

### Prompt A: Approve
```
[Nama aset] approve. Arsipkan sesuai langkah 13 di dokumen 09, update tabel bagian 8, lalu sebutkan langkah berikutnya.
```

---

## Urutan kerja

Tiap langkah di bawah memakai pola yang sama:
1. Kirim prompt langkahnya.
2. Claude ngirim preview.
3. Kalau perlu revisi, pakai Prompt R.
4. Lu tes di Studio, lalu lapor pakai Prompt T.
5. Kalau udah oke, kirim Prompt A.

### Langkah 1: Tes Iron Dao v3 di Studio
Yang ngerjain lu sendiri, tanpa prompt ke Claude:
1. Import `IronDao.fbx` di Studio.
2. Jalankan `setup_weapon_real.lua`.
3. Isi 4 tekstur.
4. Set `Lighting.Technology` ke Future.
5. Tes di map, lalu kirim hasilnya pakai **Prompt T**.

**Selesai kalau:** Iron Dao kebaca bagus di map realistis dan arah pegangannya benar. Ini sekaligus membuktikan jalur kerjanya jalan. Kalau gagal di sini, beresin dulu sebelum lanjut ke senjata lain.

### Langkah 2: Spirit Sword versi realistis
```
Kerjakan urutan kerja nomor 1 di Katalog bagian 7: bikin ulang Spirit Sword versi semi-realistis.
Referensi L1. Template build_dao_real.py. Ikuti alur 13 langkah dan checklist di dokumen 09.
Ingat tangga kualitas: harus kelihatan lebih bagus dari Iron Dao.
```
**Selesai kalau:** preview lolos checklist, lalu dites dan di-approve.

### Langkah 3: Sky Sword dari Mingjing
```
Kerjakan urutan kerja nomor 2 di Katalog bagian 7: optimasi Mingjing.blend jadi Sky Sword.
Target: panjang sekitar 4,8 stud, maksimal 10.000 segitiga, origin di pegangan, struktur Sword + QiGlow + Handle, bake 4 map PBR.
Tunjukkan perbandingan sebelum dan sesudah optimasi.
```
**Selesai kalau:** ukuran dan jumlah segitiga sesuai target, detail utama (crystal, untaian mutiara, rumbai) masih ada, dan glow-nya kebaca di Studio.

### Langkah 4: Drop Spirit Beast Forest (L3)
```
Kerjakan urutan kerja nomor 3 di Katalog bagian 7: jian giok teratai dari referensi L3.
Ubah minimal 3 ciri dari referensi supaya jadi desain sendiri. Sebutkan ciri mana yang diubah.
```

### Langkah 5: Drop boss Old Dragon Cave (B1 batal, itu referensi pose pedang terbang)
```
Kerjakan urutan kerja nomor 4 di Katalog bagian 7: pedang lebar giok kepala naga dari referensi B1.
Kepala naga itu bagian tersulit. Bikin versi yang bisa dicapai lewat script dulu, lalu nilai jujur apakah perlu commission.
```
**Catatan:** kalau Claude bilang hasilnya nggak layak, model kepala naga masuk daftar commission. Badan pedangnya tetap dari Claude.

### Langkah 6: Sarung pedang
```
Kerjakan urutan kerja nomor 5 di Katalog bagian 7: sarung untuk Iron Dao dan Spirit Sword, dipasang di pinggang kiri seperti referensi P2.
Sertakan script Studio untuk memasang sarung ke avatar, dan tunjukkan posisinya terhadap avatar.
```

### Langkah 7: Animasi combat (prototype P1)
Kerjakan bertahap, satu prompt per kelompok animasi. Jangan semua sekaligus.
```
Kerjakan urutan kerja nomor 6 di Katalog bagian 7, kelompok [pilih: idle / combo ringan 1-4 / serangan berat + parry / skill].
Ikuti tabel animasi di Katalog bagian 4 dan aturan pegangan: jian satu tangan, tangan kiri jari pedang.
Jelaskan dulu cara kamu bikin animasinya di Roblox dan batasannya sebelum mulai.
```
Urutan kelompoknya:
1. Idle (santai dan combat)
2. Combo ringan 1-4
3. Serangan berat dan parry
4. Skill tusukan dan putaran

**Selesai kalau:** tiap kelompok dites di Studio dan "kerasa enak" menurut lu. Ini bagian yang paling butuh penilaian lu sebagai analis.

### Langkah 8: Props map untuk temen yang pegang map
```
Kerjakan urutan kerja nomor 7 di Katalog bagian 7: props map gaya Tiongkok semi-realistis.
Urutan: lentera, pilar merah, pagar batu, gerbang sekte. Satu props per prompt.
Pastikan skala dan material cocok dengan map stylized hybrid (lihat 09 bagian 4).
```

---

## Aturan supaya nggak loncat-loncat

1. **Satu prompt satu langkah.** Kalau di tengah jalan muncul ide baru, catat di daftar ide, jangan dikerjain sekarang:
   ```
   Catat ide ini ke daftar "nanti", jangan dikerjain sekarang: [ide]
   ```
2. **Jangan mulai aset baru sebelum yang sekarang di-approve** (Prompt A).
3. **Revisi maksimal 3 kali.** Kalau masih kurang, tentukan salah satu: terima apa adanya, ganti referensi, atau masukkan ke daftar commission.
4. **Tiap akhir langkah, Claude wajib menyebut langkah berikutnya.** Kalau nggak disebut, tanya pakai Prompt S.
5. **Chat panjang dipecah.** Satu aset satu chat. Mulai chat baru selalu pakai Prompt 0.
