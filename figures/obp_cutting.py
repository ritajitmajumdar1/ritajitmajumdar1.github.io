# Regenerates assets/img/highlights/obp-cutting.png (run from the repo root).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Expectation values read from the paper's figures (pixel-measured against axis ticks);
# circuit-execution counts are exact (paper text and bar labels).
panels = [
    ("19-qubit Hamiltonian simulation", 0.870, [("Uncut", 1, 0.781), ("Cut", 1536, 0.795), ("Cut + OBP", 156, 0.806)], "10× fewer\nruns than Cut"),
    ("6-qubit VQE",                     -1.0,  [("Uncut", 1, -0.865), ("Cut", 432, -0.899), ("Cut + OBP", 144, -0.905)], "3× fewer\nruns than Cut"),
]
cols = ["#8c959f", "#f28e2b", "#2e8b57"]
ink, mid, green = "#1f2328", "#57606a", "#2e8b57"
plt.rcParams.update({"font.family": "DejaVu Sans"})

fig = plt.figure(figsize=(12, 7.6), dpi=100)
fig.text(0.5, 0.965, "Lower error, with far fewer circuit executions", ha="center", va="top",
         fontsize=30, fontweight="bold", color=ink)
for k, (title, ideal, rows, saving) in enumerate(panels):
    ax = fig.add_axes([0.095 + k * 0.48, 0.2, 0.40, 0.58])
    errs = [100 * abs(v - ideal) / abs(ideal) for _, _, v in rows]
    x = [0, 1, 2]
    ax.bar(x, errs, width=0.64, color=cols)
    top = 16
    for xi, (name, runs, _), e in zip(x, rows, errs):
        ax.text(xi, e + 0.35, f"{e:.1f}%", ha="center", va="bottom", fontsize=24,
                fontweight="bold", color=green if xi == 2 else ink)
        ax.text(xi, e / 2, f"{runs:,}\nrun" + ("" if runs == 1 else "s"), ha="center", va="center",
                fontsize=21 if runs < 1000 else 20, fontweight="bold", color="white", linespacing=1.1)
    ax.text(1.88, errs[2] + 3.4, saving, ha="center", va="bottom", fontsize=19, fontweight="bold", color=green,
            linespacing=1.1, bbox=dict(boxstyle="round,pad=0.35", fc="#e6f4ea", ec=green, lw=1.6))
    ax.set_ylim(0, top)
    ax.set_xlim(-0.55, 2.55)
    ax.set_xticks(x, [r[0] for r in rows], fontsize=21, color=ink)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.set_yticks([0, 5, 10, 15], ["0%", "5%", "10%", "15%"], fontsize=17, color=mid)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color("#8c959f")
    ax.grid(axis="y", color="#e5e7eb", lw=1)
    ax.set_axisbelow(True)
    ax.set_title(title, fontsize=21, fontweight="bold", color=ink, pad=12)
    if k == 0:
        ax.set_ylabel("Error vs ideal", fontsize=19, color=mid)
fig.text(0.5, 0.03, "Bar height: error of the expectation value (lower is better).  Inside each bar: circuit executions.",
         ha="center", fontsize=16.5, color=mid)
fig.savefig("assets/img/highlights/obp-cutting.png", facecolor="white")
