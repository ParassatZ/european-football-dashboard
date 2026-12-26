"""Draw the README chart from data/results.csv.

Run from the repository root:  python src/make_chart.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#666666"

results = pd.read_csv(ROOT / "data" / "results.csv")
points = results.pivot_table(index="Season", columns="Venue", values="Points", aggfunc="mean")

fig, ax = plt.subplots(figsize=(9, 4.6))
x = range(len(points))
empty = list(points.index).index("2020/21")
ax.axvspan(empty - 0.5, empty + 0.5, color="#eef1f5", zorder=0)
ax.text(empty, 1.80, "mostly empty\nstadiums", ha="center", va="top", fontsize=9, color=GREY)
for venue, color in (("Home", BLUE), ("Away", ORANGE)):
    ax.plot(x, points[venue], color=color, lw=2, marker="o", ms=6)
    ax.text(len(points) - 0.8, points[venue].iloc[-1], venue, va="center", color="#333333", fontweight="bold")
    for i, value in enumerate(points[venue]):
        ax.annotate(f"{value:.2f}", (i, value), xytext=(0, 9 if venue == "Home" else -16),
                    textcoords="offset points", ha="center", fontsize=9, color="#333333")
ax.set_xticks(list(x), points.index)
ax.set_xlim(-0.5, len(points) - 0.2)
ax.set_ylim(1.0, 1.82)
ax.set_ylabel("Points per match")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Home teams lost most of their edge when stadiums were empty",
             loc="left", fontweight="bold", fontsize=12)
fig.savefig(ROOT / "docs" / "home_advantage.png", dpi=130, bbox_inches="tight", facecolor="white")
