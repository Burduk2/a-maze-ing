import io
import unittest
from unittest.mock import patch

import constants
from a_maze_ing import (
    interactive_loop,
    next_wall_color,
    render_maze,
)
from mazegen import MazeGenerator


class TTYOutput(io.StringIO):
    def isatty(self) -> bool:
        return True


class TerminalTests(unittest.TestCase):
    def make_maze(self, perfect: bool = True) -> MazeGenerator:
        maze = MazeGenerator(6, 4, perfect=perfect, seed=42)
        maze.generate()
        return maze

    def test_ascii_render_contains_maze_and_title(self) -> None:
        maze = self.make_maze()
        rendered = render_maze(
            maze,
            True,
            "out.txt",
            pure_ascii_mode=True,
            use_colors=False,
        )

        self.assertIn("SupaMaze | 6x4 | PERFECT", rendered)
        self.assertIn("Seed: 42 | -> out.txt", rendered)
        self.assertIn("+", rendered)
        self.assertIn("-", rendered)
        self.assertIn("S", rendered)
        self.assertIn("x", rendered)
        self.assertNotIn("\033[", rendered)

    def test_beautiful_mode_uses_unicode_symbols(self) -> None:
        maze = self.make_maze()
        rendered = render_maze(
            maze,
            True,
            "out.txt",
            pure_ascii_mode=False,
            use_colors=False,
        )

        self.assertIn(constants.BEAUTIFUL_CHAR_CORNER, rendered)
        self.assertIn(constants.BEAUTIFUL_CHAR_ENTRY, rendered)
        self.assertIn(constants.BEAUTIFUL_CHAR_EXIT, rendered)
        self.assertIn(constants.BEAUTIFUL_CHAR_PATH, rendered)

    def test_imperfect_title_is_marked(self) -> None:
        rendered = render_maze(
            self.make_maze(perfect=False),
            False,
            "maze.txt",
            pure_ascii_mode=True,
            use_colors=False,
        )

        self.assertIn("IMPERFECT", rendered)
        self.assertIn("-> maze.txt", rendered)

    def test_wall_color_cycle_advances_and_wraps(self) -> None:
        self.assertEqual(next_wall_color("cyan"), "white")
        self.assertEqual(next_wall_color("gray"), "black")
        self.assertEqual(next_wall_color(None), "black")

    def test_menu_toggle_clears_and_redraws_display(self) -> None:
        maze = self.make_maze()
        config = {"output_file": "out.txt"}
        output = TTYOutput()

        with patch("sys.stdout", output), patch(
            "builtins.input",
            side_effect=["b", "q"],
        ):
            interactive_loop(maze, config)  # type: ignore

        clear = "\033[2J\033[H"
        self.assertEqual(output.getvalue().count(clear), 2)
        first, second = output.getvalue().split(clear)[1:]
        self.assertIn("+", first)
        self.assertNotIn(constants.BEAUTIFUL_CHAR_CORNER, first)
        self.assertIn(constants.BEAUTIFUL_CHAR_CORNER, second)

    def test_menu_cycles_wall_color_and_redraws(self) -> None:
        maze = self.make_maze()
        config = {"output_file": "out.txt"}
        output = TTYOutput()

        with patch("sys.stdout", output), patch(
            "builtins.input",
            side_effect=["c", "q"],
        ):
            interactive_loop(maze, config)  # type: ignore

        clear = "\033[2J\033[H"
        first, second = output.getvalue().split(clear)[1:]
        self.assertIn(constants.COLOR_CODES["cyan"], first)
        self.assertIn(constants.COLOR_CODES["white"], second)
        self.assertIn("Wall color: white", second)


if __name__ == "__main__":
    unittest.main()
