"""Fig. 5 (Data in Brief): method-centric organization and naming of the raw data files."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
INK, INK2, MUTED, RULE = "#111111", "#4d4c49", "#8c8b87", "#d9d8d4"
C = {"iter": "#2a78d6", "fab": "#7a5cc4", "batch": "#eb6834", "sample": "#1baf7a", "method": "#c2185b"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "pdf.fonttype": 42,
                     "figure.facecolor": "white"})

fig, ax = plt.subplots(figsize=(6.6, 7.0))
ax.set_xlim(0, 100); ax.set_ylim(0, 106); ax.axis("off")


def node(x, y, w, h, text, col, sub=None, fs=8.5, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=col + "22", ec=col, lw=1.2))
    ax.text(x + w / 2, y + h / 2 + (0.9 if sub else 0), text, ha="center", va="center", fontsize=fs,
            weight="bold" if bold else "normal", color=INK)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 1.6, sub, ha="center", va="center", fontsize=6.4, color=INK2)


def elbow(x0, y0, x1, y1):
    xm = (x0 + x1) / 2
    ax.plot([x0, xm, xm, x1], [y0, y0, y1, y1], color=MUTED, lw=0.8)


# ---- panel (a): folder hierarchy ----
ax.text(0, 104.5, "(a) Folder hierarchy", fontsize=9.5, weight="bold", va="top")
levels = [("Iteration code", "iter"), ("Fabrication", "fab"), ("Production\nbatch", "batch"),
          ("Sample", "sample"), ("Method folder", "method")]
xs = [1, 19, 37, 55, 76]
for (lab, k), x in zip(levels, xs):
    ax.text(x + 7.5 if k != "method" else x + 9, 99.3, lab, ha="center", va="center", fontsize=7,
            color=C[k], weight="bold", linespacing=1.0)
yc = 82
node(xs[0], yc - 3, 15, 6, "BBA", C["iter"], "see (b)")
node(xs[1], yc - 3, 15, 6, "VAM", C["fab"], "arc melting")
node(xs[2], yc - 3, 15, 6, "A", C["batch"], "batch label")
elbow(16, yc, 19, yc); elbow(34, yc, 37, yc)
samples = [("BBA01", 91), ("BBA02", 82), ("…", 73)]
for s, y in samples:
    if s == "…":
        ax.text(xs[3] + 7.5, y, "…", ha="center", va="center", fontsize=10, color=INK2)
    else:
        node(xs[3], y - 3, 15, 6, s, C["sample"])
    elbow(52, yc, 55, y)
methods = ["Design", "Synthesis", "SEM", "Tensile", "NI", "…"]
ym = [94.5, 89.5, 84.5, 79.5, 74.5, 69.5]
for m, y in zip(methods, ym):
    if m == "…":
        ax.text(xs[4] + 9, y, "…", ha="center", va="center", fontsize=10, color=INK2)
    else:
        node(xs[4], y - 2.1, 18, 4.2, m, C["method"], fs=7.6, bold=False)
    elbow(70, 91, 76, y)
ax.text(xs[4] + 9, 65.2, "+ <method>-details.json\nin each method folder", ha="center", va="top",
        fontsize=6.4, color=INK2, linespacing=1.15)
ax.text(xs[3] + 7.5, 68.6, "each sample code\nhas an IGSN, e.g.\nBBA01 = TMAMAK00097", ha="center", va="top",
        fontsize=6.3, color=C["sample"], linespacing=1.15)

# ---- panel (b): sample identifier ----
ax.plot([0, 100], [58.5, 58.5], color=RULE, lw=0.8)
ax.text(0, 56.5, "(b) Sample identifier: 3 letters + 2 digits", fontsize=9.5, weight="bold", va="top")
code = [("B", "iter", "campaign", "B = second\ncampaign"),
        ("B", "fab", "processing route", "A = hot forged\nB = cold rolled"),
        ("A", "batch", "iteration", "A, B, C =\niteration 0, 1, 2"),
        ("01", "sample", "alloy number", "01–99, one per\ncandidate alloy")]
cx = 6
for ch, k, lab, note in code:
    w = 13 if len(ch) == 1 else 17
    ax.add_patch(FancyBboxPatch((cx, 38.5), w, 9, boxstyle="round,pad=0,rounding_size=1.0",
                                fc=C[k] + "22", ec=C[k], lw=1.4))
    ax.text(cx + w / 2, 43, ch, ha="center", va="center", fontsize=15, weight="bold",
            family="DejaVu Sans Mono", color=C[k])
    ax.text(cx + w / 2, 50.2, lab, ha="center", va="center", fontsize=7, weight="bold", color=C[k])
    ax.text(cx + w / 2, 36.8, note, ha="center", va="top", fontsize=6.4, color=INK2, linespacing=1.15)
    cx += w + 2.5
ax.text(72, 49.5, "Examples", fontsize=7.4, weight="bold", va="center")
for yy, code_, desc in [(45.5, "BBA01", "campaign 2, cold rolled,\niteration 0, alloy 01"),
                        (39.0, "BAA01", "campaign 2, hot forged;\nsame composition as BBA01")]:
    ax.text(72, yy, code_, fontsize=7.2, va="top", family="DejaVu Sans Mono", weight="bold", color=INK)
    ax.text(81.5, yy, desc, fontsize=6.4, va="top", color=INK2, linespacing=1.15)

# ---- panel (c): file name anatomy ----
ax.plot([0, 100], [27.5, 27.5], color=RULE, lw=0.8)
ax.text(0, 25.5, "(c) Measurement-file name", fontsize=9.5, weight="bold", va="top")
parts = [("<SampleID>", "sample", "BBA01", "sample code;\nlinked to its IGSN"),
         ("_<Synthesis>", "fab", "_VAM", "fabrication\nmethod"),
         ("_<Technique>", "method", "_Tensile", "method folder /\ntechnique"),
         ("[_<Subsample>]", "batch", "_T1", "optional: specimen\n(child IGSN)"),
         ("[_…]", "iter", "", "optional\nqualifiers")]
x = 14
widths = [18, 19, 19, 20, 8]
for (p, k, ex, note), w in zip(parts, widths):
    ax.add_patch(FancyBboxPatch((x, 13), w - 1.2, 5.5, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=C[k] + "22", ec=C[k], lw=1.1))
    ax.text(x + (w - 1.2) / 2, 15.75, p, ha="center", va="center", fontsize=7.6, family="DejaVu Sans Mono",
            color=INK)
    ax.text(x + (w - 1.2) / 2, 11.3, note, ha="center", va="top", fontsize=6.3, color=INK2, linespacing=1.1)
    if ex:
        ax.text(x + (w - 1.2) / 2, 20.6, ex, ha="center", va="center", fontsize=7.6,
                family="DejaVu Sans Mono", color=C[k], weight="bold")
    x += w
ax.text(0.5, 20.6, "example*", ha="left", va="center", fontsize=6.8, color=MUTED, style="italic")
ax.text(0.5, 15.75, "pattern", ha="left", va="center", fontsize=6.8, color=MUTED, style="italic")
ax.text(50, 1.0, "*illustrative. Convention from Section 2.7 of the related article and Sections 4.3–4.4 of its Supplementary Information.",
        ha="center", va="bottom", fontsize=6.3, color=INK2)

for ext, kw in [("pdf", {}), ("png", {"dpi": 600}), ("tif", {"dpi": 600, "pil_kwargs": {"compression": "tiff_lzw"}})]:
    fig.savefig(OUT / f"Fig5_file_structure.{ext}", bbox_inches="tight", facecolor="white", **kw)
print("ok")
