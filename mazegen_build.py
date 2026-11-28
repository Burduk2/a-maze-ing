import base64
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

NAME = "mazegen"
VERSION = "1.0.0"


def build_wheel(
    wheel_directory: str,
    config_settings: str = "",
    metadata_directory: str = ""
) -> str:
    """Build a pure-Python wheel without external packages."""

    config_settings, metadata_directory  # to silence warnings

    wheel_name = f"{NAME}-{VERSION}-py3-none-any.whl"
    dist_info = f"{NAME}-{VERSION}.dist-info"
    metadata = (
        "Metadata-Version: 2.1\n"
        f"Name: {NAME}\n"
        f"Version: {VERSION}\n"
        "Summary: A seeded maze generator for Python 3.10 and later.\n"
        "Requires-Python: >=3.10\n"
        "License: MIT\n\n"
    )
    wheel = (
        "Wheel-Version: 1.0\n"
        "Generator: mazegen-build\n"
        "Root-Is-Purelib: true\n"
        "Tag: py3-none-any\n"
    )
    root = Path(__file__).parent
    contents: dict[str, bytes] = {
        "mazegen.py": (root / "mazegen.py").read_bytes(),
        f"{dist_info}/METADATA": metadata.encode("utf-8"),
        f"{dist_info}/WHEEL": wheel.encode("utf-8"),
        f"{dist_info}/top_level.txt": b"mazegen\n",
    }
    record_name = f"{dist_info}/RECORD"
    records: list[str] = []
    for filename, data in contents.items():
        digest = hashlib.sha256(data).digest()
        encoded = base64.urlsafe_b64encode(digest).decode("ascii")
        encoded = encoded.rstrip("=")
        records.append(f"{filename},sha256={encoded},{len(data)}")
    contents[record_name] = (
        "\n".join(records) + f"\n{record_name},,\n"
    ).encode("utf-8")

    output = Path(wheel_directory) / wheel_name
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for filename, data in contents.items():
            archive.writestr(filename, data)
    return wheel_name
