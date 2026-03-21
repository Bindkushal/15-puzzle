# FifteenPuzzle

FifteenPuzzle is a classic sliding-tile puzzle activity for the Sugar desktop.

FifteenPuzzle presents a 4×4 grid with tiles numbered 1–15 and one blank space. Slide tiles into the blank to rearrange them. The goal is to place all tiles in order — 1 to 15 left-to-right, top-to-bottom — in as few moves as possible.

FifteenPuzzle is not part of the Sugar desktop, but can be added.

Please refer to;
- [How to Get Sugar](https://www.sugarlabs.org),
- [How to use Sugar](https://help.sugarlabs.org),
- [How to use FifteenPuzzle](#how-to-use).

## How to use

- Click a tile adjacent to the blank space to slide it in
- Use arrow keys to move tiles with the keyboard
- Tiles glow green when they reach their correct position
- Try to solve the puzzle in as few moves as possible
- Press New Game (↺) in the toolbar to start a fresh puzzle
- Press the ℹ button in the toolbar to reopen the how-to-play screen

## How to upgrade

On Sugar desktop systems;
- use My Settings, Software Update, or;
- use Browse to open [activities.sugarlabs.org](https://activities.sugarlabs.org), search for FifteenPuzzle, then download.

## How to develop

Setup a [development environment for Sugar desktop](https://github.com/sugarlabs/sugar/blob/master/docs/development-environment.md),
```bash
cd ~/Activities
git clone https://github.com/Bindkushal/15-puzzle.activity.git FifteenPuzzle.activity
```

Log out and back in to Sugar — FifteenPuzzle will appear on the home screen.

Test in Terminal by typing;
```
sugar-activity3 activity.FifteenPuzzleActivity
```

## Dependencies

FifteenPuzzle depends on Python, Sugar Toolkit for GTK+ 3, GTK+ 3, and PyCairo.

## Licence

GPLv3+. See [COPYING](COPYING).
