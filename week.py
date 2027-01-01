import logging
from importlib import import_module
from pathlib import Path

import matplotlib.pyplot as plt

from weeks.config import (
    LAYOUT_SIZE,
    PNG_DPI,
    PNG_SIZE,
    THEMES,
    WEEKS_PER_ROW,
    YEARS,
)
from weeks.drawing import draw_grid, draw_header
from weeks.helpers import parse_arguments, weeks_between


def main() -> None:
    args = parse_arguments()

    # Calculate current week
    if args.week is not None:
        # Convert to 0-based index and ensure non-negative
        current_week = max(0, args.week - 1)
    else:
        # Use real current week if not specified
        try:
            target = import_module("weeks.data").target
        except ModuleNotFoundError as error:
            if error.name != "weeks.data":
                raise
            raise SystemExit(
                "Set target in weeks/data.py or pass --week."
            ) from error
        current_week = weeks_between(target)

    theme = THEMES[args.theme]
    total_weeks = YEARS * WEEKS_PER_ROW

    width, height = PNG_SIZE
    fig_w, fig_h = width / PNG_DPI, height / PNG_DPI
    layout_w, layout_h = LAYOUT_SIZE
    layout_scale = min(width / layout_w, height / layout_h)
    x_scale = layout_scale / width
    y_scale = layout_scale / height
    layout_left = (1 - layout_w * x_scale) / 2
    layout_bottom = (1 - layout_h * y_scale) / 2

    left_margin = 25
    right_margin = 9
    bottom_margin = 22
    grid_w = layout_w - left_margin - right_margin
    grid_h = grid_w * YEARS / WEEKS_PER_ROW

    fig = plt.figure(figsize=(fig_w, fig_h), dpi=PNG_DPI, facecolor=theme.bg)

    header = fig.add_axes((
        layout_left,
        layout_bottom,
        layout_w * x_scale,
        layout_h * y_scale,
    ))
    header.axis("off")
    draw_header(header, theme, current_week, total_weeks, layout_scale)

    ax = fig.add_axes((
        layout_left + left_margin * x_scale,
        layout_bottom + bottom_margin * y_scale,
        grid_w * x_scale,
        grid_h * y_scale,
    ))
    draw_grid(ax, theme, current_week, layout_scale)

    requested_path = Path(args.output) if args.output else None
    inferred_svg = requested_path and requested_path.suffix.lower() == ".svg"
    export_format = args.format or ("svg" if inferred_svg else "png")
    scale = args.scale if export_format == "png" else 1
    suffix = "_2x" if scale == 2 else ""
    extension = f".{export_format}"
    out = requested_path or Path(
        f"images/weeks_{args.theme}{suffix}{extension}"
    )
    if out.suffix.lower() != extension:
        out = out.with_name(out.name + extension)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Save figure
    with plt.rc_context({"savefig.bbox": None}):
        fig.savefig(
            out, format=export_format, dpi=PNG_DPI * scale, facecolor=theme.bg
        )
    logging.getLogger(__name__).info("Saved %s", out)

    # Show if not disabled
    if not args.no_show:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
