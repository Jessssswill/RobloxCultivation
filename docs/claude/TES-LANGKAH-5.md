# Tes langkah 5: 3-5 orang main pedang es lawan serigala

Batas 31 Januari 2027. Lolos kalau mereka main tanpa dijelasin, dan mau main lagi tanpa disuruh.

## Cara nyalain

1. Buka place Qi Cultivation di Studio.
2. Klik `Workspace` di Explorer, terus di Properties cari Attributes dan centang `TestMode`. Bisa juga lewat Command Bar: `workspace:SetAttribute("TestMode", true)`
3. Play. Di Output muncul `[TestMode] ON`.
4. Tiap ganti orang: Stop, terus Play lagi, biar petunjuknya muncul dari awal.
5. **Selesai tes, hilangin centangnya.** Place ini dipakai bareng Yupri, jadi kalau lupa, Play dia juga masuk mode tes.

## Yang dilihat orang yang dites

- Langsung berdiri di hutan pegang Sky Sword, ngadep 3 serigala. Mati = balik ke tempat yang sama.
- Empat baris petunjuk. Tiap baris hilang begitu dilakuin (baris parry baru hilang kalau parry-nya kena).
- Layar origin, senjata lain, gulungan skill, tunggangan, tombol "Back to Hub (test)", dan celeng nggak ada.
- Tombol yang dimatiin: Z X C G H U (jurus lama), T J B M K (tunggangan, armor, terbang, meditasi, gulungan), Y 0 F7 (tombol uji).
- Data nggak dibaca dan nggak disimpan. Semua orang mulai dari Iron Bone Early.

## Cara ngetesnya

- Pakai laptop atau PC, keyboard + mouse. Jangan HP dulu: dash dan parry belum punya tombol sentuh.
- Jangan dijelasin apa-apa. Kalau dia nanya, jawab "coba aja dulu".
- Jangan bilang kapan harus berhenti. Biarin dia berhenti sendiri.
- Habis itu tanya dua hal aja: "tadi bagian mana yang paling enak?" dan "bagian mana yang bikin bingung atau kesel?"

| | Orang 1 | Orang 2 | Orang 3 | Orang 4 | Orang 5 |
|---|---|---|---|---|---|
| Biasa main game action? | | | | | |
| Berapa lama sampai mukul serigala pertama | | | | | |
| Bingung di mana | | | | | |
| Pernah dash buat ngehindar? | | | | | |
| Parry kena? | | | | | |
| Cuma ngandelin V? | | | | | |
| Mati berapa kali | | | | | |
| Main berapa lama sampai berhenti sendiri | | | | | |
| Minta main lagi tanpa disuruh? | | | | | |
| Paling enak | | | | | |
| Paling bikin bingung atau kesel | | | | | |

## Yang perlu diperhatiin

- **V bisa ngabisin 3 serigala sekaligus** (kejadian pas dites 31 Des, jeda V 12 detik). Kalau banyak yang cuma nunggu V, berarti dash dan parry nggak kepakai, dan itu yang harus dibenerin duluan.
- Kalau banyak yang nggak pernah berhasil parry, `TUNE.lock` di `src/server/beast/brain.ts` bisa dinaikin dari 0,22 ke sekitar 0,3 detik.
- Kalau ada yang bilang gelap atau ketutup dahan, itu urusan map: kasih tahu Yupri.

## Isinya di kode

| File | Buat apa |
|---|---|
| `src/server/testMode.server.ts` (Studio: `ServerScriptService.TestMode`) | Tempat mulai, cuma Sky Sword, buang celeng |
| `src/client/testMode.client.ts` (Studio: `StarterPlayerScripts.TestModeClient`) | Petunjuk, tombol dan layar yang dimatiin, kamera habis mati |
| `CombatCore.load` | Origin langsung Mortal, data nggak dibaca dan nggak disimpan |

Semua perubahannya cuma hidup selama Play. Map dan StarterPack aslinya nggak keubah.

**Dites di Play 31 Des 2026 (versi 947).** Nyala: 14 tombol mati semua, empat petunjuk hilang sesuai urutan, parry dan skill V jalan, 3 kali mati 3 kali balik ngadep serigala. Mati: layar origin, 6 senjata, hub, celeng, dan tombol balik kayak biasa. Belum dites: orang beneran, dua pemain sekaligus.
