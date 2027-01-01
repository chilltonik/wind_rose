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
        description="Render a life calendar of 100 years × 52 weeks.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Examples:
            python week.py --week 1211 --theme light
            python week.py --week 1211 --no-show -o my_weeks.png
            python week.py  # calculate from the local reference date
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
        help="Output path (.png or .svg)",
    )

    parser.add_argument(
        "--format",
        choices=("png", "svg"),
        help="Output format (default: inferred from the path, otherwise PNG)",
    )

    parser.add_argument(
        "--scale",
        type=int,
        choices=(1, 2),
        default=1,
        help="PNG export at standard size (1) or double resolution (2)",
    )

    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Do not show the plot (only save)",
    )

    return parser.parse_args()
