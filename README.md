# 64-Maze Blitz: Fastest Python Solver Wins

[![Bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/chongphoshun/makefun-u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/chongphoshun/makefun-u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty on make.fun: exact shortest-path solver for batches of up to 64 grid
mazes, Python 3.13 standard library only.

## How it works

`main.py` reads the batch from `/input/<id>.in` and writes one answer line
per maze to `/output/<id>.out` (it never reads stdin or writes to stdout).

Per maze it picks one of two exact BFS engines by branching fraction
(share of open cells with >= 3 open neighbours, computed bit-parallel):

- **Corridor-like mazes** (fraction < 0.08 — serpentine/spiral, answers in
  the thousands): single-sided deque BFS over a wall-padded flat grid.
  A bitset BFS costs O(levels x grid bits) there and risks the 0.75 s cap
  on 120x120 serpentines; the deque costs O(cells visited).
- **Everything else**: flat bitset bidirectional BFS — one Python int per
  side, bit `r*W + (C-1-c)` = cell `(r, c)` with row stride `W = C+1`.
  The extra bit per row is a guard bit that horizontal shifts fall into
  instead of wrapping to the next row, so no column masks are needed.
  Neighbours are `(f<<1)|(f>>1)|(f<<W)|(f>>W)`, masked by open cells and
  unvisited cells. The side with the smaller depth expands, keeping
  `|ds-de| <= 1`, so the first meeting gives the exact shortest distance.

## Local results (VM, Python 3.12)

- House scorer kit: **score 100, 3/3 cases passed** (`program/scorer/`).
- Dev examples, net of null-entry control (trimmed mean, 7 runs):
  ex1-brief ~2 ms, ex2-edges ~1 ms, p1-practice ~15 ms —
  **mean net ~6 ms** vs live top-10 cutoff 450 ms (rank 1: 32.9 ms).
- Held-out synthetic worst cases (~250k cells each, incl. interpreter
  start): open 17x120x120: 54 ms; serpentine 17x120x120: 64 ms;
  braided 120x120: 31 ms; random 64 mazes: 35 ms; pocket-unreachable:
  33 ms; tiny 64 mazes: 29 ms — all well inside the 750 ms cap.
- Fuzz: 10,000 random mazes (open / random-wall / serpentine / rooms /
  pocket, incl. 2x2, 2x120, 120x2, 120x120) vs reference deque BFS:
  **0 mismatches**.
