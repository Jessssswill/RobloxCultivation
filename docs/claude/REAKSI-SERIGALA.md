# Reaksi serigala pas dipukul (langkah 4)

Keputusan will 24 Des 2026: musuh pertama = serigala hutan (`SpiritWolf`), **reaksinya dulu**, model belakangan. Selesai kalau tiap pukulan combo kelihatan dan kerasa kena, tanpa lihat angka damage.

**Diubah will 27 Des 2026:** reaksi kena pukul biarin standar game Roblox, karena serigala cuma buat farming. Yang dikerjain: **serangan serigala dibikin lebih interaktif dan nggak ngebosenin**. Jadi nggak nunggu klip donghua lagi, dan "Rencana teknis" di bawah (empat reaksi per tebasan) nggak dipakai.

**Status:** belum ada yang dibangun. Usulan serangan lagi nunggu OK will.

## Kondisi sekarang (dibaca dari kode dan place 24 Des, belum diukur di Play)

- Template: `ServerStorage.Monsters.SpiritWolf`, HP 60, kecepatan 18, 7 ekor di map. Tersusun dari balok, sendinya Motor6D: Neck, Hip1-4, Tail.
- **Badan (torso) = `HumanoidRootPart`.** Nggak ada sendi badan, jadi badannya nggak bisa mental, miring, atau gepeng tanpa ikut nggeser posisi aslinya.
- Yang terjadi pas kena (`CombatCore.dealDamage`): kedip putih 0,09 detik, percikan, angka damage, dorongan 6 (pukulan 1-3) atau 55 (pukulan 4). Nggak ada pose kena.
- Dorongan 6 kecil banget dibanding serigala yang lagi lari 18 ke arah pemain, jadi kemungkinan besar nggak kelihatan.
- **Pukulan nggak motong serangan serigala.** Yang bisa motong cuma `StunUntil`, tapi itu munculin tulisan "STUNNED" dan nambah damage 30%, jadi jangan dipakai buat reaksi biasa.
- Pose serigala digerakin server lewat `C0`, jadi telat sesuai ping dan 30 kali per detik.
- Damage combo di realm awal: 15, 15, 15, 35. Serigala hidup di tiga pukulan pertama dan hampir selalu mati di tusukan. Jadi reaksi pukulan 4 = adegan mati. Sekarang matinya cuma kepala miring terus memudar 1,2 detik.
- Makin tinggi realm, damage naik 12% per tingkat, jadi serigala bakal mati sebelum combo selesai. HP perlu ikut diatur nanti.

## Rencana teknis (jalan sesudah klip di-OK)

1. Pisahin badan dari `HumanoidRootPart` di template: root jadi nggak kelihatan, badan jadi part sendiri dengan sendi `Body`. Hitbox dan AI tetap sama.
2. Reaksi jalan di layar pemain (`Motor6D.Transform`), mulai pas `onContact`, biar nggak nunggu server. Pemain lain lihat lewat jalur relay combo yang udah ada.
3. Empat reaksi, arahnya ngikutin tebasan: turun, sabet naik, putar, tusuk (mati).
4. Server: pukulan motong ancang-ancang gigitan sebentar, pakai atribut baru, bukan `StunUntil`. `Heavy` dan bos nggak kena.
5. Musuh ikut berhenti sekejap bareng `SwordCombo.HitStop` yang udah ada di pemain.

Urutan: gerakan, rasa kena, baru efek. Dites di hutan dikerubungin beberapa serigala, dan cek serigala mati di tengah reaksi.

## Bug terkait, belum dibenerin

- **Penanda serangan musuh bisa melayang** (ditemuin sesi lain 24 Des di DragonLair, kodenya udah dicek, belum gua lihat sendiri di Play): `Core.ground` nembak raycast dari 25 stud di atas musuh, jadi atap atau rantai gantung dikira tanah. Akibatnya beda per serangan: `Slam` (ElderWolf, bos) pukulannya meleset karena tingginya ikut dicek (batas 10 stud), sedangkan `Swipe` (serigala biasa) cuma penanda merahnya yang salah tempat. Obatnya di `CombatCore.lua`: mulai raycast dari dekat badan musuh, bukan dari atas.
