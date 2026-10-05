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

# 3. CLI Apps
# just from brew, not apt: Ubuntu 24.04's apt package is 1.21, too old for justfile modules (1.31+)
brew install bat bottom delta dust just lazygit gh tldr

# Terraform (HashiCorp's tap — the homebrew-core formula is frozen at an old version)
brew install hashicorp/tap/terraform
```

Wire `delta` to `git`:

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

git config --global core.pager delta
git config --global interactive.diffFilter "delta --color-only"
git config --global delta.navigate true
git config --global delta.side-by-side true
```

---

## Phase 4: Shell Configuration (Zsh)

**Zsh config file:** `~/.zshrc`

> **Note:** Append the following to the end of your existing `~/.zshrc` — don't replace it. Zsh's initial setup may have added `compinit` and other defaults that are fine to keep. However, **remove or comment out** any existing prompt setup (`promptinit`, `prompt adam1`, etc.) as it will override Starship.

```bash
# ── Homebrew ──
eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"

# ── History ──
HISTSIZE=10000
SAVEHIST=10000
HISTFILE=~/.zsh_history
setopt SHARE_HISTORY
setopt HIST_IGNORE_DUPS
setopt HIST_IGNORE_SPACE

# ── Environment ──
export EDITOR="code --wait"
export PATH="$HOME/go/bin:$PATH"   # binaries from `go install`

# ── Aliases ──
alias v="nvim"
alias c="code"
alias ls="eza --icons --group-directories-first"
alias ll="eza --icons --group-directories-first -la"
alias cat="bat --style=plain --paging=never"
alias btm="btm"
alias fd="fdfind"
alias tf="terraform"

# ── Zoxide (replaces cd) ──
eval "$(zoxide init zsh --cmd cd)"

# ── FZF ──
eval "$(fzf --zsh)"
export FZF_DEFAULT_COMMAND="fd --type f --strip-cwd-prefix --hidden --follow --exclude .git"
export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
export FZF_CTRL_T_OPTS="--preview 'bat --color=always --style=numbers --line-range=:500 {} 2>/dev/null || echo [binary file]'"

# ── Zsh Plugins (lightweight, no framework) ──
# Auto-download if missing
ZSH_PLUGIN_DIR="$HOME/.zsh/plugins"
mkdir -p "$ZSH_PLUGIN_DIR"

if [ ! -d "$ZSH_PLUGIN_DIR/zsh-autosuggestions" ]; then
  git clone https://github.com/zsh-users/zsh-autosuggestions "$ZSH_PLUGIN_DIR/zsh-autosuggestions"
fi
if [ ! -d "$ZSH_PLUGIN_DIR/zsh-syntax-highlighting" ]; then
  git clone https://github.com/zsh-users/zsh-syntax-highlighting "$ZSH_PLUGIN_DIR/zsh-syntax-highlighting"
fi

source "$ZSH_PLUGIN_DIR/zsh-autosuggestions/zsh-autosuggestions.zsh"
source "$ZSH_PLUGIN_DIR/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"

# ── Keybindings ──
bindkey '^[[A' history-search-backward
bindkey '^[[B' history-search-forward
bindkey '^I'   menu-complete
bindkey '^H'   backward-kill-word       # Ctrl+Backspace
bindkey '^[[1;5D' backward-word          # Ctrl+Left
bindkey '^[[1;5C' forward-word           # Ctrl+Right

# ── Prompt (MUST be last in .zshrc — move below nvm/bun if they got appended above) ──
eval "$(starship init zsh)"
```

**Starship File:** `~/.config/starship.toml`

```toml
add_newline = true

[character]
success_symbol = "[❯](bold magenta)"
error_symbol = "[❯](bold red)"

[directory]
style = "bold cyan"

[python]
disabled = true
[nodejs]
disabled = true
[rust]
disabled = true
[golang]
disabled = true
[package]
disabled = true
[docker_context]
disabled = true
[gcloud]
disabled = true
[battery]
disabled = true
[username]
disabled = true
[hostname]
disabled = true
```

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

# Runtimes
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://bun.sh/install | bash
brew install go   # brew, not apt: Ubuntu 24.04's golang is 1.22, well behind upstream

# AI / Agentic Coding
curl -fsSL https://claude.ai/install.sh | bash
curl -fsSL https://opencode.ai/install | bash
npm install -g @mariozechner/pi-coding-agent
curl -fsSL https://omp.sh/install | sh
```

---

## Phase 7: tmux

**tmux config file:** `~/.tmux.conf`

```bash
# Modern defaults
set -g default-terminal "tmux-256color"
set -ag terminal-overrides ",xterm-256color:RGB"
set -g mouse on
set -g base-index 1
setw -g pane-base-index 1
set -g renumber-windows on
set -g history-limit 10000
set -s escape-time 0

# Prefix: Ctrl+a (easier than Ctrl+b)
unbind C-b
set -g prefix C-a
bind C-a send-prefix

# Intuitive splits
bind | split-window -h -c "#{pane_current_path}"
bind - split-window -v -c "#{pane_current_path}"

# Vim-style pane navigation
bind h select-pane -L
bind j select-pane -D
bind k select-pane -U
bind l select-pane -R

# Reload config
bind r source-file ~/.tmux.conf \; display "Config reloaded"
```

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

# Claude Code
claude update

# OpenCode
curl -fsSL https://opencode.ai/install | bash

# Oh My Pi
curl -fsSL https://omp.sh/install | sh

# Zsh plugins
cd ~/.zsh/plugins/zsh-autosuggestions && git pull
cd ~/.zsh/plugins/zsh-syntax-highlighting && git pull
```

