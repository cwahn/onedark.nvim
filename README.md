# onedark.nvim

A Neovim colorscheme inspired by OneDark, with neutral gray backgrounds, OKLCH-balanced accents, and comprehensive semantic token support for Rust (rust-analyzer).

## Features

- Neutral, hue-free background/foreground ramps (no blue tint)
- Full [LSP semantic token](https://neovim.io/doc/user/lsp.html#lsp-semantic-highlight) support
- Comprehensive [rust-analyzer](https://rust-analyzer.github.io/) token groups (`lifetime`, `selfKeyword`, `builtinType`, `attributeBracket`, `formatSpecifier`, etc.)
- TreeSitter highlight groups
- Transparent background option
- Plugin integrations: telescope, nvim-cmp, nvim-tree, neo-tree, mini.statusline, avante.nvim, vim-illuminate, indent-blankline, which-key

## Requirements

- Neovim >= 0.9

## Installation

### [lazy.nvim](https://github.com/folke/lazy.nvim)

```lua
{
  "cwahn/onedark.nvim",
  priority = 1000,
  config = function()
    require("onedark").setup({
      -- transparent = true,  -- inherit terminal background
    })
    vim.cmd.colorscheme("onedark")
  end,
}
```

## Configuration

```lua
require("onedark").setup({
  -- Make editor background transparent (inherits terminal background)
  transparent = false,

  -- Toggle italic for comments
  italic_comments = true,

  -- Toggle italic for keywords
  italic_keywords = false,

  -- Override specific highlight groups
  overrides = {
    -- Normal = { bg = "#1e1e1e" },
  },
})
```

## Palette

| Slot | Hex | Role |
|------|-----|------|
| `bg0` | `#1a1a1a` | Darkest background (floats) |
| `bg1` | `#2c2c2c` | Main editor background |
| `bg2` | `#313131` | Cursor line |
| `bg3` | `#383838` | Selection |
| `fg0` | `#636363` | Comments, subtle text |
| `fg1` | `#848484` | Line numbers, inactive |
| `fg2` | `#b2b2b2` | Main foreground |
| `fg3` | `#dadada` | Bright text |
| `red` | `#e06c75` | Variables, tags |
| `orange` | `#d19a66` | Numbers, constants |
| `yellow` | `#e5c07b` | Types, classes |
| `green` | `#98c379` | Strings |
| `cyan` | `#56b6c2` | Support functions |
| `blue` | `#61afef` | Functions, methods |
| `purple` | `#c678dd` | Keywords |

## License

MIT
