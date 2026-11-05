"""Standalone prototype derived from panel (b) of the current Figure 1."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("figures")
OUT.mkdir(parents=True, exist_ok=True)

INK = "#111111"
INK2 = "#4d4c49"
RULE = "#d9d8d4"
COLORS = {
    "campaign": "#2a78d6",
    "route": "#7a5cc4",
    "iteration": "#eb6834",
    "alloy": "#1baf7a",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "pdf.fonttype": 42,
    "figure.facecolor": "white",
})

fig, ax = plt.subplots(figsize=(7.2, 2.55))
ax.set_xlim(0, 100)
ax.set_ylim(0, 34)
ax.axis("off")

ax.text(1.5, 32.4, "Sample identifier: 3 letters + 2 digits",
        ha="left", va="top", fontsize=11.0, weight="bold", color=INK)
ax.text(1.5, 29.0, "The identifier records the campaign, processing route, iteration, and alloy number.",
        ha="left", va="top", fontsize=7.2, color=INK2)

segments = [
    ("B", "campaign", "campaign", "B = second\ncampaign", 2.0, 14.5),
    ("B", "route", "processing route", "A = hot forged\nB = cold rolled", 18.0, 14.5),
    ("A", "iteration", "iteration", "A, B, C =\niteration 0, 1, 2", 34.0, 14.5),
    ("01", "alloy", "alloy number", "01–99, one per\ncandidate alloy", 50.0, 18.0),
]

for token, key, label, note, x, width in segments:
    color = COLORS[key]
    ax.text(x + width / 2, 25.8, label, ha="center", va="center",
            fontsize=7.1, weight="bold", color=color)
    ax.add_patch(FancyBboxPatch(
        (x, 15.2), width, 8.3,
        boxstyle="round,pad=0,rounding_size=0.9",
        fc=color + "22", ec=color, lw=1.35,
    ))
    ax.text(x + width / 2, 19.35, token, ha="center", va="center",
            fontsize=16.5, weight="bold", family="DejaVu Sans Mono", color=color)
    ax.text(x + width / 2, 13.6, note, ha="center", va="top",
            fontsize=6.6, color=INK2, linespacing=1.16)

ax.plot([71.0, 71.0], [5.0, 27.0], color=RULE, lw=0.8)
ax.text(74.0, 26.0, "Examples", ha="left", va="center",
        fontsize=7.6, weight="bold", color=INK)

examples = [
    ("BBA01", "campaign 2 · cold rolled\niteration 0 · alloy 01"),
    ("BAA01", "campaign 2 · hot forged\niteration 0 · same nominal composition as BBA01"),
]
for (code, description), y in zip(examples, [21.8, 12.2]):
    ax.text(74.0, y, code, ha="left", va="top", fontsize=8.0,
            family="DejaVu Sans Mono", weight="bold", color=INK)
    ax.text(74.0, y - 2.5, description, ha="left", va="top",
            fontsize=6.4, color=INK2, linespacing=1.15)

name = "FigX_sample_identifier_prototype"
fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.04, facecolor="white")
fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.04,
            facecolor="white", dpi=300)
plt.close(fig)
print("written to", OUT)
