# Senjata, combat, dan VFX

## Keputusan will (2026-10-31 + update)
- Upgrade senjata: TANPA Robux. Pakai mata uang game + material. Robux cuma buat beli pedang premium/eksklusif.
- Studio: auto-save tanpa nanya. Upload/publish/beli tetap harus izin.
- Ukuran: wajar, bilah/rumbai nggak boleh nembus tanah. Senjata GEDE (kayak Blox Fruits), diskalain ke tinggi avatar waktu equip.
- VFX tebal "luber-luber" ala anime. Benerin VFX lemah (awan petir = bola hitam, naga = rantai bola).
- Pose pegang + gerakan pukul masih kaku: perbaiki (lihat sword-posture.md).
- Sky Sword (es) harus langka. v8 -> v9 (di-approve 2026-11-01, kepasang di ServerStorage.Weapons["Sky Sword"], backup v7 di WeaponBackups, BaseScale 0.714 = 6.0 stud di tangan). SurfaceAppearance baru belum ke-load waktu itu -> Color part diset biru es sebagai cadangan.
- 2026-12-21: will bilang v9 masih jelek. Diagnosis: melenceng dari L4 (bilah biru gelap kayak kamuflase, duri kayak bulu babi, grip plastik polos). Usulan v10 = balik ke L4 perak-putih + sedikit kristal besar bersih, stylized hybrid. Nunggu pilihan will. Kerjain di Blender LAPTOP.
- Iron Dao v4 di-approve. Senjata lain bisa dibeli, tiap pedang punya efek, skill unik, power beda, grade, dan ultimate sendiri. Galaxy Severing Blade disimpan buat dunia ketiga.

## Combo v4 (PR #2 merged 2026-11-04)
- Standar will: combat level donghua, basic attack sambil jalan, tiap pedang gerakan + efek sendiri, ringan di HP. will tes sendiri di Studio.
- ReplicatedStorage.SwordCombo: key Transform prosedural, layer badan atas waktu jalan, crossfade, dt clamp 0.1. STYLES digenerate dari tools/asset-scripts/Animations_v4/moves.py (+ base_clips.json, check.py). Style dari Element (Thunder=Lightning, Ice=Moon, Lotus=Lotus, Jade=Dragon, Fire=Blaze) atau atribut Tool ComboStyle.
- Konvensi pose: LT/UT yaw + = belok KIRI, pitch - = condong maju, RUA pitch + = lengan maju/naik, roll + = kanan.
- SwordComboClient: hit berikut kebuka 0.16 s habis kontak TERAKHIR hit sekarang. SwordComboServer anti-spam: gap min = setengah gap asli clip.
- SwordFX: tier 1-3 (HP/grafik rendah = 1), atribut FXQuality, FX remote satu tier lebih rendah, cull >140 stud, budget part. Tier 3 ~850-1800 part/combo (fps 65 -> 45-55), tier 1 ~4x lebih dikit.
- Script di Tool = stub -> modul; dipetain di luau.project.json DAN default.project.json. Debug: atribut workspace SwordFXSlow + SwordComboTimeScale (0 = freeze).

## Ultimate pedang (G) + tekstur VFX (2026-11-01)
- Tiap pedang punya set piece (WeaponSkillClient tabel ULT): Spirit/Thunder = avatar raksasa 法相, Sky/Ice = domain beku + langit retak, Lotus = singgasana teratai + pedang kelopak, Dragon Jade = naga giok melilit lalu menukik. Cutscene ~6.2 s, tebasan 3.7 s; caster kebal lewat atribut UltGuardUntil. Atribut pemain UltCutscene=false skip kamera.
- 18 tekstur buatan sendiri diupload dengan OK will; id di project files assets/VFX/ASSET_IDS.txt + tabel VTX di WeaponSkillClient. Swirl 74831198929905 aman.
- Upload lewat Studio MCP open_cloud_invoke cuma baca folder yang didaftarin di Studio Assistant Settings > MCP Permissions > "Open Cloud upload directories" (+ Add directory, Save). Per game.
