PURE_ASCII_MODE = True

CHAR_CORNER = "+"
CHAR_HORIZONTAL = "-"
CHAR_VERTICAL = "|"
CHAR_PATTERN = "#"
CHAR_ENTRY = "S"
CHAR_EXIT = "x"
CHAR_PATH = "."

BEAUTIFUL_CHAR_CORNER = "█"
BEAUTIFUL_CHAR_HORIZONTAL = "█"
BEAUTIFUL_CHAR_VERTICAL = "█"
BEAUTIFUL_CHAR_PATTERN = " "
BEAUTIFUL_CHAR_ENTRY = "▲"
BEAUTIFUL_CHAR_EXIT = "■"
BEAUTIFUL_CHAR_PATH = "·"

COLOR_WALL: str | None = "cyan"
COLOR_PATH: str | None = "yellow"
COLOR_ENTRY: str | None = "green"
COLOR_EXIT: str | None = "red"

COLOR_CODES: dict[str, str] = {
    "black": "\033[30m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "gray": "\033[90m",
}
