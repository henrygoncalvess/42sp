-- Tema do nvim montado com as cores do kitty (~/.config/kitty/kitty.conf: background, foreground, color0..15),
-- para o nvim ter as mesmas cores do terminal. Aplicado por `:colorscheme kitty` (colors/kitty.lua); se o
-- kitty.conf não existir ou não tiver as cores, cai no tokyonight.
local M = {}

local function read_kitty(path, colors, depth)
  local f = io.open(path, "r")
  if not f then return end
  local dir = vim.fs.dirname(path)
  for line in f:lines() do
    local key, val = line:match("^%s*(%S+)%s+(.-)%s*$")
    if key == "include" and depth < 5 then
      local inc = vim.fn.expand(val)
      if inc:sub(1, 1) ~= "/" then inc = dir .. "/" .. inc end
      read_kitty(inc, colors, depth + 1)
    elseif key and val and val:match("^#%x%x%x%x%x%x$") then
      colors[key] = val:lower()
    end
  end
  f:close()
end

-- mistura duas cores hex (t = 0 -> a, 1 -> b)
local function blend(a, b, t)
  local function ch(c, i) return tonumber(c:sub(i, i + 1), 16) end
  local out = "#"
  for i = 2, 6, 2 do
    out = out .. string.format("%02x", math.floor(ch(a, i) * (1 - t) + ch(b, i) * t + 0.5))
  end
  return out
end

function M.palette()
  local c = {}
  read_kitty(vim.fn.expand("~/.config/kitty/kitty.conf"), c, 0)
  local bg, fg = c.background, c.foreground
  if not (bg and fg and c.color1 and c.color2 and c.color4) then return nil end
  local function col(n, fallback) return c["color" .. n] or fallback end
  local comment = col(8, blend(bg, fg, 0.45))
  return {
    base00 = bg,                         -- fundo
    base01 = blend(bg, fg, 0.07),        -- linha atual, statusline, menus
    base02 = blend(bg, fg, 0.16),        -- seleção
    base03 = comment,                    -- comentários, números de linha
    base04 = blend(comment, fg, 0.5),    -- texto secundário
    base05 = fg,                         -- texto
    base06 = col(7, fg),
    base07 = col(15, fg),
    base08 = col(1),                     -- vermelho: variáveis, erros
    base09 = col(9, col(1)),             -- números, constantes
    base0A = col(3),                     -- amarelo: tipos
    base0B = col(2),                     -- verde: strings
    base0C = col(6),                     -- ciano
    base0D = col(4),                     -- azul: funções
    base0E = col(5),                     -- magenta: palavras-chave
    base0F = col(13, col(5)),
  }
end

function M.apply()
  local palette = M.palette()
  local ok, base16 = pcall(require, "mini.base16")
  if not (palette and ok) then
    vim.cmd.colorscheme("tokyonight")
    return
  end
  vim.cmd("highlight clear")
  vim.g.colors_name = "kitty"
  base16.setup({ palette = palette, use_cterm = true })
  vim.g.colors_name = "kitty"
  -- fundo transparente: o kitty usa background_opacity, então o nvim deixa aparecer o fundo dele
  local transparency = vim.fn.stdpath("config") .. "/plugin/after/transparency.lua"
  if vim.fn.filereadable(transparency) == 1 then vim.cmd.source(transparency) end
end

return M
