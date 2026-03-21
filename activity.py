"""
activity.py — FifteenPuzzle Sugar Activity
"""
import json
from gettext import gettext as _
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk
from sugar3.activity import activity
from sugar3.activity.widgets import ActivityToolbarButton, StopButton
from sugar3.graphics.toolbarbox import ToolbarBox
from sugar3.graphics.toolbutton import ToolButton
from game import PuzzleWidget


class FifteenPuzzleActivity(activity.Activity):
    def __init__(self, handle):
        super().__init__(handle)

        tb = ToolbarBox()
        ab = ActivityToolbarButton(self)
        tb.toolbar.insert(ab, -1)
        ab.show()

        tb.toolbar.insert(Gtk.SeparatorToolItem(), -1)

        nb = ToolButton("view-refresh")
        nb.set_tooltip(_("New Game"))
        nb.connect("clicked", self._on_new_game)
        tb.toolbar.insert(nb, -1)
        nb.show()

        tb.toolbar.insert(Gtk.SeparatorToolItem(), -1)

        help_btn = ToolButton('dialog-information')
        help_btn.set_tooltip(_('How to Play'))
        help_btn.connect('clicked', lambda *_: self._puzzle.toggle_welcome())
        tb.toolbar.insert(help_btn, -1)
        help_btn.show()

        tb.toolbar.insert(Gtk.SeparatorToolItem(), -1)

        self._move_label = Gtk.Label(label=_("Moves: 0"))
        mi = Gtk.ToolItem()
        mi.add(self._move_label)
        self._move_label.show()
        mi.show()
        tb.toolbar.insert(mi, -1)

        sep = Gtk.SeparatorToolItem()
        sep.props.draw = False
        sep.set_expand(True)
        tb.toolbar.insert(sep, -1)
        sep.show()

        sb = StopButton(self)
        tb.toolbar.insert(sb, -1)
        sb.show()

        tb.show()
        self.set_toolbar_box(tb)

        self._puzzle = PuzzleWidget()
        self._puzzle.on_move = self._on_move
        self._puzzle.on_win = self._on_win
        self._puzzle.show()

        box = Gtk.EventBox()
        box.add(self._puzzle)
        box.show()
        self.set_canvas(box)
        self._puzzle.grab_focus()

    def _on_new_game(self, b):
        self._puzzle.new_game()
        self._move_label.set_text(_("Moves: 0"))

    def _on_move(self, moves):
        self._move_label.set_text(_("Moves: {}").format(moves))

    def _on_win(self):
        m = self._puzzle.moves
        d = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=_("Puzzle Solved!")
        )
        d.format_secondary_text(
            _("Completed in {} move{}.").format(m, "s" if m != 1 else "")
        )
        d.run()
        d.destroy()

    def write_file(self, path):
        json.dump(self._puzzle.get_state(), open(path, "w"))

    def read_file(self, path):
        try:
            self._puzzle.set_state(json.load(open(path)))
        except Exception:
            self._puzzle.new_game()

