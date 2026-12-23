# Sound effect skill V "Frozen Domain: Thousand Blades" (24 Des 2026)

Status: **v1 dan v2 dua-duanya ditolak will.** v2: "masih jelek dan kurang banget", padahal ukurannya mirip TikTok patokan. Jadi angka yang mirip bukan bukti enak. **Jangan bikin campuran baru sebelum will milih rekaman polosnya.** Halaman pilih: `ROBLOX/SFX/SkillV/pilih_satuan/DENGERIN.html` (28 suara, 4 momen: usap, tebas, mekar, pecah). Habis kepilih: satu suara utama per momen, maksimal tambah satu bass. Belum ada yang di-upload.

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
