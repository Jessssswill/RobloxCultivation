# Status kerjaan (per 22 Des 2026)

**Langkah aktif: 1, beresin repo dan Studio.** Urutan, daftar yang dibekuin, dan beda Studio vs repo ada di `KESIMPULAN-DAN-FOKUS.md`. Baris di tabel bawah yang termasuk daftar beku jangan dilanjutin dulu.

Kerjaan yang masih jalan waktu pindah dari Claude project (cloud) ke Claude Code laptop. Update file ini tiap ada progres.

| Kerjaan | Branch / PR | Status | Langkah berikutnya |
|---|---|---|---|
| Skill V pedang es "Frozen Domain: Thousand Blades" | `claude/ice-lotus-anim-v3` (lokal, belum di-push) | KEPASANG di Studio + disave 22 Des (versi 741): animasi 6,85 s dengan berlutut 2,5 s, efek `FrozenDomain`, kamera, aturan server. Tes Play: pemain kebal, monster beku sampai es pecah, bos setengah kecepatan, sekitar 95 fps di laptop will. Cahaya disamain ke `blender_vs_studio.png`, kamera domain mundur ke 43 stud, akhir skill kamera meluncur balik tanpa potongan | Tunggu will nilai. Belum dites: tampilan HP (tier 1), `SkillCutIn=false`, dua pemain. Pedang di tangan masih model lama, versi game v10 udah jadi, nunggu izin upload |
| Preview Blender skill V | file di `ROBLOX/VFX/IceSkill/skill_v/` (di luar repo) | Revisi 2 di-OK will 22 Des ("tampilannya udah oke"), jadi acuan yang dipasang ke Roblox | Selesai |
| Preview gabungan skill V + pedang v10 + aura | file di `ROBLOX/VFX/IceSkill/gabungan/` (di luar repo) | Jadi 22 Des: satu klip 12,7 s, diam dengan aura, skill V penuh, balik diam. Will suka idenya (aura kesedot masuk bilah pas diusap jari, kebuka lagi habis kibasan) tapi transisinya patah. v2: 7 potongan kamera jadi satu gerakan nyambung (`camrig` di `aura_gabungan.py`), kilat putih dilembutin, video 60 fps + blur gerak. Gerak badan dan timing tetap sama dengan yang kepasang di game. Kamera di Roblox masih versi lama yang motong-motong. Kode Roblox (`src/client/swordAura/`) BELUM ngikutin, di sana aura masih cuma memudar pas skill V | Will nilai v2. Kalau oke, samain kamera dan aura di Roblox |
| Postur pegang pedang v3 | `claude/project-thread-da4l6v` (2 commit) | Dulu dicatat kepasang (v722), tapi 22 Des `WeaponLife` di Studio (19743 byte) BEDA dari semua versi di git | Backup versi Studio dulu (mungkin editan teman), cari tahu bedanya, tunggu OK will, terus basic attack (SwordCombo v4) |
| Model pedang es (Sky Sword) v10 | file di `ROBLOX/Assets/SkySword_v10/` (di luar repo) | 22 Des malam: rev 4. Guard dibangun ulang ngikutin referensi L4: mahkota daun kristal rapat di sekeliling bulan, lebar 19% panjang pedang (dulu 30%). Will udah bilang bagus. Pommel tiga ikal dari rev 2 dibalikin atas permintaan will. Aura idle dirombak ngikutin gambar referensi baru dari will (helaian angin tipis kayak sutra, titik cahaya, salju, kelopak es): muterin bilah dalam 3D, tanpa api, segel, atau buntut di pommel. Ada di `aura/` (.blend, 7 tekstur, video loop 4 detik), SUDAH di-approve will (22 Des). Versi Roblox yang bereaksi ke gerakan pemain: `src/client/swordAura/` + `src/client/swordAuraPlayer.client.ts` (diam tenang, lari ketarik + ninggalin salju, nebas muter cepat + nyembur, mati pas skill V, 3 tier). Udah dites di place terpisah pakai pedang pengganti; belum dites di game, belum sama animasi combo asli, dan tampilan sutranya belum bisa dilihat sebelum tekstur di-upload (Beam nggak bisa gambar EditableImage). Habis upload, isi atribut `ReplicatedStorage.SwordAuraAssets`: silk, silk2, glow_blade, flake, bead, petal. Pipeline versi game (`game_mesh.py` + `game_bake.py`) dipegang sesi skill V; isi `game/` SUDAH guard rev 4 (bake ulang 22 Des): 9.882 tri termasuk rumbai, 5 peta 1024, peta normal dicek, perbandingan sama master di `preview_game/` | Tanya izin upload (pedang, rumbai, mesh HaloSword baru karena siluetnya ikut berubah, tekstur aura), backup model lama, pasang di Studio |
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
