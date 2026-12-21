# Ringkasan project (salinan memori Claude project, 21 Des 2026)

## Umum
- Tujuan: game Roblox kultivasi action (xianxia/donghua) yang ngehasilin uang. Tim 4 orang; temen yang bangun map (zona AzureSectHub, SpiritBeastForestMap, DragonLair) cuma boleh di-rename tampilannya.
- Notion hub "Qi Cultivation – Pusat Project": https://app.notion.com/p/406c734ba92881538b0bf6c09b1a2f64 (sumber dokumen buat temen). Update tiap ada keputusan/progres (Keputusan / Belum diputusin / Log perubahan).
- Place "Qi Cultivation" private, Team Create on, Data Sharing off. Belum publik, animasi belum diupload, belum ada save data.
- Folder laptop: C:\Users\Shen\Project\ROBLOX (taruh file game di sini, bukan Documents).
- Hemat token: thread/sesi baru tiap tugas baru, jangan baca halaman Notion gede kalau nggak perlu.
- Prioritas (2026-12-21): combat + VFX ngalahin game saingan dulu, cerita belakangan. Art: stylized hybrid. Sound ditunda (nanti rekaman sendiri atau aset berlisensi). SFXMint (SFX AI CC0, butuh API key gratis) boleh; Obsidian nggak; Figma nanti buat UI.

## Cerita (Draft 1.0, 2026-10-27)
- RPG dulu, cerita daya tarik tambahan, formula ala Renegade Immortal (tanpa nyontek IP). Story "Debu yang Menantang Langit": https://app.notion.com/p/406c734ba9288182b8d5eb7ad53e9a0f ; Alur Game 1.0: https://app.notion.com/p/406c734ba928811f83d7cbe95f19bbbf ; Daftar Quest Xiajie: https://app.notion.com/p/406c734ba9288016b81ae38b9e20b254
- Nama semua Mandarin: hero Lu Chen (pemain pakai avatar/nama sendiri), Xia Lian, Gu Feng, Mu Song, Klan Xue, Bai Wuji, Jing Tianzun; dunia Xiajie/Shangjie/Xingyu; Desa Shiqiao, Sekte Lanyun; jalan Xiandao/Modao dipilih Ch 10; 9 realm Tiegu..Feisheng; Serpihan Tianya nyerap qi musuh. 14 cutscene bisa di-skip. Rilis pertama Prolog-Ch10 (~20 jam), akhir Xiajie ~200 jam.
- Semua pemain mulai manusia fana, nanti pilih jalan. Dev product "path reset".
- Balancing: kurva qi Draft 1.0 di Notion "Balancing – Xiajie", nunggu review will.
- IDE (belum dibangun): cinematic breakthrough, tribulasi petir cuma realm tinggi.

## Map
- Layout disetujui: Desa Shiqiao (2000, 800) spawn, Kota Hongcheng (-40,1680), Lembah Duanyun (2960,-780), Gua Api Yanmu (1940,2280). Map greybox lama di ServerStorage._ArsipMapLama_20261027.
- Shiqiao: referensi will 20 gambar di C:\Users\Shen\Project\ROBLOX\Referensi Shiqiao (#7 utama, #19 jembatan); wajib gaya Tiongkok, atap campur jerami/genteng. Versi Part DITOLAK will (nggak sesuai ref). NPC warga ada (ShiqiaoVillagers), harus nyebar ke seluruh desa.
- Aturan: environment harus ngikutin referensi bagus, jangan improvisasi. Claude cari referensi sendiri.

## Kontrol
- Klik kanan = kamera. Block = tahan R, parry = F, sprint = tahan Shift (17->28, server-side, mati waktu block/cast/stun). Skill UI PC = gulungan "Martial Scroll" (K) pojok kanan bawah; HP tombol kelihatan. Ult = G, skill es = V.
- Sarung: cuma satu yang kelihatan (senjata terakhir), pedang masuk sarung waktu unequip. Rig R15.

## Monetisasi
- "Jual kecepatan, bukan kemenangan", hook awal kuat. Gamepass (2x qi, Meditasi Tingkat Tinggi, slot artifact, aura & jubah, pedang terbang kosmetik), dev product (pil qi, revive boss, build reset, path reset, material breakthrough, jimat tribulasi, starter pack), battle pass, private server, Premium Payouts. Belum ada UGC.
- Gacha Robux cuma kalau semua item bisa didapat lewat main + tampilkan odds + cek PolicyService.

## Alat
- Blender sekarang pakai Blender di laptop. (Dulu cloud pakai bpy 5.2.2 via pip, compositor_device CPU.)
- Rojo 7.7.1 di C:\Users\Shen\Project\ROBLOX\Rojo\rojo-7.7.1-windows-x86_64.
- Jadwal awal: pra-produksi 19 Okt-1 Nov 2026, setup tools 2 Nov, prototipe combat P1 sampai 15 Nov (udah lewat, perlu jadwal baru di 02).
