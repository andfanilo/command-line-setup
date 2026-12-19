# 🚀 My Modern Windows Terminal

## Windows Terminal Preview + PowerShell 7 + Starship + Neovim

This protocol transitions you from a manual, scattered setup to a modern, Scoop-managed environment. Using Scoop ensures that Neovim, Starship, and all your favorite CLI utilities are always in your `PATH` without hunting for `.exe` files.

**Font**: Install [Cascadia Code NF](https://github.com/microsoft/cascadia-code/releases) (TTF). *(Required for Starship icons).*

---

## 🧱 Phase 1: The Modern Foundation (Scoop)

Open the standard Windows PowerShell (the blue one) and run these to install your core stack.

```powershell
# 1. Install Scoop
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression

# 2. Add Essential Buckets
scoop install git
scoop bucket add extras
scoop install vcredist2022

# 3. Install the "Rust" Stack
# pwsh: PowerShell 7 | starship: Prompt | nvim: Editor | chezmoi: dotfiles
scoop install pwsh starship neovim fzf ripgrep fd zoxide eza chezmoi

# 4. CLI Apps
scoop install 7zip bat bottom delta dust ffmpeg jq less PSFzf
scoop install caddy cloudflared duckdb gh hugo just mkcert terraform tldr
scoop install lazygit ttyd vhs yt-dlp
scoop install main/gitleaks

scoop bucket add stripe https://github.com/stripe/scoop-stripe-cli.git
scoop install stripe

# Terminal Preview
winget install Microsoft.WindowsTerminal.Preview

```

Set your git identity for this machine:

```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

chezmoi wires `delta` to `git` in Phase 2, through `~/.config/git/config`.

---

## 🐚 Phase 2: Shell Configuration (PowerShell 7) with chezmoi

We use **PowerShell 7 (pwsh)** instead of Git Bash because it handles Windows native paths and long file names significantly better for modern CLI tools.

chezmoi copies the PowerShell profile, `starship.toml`, the git delta settings, and the Claude Code config from `home/` in this repository. See [README.md](README.md#managed-config-files) for the full list.

```powershell
chezmoi init --source C:\workspace\command-line-setup https://github.com/andfanilo/command-line-setup.git
git -C C:\workspace\command-line-setup config user.email contact@andfanilo.com
chezmoi diff
chezmoi apply
```

`chezmoi apply` adds this loader line to `$PROFILE`, which OneDrive may have moved out of `$HOME\Documents`:

```powershell
. "$HOME\.config\powershell\profile.ps1"
```

If `$PROFILE` still holds a profile you pasted before, delete that block and keep only the loader line. To change the profile, edit `home/dot_config/powershell/profile.ps1`, or edit `~\.config\powershell\profile.ps1` and run `chezmoi re-add`.

**VS Code:** Change the Integrated Default Profile to Scoop's PowerShell (`pwsh`) in **Settings > Terminal > Default Profile: Windows**.

---

## 🖥️ Phase 3: Host — Windows Terminal Preview

Windows Terminal Preview is installed via `winget` in Phase 1. This section configures it for a clean, high-performance look (the "Ghostty" aesthetic).

### GUI Settings (`Ctrl + ,`)

1. **Startup > Default profile**: Select **PowerShell** (the Scoop-installed one, *not* "Windows PowerShell 5.1").
2. **Profile: PowerShell (Scoop)**:
   * **Command line**: `pwsh.exe -NoLogo`
   * **Font face**: `Cascadia Code NF` (or `Cascadia Code NF Mono`)
   * **Font size**: `12`
   * **Cursor shape**: `Filled box`
3. **Appearance** (under the profile, untested):
   * **Background opacity**: `85%`
   * **Enable Acrylic material**: `On`

### JSON Overrides (the "Ghostty" Look, untested)

Click **Open JSON file** (bottom-left of Settings) and merge these keys into your PowerShell profile object inside the `profiles.list` array:

```json
{
    "padding": "15, 15, 15, 15",
    "scrollbarState": "hidden",
    "useAtlasEngine": true,
    "bellStyle": "none",
    "antialiasingMode": "cleartype",
    "adjustIndistinguishableColors": "indexed"
}
```

> **Tip:** Set `"defaultProfile"` at the top level to your PowerShell profile's `guid` so it launches by default.

---

## 📝 Phase 4: Neovim

Neovim was installed in Phase 1 via Scoop. This section sets up [kickstart.nvim](https://github.com/nvim-lua/kickstart.nvim) — a single-file config that bootstraps LSP, Treesitter, Telescope, and Autocomplete.

### Install Dependencies & Bootstrap

```powershell
# 1. Install build tools (Treesitter needs a C compiler)
scoop install tree-sitter mingw main/gcc

# 2. Wipe any previous config (safe on a fresh machine)
Remove-Item -Recurse -Force $env:LOCALAPPDATA\nvim      -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force $env:LOCALAPPDATA\nvim-data  -ErrorAction SilentlyContinue

# 3. Clone Kickstart into the Neovim config folder
git clone https://github.com/nvim-lua/kickstart.nvim.git $env:LOCALAPPDATA\nvim

# 4. Detach from upstream so you own the config
Remove-Item -Recurse -Force $env:LOCALAPPDATA\nvim\.git

# 5. Launch Neovim — plugins install automatically on first run
nvim
```

### Troubleshooting: Treesitter GCC Errors

If Treesitter parsers fail to compile, force the compiler explicitly:

1. Edit `$env:LOCALAPPDATA\nvim\init.lua` and add the `compilers` line inside the Treesitter config:

   ```lua
   config = function()
         require('nvim-treesitter.install').compilers = { "gcc" } -- Add this
         local parsers = { 'bash', 'c', 'diff', 'html', 'lua', 'luadoc',
                           'markdown', 'markdown_inline', 'query', 'vim', 'vimdoc' }
         -- ... rest of the config
   ```

2. Set the environment variable and relaunch:

   ```powershell
   $env:CC = "gcc"
   nvim
   ```

---

## 📦 Phase 5: Globally installed CLI Apps

```powershell
# Runtimes
irm https://astral.sh/uv/install.ps1 | iex
irm bun.sh/install.ps1 | iex
scoop install go
winget install OpenJS.NodeJS.LTS
scoop install pnpm
npm install --global cf   # Cloudflare CLI

# AI / Agentic Coding
npm install --global @openai/codex@latest
codex --version
irm https://claude.ai/install.ps1 | iex
irm https://pi.dev/install.ps1 | iex
scoop install main/opencode
irm https://omp.sh/install.ps1 | iex
irm https://antigravity.google/cli/install.ps1 | iex   # Antigravity CLI (agy), in %LOCALAPPDATA%\agy\bin

# Agent skills, from herdr-agent-factory: copies them into ~/.claude/skills and links them for Codex and pi
git clone https://github.com/andfanilo/herdr-agent-factory C:\workspace\herdr-agent-factory
node C:\workspace\herdr-agent-factory/skills/factory/scripts/install.ts
```

### Google Cloud CLI (`gcloud`)

Not installed via Scoop — use Google's official installer instead: download `GoogleCloudSDKInstaller.exe` from <https://cloud.google.com/sdk/docs/install#windows>, run it, then open a new terminal and log in:

```powershell
gcloud init
```

---

## 📌 Daily Workflow

* **Inside Neovim**: Use Neo-tree (already in Kickstart) with Space + e.
* **In Terminal**: Use fzf. Press Ctrl + T to find any file and hit Enter to open it.
* **Large Projects**: Use `code .` or `c .` alias to open the current folder in VS Code .
* **To Edit Code**: Type `v` (alias for nvim).
* **To Search/Jump**: Use `cd [folder name]` — zoxide is wired in automatically
* **System Monitor**: Type `btm` to launch Bottom — a Rust-based task manager in your terminal. Replaces `Ctrl+Shift+Esc`.
* **To Update Everything**: Just run `scoop update *`. No installers, no websites.

## Maintenance

```powershell
# Scoop (Phase 1 & 4 tools, Go, pnpm)
scoop update *
scoop cleanup *

# Windows Terminal Preview
winget upgrade Microsoft.WindowsTerminal.Preview

# Node.js
winget upgrade OpenJS.NodeJS.LTS

# uv
uv self update

# Bun
bun upgrade

# Codex CLI
npm install --global @openai/codex@latest

# Claude Code
claude update

# Pi (re-run the installer)
irm https://pi.dev/install.ps1 | iex

# Oh My Pi
irm https://omp.sh/install.ps1 | iex

# Antigravity CLI
agy update

# Google Cloud CLI
gcloud components update

# npm globals
npm update -g
```