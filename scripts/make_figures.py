"""Regenerates every figure in figures/ from data/*.csv and the counts quoted in the findings.

Usage:  python scripts/make_figures.py      (needs matplotlib + numpy)
"""
import csv
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

INK = "#1f2933"
MUTED = "#7b8794"
GRID = "#e4e7eb"
BLUE = "#2563eb"
ORANGE = "#ea580c"
GREEN = "#16a34a"
RED = "#dc2626"
PURPLE = "#7c3aed"
GREY = "#9aa5b1"
FAM_COLOR = {
    "v3-replica": BLUE, "v3-family": "#60a5fa", "official-prompt": GREY, "early-prompt": "#cbd2d9",
    "multi-agent": PURPLE, "lora": ORANGE, "smaller-model": "#a16207", "small-model": GREEN,
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "svg.fonttype": "none", "figure.dpi": 110,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name), format="svg", bbox_inches="tight")
    plt.close(fig)


rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "submissions.csv"), encoding="utf-8")))
scored = [r for r in rows if r["public_score"]]
for r in scored:
    r["pub"] = float(r["public_score"]); r["priv"] = float(r["private_score"]); r["bytes"] = int(r["output_bytes"])

# ---------------------------------------------------------------- 1. identical replicas
rep = [r for r in scored if r["family"] == "v3-replica"]
healthy = [r for r in rep if r["bytes"] > 60000]
fig, ax = plt.subplots(figsize=(8, 4.2))
for i, r in enumerate(rep):
    ax.plot([i, i], [r["pub"], r["priv"]], color=GRID, lw=3, zorder=1)
    ax.scatter(i, r["pub"], facecolor="white", edgecolor=BLUE, lw=2.2, s=110, zorder=3, label="public split" if i == 0 else None)
    ax.scatter(i, r["priv"], color=ORANGE, s=40, zorder=4, marker="D", label="private split" if i == 0 else None)
ax.set_xticks(range(len(rep)), [r["id"] for r in rep], rotation=30, ha="right")
ax.set_ylabel("score (fraction of tasks solved)")
pm, ps = st.mean(r["pub"] for r in healthy), st.stdev(r["pub"] for r in healthy)
qm, qs = st.mean(r["priv"] for r in healthy), st.stdev(r["priv"] for r in healthy)
ax.set_title(f"The same agent package, submitted {len(rep)} times\n"
             f"healthy runs: public {pm:.3f} ± {ps:.3f}, private {qm:.3f} ± {qs:.3f}", color=INK, fontsize=11, loc="left")
ax.legend(frameon=False, loc="upper right")
save(fig, "fig1_identical_replicas.svg")

# ---------------------------------------------------------------- 2. public vs private, all submissions
fig, ax = plt.subplots(figsize=(6.4, 5.6))
seen = set()
rng = np.random.default_rng(7)
for r in scored:
    f = r["family"]
    jx, jy = rng.uniform(-0.002, 0.002, 2)
    ax.scatter(r["pub"] + jx, r["priv"] + jy, color=FAM_COLOR[f], s=48, edgecolor="white", lw=0.6,
               label=f if f not in seen else None, zorder=3)
    seen.add(f)
ax.plot([0, 0.26], [0, 0.26], color=MUTED, ls="--", lw=1, zorder=1)
ax.text(0.205, 0.215, "public = private", color=MUTED, fontsize=8, rotation=41)
x = np.array([r["pub"] for r in scored if r["model"] == "31B" and r["bytes"] > 60000])
y = np.array([r["priv"] for r in scored if r["model"] == "31B" and r["bytes"] > 60000])
rho = np.corrcoef(x, y)[0, 1]
ax.set_xlabel("public-split score"); ax.set_ylabel("private-split score")
ax.set_title(f"Public vs private score, every submission\n31B healthy runs: Pearson r = {rho:.2f} (n = {len(x)})",
             color=INK, fontsize=11, loc="left")
ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_xlim(-0.005, 0.26); ax.set_ylim(-0.005, 0.26)
save(fig, "fig2_public_vs_private.svg")

# ---------------------------------------------------------------- 3. output size as a proxy
fig, ax = plt.subplots(figsize=(7, 4.2))
b = np.array([r["bytes"] for r in rep]) / 1000
ax.scatter(b, [r["pub"] for r in rep], color=BLUE, s=55, label="public split")
ax.scatter(b, [r["priv"] for r in rep], color=ORANGE, marker="D", s=55, label="private split")
for r in rep:
    ax.annotate(r["id"].replace("v3-", ""), (r["bytes"] / 1000, r["priv"]), xytext=(4, -11), textcoords="offset points",
                fontsize=7.5, color=MUTED)
hb = np.array([r["bytes"] for r in healthy]); hp = np.array([r["pub"] for r in healthy]); hq = np.array([r["priv"] for r in healthy])
ax.set_xlabel("total output size of the run (kB)")
ax.set_ylabel("score")
ax.set_title(f"A proxy that tracked the public split ran backwards on the private one\n"
             f"healthy replicas (n = 8): r(size, public) = {np.corrcoef(hb, hp)[0,1]:+.2f}, r(size, private) = {np.corrcoef(hb, hq)[0,1]:+.2f}",
             color=INK, fontsize=11, loc="left")
ax.legend(frameon=False, loc="lower right")
save(fig, "fig3_output_size_proxy.svg")

# ---------------------------------------------------------------- 4. reliability shape (G37 bench)
fig, ax = plt.subplots(figsize=(7, 1.9))
parts = [("always solved", 6, GREEN), ("sometimes", 6, "#f59e0b"), ("never solved", 25, "#cbd2d9")]
left = 0
for lab, n, c in parts:
    ax.barh(0, n, left=left, color=c, edgecolor="white")
    ax.text(left + n / 2, 0, f"{lab}\n{n}", ha="center", va="center", fontsize=9, color=INK)
    left += n
ax.set_xlim(0, 37); ax.set_yticks([]); ax.grid(False)
ax.set_xlabel("37 held-out tasks, 5 independent runs each")
ax.set_title("Most of the variance lives in a few 'sometimes' tasks", color=INK, fontsize=11, loc="left")
save(fig, "fig4_always_sometimes_never.svg")

# ---------------------------------------------------------------- 5. first divergence
div = [("paralysis\n(read, never edited)", 54), ("wrong fix\n(right place)", 31), ("scope\n(too few / many places)", 12),
       ("wrong place", 11), ("verification", 4), ("not a decision\n(infra / tool format)", 9)]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
y = np.arange(len(div))[::-1]
ax.barh(y, [d[1] for d in div], color=[BLUE] * 5 + [GREY])
for yy, (lab, n) in zip(y, div):
    ax.text(n + 0.8, yy, str(n), va="center", fontsize=9)
ax.set_yticks(y, [d[0] for d in div], fontsize=8.5)
ax.set_xlabel("losing sessions (of 121)")
ax.set_title("Where a losing session first diverges from a winning one\n112 of 121 are decisions taken by the model",
             color=INK, fontsize=11, loc="left")
save(fig, "fig5_first_divergence.svg")

# ---------------------------------------------------------------- 6. replay of failure decisions
pts = ["fastapi 14430", "fastapi 15589", "rich 3180", "rich 4077", "pennylane 7025", "k8s-python 2100 a",
       "k8s-python 2100 b", "harmonica 479", "fastapi 14482", "rich 3278 a", "rich 3278 b", "rich 3278 c", "rich 3480"]
rep02 = [12, 0, 0, 0, 1, 13, 6, 15, 9, 14, 0, 0, 14]
rep10 = [12, 0, 0, 3, 2, 13, 5, 11, 7, 14, 0, 0, 10]
cor10 = [0] * 11 + [1, 0]
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
for ax, reps, cor, ttl in ((axs[0], rep02, [0] * 13, "temperature 0.2"), (axs[1], rep10, cor10, "temperature 1.0")):
    yy = np.arange(len(pts))[::-1]
    other = [16 - a - c for a, c in zip(reps, cor)]
    ax.barh(yy, reps, color=RED, label="repeated the losing call")
    ax.barh(yy, other, left=reps, color="#cbd2d9", label="other wrong / deferred")
    ax.barh(yy, cor, left=[a + o for a, o in zip(reps, other)], color=GREEN, label="correct decision")
    ax.set_title(f"{ttl}: correct {sum(cor)}/208", color=INK, fontsize=10, loc="left")
    ax.set_xlim(0, 16); ax.set_xlabel("16 continuations per failure point")
axs[0].set_yticks(np.arange(len(pts))[::-1], pts, fontsize=8.5)
fig.legend(*axs[1].get_legend_handles_labels(), frameon=False, fontsize=8.5, loc="lower center", ncol=3, bbox_to_anchor=(0.55, -0.04))
fig.suptitle("Re-sampling the exact turn where a losing session went wrong", x=0.01, ha="left", color=INK, fontsize=11)
save(fig, "fig6_failure_replay.svg")

# ---------------------------------------------------------------- 7. instructions vs structure
lab = ["identical retry after a\nrejected call, despite a rule", "first action = the assigned item\n(structured rail, 31B)",
       "first action = the assigned item\n(structured rail, E4B)"]
val = [71, 98, 98]
fig, ax = plt.subplots(figsize=(7.5, 2.8))
ax.barh([2, 1, 0], val, color=[RED, GREEN, GREEN])
for yy, v in zip([2, 1, 0], val):
    ax.text(v + 1, yy, f"{v}%", va="center")
ax.set_yticks([2, 1, 0], lab, fontsize=8.5); ax.set_xlim(0, 110); ax.set_xlabel("% of occasions")
ax.set_title("Text rules are ignored; structure is obeyed", color=INK, fontsize=11, loc="left")
save(fig, "fig7_rules_vs_structure.svg")

# ---------------------------------------------------------------- 8. small model failure anatomy
fig, ax = plt.subplots(figsize=(7.5, 2.8))
lab = ["long reasoning loop\n(thought >= 20k chars)", "action loop: same edit_file\nfailing >= 3x in a row",
       "action loop: same read/command\n>= 3x in a row"]
val = [2 / 213 * 100, 17 / 71 * 100, 9.5 / 71 * 100]
ax.barh([2, 1, 0], val, color=[GREY, ORANGE, "#fdba74"])
for yy, v in zip([2, 1, 0], val):
    ax.text(v + 0.6, yy, f"{v:.0f}%", va="center")
ax.set_yticks([2, 1, 0], lab, fontsize=8.5); ax.set_xlim(0, 35); ax.set_xlabel("% of failed sessions (E4B, 240 sessions)")
ax.set_title("A 4B model does not get stuck thinking; it gets stuck copying", color=INK, fontsize=11, loc="left")
save(fig, "fig8_small_model_loops.svg")

print("figures written to", FIG)
print(f"replicas healthy n={len(healthy)} public {pm:.4f}±{ps:.4f} private {qm:.4f}±{qs:.4f}; r31B={rho:.3f}")
