# Zsh 歷史與補全快取路徑
export HISTFILE="${XDG_STATE_HOME:-$HOME/.local/state}/zsh/history"
export ZSH_COMPDUMP="${XDG_CACHE_HOME:-$HOME/.cache}/zsh/zcompdump-${HOST}-${ZSH_VERSION}"

# 常用工作區快速跳轉
alias cdw='cd ~/dev/work'
alias cdl='cd ~/dev/lab'
alias cdk='cd ~/dev/kb'
alias cdd='cd ~/dev/dotfiles'
alias cdh='cd ~/heavy'
