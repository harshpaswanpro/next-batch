"""Compare the four baking orders and write reports/, assets/ and web/data.json."""
import json
from pathlib import Path

import matplotlib
import yaml

from .model import RULES, compare

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def main():
    base = compare(C)
    runs = {n: compare({**C, "runs": n}, 30) for n in (12, 16, 20, 24)}
    wash = {n: compare({**C, "wash": n}, 30) for n in (10, 30, 60)}
    (ROOT / "reports/results.json").write_text(json.dumps({"base": base, "by_runs": runs, "by_wash_minutes": wash}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps(C))
    fig, ax = plt.subplots(figsize=(8, 3.6), dpi=150)
    for r, col, name in zip(RULES, ("#8a8f98", "#b06a2c", "#4f7fa8", "#7a2e4d"), ("As booked", "Earliest truck first", "By oven temperature", "Planned order")):
        ax.plot(list(runs), [runs[n][r]["lost_hours"] for n in runs], color=col, lw=2.4, marker="o", ms=4, label=name)
    ax.set(ylim=(0, None), xticks=list(runs), xlabel="Products baked in one night", ylabel="Hours lost between products")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/lost.png")
    for t, x in (("base", base), *runs.items(), *wash.items()):
        print(t, {k: {a: round(b, 1) for a, b in v.items()} for k, v in x.items()})


if __name__ == "__main__":
    main()
