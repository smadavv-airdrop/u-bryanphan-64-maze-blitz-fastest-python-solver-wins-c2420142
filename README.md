# 64-Maze Blitz — bit-parallel exact BFS

Entry for the make.fun bounty
[64-maze-blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/smadavv-airdrop/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/smadavv-airdrop/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

`main.py` reads every `*.in` file in `/input` and writes the same name as `.out`
in `/output`: one line per maze, the least number of 4-directional steps from
`S` to `E`, or `-1` when `E` cannot be reached.

## How it is fast

The usual BFS spends one interpreter step per visited cell. This entry spends
none: each maze is packed into a single Python integer, one bit per cell, with a
ring of wall bits around the grid.

- **A BFS level is four shifts.** `front << 1 | front >> 1 | front << width |
  front >> width` is one level of neighbours, done by CPython's own big-integer
  arithmetic in C. The sentinel ring makes the four shifts wrap-free, so no
  bounds check is needed per cell.
- **One mask per level.** Open cells are a second integer, so the level is
  `neighbours & open & ~seen`; three ANDs replace a visited test per cell.
- **Two fronts.** The search grows from `S` and from `E` alternately and stops
  when one front touches the other, halving the number of levels on open mazes.
- **Rows are packed once.** Every row is translated to `0`/`1` text in one
  `bytes.translate` call and the whole maze becomes one `int(text, 2)`.

Everything is exact: levels are whole steps, so the first level that contains
`E` is the shortest distance, and a front that dies out means `-1`.

## Contract

- Input: `/input/<id>.in`, first line `T`, then per maze `R C` and `R` rows of
  `C` characters (`.` open, `#` wall, `S` start, `E` exit).
- Output: `/output/<id>.out`, `T` lines, each an integer.
- Python 3.13, standard library only, no I/O beyond the files named above.
- The two mount points are also read from `MAKEFUN_INPUT_DIR` and
  `MAKEFUN_OUTPUT_DIR` when the harness exports them, which is how the same
  `main.py` runs outside the pinned container; `/input` and `/output` stay the
  default.

## License

MIT — see `LICENSE`.
