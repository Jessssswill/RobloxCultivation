# Postur pegang pedang v3 (2026-12-21)
will: pegangan pedang kaku (toolnone = tangan lurus ke depan, bilah tegak di depan muka). Branch claude/project-thread-da4l6v.
- v3 di luau/StarterPlayerScripts/WeaponLife.client.lua: lengan kanan dipose ABSOLUT (Transform:Lerp(target, hold)), bukan aditif. Idle = tangan di pinggul, bilah naik ke luar (ref K3/K5/P2). Plus stance walk/run/air + BODY aditif (pinggang, leher, lengan kiri) waktu berdiri.
- Sumbu terukur (sendi avatar baru, client): shoulder X+ maju/naik, Z+ lengan keluar; elbow X+ lengan bawah maju; grip offset di RightGripAttachment: dari lengan ke bawah (bilah ke tanah) X+ ngangkat bilah maju terus naik (180 = atas), Y- miring keluar, Z muter.
- Bilah Sky Sword ~6 stud, avatar 5.8: kalau bilah ngarah ke bawah nembus tanah.
- Status: KEPASANG di Studio Edit WeaponLife + disave (v722). idle/walk/run/jump/stop dites (bilah nggak pernah di bawah tanah). Nunggu OK will; berikutnya basic attack (SwordCombo v4).
- Fix: grip base sekarang = RightGripAttachment.CFrame (rebase lama di C0 numpuk putaran -> bilah ke belakang). Grip run/air X 280/290 (bukan -80) biar spring muter bilah lewat atas. CFrame:Lerp ambil jalan pendek, jadi fade (w<1) masih bisa ngayun 280 lewat -80.
- Test rig: lantai Slate client-only di (2400,500,-300), Humanoid:MoveTo (Humanoid:Move ketimpa ControlModule), ChangeState(Jumping), kamera BindToRenderStep; probe _G.SwordDir().
- 2026-12-22: WeaponLife di Studio Edit 19743 byte, nggak cocok sama versi git mana pun dan headernya masih stance lama (blade up-forward). Jangan ditimpa sebelum dibackup. WeaponLife juga mati selama SwordAttacking, jadi postur ini nggak kepakai waktu skill.
