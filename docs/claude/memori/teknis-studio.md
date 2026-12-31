# Teknis Studio + Rojo

## Sendi avatar
Place pakai Avatar Joint Upgrade: karakter dan rig dari CreateHumanoidModelFromDescription punya 0 Motor6D, 15 AnimationConstraint (IsKinematic = true, nama sama: Neck, Waist, RightShoulder...) + 14 BallSocketConstraint. Head = dynamic head (muka di Head.TextureID). Kode yang nulis Motor6D.C0/Transform diem-diem nggak ngefek. Pose prosedural: dukung dua-duanya, AnimationConstraint -> set .Transform.

## Gotcha render / map
- Studio cuma render 3D kalau jendela fokus; screenshot abu kalau nggak.
- Pohon SpiritBeastForestMap CanQuery=false (raycast tembus); kotak CanCollide BarkFir ~86 stud. Foliage SurfaceAppearance transparan ngabaikan ColorCorrection.
- Rumput terrain (GrassLength 0.7) tinggi ~2.0-2.4 stud: angkat kartu tanah ~2.1. Terrain.Decoration cuma bisa diubah dari command bar.
- Highlight FillTransparency ~0.45 bikin model terang tembus; ~0.15 buat siluet solid. Highlight digambar di atas semua beam.
- Kamera di BindToRenderStep ketimpa listener RenderStepped:Connect. Buat override kamera cutscene: disconnect RenderStepped-nya, bind Update di RenderPriority.Last, override di Last+5.
- execute_luau punya cache require sendiri. Buat ngetes state modul game: LocalScript sementara di PlayerGui waktu Play, lapor lewat atribut pemain, terus hapus.
- Update Studio otomatis ngapus folder Versions\version-* lama (termasuk content\textures custom).

## Mesh tiba-tiba polos (SurfaceAppearance)
- SurfaceAppearance nggak pakai PNG-nya langsung. Studio bikin aset "TexturePack" otomatis di server Roblox, dan kalau paket itu gagal, mesh jadi warna polos walau semua PNG sehat (kejadian di Sky Sword v10, 22 Des 2026). Tanda di Output: `No asset content representation found` dengan ID yang bukan ID PNG kita.
- Obat tanpa upload: `MeshPart.TextureID` = gambar warna, lalu lepas SurfaceAppearance (kalau dua-duanya ada, SurfaceAppearance yang menang). Ruginya: normal, roughness, metalness, dan emissive nggak kepakai.
- Jangan bikin banyak SurfaceAppearance lewat script buat ngetes: tiap kombinasi gambar baru bikin Studio nyoba upload TexturePack dan cepat kena batas (429).

## Tekstur Beam
- Tekstur X jalan MELINTANG lebar beam, Y sepanjang beam. Gambar coretan horizontal jadi miring. Cuma tekstur bulat/simetris yang bener di beam.
- `FaceCamera = false`: lebar Beam ngikutin sumbu **Y** attachment, arah lengkungnya sumbu X. Buat pita yang rebahan di lantai, Y harus nyamping, bukan ke atas (31 Des, dicoba langsung).
- Air jalan (parit, air terjun): Beam `TextureMode.Stretch`, `CurveSize` = sepertiga panjang biar gambarnya rata, putaran per detik disamain di semua potongan biar sambungannya nggak lompat. Contoh: `arus()` di `tools/asset-scripts/KotaLanyun/studio/Pasang.lua`.
- TextureSpeed default 1 (geser terus). Set 0 buat yang diam; SetTextureOffset(0) reset.
- Gambar sepanjang jalur: part tipis + SurfaceGui Top-face, satu gambar ngebentang seluruh jalur, tiap kartu nunjukin irisannya. SurfaceGui satu sisi, kartu vertikal butuh kembaran. Mapping: CFrame.fromMatrix(center, dir:Cross(n), n). SurfaceGui AlwaysOnTop nggak kegambar di cutscene Ink Brush.

## Keamanan (2026-11-05)
Popup palsu "Roblox Studio Disconnected / Recovery required, Error 0x89AF2" nyuruh paste HttpEnabled=true + require(...GetAsync(...)) ke Command Bar = phishing backdoor. Sumber: Script ProximityPromptService.ArchRuntime (header `--[[ 428e9aa5bd9c ]]`, print 'arc'), clone folder RuntimeInput -> PlayerGui.InputOverlay. Dicurigai dari plugin "avatar loader". Udah dihapus, HttpEnabled off. Deteksi ulang: scan script di luar container normal atau Source diawali `--[[ <hex> ]]`. "Recovery" di InkM1Assets itu nama fase animasi (aman); GetAsync di CombatCore itu DataStore.

## Rojo
- Repo ini = sumber kebenaran kode. Laptop C:\Users\Shen\Project\ROBLOX\QiCultivation = clone.
- `default.project.json` = semua mapping Luau + TS. `luau.project.json` = tanpa TS (tanpa cutscene).
- Urutan: git pull, npm install (sekali), npx rbxtsc, `..\Rojo\rojo-7.7.1-windows-x86_64\rojo.exe serve`.
- Script dalam Tool (luau/dalam_model) nggak disinkron Rojo; pasang lewat Command Bar (tools/asset-scripts/Animations_v4/Pasang stub combo (Command Bar).lua).
- MonsterSpawner mati lewat MonsterSpawner.meta.json. TS weaponScale udah dimatiin (dobel sama WeaponScaleServer).

## Warna pedang (24 Des 2026)
- Lampu `QiAura` (CombatCore.applyAura) di punggung pemain mewarnai senjata di tangan. `WeaponLife` matiin lampunya di layar pemain selama Tool punya atribut `Element`.
- MeshPart nggak bisa lebih terang dari teksturnya. `SpecialMesh.VertexColor` > 1 bisa, tapi harus di Part biasa (SpecialMesh di dalam MeshPart nggak ngaruh). Neon + TextureID nggak menyala.
- Nyoba tekstur tanpa upload: taruh PNG di folder `content/textures/...` versi Studio yang aktif, pakai `rbxasset://textures/...`. Cuma kelihatan di laptop itu, hapus lagi habis tes.
- `game_lit.py` + `game_lit_paint.py` (`tools/asset-scripts/SkySword/`) = panggang cahaya render ke gambar warna, 20-30 detik; ngatur tampilan cukup paint, 6 detik.
- Alat screenshot MCP ninggalin `CameraType` = Scriptable, jadi `SkillCameraGuard` ngira ada skill. Balikin ke Custom sebelum ngetes kamera.
- `workspace.IceComboFX` sisa di mode Edit udah dihapus 24 Des (izin will). Muncul lagi kalau modul `IceComboFX` di-require di mode Edit.
- Gambar yang baru di-upload jangan langsung di-PreloadAsync: kalau servernya belum siap, Studio nyimpen "gagal" dan `rbxassetid://ID` tampil item sekitar 10 menit (24 Des: normal sendiri tanpa buka ulang Studio). Ngecek gambarnya sehat atau nggak: `rbxassetid://ID&version=1` (kunci cache beda), khusus tes.
- Tabel lemah (`__mode = "k"`) dengan kunci Instance bisa kosong sewaktu-waktu walau Instance-nya masih ada. Simpan nilai asli di atribut Instance-nya.

## Tes HP dan dua pemain (24 Des 2026)
- `StudioTestService:ExecuteMultiplayerTestAsync(2)` bisa dipanggil dari `execute_luau` (Edit), tapi buka 3 proses Studio baru. Dengan map penuh RAM 15,6 GB habis. Jangan diulang di laptop will.
- Simulator HP: `KeyboardEnabled` tetap true, jadi kode `TouchEnabled and not KeyboardEnabled` ngira itu PC. Set `FXQuality` = 1 sendiri buat ngetes kualitas HP.
- Baris `No asset content representation found` buat tekstur biasa itu nggak bahaya kalau gambarnya kelihatan. Yang bahaya buat paket SurfaceAppearance (lihat atas).

## Masukin mesh lewat MCP (28 Des 2026)
- `insert_asset` muterin model ngikutin arah kamera editor (pernah 132 derajat). Jangan percaya arah model yang baru masuk, ambil rotasi part-nya sebagai titik nol. Contoh: `P.kumpul` di `tools/asset-scripts/KotaLanyun/studio/Pasang.lua`.
- Folder upload yang baru diizinin will bisa belum kelihatan di `get_permissions`, tapi upload-nya udah jalan. Coba satu file dulu.
- Atlas yang punya tekstur nyala bocor ke petak tetangga kalau dilihat dari jauh. Mesh yang nggak punya bagian nyala: `EmissiveMaskContent = Content.none`.
- Habis ganti cahaya, tunggu sekitar 10 detik sebelum foto. Sebelum itu lampu titik belum kehitung semua dan muncul pita gelap lurus.
- `Stats.SceneDrawcallCount` di Edit dengan jendela nggak fokus angkanya ngaco. Ukur di Play dengan jendela di depan.
- Titik hitam satu-dua piksel yang berbaris lurus = celah antar segitiga (kain dua sisi yang belakangnya digeser per muka) atau piksel pinggir petak atlas yang bake-nya nyerempet tepi. Bukan kompresi. Contoh perbaikannya `VN` dan `isi_tepi()` di `tools/asset-scripts/KotaLanyun/game.py`.
- Hiasan yang nempel di tembok wajib dicek dari depan: muka cincin gerbang pernah masuk 1,2 stud ke dalam tembok dan nggak ada yang sadar.

## Kerja tanpa ngambil fokus jendela (31 Des 2026)
- Jendela Studio di belakang: `screen_capture` tetap dapet gambar, tapi partikel nggak jalan karena Studio cuma ngegambar satu bingkai. `video_capture` di Play maksa ngegambar terus, jadi partikel dan Beam kelihatan gerak. Bingkainya diambil pakai Blender headless (laptop ini nggak punya ffmpeg).
- Ganti isi ModuleScript di file `.rbxl` yang lagi ketutup: `tools/asset-scripts/KotaLanyun/studio/rbx_sumber.py`. Cadangin dulu filenya.
- Plugin Rojo bisa nyambung sendiri ke place mana pun yang kebuka selama ada `rojo serve`. Place tes kota jadi kebawa skrip pedang dan serigala.

## Tabrakan tak terlihat (31 Des 2026)
- Kamera bawaan (Popper) cuma berhenti di part dengan Transparency di bawah 0,25. Kotak tabrakan tak terlihat ketembus kamera. Obatnya: Transparency 0 + `SpecialMesh` Brick skala nol (tetap nabrak, nahan kamera, nggak kegambar). Contoh: `tahanKamera()` di `tools/asset-scripts/KotaLanyun/studio/Pasang.lua`.
- Karakter otomatis naik ke benda yang tingginya di bawah 2,5-an stud. Tabrakan pagar minimal 3,2 stud di atas lantai.
- Sinar ke bentuk mesh asli: `AssetService:CreateEditableMeshAsync` + `EditableMesh:RaycastLocal`. Kuota memorinya kira-kira cukup buat 100-130 mesh kota sekali jalan, sisanya balik nil. `Destroy()` dulu, baru muat sisanya.
- Gerakin karakter lewat skrip di Play pakai `Humanoid:MoveTo`. `Humanoid:Move` ketimpa kontrol bawaan tiap bingkai.
