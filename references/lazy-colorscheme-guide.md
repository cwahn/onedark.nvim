# lazy.nvim — Colorscheme Plugin Spec Guide

> Sources: https://lazy.folke.io/spec and https://lazy.folke.io/spec/examples

---

## Colorscheme-Specific Spec Fields

| Field       | Type              | Notes for colorschemes                                                                 |
|-------------|-------------------|---------------------------------------------------------------------------------------|
| `[1]`       | `string`          | Short plugin URL e.g. `"folke/tokyonight.nvim"`                                      |
| `lazy`      | `boolean`         | Set to `false` for your main colorscheme — must load at startup                       |
| `priority`  | `number`          | Set to `1000` (high) to ensure colorscheme loads before other start plugins           |
| `config`    | `fun()`           | Apply colorscheme here with `vim.cmd("colorscheme <name>")`                          |
| `opts`      | `table`           | Pass config table; triggers `require(MAIN).setup(opts)` automatically                |
| `init`      | `fun()`           | Always runs at startup; set `vim.g.*` vars if the plugin needs them before loading    |
| `enabled`   | `bool\|fun():bool` | Disable a colorscheme conditionally (e.g. in VSCode / firenvim)                      |
| `cond`      | `bool\|fun():bool` | Like `enabled` but does not uninstall the plugin when false                           |

---

## Canonical Colorscheme Spec Example

```lua
return {
  -- The colorscheme should be available when starting Neovim
  {
    "folke/tokyonight.nvim",
    lazy = false,        -- load during startup; this IS your main colorscheme
    priority = 1000,     -- load before all other start plugins
    config = function()
      -- configure the colorscheme before applying it
      require("tokyonight").setup({
        style = "night",
      })
      -- apply the colorscheme
      vim.cmd("colorscheme tokyonight")
    end,
  },
}
```

---

## Local / Dev Plugin Spec

For developing your own colorscheme locally:

```lua
return {
  {
    dir = "~/path/to/your-colorscheme.nvim",  -- absolute path to local plugin
    -- OR use dev = true with config.dev.path set
    lazy = false,
    priority = 1000,
    config = function()
      vim.cmd("colorscheme your-colorscheme")
    end,
  },
}
```

With `dev = true`:
```lua
-- In lazy.nvim config:
require("lazy").setup(plugins, {
  dev = {
    path = "~/projects",    -- local plugins will be looked up here
  },
})

-- In plugin spec:
{ "your-name/your-colorscheme.nvim", dev = true, lazy = false, priority = 1000 }
```

---

## Plugin File Structure (lazy.lua package spec)

A well-structured colorscheme plugin can include a `lazy.lua` at its root:

```lua
-- lazy.lua (at plugin root) — defines the plugin's own lazy spec
return {
  -- No external dependencies needed for most colorschemes
}
```

---

## Key Notes

- **Always use `priority = 1000`** for colorschemes to guarantee load order.
- **Never use `lazy = true`** on your main colorscheme.
- **Prefer `opts =`** over `config = function()` when the plugin exposes a `setup()` function.
- Use `vim.cmd.colorscheme("name")` (Lua form) or `vim.cmd([[colorscheme name]])` in config.
