# Status kerjaan (per 21 Des 2026)

Kerjaan yang masih jalan waktu pindah dari Claude project (cloud) ke Claude Code laptop. Update file ini tiap ada progres.

| Kerjaan | Branch / PR | Status | Langkah berikutnya |
|---|---|---|---|
| Skill pedang es "Ice Lotus: Thousand Blades" (tombol V) | `claude/ice-lotus-anim-v3` (lokal, belum di-push) | Gerakan v3b di-OK will 22 Des, sudah disambung ke skill V dan jalan di Play-test (dipasang ke Studio Edit lewat `ice.project.json`, save place belum dipastikan). Desain efek es dikerjain di sesi lain (`bloom_v3`) | Bilah loncat 7-24 deg sekitar 0.3-0.5 s setelah skill = bug WeaponLife, bukan skill (lihat `memori/sword-posture.md`). Tunggu OK will buat benerin 1 baris di WeaponLife versi Studio (backup dulu) |
| Preview utuh skill V "Frozen Domain: Thousand Blades" (nama baru, ganti "Ice Lotus") | file di `ROBLOX/VFX/IceSkill/skill_v/` (di luar repo) | Gerakan badan + semua efek + pedang v10 + kamera cut-in dalam satu klip Blender, ±7 detik. Waktu domain dibaca dari `bloom_v3/frozen_domain_anim.py` (es muncul sampai pecah 2,5 detik), berlutut ikut otomatis lewat `bloom_v4/caster_v4.py`. `keys.py`, animasi, dan efek di game BELUM diubah | Tunggu will nilai revisi 2. Waktu dipasang: animasi, efek, EVENTS, dan waktu hit harus ganti bareng. Keputusan will 22 Des: selama berlutut pemain kebal, monster di dalam lingkaran beku 2,5 detik, pemain lain (PvP, belum ada) 1,5 detik, bos cuma melambat. Aturan server udah ditulis di `IceLotusServer`, belum dites + belum dipasang ke Studio |
| Postur pegang pedang v3 | `claude/project-thread-da4l6v` (2 commit) | Dulu dicatat kepasang (v722), tapi 22 Des `WeaponLife` di Studio (19743 byte) BEDA dari semua versi di git | Backup versi Studio dulu (mungkin editan teman), cari tahu bedanya, tunggu OK will, terus basic attack (SwordCombo v4) |
| Model pedang es (Sky Sword) v10 | file di `ROBLOX/Assets/SkySword_v10/` (di luar repo) | will konfirmasi 22 Des: referensinya L4 (Mingjing), detailing setara skill Frozen Domain. Desain Blender revisi 2 jadi (detail + warna dicat ke model): master tangan 44.742 tri + rumbai 3.108 (BUKAN buat Roblox, harus di-bake), halo 752 tri. Dari `sky_sword_v10.py`. `SkySword_v10.blend` juga dibaca `bloom_v4/swords_v10.py`, jadi nama objek + ukuran jangan diubah | Tunggu approve will. Lalu: masukin ke adegan Frozen Domain, skala ke 6,0 stud, bikin mesh game maks 10.000 tri + bake detail ke tekstur 1024, export FBX. Upload tetap tunggu izin |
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
