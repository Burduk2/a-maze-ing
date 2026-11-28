from collections import deque
from random import Random
from typing import TypeAlias

Point: TypeAlias = tuple[int, int]
Step: TypeAlias = tuple[int, int, int, int, str]


class MazeGenerator:
    """Generate connected mazes and expose their cells and shortest path."""

    _STEPS: tuple[Step, ...] = (
        (0, -1, 1, 4, "N"),
        (1, 0, 2, 8, "E"),
        (0, 1, 4, 1, "S"),
        (-1, 0, 8, 2, "W"),
    )
    _DIGITS: tuple[str, ...] = (
        "#....####",
        "#.......#",
        "####.####",
        "...#.#...",
        "...#.####",
    )

    def __init__(
        self,
        width: int,
        height: int,
        entry: Point | None = None,
        exit: Point | None = None,
        perfect: bool = False,
        seed: int | None = None,
    ) -> None:
        """Set maze dimensions, endpoints, generation mode, and seed."""
        if width < 3 or height < 3:
            raise ValueError("Width and height must be at least 3.")
        if width == 3 and height == 3:
            raise ValueError("Width and height cannot both be 3.")
        self.width = width
        self.height = height
        self.entry = entry if entry is not None else (0, 0)
        self.exit = exit if exit is not None else (width - 1, height - 1)
        if self.entry == self.exit:
            raise ValueError("Entry and exit must be different cells.")
        for point, label in ((self.entry, "Entry"), (self.exit, "Exit")):
            x, y = point
            if not (0 <= x < width and 0 <= y < height):
                raise ValueError(f"{label} must be inside the maze.")
        self.perfect = perfect
        self.seed = seed
        self._rng = Random(seed)
        self.grid: list[list[int]] = []
        self.path: list[Point] = []
        self.solution = ""
        self.closed_cells: set[Point] = set()
        self.warnings: list[str] = []
        self._active: set[Point] = set()
        self.version = 0

    def generate(self) -> list[list[int]]:
        """Generate a new maze and return its hexadecimal wall grid."""
        self.warnings = []
        self.closed_cells = self._place_42()
        self._active = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.closed_cells
        }
        self.grid = [[15 for _ in range(self.width)]
                     for _ in range(self.height)]
        self._build_tree()
        if not self.perfect:
            self._add_routes()
        self.path, self.solution = self._find_solution()
        for x, y in self.closed_cells:
            self.grid[y][x] = 15
        self.version += 1
        return self.grid

    def get_maze(self) -> list[list[int]]:
        """Return the generated grid as rows of wall-bit values."""
        return self.grid

    def get_solution(self) -> str:
        """Return the shortest path as N, E, S, and W letters."""
        return self.solution

    def to_file_text(self) -> str:
        """Format the maze and required metadata for the output file."""
        rows = ["".join(format(cell, "X") for cell in row)
                for row in self.grid]
        rows.extend(
            [
                "",
                f"{self.entry[0]},{self.entry[1]}",
                f"{self.exit[0]},{self.exit[1]}",
                self.solution,
            ]
        )
        return "\n".join(rows) + "\n"

    def _place_42(self) -> set[Point]:
        """Place fully walled cells for a connected 42 pattern."""
        pattern_width = len(self._DIGITS[0])
        pattern_height = len(self._DIGITS)
        if self.width < pattern_width or self.height < pattern_height:
            self.warnings.append(
                "Maze is too small for the 42 pattern; it was omitted."
            )
            return set()

        protected = {self.entry, self.exit}
        if not self.perfect:
            protected.update(
                {
                    (0, 0),
                    (self.width - 1, 0),
                    (0, self.height - 1),
                    (self.width - 1, self.height - 1),
                    (self.width // 2, self.height // 2),
                }
            )

        candidates: list[tuple[int, int, set[Point]]] = []
        for top in range(self.height - pattern_height + 1):
            for left in range(self.width - pattern_width + 1):
                mask = {
                    (left + x, top + y)
                    for y, row in enumerate(self._DIGITS)
                    for x, char in enumerate(row)
                    if char == "#"
                }
                if mask & protected or not self._is_connected(mask):
                    continue
                score = abs(2 * left + pattern_width - self.width)
                score += abs(2 * top + pattern_height - self.height)
                candidates.append((score, top * self.width + left, mask))

        if not candidates:
            self.warnings.append(
                "The 42 pattern would split this maze and was omitted."
            )
            return set()
        candidates.sort(key=lambda item: (item[0], item[1]))
        return candidates[0][2]

    def _is_connected(self, excluded: set[Point]) -> bool:
        """Check that all non-pattern cells remain connected."""
        start = self.entry
        if start in excluded:
            return False
        active = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in excluded
        }
        seen = {start}
        queue: deque[Point] = deque([start])
        while queue:
            point = queue.popleft()
            for neighbor in self._neighbors(point, active):
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
        return seen == active

    def _neighbors(self, point: Point, active: set[Point]) -> list[Point]:
        """Return active cardinal neighbors of a cell."""
        x, y = point
        return [
            (x + dx, y + dy)
            for dx, dy, _, _, _ in self._STEPS
            if (x + dx, y + dy) in active
        ]

    def _build_tree(self) -> None:
        """Connect every active cell with randomized depth-first search."""
        visited = {self.entry}
        stack = [self.entry]
        while stack:
            point = stack[-1]
            choices = [
                neighbor
                for neighbor in self._neighbors(point, self._active)
                if neighbor not in visited
            ]
            if not choices:
                stack.pop()
                continue
            neighbor = self._rng.choice(choices)
            self._open_edge(point, neighbor)
            visited.add(neighbor)
            stack.append(neighbor)

    def _add_routes(self) -> None:
        """Braid dead ends and add loops for the playable board mode."""
        while True:
            leaves = [
                point
                for point in self._active
                if self._degree(point) == 1
            ]
            self._rng.shuffle(leaves)
            changed = False
            for point in leaves:
                if self._degree(point) != 1:
                    continue
                choices = [
                    neighbor
                    for neighbor in self._neighbors(point, self._active)
                    if not self._edge_is_open(point, neighbor)
                    and not self._makes_open_3x3(point, neighbor)
                ]
                if choices:
                    self._open_edge(point, self._rng.choice(choices))
                    changed = True
            if not changed:
                break

        while self._loop_count() < 2:
            edges = self._closed_edges()
            edges = [
                edge
                for edge in edges
                if not self._makes_open_3x3(edge[0], edge[1])
            ]
            if not edges:
                break
            self._open_edge(*self._rng.choice(edges))

    def _degree(self, point: Point) -> int:
        """Count open exits from a cell."""
        return sum(
            1
            for neighbor in self._neighbors(point, self._active)
            if self._edge_is_open(point, neighbor)
        )

    def _loop_count(self) -> int:
        """Return the number of independent cycles in the active maze."""
        edge_count = sum(
            1
            for point in self._active
            for neighbor in self._neighbors(point, self._active)
            if neighbor[0] > point[0] or neighbor[1] > point[1]
            if self._edge_is_open(point, neighbor)
        )
        return edge_count - len(self._active) + 1

    def _closed_edges(self) -> list[tuple[Point, Point]]:
        """List candidate interior edges that are still closed."""
        edges: list[tuple[Point, Point]] = []
        for point in self._active:
            for neighbor in self._neighbors(point, self._active):
                if neighbor[0] > point[0] or neighbor[1] > point[1]:
                    if not self._edge_is_open(point, neighbor):
                        edges.append((point, neighbor))
        return edges

    def _edge_is_open(self, first: Point, second: Point) -> bool:
        """Check whether the shared wall between two cells is open."""
        x, y = first
        dx, dy = second[0] - x, second[1] - y
        for step_x, step_y, bit, _, _ in self._STEPS:
            if (dx, dy) == (step_x, step_y):
                return not self.grid[y][x] & bit
        return False

    def _open_edge(self, first: Point, second: Point) -> None:
        """Open matching wall bits between adjacent cells."""
        x, y = first
        dx, dy = second[0] - x, second[1] - y
        for step_x, step_y, bit, opposite, _ in self._STEPS:
            if (dx, dy) == (step_x, step_y):
                self.grid[y][x] &= ~bit
                self.grid[second[1]][second[0]] &= ~opposite
                return
        raise ValueError("Cells must be adjacent to open a wall.")

    def _makes_open_3x3(self, first: Point, second: Point) -> bool:
        """Check if opening an edge would make a fully open 3 by 3 area."""
        min_x = max(0, max(first[0], second[0]) - 2)
        max_x = min(min(first[0], second[0]), self.width - 3)
        min_y = max(0, max(first[1], second[1]) - 2)
        max_y = min(min(first[1], second[1]), self.height - 3)
        for top in range(min_y, max_y + 1):
            for left in range(min_x, max_x + 1):
                square = {
                    (x, y)
                    for y in range(top, top + 3)
                    for x in range(left, left + 3)
                }
                if not square <= self._active:
                    continue
                if all(
                    self._edge_is_open(cell, neighbor)
                    or {cell, neighbor} == {first, second}
                    for cell in square
                    for neighbor in self._neighbors(cell, square)
                    if neighbor[0] > cell[0] or neighbor[1] > cell[1]
                ):
                    return True
        return False

    def _find_solution(self) -> tuple[list[Point], str]:
        """Find a shortest route and encode its directions."""
        parents: dict[Point, tuple[Point, str] | None] = {self.entry: None}
        queue: deque[Point] = deque([self.entry])
        while queue and self.exit not in parents:
            point = queue.popleft()
            x, y = point
            for dx, dy, bit, _, letter in self._STEPS:
                neighbor = (x + dx, y + dy)
                if neighbor not in self._active or neighbor in parents:
                    continue
                if self.grid[y][x] & bit:
                    continue
                parents[neighbor] = (point, letter)
                queue.append(neighbor)

        if self.exit not in parents:
            message = "Generated maze has no route from entry to exit."
            raise RuntimeError(message)

        reverse_path = [self.exit]
        reverse_steps: list[str] = []
        point = self.exit
        while point != self.entry:
            parent = parents[point]
            if parent is None:
                raise RuntimeError("Could not reconstruct the maze solution.")
            point, letter = parent
            reverse_path.append(point)
            reverse_steps.append(letter)
        return list(reversed(reverse_path)), "".join(reversed(reverse_steps))


__all__ = ["MazeGenerator"]
