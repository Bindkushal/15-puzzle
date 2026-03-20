# 🔢 FifteenPuzzle — Sugar Activity

A classic **15-puzzle sliding-tile game** built for the [Sugar Learning Platform](https://sugarlabs.org).

Arrange 15 numbered tiles in order by sliding them into the blank space — simple to learn, satisfying to master!

---

## 🎮 How to Play

- The board is a **4×4 grid** with tiles numbered **1–15** and one blank space
- **Slide** a tile adjacent to the blank to move it in
- Goal: arrange tiles **1 → 15** left-to-right, top-to-bottom, with the **blank in the bottom-right corner**
- Tiles glow **green** when they reach their correct position
- Try to solve it in as **few moves as possible**!

### Controls

| Action | Input |
|---|---|
| Move a tile | Click it |
| Move with keyboard | Arrow keys (↑ ↓ ← →) |
| New game | Click ↺ in toolbar |
| Fullscreen | F11 or Sugar handles it |

---

## 📁 File Structure

```
FifteenPuzzle.activity/
├── activity/
│   ├── activity.info              ← Sugar bundle metadata
│   └── activity-fifteenpuzzle.svg ← Sugar home screen icon
├── activity.py                    ← Sugar Activity (toolbar, Journal, win dialog)
├── game.py                        ← GTK3/Cairo puzzle logic (no Sugar dependency)
├── setup.py                       ← Sugar bundle builder
├── po/
│   └── POTFILES                   ← i18n translation source list
└── README.md
```

### Key design decision
`game.py` has **zero Sugar imports** — it is a pure GTK3/Cairo widget.
`activity.py` wraps it with Sugar's toolbar, Journal persistence, and session handling.
This separation makes the game easy to test standalone and easy to port.

---

## 🚀 Running the Activity

### On Sugar OS (recommended for final testing)

```bash
# Install Sugar on Ubuntu (no VM or USB needed!)
sudo add-apt-repository universe
sudo apt install sucrose

# Log out → select Sugar session at login screen
# Open Terminal Activity inside Sugar, then:

cd ~/Activities
git clone https://github.com/Bindkushal/15-puzzle-activity.git FifteenPuzzle.activity
```

Log out and back in — the puzzle appears on the Sugar home screen automatically.

### On Ubuntu without Sugar desktop (quick dev testing)

```bash
# Install sugar toolkit
sudo apt install python3-sugar3 python3-gi gir1.2-gtk-3.0

# Clone and run
git clone https://github.com/Bindkushal/15-puzzle-activity.git
cd 15-puzzle-activity
GDK_BACKEND=x11 sugar-activity3
```

### Build an installable .xo bundle

```bash
python setup.py dist_xo
# outputs dist/FifteenPuzzle-1.xo
```

---

## 🧠 Technical Details

### Solvability guarantee
Every shuffled board is checked for solvability before being shown to the player. A 4×4 puzzle is solvable when:
- Blank on an **even row from bottom** → odd number of inversions required
- Blank on an **odd row from bottom** → even number of inversions required

### Journal persistence
The game state (board layout + move count) is saved to Sugar's Journal automatically when you exit, and restored when you resume — mid-game progress is never lost.

### Rendering
All tiles, rounded corners, text, and the welcome overlay are drawn with **Cairo** directly on a `Gtk.DrawingArea`. No image assets needed.

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `python3` | Runtime |
| `sugar3` | Sugar toolkit (activity, toolbar, journal) |
| `GTK 3` | Windowing |
| `PyCairo` | Drawing |

Install on Ubuntu:
```bash
sudo apt install python3-sugar3 python3-gi gir1.2-gtk-3.0 python3-cairo
```

---

## 🌍 Internationalisation

Translation template is scaffolded under `po/`. To generate the `.pot` file:

```bash
python setup.py genpot
```

---

## 🤝 Contributing

1. Fork the repo
2. Create a branch: `git checkout -b fix/your-fix`
3. Commit incrementally with clear messages
4. Open a Pull Request

Please follow [Sugar Labs coding guidelines](https://github.com/sugarlabs/sugar-docs).

---

## 📄 Licence

GPLv3+ — see [GNU General Public License](https://www.gnu.org/licenses/gpl-3.0.html)

---

## 👤 Author

**Kushal** — [@Bindkushal](https://github.com/Bindkushal)