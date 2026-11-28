import sys
from pathlib import Path

import constants
from mazegen import MazeGenerator
from utils import logic_validate_config, paint, parse_config, print_err
from utils.config import Config

maze_version = 0


def render_title(
    maze: MazeGenerator,
    output_file: str,
    use_colors: bool,
) -> list[str]:
    """Build an inline title with maze dimensions and mode."""
    status = "PERFECT" if maze.perfect else "IMPERFECT"
    status_color = "green" if maze.perfect else "red"
    fields = [
        paint("SupaMaze", "green", use_colors, bold=True),
        paint("|", "gray", use_colors),
        paint(f"{maze.width}x{maze.height}", "green", use_colors, bold=True),
        paint("|", "gray", use_colors),
        paint(status, status_color, use_colors, bold=True),
        paint("|", "gray", use_colors),
        paint(
            f"Seed: {maze.seed} [v{maze.version}]",
            "green",
            use_colors,
            bold=True
        ),
        paint("|", "gray", use_colors),
        paint(
            f"-> {output_file}",
            "green",
            use_colors,
            bold=True,
        ),
    ]
    return ["\n" + " ".join(fields) + "\n"]


def get_symbols(pure_ascii_mode: bool) -> tuple[str, ...]:
    """Return the symbols for the selected display mode."""
    if pure_ascii_mode:
        return (
            constants.CHAR_CORNER,
            constants.CHAR_HORIZONTAL,
            constants.CHAR_VERTICAL,
            constants.CHAR_PATTERN,
            constants.CHAR_ENTRY,
            constants.CHAR_EXIT,
            constants.CHAR_PATH,
        )
    return (
        constants.BEAUTIFUL_CHAR_CORNER,
        constants.BEAUTIFUL_CHAR_HORIZONTAL,
        constants.BEAUTIFUL_CHAR_VERTICAL,
        constants.BEAUTIFUL_CHAR_PATTERN,
        constants.BEAUTIFUL_CHAR_ENTRY,
        constants.BEAUTIFUL_CHAR_EXIT,
        constants.BEAUTIFUL_CHAR_PATH,
    )


def next_wall_color(color: str | None) -> str:
    """Return the next color in the supported wall color cycle."""
    colors = tuple(constants.COLOR_CODES)
    if color is None:
        return colors[0]
    try:
        index = colors.index(color.lower())
    except ValueError:
        index = -1
    return colors[(index + 1) % len(colors)]


def render_maze(
    maze: MazeGenerator,
    show_path: bool,
    output_file: str,
    pure_ascii_mode: bool,
    use_colors: bool,
    wall_color: str | None = constants.COLOR_WALL,
) -> str:
    """Render walls, endpoints, and the optional solution."""
    (
        corner,
        horizontal_char,
        vertical_char,
        pattern_char,
        entry_char,
        exit_char,
        path_char,
    ) = get_symbols(pure_ascii_mode)
    cells: list[list[int]] = maze.get_maze()
    path: set[tuple[int, int]] = set(maze.path) if show_path else set()
    lines: list[str] = []

    top = [paint(corner, wall_color, use_colors)]
    for x in range(maze.width):
        horizontal = horizontal_char * 3 if cells[0][x] & 1 else "   "
        top.append(paint(horizontal, wall_color, use_colors))
        top.append(paint(corner, wall_color, use_colors))
    lines.append("".join(top))

    for y in range(maze.height):
        west_wall = cells[y][0] & 8
        row = [
            paint(vertical_char, wall_color, use_colors)
            if west_wall
            else " "
        ]
        for x in range(maze.width):
            point = (x, y)
            if point == maze.entry:
                marker, marker_color = entry_char, constants.COLOR_ENTRY
            elif point == maze.exit:
                marker, marker_color = exit_char, constants.COLOR_EXIT
            elif point in path:
                marker, marker_color = path_char, constants.COLOR_PATH
            elif point in maze.closed_cells:
                marker, marker_color = pattern_char, wall_color
            else:
                marker, marker_color = " ", None
            row.append(f" {paint(marker, marker_color, use_colors)} ")
            if cells[y][x] & 2:
                row.append(paint(vertical_char, wall_color, use_colors))
            else:
                row.append(" ")
        lines.append("".join(row))

        bottom = [paint(corner, wall_color, use_colors)]
        for x in range(maze.width):
            horizontal = horizontal_char * 3 if cells[y][x] & 4 else "   "
            bottom.append(paint(horizontal, wall_color, use_colors))
            bottom.append(paint(corner, wall_color, use_colors))
        lines.append("".join(bottom))
    title = render_title(maze, output_file, use_colors)
    return "\n".join(title + lines)


def save_maze(maze: MazeGenerator, output_file: str) -> None:
    """Write the hexadecimal maze and its path to the configured file."""
    path = Path(output_file)
    path.write_text(maze.to_file_text(), encoding="ascii")


def show_warnings(maze: MazeGenerator) -> None:
    """Print generation warnings without stopping the program."""
    for warning in maze.warnings:
        print_err(warning)


def print_legend(pure_ascii_mode: bool) -> None:
    """Print the active endpoint, path, and pattern symbols."""
    symbols = get_symbols(pure_ascii_mode)
    print(
        f"{symbols[4]}=entry, {symbols[5]}=exit, "
        f"{symbols[6]}=path, {symbols[3]}=42"
    )


def interactive_loop(maze: MazeGenerator, config: Config) -> None:
    """Handle regeneration, path visibility, and quit commands."""
    show_path = True
    pure_ascii_mode = constants.PURE_ASCII_MODE
    wall_color = constants.COLOR_WALL
    can_redraw = sys.stdout.isatty()
    status_message = ""
    while True:
        if can_redraw:
            print("\033[2J\033[H", end="")  # move cursor to top
        if status_message:
            print(status_message)
            status_message = ""
        print_legend(pure_ascii_mode)
        print(
            render_maze(
                maze,
                show_path,
                str(config["output_file"]),
                pure_ascii_mode,
                sys.stdout.isatty(),
                wall_color,
            )
        )
        print("[r]egenerate [p]ath [b]eautiful [c]olor [q]uit")
        try:
            command = input("> ").strip().lower()
        except EOFError:
            return
        if command == "q":
            return
        if command == "r":
            try:
                maze.generate()
                save_maze(maze, str(config["output_file"]))
                status_message = f"Saved maze to {config['output_file']}"
                if maze.warnings:
                    status_message = (
                        f"{' | '.join(maze.warnings)} | {status_message}"
                    )
            except OSError as error:
                status_message = f"Could not write output file: {error}"
        elif command == "p":
            show_path = not show_path
        elif command == "b":
            pure_ascii_mode = not pure_ascii_mode
        elif command == "c":
            wall_color = next_wall_color(wall_color)
            status_message = f"Wall color: {wall_color}"


def main(argv: list[str] | None = None) -> int:
    """Read configuration, generate the maze, save it, and display it."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print_err("Usage: python3 a_maze_ing.py <config_file.txt>")
        return 1

    try:
        config: Config = parse_config(args[0])
        logic_validate_config(config)
        maze = MazeGenerator(
            int(config["width"]),
            int(config["height"]),
            entry=config["entry"],
            exit=config["exit"],
            perfect=bool(config["perfect"]),
            seed=config["seed"],
        )
        maze.generate()
        save_maze(maze, str(config["output_file"]))
    except (OSError, ValueError, RuntimeError) as error:
        print_err(str(error))
        return 1

    show_warnings(maze)
    print(f"Saved maze to {config['output_file']}")
    if sys.stdin.isatty():
        try:
            interactive_loop(maze, config)
        except (EOFError, KeyboardInterrupt):
            print()
    else:
        print_legend(constants.PURE_ASCII_MODE)
        print(
            render_maze(
                maze,
                True,
                str(config["output_file"]),
                constants.PURE_ASCII_MODE,
                sys.stdout.isatty(),
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
