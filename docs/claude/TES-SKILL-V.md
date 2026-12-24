# Tes skill V: bos, musuh besar, HP (24 Des 2026, place versi 805)

Semua dites sendirian di Play Studio, map penuh, laptop will.

## Hasil

| Yang dites | Hasil |
|---|---|
| Elder Wolf (musuh `Heavy`, hutan) | Kamera bersih, musuh kelihatan pas ditebas, beku normal |
| Naga (`DragonGuardian`, bos) | Setengah kecepatan jalan dan balik normal, pemain kebal sampai es pecah. Kameranya bermasalah, lihat bawah |
| `SkillCutIn = false` | Jalan, nggak ada error, semua efek bersih. Kamera biasa jadi di dalam kristal pas domain mekar. Belum ada menu yang bisa nyalain setelan ini |
| HP: simulator Galaxy A06 + `FXQuality` = 1 | Skill jalan, 4 serigala kena semua, efeknya masih bagus. HUD-nya nggak layak, lihat bawah |
| Basic attack 4 pukulan, `FXQuality` = 1, lawan Elder Wolf (layar PC) | Semua masuk (17, 17, 25, 39), efek es tetap kelihatan, 68 fps |
| Sisa efek habis skill | 0 di semua tes yang diukur |
| **Dua pemain** | **BELUM.** Server + 2 client butuh sekitar 9 GB, RAM laptop will (15,6 GB) habis, jadi dihentiin. Cara gampangnya: Team Test bareng temen will |
| HP asli | **BELUM.** Simulator nggak ngukur kecepatan HP asli |

## Dibenerin (`IceLotusServer`, `IceLotusClient`)

1. **Ledakan bloom (34 damage) meleset di Elder Wolf dan bos.** Mereka nggak ikut digeser ke depan, jadi pemain mendarat 16-19 stud di depan mereka, sedangkan radius ledakannya 14. Sekarang mereka kena begitu masuk lingkaran es, sekali aja. Serigala biasa dicek ulang: tetap tiga pukulan, nggak dobel. **Efeknya: total damage ke bos dan Elder Wolf naik dari sekitar 86-94 ke 123-131 per skill.**
2. **Lingkaran merah serangan Slam** masih kelihatan selama adegan. Yang kotak udah disembunyiin dari dulu, yang bulat kelewat.
3. **Garis hitam atas-bawah dan kilat putih** nggak nyampe pinggir layar di HP berponi.

Gerakan, timing, titik mendarat, dan arah kamera nggak diubah.

## Ketemu, belum dikerjain

**HP (wajib buat Rilis 1, urusan UI):**
- Tombol skill lama numpuk di tengah layar dan nutupin pertarungan. Tampilan gulungan cuma buat PC.
- Dash, parry, block, Z, X, C, G nggak punya tombol yang bisa dipencet jari. Yang ada cuma lari, lompat, V, dan ketuk buat nyerang.
- Tombol V cuma 35 px.
- Kartu pilih ras kegedean, nutupin judul "Choose Your Origin".

**Arena naga (nggak masuk Rilis 1):**
- Tumpukan tengkorak di `DragonLair` itu satu mesh 96 x 391 stud, jadi nggak bisa dipudarin sebagian. Batunya nutupin pemain sepanjang domain. Obatnya mesh dipecah per tumpukan (map designer).
- Badan naga 135 stud. Kamera sempat nembus badannya di awal skill, dan cakarnya lewat di depan adegan usapan.
- `Core.ground` nyangkut di rantai gantung (y 17-24), jadi lingkaran peringatan Slam melayang di atas dan pukulannya meleset.
- Kena serangan pas kebal tetap berkurang 1 HP (`damagePlayer` minimal 1).
