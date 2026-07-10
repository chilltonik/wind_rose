from dataclasses import dataclass


@dataclass
class Theme:
    bg: str
    panel: str  # grid background
    past_a: str  # gradient start (early weeks)
    past_b: str  # gradient end (recent weeks)
    future: str
    future_border: str  # subtle border on empty cells
    current: str
    label: str  # axis labels
    title: str
    subtitle: str
    bar_done: str
    bar_todo: str


DARK = Theme(
    bg="#111114",
    panel="#111114",
    past_a="#2563b0",  # deep blue – early
    past_b="#16a34a",  # forest green – later
    future="#1c1c22",
    future_border="#2a2a36",
    current="#facc15",  # gold
    label="#3d3d52",
    title="#d4d4e8",
    subtitle="#4a4a62",
    bar_done="#2563b0",
    bar_todo="#22222e",
)

LIGHT = Theme(
    bg="#f5f4f0",
    panel="#f5f4f0",
    past_a="#1d4ed8",  # royal blue – early
    past_b="#15803d",  # deep green – later
    future="#dddbd5",
    future_border="#c8c5bc",
    current="#dc2626",  # red accent
    label="#9a9888",
    title="#1a1a2e",
    subtitle="#7a7868",
    bar_done="#1d4ed8",
    bar_todo="#ccc9c0",
)
