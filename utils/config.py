from typing import TypedDict


class Config(TypedDict):
    """Validated keys and values for the application configuration."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int


def parse_config(config_filepath: str) -> Config:
    """Read and validate a configuration file."""
    try:
        with open(config_filepath, "r", encoding="utf-8") as stream:
            return get_kv(stream.read())
    except OSError as error:
        raise ValueError(
            f"Could not open config file {config_filepath}: {error}"
        ) from error
    except ValueError as error:
        raise ValueError(
            f"Could not parse config file {config_filepath}: {error}"
        ) from error


def get_kv(content: str) -> Config:
    """Parse key-value lines and enforce required configuration keys."""
    raw: dict[str, str] = {}
    allowed = {
        "width",
        "height",
        "entry",
        "exit",
        "output_file",
        "perfect",
        "seed",
    }
    for line_number, source_line in enumerate(content.splitlines(), 1):
        line = source_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"Line {line_number} must contain KEY=VALUE.")
        key, value = line.split("=", 1)
        key = key.strip().lower()
        value = value.strip()
        if key not in allowed:
            raise ValueError(f"Line {line_number} has invalid key: {key}.")
        if key in raw:
            raise ValueError(f"Line {line_number} repeats key: {key}.")
        raw[key] = value

    required = {"width", "height", "entry", "exit", "output_file", "perfect"}
    missing = sorted(required - raw.keys())
    if missing:
        raise ValueError(f"Missing required keys: {', '.join(missing)}.")

    try:
        width = int(raw["width"])
        height = int(raw["height"])
        entry = _parse_point(raw["entry"], "ENTRY")
        exit_point = _parse_point(raw["exit"], "EXIT")
        seed = int(raw["seed"]) if "seed" in raw else 42
    except ValueError as error:
        raise ValueError(str(error)) from error

    perfect_text = raw["perfect"].lower()
    if perfect_text not in {"true", "false"}:
        raise ValueError("PERFECT must be True or False.")
    if not raw["output_file"]:
        raise ValueError("OUTPUT_FILE cannot be empty.")

    return {
        "width": width,
        "height": height,
        "entry": entry,
        "exit": exit_point,
        "output_file": raw["output_file"],
        "perfect": perfect_text == "true",
        "seed": seed,
    }


def _parse_point(value: str, key: str) -> tuple[int, int]:
    """Parse one x,y coordinate pair."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} must contain two integers: x,y.")
    try:
        return int(parts[0].strip()), int(parts[1].strip())
    except ValueError as error:
        raise ValueError(f"{key} must contain two integers: x,y.") from error


def logic_validate_config(config: Config) -> bool:
    """Validate maze dimensions and endpoints; report whether 42 can fit."""
    width = config["width"]
    height = config["height"]
    if width < 3 or height < 3:
        raise ValueError("Width and height must be at least 3.")
    if width == 3 and height == 3:
        raise ValueError("Width and height cannot both be 3.")
    if config["entry"] == config["exit"]:
        raise ValueError("Entry and exit must be different cells.")
    for point, label in (
        (config["entry"], "ENTRY"),
        (config["exit"], "EXIT"),
    ):
        x, y = point
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError(f"{label} must be inside the maze.")
    return width >= 9 and height >= 5
