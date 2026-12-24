# Suara pedang es (serah terima, 23 Des 2026)

Keputusan will 23 Des: desain pedang es, aura, dan kamera skill V dianggap aman buat sekarang, lanjut ke suara. Ini ngubah "Suara: ditunda" di `CLAUDE.md` dan `docs/project/00` (dua dokumen itu + Notion belum diubah). Belum ada suara yang diganti atau di-upload.

## Alur baru (keputusan will, 23 Des 2026)
Suara dipasin dulu ke video animasi di Blender, will dengerin di situ, baru yang kepilih masuk Roblox. Sumber: sfxmint + ElevenLabs. Dua-duanya web, nggak ada app yang perlu di-install.

- Suara ProSoundEffects/APM nggak bisa ikut tes di Blender (cuma bisa diputar di Roblox). Pilihan A/B/C di panel jadi cadangan, belum dihapus.
- Suara dari sfxmint/ElevenLabs harus di-upload ke Roblox di akhir. Tetap minta OK will per upload.
- **sfxmint** (https://sfxmint.com/license, dicek 23 Des): library CC0, boleh komersial tanpa kredit. Dengerin bebas, download lewat browser 3 suara/hari; lewat API/MCP butuh key (akun gratis: 3/hari, 10/bulan). Paket $9.99 = 300 download. Suara buatan AI Studio mereka BUKAN CC0 (boleh di game, nggak boleh disebar lepas).
- **ElevenLabs**: lihat "Sumber suara" nomor 3. Lisensi komersial mulai Starter ($1 bulan pertama, lalu $6). Buat suara es yang nggak ada di sfxmint.
- Kandidat sfxmint (dari judul dan data, belum didengerin). Halaman: `https://sfxmint.com/sounds/<slug>`.
  - Ayunan: impact-sword-17, 18, 20, 22, owner-2026-09-22-short-sword-swing, knife-slice-08
  - Kena: flesh-hit-04, flesh-hit-06, impact-sword-25
  - Es: ice-crack-02, crystal-shatter-04, magic-projectile-03

## Pemasangan di game (24 Des 2026, will OK upload 6 file)
- Panel pemilih lama `SwordSfxPicker` udah dihapus dari Studio dan repo (OK will, 24 Des). Versi lamanya ada di riwayat git, commit ce5e956.
- **Kepasang dan jalan.** ID: swing_down 122119626412623, swing_up 96325126377215, swing_spin 119565346933951, swing_thrust 91377885478405, recover 103449624907407, flesh 93000659052379.
- Dites di Play: nebas angin cuma ayunan, nebas serigala ada satu bacokan per tebasan, jalur pemain lain (`SwordComboRemote`) jalan. `recover` baru kelihatan di jalur pemain lain, belum di jalur pemain sendiri (kodenya sama).
- Upload dari Claude butuh file/foldernya didaftarin di Studio: Assistant Settings > MCP Permissions > Local file access > Save.
- `SwordSfx` didaftarin di `ice.project.json`, karena `SwordComboClient` sekarang butuh modul itu. Kalau Rojo lagi nyala, jangan edit script yang sama lewat Studio: perubahannya masuk dobel.
- Yang di-upload: `swing_down`, `swing_up`, `swing_spin`, `swing_thrust`, `recover`, `flesh_1` (dipanggil `flesh` di kode). ID ada di tabel `S` di `SwordSfx.lua`.
- Suara ngikutin jam klip lewat `onStep`, bukan `trail` atau timer. File ayunan mulai sebelum kena (langkah, kain, bilah ngebut), jadi mulainya hampir di awal klip. Kalau dimulai dari `trail`, awalannya kepotong.
- `flesh` mulai 78 ms sebelum kena (desis bilah dulu), cuma kalau `IceComboFX.Target` nemu monster, satu kali per tebasan. `recover` cuma sesudah tusukan dan pemain diam.
- Volume ngikutin `video.py` v11.
- **Sebelum game dibuka ke publik: tampilin kredit "Additional Sound FX by Will Leamon".** Belum ada layar kredit di game.

## v11: es dibuang dari basic attack (24 Des 2026, keputusan will)
- will: suara es "ga terlalu berguna, gak perlu sedetail itu kan basic attack doang, intinya suara pas dia ke musuh itu aja baru harus jelas". **Basic attack = ayunan + satu bacokan yang jelas. Titik.**
- Bacokan dinaikin 2,5 dB dibanding ayunan. Video: `ComboEs_v11.mp4`.
- **Yang di-upload cuma 6 file:** 5 ayunan (`swing_down`, `swing_up`, `swing_spin`, `swing_thrust`, `recover`) + `flesh_1`. Variasi bacokan pakai `PlaybackSpeed` di Roblox: 1 / 1,06 / 0,95 / 0,84 (tusukan).
- Es disimpan buat skill: 14 rekaman es asli (CC0) udah siap dipilih di `SFX/ComboEs/pilih_es/DENGERIN.html`, sumbernya di `SUMBER.txt` di folder yang sama.

## v10: bacokan pilihan will (24 Des 2026)
- will milih nomor 8, "Fleshy fight: sword 1": "mirip kayak nebas orang asli". Dipasang apa adanya, cuma dipotong dan disamain volumenya. **Jangan dikasih lapisan tambahan.**
- `flesh_1..3` = rekaman yang sama, nada digeser 0 / +6% / -5% biar nggak monoton. `flesh_heavy` (tusukan) = -16%, sedikit lebih keras.
- 78 ms pertama rekamannya desis bilah, dagingnya kena sesudah itu, jadi `at` = 0,078.
- **WAJIB kredit di game:** "Additional Sound FX by Will Leamon" (OGA-BY 3.0). Detail di `SUMBER.md`.
- Total tetap 13 file. Video: `ComboEs_v10.mp4`. Yang lama: `suara_v9/`.

## Milih suara bacokan (24 Des 2026, will pilih nomor 8)
- will soal v9: daging masih kayak mukul kayu. Mulai sekarang nggak diracik buta: will milih dari 10 rekaman mentah di `SFX/ComboEs/pilih_daging/DENGERIN.html`.
- 1-7 dari Mixkit (Sound Effects Free License: boleh di video game komersial, tanpa kredit; file mentahnya nggak boleh disebar, jadi jangan masuk repo dan audio Roblox-nya jangan dibikin publik). 8-10 "Fleshy fight sounds" oleh Will Leamon, OpenGameArt, OGA-BY 3.0 (wajib kredit).
- Yang di v9 selain daging tetap: ayunan v3, es tipis, 13 file.

## v9: versi sederhana + serigala samsak (24 Des 2026, daging DITOLAK will: masih kayu)
- will: hantaman v7 kedengeran kayak **mukul kayu**, v8 kayak **plastik**. Penyebab yang keukur: hantaman lama isinya rekaman kayu + ketokan bass 210 ke 90 Hz; lapisan daging v8 isinya squish yang berdenging 20 dB di 1-2,5 kHz.
- **Keputusan will: versi sederhana.** Ayunan v3 jadi suara utama. Kena monster = satu bacokan daging pendek. Es tipis di pukulan 1-3, penuh di tusukan. Sisik dan bahan lain ditunda sampai musuhnya ada (kodenya ada di git, commit v8).
- Total 13 file: 5 ayunan (v3), 4 es (v7), 4 daging (`flesh_1..3`, `flesh_heavy`). `hit_*` dan `scale_*` nggak dipakai lagi.
- Daging baru: kain basah dihantam ke punggung orang asli, rekaman flesh-hit pilihan will, mata pedang lewat, semua denging 150 Hz-6 kHz diratain, bass pendek tanpa ketokan, mati dalam sekitar 0,1 detik.
- **Aturan suara kena daging: nggak boleh punya nada.** Jangan pakai rekaman wood/squish/bite yang berdenging. Cek pakai puncak nada dibanding sekitarnya.
- Di game: satu tebasan kena banyak musuh = cukup satu suara kena.
- Video `ComboEs_v9.mp4`: nebas angin, lalu combo ke serigala roh. Serigalanya (`wolf.py`) cuma samsak buat tes suara, bukan aset game.

## v8: bacokan daging buat monster (24 Des 2026, DITOLAK will: kayak plastik)
- Permintaan will: kena monster harus "beneran kayak suara ngebacok daging, ngelukain kulit monster".
- Baru: `flesh_1..3`, `flesh_heavy`, diputar bareng `hit_*` + `ice_*`. Urutannya: mata pedang masuk, urat/tulang retak, kulit kesobek, daging kebuka, darah nyiprat. Rekaman basah dan tulang retak CC0, dekat nada aslinya.
- Es diturunin 4 dB kalau yang kena daging, biar bacokannya nggak ketutup.
- 17 file v7 yang di-OK will nggak berubah. Total sekarang 21 file: 5 ayunan, 4 hantaman, 4 es, 4 daging, 4 sisik.
- Video: `ComboEs_v8.mp4`. Yang lama: `suara_v7/`, `ComboEs_v7.blend`.

## v7: balik ke v3, tusukan baru, es jadi lapisan sendiri (24 Des 2026, di-OK will: "bagus untuk sekarang")
- will soal v6: "jadi jelek". Yang dia suka **suara pedang v3, karena ayunannya kerasa real banget**. Yang kurang di v3 cuma dua: hantaman tusukan jelek, suara es kurang.
- **Patokan mulai sekarang: rasa real.** Bahan dari rekaman yang nadanya nggak ditarik jauh. Jangan ada denting bernada, jangan ada bass buatan yang panjang.
- Dari v3, identik bit per bit: 5 ayunan + `hit_1`, `hit_2`, `hit_3`. JANGAN diubah.
- Kesalahan gua di v4-v6: file ayunannya sama, tapi di video volumenya diturunin dan combo nebas angin dibuang, jadi ayunannya selalu ketutup hantaman. Di v7 combo angin balik dan volume ayunan dinaikin lagi. Di game: ayunan jangan lebih pelan dari perbandingan di `video.py`.
- `hit_heavy` baru: resep pukulan 1-3 yang diberatin (tikaman, badan, satu bass 52 Hz yang jatuh dan cepat hilang). Tanpa gong, guntur, atau nada panjang.
- `ice_1..3`, `ice_heavy` baru: es pecah asli (retak, remuk, serpihan jatuh satu-satu), mulai sekitar 20 ms sesudah kontak biar hantaman v3 nggak berubah.
- Bahan: `hit_*` udah berisi daging. Zirah sisik = `hit_*` + `ice_*` + `scale_*` di atasnya. Total tetap 17 file (5 ayunan, 4 hantaman, 4 es, 4 sisik).
- Video: `ComboEs_v7.mp4` (angin, daging, sisik), dirakit `video.py` dari frame yang udah ada. Yang lama: `suara_v6/`, `ComboEs_v6.blend`.
- Berikutnya: minta OK upload (21 file sesudah v8), lalu pasang di game.
- Buat pemasangan di game (dari sesi animasi, 24 Des): gerakan baru udah aktif di `SwordCombo.STYLES.Moon`. Kena tiap klip dihitung dari awal klip: 0.30 / 0.2533 / 0.3967 / 0.3933 detik, pukulan berikut paling cepat (`clip.chain`) 0.4667 / 0.4167 / 0.5833 / 0.64. `at` putaran dan tusukan 0.40, lebih 3-7 ms, jadi mulai dari `TimePosition` selisihnya.

## v6: nggak nusuk telinga, es lebih padat, combo jadi nada (23 Des 2026, DITOLAK will: "jadi jelek")
- Permintaan will soal v5: jangan bikin sakit telinga, bikin nagih, suara es dibenerin lagi. Video: `ComboEs_v6.mp4`. Yang lama: `suara_v5/`, `ComboEs_v5.blend`.
- Penyebab sakitnya (diukur, dibanding hantaman di dua video TikTok patokan): frekuensi 2-10 kHz lebih menonjol 5-10 dB, ada denging tunggal dari kaca, dan bagian tengah (250 Hz-2 kHz) kosong.
- **Nggak nusuk**: `unwhistle()` neken denging tunggal, `tame()` ngasih batas atas buat 2 kHz ke atas. Hantaman ke daging sekarang di tengah rentang patokan, ke sisik di batas atasnya (sengaja, biar tetap kedengeran logam).
- **Es**: retakan pendek, lalu bongkahan remuk di 300-1500 Hz, lalu serpihan. Dulu isinya hampir cuma retakan kaca.
- **Nagih**: denting es naik ikut combo dalam satu tangga nada (A, C, E), tusukan nutup pakai akor penuh di atas bass A rendah (55 Hz). Dentingnya dari rekaman kaca, batang logam, dan lonceng yang dipelanin. Bass pukulan 1-3 ikut cara tusukan v5: satu nada bersih.
- Yang berubah: 4 `ice_*`, 4 `flesh_*` (atasnya sedikit lebih redup), 4 `scale_*`. Lima ayunan identik bit per bit sama v5.
- Beda daging dan sisik sekarang paling besar 6-9 dB di tengah/atas (v4 sekitar 10 dB), ditambah sisik lebih tipis di bawah. Kalau di telinga kurang beda, ubah `DULL` dan `HARD`.
- Baru diukur, belum dinilai telinga. Setelan cepat di `design.py`: `CHIME` (keras denting), `TAIL` (keras serpihan), `EAR` (batas tajam), `HEFT` (bass).

## v5: bass tusukan dibenerin (23 Des 2026)
- will soal v4: bass tusukan "kurang, kayak pecah, jelek". Penyebab yang keukur: tiga bass + gong + guntur numpuk di sekitar 35 Hz. Nadanya terlalu rendah buat kedengeran, yang nyampe ke kuping cuma seraknya (80-400 Hz di ekor). Pembatas volume (limiter) bukan penyebabnya.
- Sekarang: retakan, lalu ketokan pendek (90 Hz), lalu SATU nada bersih 55 Hz (`clean()` di `design.py`). Semua rekaman dipotong di bawah 120 Hz. Serak di ekor turun 10-19 dB, badan bass di ekor naik 3 dB.
- Yang berubah cuma `ice_heavy`, `flesh_heavy`, `scale_heavy`. Video: `ComboEs_v5.mp4`. Yang lama: `suara_v4/`, `ComboEs_v4.blend`.
- Aturan buat suara berikutnya: satu sumber bass per hantaman, nada dasar 50-60 Hz, jangan di bawah 45 Hz, dan bass jangan lewat distorsi.

## Suara racikan v4, hantaman dua lapis (23 Des 2026)
- will soal v3: **suara pedangnya (ayunan) udah mantep, will suka. JANGAN diubah lagi.** Lima file ayunan di v4 identik bit per bit sama v3.
- Permintaan will: beda objek beda suara kena, mulai dari daging dan sisik. Tiap kena = 2 file diputar bareng:
  - **Lapisan pedang** `ice_1..3`, `ice_heavy`: retakan es, bass, pecahan jatuh. Selalu bunyi.
  - **Lapisan bahan** `flesh_1..3`, `flesh_heavy` (bacokan tumpul, basah, bulu, tanpa denging) atau `scale_1..3`, `scale_heavy` (benturan logam, bilah mental 55 ms sesudahnya, zirah gemerincing, denging panjang).
- Video v4: `ROBLOX/SFX/ComboEs/ComboEs_v4.mp4` (boneka kulit berbulu, lalu boneka zirah sisik). Suara: `suara/`. Yang lama: `suara_v3/`, `ComboEs_v3.blend`.
- Hasil ukur: bass 30-120 Hz selisih maksimal 2 dB dari hantaman lama; sisik sekitar 10 dB lebih terang dari daging.
- Total 17 file: 5 ayunan + 4 es + 4 daging + 4 sisik. Bahan baru (batu, kayu) = tambah 4 file, yang lain nggak disentuh.
- Di game nanti: tiap template monster dikasih atribut bahan (misal `HitMaterial = "Flesh"` / `"Scale"`), pukulan ke-n muter `ice_n` + `<bahan>_n`. Dua lapis dijumlah bisa lewat batas, jadi volumenya diturunin bareng (di video sekitar -6 dB).

## Suara racikan v3, dipasin ke gerakan basic attack v2 (23 Des 2026)
- will OK gerakan v2, jadi suaranya dipasang ke situ: **`ROBLOX/SFX/ComboEs/ComboEs_v3.mp4`**, adegannya `ComboEs.blend`.
- Ayunan diracik ulang per pukulan, ngikutin kecepatan ujung bilah dan telapak kaki yang diukur dari `IceCombo/keys.py`: `swing_down` (nada turun + hentakan), `swing_up` (nada naik), `swing_spin` (tolakan, kain muter, sabetan, dua kaki mendarat), `swing_thrust` (bilah diangkat, diam sebentar, melesat, hentakan), `recover` (putar pergelangan + 2 langkah).
- Hantaman `hit_1`, `hit_2`, `hit_3`, `hit_heavy` nggak diubah dari v2 (bass yang udah ditebelin). will belum bilang bass-nya udah pas.
- Total tetap 9 file. `bank.json` punya `at` = posisi momen kena di dalam file. Di game: putar di (waktu kena - `at`). `at` nggak pernah lebih panjang dari jeda yang dikasih combo sebelum pukulan itu.
- Suara dan adegan lama: `suara_v2/`, `ComboEs_v2.blend`.
- Kalau `IceCombo/keys.py` berubah: cek angka di komentar bagian "swings" di `design.py`, lalu jalanin ulang `scene.py`.

## Racikan v2 dan v1 (gerakan lama)
- **v2 = `ComboEs_v2.mp4`**: will bilang bass v1 kurang nendang. Hantaman dikasih jalur bass sendiri (`weight()` di `design.py`): 30-120 Hz naik 4-11 dB, ekornya 8-14 dB lebih kuat, detail es (2 kHz ke atas) dijaga setara v1 atau lebih. Ayunan nggak berubah, cuma dipelanin 1,5 dB di combo yang kena musuh. Suara lama disimpan di `suara_v1/`.
- v1: `ROBLOX/SFX/ComboEs/ComboEs_v1.mp4` (combo kena angin, lalu combo kena boneka). Adegannya `ComboEs.blend`: pencet Spasi, suara jalan bareng gerakan, tiap suara satu strip di Video Sequencer.
- 9 suara: ayunan 1-3, putaran, tusukan, kena 1-3, kena berat. Tiap suara 12-25 lapis, dari 3 file sfxmint pilihan will + 47 rekaman CC0. Cara bikin dan lisensi: `tools/asset-scripts/SwordSfx/SUMBER.md`.
- Selera will: patokan MINIMAL = video TikTok "sfx-designer" (dibikin Claude juga, ratusan lapis rekaman asli), target setara donghua, bass berat ala Elden Ring, detail jangan hilang. Rasanya yang ditiru, bukan asetnya.
- Hasil ukur video TikTok: bass <120 Hz sekitar 40-60% di hantaman, ekor panjang, retakan dulu baru bass. Hantaman v1 40-59%, v2 68-75%.
- Belum di-upload. Upload = 9 file audio, minta OK will dulu.

## Kondisi sekarang (dicek di Studio, Edit)
- Skill V udah punya 17 suara, semua dari ProSoundEffects/APM: tabel `SFX` di `luau/StarterPlayerScripts/IceLotusClient.client.lua`, dipanggil lewat `sfx(nama, root)`. Waktunya belum didengerin ulang sejak skill dipanjangin jadi sekitar 7,5 detik.
- Basic attack, kena musuh, langkah kaki, dan aura: nggak ketemu script yang muterin suara. Ini lubang terbesar, karena paling sering kedengeran.
- Auman naga di `CombatCore.lua` (`ROAR_ID`) ditulis "the Skyrim mp3". Itu suara dari game lain, melanggar aturan "tanpa aset rip". Perlu diganti sebelum rilis. Di luar kerjaan pedang es, tunggu keputusan will.

## Pilihan basic attack + kena musuh (23 Des, TUNGGU will pilih)
Cara dengerin: Play di Studio, panel ada di kanan layar. Klik A/B/C = bunyi sendiri sesuai waktu combo asli, dan pilihan biru langsung kepakai pas nebas pakai Sky Sword.

| | A | B | C |
|---|---|---|---|
| Ayunan | Angin tipis | Bilah baja | Tebal berdesing (tajam + badan rendah) |
| Kena musuh | Hantaman + sayatan | Es pecah | Bacokan berat |

- Tiap pilihan punya versi pukulan biasa, tusukan akhir combo, dan (khusus ayunan) putaran. File dan pitch diacak biar nggak kedengeran diulang.
- 39 file, semuanya akun ProSoundEffects (7462895450). Nggak ada yang di-upload.
- Script: `ReplicatedStorage.SwordSfx` (isi pilihan) + `StarterPlayerScripts.SwordSfxPicker` (panel sementara, cuma di Studio dan cuma buat akun pemilik place). Script combat BELUM diubah, panelnya cuma nempel ke `SwordFX.Spawn` pas Play. Jadi di game asli basic attack masih bisu.
- Dites di Play 23 Des ke musuh boneka: suara kena paling keras 10-40 ms sesudah kontak, puncak ayunan di sekitar momen kena, tombol jalan. Belum dites: monster asli, dua pemain, HP.
- Habis will pilih: hapus pilihan yang kalah + panelnya, panggil `SwordSfx.Swing` / `SwordSfx.Hit` dari `SwordComboClient` dan `SwordComboRemote`.
- Cara ngukur suara tanpa denger: `AudioPlayer` -> `Wire` -> `AudioAnalyzer` jalan di mode Edit tanpa bunyi. Nyari yang resmi: `AssetService:SearchAudioAsync`, saring `Artist` = "Pro Sound Effects".

## Pendapat will sebelumnya
- SFX foley library v1: "jelek, murahan". Maunya suara tebasan pedang asli.
- Upload audio belum diizinin. Tiap upload minta OK dulu.

## Sumber suara
1. **Creator Store, creator ProSoundEffects / APMOfficial**: gratis, disediain Roblox, nggak perlu upload. Mulai dari sini.
2. Jangan ambil dari user biasa walau berstatus "verified". Hasil pencarian "sword whoosh" / "sword hit" isinya banyak rip (Warframe, Elden Ring, Limbus Company, Hollywood Edge). Filter `verifiedCreatorsOnly` nggak cukup, cek nama creator-nya.
3. **ElevenLabs**: dipakai kalau suara es yang khas nggak ketemu di sfxmint.
   - Gratis: 10.000 kredit/bulan, tapi lisensi komersial baru disebut mulai paket Starter. Anggap nggak boleh buat game yang dimonetisasi.
   - Starter: $6/bulan, 30.000 kredit, 200 kredit per suara (atau 40 per detik kalau durasi diatur sendiri).
   - Syaratnya bolehin dipakai di game, tapi ngelarang hasilnya dibagiin sebagai file suara lepas. Jadi campur dulu sama lapisan lain, audionya tetap private, jangan ditaruh di Creator Store. Upload ke Roblox belum disebut jelas di syaratnya (wilayah abu-abu).
   - Sumber: https://elevenlabs.io/creative-terms (Exhibit 4 Section 2), https://elevenlabs.io/pricing
4. Upload ke Roblox: gratis, 100 audio per 30 hari (2.000 kalau akun ID verified), maks 20 MB dan 7 menit.

## Usulan urutan (belum disetujui will)
1. Basic attack: ayunan per pukulan combo, 3-4 variasi, pitch diacak sedikit biar nggak kedengeran diulang.
2. Kena musuh: 2-3 lapis (hantaman berat + sayatan + es retak). Lapisan ini yang bikin nggak "murahan".
3. Skill V: dengerin ulang tiap momen, cocokin ke `EVENTS`.
4. Aura dan langkah kaki: pelan aja, paling akhir.

Suara baru: Roblox nyaranin `AudioPlayer` + `Wire` + `AudioEmitter`. Kode `Sound` yang udah jalan nggak wajib dipindah.
Claude nggak bisa dengerin suara, cuma bisa cek creator, durasi, dan waktu mainnya. Yang nilai enak atau nggaknya tetap will, jadi siapin beberapa pilihan per suara buat dicoba.
