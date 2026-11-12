"""Fig. 7: representative raw data linked to one alloy record (BBB04).

Usage: python scripts/make_fig7_raw_data_example.py <raw_example_BBB04/.../VAM_A> <HTMDEC_Y2_db.xlsx> <out_dir>

Every panel is drawn from a raw or instrument-exported file for BBB04; the matching
alloy-level value in the workbook is shown under each panel for comparison.
"""
import re, sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import matplotlib.lines
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

RAW, WB, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, MUTED, RULE, PILL = "#111111", "#4d4c49", "#8c8b87", "#d9d8d4", "#f4f3f0"
BLUE, ORANGE, AQUA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.3, "axes.linewidth": 0.6,
                     "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 7.8, "axes.labelsize": 7.3,
                     "legend.fontsize": 6.4, "pdf.fonttype": 42, "figure.facecolor": "white"})

wb = pd.read_excel(WB, sheet_name="Sheet1")
wb.columns = [str(c).replace("\xa0", " ").strip() for c in wb.columns]
R = wb[wb["Alloy Name"] == "BBB04"].iloc[0]


CAT = {"Provenance": "#4d4c49", "Structure": BLUE, "Quasi-static": AQUA, "High strain rate": ORANGE,
       "Simulation": VIOLET}
PANEL_CAT = {"a": "Provenance", "b": "Structure", "c": "Structure", "d": "Structure", "e": "Structure",
             "f": "Quasi-static", "g": "High strain rate", "h": "High strain rate", "i": "Simulation"}


def label(ax, k, title):
    """Panel letter chip (coloured by measurement category) and title, aligned to the grid cell."""
    pos = ax.get_subplotspec().get_position(fig)
    y = pos.y1 + 0.016
    fig.text(pos.x0 + 0.004, y, k, ha="center", va="center", fontsize=8.2, weight="bold", color="white",
             bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.35", fc=CAT[PANEL_CAT[k]], ec="none"))
    fig.text(pos.x0 + 0.022, y, title, ha="left", va="center", fontsize=8.8, weight="semibold", color=INK)


def pill(ax, txt, below=31):
    """Workbook value, written a fixed distance under the panel so it never covers data."""
    ax.annotate(txt, xy=(0.5, 0), xycoords="axes fraction", xytext=(0, -below), textcoords="offset points",
                ha="center", va="top", fontsize=6.3, color=INK,
                bbox=dict(boxstyle="round,pad=0.35", fc=PILL, ec="none"))


def scalebar(ax, px_len, text, w, h, pad=0.05):
    x1 = w * (1 - pad); x0 = x1 - px_len; y = h * (1 - pad)
    ax.add_patch(Rectangle((x0, y - h * 0.02), px_len, h * 0.02, fc="white", ec="black", lw=0.4))
    ax.text((x0 + x1) / 2, y - h * 0.035, text, ha="center", va="bottom", fontsize=6.6, color="white",
            weight="bold", path_effects=[pe.withStroke(linewidth=1.6, foreground="black")])


def fit_crop(img, ax):
    """Centre-crop an image to the aspect ratio of its grid cell so it fills the panel."""
    pos = ax.get_subplotspec().get_position(fig); W, H = fig.get_size_inches()
    target = (pos.width * W) / (pos.height * H)          # width / height
    h, w = img.shape[:2]
    if w / h > target:
        nw = int(h * target); x0 = (w - nw) // 2; return img[:, x0:x0 + nw]
    nh = int(w / target); y0 = (h - nh) // 2; return img[y0:y0 + nh]


def image_panel(ax, img, cmap=None):
    ax.imshow(img, cmap=cmap, interpolation="lanczos", aspect="equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_anchor("NW")
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(RULE); s.set_linewidth(0.6)


fig = plt.figure(figsize=(7.2, 8.7))
gs = fig.add_gridspec(3, 3, height_ratios=[1.12, 1, 1], hspace=0.66, wspace=0.42,
                      left=0.075, right=0.985, top=0.878, bottom=0.075)
# header: figure title and the measurement-category key used by the panel letters
fig.text(0.02, 0.992, "Representative raw data linked to one alloy record", ha="left", va="top", fontsize=11.5,
         weight="bold", color=INK)
fig.text(0.02, 0.938, "Alloy BBB04, Campaign 2 iteration 1. Each panel is plotted from a raw file; "
         "grey tags give the corresponding workbook value.", ha="left", va="top", fontsize=7.2, color=INK2)
rend = fig.canvas.get_renderer(); xk = 0.02
for name in ["Provenance", "Structure", "Quasi-static", "High strain rate", "Simulation"]:
    t = fig.text(xk, 0.953, name, ha="left", va="center", fontsize=6.8, color="white", weight="bold",
                 bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.4", fc=CAT[name], ec="none"))
    fig.canvas.draw()
    bb = t.get_bbox_patch().get_window_extent(rend).transformed(fig.transFigure.inverted())
    xk += bb.width + 0.010
fig.add_artist(matplotlib.lines.Line2D([0.02, 0.985], [0.917, 0.917], color=RULE, lw=0.8,
                                       transform=fig.transFigure))

# (a) sample tree: all text inside boxes ------------------------------------------
ax = fig.add_subplot(gs[0, 0]); ax.set_xlim(0, 10); ax.set_ylim(0, 10.45); ax.axis("off")
label(ax, "a", "Sample traceability")
comp = "".join(f"{e}$_{{{int(R[e])}}}$" for e in ["Al", "Co", "Cr", "Cu", "Fe", "Mn", "Ni", "V"] if R[e] > 0)


def box(y, h, lines, fc, sizes):
    ax.add_patch(FancyBboxPatch((0.2, y), 9.6, h, boxstyle="round,pad=0,rounding_size=0.45", fc=fc, ec="none"))
    n = len(lines)
    for k, (t, fs) in enumerate(zip(lines, sizes)):
        ax.text(5, y + h * (n - k - 0.5) / n, t, ha="center", va="center", fontsize=fs,
                weight="bold" if k == 0 else "normal", color=INK if k == 0 else INK2)


box(7.75, 2.65, ["Alloy BBB04", f"IGSN {R['IGSN']}", comp + " (at.%)"], "#dfeaf8", [7.2, 6.1, 6.1])
box(4.6, 2.55, ["Ingot · VAM batch 2404", "Homogenized, cold rolled 60%", "RX 950 °C, 0.5 h"], "#fbe3d8", [7.2, 6.1, 6.1])
box(2.3, 1.75, ["Sub-samples", "One ID each, child of the alloy IGSN"], "#dcf1e8", [7.2, 6.0])
for y0, y1 in ((7.75, 7.15), (4.6, 4.05)):
    ax.annotate("", xy=(5, y1), xytext=(5, y0), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.8))
subs = ["SEM", "EBSD", "XRD", "Tension", "Indentation", "SHPB"]
ax.plot([1.75, 8.25], [2.08, 2.08], color=MUTED, lw=0.6); ax.plot([5, 5], [2.08, 2.3], color=MUTED, lw=0.6)
for i, s in enumerate(subs):
    x = 0.2 + (i % 3) * 3.25; y = 1.0 if i < 3 else 0.0
    ax.add_patch(FancyBboxPatch((x, y), 3.1, 0.88, boxstyle="round,pad=0,rounding_size=0.3", fc=PILL, ec="none"))
    ax.text(x + 1.55, y + 0.44, s, ha="center", va="center", fontsize=6.4)
    if i < 3:
        ax.plot([x + 1.55, x + 1.55], [1.88, 2.08], color=MUTED, lw=0.6)

# (b) XRD -----------------------------------------------------------------------------
ax = fig.add_subplot(gs[0, 1])
xr = np.loadtxt(RAW / "XRD/BBB04_2404_VAM_A_XRD.txt", skiprows=1)
tt, I = xr[:, 0], xr[:, 1] / xr[:, 1].max()
ax.plot(tt, I, color=INK, lw=0.6)
lam = 1.5406
a_fcc = lam / (2 * np.sin(np.radians(tt[np.argmax(I)] / 2))) * np.sqrt(3)
for hkl in [(1, 1, 1), (2, 0, 0), (2, 2, 0)]:
    t0 = 2 * np.degrees(np.arcsin(lam * np.sqrt(sum(h * h for h in hkl)) / (2 * a_fcc)))
    m = (tt > t0 - 0.6) & (tt < t0 + 0.6); j = np.argmax(np.where(m, I, -1))
    ax.annotate("".join(map(str, hkl)), (tt[j], I[j]), xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", fontsize=6.4, color=BLUE)
ax.set_xlabel("2θ (°), Cu Kα"); ax.set_ylabel("Intensity (norm.)")
ax.set_xlim(tt.min(), tt.max()); ax.set_ylim(0, 1.2); ax.set_yticks([])
label(ax, "b", "Phase identification (XRD)")
pill(ax, f"FCC reflections only · Workbook: {R['XRD Phase']}")

# (c) SEM -----------------------------------------------------------------------------
ax = fig.add_subplot(gs[0, 2])
sem = np.asarray(Image.open(RAW / "SEM/HTMDEC-BBB04.tiff"))[:2048, :2048]   # drop the data bar
um_px = 537.0 / 2048                                                          # HFW 537 µm
sem = fit_crop(sem, ax)
image_panel(ax, sem, "gray"); scalebar(ax, 100 / um_px, "100 µm", *sem.shape[::-1])
label(ax, "c", "Microstructure (SEM, BSE)")
pill(ax, "15 kV · 500×", below=5)

# (d) EBSD ------------------------------------------------------------------------------
ax = fig.add_subplot(gs[1, 0])
ipf = np.asarray(Image.open(RAW / "EBSD/HTMDEC-BBB-EBSD BBB04 Site 1 Map Data 10-IPF + GB.bmp").convert("RGB"))[35:1056, 0:1024]
ipf = fit_crop(ipf, ax)
image_panel(ax, ipf); scalebar(ax, 200 / (1000.0 / 1024), "200 µm", ipf.shape[1], ipf.shape[0])
label(ax, "d", "Grain orientation (EBSD)")
pill(ax, "IPF-Z · 2 µm step · 500 × 499 points", below=5)

# (e) grain size ---------------------------------------------------------------------------
ax = fig.add_subplot(gs[1, 1])
g = pd.read_csv(RAW / "EBSD/HTMDEC-BBB-EBSD BBB04 Site 1 Map Data 10-Grain List.csv",
                encoding="utf-8-sig").iloc[1:].apply(pd.to_numeric, errors="coerce")
ecd = g["Equivalent Circle Diameter"].dropna()
ax.hist(ecd, bins=np.arange(0, 126, 6), color=BLUE, ec="white", lw=0.6)
ax.axvline(ecd.mean(), color=INK, lw=0.8, ls="--")
ax.text(ecd.mean() + 3, ax.get_ylim()[1] * 0.93, f"Mean {ecd.mean():.1f} µm\n{len(ecd)} grains",
        fontsize=6.3, va="top", color=INK)
ax.set_xlim(0, 125); ax.set_xlabel("Equivalent circle diameter (µm)"); ax.set_ylabel("Grains")
label(ax, "e", "Grain size (from EBSD)")
pill(ax, f"Workbook: {R['Grain Size(µm)']:.2f} ± {R['SD, Grain Size(µm)']:.2f} µm")

# (f) tension -------------------------------------------------------------------------------
ax = fig.add_subplot(gs[1, 2])
for k, pat, cl, ls in [("TEN-b", "*TEN-b_*.txt", AQUA, "-"), ("TEN-c", "*TEN-c_*_2.txt", "#0f6e4c", "--")]:
    f = sorted((RAW / "Tension").glob(pat))[0]
    d = pd.read_csv(f, sep="\t", skiprows=5, encoding="utf-8-sig").iloc[1:].apply(pd.to_numeric, errors="coerce")
    d.columns = [c.strip() for c in d.columns]
    ax.plot(d["Axial Displacement"], d["Axial Force"] / 1000, color=cl, lw=1.0, ls=ls,
            label=k + (" (reloaded)" if k == "TEN-c" else ""))
ax.set_xlabel("Axial displacement (mm)"); ax.set_ylabel("Axial force (kN)")
ax.set_xlim(0, 7.5); ax.set_ylim(0, 2.4)
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 0.06), handlelength=1.6)
label(ax, "f", "Quasi-static tension")
pill(ax, f"Workbook: YS {R['Yield Strength (MPa)']:.0f} MPa · UTS/YS {R['UTS/YS']:.2f} · "
         f"ε$_{{UTS}}$ {R['Elong_T (%)']:.1f}%")

# (g) SHPB ------------------------------------------------------------------------------------
ax = fig.add_subplot(gs[2, 0])
for i, cl, a in [(1, ORANGE, 1), (2, ORANGE, 0.55), (3, "#a8400f", 1), (4, "#a8400f", 0.55)]:
    d = pd.read_csv(RAW / f"KBAR/BBB04_22404_VAM_A_KV-{i} corrected SS.csv")
    ax.plot(d["True Strain"], d["True Stress (MPa)"], color=cl, lw=0.9, alpha=a,
            label=f"KV-{i}  {d['Strain Rate'].median():,.0f} s$^{{-1}}$")
ax.set_xlabel("True strain"); ax.set_ylabel("True stress (MPa)")
ax.set_xlim(0, 0.36); ax.set_ylim(0, 1200)
ax.legend(frameon=False, loc="lower right", handlelength=1.4, labelspacing=0.3)
label(ax, "g", "Dynamic compression (SHPB)")
pill(ax, f"Workbook: Cowper–Symonds M = {R['Rate Sensitivity Exponent (M)']:.2f}")

# (h) high-strain-rate indentation --------------------------------------------------------------
ax = fig.add_subplot(gs[2, 1])
for f, cl, lab, lc in [("HSRNI/BBB04_CSR_2_Results.xlsx", "#7d7c78", "Quasi-static", "LOAD"),
                       ("HSRNI/BBB04_IMCSR_20mN_1N_2TSR_Results.xlsx", ORANGE, "Impact", "PIEZO LOAD")]:
    for t in range(2, 6):
        d = pd.read_excel(RAW / f, sheet_name=f"Test {t}").iloc[1:].apply(pd.to_numeric, errors="coerce")
        ax.plot(d["DEPTH"] / 1000, d[lc], color=cl, lw=0.7, alpha=0.85, label=lab if t == 2 else None)
ax.set_xlabel("Depth (µm)"); ax.set_ylabel("Load (mN)")
ax.set_xlim(0, 5.4); ax.set_ylim(0, 1250)
ax.legend(frameon=False, loc="upper left", ncol=2, handlelength=1.4, columnspacing=1.0)
ins = ax.inset_axes([0.03, 0.39, 0.46, 0.46])
ind = np.asarray(Image.open(RAW / "HSRNI/BBB04_CSR_I03.jpg").convert("L")).astype(float)
um_px_i = 20.0 / 250                                   # 20 µm bar = 250 px in the original image
cy, cx, half = 380, 620, 370                           # indent centre in the original image (px)
ind = ind[max(cy - half, 0):cy + half, max(cx - half, 0):cx + half]
ins.imshow(ind, cmap="gray"); ins.set_xticks([]); ins.set_yticks([])
for sp in ins.spines.values():
    sp.set_visible(True); sp.set_color(RULE); sp.set_linewidth(0.6)
scalebar(ins, 10 / um_px_i, "10 µm", ind.shape[1], ind.shape[0], pad=0.06)
label(ax, "h", "High-strain-rate indentation")
pill(ax, f"Workbook: H$_{{dyn}}$ {R['Avg Hdyn (GPa) HSR']:.2f} · H$_{{qs}}$ {R['Avg Hqs (GPa) HSR']:.2f} GPa · "
         f"ratio {R['Avg HDYN/HQS']:.2f}")

# (i) simulated penetration -----------------------------------------------------------------------
ax = fig.add_subplot(gs[2, 2])
s = pd.read_csv(RAW / "Simulations/BBB04bData.csv", header=None)
start = s.index[s[1] == "vertdisp04"][0] + 2
v = s.iloc[start:, :2].apply(pd.to_numeric, errors="coerce").dropna()
ax.plot(v[0] * 1e6, -v[1], color=VIOLET, lw=1.2)
ax.axhline(-v[1].min(), color=MUTED, lw=0.6, ls=":")
ax.text(43, -v[1].min() + 0.08, f"Maximum {-v[1].min():.2f} mm", ha="right", va="bottom", fontsize=6.3, color=INK)
ax.set_xlabel("Time (µs)"); ax.set_ylabel("Projectile displacement (mm)")
ax.set_xlim(0, 44); ax.set_ylim(0, 3.4)
label(ax, "i", "Simulated penetration (FE)")
pill(ax, f"Workbook DoP: {R['Depth of Penetration (mm) FE_Sim']:.2f} mm · Abaqus/Explicit")

for ext, kw in (("pdf", {}), ("png", {"dpi": 600})):
    fig.savefig(OUT / f"Fig7_raw_data_BBB04.{ext}", bbox_inches="tight", facecolor="white", **kw)
print("written", OUT)
