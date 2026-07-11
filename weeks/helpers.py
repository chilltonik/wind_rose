import argparse
from datetime import date, datetime


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def lerp(
    c1: tuple[float, ...], c2: tuple[float, ...], t: float
) -> tuple[float, float, float]:
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))  # type: ignore[return-value]


def weeks_between(
    target_date: str | date, current_date: date | None = None
) -> int:

    if current_date is None:
        current_date = date.today()

    if isinstance(target_date, str):
        target_date = datetime.strptime(target_date, "%d.%m.%Y").date()

    delta = current_date - target_date
    weeks = delta.days // 7

    return weeks


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments with flags."""
    parser = argparse.ArgumentParser(
        description="Life weeks visualization - renders a 100×52 grid (years × weeks)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Examples:
            python3 weeks.py --week 1211              # dark theme (default)
            python3 weeks.py --week 1211 --theme light # light theme
            python3 weeks.py --week 1211 --theme dark  # dark theme
            python3 weeks.py --week 1211 -t light -o my_weeks.png
            python3 weeks.py                          # no week highlighted
        """,
    )

    parser.add_argument(
        "-w",
        "--week",
        type=int,
        default=None,
        help="Week number to highlight (starts from 1)",
    )

    parser.add_argument(
        "-t",
        "--theme",
        choices=["dark", "light"],
        default="dark",
        help="Color theme: dark or light (default: dark)",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        help="Output filename (default: images/weeks_{theme}.png)",
    )

    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Do not show the plot (only save)",
    )

    return parser.parse_args()
