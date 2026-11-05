"""Data in Brief figures 2 and 4--6, drawn from the Year-2 rows of HTMDEC_Y2_db.xlsx.

Usage (from the repository root):
    python scripts/make_dib_figures.py [path/to/HTMDEC_Y2_db.xlsx] [out_dir]
Defaults: data/original/HTMDEC_Y2_db.xlsx and figures/.

Each figure is written as vector PDF (fonts embedded) and as 600 dpi PNG and TIFF.
No value is imputed, smoothed or edited. Blank cells stay blank. Processing flags and
XRD phase labels are plotted exactly as recorded; a missing phase label is shown as
"not recorded", never as a negative (non-FCC) outcome.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "original" / "HTMDEC_Y2_db.xlsx"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------- style ----------------
INK, INK2, MUTED, RULE, BLANK = "#111111", "#4d4c49", "#8c8b87", "#d9d8d4", "#ecebe7"
BATCH_COL = {"BAA": "#7a7975", "BBA": "#2a78d6", "BBB": "#eb6834", "BBC": "#1baf7a"}
BATCHES = ["BAA", "BBA", "BBB", "BBC"]
FCC_C, SIG_C, VAL_C = "#2f2f2f", "#8e3fb0", "#7d7c78"   # phase FCC, sigma / failed flag, value present
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42, "figure.facecolor": "white",
})

# ---------------- data ----------------
raw = pd.read_excel(SRC, sheet_name="Sheet1")
raw.columns = [str(c).replace("\xa0", " ").strip() for c in raw.columns]
df = raw[raw["Year"] == 2].copy().reset_index(drop=True)
ELEM = ["Al", "Co", "Cr", "Cu", "Fe", "Mn", "Ni", "V"]
for e in ELEM:
    df[f"EDS_{e}"] = pd.to_numeric(df[f"EDS Measured Atomic % {e}"], errors="coerce")
    df[e] = pd.to_numeric(df[e], errors="coerce")
RX_COL = [c for c in df.columns if c.startswith("Recrystallization Temp")][0]

def num(c):
    return pd.to_numeric(df[c], errors="coerce")

# (value column, SD column or None, panel title, unit)
PROPS = [
    ("Yield Strength (MPa)", "SD, YS", "Yield strength", "MPa"),
    ("UTS_True (Mpa)", "SD, UTS", "Ultimate tensile strength", "MPa"),
    ("UTS/YS", "SD, UTS/YS", "UTS/YS", "–"),
    ("Elong_T (%)", "SD, Elong%", "Strain at UTS (Elong_T)", "%"),
    ("Hardness, HV", "SD, HV", "Vickers hardness", "HV1"),
    ("Grain Size(µm)", "SD, Grain Size(µm)", "Mean grain size", "µm"),
    ("Hardness (GPa) SRJT", "SD, Hardness", "Nanoindentation hardness", "GPa"),
    ("Modulus (GPa) SRJT", "SD, Modulus", "Nanoindentation modulus", "GPa"),
    ("SRS,SRJT", "SD, SRS,SRJT", "Strain-rate sensitivity", "–"),
    ("Avg HDYN/HQS", "Std, Hdyn/Hqs", r"$H_\mathrm{dyn}/H_\mathrm{qs}$", "–"),
    ("Rate Sensitivity Exponent (M)", None, r"Cowper–Symonds $M$ (model)", "–"),
    ("Depth of Penetration (mm) FE_Sim", None, "Simulated DoP (model)", "mm"),
]


def note_code(s):
    s = str(s) if pd.notna(s) else ""
    if "Failed cold rolling" in s: return "F"
    if "Secondary Phase" in s: return "σ"
    if "Kolsky" in s: return "K"
    if "Remade" in s: return "R"
    return ""


df["note_code"] = df["Notes"].map(note_code)


def save(fig, name, pad_inches=0.1):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=pad_inches, facecolor="white")
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=pad_inches,
                facecolor="white", dpi=600)
    (OUT / "tiff_600dpi").mkdir(exist_ok=True)
    fig.savefig(OUT / "tiff_600dpi" / f"{name}.tif", bbox_inches="tight", pad_inches=pad_inches,
                facecolor="white", dpi=600,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def phase_counts(sub):
    ph = sub["XRD Phase"]
    return (ph == "FCC").sum(), ph.astype(str).str.contains("σ").sum(), ph.isna().sum()


# ======================= Fig. 2  scope =======================
def fig2():
    fig, ax = plt.subplots(figsize=(6.4, 5.15))
    ax.set_xlim(0, 100); ax.set_ylim(0, 72); ax.axis("off")

    def card(x, y, w, h, edge, lw=0.9, face="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                    fc=face, ec=edge, lw=lw))

    def link(x0, y0, x1, y1):
        ym = (y0 + y1) / 2
        ax.plot([x0, x0, x1, x1], [y0, ym, ym, y1], color=MUTED, lw=0.8)

    card(20, 63, 60, 8, INK2)
    workbook_title = HPacker(children=[
        TextArea("Project workbook ", textprops={"fontfamily": "DejaVu Sans", "fontsize": 8.5,
                                                  "fontweight": "bold"}),
        TextArea("HTMDEC_Y2_db.xlsx", textprops={"fontfamily": "DejaVu Sans Mono", "fontsize": 8.5,
                                                  "fontweight": "bold"}),
    ], align="center", pad=0, sep=0)
    ax.add_artist(AnnotationBbox(workbook_title, (50, 68.6), frameon=False,
                                 box_alignment=(0.5, 0.5)))
    ax.text(50, 65.0, f"{len(raw)} alloy records × {raw.shape[1]} columns", ha="center", va="center",
            fontsize=7.5, color=INK2)
    card(3, 49, 36, 8, RULE)
    ax.text(21, 54.6, f"Year 1: {(raw['Year'] == 1).sum()} records", ha="center", va="center",
            weight="bold", color=MUTED)
    ax.text(21, 51.0, "AAA–AAE; published with [2]", ha="center", va="center", fontsize=6.8, color=MUTED)
    card(58, 49, 39, 8, INK, lw=1.1)
    ax.text(77.5, 54.6, f"Year 2: {len(df)} records", ha="center", va="center", weight="bold")
    ax.text(77.5, 51.0, "described in this article", ha="center", va="center", fontsize=6.8, color=INK2)
    link(50, 63, 21, 57); link(50, 63, 77.5, 57)

    route = {"BAA": ["hot forged ~65%", "RX 925 °C, 0.5 h"],
             "BBA": ["cold rolled ~60%", "RX 950 °C, 0.5 h"],
             "BBB": ["cold rolled ~60%", "RX 950 °C, 0.5 h"],
             "BBC": ["cold rolled ~60%", "RX 950 °C, 0.5 h"]}
    sel = {"BAA": "IT0 seed-set\ncounterparts", "BBA": "IT0 seed set\n(diversity sampled)",
           "BBB": "BO, TCHEA6 screen", "BBC": "BO, TCHEA7 screen"}
    w, gap, x0, y0, h = 23, 1.5, 1.5, 14, 30
    for i, b in enumerate(BATCHES):
        x = x0 + i * (w + gap)
        sub = df[df["Iteration"] == b]
        card(x, y0, w, h, BATCH_COL[b], lw=1.5)
        ax.add_patch(Rectangle((x, y0 + h - 5.2), w, 5.2, fc=BATCH_COL[b], ec="none", alpha=0.14))
        ax.text(x + w / 2, y0 + h - 2.6, f"{b} · {len(sub)}", ha="center", va="center",
                weight="bold", fontsize=8.6)
        ax.text(x + w / 2, y0 + h - 7.6, sel[b], ha="center", va="center", fontsize=6.4,
                color=INK, linespacing=1.05)
        ax.text(x + w / 2, y0 + h - 12.6, "\n".join(route[b]), ha="center", va="center",
                fontsize=6.6, color=INK2, linespacing=1.15)
        # phase outcome bar
        f, s, n0 = phase_counts(sub)
        bx, by, bw, bh = x + 1.5, y0 + 9.6, w - 3, 2.6
        tot = len(sub); cx = bx
        for cnt, col in [(f, FCC_C), (s, SIG_C), (n0, BLANK)]:
            if cnt:
                ww = bw * cnt / tot
                ax.add_patch(Rectangle((cx, by), ww, bh, fc=col, ec="white", lw=0.6))
                cx += ww
        ax.text(x + w / 2, by - 1.2, f"FCC {f} · σ {s} · none {n0}", ha="center", va="top",
                fontsize=6.3, color=INK)
        # property coverage
        cov = [("Tension", num("Yield Strength (MPa)")), ("HSR", num("Avg HDYN/HQS")),
               ("M", num("Rate Sensitivity Exponent (M)")), ("DoP", num("Depth of Penetration (mm) FE_Sim"))]
        m = df["Iteration"] == b
        txt = " · ".join(f"{k} {int(v[m].notna().sum())}" for k, v in cov[:2]) + "\n" + \
              " · ".join(f"{k} {int(v[m].notna().sum())}" for k, v in cov[2:])
        ax.text(x + w / 2, y0 + 3.4, txt, ha="center", va="center", fontsize=6.3, color=INK2,
                linespacing=1.25)
        link(77.5, 49, x + w / 2, y0 + h)

    # same-composition arrow
    ax.annotate("", xy=(x0 + w + gap + 0.2, y0 + h - 2.6), xytext=(x0 + w - 0.2, y0 + h - 2.6),
                arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.8, shrinkA=0, shrinkB=0))
    # cohort bracket
    xa, xb, yb = x0 + w + gap, x0 + 4 * w + 3 * gap, 11.5
    ax.plot([xa, xa, xb, xb], [yb + 1.2, yb, yb, yb + 1.2], color=INK, lw=0.8)
    ax.text((xa + xb) / 2, yb - 1.3, "48 designed alloys analysed in [1]: BBA01–16, BBB01–16, BBC01–16",
            ha="center", va="top", fontsize=6.8)
    ax.text((xa + xb) / 2, yb - 4.8, "BBA17–BBA19: off-target (weighing errors), kept as additional data",
            ha="center", va="top", fontsize=6.2, color=INK2)
    phase_handles = [Patch(fc=FCC_C, label="FCC"), Patch(fc=SIG_C, label="FCC+σ"),
                     Patch(fc=BLANK, label="not recorded (brittle, not analysed)")]
    ax.legend(handles=phase_handles, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3,
              frameon=False, fontsize=6.8, handlelength=1.2, columnspacing=1.2)

    batch_handles = [
        Patch(fc=BATCH_COL["BAA"], alpha=0.75,
              label="BAA — IT0 seed-set counterparts (hot forged)"),
        Patch(fc=BATCH_COL["BBA"], alpha=0.75,
              label="BBA — IT0 seed set (diversity sampled; cold rolled)"),
        Patch(fc=BATCH_COL["BBB"], alpha=0.75, label="BBB — iteration 1 (BRAVE BO)"),
        Patch(fc=BATCH_COL["BBC"], alpha=0.75, label="BBC — iteration 2 (BRAVE BO, TCHEA7)"),
    ]
    fig.legend(handles=batch_handles, title="Batch-prefix key", loc="lower center",
               bbox_to_anchor=(0.5, -0.035), ncol=2, frameon=True, fancybox=False,
               edgecolor=RULE, fontsize=6.8, title_fontsize=7.2,
               handlelength=1.2, columnspacing=1.8)
    save(fig, "Fig2_dataset_scope")


# ======================= Fig. 4  record coverage =======================
GROUPS = [
    ("Process", [("Cold Roll Success", "Cold roll", "flag"), ("Recrystallization Success", "Recryst.", "flag")]),
    ("Phase", [("XRD Phase", "XRD", "phase"), ("note_code", "Note", "note")]),
    ("Comp.", [("EDS_Ni", "EDS", "val")]),
    ("Micro.", [("Grain Size(µm)", "Grain size", "val"), ("Hardness, HV", "HV", "val")]),
    ("Tension", [("Yield Strength (MPa)", "YS", "val"), ("UTS_True (Mpa)", "UTS", "val"),
                 ("UTS/YS", "UTS/YS", "val"), ("Elong_T (%)", "Elong_T", "val")]),
    ("Indentation", [("Hardness (GPa) SRJT", "H", "val"), ("Modulus (GPa) SRJT", "E", "val"),
                     ("SRS,SRJT", "SRS", "val"), ("Avg HDYN/HQS", "Hdyn/Hqs", "val")]),
    ("Model", [("Rate Sensitivity Exponent (M)", "M", "val"),
               ("Depth of Penetration (mm) FE_Sim", "DoP", "val")]),
]


def fig4():
    cols, xs, gx, x = [], [], [], 0.0
    for g, items in GROUPS:
        start = x
        for c in items:
            cols.append(c); xs.append(x); x += 1
        gx.append((g, start, x - 1)); x += 0.45
    panels = [["BAA", "BBA"], ["BBB", "BBC"]]
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 9.4), gridspec_kw=dict(wspace=0.32))
    fig.subplots_adjust(left=0.08, right=0.99, top=0.96, bottom=0.15, wspace=0.24)
    for ax, grp in zip(axes, panels):
        y, rows = 0, []
        bands = []
        for b in grp:
            sub = df[df["Iteration"] == b]
            s0 = y
            for _, r in sub.iterrows():
                rows.append((r, y)); y += 1
            bands.append((b, s0, y - 1)); y += 1.6
        for r, yy in rows:
            for (c, _, kind), xx in zip(cols, xs):
                v = r[c]
                rect = dict(xy=(xx + 0.07, yy + 0.09), width=0.86, height=0.82)
                if kind == "flag" and pd.isna(v) and r["Iteration"] == "BAA":
                    # BAA: hot forged, so no cold-roll step; RX (925 degC, 0.5 h) is recorded in the
                    # RX temperature/holding-time columns but the success flag was not filled in.
                    if c == "Cold Roll Success":
                        ax.add_patch(Rectangle(**rect, fc="white", ec=VAL_C, lw=0.6))
                        ax.text(xx + 0.5, yy + 0.52, "HF", ha="center", va="center", fontsize=4.6,
                                color=INK2, weight="bold")
                    elif pd.notna(pd.to_numeric(r[RX_COL], errors="coerce")):
                        ax.add_patch(Rectangle(**rect, fc="white", ec=FCC_C, lw=0.8, hatch="//////"))
                    else:
                        ax.add_patch(Rectangle(**rect, fc=BLANK, ec=BLANK))
                elif kind == "flag":
                    if pd.isna(v): ax.add_patch(Rectangle(**rect, fc=BLANK, ec=BLANK))
                    elif v == 1: ax.add_patch(Rectangle(**rect, fc=FCC_C, ec=FCC_C))
                    else: ax.add_patch(Rectangle(**rect, fc="white", ec=SIG_C, lw=1.1))
                elif kind == "phase":
                    fc = FCC_C if v == "FCC" else (SIG_C if isinstance(v, str) else BLANK)
                    ax.add_patch(Rectangle(**rect, fc=fc, ec=fc))
                elif kind == "note":
                    if v:
                        ax.text(xx + 0.5, yy + 0.52, v, ha="center", va="center", fontsize=7,
                                color=SIG_C if v in ("F", "σ") else INK, weight="bold")
                else:
                    fc = VAL_C if pd.notna(pd.to_numeric(v, errors="coerce")) else BLANK
                    ax.add_patch(Rectangle(**rect, fc=fc, ec=fc))
            if r["Alloy Name"] in ("BBA17", "BBA18", "BBA19"):
                ax.text(xs[-1] + 1.25, yy + 0.52, "‡", ha="left", va="center", fontsize=8, color=INK2)
        ax.set_xlim(-0.2, xs[-1] + 1.8); ax.set_ylim(y - 1.4, -0.3)
        ax.set_yticks([yy + 0.5 for _, yy in rows])
        ax.set_yticklabels([r["Alloy Name"] for r, _ in rows], fontsize=7)
        ax.tick_params(axis="y", length=0, pad=2)
        ax.set_xticks([xx + 0.5 for xx in xs])
        ax.set_xticklabels([lab for _, lab, _ in cols], rotation=90, fontsize=7.2)
        ax.xaxis.tick_top(); ax.tick_params(axis="x", length=0, pad=1.5)
        for s in ax.spines.values(): s.set_visible(False)
        for b, s0, s1 in bands:
            ax.plot([-4.3, -4.3], [s0 + 0.1, s1 + 0.9], color=BATCH_COL[b], lw=2.6, clip_on=False,
                    solid_capstyle="butt")
            ax.text(-5.0, (s0 + s1 + 1) / 2, b, rotation=90, ha="center", va="center", fontsize=9.5,
                    weight="bold", clip_on=False)
            # per-batch completeness: number of property cells filled

    handles = [Patch(fc=FCC_C, ec=FCC_C, label="Processing successful (1)"),
               Patch(fc="white", ec=SIG_C, lw=1.1,
                     label="Unsuccessful / incomplete (0)"),
               Patch(fc=FCC_C, ec=FCC_C, label="XRD FCC"),
               Patch(fc=SIG_C, ec=SIG_C, label="XRD FCC+σ"),
               Line2D([], [], marker=r"$\mathsf{HF}$", ls="", color=INK2, ms=9,
                      label="Hot forged; no cold-rolling step (BAA)"),
               Patch(fc="white", ec=FCC_C, lw=0.8, hatch="//////",
                     label="RX completed, no flag (BAA)"),
               Patch(fc=VAL_C, ec=VAL_C, label="Value recorded"),
               Patch(fc=BLANK, ec=BLANK, label="Blank (not recorded)")]
    fig.legend(handles=handles, loc="lower left", ncol=2, mode="expand", frameon=False,
               fontsize=7.6, bbox_to_anchor=(0.055, 0.025, 0.59, 0.115),
               handlelength=1.2, handletextpad=0.45, columnspacing=0.8)
    note_key = ("NOTE COLUMN CODES\n"
                "F   failed cold rolling\n"
                "σ   secondary phase (sigma)\n"
                "R   ingot remade (chemistry)\n"
                "K   no SHPB (Kolsky bar) data\n"
                "‡   off-target (weighing error)")
    fig.text(0.70, 0.083, note_key, ha="left", va="center", fontsize=7.4,
             color=INK2, linespacing=1.20,
             bbox=dict(boxstyle="round,pad=0.45", fc="white", ec=RULE, lw=0.8))
    fig.text(0.35, 0.018, "RX temperatures: BAA 925 °C; BBA–BBC 950 °C; 0.5 h",
             ha="center", va="bottom", fontsize=6.8, color=INK2)
    save(fig, "Fig4_record_coverage")


# ======================= Fig. 5  property values =======================
def offsets(vals, width=0.30):
    order = np.argsort(vals)
    off = np.zeros(len(vals)); k = len(vals)
    if k > 1:
        grid = np.linspace(-width, width, k)
        off[order] = np.array([grid[(i * 7) % k] for i in range(k)])
    return off


def fig5():
    fig, axes = plt.subplots(4, 3, figsize=(6.6, 9.35), gridspec_kw=dict(hspace=0.62, wspace=0.42))
    for ax, (col, sd, title, unit) in zip(axes.flat, PROPS):
        v_all = num(col)
        plotted = {}
        for i, b in enumerate(BATCHES):
            m = (df["Iteration"] == b) & v_all.notna()
            v = v_all[m].values
            names = df.loc[m, "Alloy Name"].values
            x = i + offsets(v)
            plotted[b] = {name: (xx, value) for name, xx, value in zip(names, x, v)}

        # BAA01–16 and BBA01–16 share nominal compositions. Connect a pair
        # only where both records contain the plotted value; BBA17–19 have no
        # forged counterpart and therefore remain unconnected.
        for number in range(1, 17):
            baa_name, bba_name = f"BAA{number:02d}", f"BBA{number:02d}"
            if baa_name in plotted["BAA"] and bba_name in plotted["BBA"]:
                x0, y0 = plotted["BAA"][baa_name]
                x1, y1 = plotted["BBA"][bba_name]
                ax.plot([x0, x1], [y0, y1], color="#aaa9a5", lw=0.55,
                        alpha=0.52, zorder=1)

        for i, b in enumerate(BATCHES):
            m = (df["Iteration"] == b) & v_all.notna()
            v = v_all[m].values
            ph = df.loc[m, "XRD Phase"].values
            x = np.array([plotted[b][name][0] for name in df.loc[m, "Alloy Name"].values])
            if sd is not None:
                e = num(sd)[m].values
                ok = ~np.isnan(e)
                ax.errorbar(x[ok], v[ok], yerr=e[ok], fmt="none", ecolor=BATCH_COL[b], alpha=0.35,
                            elinewidth=0.7, capsize=0, zorder=2)
            fcc = ph == "FCC"
            ax.scatter(x[fcc], v[fcc], s=17, color=BATCH_COL[b], edgecolors="white", linewidths=0.4, zorder=3)
            ax.scatter(x[~fcc], v[~fcc], s=17, facecolors="white", edgecolors=BATCH_COL[b], linewidths=1.0,
                       zorder=3)
            if len(v):
                med = np.median(v)
                ax.plot([i - 0.36, i + 0.36], [med, med], color=INK, lw=1.1, zorder=4)
            ax.text(i, -0.13, f"{len(v)}", transform=ax.get_xaxis_transform(), ha="center", va="top",
                    fontsize=6.8, color=INK2)
        ax.set_title(title + ("" if unit == "–" else f" ({unit})"), fontsize=8.2, pad=4, loc="left")
        ax.set_xticks(range(4)); ax.set_xticklabels(BATCHES, fontsize=7.4)
        ax.tick_params(axis="x", length=0, pad=2)
        ax.set_xlim(-0.6, 3.6)
        ax.yaxis.set_major_locator(mticker.MaxNLocator(5, steps=[1, 2, 2.5, 5, 10]))
        ax.tick_params(axis="y", labelsize=7.4)
        ax.grid(axis="y", color=RULE, lw=0.5); ax.set_axisbelow(True)
    for ax in axes[:, 0]:
        ax.text(-0.27, -0.13, "n =", transform=ax.transAxes, ha="right", va="top", fontsize=6.8, color=INK2)
    handles = [Line2D([], [], marker="o", ls="", mfc=MUTED, mec="white", ms=6, label="XRD FCC"),
               Line2D([], [], marker="o", ls="", mfc="white", mec=MUTED, mew=1.0, ms=6, label="XRD FCC+σ"),
               Line2D([], [], color=INK, lw=1.1, label="batch median"),
               Line2D([], [], color=MUTED, lw=0.8, alpha=0.6, label="± 1 SD (where recorded)"),
               Line2D([], [], color="#aaa9a5", lw=0.7, label="matched BAA/BBA pair")]
    handles += [Patch(fc=BATCH_COL[b], label=b) for b in BATCHES]
    fig.legend(handles=handles, loc="upper center", ncol=5, frameon=False, fontsize=6.7,
               bbox_to_anchor=(0.5, 0.965), columnspacing=1.0, handletextpad=0.45)
    save(fig, "Fig5_values_by_batch")


# ======================= Fig. 6  EDS deviation =======================
def fig6():
    fig, axes = plt.subplots(2, 4, figsize=(6.6, 4.9), sharey=True, gridspec_kw=dict(hspace=0.62, wspace=0.16))
    dev = {e: (df[f"EDS_{e}"] - df[e]) for e in ELEM}
    ylim = np.ceil(max(np.nanmax(np.abs(d.values)) for d in dev.values()) + 0.5)
    shift = {"BAA": -0.9, "BBA": -0.3, "BBB": 0.3, "BBC": 0.9}
    for ax, e in zip(axes.flat, ELEM):
        d = dev[e]; ok = d.notna()
        within = (d[ok].abs() <= 1.0).mean() * 100
        ax.axhspan(-1, 1, color=BLANK, zorder=0)
        ax.axhline(0, color=MUTED, lw=0.7, zorder=1)
        for b in BATCHES:
            m = ok & (df["Iteration"] == b)
            ax.scatter(df.loc[m, e] + shift[b], d[m], s=13, color=BATCH_COL[b], edgecolors="white",
                       linewidths=0.35, zorder=3)
        for idx in d[ok].index[d[ok].abs() > 1.5]:
            ax.annotate(df.at[idx, "Alloy Name"], (df.at[idx, e] + shift[df.at[idx, "Iteration"]], d[idx]),
                        xytext=(4, 0), textcoords="offset points", fontsize=6.3, color=INK2, va="center")
        hi = df.loc[ok, e].max()
        step = 4 if hi <= 12 else (8 if hi <= 24 else (10 if hi <= 40 else 20))
        ax.set_xticks(np.arange(0, hi + 0.1, step)); ax.set_xlim(-2, hi + 3)
        ax.set_ylim(-ylim, ylim)
        ax.tick_params(labelsize=7.4)
        ax.set_title(e, fontsize=9, pad=3, weight="bold")
        ax.text(0.03, 0.97, f"n={int(ok.sum())}\n{within:.0f}% within ±1", transform=ax.transAxes,
                ha="left", va="top", fontsize=6.5, color=INK2, linespacing=1.1)
        ax.grid(axis="y", color=RULE, lw=0.4); ax.set_axisbelow(True)
    fig.supxlabel("Target composition (at.%); points offset horizontally by batch", fontsize=8.5, y=0.0)
    fig.supylabel("EDS − target (at.%)", fontsize=8.5, x=0.05)
    handles = [Patch(fc=BATCH_COL[b], label=b) for b in BATCHES] + [Patch(fc=BLANK, label="±1 at.% band")]
    fig.legend(handles=handles, loc="upper center", ncol=5, frameon=False, fontsize=8,
               bbox_to_anchor=(0.5, 1.02))
    save(fig, "Fig6_EDS_deviation")


def source_tables():
    keep = ["Iteration", "Alloy Name", "IGSN", "Processing", "Cold Roll Success",
            "Recrystallization Success", "XRD Phase", "Notes", "note_code"] + \
           [p[0] for p in PROPS] + [p[1] for p in PROPS if p[1]] + ELEM + [f"EDS_{e}" for e in ELEM]
    df[keep].to_csv(OUT / "figure_source_values.csv", index=False)


if __name__ == "__main__":
    fig2(); fig4(); fig5(); fig6(); source_tables()
    print("written to", OUT)
