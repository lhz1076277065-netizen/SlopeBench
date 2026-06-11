from pathlib import Path
import matplotlib.pyplot as plt

def save_transfer_plot(df, path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(4.8, 3.6))
    ax.scatter(df["published_fs"], df["local_solver_fs"], label="local solver", marker="o")
    ax.scatter(df["published_fs"], df["surrogate_fs"], label="surrogate", marker="^")
    lo = min(df["published_fs"].min(), df["local_solver_fs"].min(), df["surrogate_fs"].min()) - 0.1
    hi = max(df["published_fs"].max(), df["local_solver_fs"].max(), df["surrogate_fs"].max()) + 0.1
    ax.plot([lo, hi], [lo, hi], color="black", lw=1)
    ax.set_xlabel("Reference FS")
    ax.set_ylabel("Recovered or surrogate FS")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(p, dpi=180)
    plt.close(fig)
    return p
