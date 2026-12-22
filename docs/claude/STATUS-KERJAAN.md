# Status kerjaan (per 21 Des 2026)

Kerjaan yang masih jalan waktu pindah dari Claude project (cloud) ke Claude Code laptop. Update file ini tiap ada progres.

| Kerjaan | Branch / PR | Status | Langkah berikutnya |
|---|---|---|---|
| Skill pedang es "Ice Lotus: Thousand Blades" (tombol V) | `claude/project-thread-itxsti` (6 commit, belum PR) | v2 (5.4 s) kepasang di Studio Edit, belum disave Claude. will: skill + efek V udah oke, tinggal gerakan | Cek ukuran script di Studio (module 6008, server 4779, client 49758 byte), pasang ulang dari repo kalau beda. Play-test cut-in + zanshin. Perbaiki gerakan |
| Postur pegang pedang v3 | `claude/project-thread-da4l6v` (2 commit) | Kepasang + disave (v722), idle/walk/run/jump udah dites | Tunggu OK will, terus basic attack (SwordCombo v4) |
| Model pedang es (Sky Sword) v10 | belum ada | Belum mulai. v9 dibilang jelek; usulan v10 = balik ke ref L4 (perak-putih + sedikit kristal besar, stylized hybrid). Perbandingan di project files `assets/SkySword/v10/v9_vs_L4.jpg` | Tunggu jawaban will. Kerjain di Blender laptop, ikut 09 + 11 |
| Cutscene Prolog finishing | PR #4, branch `cutscene-finishing` | Di-pause will 10 Nov sampai ada referensi. Temuan review belum dibenerin | Jangan lanjut sebelum will bawa referensi |
| Ultimate Ink Brush "Hundred Demons Scroll" (G) | `claude/project-thread-9sbx8p` (15 commit, belum merge) | final3 kepasang + Play-test 11 Nov, nunggu will lihat | Tunggu feedback will, update doc 10 bag. 8 + Konsep efek senjata |

Detail tiap kerjaan ada di `memori/`:
- Ice Lotus: `memori/ice-lotus-skill.md`
- Postur: `memori/sword-posture.md`
- Pedang es + keputusan senjata: `memori/senjata-dan-vfx.md`
- Cutscene: `memori/cutscene.md`
- Ink Brush: `memori/ink-brush-ult.md`

## Ide yang disimpan, belum dibangun
- Cinematic breakthrough: cutscene intro -> tribulation; petir tribulasi CUMA buat realm tinggi; cutscene sukses habis tribulasi; realm tinggi dapet FX gede (ruang retak, pohon goyang, badai). GDD + Notion belum diupdate.
- Auto turunin FX kalau fps drop (ditawarin, belum dibikin).
- Mixamo mocap buat combo: will taruh FBX (Without Skin, 30 fps, In Place), retarget ke R15 di Blender.
- Pilihan path reset / race select screen, GDD upgrade ekonomi senjata, doc 09 bag. 4 aturan ukuran: masih perlu update dokumen.
