*This project has been created as part of the 42 curriculum by austimen.*

# A-Maze-ing

## Description

This program generates a seeded maze, shows it in the terminal, and writes
hexadecimal wall data, entry, exit, and a shortest path to a file. It supports
perfect mazes and connected playable boards. A connected pattern of closed
cells displays "42" when the board is large enough.

## Instructions

Python 3.10 or later is required. The program uses only the standard library.

```sh
python3 a_maze_ing.py config.default.txt
```

In a terminal, use `r` to regenerate, `p` to show or hide the path, `b` to
toggle beautiful mode, `c` to cycle wall colors, and `q` to quit. Pure ASCII
mode is active by default. The maze redraws in place after each command. The
inline title shows dimensions, mode, seed, and output path.
`make run` runs the default configuration. `make install` confirms that no
third-party packages are needed. `make wheel` builds the reusable wheel at the
repository root without installing packages.

## Display customization

Edit the constants in `constants.py`, not the config file, to change maze
symbols and colors. The ASCII symbols are active
by default; set `PURE_ASCII_MODE` to `False` to start with beautiful symbols.
Edit `COLOR_WALL`, `COLOR_PATH`, `COLOR_ENTRY`, and `COLOR_EXIT` to set colors
separately.
Supported colors are black, red, green, yellow, blue, magenta, cyan, white,
and gray.
Set a color constant to `None` to leave that part uncolored.

## Configuration

Each non-comment line has one `KEY=VALUE` pair. Keys are case-insensitive.
Lines starting with `#` are ignored. Required keys:

| Key | Value |
| --- | --- |
| `WIDTH` | Maze width in cells, at least 3. |
| `HEIGHT` | Maze height in cells, at least 3. |
| `ENTRY` | Entry coordinates, `x,y`. |
| `EXIT` | Different exit coordinates, `x,y`. |
| `OUTPUT_FILE` | Path for the generated text file. |
| `PERFECT` | `True` for one unique route; otherwise `False`. |

Optional `SEED` is an integer for repeatable generation. The default
configuration is `config.default.txt`.

The output uses one hexadecimal digit per cell. Bits 0 to 3 indicate closed
north, east, south, and west walls. After the grid and a blank line, it stores
the entry, exit, and shortest path on separate lines.

## Algorithm

Randomized depth-first search builds a spanning tree, which gives perfect mode
one route between any two connected cells. Playable mode opens extra walls to
braid dead ends and add at least two loops. It avoids fully open 3 by 3 areas.
DFS was chosen for a small, dependency-free implementation with a clear
connectivity guarantee. The 42 pattern uses fully closed cells; those cells
are excluded from the connected maze.

## Reusable generator

`mazegen.py` contains the standalone `MazeGenerator` class. Build its wheel
with `make wheel`. Example:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(10, 10, seed=7)
maze.generate()
cells = maze.get_maze()
solution = maze.get_solution()
```

Pass `width`, `height`, `entry`, `exit`, `perfect`, and `seed` to the
constructor. `get_maze()` returns rows of wall-bit values; `get_solution()`
returns the shortest path as `N`, `E`, `S`, and `W` letters. `grid`, `path`,
and `solution` are also available as attributes.

## Resources

- [Python random module](https://docs.python.org/3/library/random.html)
- [Python collections
  module](https://docs.python.org/3/library/collections.html)
- [Depth-first search](https://en.wikipedia.org/wiki/Depth-first_search)

AI assistance was used to help understand the subject, write unit tests, and
draft the documentation.

## Team and project management

- `austimen`: project design, generator, CLI, terminal display, and README.
- Plan: parse configuration, generate and serialize mazes, then add controls.
  The implementation followed that sequence; scope stayed with the required
  terminal version and reusable generator.
- Worked well: the standard-library design needs no package installation.
  Improve: review maze output with the subject analyzer during peer review.
- Tools: Python, the standard library, Make, Git.
