import matplotlib.patches as mpatches
from matplotlib.axes import Axes

from weeks.config import WEEKS_PER_ROW, YEARS
from weeks.helpers import hex_to_rgb, lerp
from weeks.themes import Theme


def draw_grid(
    ax: Axes, theme: Theme, current_week: int | None, scale: float
) -> None:
    ax.set_facecolor(theme.panel)
    ax.set_xlim(0, WEEKS_PER_ROW)
    ax.set_ylim(0, YEARS)
    ax.set_aspect("equal")
    ax.axis("off")

    past_rgb = hex_to_rgb(theme.past_a)
    maturity_rgb = hex_to_rgb(theme.past_b)
    future_rgb = hex_to_rgb(theme.future)
    future_border_rgb = hex_to_rgb(theme.future_border)
    current_rgb = hex_to_rgb(theme.current)

    cell_fill = 0.72  # filled cell size (gap = 0.28 of cell)
    future_fill = 0.65  # empty cell slightly smaller
    radius = 0.07  # corner rounding

    for year_idx in range(YEARS):
        row = YEARS - 1 - year_idx
        if year_idx and year_idx % 10 == 0:
            ax.axhline(
                row + 1,
                color=theme.label,
                linewidth=(0.85 if year_idx == YEARS // 2 else 0.4) * scale,
                alpha=0.65,
                zorder=1,
            )

        for week_idx in range(WEEKS_PER_ROW):
            absolute = year_idx * WEEKS_PER_ROW + week_idx
            cx = week_idx + 0.5
            cy = row + 0.5

            is_current = current_week is not None and absolute == current_week
            if is_current:
                size = cell_fill * 1.18
                color = current_rgb
                alpha = 1.0
                lw = 0.0
                ec = None
            elif current_week is not None and absolute < current_week:
                t = absolute / max(current_week, 1)
                color = lerp(past_rgb, maturity_rgb, t)
                alpha = 0.45 + 0.55 * (t**0.35)
                size = cell_fill
                lw = 0.0
                ec = None
            else:
                color = future_rgb
                alpha = 1.0
                size = future_fill
                lw = 0.4
                ec = future_border_rgb

            rect = mpatches.FancyBboxPatch(
                (cx - size / 2, cy - size / 2),
                size,
                size,
                boxstyle=f"round,pad={radius}",
                linewidth=lw * scale,
                edgecolor=ec,
                facecolor=color,
                alpha=alpha,
                zorder=2,
            )
            ax.add_patch(rect)

    _draw_labels(ax, theme, scale)


def _draw_labels(ax: Axes, theme: Theme, scale: float) -> None:
    for year in (1, *range(5, YEARS + 1, 5)):
        # Label the first row below the divider instead of the last above it.
        if year == YEARS // 2:
            year += 1
        ax.text(
            -0.55,
            YEARS - year + 0.5,
            str(year),
            ha="right",
            va="center",
            fontsize=7.5 * scale,
            color=theme.label,
        )

    for week in (1, *range(8, WEEKS_PER_ROW, 8), WEEKS_PER_ROW):
        ax.text(
            week - 0.5,
            -0.7,
            str(week),
            ha="center",
            va="top",
            fontsize=7.5 * scale,
            color=theme.label,
        )


def draw_header(
    ax: Axes,
    theme: Theme,
    current_week: int | None,
    total_weeks: int,
    scale: float,
) -> None:
    ax.text(
        0.5,
        0.982,
        f"{YEARS} years in weeks",
        ha="center",
        va="top",
        fontsize=14 * scale,
        color=theme.title,
        fontweight="bold",
        transform=ax.transAxes,
    )

    if current_week is None:
        ax.text(
            0.5,
            0.918,
            f"{total_weeks:,} weeks",
            ha="center",
            va="top",
            fontsize=10 * scale,
            color=theme.subtitle,
            transform=ax.transAxes,
        )
        return

    weeks_done = current_week + 1
    weeks_left = max(0, total_weeks - weeks_done)
    progress = min(1.0, weeks_done / total_weeks)
    year_index, week_index = divmod(current_week, WEEKS_PER_ROW)

    ax.text(
        0.5,
        0.939,
        f"Week {weeks_done:,} of {total_weeks:,}  ·  {progress:.1%}\n"
        f"Year {year_index + 1}, week {week_index + 1}  ·  "
        f"{weeks_left:,} weeks left",
        ha="center",
        va="top",
        fontsize=9 * scale,
        color=theme.subtitle,
        linespacing=1.45,
        transform=ax.transAxes,
    )

    bar_left, bar_bottom = 0.14, 0.865
    bar_width, bar_height = 0.72, 0.008
    for width, color in (
        (bar_width, theme.bar_todo),
        (bar_width * progress, theme.bar_done),
    ):
        ax.add_artist(
            mpatches.Rectangle(
                (bar_left, bar_bottom),
                width,
                bar_height,
                facecolor=color,
                linewidth=0,
                transform=ax.transAxes,
            )
        )
