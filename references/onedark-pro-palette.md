# OneDark Pro — Color Palette Reference

> Source: https://github.com/Binaryify/OneDark-Pro
> Version: 3.19.0

---

## Named Color Palette (from `src/themes/themeData.ts`)

These are the semantic color names used throughout the theme engine:

### Classic Variant

| Name           | Hex       | Role / Usage                                      |
|----------------|-----------|---------------------------------------------------|
| `chalky`       | `#e5c07b` | Yellow — types, classes, namespaces, constants    |
| `coral`        | `#e06c75` | Red — variables, tags, errors, headings           |
| `dark`         | `#5c6370` | Dark grey — comments, dimmed elements             |
| `deepRed`      | `#BE5046` | Deep red — PHP embedded, special errors           |
| `error`        | `#f44747` | Bright red — error tokens, illegal                |
| `fountainBlue` | `#56b6c2` | Cyan — operators, support functions, regex        |
| `green`        | `#98c379` | Green — strings, inserted diffs                   |
| `invalid`      | `#ffffff` | White — invalid/broken tokens                     |
| `lightDark`    | `#7f848e` | Medium grey — comments, subtle text               |
| `lightWhite`   | `#abb2bf` | Light grey — foreground text, punctuation         |
| `malibu`       | `#61afef` | Blue — functions, methods, links                  |
| `purple`       | `#c678dd` | Purple — keywords, storage, selectors, operators  |
| `whiskey`      | `#d19a66` | Orange — numbers, constants, attributes, integers |

### Vivid Variant (differences from Classic)

| Name           | Classic   | Vivid     |
|----------------|-----------|-----------|
| `coral`        | `#e06c75` | `#ef596f` |
| `fountainBlue` | `#56b6c2` | `#2bbac5` |
| `green`        | `#98c379` | `#89ca78` |
| `purple`       | `#c678dd` | `#d55fde` |

---

## Editor UI Colors (from `themes/OneDark-Pro.json` → `colors`)

| Token                          | Hex        | Description                         |
|--------------------------------|------------|-------------------------------------|
| `editor.background`            | `#282c34`  | Main editor background              |
| `editor.foreground`            | `#abb2bf`  | Main foreground / normal text       |
| `editor.lineHighlightBackground` | `#2c313c` | Cursor line background             |
| `editor.selectionBackground`   | `#67769660`| Visual selection                    |
| `editorCursor.foreground`      | `#528bff`  | Cursor color                        |
| `activityBar.background`       | `#282c34`  | Activity bar                        |
| `editorGroupHeader.tabsBackground` | `#21252b` | Tab bar background                |
| `sideBar.background`           | `#21252b`  | Sidebar background                  |
| `statusBar.background`         | `#21252b`  | Status bar background               |
| `titleBar.activeBackground`    | `#282c34`  | Title bar                           |
| `editorGroup.background`       | `#181a1f`  | Editor group / "black"              |
| `editorLineNumber.foreground`  | `#495162`  | Line numbers (inactive)             |
| `editorLineNumber.activeForeground` | `#abb2bf` | Active line number               |
| `editorWarning.foreground`     | `#d19a66`  | Warning squiggles                   |
| `editorError.foreground`       | `#c24038`  | Error squiggles                     |
| `editorBracketHighlight.foreground1` | `#d19a66` | Bracket pair 1                 |
| `editorBracketHighlight.foreground2` | `#c678dd` | Bracket pair 2                 |
| `editorBracketHighlight.foreground3` | `#56b6c2` | Bracket pair 3                 |

---

## Terminal ANSI Colors (from `themes/OneDark-Pro.json`)

| ANSI Color      | Normal     | Bright      |
|-----------------|------------|-------------|
| Black           | `#3f4451`  | `#4f5666`   |
| Red             | `#e05561`  | `#ff616e`   |
| Green           | `#8cc265`  | `#a5e075`   |
| Yellow          | `#d18f52`  | `#f0a45d`   |
| Blue            | `#4aa5f0`  | `#4dc4ff`   |
| Cyan            | `#42b3c2`  | `#4cd1e0`   |
| Magenta         | `#c162de`  | `#de73ff`   |
| White           | `#d7dae0`  | `#e6e6e6`   |
| Background      | `#282c34`  | —           |
| Foreground      | `#abb2bf`  | —           |

---

## Diff / Gutter Colors

| Token                                 | Hex       |
|---------------------------------------|-----------|
| `editorGutter.addedBackground`        | `#109868` |
| `editorGutter.deletedBackground`      | `#9A353D` |
| `editorGutter.modifiedBackground`     | `#948B60` |

---

## Darker / Flat / Night Flat Variants

The repo contains 5 theme JSON files in `themes/`:
- `OneDark-Pro.json` — default
- `OneDark-Pro-darker.json` — deeper background
- `OneDark-Pro-flat.json` — flat UI (no sidebar/tab contrast)
- `OneDark-Pro-mix.json` — mixed variant
- `OneDark-Pro-night-flat.json` — darkest night variant

---

## Token-to-Color Mapping Summary

| Syntax Element         | Color Name     | Hex (Classic) |
|------------------------|----------------|---------------|
| Comment                | `lightDark`    | `#7f848e`     |
| String                 | `green`        | `#98c379`     |
| Number / Constant      | `whiskey`      | `#d19a66`     |
| Boolean / Null         | `whiskey`      | `#d19a66`     |
| Keyword / Storage      | `purple`       | `#c678dd`     |
| Function name          | `malibu`       | `#61afef`     |
| Class / Type / Enum    | `chalky`       | `#e5c07b`     |
| Variable               | `coral`        | `#e06c75`     |
| Parameter              | `whiskey`      | `#d19a66`     |
| Operator (arithmetic)  | `fountainBlue` | `#56b6c2`     |
| Punctuation            | `lightWhite`   | `#abb2bf`     |
| Tag (HTML)             | `coral`        | `#e06c75`     |
| Attribute              | `whiskey`      | `#d19a66`     |
| RegExp                 | `fountainBlue` | `#56b6c2`     |
| Error / Invalid        | `error`        | `#f44747`     |
