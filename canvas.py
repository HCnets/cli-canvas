#!/usr/bin/env python3
"""CLI Canvas - Terminal ASCII Art Drawing Tool"""

import curses
import sys
import os

# Drawing characters
CHARS = ['█', '▓', '▒', '░', '▄', '▀', '■', '●', '○', '◆', '◇', '▲', '△', '-', '|', '+']
DEFAULT_CHAR = '█'

# ANSI Colors
COLORS = [
    (curses.COLOR_WHITE, curses.COLOR_BLACK),    # 0: White
    (curses.COLOR_RED, curses.COLOR_BLACK),      # 1: Red
    (curses.COLOR_GREEN, curses.COLOR_BLACK),    # 2: Green
    (curses.COLOR_YELLOW, curses.COLOR_BLACK),   # 3: Yellow
    (curses.COLOR_BLUE, curses.COLOR_BLACK),     # 4: Blue
    (curses.COLOR_MAGENTA, curses.COLOR_BLACK),  # 5: Magenta
    (curses.COLOR_CYAN, curses.COLOR_BLACK),     # 6: Cyan
    (curses.COLOR_BLACK, curses.COLOR_WHITE),    # 7: Inverted
]


class Canvas:
    def __init__(self, width=60, height=20):
        self.width = width
        self.height = height
        self.grid = [[' ' for _ in range(width)] for _ in range(height)]
        self.colors = [[0 for _ in range(width)] for _ in range(height)]
        self.cursor_x = 0
        self.cursor_y = 0
        self.current_char = DEFAULT_CHAR
        self.current_color = 0
        self.drawing = True  # Drawing mode on by default
        self.history = []  # For undo
        self.redo_stack = []
        self.tool = 'draw'  # draw, line, rect, fill, text
        self.start_x = None  # For line/rect start point
        self.start_y = None
        self.show_grid = True
        self.text_buffer = ""  # For text tool
        self.show_help = True  # Show help on startup

    def save_state(self):
        """Save current state for undo"""
        import copy
        self.history.append({
            'grid': copy.deepcopy(self.grid),
            'colors': copy.deepcopy(self.colors)
        })
        self.redo_stack.clear()

    def undo(self):
        if self.history:
            import copy
            self.redo_stack.append({
                'grid': copy.deepcopy(self.grid),
                'colors': copy.deepcopy(self.colors)
            })
            state = self.history.pop()
            self.grid = state['grid']
            self.colors = state['colors']

    def redo(self):
        if self.redo_stack:
            import copy
            self.history.append({
                'grid': copy.deepcopy(self.grid),
                'colors': copy.deepcopy(self.colors)
            })
            state = self.redo_stack.pop()
            self.grid = state['grid']
            self.colors = state['colors']

    def draw(self):
        """Draw at current cursor position"""
        if 0 <= self.cursor_y < self.height and 0 <= self.cursor_x < self.width:
            self.save_state()
            self.grid[self.cursor_y][self.cursor_x] = self.current_char
            self.colors[self.cursor_y][self.cursor_x] = self.current_color

    def erase(self):
        """Erase at current cursor position"""
        if 0 <= self.cursor_y < self.height and 0 <= self.cursor_x < self.width:
            self.save_state()
            self.grid[self.cursor_y][self.cursor_x] = ' '
            self.colors[self.cursor_y][self.cursor_x] = 0

    def clear(self):
        """Clear entire canvas"""
        self.save_state()
        self.grid = [[' ' for _ in range(self.width)] for _ in range(self.height)]
        self.colors = [[0 for _ in range(self.width)] for _ in range(self.height)]

    def draw_line(self, x1, y1, x2, y2):
        """Draw line using Bresenham's algorithm"""
        self.save_state()
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy

        while True:
            if 0 <= y1 < self.height and 0 <= x1 < self.width:
                self.grid[y1][x1] = self.current_char
                self.colors[y1][x1] = self.current_color
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy

    def draw_rect(self, x1, y1, x2, y2):
        """Draw rectangle outline"""
        self.save_state()
        # Top and bottom edges
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= y1 < self.height and 0 <= x < self.width:
                self.grid[y1][x] = self.current_char
                self.colors[y1][x] = self.current_color
            if 0 <= y2 < self.height and 0 <= x < self.width:
                self.grid[y2][x] = self.current_char
                self.colors[y2][x] = self.current_color
        # Left and right edges
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= y < self.height and 0 <= x1 < self.width:
                self.grid[y][x1] = self.current_char
                self.colors[y][x1] = self.current_color
            if 0 <= y < self.height and 0 <= x2 < self.width:
                self.grid[y][x2] = self.current_char
                self.colors[y][x2] = self.current_color

    def write_text(self, x, y, text):
        """Write text string at position"""
        self.save_state()
        for i, ch in enumerate(text):
            px = x + i
            if 0 <= y < self.height and 0 <= px < self.width:
                self.grid[y][px] = ch
                self.colors[y][px] = self.current_color

    def flood_fill(self, x, y):
        """Fill connected area with current char and color"""
        if not (0 <= y < self.height and 0 <= x < self.width):
            return
        target_char = self.grid[y][x]
        target_color = self.colors[y][x]
        if target_char == self.current_char and target_color == self.current_color:
            return
        self.save_state()
        stack = [(x, y)]
        while stack:
            cx, cy = stack.pop()
            if not (0 <= cy < self.height and 0 <= cx < self.width):
                continue
            if self.grid[cy][cx] != target_char or self.colors[cy][cx] != target_color:
                continue
            self.grid[cy][cx] = self.current_char
            self.colors[cy][cx] = self.current_color
            stack.extend([(cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)])

    def export_html(self, filename):
        """Export canvas to HTML with colors"""
        color_hex = [
            '#ffffff', '#ff4444', '#44ff44', '#ffff44',
            '#4444ff', '#ff44ff', '#44ffff', '#333333'
        ]
        with open(filename, 'w', encoding='utf-8') as f:
            f.write('<!DOCTYPE html>\n<html><head><meta charset="utf-8">\n')
            f.write('<title>CLI Canvas Export</title>\n')
            f.write('<style>\n')
            f.write('body { background: #1a1a1a; display: flex; justify-content: center; padding: 40px; }\n')
            f.write('pre { font-family: "Courier New", monospace; font-size: 16px; line-height: 1.2; }\n')
            f.write('</style></head><body>\n<pre>\n')
            for y in range(self.height):
                for x in range(self.width):
                    ch = self.grid[y][x]
                    if ch == ' ':
                        f.write(' ')
                    else:
                        c = color_hex[self.colors[y][x]]
                        f.write(f'<span style="color:{c}">{ch}</span>')
                f.write('\n')
            f.write('</pre></body></html>\n')

    def export_text(self, filename):
        """Export canvas to text file"""
        with open(filename, 'w', encoding='utf-8') as f:
            for row in self.grid:
                f.write(''.join(row) + '\n')

    def import_text(self, filename):
        """Import canvas from text file"""
        if not os.path.exists(filename):
            return False
        self.save_state()
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for y, line in enumerate(lines[:self.height]):
            for x, ch in enumerate(line.rstrip('\n')[:self.width]):
                self.grid[y][x] = ch
        return True


def draw_help_overlay(stdscr, canvas):
    """Draw help screen overlay"""
    h, w = stdscr.getmaxyx()
    # Help box dimensions
    box_w = 56
    box_h = 22
    box_x = (w - box_w) // 2
    box_y = (h - box_h) // 2

    # Draw box background
    for y in range(box_h):
        try:
            stdscr.addstr(box_y + y, box_x, ' ' * box_w, curses.A_REVERSE)
        except curses.error:
            pass

    # Draw border
    try:
        stdscr.addstr(box_y, box_x, '┌' + '─' * (box_w - 2) + '┐', curses.A_REVERSE)
        for y in range(1, box_h - 1):
            stdscr.addstr(box_y + y, box_x, '│', curses.A_REVERSE)
            stdscr.addstr(box_y + y, box_x + box_w - 1, '│', curses.A_REVERSE)
        stdscr.addstr(box_y + box_h - 1, box_x, '└' + '─' * (box_w - 2) + '┘', curses.A_REVERSE)
    except curses.error:
        pass

    # Draw content
    lines = [
        ("  CLI Canvas - ASCII Art Editor  ", curses.A_BOLD | curses.A_REVERSE),
        ("", 0),
        ("  操作指南 / How to Use:", curses.A_BOLD),
        ("", 0),
        ("  方向键 / ←↑↓→    移动光标", 0),
        ("  鼠标点击          移动光标", 0),
        ("  空格键            绘制 / 确认", 0),
        ("", 0),
        ("  d  绘制    l  线条    r  矩形", 0),
        ("  f  填充    t  文字    e  擦除", 0),
        ("", 0),
        ("  1-8  切换颜色", 0),
        ("  Tab  切换字符", 0),
        ("  g    显示/隐藏网格", 0),
        ("", 0),
        ("  Ctrl+S  保存   Ctrl+E  导出HTML", 0),
        ("  Ctrl+Z  撤销   Ctrl+Y  重做", 0),
        ("", 0),
        ("  按任意键开始画画...", curses.A_DIM),
    ]

    for i, (line, attr) in enumerate(lines):
        if box_y + 1 + i < box_y + box_h - 1:
            try:
                stdscr.addstr(box_y + 1 + i, box_x + 2, line[:box_w-4], attr | curses.A_REVERSE)
            except curses.error:
                pass

    stdscr.refresh()


def draw_ui(stdscr, canvas, status_msg=""):
    """Render the canvas and UI"""
    stdscr.clear()
    h, w = stdscr.getmaxyx()

    # Check terminal size
    min_w = canvas.width + 4
    min_h = canvas.height + 6
    if w < min_w or h < min_h:
        stdscr.addstr(0, 0, f"Terminal too small! Need {min_w}x{min_h}")
        stdscr.refresh()
        return

    # Title
    title = "CLI Canvas - ASCII Art Editor"
    stdscr.addstr(0, (w - len(title)) // 2, title, curses.A_BOLD)

    # Draw border and canvas
    offset_x = 2
    offset_y = 2

    # Top border
    stdscr.addstr(offset_y - 1, offset_x - 1, '┌' + '─' * canvas.width + '┐')

    for y in range(canvas.height):
        # Left border
        stdscr.addstr(offset_y + y, offset_x - 1, '│')
        # Canvas content
        for x in range(canvas.width):
            ch = canvas.grid[y][x]
            color_idx = canvas.colors[y][x]
            try:
                if ch != ' ':
                    stdscr.addstr(offset_y + y, offset_x + x, ch,
                                  curses.color_pair(color_idx + 1))
                elif canvas.show_grid:
                    stdscr.addstr(offset_y + y, offset_x + x, '·',
                                  curses.color_pair(0) | curses.A_DIM)
                else:
                    stdscr.addstr(offset_y + y, offset_x + x, ' ')
            except curses.error:
                pass
        # Right border
        stdscr.addstr(offset_y + y, offset_x + canvas.width, '│')

    # Bottom border
    stdscr.addstr(offset_y + canvas.height, offset_x - 1,
                  '└' + '─' * canvas.width + '┘')

    # Cursor (highlight current position)
    cx, cy = canvas.cursor_x, canvas.cursor_y
    if 0 <= cy < canvas.height and 0 <= cx < canvas.width:
        ch = canvas.grid[cy][cx] if canvas.grid[cy][cx] != ' ' else '█'
        try:
            stdscr.addstr(offset_y + cy, offset_x + cx, ch,
                          curses.A_REVERSE | curses.A_BLINK)
        except curses.error:
            pass

    # Show start point for line/rect tools
    if canvas.start_x is not None and canvas.start_y is not None:
        sx, sy = canvas.start_x, canvas.start_y
        if 0 <= sy < canvas.height and 0 <= sx < canvas.width:
            try:
                stdscr.addstr(offset_y + sy, offset_x + sx, '◆',
                              curses.color_pair(3) | curses.A_BOLD)
            except curses.error:
                pass

    # Status bar
    tool_name = canvas.tool.upper()
    char_name = canvas.current_char
    grid_str = "Grid:ON" if canvas.show_grid else "Grid:OFF"
    status = f" [{tool_name}] Char: {char_name} | Color: {canvas.current_color} | Pos: ({cx},{cy}) | {grid_str} "
    stdscr.addstr(offset_y + canvas.height + 1, offset_x, status, curses.A_REVERSE)

    # Help
    help_text = " d:Draw l:Line r:Rect f:Fill t:Text e:Erase g:Grid 1-8:Color Tab:Char ^S:Save ^E:HTML ^Z:Undo Mouse:Click q:Quit "
    stdscr.addstr(offset_y + canvas.height + 2, offset_x, help_text, curses.A_DIM)

    # Text mode indicator
    if canvas.tool == 'text':
        text_hint = f" Typing: {canvas.text_buffer}█ (Enter to confirm, Esc to cancel)"
        stdscr.addstr(offset_y + canvas.height + 3, offset_x, text_hint, curses.A_BOLD)

    # Status message
    if status_msg:
        stdscr.addstr(offset_y + canvas.height + 3, offset_x, status_msg, curses.A_BOLD)

    stdscr.refresh()


def main(stdscr):
    # Setup curses
    curses.curs_set(0)
    stdscr.keypad(True)
    stdscr.nodelay(False)

    # Enable mouse
    curses.mousemask(curses.ALL_MOUSE_EVENTS | curses.REPORT_MOUSE_POSITION)
    curses.mouseinterval(0)

    # Init colors
    curses.start_color()
    curses.use_default_colors()
    for i, (fg, bg) in enumerate(COLORS):
        curses.init_pair(i + 1, fg, bg)

    # Parse args
    width, height = 60, 20
    if len(sys.argv) >= 3:
        try:
            width = int(sys.argv[1])
            height = int(sys.argv[2])
        except ValueError:
            pass

    canvas = Canvas(width, height)
    offset_x = 2
    offset_y = 2
    status_msg = "Welcome to CLI Canvas! Press 'h' for help."

    # Load file if provided
    if len(sys.argv) >= 2:
        fname = sys.argv[-1]
        if fname.endswith('.txt') and canvas.import_text(fname):
            status_msg = f"Loaded: {fname}"

    # Show help on startup
    draw_ui(stdscr, canvas, status_msg)
    draw_help_overlay(stdscr, canvas)
    stdscr.getch()  # Wait for any key
    canvas.show_help = False
    status_msg = ""

    while True:
        draw_ui(stdscr, canvas, status_msg)
        status_msg = ""

        key = stdscr.getch()

        # Movement
        if key == curses.KEY_UP or key == ord('k'):
            canvas.cursor_y = max(0, canvas.cursor_y - 1)
        elif key == curses.KEY_DOWN or key == ord('j'):
            canvas.cursor_y = min(canvas.height - 1, canvas.cursor_y + 1)
        elif key == curses.KEY_LEFT or key == ord('h'):
            canvas.cursor_x = max(0, canvas.cursor_x - 1)
        elif key == curses.KEY_RIGHT or key == ord('l'):
            canvas.cursor_x = min(canvas.width - 1, canvas.cursor_x + 1)

        # Draw/Erase
        elif key == ord(' '):
            if canvas.tool == 'draw':
                canvas.draw()
            elif canvas.tool == 'fill':
                canvas.flood_fill(canvas.cursor_x, canvas.cursor_y)
                status_msg = "Area filled!"
            elif canvas.tool in ('line', 'rect'):
                if canvas.start_x is None:
                    canvas.start_x = canvas.cursor_x
                    canvas.start_y = canvas.cursor_y
                    status_msg = f"{canvas.tool.upper()} start set. Move to end point and press Space."
                else:
                    if canvas.tool == 'line':
                        canvas.draw_line(canvas.start_x, canvas.start_y,
                                         canvas.cursor_x, canvas.cursor_y)
                    else:
                        canvas.draw_rect(canvas.start_x, canvas.start_y,
                                         canvas.cursor_x, canvas.cursor_y)
                    canvas.start_x = None
                    canvas.start_y = None
                    status_msg = f"{canvas.tool.upper()} drawn!"
        elif key == ord('e'):
            canvas.erase()

        # Clear
        elif key == ord('c'):
            canvas.clear()
            status_msg = "Canvas cleared"

        # Tool selection
        elif key == ord('d'):
            canvas.tool = 'draw'
            canvas.start_x = None
            canvas.start_y = None
            status_msg = "Tool: Draw"
        elif key == ord('l'):
            canvas.tool = 'line'
            canvas.start_x = None
            canvas.start_y = None
            status_msg = "Tool: Line (Space to set start, move, Space to draw)"
        elif key == ord('r'):
            canvas.tool = 'rect'
            canvas.start_x = None
            canvas.start_y = None
            status_msg = "Tool: Rect (Space to set corner, move, Space to draw)"
        elif key == ord('f'):
            canvas.tool = 'fill'
            canvas.start_x = None
            canvas.start_y = None
            status_msg = "Tool: Fill (Space to fill connected area)"
        elif key == ord('t'):
            canvas.tool = 'text'
            canvas.text_buffer = ""
            status_msg = "Tool: Text (type to input, Enter to place, Esc to cancel)"
        elif key == ord('g'):
            canvas.show_grid = not canvas.show_grid
            status_msg = f"Grid: {'ON' if canvas.show_grid else 'OFF'}"

        # Color selection (1-8)
        elif ord('1') <= key <= ord('8'):
            canvas.current_color = key - ord('1')
            status_msg = f"Color: {canvas.current_color}"

        # Char selection (Tab)
        elif key == ord('\t') or key == 9:
            idx = CHARS.index(canvas.current_char) if canvas.current_char in CHARS else 0
            canvas.current_char = CHARS[(idx + 1) % len(CHARS)]
            status_msg = f"Char: {canvas.current_char}"

        # Save (Ctrl+S)
        elif key == 19:
            filename = "canvas_output.txt"
            canvas.export_text(filename)
            status_msg = f"Saved to {filename}"

        # Export HTML (Ctrl+E)
        elif key == 5:
            filename = "canvas_output.html"
            canvas.export_html(filename)
            status_msg = f"Exported to {filename}"

        # Open (Ctrl+O)
        elif key == 15:
            filename = "canvas_output.txt"
            if canvas.import_text(filename):
                status_msg = f"Loaded {filename}"
            else:
                status_msg = f"File not found: {filename}"

        # Undo/Redo
        elif key == 26:  # Ctrl+Z
            canvas.undo()
            status_msg = "Undo"
        elif key == 25:  # Ctrl+Y
            canvas.redo()
            status_msg = "Redo"

        # Text tool input
        elif canvas.tool == 'text':
            if key == 27:  # Esc - cancel text
                canvas.tool = 'draw'
                canvas.text_buffer = ""
                status_msg = "Text cancelled"
            elif key == 10 or key == 13:  # Enter - confirm text
                if canvas.text_buffer:
                    canvas.write_text(canvas.cursor_x, canvas.cursor_y, canvas.text_buffer)
                    status_msg = f"Text placed: {canvas.text_buffer}"
                canvas.text_buffer = ""
                canvas.tool = 'draw'
            elif key == curses.KEY_BACKSPACE or key == 127:  # Backspace
                canvas.text_buffer = canvas.text_buffer[:-1]
            elif 32 <= key <= 126:  # Printable characters
                canvas.text_buffer += chr(key)

        # Mouse events
        elif key == curses.KEY_MOUSE:
            try:
                _, mx, my, _, bstate = curses.getmouse()
                # Convert screen coords to canvas coords
                cx_pos = mx - offset_x
                cy_pos = my - offset_y
                if 0 <= cx_pos < canvas.width and 0 <= cy_pos < canvas.height:
                    canvas.cursor_x = cx_pos
                    canvas.cursor_y = cy_pos
                    if bstate & curses.BUTTON1_CLICKED:
                        if canvas.tool == 'draw':
                            canvas.draw()
                        elif canvas.tool == 'fill':
                            canvas.flood_fill(cx_pos, cy_pos)
                            status_msg = "Area filled!"
                    elif bstate & curses.BUTTON1_PRESSED:
                        if canvas.tool == 'draw':
                            canvas.draw()
            except curses.error:
                pass

        # Quit
        elif key == ord('q'):
            break

        # Help
        elif key == ord('h') or key == ord('?'):
            draw_help_overlay(stdscr, canvas)
            stdscr.getch()
            status_msg = ""


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] in ('-h', '--help'):
        print("CLI Canvas - Terminal ASCII Art Drawing Tool")
        print()
        print("Usage: python canvas.py [width] [height] [file.txt]")
        print()
        print("Controls:")
        print("  Arrow keys / hjkl  Move cursor")
        print("  Mouse              Click to move/draw")
        print("  Space              Draw / Set point / Fill")
        print("  d                  Draw mode (single point)")
        print("  l                  Line mode (start -> end)")
        print("  r                  Rectangle mode (corner -> corner)")
        print("  f                  Fill mode (flood fill area)")
        print("  t                  Text mode (type, Enter to place)")
        print("  e                  Erase at cursor")
        print("  c                  Clear canvas")
        print("  g                  Toggle grid display")
        print("  1-8                Select color")
        print("  Tab                Cycle through characters")
        print("  Ctrl+S             Save to canvas_output.txt")
        print("  Ctrl+E             Export to canvas_output.html")
        print("  Ctrl+Z / Ctrl+Y    Undo / Redo")
        print("  q                  Quit")
        sys.exit(0)

    curses.wrapper(main)
