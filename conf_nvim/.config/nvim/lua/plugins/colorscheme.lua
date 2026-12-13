-- Cores do nvim = cores do terminal (kitty.conf). Mudou as cores do kitty? `:colorscheme kitty` recarrega.
return {
  { "nvim-mini/mini.base16", lazy = false, priority = 1000 },
  { "LazyVim/LazyVim", opts = { colorscheme = "kitty" } },
}
