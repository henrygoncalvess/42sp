if [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi

[ -s "$HOME/.cargo/env" ] && . "$HOME/.cargo/env"
