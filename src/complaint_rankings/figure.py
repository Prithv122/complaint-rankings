from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def rank_interval_figure(year: int, result: dict, path: Path) -> None:
    rows = result["intervals"]
    x = range(1, len(rows) + 1)
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    ax.vlines(
        x,
        [r["low"] - 0.4 for r in rows],
        [r["high"] + 0.4 for r in rows],
        color="#7aa6c2",
        linewidth=2,
        label="90% rank interval",
    )
    ax.plot(x, list(x), color="#1f3b4d", linewidth=1.5, label="published position")
    ax.set_xlabel("Published position (1 = fewest upheld complaints per $ premium)")
    ax.set_ylabel("Rank the data support")
    ax.set_title(f"New York motor-insurer complaint ranking, {year}: how firm is each position?")
    ax.invert_yaxis()
    ax.legend(frameon=False, loc="lower left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)
