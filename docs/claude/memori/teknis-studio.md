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

## Serangan serigala (27 Des 2026)
- Beam dengan `FaceCamera = false`: lebarnya ngikutin sumbu Y attachment. Buat garis rebah di tanah, sumbu Y-nya harus mendatar.
- Rumput terrain nutupin penanda di tanah. `Beam.ZOffset` 1.6 bikin penandanya tetap kelihatan.
- Nambah mapping folder `TS` di project file pas Rojo lagi connect bikin folder `TS` kedua. Makanya otak serigala dipetain ke `ServerScriptService.Beast`.
- Import antar file server di roblox-ts jadi path tetap `ServerScriptService.TS`. Kalau foldernya dipetain ke tempat lain, pakai `require(script.Parent!.WaitForChild(...))`.
- Atribut nyampe ke pemain sekitar 0,15 detik lebih cepat dari posisi fisiknya. Pose mendarat harus nunggu badannya beneran napak.
- Folder repo di laptop dipakai bareng beberapa sesi Claude, dan Rojo nyajiin file dari situ. Ganti branch di folder itu = ngubah isi Studio. Pakai `git worktree` buat commit di branch lain.

## Upload dan mesh bertulang (28 Des 2026)
- Upload lewat MCP (`open_cloud_invoke`) cuma jalan kalau foldernya udah will izinin di setelan Studio (Local file access). `get_permissions` bisa belum nampilin folder baru padahal upload-nya udah lolos, jadi coba sekali aja langsung.
- FBX bertulang yang di-upload lewat Open Cloud: tulangnya masuk ke `RootPart` + Motor6D, bukan ke mesh-nya. `Root` boleh dipindah jadi anak MeshPart (CFrame disesuaiin), mesh-nya tetap ngikut.
- `Bone.WorldCFrame` ikut `Transform` tulang induknya. Posisi istirahat harus dirunut dari `CFrame`.
- Attachment bisa ditaruh di bawah Bone dan ikut gerak, jadi Trail bisa nempel di cakar.
- `SurfaceAppearance.EmissiveStrength` bisa diubah script tiap saat, tapi cahayanya dikali warna ColorMap: tanda cyan cuma bisa makin terang, nggak bisa jadi merah.
- Cahaya emissive nggak ikut hilang pas `LocalTransparencyModifier` naik. Turunin `EmissiveStrength` bareng.
- Trail yang tipis dan dilihat dari samping jadi titik-titik. Pakai `FaceCamera = true`.
- Play lewat MCP tetap kegambar walau jendela Studio nggak di depan. Yang gelap itu mode Edit, apalagi kalau tab yang kebuka tab script.
