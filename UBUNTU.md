# My Modern Ubuntu CLI

## Ubuntu 24.04 LTS + Zsh + Starship + Neovim

This protocol sets up a modern, productive CLI environment on a fresh Ubuntu 24.04 LTS machine. It mirrors the Windows Terminal setup from `README.md`, adapted for Linux with Homebrew as the package manager for latest Rust CLI tools.

**Font**: Install [Cascadia Code NF](https://github.com/microsoft/cascadia-code/releases) (TTF). *(Required for Starship icons).*

---

## Phase 1: System Basics (apt)

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install essentials
sudo apt install -y \
  zsh git curl wget unzip fontconfig build-essential \
  make gcc jq tree htop tmux xclip software-properties-common

# 3. Install Neovim (latest from PPA) + kickstart dependencies
sudo add-apt-repository ppa:neovim-ppa/unstable -y
sudo apt update
sudo apt install -y neovim ripgrep fd-find

# 4. Install VS Code
sudo snap install code --classic

# 5. Install Google Cloud CLI (official Google apt repo)
sudo apt install -y apt-transport-https ca-certificates gnupg
curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg
echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" | sudo tee /etc/apt/sources.list.d/google-cloud-sdk.list
sudo apt update && sudo apt install -y google-cloud-cli

# 6. Set Zsh as default shell
chsh -s $(which zsh)
```

Log out and back in for the shell change to take effect.

---

## Phase 2: Docker & Docker Compose

Docker Engine on native Linux — no VM, no VHDX, no disk bloat. Uses `overlay2` directly on the host filesystem, so `docker system prune` actually frees space.

```bash
# 1. Add Docker's official GPG key and repository
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Signed-By: /etc/apt/keyrings/docker.asc
EOF

# 2. Install Docker Engine + Compose plugin
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 3. Run Docker without sudo
sudo usermod -aG docker $USER

# 4. Verify (after logging out and back in)
docker run hello-world
docker compose version
```

Log out and back in for the group change to take effect.

---

## Phase 3: Homebrew + CLI Tools

Homebrew for Linux is the easiest way to get the latest versions of modern CLI tools without hunting for PPAs.

```bash
# 1. Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Add Homebrew to current session
eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"

# 2. Install the "Rust" Stack
# starship: Prompt | nvim: Editor | modern replacements for ls, cat, cd, grep, find
brew install starship fzf zoxide eza

# chezmoi: dotfiles (Phase 4)
brew install chezmoi

# 3. CLI Apps
# just from brew, not apt: Ubuntu 24.04's apt package is 1.21, too old for justfile modules (1.31+)
brew install bat bottom delta dust just lazygit gh tldr gitleaks

# Terraform (HashiCorp's tap — the homebrew-core formula is frozen at an old version)
brew install hashicorp/tap/terraform
```

Set your git identity for this machine:

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

chezmoi wires `delta` to `git` in Phase 4, through `~/.config/git/config`.

---

## Phase 4: Shell Configuration (Zsh) with chezmoi

chezmoi copies the zsh config, `starship.toml`, `~/.tmux.conf`, the git delta settings, and the Claude Code config from `home/` in this repository. See [README.md](README.md#managed-config-files) for the full list.

```bash
mkdir -p ~/workspace
chezmoi init --source ~/workspace/command-line-setup https://github.com/andfanilo/command-line-setup.git
git -C ~/workspace/command-line-setup config user.email contact@andfanilo.com
chezmoi diff
chezmoi apply
```

`chezmoi apply` adds this loader line to the end of `~/.zshrc`, and keeps the defaults zsh wrote there:

```bash
source "$HOME/.config/zsh/custom.zsh"
```

Keep these points in mind:

- **Remove or comment out** any existing prompt setup in `~/.zshrc` (`promptinit`, `prompt adam1`), because it overrides Starship.
- If `~/.zshrc` still holds the block you pasted before, delete that block and keep only the loader line.
- `custom.zsh` starts Starship last. If an installer such as nvm or bun appends lines to `~/.zshrc` later, move the loader line below them.
- To change the config, edit `home/dot_config/zsh/custom.zsh`, or edit `~/.config/zsh/custom.zsh` and run `chezmoi re-add`.

---
## Phase 5: Neovim

```bash
# 1. Wipe any previous config
rm -rf ~/.config/nvim ~/.local/share/nvim

# 2. Clone Kickstart
git clone https://github.com/nvim-lua/kickstart.nvim.git ~/.config/nvim

# 3. Detach from upstream
rm -rf ~/.config/nvim/.git

# 4. Launch — plugins install automatically on first run
nvim
```

---

## Phase 6: Globally installed CLI Apps

```bash
# Node.js (nvm)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.4/install.sh | bash
source ~/.zshrc
nvm install --lts
nvm use --lts
npm install -g tree-sitter-cli
npm install -g pnpm@latest
npm install --global cf   # Cloudflare CLI

# Runtimes
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://bun.sh/install | bash
brew install go   # brew, not apt: Ubuntu 24.04's golang is 1.22, well behind upstream

# AI / Agentic Coding
curl -fsSL https://chatgpt.com/codex/install.sh | sh
codex --version
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://opencode.ai/install | bash
curl -fsSL https://pi.dev/install.sh | sh
curl -fsSL https://omp.sh/install | sh
curl -fsSL https://antigravity.google/cli/install.sh | bash   # Antigravity CLI (agy), in ~/.local/bin

# Herdr App and the hc CLI
curl -fsSL https://releases.herdr.dev/app/install.sh | sh
herdr-app --version
hc --version

# Agent skills, from herdr-agent-factory: copies them into ~/.claude/skills and links them for Codex and pi
git clone https://github.com/andfanilo/herdr-agent-factory ~/workspace/herdr-agent-factory
node ~/workspace/herdr-agent-factory/skills/factory/scripts/install.ts
```

---

## Phase 7: tmux

chezmoi installs `~/.tmux.conf` from `home/dot_tmux.conf` in Phase 4. The prefix is the default `Ctrl+b`, `|` and `-` split panes, and `prefix r` reloads the config.

---

## Daily Workflow

* **Inside Neovim**: Neo-tree with `Space + e`, Telescope with `Space + sf`
* **In Terminal**: `Ctrl+T` to fuzzy-find files, `Ctrl+R` to search history
* **Navigate**: `cd <partial-name>` — zoxide learns your habits
* **Git**: `lazygit` for a full TUI, `delta` for beautiful diffs
* **System Monitor**: `btm` (Bottom) or `htop`
* **Multiplexer**: `tmux` — persist sessions across SSH disconnects
* **To Update Everything**: `brew upgrade`

## Maintenance

> `unattended-upgrades` runs daily in the background (`/etc/apt/apt.conf.d/50unattended-upgrades`) but only auto-installs from the base release + `-security`/ESM pockets. The `-updates` pocket (non-security bug fixes) is only refreshed in the index, not installed — that still needs a manual `apt upgrade`.
>
> To have `-updates` install automatically too, uncomment its line in `Unattended-Upgrade::Allowed-Origins`:
> ```bash
> sudo sed -i 's|^//\s*"\${distro_id}:\${distro_codename}-updates";|\t"${distro_id}:${distro_codename}-updates";|' /etc/apt/apt.conf.d/50unattended-upgrades
> ```

```bash
# apt (system packages, Neovim PPA, Docker, Google Cloud CLI)
sudo apt update && sudo apt upgrade -y

# snap (VS Code)
sudo snap refresh code

# Homebrew (Phase 3 CLI tools, Go)
brew update && brew upgrade
brew cleanup

# nvm / Node.js
nvm install --lts --reinstall-packages-from=current

# npm globals
npm update -g

# Bun
bun upgrade

# uv
uv self update

# Codex CLI
curl -fsSL https://chatgpt.com/codex/install.sh | sh

# Claude Code
claude update

# OpenCode
curl -fsSL https://opencode.ai/install | bash

# Pi (re-run the installer)
curl -fsSL https://pi.dev/install.sh | sh

# Oh My Pi
curl -fsSL https://omp.sh/install | sh

# Antigravity CLI
agy update

# Zsh plugins
cd ~/.zsh/plugins/zsh-autosuggestions && git pull
cd ~/.zsh/plugins/zsh-syntax-highlighting && git pull
```

