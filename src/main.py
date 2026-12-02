"""Entry point for the configuration language translator scaffold."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Каркас транслятора конфигурационного языка.",
        epilog="Грамматика и трансляция будут добавлены в следующих этапах.",
    )
    return parser


def main() -> int:
    """Run the command-line interface."""
    build_parser().parse_args()
    print(
        "Транслятор пока не реализован; "
        "грамматика будет добавлена на следующем этапе."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

