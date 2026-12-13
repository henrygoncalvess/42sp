-- Sem inlay hints (os "fd:", "buf:", "n:" que o clangd mostrava dentro das chamadas de função).
-- Para ver na hora: <leader>uh liga/desliga.
return {
  "neovim/nvim-lspconfig",
  opts = { inlay_hints = { enabled = false } },
}
