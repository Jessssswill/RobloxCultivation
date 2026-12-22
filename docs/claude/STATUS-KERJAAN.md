# Status kerjaan (per 22 Des 2026)

**Langkah aktif: 1, beresin repo dan Studio.** Urutan, daftar yang dibekuin, dan beda Studio vs repo ada di `KESIMPULAN-DAN-FOKUS.md`. Baris di tabel bawah yang termasuk daftar beku jangan dilanjutin dulu.

Kerjaan yang masih jalan waktu pindah dari Claude project (cloud) ke Claude Code laptop. Update file ini tiap ada progres.

| Kerjaan | Branch / PR | Status | Langkah berikutnya |
|---|---|---|---|
| Skill V pedang es "Frozen Domain: Thousand Blades" | `claude/ice-lotus-anim-v3` (lokal, belum di-push) | KEPASANG di Studio + disave 22 Des (versi 741): animasi 6,85 s dengan berlutut 2,5 s, efek `FrozenDomain`, kamera, aturan server. Tes Play: pemain kebal, monster beku sampai es pecah, bos setengah kecepatan, sekitar 95 fps di laptop will. Cahaya disamain ke `blender_vs_studio.png`, kamera domain mundur ke 43 stud, akhir skill kamera meluncur balik tanpa potongan | Tunggu will nilai. Belum dites: tampilan HP (tier 1), `SkillCutIn=false`, dua pemain. Pedang di tangan masih model lama, v10 belum dibikin versi game |
| Preview Blender skill V | file di `ROBLOX/VFX/IceSkill/skill_v/` (di luar repo) | Revisi 2 di-OK will 22 Des ("tampilannya udah oke"), jadi acuan yang dipasang ke Roblox | Selesai |
| Postur pegang pedang v3 | `claude/project-thread-da4l6v` (2 commit) | Dulu dicatat kepasang (v722), tapi 22 Des `WeaponLife` di Studio (19743 byte) BEDA dari semua versi di git | Backup versi Studio dulu (mungkin editan teman), cari tahu bedanya, tunggu OK will, terus basic attack (SwordCombo v4) |
| Model pedang es (Sky Sword) v10 | file di `ROBLOX/Assets/SkySword_v10/` (di luar repo) | 22 Des sore: will minta gagang + guard dirombak dan pedang dikasih aura, dua-duanya dikerjain sesi "Desain pedang es di Blender" (aura di folder `aura/`). Pipeline versi game udah jadi di sesi skill V: `game_mesh.py` + `game_bake.py` (mesh maks 10.000 tri, bake 1024 + peta emissive, 6,0 stud, rumbai ber-rig T0-T5, FBX). Hasil di `game/` masih guard LAMA, jangan dipakai | Tunggu will approve bentuk baru, jalanin ulang pipeline (cek peta normal), tanya izin upload, backup model lama, pasang di Studio. Kalau siluet HaloSword berubah, mesh halo di skill V ikut diganti |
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
