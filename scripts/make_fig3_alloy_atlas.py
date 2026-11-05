"""Fig. 3 (Data in Brief): card atlas for all 67 Campaign 2 alloy records."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
import pandas as pd

import make_dib_figures as dib


PHASE_COLOR = {"FCC": dib.FCC_C, "FCC+σ": dib.SIG_C, "not recorded": dib.BLANK}


def value(row, column, fmt):
    v = pd.to_numeric(row[column], errors="coerce")
    return "—" if pd.isna(v) else format(v, fmt)


def composition_lines(row):
    tokens = []
    for element in dib.ELEM:
        v = pd.to_numeric(row[element], errors="coerce")
        tokens.append(f"{element}{v:g}" if pd.notna(v) else f"{element}—")
    return "  ".join(tokens[:4]), "  ".join(tokens[4:])


def phase_label(row):
    phase = row["XRD Phase"]
    return phase if isinstance(phase, str) and phase else "not recorded"


def draw_card(ax, row, x, y, touching=False, compact=False, height=1.0):
    batch = row["Iteration"]
    phase = phase_label(row)
    off_target = row["Alloy Name"] in {"BBA17", "BBA18", "BBA19"}
    has_objective = pd.notna(pd.to_numeric(row["Yield Strength (MPa)"], errors="coerce"))
    gap = 0 if touching else 0.035
    card_left, card_bottom = x + gap, y + gap * height
    card_width, card_height = 1 - 2 * gap, height * (1 - 2 * gap)
    rounding = 0 if touching else 0.035
    yy = lambda fraction: y + fraction * height
    name_fs = 5.8 if compact else 6.8
    phase_fs = 4.0 if compact else 5.0
    composition_fs = 3.45 if compact else 4.75
    metric_label_fs = 3.55 if compact else 4.45
    metric_value_fs = 3.9 if compact else 4.75
    tag_fs = 3.4 if compact else 4.7

    face = "white" if has_objective else "#f7f6f3"
    card = FancyBboxPatch(
        (card_left, card_bottom), card_width, card_height,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        fc=face, ec=dib.BATCH_COL[batch], lw=1.15,
    )
    ax.add_patch(card)
    ax.add_patch(FancyBboxPatch(
        (card_left, yy(0.785)), card_width, height * (1 - gap - 0.785),
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        fc=dib.BATCH_COL[batch], ec="none", alpha=0.16,
    ))
    # Cover the rounded lower header corners so the header reads as a clean strip.
    ax.add_patch(plt.Rectangle((card_left, yy(0.785)), card_width, 0.08 * height,
                               fc=dib.BATCH_COL[batch], ec="none", alpha=0.16))

    ax.text(x + 0.085, yy(0.875), row["Alloy Name"], ha="left", va="center",
            fontsize=name_fs, weight="bold", color=dib.INK)
    ax.text(x + 0.915, yy(0.875), "FCC+σ" if phase == "FCC+σ" else
            ("FCC" if phase == "FCC" else "phase —"), ha="right", va="center",
            fontsize=phase_fs, weight="bold" if phase != "not recorded" else "normal",
            color="white" if phase != "not recorded" else dib.INK2,
            bbox=dict(boxstyle=f"round,pad={0.10 if compact else 0.18}",
                      fc=PHASE_COLOR[phase], ec="none"))

    c1, c2 = composition_lines(row)
    ax.text(x + 0.50, yy(0.705), c1, ha="center", va="center",
            fontsize=composition_fs, family="DejaVu Sans Mono", color=dib.INK2)
    ax.text(x + 0.50, yy(0.625), c2, ha="center", va="center",
            fontsize=composition_fs, family="DejaVu Sans Mono", color=dib.INK2)

    ax.plot([x + 0.09, x + 0.91], [yy(0.555), yy(0.555)], color=dib.RULE, lw=0.45)
    metrics = [
        ("YS", f"{value(row, 'Yield Strength (MPa)', '.0f')} MPa"),
        ("UTS/YS", value(row, "UTS/YS", ".2f")),
        ("εUTS", f"{value(row, 'Elong_T (%)', '.1f')} %"),
        ("Hdyn/Hqs", value(row, "Avg HDYN/HQS", ".2f")),
        ("DoP", f"{value(row, 'Depth of Penetration (mm) FE_Sim', '.2f')} mm"),
    ]
    for metric_y, (label, metric_value) in zip(
            [0.485, 0.405, 0.325, 0.245, 0.165], metrics):
        ax.text(x + 0.445, yy(metric_y), label, ha="right", va="center",
                fontsize=metric_label_fs, color=dib.MUTED)
        ax.text(x + 0.485, yy(metric_y), metric_value, ha="left", va="center",
                fontsize=metric_value_fs, color=dib.INK)

    if off_target:
        ax.text(x + 0.50, yy(0.085), "OFF-TARGET", ha="center", va="center",
                fontsize=tag_fs, weight="bold", color="#8a3b12",
                bbox=dict(boxstyle="round,pad=0.16", fc="#f5dfd2", ec="none"))
    elif not has_objective:
        ax.text(x + 0.50, yy(0.085), "NO OBJECTIVE DATA", ha="center", va="center",
                fontsize=3.3 if compact else 4.35, color=dib.MUTED)


def make_atlas():
    """Touching-card layout sized for a two-column, full-width manuscript figure."""
    card_height = 1.03
    block_height = 4 * card_height
    upper_bottom = block_height + 0.55
    # (batch, horizontal start, card-row bottom, columns)
    layout = [
        ("BAA", 0.0, upper_bottom, 4), ("BBA", 4.0, upper_bottom, 5),
        ("BBB", 0.0, 0.0, 4), ("BBC", 4.0, 0.0, 4),
    ]
    fig, ax = plt.subplots(figsize=(7.5, 7.75))
    ax.set_xlim(0, 9)
    ax.set_ylim(-0.02, upper_bottom + block_height + 0.50)
    ax.set_aspect("equal")
    ax.axis("off")

    short_title = {
        "BAA": "BAA · forged counterparts",
        "BBA": "BBA · iteration 0 / diversity",
        "BBB": "BBB · iteration 1 / BRAVE BO",
        "BBC": "BBC · iteration 2 / BRAVE + TCHEA7",
    }
    for batch, start, row_bottom, ncols in layout:
        subset = dib.df[dib.df["Iteration"] == batch].reset_index(drop=True)
        header_y = row_bottom + block_height
        ax.add_patch(plt.Rectangle((start, header_y), ncols, 0.42,
                                   fc=dib.BATCH_COL[batch], ec="white", lw=0.8, alpha=0.16))
        ax.text(start + ncols / 2, header_y + 0.21, short_title[batch],
                ha="center", va="center", fontsize=7.5, weight="bold",
                color=dib.BATCH_COL[batch])
        for i, (_, row) in enumerate(subset.iterrows()):
            col = i % ncols
            row_number = i // ncols
            card_y = row_bottom + (3 - row_number) * card_height
            draw_card(ax, row, start + col, card_y, touching=True, compact=True,
                      height=card_height)

    fig.subplots_adjust(left=0.0, right=1.0, bottom=0.045, top=0.955)

    fig.text(0.5, 0.985,
             "Nominal composition (at.%) and five BRAVE objectives; — denotes no recorded value",
             ha="center", va="center", fontsize=6.5, color=dib.INK2)
    handles = [
        Patch(fc=dib.FCC_C, label="XRD FCC"),
        Patch(fc=dib.SIG_C, label="XRD FCC+σ"),
        Patch(fc=dib.BLANK, label="phase not recorded"),
        Patch(fc="#f5dfd2", label="off-target composition"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.002),
               ncol=4, frameon=False, fontsize=5.7, handlelength=1.1,
               columnspacing=1.1)
    dib.save(fig, "Fig3_alloy_atlas", pad_inches=0.02)


if __name__ == "__main__":
    make_atlas()
    print("written to", dib.OUT)
