"""Generate the worked example showing how to read one Figure 4 alloy row."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd

import make_dib_figures as dib


OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else dib.OUT
OUT.mkdir(parents=True, exist_ok=True)

FIELDS = [
    ("Cold Roll Success", "Cold roll", "flag"),
    ("Recrystallization Success", "Recryst.", "flag"),
    ("XRD Phase", "XRD", "phase"),
    ("note_code", "Note", "note"),
    ("EDS_Ni", "EDS", "value"),
    ("Grain Size(µm)", "Grain size", "value"),
    ("Hardness, HV", "HV", "value"),
    ("Yield Strength (MPa)", "YS", "value"),
    ("UTS_True (Mpa)", "UTS", "value"),
    ("UTS/YS", "UTS/YS", "value"),
    ("Elong_T (%)", "Elong_T", "value"),
    ("Hardness (GPa) SRJT", "H", "value"),
    ("Modulus (GPa) SRJT", "E", "value"),
    ("SRS,SRJT", "SRS", "value"),
    ("Avg HDYN/HQS", "Hdyn/Hqs", "value"),
    ("Rate Sensitivity Exponent (M)", "M", "value"),
    ("Depth of Penetration (mm) FE_Sim", "DoP", "value"),
]

row = dib.df[dib.df["Alloy Name"] == "BBA02"].iloc[0]

fig, ax = plt.subplots(figsize=(7.6, 1.22))
ax.set_xlim(-2.1, len(FIELDS) + 0.4)
ax.set_ylim(-0.15, 1.72)
ax.axis("off")

ax.text(-0.25, 0.50, "BBA02", ha="right", va="center",
        fontsize=8.5, family="DejaVu Sans Mono", weight="bold", color=dib.INK)

for index, (column, label, kind) in enumerate(FIELDS):
    ax.text(index + 0.5, 1.05, label, ha="center", va="bottom",
            rotation=90, fontsize=6.4, color=dib.INK2)
    value = row[column]
    rect = dict(xy=(index + 0.08, 0.08), width=0.84, height=0.84)
    if kind == "flag":
        if value == 1:
            ax.add_patch(Rectangle(**rect, fc=dib.FCC_C, ec=dib.FCC_C))
        elif value == 0:
            ax.add_patch(Rectangle(**rect, fc="white", ec=dib.SIG_C, lw=1.4))
        else:
            ax.add_patch(Rectangle(**rect, fc=dib.BLANK, ec=dib.BLANK))
    elif kind == "phase":
        color = dib.FCC_C if value == "FCC" else dib.SIG_C if value == "FCC+σ" else dib.BLANK
        ax.add_patch(Rectangle(**rect, fc=color, ec=color))
    elif kind == "note":
        ax.add_patch(Rectangle(**rect, fc="white", ec=dib.RULE, lw=0.7))
        ax.text(index + 0.5, 0.50, value, ha="center", va="center",
                fontsize=8.5, weight="bold", color=dib.INK)
    else:
        recorded = pd.notna(pd.to_numeric(value, errors="coerce"))
        color = dib.VAL_C if recorded else dib.BLANK
        ax.add_patch(Rectangle(**rect, fc=color, ec="white", lw=0.45))

name = "Fig4_record_coverage_worked_example_graphic"
fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.04, facecolor="white")
fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.04,
            facecolor="white", dpi=300)
plt.close(fig)
print("written to", OUT)
