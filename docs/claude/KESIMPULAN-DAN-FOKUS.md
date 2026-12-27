# Kesimpulan dan fokus (22 Des 2026)

Dibaca di awal tiap sesi, sebelum mulai kerja. Isinya: satu hal yang lagi dikejar, yang dibekuin, dan kesalahan lama yang nggak boleh keulang.

## Satu fokus

**1 menit gameplay pedang es yang beneran seru: satu pedang, satu jenis musuh, satu area kecil.**

Kita nggak ngulang dari nol. Combo, sistem skill, cutscene, dan desa udah ada dan kepakai. Yang bikin berantakan itu terlalu banyak kerjaan kebuka barengan.

Dikerjain urut. Langkah berikutnya baru mulai kalau yang sekarang udah memenuhi "Selesai kalau".

| # | Langkah | Selesai kalau |
|---|---|---|
| 1 | Beresin repo dan Studio (**selesai 24 Des**, PR #8) | Tabel "Beda Studio dan repo" di bawah kosong, semua branch yang kepakai udah masuk `main` |
| 2 | Kunci gerakan: postur, basic attack, lalu gerakan skill V (**dikunci will 24 Des**) | will bilang OK habis main sendiri di Studio, bukan dari gambar |
| 3 | Pedang es v10 (**di-OK will 24 Des**) | Kepasang di tangan, dilihat dari kamera main, will OK |
| 4 | **Serigala yang serangannya interaktif, nggak ngebosenin** (sekarang di sini). Diubah will 27 Des: reaksi kena pukul standar game Roblox aja, karena serigala cuma buat farming | Usulan, belum di-OK will: lawan kawanan serigala bikin pemain harus gerak (dash atau parry), dan nggak bosen habis 10 ekor |
| 5 | Rapiin area tarung, tes ke 3-5 orang | Mereka main tanpa dijelasin, dan mau main lagi tanpa disuruh |

**Batas waktu: 31 Januari 2027** buat langkah 5. Tim tinggal berdua sejak 24 Des 2026 (will + temen yang pegang map). Habis lolos, lanjut ke Rilis 1: isinya di GDD bagian "Scope Rilis 1", perannya di doc 02.

Kalau hasil langkah 5 belum seru, balik ke langkah 2 atau 4. Jangan nambah konten.

## Dibekuin sampai langkah 5 lolos

Cerita, cutscene (PR #4), ult Ink Brush, aura pedang, pedang lain, skill baru, breakthrough/tribulasi, UI baru.

- **Pengecualian dari will, 23 Des:** desain pedang lain dibuka lagi, satu per satu. Lotus Jade Jian dulu, usulan berikutnya Dragon Jade Blade lalu Spirit Sword. Iron Dao dibiarin.
- Ide baru masuk ke "Ide yang disimpan" di `STATUS-KERJAAN.md`, nggak langsung dikerjain.
- Map dipegang map designer dan dia mutusin sendiri. Pembekuan ini cuma buat sesi will.
- **Pengecualian dari will, 27 Des:** selama temennya liburan, will yang ngerjain map, jalan bareng langkah 4. Mulai dari desain ulang kota awal di Blender (`DESAIN-KOTA-AWAL.md`). **Desa Shiqiao jangan disentuh**, temennya mau ngerjain sendiri. Batas 31 Januari buat langkah 5 belum digeser.

## Kesalahan yang udah kejadian dan aturannya

| Yang kejadian | Akibatnya | Aturan sekarang |
|---|---|---|
| Skill V, postur, pedang v10, cutscene, dan Ink Brush kebuka barengan | Semuanya setengah jadi, kode kepisah di 4 branch | Maksimal **satu** kerjaan aktif. Mau mulai yang baru: selesaiin atau bekuin dulu yang sekarang |
| Script diedit di Studio tapi nggak dibalikin ke repo | `WeaponLife` di Studio nggak cocok sama versi git mana pun | Sesi yang ngubah script belum selesai sebelum isi Studio dan repo sama dan udah di-commit |
| Efek, kamera, dan SFX skill V dikerjain duluan, gerakannya belakangan | Gerakan dibilang kaku, animasi dibongkar sampai v3b dan efek dipasang ulang | Urutan tetap: **gerakan, lalu rasa kena, lalu efek, lalu suara** |
| Desain dari tafsiran, bukan referensi | Desa versi Part ditolak, Sky Sword v9 melenceng dari L4, skill es sempat jadi teratai | Tunjukin gambar referensi + satu kalimat "yang mau ditiru apa" dan tunggu OK sebelum bikin |
| Aset di-approve dari gambar Blender | Sky Sword v9 di-approve 1 Nov, 21 Des dibilang masih jelek | Approve terakhir selalu di dalam game, dari kamera main |
| Dicatat "kepasang" tanpa dicek di Play | Mesh es skill V nggak pernah kelihatan di game karena folder asetnya kosong | "Kepasang" cuma boleh ditulis kalau udah dilihat di Play. Kalau belum, tulis "belum dites" |
| Revisi nggak ada batasnya | Sky Sword sampai v10 | Maksimal 3 revisi (doc 11). Habis itu pilih: terima, ganti referensi, atau commission |
| Gaya art ganti dari semi-realis ke stylized hybrid di tengah jalan | Senjata v4-v9 harus disesuaiin lagi | Gaya dikunci di stylized hybrid sampai langkah 5 lolos |
| Commit cuma ada di laptop | 12 commit skill V belum ada di GitHub per 22 Des | Push branch di akhir tiap sesi |
| Kamera skill ketutup badan monster, pohon, daun, atau rumput | Will nggak bisa lihat skill-nya pas tes di hutan | Semua kamera skill wajib lolos "Aturan kamera skill" di bawah |
| Kamera skill cuma nyorot pemain, musuh yang ditebas nggak kelihatan | Momen tebasannya nggak kerasa, padahal itu yang bikin puas | Sama, lihat di bawah |
| Kamera maju, mundur, maju lagi tanpa alasan | Skill V kerasa patah pas domain udah mekar | Satu gerakan kamera per momen. Tiap zoom harus punya alasan |
| Aset luar dipakai tanpa dicek | SFX "wind" ternyata lagu 4:51, plugin "avatar loader" dicurigai bawa backdoor | Cek creator + durasi, baca script-nya dulu, tolak `require(id)` |

## Referensi donghua (dari will, 24 Des 2026)

Animasi, skill, efek, dan kamera berangkat dari klip donghua, terus diubah. Bukan ngarang dari nol.

1. Mulai dari klip 3-10 detik + satu kalimat dari will "yang mau ditiru apa". Belum ada klip, jangan mulai bikin gerakan baru.
2. Pecah klipnya per frame dulu: ancang-ancang, kena, pose ditahan, posisi kamera. Hasil Blender dibandingin sebelahan sama klip.
3. Yang diambil: timing, pose, arah kamera, bentuk umum efek, reaksi musuh, palet warna.
4. Yang nggak diambil: karakter, kostum, nama, jurus atau senjata ikonik, adegan terkenal shot demi shot, dan potongan video/tekstur/model/suara aslinya. Minimal 3 ciri utama diganti (doc 10).
5. Basic attack harus tetap responsif pas dipencet. Koreografi panjang cuma buat skill dan ultimate.

## Aturan kamera skill (dari will, 22 Des 2026, berlaku buat SEMUA skill)

1. **Pandangan harus bersih.** Monster, pohon, daun, semak, tiang, dan rumput nggak boleh nutupin adegan. `SkillCameraGuard` (`src/client/skillCameraGuard.client.ts`) ngurus ini otomatis buat kamera `Scriptable` yang nyorot pemain: yang ngalangin dibikin transparan di layar pemain itu aja, lensa diangkat ke atas rumput, dan nyala terus sampai pandangan bersih habis skill.
2. **Momen kena harus kelihatan.** Bilah dan musuh yang ditebas ada di satu frame: sebelum kena, pas bilah lewat, dan sesudahnya. Jangan cuma nyorot muka atau punggung pemain.
3. **Pengaturan per skill** lewat atribut di `LocalPlayer`: `SkillCam`, `SkillCamRadius` (seberapa lebar area sekitar pemain yang harus bersih), `SkillCamDepth` (sampai seberapa jauh di belakang pemain). Musuh yang lagi ditebas dikasih `SkillCamKeep = true` biar nggak ikut transparan. Semuanya dibersihin pas skill selesai.
   Buat close-up pedang: `SkillCamSolo = true` (semua monster dan orang hilang sebentar).
   **Jaraknya cukup jauh.** Patokan will: gerakan kamera `SkillV_Pedang_Aura_v3.mp4`, tapi di momen tebasan mundur sampai pemain, bilah, dan semua musuh masuk frame utuh. Kira-kira 17-22 stud, dari atas sedikit (y 7-10) biar rumput nggak nutupin kaki.
   **Panggungnya bersih.** Musuh jangan numpuk di badan pemain pas disorot. Di skill V musuh biasa digeser ke depan dulu, dan rumput di bawah skill membeku (material terrain diganti di layar pemain aja, terus dibalikin).
4. **Dites di hutan sambil dikerubungin monster** sebelum dibilang jadi, bukan cuma di lapangan kosong.
5. Hampir semua tanaman di map `CanQuery = false`, jadi raycast biasa nggak ngelihat mereka. Jangan ngandelin raycast buat ngecek kamera ketutupan.

## Beda Studio dan repo (dicek 24 Des 2026: beres)

Dicek dengan bandingin sidik jari semua 241 script di Studio (Edit), termasuk yang di dalam Tool, model, dan Workspace. **Nol yang beda, dan nggak ada script terpakai yang cuma ada di Studio.** Semuanya ada di `main` (PR #8), kecuali cutscene (di bawah).

- 5 script yang dulu beda (`WeaponLife`, `SteedServer`, `SteedClient`, `BeastHairPhysics`, `HeavenCloudsPrime`): yang dipakai versi Studio, karena versi repo cuma salinan lama. `WeaponLife` Studio = postur v3 dari branch `project-thread-da4l6v` + perbaikan bug loncat 22 Des, jadi branch itu nggak perlu di-merge.
- Script yang dulu cuma ada di Studio (Ink Brush lama, tunggangan, map, tribulasi, alat dev) masuk ke `luau/` dan dipetain. Yang di dalam Tool/model ada di `luau/dalam_model/`.
- Salinan backup lama di `ServerStorage` (`QiClient_lama`, `ZonaLookV3_sebelum_*`, `SteedServer_sebelum_skala`, combo lama, Ink Brush V1) sengaja nggak ditarik.

**Rojo mana yang boleh connect:**

| Project | Boleh? |
|---|---|
| `ice.project.json` | Boleh. Cuma script pedang es |
| `luau.project.json` | Isinya udah sama dengan Studio, tapi belum pernah dicoba connect |
| `default.project.json` | **JANGAN.** Cutscene di Studio = branch `cutscene-finishing` (PR #4, dibekuin), sedangkan `main` masih versi lama. 10 file cutscene bakal ketimpa. Boleh lagi sesudah PR #4 di-merge |

Kalau Rojo lagi nyala, edit script di file, jangan di Studio juga (24 Des kejadian: perubahan masuk dobel).

**Branch**

| Branch | Kondisi | Rencana |
|---|---|---|
| `claude/beresin-studio-repo` | Isinya `ice-lotus-anim-v3` + Ink Brush (`project-thread-9sbx8p`) + semua script Studio | Udah di-merge ke `main` 24 Des (PR #8). Kerjaan baru: branch baru dari `main` |
| `claude/project-thread-da4l6v` (postur) | Udah kewakilan `WeaponLife` versi Studio | Nggak usah di-merge |
| `cutscene-finishing` (PR #4) | Dibekuin, sama persis dengan Studio (18 file dicek) | Biarin kebuka, jangan di-merge |

## Cara mulai dan nutup sesi

Mulai:
1. Baca file ini dan `STATUS-KERJAAN.md`.
2. Sebut langkah yang lagi aktif. Kalau permintaannya di luar langkah itu, bilang ke will dan tawarin buat dicatat dulu.

Nutup:
1. Script di Studio dan repo sama, Studio disave.
2. Commit dan push.
3. Update `STATUS-KERJAAN.md`: apa yang udah dites di Play, apa yang belum, langkah berikutnya apa.
