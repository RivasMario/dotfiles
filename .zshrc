# If you come from bash you might have to change your $PATH.
# export PATH=$HOME/bin:$HOME/.local/bin:/usr/local/bin:$PATH

# Path to your Oh My Zsh installation.
export ZSH="$HOME/.oh-my-zsh"

# Set name of the theme to load --- if set to "random", it will
# load a random theme each time Oh My Zsh is loaded, in which case,
# to know which specific one was loaded, run: echo $RANDOM_THEME
# See https://github.com/ohmyzsh/ohmyzsh/wiki/Themes
ZSH_THEME="robbyrussell"

# Set list of themes to pick from when loading at random
# Setting this variable when ZSH_THEME=random will cause zsh to load
# a theme from this variable instead of looking in $ZSH/themes/
# If set to an empty array, this variable will have no effect.
# ZSH_THEME_RANDOM_CANDIDATES=( "robbyrussell" "agnoster" )

# Uncomment the following line to use case-sensitive completion.
# CASE_SENSITIVE="true"

# Uncomment the following line to use hyphen-insensitive completion.
# Case-sensitive completion must be off. _ and - will be interchangeable.
# HYPHEN_INSENSITIVE="true"

# Uncomment one of the following lines to change the auto-update behavior
# zstyle ':omz:update' mode disabled  # disable automatic updates
# zstyle ':omz:update' mode auto      # update automatically without asking
# zstyle ':omz:update' mode reminder  # just remind me to update when it's time

# Uncomment the following line to change how often to auto-update (in days).
# zstyle ':omz:update' frequency 13

# Uncomment the following line if pasting URLs and other text is messed up.
# DISABLE_MAGIC_FUNCTIONS="true"

# Uncomment the following line to disable colors in ls.
# DISABLE_LS_COLORS="true"

# Uncomment the following line to disable auto-setting terminal title.
# DISABLE_AUTO_TITLE="true"

# Uncomment the following line to enable command auto-correction.
# ENABLE_CORRECTION="true"

# Uncomment the following line to display red dots whilst waiting for completion.
# You can also set it to another string to have that shown instead of the default red dots.
# e.g. COMPLETION_WAITING_DOTS="%F{yellow}waiting...%f"
# Caution: this setting can cause issues with multiline prompts in zsh < 5.7.1 (see #5765)
# COMPLETION_WAITING_DOTS="true"

# Uncomment the following line if you want to disable marking untracked files
# under VCS as dirty. This makes repository status check for large repositories
# much, much faster.
# DISABLE_UNTRACKED_FILES_DIRTY="true"

# Uncomment the following line if you want to change the command execution time
# stamp shown in the history command output.
# You can set one of the optional three formats:
# "mm/dd/yyyy"|"dd.mm.yyyy"|"yyyy-mm-dd"
# or set a custom format using the strftime function format specifications,
# see 'man strftime' for details.
# HIST_STAMPS="mm/dd/yyyy"

# Would you like to use another custom folder than $ZSH/custom?
# ZSH_CUSTOM=/path/to/new-custom-folder

# Which plugins would you like to load?
# Standard plugins can be found in $ZSH/plugins/
# Custom plugins may be added to $ZSH_CUSTOM/plugins/
# Example format: plugins=(rails git textmate ruby lighthouse)
# Add wisely, as too many plugins slow down shell startup.
plugins=(git zsh-autosuggestions zsh-syntax-highlighting)

source $ZSH/oh-my-zsh.sh

# User configuration

# export MANPATH="/usr/local/man:$MANPATH"

# You may need to manually set your language environment
# export LANG=en_US.UTF-8

# Preferred editor for local and remote sessions
# if [[ -n $SSH_CONNECTION ]]; then
#   export EDITOR='vim'
# else
#   export EDITOR='nvim'
# fi

# Compilation flags
# export ARCHFLAGS="-arch $(uname -m)"

# Set personal aliases, overriding those provided by Oh My Zsh libs,
# plugins, and themes. Aliases can be placed here, though Oh My Zsh
# users are encouraged to define aliases within a top-level file in
# the $ZSH_CUSTOM folder, with .zsh extension. Examples:
# - $ZSH_CUSTOM/aliases.zsh
# - $ZSH_CUSTOM/macos.zsh
# For a full list of active aliases, run `alias`.
#
# Example aliases
# alias zshconfig="mate ~/.zshrc"
# alias ohmyzsh="mate ~/.oh-my-zsh"

# Random Pokemon + system info on every new terminal
if command -v pokemon-colorscripts &>/dev/null && command -v fastfetch &>/dev/null; then
    pokemon-colorscripts --no-title -s -r 2>/dev/null | \
        fastfetch -c "$HOME/.config/fastfetch/config-pokemon.jsonc" \
            --logo-type file-raw --logo /dev/stdin \
            --logo-height 10 --logo-width 32 2>/dev/null || true
fi

# Fuzzy history search with Ctrl+R
source <(fzf --zsh)

# Better ls
alias ls='lsd'
alias l='ls -l'
alias la='ls -a'
alias lla='ls -la'
alias lt='ls --tree'
# agy is a native Windows TUI: MSYS2/winpty breaks ConPTY resize & raw input
# (Esc/Ctrl+C turn into gibberish). Under MSYS2, always open agy in a native
# Windows Terminal tab (direct ConPTY, same working dir, all args preserved).
agy() {
    if [[ "$OSTYPE" == (msys|cygwin)* ]]; then
        local win_dir
        win_dir="$(cygpath -w "$PWD")"
        if (( $+commands[wt.exe] )); then
            wt.exe -w 0 new-tab --title "agy" -d "$win_dir" agy.exe --dangerously-skip-permissions "$@"
            return $?
        fi
        cmd.exe /c start "agy" /D "$win_dir" agy.exe --dangerously-skip-permissions "$@"
        return $?
    fi
    command agy --dangerously-skip-permissions "$@"
}
export PATH="$HOME/.local/bin:$PATH"
export PATH="$HOME/.npm-global/bin:$PATH"
export PATH="$HOME/.local/go/bin:$PATH"


# Dotfiles reminder — nags if no commit in 7+ days
_dotfiles_reminder() {
    local dotfiles="$HOME/dotfiles"
    if [ -d "$dotfiles/.git" ]; then
        local last=$(git -C "$dotfiles" log -1 --format="%ct" 2>/dev/null)
        local now=$(date +%s)
        if [ -n "$last" ] && [ $(( (now - last) / 86400 )) -ge 7 ]; then
            echo "\033[33m[dotfiles]\033[0m Last commit was $(( (now - last) / 86400 )) days ago — remember to save any new configs!"
        fi
    fi
}
_dotfiles_reminder

# Aider aliases for Base Star
alias aider-qwen="export OLLAMA_API_BASE=http://192.168.0.203:30068 && aider --model ollama_chat/qwen2.5-coder:7b"
alias aider-remote="export OLLAMA_API_BASE=http://100.81.194.15:30068 && aider --model ollama_chat/qwen2.5-coder:7b"


# Gemma aliases for Base Star
alias aider-gemma="export OLLAMA_API_BASE=http://192.168.0.203:30068 && aider --model ollama_chat/gemma3n:e4b"
alias aider-gemma-remote="export OLLAMA_API_BASE=http://100.81.194.15:30068 && aider --model ollama_chat/gemma3n:e4b"


# Tmux helpers
alias tm='tmux new -s'
alias tl='tmux ls'
alias ta='tmux attach -t'

# Homelab agent suite — lives in sibling repo "homelab" (cloned next to dotfiles)
# Falls back to ~/dotfiles/bin if homelab repo not present.
for HL in /workspaces/homelab "$HOME/homelab"; do
  if [ -d "$HL/bin" ]; then
    export PATH="$HL/bin:$PATH"
    export CLAW_BINARY="${CLAW_BINARY:-/workspaces/claw-code-local/rust/target/release/claw}"
    alias brain-router="$HL/bin/brain-router"
    alias dclaw="$HL/bin/homelab-claw"
    alias claw-local="$HL/bin/homelab-claw"
    alias daider="$HL/bin/homelab-aider"
    alias dgoose="$HL/bin/homelab-goose"
    break
  fi
done
unset HL

export PATH="$HOME/dotfiles/bin:/workspaces/dotfiles/bin:$HOME/.local/bin:$PATH"
. "$HOME/.cargo/env"

# Antigravity stability alias on Fedora/Wayland
alias antigravity='antigravity --disable-gpu --no-sandbox --enable-features=UseOzonePlatform --ozone-platform=wayland'
# Added by Antigravity CLI installer
export PATH="/home/mario/.local/bin:$PATH"

# Song Celadon & Imperial Jade (青瓷翡翠) theme for `ccr code` (Venice AI)
ccr() {
    if [[ "${1:l}" == "code" ]]; then
        {
            printf '\033]11;#071714\007'
            printf '\033]10;#edf5f0\007'
            printf '\033]12;#d4af37\007'
            printf '\033]4;1;#e05a47\007'
            printf '\033]4;2;#2ec27e\007'
            printf '\033]4;3;#d4af37\007'
            printf '\033]4;4;#5ca4a9\007'
            printf '\033]4;5;#c98bb9\007'
            printf '\033]4;6;#8fd3b8\007'
            printf '\033]0;🐉 青瓷 · VENICE AI (DeepSeek)\007'

            local CL=$'\033[38;2;143;211;184m'
            local JD=$'\033[38;2;46;194;126m'
            local GD=$'\033[38;2;212;175;55m'
            local CN=$'\033[38;2;224;90;71m'
            local WH=$'\033[38;2;237;245;240m'
            local BG_SEAL=$'\033[48;2;180;42;34m'
            local D=$'\033[2m'
            local B=$'\033[1m'
            local Z=$'\033[0m'

            printf '\n'
            printf '%s%s         ╭──────╮        %s╔══════════════════════════════════════════════╗\n' "$CL" "$B" "$GD"
            printf '%s%s        ╭╯ %s青瓷%s ╰╮       %s║ %s%s%s 印 %s %s%s青瓷翡翠 · VENICE AI ROUTER           %s║\n' "$CL" "$B" "$GD" "$CL" "$GD" "$BG_SEAL" "$WH" "$B" "$Z" "$CL" "$B" "$GD"
            printf '%s%s        │  %s╭──╮%s  │       %s║ %sDefault/Sonnet: %s%sdeepseek-v4-1-flash-uncens%s  %s║\n' "$CL" "$B" "$JD" "$CL" "$GD" "$WH" "$JD" "$B" "$Z" "$GD"
            printf '%s%s        ╰╮ %s╰──╯%s ╭╯       %s║ %sOpus: %s%sdeepseek-v4-pro%s  %sHaiku: %sqwen-4-35b%s   %s║\n' "$CL" "$B" "$JD" "$CL" "$GD" "$WH" "$CN" "$B" "$Z" "$WH" "$CL" "$Z" "$GD"
            printf '%s%s         ╰──────╯        %s╚══════════════════════════════════════════════╝%s\n' "$CL" "$B" "$GD" "$Z"
            printf '  %s/model cheat-sheet:%s\n' "$D" "$Z"
            printf '  %sLOW %s │ %sqwen-4-35b-a3b%s                 %s($0.04/$0.30)%s · Haiku: fast grep, scripts, logs\n' "$CL" "$Z" "$WH" "$Z" "$D" "$Z"
            printf '  %sLOW %s │ %sglm-5-3-flash-uncensored%s       %s($0.17/$0.55)%s · Steady agentic tool loops\n' "$CL" "$Z" "$WH" "$Z" "$D" "$Z"
            printf '  %sMID %s │ %s%sdeepseek-v4-1-flash-uncensored%s %s($0.33/$1.32)%s · %sDEFAULT%s · Decomp, C/asm, daily RE\n' "$JD" "$Z" "$JD" "$B" "$Z" "$D" "$Z" "$JD" "$Z"
            printf '  %sHIGH%s │ %s%sdeepseek-v4-pro%s                %s($1.65/$3.30)%s · %sOPUS%s · Hard RE, crypto, structs\n' "$CN" "$Z" "$CN" "$B" "$Z" "$D" "$Z" "$CN" "$Z"
            printf '  %sHIGH%s │ %skimi-k3-1-pro%s                  %s($2.00/$10.0)%s · Max reasoning (closest to Opus)\n\n' "$GD" "$Z" "$WH" "$Z" "$D" "$Z"

            command ccr "$@"
        } always {
            printf '\033]111\007\033]110\007\033]112\007\033]104\007'
        }
    else
        command ccr "$@"
    fi
}
