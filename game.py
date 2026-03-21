"""
game.py — FifteenPuzzle core logic + GTK3/Cairo rendering.

No Sugar dependency here; activity.py wraps this widget.
"""

import random
import json

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk
import cairo


# ── constants ────────────────────────────────────────────────────────────────

GRID         = 4          # 4×4 board
TILE_PAD     = 6          # px gap between tiles
CORNER_R     = 10         # tile corner radius
BLANK        = 0          # value that represents the empty cell

# colour palette (Sugar-friendly)
BG_COLOR     = (0.13, 0.13, 0.13)   # board background
TILE_COLOR   = (0.25, 0.55, 0.85)   # normal tile
TILE_HOVER   = (0.35, 0.65, 0.95)   # hovered tile
TILE_SOLVED  = (0.20, 0.75, 0.45)   # tile in correct position
TEXT_COLOR   = (1.0,  1.0,  1.0)    # tile number text
BLANK_COLOR  = (0.08, 0.08, 0.08)   # empty slot


# ── helper: solvability check ────────────────────────────────────────────────

def _count_inversions(flat):
    """Return number of inversions in the flat tile list (ignoring 0)."""
    tiles = [t for t in flat if t != BLANK]
    inv = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inv += 1
    return inv


def is_solvable(board):
    """Return True if the board position can reach the goal state."""
    flat = [board[r][c] for r in range(GRID) for c in range(GRID)]
    inversions = _count_inversions(flat)
    # find blank row from bottom (1-indexed)
    blank_row_from_bottom = GRID - next(
        r for r in range(GRID) for c in range(GRID)
        if board[r][c] == BLANK
    )
    if GRID % 2 == 1:          # odd grid: solvable iff even inversions
        return inversions % 2 == 0
    else:                      # even grid: depends on blank row
        if blank_row_from_bottom % 2 == 0:   # blank on even row from bottom
            return inversions % 2 == 1
        else:
            return inversions % 2 == 0


def make_shuffled_board():
    """Return a random, solvable 4×4 board (list of lists)."""
    tiles = list(range(GRID * GRID))   # 0..15
    while True:
        random.shuffle(tiles)
        board = [tiles[r * GRID:(r + 1) * GRID] for r in range(GRID)]
        if is_solvable(board):
            return board


def goal_board():
    """Return the solved board: 1-15 then 0."""
    tiles = list(range(1, GRID * GRID)) + [BLANK]
    return [tiles[r * GRID:(r + 1) * GRID] for r in range(GRID)]


# ── main widget ──────────────────────────────────────────────────────────────

class PuzzleWidget(Gtk.DrawingArea):
    """
    GTK3 DrawingArea that renders and handles the 15-puzzle.

    Signals emitted (via callbacks):
      on_move(moves: int)   — called after every valid tile move
      on_win()              — called when puzzle is solved
    """

    def __init__(self):
        super().__init__()

        self.board  = make_shuffled_board()
        self.moves  = 0
        self._hover = None          # (row, col) of hovered tile
        self._show_welcome = True
        self._close_btn_rect = (0, 0, 0, 0)

        # user-supplied callbacks
        self.on_move = None
        self.on_win  = None

        # GTK wiring
        self.set_can_focus(True)
        self.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK   |
            Gdk.EventMask.POINTER_MOTION_MASK |
            Gdk.EventMask.LEAVE_NOTIFY_MASK   |
            Gdk.EventMask.KEY_PRESS_MASK
        )
        self.connect('draw',               self._on_draw)
        self.connect('button-press-event', self._on_click)
        self.connect('motion-notify-event',self._on_motion)
        self.connect('leave-notify-event', self._on_leave)
        self.connect('key-press-event',    self._on_key)
        self.connect('size-allocate',      lambda *_: self.queue_draw())

    # ── public API ────────────────────────────────────────────────────────────


    def toggle_welcome(self):
        self._show_welcome = not self._show_welcome
        self.queue_draw()

    def _draw_welcome(self, cr, w, h):
        """How-to-play overlay. Dismissed only via the close button."""
        cr.set_source_rgba(0.05, 0.05, 0.12, 0.88)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        def hex_rgb(c):
            return int(c[1:3],16)/255, int(c[3:5],16)/255, int(c[5:7],16)/255

        lines = [
            ('FifteenPuzzle',                                    28, True,  '#76d7a0'),
            ('',                                                   8, False, '#ffffff'),
            ('Arrange tiles 1 to 15 in order.',                  16, False, '#e0e0ff'),
            ('Slide a tile into the blank space to move it.',    16, False, '#e0e0ff'),
            ('Goal: 1 → 15 left-to-right, blank bottom-right.', 16, False, '#e0e0ff'),
            ('',                                                  10, False, '#ffffff'),
            ('Click a tile — or use arrow keys.',                16, False, '#f0c040'),
            ('Green tiles are already in their correct place.',  16, False, '#f0c040'),
            ('',                                                  10, False, '#ffffff'),
            ('New game: press ↺ in the toolbar.',                14, False, '#bdc3c7'),
            ('Press ℹ in the toolbar to reopen this.',          13, False, '#bdc3c7'),
        ]

        # close button
        bw2, bh2, pad = 110, 36, 16
        bx2 = w - bw2 - pad
        by2 = pad
        r = 8
        cr.set_source_rgba(0.85, 0.25, 0.25, 0.90)
        cr.move_to(bx2 + r, by2)
        cr.line_to(bx2 + bw2 - r, by2)
        cr.arc(bx2 + bw2 - r, by2 + r, r, -1.5708, 0)
        cr.line_to(bx2 + bw2, by2 + bh2 - r)
        cr.arc(bx2 + bw2 - r, by2 + bh2 - r, r, 0, 1.5708)
        cr.line_to(bx2 + r, by2 + bh2)
        cr.arc(bx2 + r, by2 + bh2 - r, r, 1.5708, 3.1416)
        cr.line_to(bx2, by2 + r)
        cr.arc(bx2 + r, by2 + r, r, 3.1416, 4.7124)
        cr.close_path()
        cr.fill()
        cr.set_font_size(15)
        cr.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_source_rgb(1, 1, 1)
        lbl = '✕  Close'
        ext = cr.text_extents(lbl)
        cr.move_to(bx2 + (bw2 - ext.width) / 2 - ext.x_bearing,
                   by2 + (bh2 - ext.height) / 2 - ext.y_bearing)
        cr.show_text(lbl)
        self._close_btn_rect = (bx2, by2, bw2, bh2)

        y = h / 2 - 120
        for text, size, bold, colour in lines:
            if not text:
                y += size
                continue
            cr.set_font_size(size)
            cr.select_font_face(
                'Sans',
                cairo.FONT_SLANT_NORMAL,
                cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL,
            )
            cr.set_source_rgb(*hex_rgb(colour))
            ext = cr.text_extents(text)
            cr.move_to(w / 2 - ext.width / 2 - ext.x_bearing, y)
            cr.show_text(text)
            y += size + 8

    def new_game(self):
        """Shuffle and start a fresh game."""
        self.board = make_shuffled_board()
        self.moves = 0
        self._hover = None
        self.queue_draw()

    def get_state(self):
        """Return JSON-serialisable dict for Journal persistence."""
        return {
            'board': self.board,
            'moves': self.moves,
        }

    def set_state(self, state):
        """Restore state from a dict (Journal resume)."""
        self.board = state['board']
        self.moves = state.get('moves', 0)
        self._hover = None
        self.queue_draw()
        if self.on_move:
            self.on_move(self.moves)

    def is_solved(self):
        return self.board == goal_board()

    # ── geometry helpers ──────────────────────────────────────────────────────

    def _tile_size(self):
        w = self.get_allocated_width()
        h = self.get_allocated_height()
        side = min(w, h)
        return (side - TILE_PAD * (GRID + 1)) / GRID

    def _tile_origin(self, row, col):
        """Top-left pixel of tile at (row, col)."""
        ts = self._tile_size()
        w  = self.get_allocated_width()
        h  = self.get_allocated_height()
        side = min(w, h)
        ox = (w - side) / 2 + TILE_PAD
        oy = (h - side) / 2 + TILE_PAD
        x = ox + col * (ts + TILE_PAD)
        y = oy + row * (ts + TILE_PAD)
        return x, y

    def _cell_at_pixel(self, px, py):
        """Return (row, col) for pixel coordinates, or None."""
        ts = self._tile_size()
        for r in range(GRID):
            for c in range(GRID):
                x, y = self._tile_origin(r, c)
                if x <= px <= x + ts and y <= py <= y + ts:
                    return r, c
        return None

    def _blank_pos(self):
        for r in range(GRID):
            for c in range(GRID):
                if self.board[r][c] == BLANK:
                    return r, c

    def _neighbours_of_blank(self):
        br, bc = self._blank_pos()
        neighbours = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = br + dr, bc + dc
            if 0 <= nr < GRID and 0 <= nc < GRID:
                neighbours.append((nr, nc))
        return neighbours

    # ── drawing ───────────────────────────────────────────────────────────────

    def _rounded_rect(self, cr, x, y, w, h, r):
        cr.new_sub_path()
        cr.arc(x + w - r, y + r,     r,  -90 * (3.14159/180),   0)
        cr.arc(x + w - r, y + h - r, r,    0,                  90 * (3.14159/180))
        cr.arc(x + r,     y + h - r, r,   90 * (3.14159/180), 180 * (3.14159/180))
        cr.arc(x + r,     y + r,     r,  180 * (3.14159/180), 270 * (3.14159/180))
        cr.close_path()

    def _on_draw(self, widget, cr):
        w = self.get_allocated_width()
        h = self.get_allocated_height()

        # background
        cr.set_source_rgb(*BG_COLOR)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        ts   = self._tile_size()
        goal = goal_board()
        moveable = self._neighbours_of_blank()

        for r in range(GRID):
            for c in range(GRID):
                val = self.board[r][c]
                x, y = self._tile_origin(r, c)

                if val == BLANK:
                    # draw empty slot
                    cr.set_source_rgb(*BLANK_COLOR)
                    self._rounded_rect(cr, x, y, ts, ts, CORNER_R)
                    cr.fill()
                    continue

                # choose tile colour
                in_place = (val == goal[r][c])
                hovered  = (self._hover == (r, c)) and ((r, c) in moveable)

                if in_place:
                    color = TILE_SOLVED
                elif hovered:
                    color = TILE_HOVER
                else:
                    color = TILE_COLOR

                # tile body
                cr.set_source_rgb(*color)
                self._rounded_rect(cr, x, y, ts, ts, CORNER_R)
                cr.fill()

                # subtle border
                cr.set_source_rgba(0, 0, 0, 0.25)
                cr.set_line_width(1.5)
                self._rounded_rect(cr, x, y, ts, ts, CORNER_R)
                cr.stroke()

                # number text
                font_size = ts * 0.38
                cr.set_font_size(font_size)
                cr.select_font_face(
                    "Sans",
                    cairo.FONT_SLANT_NORMAL,
                    cairo.FONT_WEIGHT_BOLD
                )
                text  = str(val)
                ext   = cr.text_extents(text)
                tx    = x + (ts - ext.width)  / 2 - ext.x_bearing
                ty    = y + (ts - ext.height) / 2 - ext.y_bearing
                cr.set_source_rgb(*TEXT_COLOR)
                cr.move_to(tx, ty)
                cr.show_text(text)

        if self._show_welcome:
            self._draw_welcome(cr, w, h)

    # ── input handling ────────────────────────────────────────────────────────

    def _try_move(self, row, col):
        """Move tile at (row,col) into blank if adjacent."""
        if (row, col) not in self._neighbours_of_blank():
            return
        br, bc = self._blank_pos()
        self.board[br][bc], self.board[row][col] = \
            self.board[row][col], self.board[br][bc]
        self.moves += 1
        self.queue_draw()
        if self.on_move:
            self.on_move(self.moves)
        if self.is_solved() and self.on_win:
            self.on_win()

    def _on_click(self, widget, event):
        self.grab_focus()
        if self._show_welcome:
            bx, by, bw, bh = self._close_btn_rect
            if bx <= event.x <= bx + bw and by <= event.y <= by + bh:
                self._show_welcome = False
                self.queue_draw()
            return
        cell = self._cell_at_pixel(event.x, event.y)
        if cell:
            self._try_move(*cell)

    def _on_motion(self, widget, event):
        cell = self._cell_at_pixel(event.x, event.y)
        if cell != self._hover:
            self._hover = cell
            self.queue_draw()

    def _on_leave(self, widget, event):
        self._hover = None
        self.queue_draw()

    def _on_key(self, widget, event):
        """Arrow keys move the blank (inverse: arrow moves blank, tile comes in)."""
        br, bc = self._blank_pos()
        key = event.keyval
        if   key == Gdk.KEY_Up:    self._try_move(br - 1, bc)
        elif key == Gdk.KEY_Down:  self._try_move(br + 1, bc)
        elif key == Gdk.KEY_Left:  self._try_move(br,     bc - 1)
        elif key == Gdk.KEY_Right: self._try_move(br,     bc + 1)
        