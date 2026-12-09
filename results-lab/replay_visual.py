#!/usr/bin/env python3
"""Visual replay of one settling population from final-confirmatory raw data.

Replicate 15 of endo_vb_active50, chosen as an illustrative settling
population (final-3 adoption 0.750 vs cell mean 0.778). Every number drawn
comes from results-lab/final-confirm/generations.csv; agent dots encode only
the punisher count (adoption_fraction * 4), not individual identities,
which the aggregate data does not record.
"""
import csv
import os
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "results-lab/final-confirm/generations.csv")
ASSETS = os.path.join(ROOT, "docs/assets")
REP = 15
RED, GREY, DARK, BLUE = "#b03a2e", "#8a8a8a", "#222222", "#2e5f8a"

rows = list(csv.DictReader(open(CSV)))
cell = [r for r in rows if r["label"] == "endo_vb_active50"]
pop = sorted(
    (r for r in cell if int(r["replicate"]) == REP),
    key=lambda r: int(r["generation"]),
)
assert len(pop) == 12
gens = [int(r["generation"]) for r in pop]
adoption = [float(r["adoption_fraction"]) for r in pop]
keep_trades = [float(r["keep_rate_all_trades"]) for r in pop]
broken_pg = [int(r["broken"]) / int(r["games"]) for r in pop]
fines_pg = [float(r["mechanism_fines_per_game"]) for r in pop]
payouts_pg = [float(r["mechanism_payouts_per_game"]) for r in pop]
cell_ad_final3 = statistics.mean(
    float(r["adoption_fraction"]) for r in cell if int(r["generation"]) >= 9
)
cell_kt_final3 = statistics.mean(
    float(r["keep_rate_all_trades"]) for r in cell if int(r["generation"]) >= 9
)


def frame(i):
    r = pop[i]
    n_pun = round(adoption[i] * 4)
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor("white")
    fig.text(0.04, 0.94, "One population settles: the verified breaker pays the punishers",
             fontsize=19, fontweight="bold", color=DARK)
    fig.text(0.04, 0.905,
             f"Final confirmatory (seed 20261233), replicate {REP}, generation {i} of 11"
             "  ·  25 games/generation",
             fontsize=12.5, color="#555555")

    # Left: the four agents.
    ax = fig.add_axes([0.04, 0.42, 0.30, 0.42])
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off"); ax.set_aspect("equal")
    ax.set_title(f"{n_pun}/4 punishers", fontsize=15, fontweight="bold", color=DARK)
    for k, (x, y) in enumerate([(2.7, 7.2), (7.3, 7.2), (2.7, 3.0), (7.3, 3.0)]):
        pun = k < n_pun
        ax.add_patch(Circle((x, y), 1.55, facecolor=RED if pun else "#e3e3e3",
                            edgecolor=RED if pun else GREY, lw=2))
        ax.text(x, y, "P" if pun else "–", ha="center", va="center",
                fontsize=20, fontweight="bold", color="white" if pun else GREY)
    ax.text(5, 0.55, "red = punisher gene", ha="center", fontsize=10.5, color="#555555")

    # Left-bottom: fine flow, widths scale with fines/game.
    axf = fig.add_axes([0.04, 0.10, 0.30, 0.27])
    axf.set_xlim(0, 10); axf.set_ylim(0, 10); axf.axis("off")
    w = 1 + 14 * (fines_pg[i] / max(fines_pg)) ** 0.5
    for x, label, val in [(1.8, "verified\nbreaks/game", f"{broken_pg[i]:.2f}"),
                          (8.2, "punishers\nwho acted", f"{payouts_pg[i]:.1f}/game")]:
        axf.add_patch(FancyBboxPatch((x - 1.55, 3.4), 3.1, 4.6,
                                     boxstyle="round,pad=0.15",
                                     facecolor="#f6e8e6" if x < 5 else "#e8eef4",
                                     edgecolor=RED if x < 5 else BLUE, lw=1.6))
        axf.text(x, 6.9, val, ha="center", fontsize=13, fontweight="bold", color=DARK)
        axf.text(x, 4.7, label, ha="center", va="center", fontsize=9.5, color="#444444")
    axf.add_patch(FancyArrowPatch((3.6, 5.7), (6.4, 5.7), arrowstyle="-|>",
                                  mutation_scale=26, lw=w, color=RED, alpha=0.75))
    axf.text(5, 8.6, f"fine {fines_pg[i]:.1f}/game", ha="center",
             fontsize=12, fontweight="bold", color=RED)
    axf.text(5, 1.7, "payouts = fines · mechanism net 0", ha="center",
             fontsize=10.5, color="#555555")

    # Right-top: adoption trajectory so far.
    axa = fig.add_axes([0.42, 0.53, 0.54, 0.30])
    axa.plot(gens[: i + 1], adoption[: i + 1], color=RED, lw=3, marker="o", ms=6)
    axa.axhline(0.75, color=DARK, ls="--", lw=1.2)
    axa.text(11.1, 0.66, "safe fraction 3/4", fontsize=10, ha="right")
    axa.set_xlim(0, 11); axa.set_ylim(-0.03, 1.08)
    axa.set_xticks(range(12)); axa.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    axa.set_ylabel("Punisher adoption", fontsize=11)
    axa.set_title("Punisher adoption by generation", fontsize=13, loc="left", fontweight="bold")
    axa.grid(axis="y", alpha=0.25)
    for s in ("top", "right"):
        axa.spines[s].set_visible(False)

    # Right-bottom: norm — keep/trades up, breaks down.
    axk = fig.add_axes([0.42, 0.14, 0.54, 0.30])
    axk.bar(gens[: i + 1], broken_pg[: i + 1], color="#d9a49e", width=0.62,
            label="verified breaks/game")
    axk.set_ylim(0, 15); axk.set_xlim(-0.6, 11.6); axk.set_xticks(range(12))
    axk.set_xlabel("Generation", fontsize=11)
    axk.set_ylabel("Breaks/game", fontsize=11, color="#9c4a3f")
    ax2 = axk.twinx()
    ax2.plot(gens[: i + 1], keep_trades[: i + 1], color=BLUE, lw=3, marker="o", ms=5,
             label="keep/trades")
    ax2.set_ylim(0, 0.85); ax2.set_ylabel("Keep/trades", fontsize=11, color=BLUE)
    axk.set_title("The norm: breaks fall, kept promises per trade rise",
                  fontsize=13, loc="left", fontweight="bold")
    axk.grid(axis="y", alpha=0.25)
    for s in ("top",):
        axk.spines[s].set_visible(False); ax2.spines[s].set_visible(False)

    fig.text(0.04, 0.025,
             f"Illustrative replicate {REP}: final-3 adoption {statistics.mean(adoption[-3:]):.3f}, "
             f"keep/trades {statistics.mean(keep_trades[-3:]):.3f}.  "
             f"Cell (36 populations): adoption {cell_ad_final3:.2f}, keep/trades {cell_kt_final3:.2f}.  "
             "Source: results-lab/final-confirm/generations.csv",
             fontsize=10, color="#555555")
    path = f"/tmp/replay-frame-{i:02d}.png"
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def main():
    os.makedirs(ASSETS, exist_ok=True)
    paths = [frame(i) for i in range(12)]
    imgs = [Image.open(p).convert("RGB") for p in paths]
    gif = os.path.join(ASSETS, "population-replay.gif")
    imgs[0].save(gif, save_all=True, append_images=imgs[1:],
                 duration=[700] * 11 + [1800], loop=0)
    # Board: all 12 frames, 3 x 4.
    tw, th = 800, 450
    board = Image.new("RGB", (tw * 3, th * 4), "white")
    for i, im in enumerate(imgs):
        board.paste(im.resize((tw, th)), ((i % 3) * tw, (i // 3) * th))
    board.save(os.path.join(ASSETS, "population-replay-board.png"))
    print(gif, os.path.getsize(gif))
    print("cell final3 adoption", round(cell_ad_final3, 3),
          "keep/trades", round(cell_kt_final3, 3))
    print("rep final3 adoption", round(statistics.mean(adoption[-3:]), 3),
          "keep/trades", round(statistics.mean(keep_trades[-3:]), 3))


if __name__ == "__main__":
    main()
