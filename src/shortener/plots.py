"""Draw the votes between sentences for a small made-up story, and the results."""
import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .textrank import rank, similarity, summarise  # noqa: E402

BLUE, ORANGE, GREEN, GREY = "#2563a8", "#c2571a", "#2e7d4f", "#8a8a8a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "figure.dpi": 150})
STORY = ["A storm cut power to 4,000 homes on the coast on Friday night.", "Strong winds brought down trees and power lines in three towns.",
         "The local school had planned a concert for the weekend.", "Crews worked through the night to repair the power lines.",
         "Power was back in most homes by Sunday, the energy company said.", "The company called it the worst storm on the coast in ten years.",
         "Tickets for the concert will be refunded."]


def votes(path):
    table, picked = similarity(STORY), summarise(STORY)
    score = rank(table)
    angle = np.pi / 2 - 2 * np.pi * np.arange(len(STORY)) / len(STORY)
    x, y = np.cos(angle), np.sin(angle)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.4), width_ratios=[1, 1.5])
    for i in range(len(STORY)):
        for j in range(i):
            if table[i, j]:
                a.plot([x[i], x[j]], [y[i], y[j]], color="#9db8d6", lw=9 * table[i, j], zorder=1)
    a.scatter(x, y, s=9000 * score, color=[GREEN if i in picked else "#cfcfcf" for i in range(len(STORY))], zorder=2, edgecolor="white", lw=1.5)
    for i in range(len(STORY)):
        a.text(x[i], y[i], str(i + 1), ha="center", va="center", color="white" if i in picked else "black", fontweight="bold", zorder=3)
    a.set(xlim=(-1.45, 1.45), ylim=(-1.4, 1.4), aspect="equal")
    a.axis("off")
    for i, s in enumerate(STORY):
        b.text(0, len(STORY) - i, f"{i + 1}.  {s}", color=GREEN if i in picked else "#555555", fontweight="bold" if i in picked else "normal", fontsize=9.5)
        b.text(1.0, len(STORY) - i, f"{score[i]:.2f}", ha="right", color=GREEN if i in picked else "#555555", fontweight="bold" if i in picked else "normal")
    b.text(1.0, len(STORY) + 1, "score", ha="right", color="#555555")
    b.set(xlim=(0, 1.0), ylim=(0.5, len(STORY) + 1.4))
    b.axis("off")
    fig.tight_layout()
    fig.savefig(path)
    print([round(float(s), 3) for s in score], picked)


def main():
    votes("images/votes.png")
    m = json.loads(Path("results/metrics.json").read_text())
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.7), width_ratios=[1.15, 1])
    rows = list(m["test"].items())[::-1]
    colours = {"first three sentences": ORANGE, "best possible": "#d9d9d9", "three random sentences": GREY}
    bars = a.barh([k.replace(f" (early={m['early']})", "") for k, _ in rows], [v["rouge2"] for _, v in rows], color=[colours.get(k, BLUE) for k, _ in rows], height=0.65)
    a.bar_label(bars, fmt="%.1f", padding=4)
    a.set(xlabel="ROUGE-2 (higher is better)", xlim=(0, 39), title="Overlap with summaries written by journalists")
    x = np.arange(10)
    for n, (name, colour) in enumerate((("best possible", "#bfbfbf"), ("TextRank", BLUE))):
        b.bar(x + (n - 0.5) * 0.4, [100 * v for v in m["where_the_picks_come_from"][name]], 0.4, color=colour, label=name)
    b.set_xticks(x, ["first\n10%"] + [""] * 8 + ["last\n10%"])
    b.set(ylabel="Share of picked sentences (%)", title="Where in the article the picks come from")
    b.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("results/scores.png")


if __name__ == "__main__":
    main()
