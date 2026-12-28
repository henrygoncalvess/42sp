#!/usr/bin/env bash
# import_conf.sh — o ÚNICO script de setup do repo nas máquinas da 42 (Ubuntu 22, sem sudo).
#
#  1. Liga as configs do repo no $HOME com symlinks (sem depender do stow):
#       conf_home  -> ~/.face
#       conf_shell -> ~/.zshrc ~/.bashrc ~/.bash_profile
#       conf_posh  -> ~/.config/oh_my_posh_config
#       conf_kitty -> ~/.config/kitty
#       conf_nvim  -> ~/.config/nvim          (idêntico ao nvim do PC de casa)
#       conf_gdb   -> ~/.gdbinit              (gdb mostra as variáveis locais a cada parada)
#     O que já existia no lugar vai para ~/.config-backup/<data>/ (nada é apagado).
#  2. Instala em ~/.local, sem sudo, tudo o que essas configs usam:
#       nvim, ripgrep, fd, lazygit, tree-sitter  (Neovim / LazyVim)
#       oh-my-zsh + plugins, fzf, oh-my-posh     (zsh)
#       kitty + fonte Hasklug Nerd Font          (terminal; a fonte vale também no GNOME Terminal)
#  3. Clipboard Indicator do GNOME (histórico do Ctrl+C na barra), se a sessão for GNOME.
#
# Pode rodar de novo à vontade: refaz os links e atualiza os programas.
# Precisa só do que já existe nas máquinas da 42: git, curl, tar, unzip, zstd, gcc, zsh.
set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="$HOME/.local/bin"
OPT="$HOME/.local/opt"
BACKUP="$HOME/.config-backup/$(date +%Y%m%d-%H%M%S)"

NVIM_VERSION="v0.12.6"                        # mesma versão do PC de casa
TS_VERSION="0.27.2"; TS_BUILD="hc7555a6_0"    # tree-sitter CLI (conda-forge, ver install_treesitter)
GNOME_TERMINAL_FONT="Hasklug Nerd Font Mono 11"
CLIPBOARD_UUID="clipboard-indicator@tudmotu.com"
CLIPBOARD_VERSION="v47"                       # última compatível com o GNOME 42 (Ubuntu 22)

PACKAGES=(conf_home conf_shell conf_posh conf_kitty conf_nvim conf_gdb)

title() { echo -e "\n\033[1;33m- - - $* - - -\033[0m"; }
say()   { echo -e "\033[1;34m→ $*\033[0m"; }
ok()    { echo -e "\033[0;32m✔ $*\033[0m"; }
warn()  { echo -e "\033[1;33m! $*\033[0m"; }
FAILED=()
step() {  # step <descrição> <função>: um passo que falha não derruba os outros
  if ! "$2"; then warn "falhou: $1"; FAILED+=("$1"); fi
}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$BIN" "$OPT" "$HOME/.config"
export PATH="$BIN:$PATH"

for c in git curl tar unzip; do
  command -v "$c" >/dev/null || { echo "Falta '$c' no sistema (precisa de sudo): peça à bocal." >&2; exit 1; }
done

latest_tag() {  # pelo redirect de /releases/latest: a API do GitHub limita a 60 req/h por IP, e o IP da 42 é compartilhado
  local url; url=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "https://github.com/$1/releases/latest") || return 1
  [[ "$url" == */releases/tag/* ]] && echo "${url##*/tag/}"
}

# ───────────────────────────── 1. symlinks ─────────────────────────────
# Mesmo resultado do stow: cada item de topo do pacote vira um link no $HOME; dentro de .config/, cada pasta.
link() {  # link <origem no repo> <destino no $HOME>
  local src="$1" dst="$2"
  if [ -L "$dst" ]; then
    rm -f "$dst"
  elif [ -e "$dst" ]; then
    mkdir -p "$BACKUP"
    mv "$dst" "$BACKUP/"
    warn "$dst já existia: movido para $BACKUP/"
  fi
  ln -s "$src" "$dst"
  echo "  $dst -> $src"
}

link_configs() {
  local pkg entry child
  for pkg in "${PACKAGES[@]}"; do
    [ -d "$REPO_DIR/$pkg" ] || { warn "pacote $pkg não existe no repo"; continue; }
    for entry in "$REPO_DIR/$pkg"/.[!.]* "$REPO_DIR/$pkg"/*; do
      [ -e "$entry" ] || continue
      if [ "$(basename "$entry")" = ".config" ]; then
        for child in "$entry"/*; do
          [ -e "$child" ] && link "$child" "$HOME/.config/$(basename "$child")"
        done
      else
        link "$entry" "$HOME/$(basename "$entry")"
      fi
    done
  done
}

# ───────────────────────────── 2. programas ─────────────────────────────
install_nvim() {
  say "Neovim $NVIM_VERSION"
  curl -fsSL "https://github.com/neovim/neovim/releases/download/$NVIM_VERSION/nvim-linux-x86_64.tar.gz" | tar -xz -C "$tmp" || return 1
  rm -rf "$OPT/nvim" && mv "$tmp/nvim-linux-x86_64" "$OPT/nvim" && ln -sf "$OPT/nvim/bin/nvim" "$BIN/nvim"
}

install_rg() {
  local tag; tag=$(latest_tag BurntSushi/ripgrep) || return 1
  say "ripgrep $tag"
  curl -fsSL "https://github.com/BurntSushi/ripgrep/releases/download/$tag/ripgrep-$tag-x86_64-unknown-linux-musl.tar.gz" \
    | tar -xz -C "$tmp" --wildcards --strip-components=1 '*/rg' && install -m755 "$tmp/rg" "$BIN/rg"
}

install_fd() {
  local tag; tag=$(latest_tag sharkdp/fd) || return 1
  say "fd $tag"
  curl -fsSL "https://github.com/sharkdp/fd/releases/download/$tag/fd-$tag-x86_64-unknown-linux-musl.tar.gz" \
    | tar -xz -C "$tmp" --wildcards --strip-components=1 '*/fd' && install -m755 "$tmp/fd" "$BIN/fd"
}

install_lazygit() {
  local tag; tag=$(latest_tag jesseduffield/lazygit) || return 1
  say "lazygit $tag"
  curl -fsSL "https://github.com/jesseduffield/lazygit/releases/download/$tag/lazygit_${tag#v}_linux_x86_64.tar.gz" \
    | tar -xz -C "$tmp" lazygit && install -m755 "$tmp/lazygit" "$BIN/lazygit"
}

# O nvim-treesitter precisa do CLI >= 0.26.1 para compilar qualquer parser. O binário oficial pede glibc 2.39 e o
# Ubuntu 22 tem 2.35; o build do conda-forge pede só 2.16. O pacote .conda é um zip com um pkg-*.tar.zst dentro.
install_treesitter() {
  say "tree-sitter $TS_VERSION"
  command -v zstd >/dev/null || { warn "sem 'zstd' no sistema: tree-sitter pulado"; return 1; }
  mkdir -p "$tmp/ts"
  curl -fsSL "https://conda.anaconda.org/conda-forge/linux-64/tree-sitter-cli-$TS_VERSION-$TS_BUILD.conda" -o "$tmp/ts/p.conda" \
    && unzip -qo "$tmp/ts/p.conda" -d "$tmp/ts" \
    && tar --zstd -xf "$tmp/ts"/pkg-*.tar.zst -C "$tmp/ts" bin/tree-sitter \
    && install -m755 "$tmp/ts/bin/tree-sitter" "$BIN/tree-sitter"
}

install_fzf() {  # o plugin fzf do oh-my-zsh usa `fzf --zsh` (>= 0.48) quando acha o fzf no PATH
  local tag; tag=$(latest_tag junegunn/fzf) || return 1
  say "fzf $tag"
  curl -fsSL "https://github.com/junegunn/fzf/releases/download/$tag/fzf-${tag#v}-linux_amd64.tar.gz" \
    | tar -xz -C "$tmp" fzf && install -m755 "$tmp/fzf" "$BIN/fzf"
}

install_ohmyzsh() {  # o .zshrc clona sozinho o zsh-autosuggestions e o zsh-syntax-highlighting
  command -v zsh >/dev/null || warn "zsh não está instalado nesta máquina (precisa de sudo): o kitty não vai abrir o shell certo"
  if [ -d "$HOME/.oh-my-zsh/.git" ]; then
    say "oh-my-zsh (atualizando)"
    git -C "$HOME/.oh-my-zsh" pull --quiet --ff-only || true
  else
    say "oh-my-zsh"
    rm -rf "$HOME/.oh-my-zsh"
    git clone --quiet --depth 1 https://github.com/ohmyzsh/ohmyzsh.git "$HOME/.oh-my-zsh"
  fi
}

install_ohmyposh() {
  say "oh-my-posh"
  curl -fsSL "https://github.com/JanDeDobbeleer/oh-my-posh/releases/latest/download/posh-linux-amd64" -o "$tmp/oh-my-posh" \
    && install -m755 "$tmp/oh-my-posh" "$BIN/oh-my-posh"
}

install_kitty() {  # instalador oficial: vai para ~/.local/kitty.app, sem sudo
  say "kitty"
  curl -fsSL https://sw.kovidgoyal.net/kitty/installer.sh | sh /dev/stdin launch=n >/dev/null || return 1
  local app="$HOME/.local/kitty.app" apps="$HOME/.local/share/applications"
  ln -sf "$app/bin/kitty" "$app/bin/kitten" "$BIN/"
  mkdir -p "$apps"
  cp "$app/share/applications/kitty.desktop" "$app/share/applications/kitty-open.desktop" "$apps/"
  sed -i "s|Icon=kitty|Icon=$app/share/icons/hicolor/256x256/apps/kitty.png|g; s|Exec=kitty|Exec=$app/bin/kitty|g" \
    "$apps/kitty.desktop" "$apps/kitty-open.desktop"
}

install_font() {  # fonte do kitty.conf (font_family Hasklug Nerd Font)
  say "fonte Hasklug Nerd Font"
  local dir="$HOME/.local/share/fonts/HasklugNerdFont"
  mkdir -p "$dir"
  curl -fsSL "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/Hasklig.tar.xz" | tar -xJ -C "$dir" || return 1
  # símbolos que a Hasklug não tem (ex.: o ⏵⏵ do Claude Code)
  curl -fsSL "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/NotoSansSymbols2/hinted/ttf/NotoSansSymbols2-Regular.ttf" \
    -o "$dir/NotoSansSymbols2-Regular.ttf" || return 1
  command -v fc-cache >/dev/null && fc-cache -f "$dir" >/dev/null
  return 0
}

font_gnome_terminal() {  # o kitty lê a fonte do kitty.conf; o GNOME Terminal guarda a dele no perfil
  local id; id=$(gsettings get org.gnome.Terminal.ProfilesList default | tr -d "'")
  [ -n "$id" ] || return 1
  say "fonte no GNOME Terminal"
  local profile="org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$id/"
  gsettings set "$profile" use-system-font false && gsettings set "$profile" font "$GNOME_TERMINAL_FONT"
}

# ───────────────────────────── 3. GNOME ─────────────────────────────
install_clipboard() {
  local ext="$HOME/.local/share/gnome-shell/extensions/$CLIPBOARD_UUID"
  say "Clipboard Indicator ($CLIPBOARD_VERSION)"
  mkdir -p "$(dirname "$ext")"
  if [ ! -d "$ext/.git" ]; then
    rm -rf "$ext"
    git clone --quiet https://github.com/Tudmotu/gnome-shell-extension-clipboard-indicator.git "$ext" || return 1
  fi
  git -C "$ext" fetch --tags --quiet && git -C "$ext" checkout --quiet "$CLIPBOARD_VERSION" || return 1
  gnome-extensions enable "$CLIPBOARD_UUID" 2>/dev/null
  if gnome-extensions list --enabled 2>/dev/null | grep -q "$CLIPBOARD_UUID"; then
    ok "extensão ativa (ícone na barra superior, lado direito)"
  elif [ "${XDG_SESSION_TYPE:-}" = "wayland" ]; then
    warn "o GNOME ainda não viu a extensão: faça logout e entre de novo (se não aparecer, rode o script de novo)"
  else
    warn "o GNOME ainda não viu a extensão: Alt+F2, 'r', Enter, e rode o script de novo"
  fi
}

# ───────────────────────────── execução ─────────────────────────────
title "Configs (symlinks)"
link_configs

title "Neovim e dependências"
step "nvim" install_nvim
step "ripgrep" install_rg
step "fd" install_fd
step "lazygit" install_lazygit
step "tree-sitter" install_treesitter

title "Shell"
step "oh-my-zsh" install_ohmyzsh
step "fzf" install_fzf
step "oh-my-posh" install_ohmyposh

title "Terminal"
step "kitty" install_kitty
step "fonte" install_font
if gsettings list-schemas 2>/dev/null | grep -x org.gnome.Terminal.ProfilesList >/dev/null; then
  step "fonte do GNOME Terminal" font_gnome_terminal
fi

if command -v gnome-extensions >/dev/null; then
  title "GNOME"
  step "clipboard indicator" install_clipboard
fi

title "Resumo"
for c in nvim rg fd lazygit tree-sitter fzf oh-my-posh kitty; do
  [ -x "$BIN/$c" ] && printf "  %-12s %s\n" "$c" "$("$BIN/$c" --version 2>&1 | head -1)"
done
if [ ${#FAILED[@]} -gt 0 ]; then
  warn "passos que falharam: ${FAILED[*]} (rode o script de novo; o resto já está aplicado)"
else
  ok "Tudo pronto. Abra um terminal novo (kitty) para usar."
fi
