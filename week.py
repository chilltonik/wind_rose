import logging

import matplotlib.pyplot as plt

from weeks.config import THEMES, WEEKS_PER_ROW, YEARS, pct_format
from weeks.data import target
from weeks.drawing import draw_grid, draw_header, draw_labels
from weeks.helpers import parse_arguments, weeks_between


def main() -> None:
    args = parse_arguments()

    # Calculate current week
    if args.week is not None:
        # Convert to 0-based index and ensure non-negative
        current_week = max(0, args.week - 1)
    else:
        # Use real current week if not specified
        current_week = weeks_between(target)

    theme = THEMES[args.theme]
    total_weeks = YEARS * WEEKS_PER_ROW

    # Set up figure dimensions

    fig_w = (
        WEEKS_PER_ROW * pct_format["cell"]
        + pct_format["pad_left"]
        + pct_format["pad_right"]
    ) / 72
    fig_h = (
        YEARS * pct_format["cell"]
        + pct_format["pad_top"]
        + pct_format["pad_bottom"]
    ) / 72

    fig = plt.figure(figsize=(fig_w, fig_h), dpi=144, facecolor=theme.bg)

    ax = fig.add_axes([
        pct_format["pad_left"] / (fig_w * 72),
        pct_format["pad_bottom"] / (fig_h * 72),
        WEEKS_PER_ROW * pct_format["cell"] / (fig_w * 72),
        YEARS * pct_format["cell"] / (fig_h * 72),
    ])
    ax.set_facecolor(theme.panel)
    ax.set_xlim(0, WEEKS_PER_ROW)
    ax.set_ylim(0, YEARS)
    ax.set_aspect("equal")
    ax.axis("off")

    fig_h_pts = fig_h * 72
    draw_grid(ax, theme, current_week, total_weeks)
    draw_labels(ax, theme)
    draw_header(fig, theme, current_week, total_weeks, fig_h_pts)

    # Determine output filename
    if args.output:
        out = args.output
        # Ensure .png extension
        if not out.endswith(".png"):
            out += ".png"
    else:
        out = f"images/weeks_{args.theme}.png"

    # Save figure
    plt.savefig(out, dpi=144, bbox_inches="tight", facecolor=theme.bg)
    logging.info(f"Saved → {out}")

    # Show if not disabled
    if not args.no_show:
        plt.show()


# Usage examples:
# python3 weeks.py -w 1211 -t light
# python3 weeks.py --week 1211 --theme dark --output my_weeks.png
# python3 weeks.py --help
# python3 weeks.py -t light |& tee logs/weeks.log
if __name__ == "__main__":
    main()
