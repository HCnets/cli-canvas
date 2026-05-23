# CLI Canvas

Terminal ASCII art drawing tool. Draw pixel art, patterns, and text art directly in your terminal.

## Quick Start

```bash
python canvas.py                    # Default 60x20 canvas
python canvas.py 80 25              # Custom size
python canvas.py my_art.txt         # Load existing file
python canvas.py 80 25 my_art.txt   # Custom size + load
```

## Controls

| Key | Action |
|-----|--------|
| Arrow keys / hjkl | Move cursor |
| Mouse click | Move cursor / Draw |
| Space | Draw / Set point / Fill |
| d | Draw mode (single point) |
| l | Line mode (start -> end) |
| r | Rectangle mode (corner -> corner) |
| f | Fill mode (flood fill area) |
| t | Text mode (type, Enter to place) |
| e | Erase at cursor |
| c | Clear canvas |
| g | Toggle grid display |
| 1-8 | Select color |
| Tab | Cycle through characters |
| Ctrl+S | Save to .txt file |
| Ctrl+E | Export to .html file |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| q | Quit |

## Drawing Characters

`█ ▓ ▒ ░ ▄ ▀ ■ ● ○ ◆ ◇ ▲ △ - | +`

Press Tab to cycle through them.

## Tools

- **Draw** (d) — Single point drawing, the default mode
- **Line** (l) — Press Space to set start point, move cursor, press Space again to draw line
- **Rectangle** (r) — Press Space to set first corner, move cursor, press Space to draw rectangle
- **Fill** (f) — Press Space to flood fill connected area with current color/char
- **Text** (t) — Type text input, press Enter to place on canvas

## Features

- **Mouse support** — Click to move cursor and draw
- **Grid toggle** (g) — Show/hide grid dots for cleaner view
- **Undo/Redo** — Full history with Ctrl+Z / Ctrl+Y

## Export

- **Ctrl+S** — Save as plain text (.txt)
- **Ctrl+E** — Export as HTML with colors (open in browser to view)

## Colors

1. White
2. Red
3. Green
4. Yellow
5. Blue
6. Magenta
7. Cyan
8. Inverted

## Export

Files are saved as plain text with UTF-8 characters. You can:
- View in any text editor
- Paste into chat/social media
- Include in code comments
- Use as terminal splash screens

## Requirements

- Python 3.6+
- Terminal with Unicode support
- Windows Terminal / iTerm2 / any modern terminal
