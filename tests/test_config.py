import tempfile
import unittest
from pathlib import Path

from utils.config import get_kv, logic_validate_config, parse_config


VALID_CONFIG = """\
WIDTH=6
HEIGHT=4
ENTRY=0,0
EXIT=5,3
OUTPUT_FILE=maze.txt
PERFECT=true
"""


class ConfigTests(unittest.TestCase):
    def test_parses_case_insensitive_keys_and_comments(self) -> None:
        config = get_kv(
            "# comment\nwidth=6\nHEIGHT=4\nENTRY=0, 0\n"
            "EXIT=5,3\nOUTPUT_FILE=maze.txt\nPERFECT=TRUE\n"
        )

        self.assertEqual(config["entry"], (0, 0))
        self.assertEqual(config["exit"], (5, 3))
        self.assertTrue(config["perfect"])
        self.assertEqual(config["seed"], 42)

    def test_optional_seed_and_paths_with_equals(self) -> None:
        content = VALID_CONFIG + "SEED=17\n"
        content = content.replace(
            "OUTPUT_FILE=maze.txt",
            "OUTPUT_FILE=a=b.txt",
        )
        config = get_kv(content)

        self.assertEqual(config["seed"], 17)
        self.assertEqual(config["output_file"], "a=b.txt")

    def test_rejects_malformed_lines_and_keys(self) -> None:
        cases = (
            ("WIDTH 6", "KEY=VALUE"),
            (VALID_CONFIG + "WIDTH=7", "repeats key"),
            (VALID_CONFIG + "UNKNOWN=1", "invalid key"),
            ("WIDTH=6", "Missing required keys"),
        )
        for content, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    get_kv(content)

    def test_rejects_invalid_values(self) -> None:
        cases = (
            (VALID_CONFIG.replace("WIDTH=6", "WIDTH=six"), "invalid literal"),
            (VALID_CONFIG.replace("ENTRY=0,0", "ENTRY=0"), "two integers"),
            (VALID_CONFIG.replace("PERFECT=true", "PERFECT=yes"), "PERFECT"),
            (
                VALID_CONFIG.replace("OUTPUT_FILE=maze.txt", "OUTPUT_FILE="),
                "OUTPUT_FILE cannot be empty",
            ),
            (VALID_CONFIG + "SEED=bad", "invalid literal"),
        )
        for content, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    get_kv(content)

    def test_parse_config_reads_file_and_reports_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.txt"
            path.write_text(VALID_CONFIG, encoding="utf-8")
            self.assertEqual(parse_config(str(path))["width"], 6)
            with self.assertRaisesRegex(ValueError, "Could not open config"):
                parse_config(str(Path(folder) / "missing.txt"))

    def test_logic_validation_rejects_invalid_maze_geometry(self) -> None:
        config = get_kv(VALID_CONFIG)
        config["width"] = 2
        with self.assertRaisesRegex(ValueError, "at least 3"):
            logic_validate_config(config)

        config = get_kv(VALID_CONFIG)
        config["width"] = 3
        config["height"] = 3
        with self.assertRaisesRegex(ValueError, "both be 3"):
            logic_validate_config(config)

        config = get_kv(VALID_CONFIG)
        config["exit"] = config["entry"]
        with self.assertRaisesRegex(ValueError, "different"):
            logic_validate_config(config)

        config = get_kv(VALID_CONFIG)
        config["exit"] = (6, 3)
        with self.assertRaisesRegex(ValueError, "EXIT must be inside"):
            logic_validate_config(config)

    def test_logic_validation_reports_42_fit(self) -> None:
        small = get_kv(VALID_CONFIG.replace("WIDTH=6", "WIDTH=8"))
        large_text = VALID_CONFIG.replace("WIDTH=6", "WIDTH=9")
        large = get_kv(large_text.replace("HEIGHT=4", "HEIGHT=5"))

        self.assertFalse(logic_validate_config(small))
        self.assertTrue(logic_validate_config(large))


if __name__ == "__main__":
    unittest.main()
