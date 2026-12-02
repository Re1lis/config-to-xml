"""Read a variant 28 configuration from stdin and write XML to a file."""

import argparse
import sys
from pathlib import Path

from translator import ConfigError, translate


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Транслятор конфигурационного языка варианта 28 в XML.",
    )
    parser.add_argument(
        "-o", "--output", required=True, type=Path,
        metavar="ФАЙЛ", help="путь к выходному файлу XML",
    )
    return parser


def main() -> int:
    """Run the command-line interface."""
    args = build_parser().parse_args()
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        args.output.write_bytes(translate(source))
    except (ConfigError, UnicodeError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

