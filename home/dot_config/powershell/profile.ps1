$env:EDITOR = "code --wait" 

# --- Prompt ---
Invoke-Expression (&starship init powershell)

# --- PSReadLine ---
Set-PSReadLineOption -PredictionSource HistoryAndPlugin
Set-PSReadLineOption -PredictionViewStyle InlineView
Set-PSReadLineOption -EditMode Windows
Set-PSReadLineOption -BellStyle None
Set-PSReadLineKeyHandler -Key Tab -Function MenuComplete
Set-PSReadLineKeyHandler -Key UpArrow -Function HistorySearchBackward
Set-PSReadLineKeyHandler -Key DownArrow -Function HistorySearchForward
# Herdr sends Ctrl+Left/Right as ESC b / ESC f, which Windows edit mode leaves unbound.
Set-PSReadLineKeyHandler -Chord 'Alt+b' -Function BackwardWord
Set-PSReadLineKeyHandler -Chord 'Alt+f' -Function NextWord

# --- Aliases ---
Set-Alias v nvim
Set-Alias c code
Set-Alias tf terraform

Remove-Item Alias:ls  -ErrorAction SilentlyContinue
Remove-Item Alias:cat -ErrorAction SilentlyContinue
function ls  { eza --icons --group-directories-first @args }
function ll  { eza --icons --group-directories-first -la @args }
function cat { bat --style=plain --paging=never @args 2>$null }

# --- Zoxide (replaces cd) ---
Invoke-Expression (& { (zoxide init powershell --cmd cd | Out-String) })

# --- FZF ---
$env:FZF_DEFAULT_COMMAND = "fd --type f --strip-cwd-prefix --hidden --follow --exclude .git"
$env:FZF_CTRL_T_COMMAND  = $env:FZF_DEFAULT_COMMAND
$env:FZF_CTRL_T_OPTS = "--preview 'bat --color=always --style=numbers --line-range=:500 {} 2>nul || echo [binary file]'"
Import-Module PSFzf
Set-PsFzfOption -PSReadlineChordProvider 'Ctrl+t' -PSReadlineChordReverseHistory 'Ctrl+r'

# --- Cleanup ---
$env:POWERSHELL_UPDATECHECK = 'Off'
