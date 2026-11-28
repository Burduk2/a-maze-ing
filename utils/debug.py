import sys

import constants


def print_err(message: str) -> None:
    """Write an error message to standard error."""
    print(f"\033[91m{message}\033[0m", file=sys.stderr)


def paint(
    text: str,
    color: str | None,
    enabled: bool,
    bold: bool = False,
) -> str:
    """Apply a configured ANSI color when terminal colors are enabled."""
    if not enabled or color is None:
        return text
    code = constants.COLOR_CODES.get(color.lower())
    style = "\033[1m" if bold else ""
    return f"{style}{code}{text}\033[0m" if code else text
