# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/coffteaaa03/futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/coffteaaa03/futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the [make.fun](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) bounty "Futoshiki Blitz: Fastest Inequality Grid Solver": read the batch of Futoshiki puzzles (T up to 32, N 4-8, givens plus `r1 c1 r2 c2` inequalities meaning the first cell is smaller) from the only file in `/input`, solve each grid so every row and column holds 1..N once, givens are kept and every inequality holds, and write the grids to `/output/<id>.out` in input order. Least CPU time among entries that pass every hidden test wins.

## How it works

`main.py` is a single stdlib-only Python 3.13 program. Each cell's possible values are a bitmask; a work queue propagates every shrink (a single value leaves its row and column, each inequality pushes the other cell's bound through empty cells), and search branches on the cell with the fewest values left, copying the masks. The mechanism was picked by an objective multi-seed timing tournament over distinct solver mechanisms on self-generated hard puzzles (minimal-clue 8x8 with dense inequalities), not by hand.

## Run

```sh
python3 -P -s main.py
```

Reads the single `$MAKEFUN_INPUT_DIR/<id>.in` file (fallback `/input`) and writes `$MAKEFUN_OUTPUT_DIR/<id>.out` (fallback `/output`).
