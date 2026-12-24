# Sound effect skill V "Frozen Domain: Thousand Blades" (24 Des 2026)

Status: **DIPARKIR (keputusan will, 24 Des 2026).** Sembilan versi racikan ditolak ("gak ada yang bagus"). Jangan bikin v10 dengan cara yang sama: Claude nggak bisa denger hasilnya. Kalau dibuka lagi, pilihannya: will bikin di ElevenLabs pakai prompt dari Claude, atau sound designer. Cadangan sementara: 4 suara pilihan will (tabel v3 di bawah), polos tanpa pendukung.

Terakhir sebelum diparkir: v9, versi full nomor 2 (kristal raksasa nyembul) dan 3 (pilihan will + es gede), udah diselarasin. Halaman: `ROBLOX/SFX/SkillV/v9_selaras/DENGERIN.html`. Belum ada yang di-upload atau masuk Roblox.

**Aturan selaras (will: "kadang soundnya bentrok", `sfx9.py`):**
- Satu tangga nada: D# mayor, ngikutin suara yang udah dikunci will (881, 1476, 1693). Suara kunci nggak digeser, pendukungnya yang nyesuain.
- Satu sumber bass per hantaman. Pendukung lain dipotong di bawah 170 Hz.
- Pendukung turun 9 dB pas suara utama bunyi.
- Ekor suara lama ditutup sebelum hantaman berikutnya (2,12 / 2,43 / 4,1 / 6,6).
- Derak es jaraknya makin renggang, bukan acak.
- Rekaman yang nadanya pecah dari sananya diganti, bukan digeser. Contoh: usapan versi 3 ganti Mixkit 2639 jadi Mixkit 2798 (Fantasy sword slide). Cek pakai `cek9.py` (gesekan) dan `bersih.py` (nyari rekaman bersih).

Hasil ukur: -14,5 LUFS, puncak 0,81, nggak ada yang pecah. Sisa gesekan: versi 2 satu di usapan, versi 3 nol. Ini ukuran, bukan bukti enak didenger.

Sebelumnya: v7 = 3 pilihan buat satu momen (es mekar), will minta nomor 2 dan 3 dibikin full (v8, belum selaras, `v8_full/`).

**Koreksi will (v6):** video TikTok itu **standar kualitas** (berat, detail, rapi), bukan suara yang ditiru, dan jangan ditaruh di halaman pilihan. Skill es harus kedengeran es: beratnya dari bongkahan es dan danau beku beneran (Freesound CC0: 406220, 719169, 668786, 209818, 677716, 677718, 719973, 737896), bukan dari ledakan.

**Beda paling besar sama TikTok patokan (diukur, `beda.py`):**
- Awal hantaman mereka gelap (pusat 150-950 Hz), punya kita cempreng (860-3300 Hz). Paket es isinya hampir semua desis tinggi.
- Mereka punya nada panjang yang nyambung di bawah semua efek, kita nggak ada.

Resep v6 (ditinggal, badannya ledakan jadi nggak kerasa es): ledakan/guntur gelap jadi badan (Mixkit 1694, 2186, 1703, 2777, 1300, 565), nada dari Imperial China Cinematic (CC BY 4.0, Shane Ivers, wajib kredit) dan Epic Transformation (CC0), es cuma detail. Patokan TikTok cuma buat dengerin di laptop, jangan masuk game.

## Catatan v5
Status: **v5 nunggu will milih.** Halaman racik: `ROBLOX/SFX/SkillV/v5/DENGERIN.html` (klik pilihan per bagian, salin baris "Pilihan lu"). Belum ada yang di-upload atau masuk Roblox.

Udah dikunci will: tebasan no 10 (Mixkit 1476), mekar no 19 (Mixkit 881), pecah **26 + 28** (Mixkit 1693 + Lentikula Ice Spell Impact 1) dengan ekor beling di 26 dikecilin (di atas 1,1 kHz turun 13-22 dB mulai 0,1 detik sesudah ledakan).
Masih dipilih: usapan bilah (will: Ice Blade 8 "agak kurang", ada 12 alternatif) dan pendukung (qi, gerak, sedot, rambat, beku, serpih, bass, masing-masing 2-3 pilihan atau tanpa).
Sumber tambahan, semua CC0 di Freesound: 529019, 641389, 641388, 513739, 524215, 564668, 593484, 320521. Mixkit: 2639, 2586.

Lanjut dari sini (will off 24 Des): minta baris "Pilihan lu" dari halaman v5, rakit versi final, minta izin upload per file, baru pasang ke `IceLotusClient`. Bahan basic attack (rekaman, frame video, bank suara): `ROBLOX/SFX/ComboEs/kerja/`. Bahan mentah + script: `ROBLOX/SFX/SkillV/sumber/` (jangan masuk repo, lisensi Mixkit).

## v3: pilihan will (24 Des 2026)
| Momen | Pilihan will | Sumber |
|---|---|---|
| Bilah diusap (1,3) | no 5, Ice Blade 8 | Free Frost Mage, minta kredit @danielsoundsgood |
| Tebasan (2,12) | no 10, Sword Slash Swoosh 1476 | Mixkit |
| Es mekar (4,1) | no 19, Icicles Spell Whoosh 881 | Mixkit |
| Es pecah (6,6) | no 28, Ice Spell Impact 1 | Lentikula, CC0 |

Empat ini **jangan diganti atau diubah nadanya**. Pendukung (diminta will biar nggak monoton) tiap lapis file sendiri: qi, angin gerak, kesedot, bass, es merambat, berderak, serpihan. Di tiap hantaman, pendukung selain bass minimal 8 dB di bawah pilihan will.

v1 dan v2 ditolak (campuran buta 15 dan 283 lapis). Ukuran yang mirip TikTok bukan bukti enak: mulai dari rekaman polos yang will pilih.

## v2 (24 Des 2026, ditolak)
v1 ditolak will: "jelek semuanya, kenapa ada gong". **Jangan pakai gong atau bunyi bernada lagi.** Sebabnya diukur lawan video TikTok patokan: v1 cuma sekitar 15 lapis dan -17 LUFS (tipis), TikTok 240 lapis dan -10 LUFS. v2: 283 lapis per versi, -12 LUFS, hantaman 54-68% bass (TikTok 41-66%), hantaman mekar dan pecah pas di gambar.

Paket utama (gratis, boleh di game komersial; file mentah nggak masuk repo):
- **Free Frost Mage SFX**, Daniel Sounds Good, https://danielsoundsgood.itch.io/free-frost-mage-sfx. Minta dikreditin di game: "@danielsoundsgood". Versi penuhnya (299 suara) berbayar.
- **Basic Spell Impacts**, Lentikula, CC0, https://lentikula.itch.io/freecc0-basic-spell-impacts-sfx

Ruang buat skill G: V -12 LUFS, jadi G jangan dibikin jauh lebih keras (pecah). Bedanya dari panjang, jumlah hentakan, dan volume V yang diturunin di game.

## v1 (ditolak)
Status: 3 versi nunggu will milih. Belum ada yang di-upload atau masuk Roblox. Dengerin: `ROBLOX/SFX/SkillV/pilih_sfx/DENGERIN.html` (jalan bareng video, ada tombol per momen biar bisa dicampur).

Yang diminta will: sound effect skill, bukan musik. Musik (`MUSIK-SKILL-V.md`) disimpan dulu.

| Versi | Karakter |
|---|---|
| A Berat | bass dalam, es jadi tekstur, arah Elden Ring |
| B Es beneran | rekaman es danau + es gantung jadi suara utama |
| C Donghua | dengung gong rendah ala singing bowl, gema panjang |

Momen (detik game, `IceLotus.EVENTS`): qi 0, usap 0,55-1,4, melesat 1,9, tebas 2,12, es tebasan 2,42, lompat 3,3, senyap 4,02-4,09, mekar 4,10, beku 4,8-6,4, pecah 6,60, kibas 6,95. Tebasannya = ayunan + bacokan basic attack yang udah di-OK will.

Batas buat skill G: V sekarang -17 LUFS dengan satu hentakan besar. G harus lebih keras, lebih panjang, dan hentakannya bertingkat.

Referensi: ringkasan hasil pencarian soal wawancara tim suara "New Gods: Yang Jian" (locationsound.cn/312.html, situsnya lagi mati, belum dibaca langsung): suara jurus dari mangkuk logam yang dengungnya panjang + gema + granular, nada pedang terbang disamain ke musik. Belum dibandingin langsung sama adegan donghua: butuh video dari will.

## Sumber
- **Mixkit** (nama__id, Sound Effects Free License: boleh di game, file mentah nggak boleh dibagiin ulang, jadi nggak ikut repo): Space Impact 774, Cinematic Whoosh Deep Impact 1143, Cinematic Impact Waves 781, Epic Impact Afar Explosion 2782, Drum Deep Impact 563, Cinematic Whoosh Magic Gust 2343, Magic Spell Mystery Whoosh 2345, Meteor Whoosh 3024, Flying Fast Swoosh 1469, Swirling Whoosh 1493, Cinematic Trailer Riser 790, Icicles Spell Whoosh 881, Strong Wild Wind 2407, Fantasy Explosion and Debris 1684, Sword Blade Swish 1506, Sword Slash Swoosh 1476, Sword Slide 2760, Quick Magic Sword Slice 2793.
- **Freesound CC0**: 395364, 581594 (cabut pedang), 677716, 677717, 677718 (es gantung), 719169, 719973, 406220, 329744, 764657, 209818, 737896 (es danau), 880760, 886823, 608685.
- **OpenGameArt CC0**: gong_01, gong_02 (rubberduck), coldsnap (bart), freeze (artisticdude).

Script: `tools/asset-scripts/SkillVSfx/` (`load.py` ngubah rekaman, `sfx.py` ngerakit 3 versi + halaman). Path ke folder sementara.
