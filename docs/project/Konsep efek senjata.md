# Konsep efek senjata premium (20 Okt 2026, nunggu pilihan Will)

Revisi: elemen Sky Sword dan Spirit Sword dituker atas usul Will. Sky Sword jadi es, Spirit Sword jadi awan petir.

Tiap senjata punya satu elemen biar langsung kebaca dari jauh. Efeknya dibikin di Roblox (ParticleEmitter, Beam, Trail, PointLight, Neon), bukan di model Blender. Efek dibagi tiga lapis biar nggak berisik:
- **Diam di tangan:** efek tipis yang selalu jalan.
- **Pas dicabut:** kilatan sekali.
- **Pas nyerang:** jejak tebasan dan ledakan hit sesuai elemen.

| Senjata | Elemen | Diam di tangan | Pas dicabut | Pas nyerang |
|---|---|---|---|---|
| Spirit Sword | Awan petir | Percikan listrik kecil di pelindung awan, kilau biru yang jalan di bilah, awan tipis di sekitar gagang | Kilatan petir kecil dan bunyi "crack" | Jejak biru listrik, hit nyetrum dengan percikan |
| Lotus Jade Jian | Alam / teratai | Garis qi hijau berdenyut, kelopak teratai kecil melayang di sekitar pelindung, cahaya hijau lembut | Kelopak mekar dari pelindung | Jejak hijau giok dengan kelopak, hit jadi ledakan kelopak |
| Sky Sword | Es / langit beku (signature) | Bilah berkilau kayak es, bola kristal berdenyut biru es, serpihan salju dan kristal melayang pelan, uap dingin tipis | Ledakan kristal es dari pelindung dan bunyi "ting" | Jejak es berkilau, hit pecah jadi serpihan es dan bekuin tanah |
| Dragon Jade Blade | Naga giok | Mata naga menyala, asap giok hijau keluar dari mulut naga, ukiran meander berpendar pelan | Naga meraung: gelombang energi hijau | Jejak api giok, hit dengan bayangan kepala naga |

## Catatan
- Iron Dao (senjata awal) sengaja tanpa efek, biar senjata yang dibeli kerasa beda.
- Tekstur partikel bawaan Roblox terbatas. Buat kelopak, serpihan es, dan bayangan naga yang bagus perlu gambar sendiri yang di-upload ke Roblox. Upload nunggu izin Will.
- Aturan monetisasi tetap: senjata yang dijual juga harus bisa didapet lewat main (drop, crafting, quest).
- Efek dibatasi jumlah partikelnya biar HP kentang nggak ngelag, dan ada opsi kualitas efek nanti.

## Skill dan kekuatan per senjata (tambahan Will, 20 Okt 2026)

Tiap senjata premium punya statistik sendiri, satu efek pasif, dan dua skill (tombol Z dan X). Ultimate tetap di G dan ikut senjatanya. Angka di bawah titik awal buat diuji, bukan final.

| Senjata | Gaya | Damage | Kecepatan | Jangkauan | Pasif | Skill Z | Skill X |
|---|---|---|---|---|---|---|---|
| Iron Dao | Seimbang (awal) | 100% | 100% | 100% | Tidak ada | Tidak ada | Tidak ada |
| Spirit Sword | Cepat, beruntun | 95% | 115% | 100% | Kadang hit nyamber petir kecil ke musuh lain di dekat target | **Thunder Step:** dash petir nembus musuh | **Cloud Thunder:** awan kecil di atas musuh, nyamber beberapa kali |
| Lotus Jade Jian | Bertahan, pulih | 90% | 105% | 105% | Hit nyembuhin diri sedikit | **Petal Dance:** putaran kelopak yang nyerang sekitar | **Lotus Guard:** perisai kelopak yang nahan beberapa serangan |
| Sky Sword | Kontrol, jarak jauh | 110% | 100% | 115% | Tiap hit ke-4 bikin musuh lambat (frost) 1,5 detik | **Frost Thrust:** tusukan maju, musuh yang kena beku sebentar | **Frozen Heaven:** hujan kristal es di area yang dibidik, musuh di dalamnya melambat |
| Dragon Jade Blade | Berat, pukulan besar | 135% | 80% | 110% | Serangan ke-4 mental-in musuh (knockback) | **Dragon Roar:** gelombang energi depan yang bikin musuh kaget | **Jade Dragon Rush:** bayangan naga nyerbu lurus ke depan |

### Aturan biar adil
- Senjata yang bisa dibeli juga harus bisa didapet lewat main (drop, crafting, quest). Beli cuma jalan pintas.
- Senjata beda gaya, bukan cuma lebih kuat. Contoh: pedang naga paling sakit tapi paling lambat, Spirit Sword lemah tapi cepat dan bisa ngontrol musuh.
- Skill makan qi dan punya cooldown, angka diatur pas tes combat (prototype P1).
- Logika damage dan cooldown jalan di server, efeknya di client.

## Tingkatan senjata (tambahan Will, 20 Okt 2026)

Dua lapis: **grade** (kelas bawaan senjata) dan **tempa** (level upgrade). Dua-duanya ngubah kekuatan, bukan cuma tampilan.

### Grade (nama in-game bahasa Inggris)
| Grade | Warna nama | Senjata sekarang | Bonus dasar | Efek visual |
|---|---|---|---|---|
| Mortal | Abu-abu | Iron Dao | Statistik dasar | Tanpa efek |
| Spirit | Biru | Spirit Sword | +10% statistik, 1 pasif | Efek diam tipis |
| Earth | Hijau | Lotus Jade Jian | +20%, pasif + 2 skill | Efek diam + jejak tebasan elemen |
| Heaven | Ungu | Dragon Jade Blade | +35%, pasif + 2 skill lebih kuat | Efek penuh + aura kecil di pemain |
| Immortal | Emas | Sky Sword | +50%, pasif + 2 skill + ultimate khusus | Efek penuh + aura + efek pas dicabut paling heboh |

### Tempa (+0 sampai +10)
- Tiap level nambah damage sedikit (misal +3% per level). Bahannya dari main: bijih spirit dari monster, batu qi dari boss.
- Level +5 dan +10 buka bonus khusus: +5 ngurangin cooldown skill, +10 nambah efek ke skill (misal Frost Thrust jadi bekuin musuh di sekitar).
- Efek visual ikut naik: +5 efek diam lebih terang, +10 dapet aura elemen di badan pemain. Jadi orang lain bisa lihat senjata lu udah ditempa tinggi.
- Gagal tempa nggak bikin senjata rusak atau turun level (biar nggak bikin frustasi dan nggak kena aturan Roblox soal item acak berbayar).

### Yang perlu diputusin Will
1. Urutan grade di atas setuju atau mau dituker (misal pedang naga di atas Sky Sword).
2. Tempa pakai bahan dari main doang, atau boleh juga dipercepat pakai Robux (misal beli bahan, tetap bisa didapet lewat main).
3. Setelah diputusin, sistem grade dan tempa dicatat ke bagian "Keputusan terbaru" di dokumen 00 dan GDD.

## Ultimate per pedang (keputusan Will, 20 Okt 2026)

Galaxy Severing Blade disimpan buat Dunia Galaxy nanti. Tiap pedang sekarang punya ultimate sendiri di tombol G (usulan, nunggu nilai Will):

| Senjata | Ultimate | Isi |
|---|---|---|
| Iron Dao | Tidak ada | Senjata awal |
| Spirit Sword | **Nine Clouds Thunder** | Pemain naik ke awan, sembilan petir nyamber berurutan ke musuh di sekitar |
| Lotus Jade Jian | **Thousand Petal Bloom** | Teratai raksasa mekar di bawah pemain, kelopaknya nyerang musuh dan nyembuhin kawan di dalamnya |
| Sky Sword | **Frozen Heaven Severance** | Langit jadi beku, tebasan es raksasa membelah area, musuh yang kena beku lalu pecah |
| Dragon Jade Blade | **Jade Dragon Descends** | Naga giok raksasa keluar dari pedang, ngelilingin pemain, lalu nerjang ke depan |

## Tiga dunia (keputusan Will, 20 Okt 2026)
1. **Dunia Bawah:** yang sekarang lagi dibikin.
2. **Dunia Atas:** nanti.
3. **Dunia Galaxy:** paling akhir. Galaxy Severing Blade dan tampilan langit luar angkasa disimpan buat dunia ini.

## Ink Brush: senjata pilot (keputusan Will 5 Nov 2026, update 10 Nov)

Ink Brush dikerjain sampai beres duluan sebagai senjata uji coba, biar cara bikin satu senjata lengkap kebukti dulu sebelum senjata lain.

- **Elemen:** tinta. Dunia berubah jadi lukisan tinta (abu-abu, hitam, kertas), terus jadi merah neraka pas klimaks.
- **Ultimate (tombol G, dulu T): Hundred Demons Scroll.** Gantiin Ink Dragon. Script lama diarsip di `ServerStorage._ArsipInkDragon_20261105`, naga tintanya dipakai lagi di shot 5. Referensi: Z9 di 10 Katalog Referensi.
- **Cutscene:** 7,5 detik, 8 shot, ikut shot plan v1 (`assets/InkBrush/cutscene/Shot plan v1.png`). Udah di-OK Will 10 Nov. Tombolnya dipindah dari T ke G (10 Nov, Will), sama kayak ult pedang.
- **Damage di server** (`InkPaintingServer`), kamera dan efek cuma di layar pemain yang make. Ada tombol Skip, dan atribut `UltCutscene = false` matiin kamera cutscene (sama kayak ult pedang).
- **Tekstur:** 17 gambar bikinan sendiri (generator di `assets/InkBrush/vfx/`). Udah di-upload ke akun Roblox Will (10 Nov), daftar ID di `assets/InkBrush/vfx/ASSET_IDS.txt`. Sekarang semua orang di Team Create bisa lihat.
- **Kode:** `luau/ReplicatedStorage/InkPainting/` plus `InkPaintingServer` dan `InkPaintingClient`, di branch `claude/project-thread-9sbx8p` (belum di-merge ke main).
- **Status 10 Nov:** semua shot udah dites di Studio (ronde 5). Tekstur udah di-upload dan ID-nya udah dipasang di place. Polish opsional: api keliatan agak salmon di grading merah.

Urutan shot:
1. Angkat kuas: close-up sejajar mata, ujung kuas ngegantung di depan pipi.
2. Naik: kamera rendah dan lebar, pemain melayang naik, langit berubah jadi badai tinta.
3. Sulur tinta: dari atas belakang bahu, monster di tengah diiket sulur tinta. Pemain kayak pelukis di atas kanvasnya.
4. Goresan: kuas bayangan raksasa jatuh dari atas, satu goresan nyabet sepanjang tanah.
5. Lukisan hidup: naga tinta bangkit dari goresan, pusaran tinta di belakang pemain.
6. Banjir tinta: layar ketutup tinta hitam, dunia abu-abu berubah jadi merah neraka.
7. Mata neraka: mata raksasa kebuka di langit, cakaran merah nyobek langit.
8. Seratus iblis: wajah-wajah iblis di sekitar mata nyerbu turun. Pukulan akhir: api neraka nyala sepanjang goresan, tinta hitam meledak, monster jadi siluet tinta bergaris merah.
