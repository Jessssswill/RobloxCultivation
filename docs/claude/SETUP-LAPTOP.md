# Pindahan ke Claude Code di laptop

Folder kerja: `C:\Users\Shen\Project\ROBLOX\QiCultivation` (clone repo ini).

## 1. Tarik paket ini
```powershell
cd C:\Users\Shen\Project\ROBLOX\QiCultivation
git checkout main
git pull
```
Setelah itu ada `CLAUDE.md` di root dan folder `docs/claude/`. Claude Code otomatis baca `CLAUDE.md` tiap mulai sesi di folder ini.

## 2. Pasang yang dibutuhin
1. **Node.js LTS** (buat roblox-ts dan Claude Code): https://nodejs.org. Cek: `node -v`.
2. **Git for Windows** kalau belum ada (Claude Code di Windows butuh Git Bash).
3. **Claude Code**, ikutin cara resmi terbaru di https://docs.claude.com/en/docs/claude-code/setup. Biasanya:
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```
   (atau `npm install -g @anthropic-ai/claude-code`). Terus buka terminal baru, `cd` ke folder project, jalanin `claude`, login pakai akun Claude yang sama.
4. Sekali aja di folder project: `npm install`, terus `npx rbxtsc` buat ngecek compile jalan.

## 3. Sambungin Roblox Studio (MCP)
Roblox sekarang punya **MCP server bawaan di Studio** (yang lama, `studio-rust-mcp-server`, udah nggak dikembangin).
1. Buka Studio, buka place Qi Cultivation.
2. Buka Assistant > Settings (tombol MCP pojok kanan bawah) dan nyalain Studio sebagai MCP server.
3. Daftarin ke Claude Code. Ikutin bagian Claude Code di halaman resmi: https://create.roblox.com/docs/studio/mcp (kalau Studio nampilin perintah `claude mcp add ...`, copas aja itu).
   Kalau masih pakai server lama (`rbx-studio-mcp.exe`), bentuk perintahnya:
   ```powershell
   claude mcp add --transport stdio Roblox_Studio -- "C:\path\ke\rbx-studio-mcp.exe" --stdio
   ```
4. Cek di Claude Code: ketik `/mcp`, harus ada `Roblox_Studio` status connected.
5. Buat upload lewat Open Cloud (nanti, tetap harus izin will): folder sumber harus didaftarin di Studio Assistant Settings > MCP Permissions > "Open Cloud upload directories".

## 4. Sambungin Blender (MCP)
Pakai `mcp-for-blender` (dulu namanya `blender-mcp`, https://github.com/ahujasid/blender-mcp).
1. Install uv: `winget install --id=astral-sh.uv -e`, buka terminal baru.
2. Paling gampang: `uvx mcp-for-blender setup`, pilih Claude Code. Ini juga masang + nyalain addon Blender.
   Manual: `claude mcp add blender uvx mcp-for-blender`, terus install addon-nya di Blender (Edit > Preferences > Add-ons).
3. Buka Blender dulu (addon nyalain servernya), baru mulai sesi `claude`. Cek `/mcp`.
4. Catatan keamanan: addon ini bisa jalanin Python apa aja di Blender. Jangan buka file .blend dari orang asing pas MCP nyala.

## 5. Sesi pertama di Claude Code
Ketik kira-kira: "baca CLAUDE.md sama docs/claude/STATUS-KERJAAN.md, terus lanjutin <nama kerjaan>". Satu kerjaan satu sesi biar hemat.

## Yang nggak ikut pindah
- File besar (FBX, .blend, PNG, video, referensi gambar) masih di Claude project files (Library) di claude.ai. Download yang perlu ke `C:\Users\Shen\Project\ROBLOX\...`, jangan di-commit ke git kecuali kecil.
- Notion hub tetap sumber dokumen buat temen-temen. Claude Code bisa pakai Notion lewat `claude mcp add` (connector Notion) kalau mau.
- Memori Claude project di cloud nggak otomatis sinkron. Catatan baru taruh di `docs/claude/` dan commit.
