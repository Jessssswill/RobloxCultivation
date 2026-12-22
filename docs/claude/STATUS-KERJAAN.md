# Status kerjaan (per 21 Des 2026)

Kerjaan yang masih jalan waktu pindah dari Claude project (cloud) ke Claude Code laptop. Update file ini tiap ada progres.

| Kerjaan | Branch / PR | Status | Langkah berikutnya |
|---|---|---|---|
| Skill pedang es "Ice Lotus: Thousand Blades" (tombol V) | `claude/ice-lotus-anim-v3` (lokal, sudah gabung `claude/project-thread-itxsti`) | v2 masih yang ada di Studio. Gerakan v3b (22 Des): file `VFX/IceSkill/anim_v3b/IceSword_anim_v3b.blend` + video `IceLotus_v3b_vs_v2.mp4`. Data ekspor `IceLotusAnim.lua` sudah dibuat, BELUM dipakai player dan BELUM dites di Roblox. Desain efek es dikerjain di sesi lain (`bloom_v3`) | Tunggu penilaian will soal gerakan v3b. Kalau OK: sambungin `IceLotusAnim` ke `SwordCombo` + `IceLotusClient`, pasang di Studio, Play-test |
| Postur pegang pedang v3 | `claude/project-thread-da4l6v` (2 commit) | Dulu dicatat kepasang (v722), tapi 22 Des `WeaponLife` di Studio (19743 byte) BEDA dari semua versi di git | Backup versi Studio dulu (mungkin editan teman), cari tahu bedanya, tunggu OK will, terus basic attack (SwordCombo v4) |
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
