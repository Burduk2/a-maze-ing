import tempfile
import unittest
from pathlib import Path

from mazegen import MazeGenerator
from a_maze_ing import save_maze


class MazeGeneratorTests(unittest.TestCase):
    def test_rejects_invalid_dimensions(self) -> None:
        for width, height in ((2, 5), (5, 2), (3, 3)):
            with self.subTest(width=width, height=height):
                with self.assertRaises(ValueError):
                    MazeGenerator(width, height)

    def test_accepts_minimum_dimensions_except_three_by_three(self) -> None:
        for width, height in ((3, 4), (4, 3)):
            with self.subTest(width=width, height=height):
                maze = MazeGenerator(width, height, perfect=True, seed=2)
                grid = maze.generate()
                self.assertEqual(len(grid), height)
                self.assertEqual(len(maze.path), len(maze.solution) + 1)

    def test_rejects_invalid_endpoints(self) -> None:
        cases = (
            ((0, 0), (0, 0)),
            ((-1, 0), (3, 3)),
            ((0, 0), (4, 3)),
        )
        for entry, exit_point in cases:
            with self.subTest(entry=entry, exit=exit_point):
                with self.assertRaises(ValueError):
                    MazeGenerator(4, 4, entry, exit_point)

    def test_seeded_generation_is_repeatable(self) -> None:
        first = MazeGenerator(12, 8, perfect=True, seed=42)
        second = MazeGenerator(12, 8, perfect=True, seed=42)

        self.assertEqual(first.generate(), second.generate())
        self.assertEqual(first.get_solution(), second.get_solution())

    def test_grid_walls_and_path_are_consistent(self) -> None:
        maze = MazeGenerator(
            12,
            8,
            entry=(1, 1),
            exit=(10, 6),
            perfect=True,
            seed=18,
        )
        grid = maze.generate()

        self.assertEqual(len(grid), maze.height)
        self.assertTrue(all(len(row) == maze.width for row in grid))
        self.assertTrue(all(0 <= cell <= 15 for row in grid for cell in row))
        self.assertEqual(maze.path[0], maze.entry)
        self.assertEqual(maze.path[-1], maze.exit)
        self.assertEqual(len(maze.path), len(maze.solution) + 1)

        for y, row in enumerate(grid):
            for x, cell in enumerate(row):
                if x + 1 < maze.width:
                    self.assertEqual(
                        bool(cell & 2),
                        bool(grid[y][x + 1] & 8),
                    )
                if y + 1 < maze.height:
                    self.assertEqual(
                        bool(cell & 4),
                        bool(grid[y + 1][x] & 1),
                    )

        self.assert_solution_is_open(maze)

    def test_perfect_and_playable_modes(self) -> None:
        perfect = MazeGenerator(12, 8, perfect=True, seed=42)
        playable = MazeGenerator(12, 8, perfect=False, seed=42)
        perfect.generate()
        playable.generate()

        self.assertEqual(perfect._loop_count(), 0)
        self.assertGreaterEqual(playable._loop_count(), 2)

    def test_small_maze_omits_42_pattern(self) -> None:
        maze = MazeGenerator(4, 5, perfect=True, seed=3)
        maze.generate()

        self.assertEqual(maze.closed_cells, set())
        self.assertTrue(any("too small" in item for item in maze.warnings))

    def test_42_pattern_cells_keep_all_walls_closed(self) -> None:
        maze = MazeGenerator(15, 10, perfect=True, seed=42)
        maze.generate()

        self.assertTrue(maze.closed_cells)
        for x, y in maze.closed_cells:
            self.assertEqual(maze.grid[y][x], 15)

    def test_output_file_matches_generator_format(self) -> None:
        maze = MazeGenerator(6, 4, perfect=True, seed=9)
        maze.generate()

        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "maze.txt"
            save_maze(maze, str(output))
            self.assertEqual(
                output.read_text(encoding="ascii"),
                maze.to_file_text(),
            )

    def assert_solution_is_open(self, maze: MazeGenerator) -> None:
        steps = {
            "N": (0, -1, 1, 4),
            "E": (1, 0, 2, 8),
            "S": (0, 1, 4, 1),
            "W": (-1, 0, 8, 2),
        }
        x, y = maze.entry
        for letter in maze.solution:
            dx, dy, wall, opposite = steps[letter]
            self.assertFalse(maze.grid[y][x] & wall)
            x += dx
            y += dy
            self.assertFalse(maze.grid[y][x] & opposite)
        self.assertEqual((x, y), maze.exit)


if __name__ == "__main__":
    unittest.main()
