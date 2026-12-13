-- Neo-tree (extra do LazyVim): mostra arquivos ocultos e faz preview automático do arquivo sob o cursor.
return {
  "nvim-neo-tree/neo-tree.nvim",
  opts = function(_, opts)
    -- Ocultos (dotfiles e ignorados pelo git) sempre visíveis. `H` ainda alterna.
    opts.filesystem = opts.filesystem or {}
    opts.filesystem.filtered_items = vim.tbl_deep_extend("force", opts.filesystem.filtered_items or {}, {
      visible = true,
      hide_dotfiles = false,
      hide_gitignored = false,
    })

    -- Preview automático na própria área de código (sem janela flutuante): com o cursor num arquivo da árvore,
    -- ele aparece na janela de código; em pasta, ou ao sair da árvore, volta o que estava lá. Enter/l abre de vez.
    vim.api.nvim_create_autocmd("FileType", {
      pattern = "neo-tree",
      group = vim.api.nvim_create_augroup("neotree_auto_preview", { clear = true }),
      callback = function(ev)
        local function preview() return require("neo-tree.sources.common.preview") end

        -- existe uma janela de código (normal, não flutuante, fora da árvore) para mostrar o preview?
        local function has_code_window(tree_win)
          for _, w in ipairs(vim.api.nvim_tabpage_list_wins(0)) do
            if w ~= tree_win and vim.api.nvim_win_get_config(w).relative == ""
              and vim.bo[vim.api.nvim_win_get_buf(w)].filetype ~= "neo-tree" then
              return true
            end
          end
          return false
        end

        local function update()
          local ok, state = pcall(require("neo-tree.sources.manager").get_state, "filesystem")
          if not ok or not state or not state.tree or state.winid ~= vim.api.nvim_get_current_win() then
            return
          end
          local node = state.tree:get_node()
          if node and node.type == "file" and has_code_window(state.winid) then
            -- carrega o arquivo antes do preview (que ignora BufEnter/BufWinEnter): assim ele já ganha filetype,
            -- cor e LSP, e continua com eles depois de aberto de vez com Enter
            local bufnr = vim.fn.bufadd(node.path)
            if not vim.api.nvim_buf_is_loaded(bufnr) then vim.fn.bufload(bufnr) end
            state.config = { use_float = false }
            pcall(preview().show, state)
          elseif preview().is_active() then
            pcall(preview().hide)
          end
        end

        -- nested: o arquivo carregado aqui dispara os autocmds normais (filetype, treesitter, LSP do LazyVim)
        vim.api.nvim_create_autocmd("CursorMoved", { buffer = ev.buf, nested = true, callback = update })
        vim.api.nvim_create_autocmd("BufLeave", {
          buffer = ev.buf,
          callback = function() if preview().is_active() then pcall(preview().hide) end end,
        })
      end,
    })
  end,
}
