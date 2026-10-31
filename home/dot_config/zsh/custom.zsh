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

# ── Prompt (MUST run last: keep the line that sources this file at the end of ~/.zshrc) ──
eval "$(starship init zsh)"
