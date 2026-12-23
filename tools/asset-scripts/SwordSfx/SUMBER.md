# Suara basic attack pedang es: cara bikin + sumber

`design.py` meracik 13 suara (daging 1 rekaman utuh, sisanya 10-29 lapis) dari 41 rekaman, tiap bagian (`swing`, `ice12`, `ice34`, `flesh`) di prosesnya sendiri; tambahin nama bagiannya di akhir perintah kalau mau bikin satu aja. `scene.py` bikin adegan Blender-nya: gerakan dan waktu kena dibaca dari `../IceCombo/keys.py` (basic attack v2), hit-stop sama kayak di game, jadi kalau combo berubah tinggal dijalanin ulang. Tiap suara dipasang di (waktu kena - `at` di `bank.json`). `render.py` buat render framenya. `video.py` masang suara ke frame yang udah ada, jadi ganti suara nggak perlu render ulang. `wolf.py` = serigala samsak buat video tes, bukan aset game.

File kerja (di luar repo): `ROBLOX/SFX/ComboEs/` isinya `ComboEs.blend`, video, `suara/` (hasil), `sumber_cc0/` (rekaman yang kepakai).

```
<python Blender> -I design.py ROBLOX/SFX/ComboEs/sumber_cc0 ROBLOX/SFX/ComboEs/suara
blender -b --factory-startup --python scene.py -- <folder suara> <hasil.blend>
blender -b <hasil.blend> --python render.py -- <folder frame> 0 1
blender -b <hasil.blend> --python render.py -- encode <folder frame> <hasil.mp4>
```

## Sumber (semua CC0 kecuali yang ditandain: boleh komersial, tanpa kredit; lisensi dicek di halamannya 23 Des 2026)
| Awalan file | Kumpulan | Pembuat |
|---|---|---|
| sfxmint- | sfxmint.com, dipilih will | SFXMint (suara AI, CC0) |
| swishes__ | opengameart.org/content/swishes-sound-pack | artisticdude |
| rpgpack__ | opengameart.org/content/rpg-sound-pack | artisticdude |
| oga__freeze | opengameart.org/content/freeze-spell-0 | artisticdude |
| sword20__, clash__ | opengameart.org/content/20-sword-sound-effects-attacks-and-clashes | StarNinjas |
| iceshat__ | opengameart.org/content/ice-breakingshattering | IgnasD |
| icespells__ | opengameart.org/content/ice-spells | bart |
| sfx100__ | opengameart.org/content/100-cc0-sfx | rubberduck |
| sfx100v2__ | opengameart.org/content/100-cc0-sfx-2 | rubberduck |
| rpg80__ | opengameart.org/content/80-cc0-rpg-sfx | rubberduck |
| fleshy__ | opengameart.org/content/fleshy-fight-sounds | Will Leamon, **OGA-BY 3.0, bukan CC0: WAJIB dikreditin** |

**Kredit yang wajib tampil di game (halaman kredit atau deskripsi game):** "Additional Sound FX by Will Leamon", lisensi OGA-BY 3.0, https://opengameart.org/content/fleshy-fight-sounds

Yang dibuat kode (bukan rekaman): angin, bass, gema, udara malam.
