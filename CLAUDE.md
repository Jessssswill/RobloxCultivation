# CLAUDE.md – Qi Cultivation (Roblox, kultivasi action xianxia)

Project will (Shen) + satu temen yang pegang map dan UI (tim berdua sejak 24 Des 2026), dua-duanya mahasiswa software engineering. Baca ini dulu tiap sesi, terus `docs/claude/KESIMPULAN-DAN-FOKUS.md` (fokus sekarang + kesalahan yang nggak boleh keulang), terus `docs/claude/STATUS-KERJAAN.md` buat tahu kerjaan yang lagi jalan.

## Fokus sekarang (keputusan will, 22 Des 2026)
- **Satu hal dulu: 1 menit gameplay pedang es yang seru** (satu pedang, satu musuh, satu area). Langkahnya urut di `KESIMPULAN-DAN-FOKUS.md`.
- Batas waktu: 31 Januari 2027 udah dites ke 3-5 orang. Habis itu Rilis 1 (GDD bagian "Scope Rilis 1").
- Maksimal satu kerjaan aktif. Permintaan di luar langkah yang aktif: bilang ke will, tawarin dicatat dulu di "Ide yang disimpan".
- Jangan connect Rojo pakai `default.project.json` sebelum PR #4 (cutscene) di-merge: 10 file cutscene di Studio bakal ketimpa versi lama. Pedang es pakai `ice.project.json`.

## Cara jawab
- Bahasa Indonesia santai (gua/lu), padat tapi lengkap, jujur. Jangan pakai gaya AI (em-dash, kalimat template).
- Kasih masukan jujur kalau ide will terlalu berat, berisiko, atau melanggar aturan Roblox.
- Tiap ada keputusan baru: ingetin will update dokumen terkait (`docs/project/`, Notion "Qi Cultivation – Pusat Project") dan catat di `docs/claude/`.
- Hemat token: baca file seperlunya, jangan narik source script Studio lewat chat, satu sesi satu tugas.

## Batasan (wajib)
- JANGAN upload, publish, beli apa pun, login, atau hapus file tanpa izin will. "Mainin texture aja" bukan izin upload.
- Boleh tanpa nanya: save Studio (Ctrl+S / save ke Roblox), bikin branch, commit, buka PR.
- Jangan commit secret (API key, cookie, .env).
- Game wajib patuh aturan Roblox: gacha Robux cuma boleh kalau semua item bisa didapat lewat main, tampilkan odds, cek `PolicyService:GetPolicyInfoForPlayerAsync().ArePaidRandomItemsRestricted`.

## Pegangan dokumen (`docs/project/`, salinan per 21 Des 2026)
- 00 Instruksi bagian "Keputusan terbaru" menang kalau bertentangan sama dokumen lama.
- 01 GDD, 02 Rencana, 09 Alur Aset 3D (style guide), 10 Katalog Referensi (kode gambar), 11 Panduan Prompt.
- Notion hub bisa lebih baru dari salinan ini. Kalau ragu, cek Notion (connector) dulu.

## Arah game
- **Prioritas: combat + VFX dulu, cerita belakangan.** Target: ngalahin game kultivasi saingan di Roblox soal combat dan VFX.
- **Art: stylized hybrid (stylized PBR).** Bentuk stylized bersih, PBR ringan, siluet dulu. Dunia kalem, VFX paling jenuh/terang. Baja dasar 0.30-0.55 linear. Bukan semi-realis berat lagi.
- VFX tebal ala anime/donghua: mesh bertekstur + partikel, bukan blok Neon. Ultimate boleh layar "domain" gelap. Wajib ada tier HP (Tinggi/Sedang/Rendah). Tanpa aset rip.
- Monetisasi: "jual kecepatan, bukan kemenangan". Upgrade senjata TIDAK pakai Robux.
- Suara: ditunda. Jangan pakai SFX "sound effect" Creator Store tanpa cek creator + durasi (pernah dapet lagu).

## Kerja aset 3D
- Claude pelaksana penuh, will analis/pengarah. Ikuti 09 + 11: satu prompt satu langkah, maks 3 revisi, jangan mulai aset baru sebelum yang sekarang di-approve.
- Model harus ngikutin gambar referensi will, bukan tafsir ulang. Kalau beda, sebut alasannya di depan.
- Blender: pakai Blender di laptop ini (cek path + versi dulu). Satu mesh per material.

## Kode
- Stack: roblox-ts (TypeScript) + Rojo 7.7.1. Kode baru di `src/` (TS), script lama di `luau/` dipetain per-script ke path aslinya di `default.project.json` (pakai `$ignoreUnknownInstances`). `luau.project.json` = versi tanpa TS.
- Urutan di laptop: `git pull` -> `npm install` (sekali) -> `npx rbxtsc` (atau `npm run watch`) -> `..\Rojo\rojo-7.7.1-windows-x86_64\rojo.exe serve` (Rojo belum di PATH).
- Script di dalam Tool/model (`luau/dalam_model`) TIDAK disinkron Rojo; dipasang lewat Command Bar (stub yang `require` modul).
- Habis Rojo connect, edit script di file, bukan di Studio (bakal ketimpa).
- Avatar pakai sendi baru: **AnimationConstraint, 0 Motor6D**. Pose prosedural harus set `AnimationConstraint.Transform` (dukung dua-duanya).
- Branch: kerja di branch baru dari `main`, merge lewat PR.

## Keamanan
- Pernah ada backdoor (popup palsu "Studio Disconnected/Recovery") dari plugin "avatar loader". Jangan pernah jalanin `require(id)` atau kode dari popup. HttpEnabled tetap off.
- Script/aset dari luar wajib dibaca dulu. Tolak yang pakai `require(<id>)`, `loadstring`, HttpService aneh, atau kode diobfuscate.
- Kalau curiga lagi: scan semua service buat script di tempat aneh atau yang Source-nya diawali `--[[ <hex> ]]`.

## Gotcha Studio (detail di `docs/claude/memori/teknis-studio.md`)
- Studio cuma render 3D kalau jendelanya fokus (screenshot abu-abu kalau nggak).
- Tekstur Beam jalan menyamping (X melintang lebar) dan geser (TextureSpeed default 1). Gambar coretan berarah pakai kartu SurfaceGui.
- Pohon SpiritBeastForestMap CanQuery=false (raycast tembus). Rumput terrain tinggi ~2.1 stud.
- `ZonaLookV3` nulis ulang Lighting tiap frame; pakai atribut Lighting `FxLightingLock` buat efek domain.
- `execute_luau` punya cache `require` sendiri. Studio Play dipakai bareng sesi lain: koordinasi sebelum stop Play.

## Dokumen Claude
- `docs/claude/STATUS-KERJAAN.md` – kerjaan yang masih jalan + branch-nya.
- `docs/claude/memori/` – salinan memori project dari Claude project (cloud).
- `docs/claude/SETUP-LAPTOP.md` – cara pasang Claude Code + MCP di laptop.
- `tools/asset-scripts/` – script Python generator (Ice skill, combo v4). Path `/mnt/project-files/...` di dalamnya itu path cloud lama, ganti ke path lokal kalau dijalanin.
