# Kesimpulan dan fokus (22 Des 2026)

Dibaca di awal tiap sesi, sebelum mulai kerja. Isinya: satu hal yang lagi dikejar, yang dibekuin, dan kesalahan lama yang nggak boleh keulang.

## Satu fokus

**1 menit gameplay pedang es yang beneran seru: satu pedang, satu jenis musuh, satu area kecil.**

Kita nggak ngulang dari nol. Combo, sistem skill, cutscene, dan desa udah ada dan kepakai. Yang bikin berantakan itu terlalu banyak kerjaan kebuka barengan.

Dikerjain urut. Langkah berikutnya baru mulai kalau yang sekarang udah memenuhi "Selesai kalau".

| # | Langkah | Selesai kalau |
|---|---|---|
| 1 | **Beresin repo dan Studio** (sekarang di sini) | Tabel "Beda Studio dan repo" di bawah kosong, semua branch yang kepakai udah masuk `main` |
| 2 | Kunci gerakan: postur, basic attack, lalu gerakan skill V | will bilang OK habis main sendiri di Studio, bukan dari gambar |
| 3 | Pedang es v10 | Kepasang di tangan, dilihat dari kamera main, will OK |
| 4 | Satu musuh yang reaksinya enak pas dipukul | Tiap pukulan combo kelihatan dan kerasa kena, tanpa lihat angka damage |
| 5 | Rapiin area tarung, tes ke 3-5 orang | Mereka main tanpa dijelasin, dan mau main lagi tanpa disuruh |

Kalau hasil langkah 5 belum seru, balik ke langkah 2 atau 4. Jangan nambah konten.

## Dibekuin sampai langkah 5 lolos

Cerita, cutscene (PR #4), ult Ink Brush, aura pedang, pedang lain, skill baru, breakthrough/tribulasi, UI baru.

- **Pengecualian dari will, 23 Des:** desain pedang lain dibuka lagi, satu per satu. Lotus Jade Jian dulu, usulan berikutnya Dragon Jade Blade lalu Spirit Sword. Iron Dao dibiarin.
- Ide baru masuk ke "Ide yang disimpan" di `STATUS-KERJAAN.md`, nggak langsung dikerjain.
- Map dipegang map designer dan dia mutusin sendiri. Pembekuan ini cuma buat sesi will.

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

## Aturan kamera skill (dari will, 22 Des 2026, berlaku buat SEMUA skill)

1. **Pandangan harus bersih.** Monster, pohon, daun, semak, tiang, dan rumput nggak boleh nutupin adegan. `SkillCameraGuard` (`src/client/skillCameraGuard.client.ts`) ngurus ini otomatis buat kamera `Scriptable` yang nyorot pemain: yang ngalangin dibikin transparan di layar pemain itu aja, lensa diangkat ke atas rumput, dan nyala terus sampai pandangan bersih habis skill.
2. **Momen kena harus kelihatan.** Bilah dan musuh yang ditebas ada di satu frame: sebelum kena, pas bilah lewat, dan sesudahnya. Jangan cuma nyorot muka atau punggung pemain.
3. **Pengaturan per skill** lewat atribut di `LocalPlayer`: `SkillCam`, `SkillCamRadius` (seberapa lebar area sekitar pemain yang harus bersih), `SkillCamDepth` (sampai seberapa jauh di belakang pemain). Musuh yang lagi ditebas dikasih `SkillCamKeep = true` biar nggak ikut transparan. Semuanya dibersihin pas skill selesai.
   Buat close-up pedang: `SkillCamSolo = true` (semua monster dan orang hilang sebentar).
   **Jaraknya cukup jauh.** Patokan will: gerakan kamera `SkillV_Pedang_Aura_v3.mp4`, tapi di momen tebasan mundur sampai pemain, bilah, dan semua musuh masuk frame utuh. Kira-kira 17-22 stud, dari atas sedikit (y 7-10) biar rumput nggak nutupin kaki.
   **Panggungnya bersih.** Musuh jangan numpuk di badan pemain pas disorot. Di skill V musuh biasa digeser ke depan dulu, dan rumput di bawah skill membeku (material terrain diganti di layar pemain aja, terus dibalikin).
4. **Dites di hutan sambil dikerubungin monster** sebelum dibilang jadi, bukan cuma di lapangan kosong.
5. Hampir semua tanaman di map `CanQuery = false`, jadi raycast biasa nggak ngelihat mereka. Jangan ngandelin raycast buat ngecek kamera ketutupan.

## Beda Studio dan repo (dicek 22 Des 2026)

Dicek dengan bandingin isi script Studio (Edit) dan repo di ReplicatedStorage, ServerScriptService, StarterPlayerScripts, dan StarterGui. Script di dalam Tool, model, dan Workspace belum dicek.

**JANGAN connect Rojo pakai `default.project.json` sebelum bagian A beres.** Versi Studio bakal ketimpa.

**A. Ada di dua tempat tapi isinya beda (5 script)**

| Script | Studio (byte) | Repo (byte) |
|---|---|---|
| `WeaponLife` | 19860 | 18283 (branch postur: 20332) |
| `SteedServer` | 14359 | 11706 |
| `SteedClient` | 7150 | 19218 |
| `BeastHairPhysics` | 6682 | 6450 |
| `HeavenCloudsPrime` | 673 | 294 |

`QiClient` di Studio sama dengan file di laptop, tapi perubahannya (panel status diperkecil) belum di-commit.

**B. Cuma ada di Studio, nggak ada di git (50 script)**

- Ink Brush lama: 22 modul di `InkM1Assets`, plus `InkQiCombat`, `InkSkillServer`, `InkM1Server`, `InkSkillReplicator`, `InkM1Replicator`.
- Tunggangan: `SteedConfig`, `SteedFX`, `SteedArmor`, `SteedArmorServer`, `SteedAnimator`, `SteedSpeed`.
- Map dan dunia: `FireCavePortals`, `NinthPillarPortals`, `TownNPCs`, `LanyunNPCDress`, `DuanyunVillagers`, `DuanyunMotion`, `LanyunMist`, `SuarLanyun`, `LavaFlow`, `PillarSky`, `HeavenAmbience`, `ZonaLookV3`, `StepAssist`.
- Tribulasi: `FeishengTribulation`, `FeishengClient`.
- Alat dev: `DevFastTravel`, `DevFastTravelGui.Click`.

**C. Branch**

| Branch | Kondisi | Rencana |
|---|---|---|
| `claude/ice-lotus-anim-v3` | Script skill V sama persis dengan Studio, 12 commit belum di-push | Push, PR ke `main`. Isinya udah termasuk `project-thread-itxsti` |
| `claude/project-thread-9sbx8p` (Ink Brush) | Sama persis dengan Studio, nggak konflik | Merge biar aman, lalu bekuin |
| `claude/project-thread-da4l6v` (postur) | Beda dari Studio | Backup versi Studio, bandingin, pilih satu |
| `cutscene-finishing` (PR #4) | Dibekuin | Biarin kebuka, jangan di-merge |

## Cara mulai dan nutup sesi

Mulai:
1. Baca file ini dan `STATUS-KERJAAN.md`.
2. Sebut langkah yang lagi aktif. Kalau permintaannya di luar langkah itu, bilang ke will dan tawarin buat dicatat dulu.

Nutup:
1. Script di Studio dan repo sama, Studio disave.
2. Commit dan push.
3. Update `STATUS-KERJAAN.md`: apa yang udah dites di Play, apa yang belum, langkah berikutnya apa.
