# Graphs for presenting: how good is each model compared with its baseline?
#
# Every graph answers one question about quality, and every number in it is read from a saved
# result file (or, for Models A and B, worked out here from their frozen prediction files).
#
#   1. accuracy_vs_baseline.png     each model and its baseline, against guessing
#   2. what_physics_adds.png        model minus baseline, with the range luck allows
#   3. precision_vs_base_rate.png   when a model calls a big move, how often is it right?
#
# "Baseline" means: the same model with the physics inputs removed (Model B for Model A, and the
# "control" for Models A2 and A4). Model S1 is left out of these graphs (asked for on 18 Dec);
# its numbers stay in docs/results.md, steps 13 to 16.
#
# Run from the repo's top folder:   python scripts/make_presentation_graphs.py
# It writes results/presentation_graphs/*.png, numbers_behind_the_graphs.csv and summary.txt.

import os

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = "results/presentation_graphs"
R = "results"
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8c8c8c"       # model, baseline, news version, reference
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
N_BOOT, MEAN_BLOCK, BOOT_SEED = 5000, 20, 42                                # as in every notebook since step 8
log = []                                                                    # every plotted number, with its source


def note(graph, what, value, source):
    log.append({"graph": graph, "what": what, "value": value, "source": source})


def tidy(ax, grid="x"):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=SOFT, length=0, labelsize=10)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def heading(fig, title, subtitle):
    fig.text(0.04, 0.955, title, fontsize=15, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.04, 0.895, subtitle, fontsize=10.5, color=SOFT, ha="left", va="top")


def footer(fig, text):
    fig.text(0.04, 0.025, text, fontsize=8.5, color=SOFT, ha="left", va="bottom")


def bootstrap_indices(n_days, rng):
    # Stationary bootstrap: resample days in blocks of random length (average 20 days)
    idx = np.empty((N_BOOT, n_days), dtype=np.int32)
    idx[:, 0] = rng.integers(0, n_days, N_BOOT)
    jump = rng.random((N_BOOT, n_days)) < 1.0 / MEAN_BLOCK
    fresh = rng.integers(0, n_days, (N_BOOT, n_days))
    for t in range(1, n_days):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % n_days)
    return idx


def balanced_accuracy(pred, true):
    return 100 * np.mean([((pred == v) & (true == v)).sum() / (true == v).sum() for v in (-1, 0, 1)])


def fmt(value, decimals=1, sign=False):
    # Rounds the way it is taught at school (a 5 rounds away from zero) and returns text.
    scale = 10 ** decimals
    rounded = float(np.sign(value) * np.floor(abs(value) * scale + 0.5) / scale)
    return f"{rounded:+.{decimals}f}" if sign else f"{rounded:.{decimals}f}"


def low_high(text):
    low, high = text.replace("+", "").split(" to ")
    return float(low), float(high)


os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------------------------
# The numbers
# ---------------------------------------------------------------------------------------------
# Models A and B: worked out here from the two frozen prediction files (751 test days)
pred_a, pred_b = pd.read_csv(f"{R}/predictions_A.csv"), pd.read_csv(f"{R}/predictions_B.csv")
true = pred_a["actual"].values
assert (true == pred_b["actual"].values).all()
idx = bootstrap_indices(len(true), np.random.default_rng(BOOT_SEED))
boot = {name: np.array([balanced_accuracy(p[i], true[i]) for i in idx]) for name, p in (("A", pred_a["predicted"].values), ("B", pred_b["predicted"].values))}
score_a, score_b = balanced_accuracy(pred_a["predicted"].values, true), balanced_accuracy(pred_b["predicted"].values, true)
range_a, range_b = np.percentile(boot["A"], [2.5, 97.5]), np.percentile(boot["B"], [2.5, 97.5])
gap_ab, gap_ab_range = score_a - score_b, np.percentile(boot["A"] - boot["B"], [2.5, 97.5])


def precision(pred, value):
    said = pred == value
    return 100 * (said & (true == value)).sum() / said.sum()


s11 = pd.read_csv(f"{R}/step11_prediction_quality/against_guessing.csv", index_col=[0, 1]).loc["fair days"]
v11 = pd.read_csv(f"{R}/step11_prediction_quality/verdict.csv", index_col=0)["fair days"]
m11 = pd.read_csv(f"{R}/step11_prediction_quality/scores_median.csv").set_index(["block", "model"]).loc["fair days"]
b11 = pd.read_csv(f"{R}/step11_prediction_quality/base_rates.csv", index_col=0).loc["fair days"]
s12 = pd.read_csv(f"{R}/step12_better_model/kept_back_against_guessing.csv", index_col=0)
d12 = pd.read_csv(f"{R}/step12_better_model/kept_back_differences.csv", index_col=0).loc["Model A4 - its control (the physics inputs)"]
m12 = pd.read_csv(f"{R}/step12_better_model/scores_median.csv", header=[0, 1], index_col=0)["kept-back days"]
pairs = [   # name, days, guessing, model (score, low, high), baseline (score, low, high), source
    ("Model A  vs  Model B", "751 test days", 100 / 3, (score_a, *range_a), (score_b, *range_b), "worked out here from results/predictions_A.csv and predictions_B.csv"),
    ("Model A2", "861 newest days", 100 / 3, (float(s11.iloc[0, 0]), *low_high(s11.iloc[0, 1])), (float(s11.iloc[1, 0]), *low_high(s11.iloc[1, 1])), "results/step11_prediction_quality/against_guessing.csv"),
    ("Model A4", "861 newest days", 100 / 3, (float(s12.iloc[0, 0]), *low_high(s12.iloc[0, 1])), (float(s12.iloc[1, 0]), *low_high(s12.iloc[1, 1])), "results/step12_better_model/kept_back_against_guessing.csv"),
]
for name, days, guess, model, base, source in pairs:
    note("1 accuracy", f"{name}: with physics, balanced accuracy % (low, high)", tuple(round(float(x), 2) for x in model), source)
    note("1 accuracy", f"{name}: baseline without physics (low, high)", tuple(round(float(x), 2) for x in base), source)

# ---------------------------------------------------------------------------------------------
# Graph 1. Accuracy: each model and its baseline, against guessing
# ---------------------------------------------------------------------------------------------
guess = 100 / 3
assert all(model[0] > base[0] for _, _, _, model, base, _ in pairs)                 # the title below says so
above_guess = sum(1 for _, _, _, model, _, _ in pairs if model[1] > guess)          # models whose whole range is above guessing
fig, ax = plt.subplots(figsize=(11, 5.6))
fig.subplots_adjust(left=0.2, right=0.955, top=0.70, bottom=0.17)
heading(fig, "With physics, every model scores above its baseline",
        "Balanced accuracy on days the model had not seen. Dot = score; line = the range it could plausibly be (95%). "
        + ("None is clearly above guessing." if above_guess == 0 else f"{above_guess} of {len(pairs)} are clearly above guessing."))
for y, (name, days, _, model, base, _) in enumerate(pairs):
    for offset, (value, low, high), colour in ((-0.17, model, BLUE), (0.17, base, ORANGE)):
        ax.plot([low, high], [y + offset] * 2, color=colour, linewidth=2, solid_capstyle="round")
        ax.plot(value, y + offset, "o", color=colour, markersize=9, markeredgecolor="white", markeredgewidth=1.5)
        ax.text(high + 0.25, y + offset, f"{fmt(value)}%", color=INK, fontsize=10.5, va="center", ha="left",
                bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.axvline(guess, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(guess + 0.12, -0.62, f"guessing: {fmt(guess)}%", color=SOFT, fontsize=9.5, ha="left", va="center")
ax.set_yticks(range(len(pairs)))
ax.set_yticklabels([f"{name}\n{days}" for name, days, *_ in pairs], color=INK, fontsize=10.5)
ax.set_ylim(len(pairs) - 0.45, -0.72)
ax.set_xlabel("balanced accuracy, %", color=SOFT, fontsize=10)
ax.set_title("Which comes first: a big rise, a big fall, or neither?", color=INK, fontsize=10.5, loc="left", pad=10)
ax.set_xlim(min(min(m[1], b[1]) for _, _, _, m, b, _ in pairs) - 1.5, max(max(m[2], b[2]) for _, _, _, m, b, _ in pairs) + 2.5)
tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=2, label="with the physics inputs"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=2, label="baseline: the same model without them")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.86), ncol=2, labelcolor=INK)
footer(fig, "Source: results/ of steps 11 and 12; Models A and B from their frozen prediction files. Exploratory, not official results.")
fig.savefig(f"{OUT}/1_accuracy_vs_baseline.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graph 2. What the physics inputs add: model minus baseline
# ---------------------------------------------------------------------------------------------
gaps = [("Model A  minus  Model B", gap_ab, tuple(gap_ab_range), "worked out here from the two frozen prediction files"),
        ("Model A2  minus  its baseline", float(v11["difference, average of seeds"]), low_high(v11["95% range of the difference"]), "results/step11_prediction_quality/verdict.csv"),
        ("Model A4  minus  its baseline", float(d12["difference in points"]), low_high(d12["95% range"]), "results/step12_better_model/kept_back_differences.csv")]
fig, ax = plt.subplots(figsize=(11, 4.8))
fig.subplots_adjust(left=0.24, right=0.955, top=0.78, bottom=0.2)
clear = sum(1 for _, _, (low, _), _ in gaps if low > 0)
heading(fig, f"The physics inputs add {fmt(min(g[1] for g in gaps), 0)} to {fmt(max(g[1] for g in gaps), 0)} points; in {clear} of {len(gaps)} models the range clears zero",
        "Balanced accuracy of the model minus its baseline (the same model without physics), in points. Line = the range luck allows (95%).")
for y, (name, gap, (low, high), source) in enumerate(gaps):
    ax.plot([low, high], [y, y], color=BLUE, linewidth=2, solid_capstyle="round")
    ax.plot(gap, y, "o", color=BLUE, markersize=10, markeredgecolor="white", markeredgewidth=1.5)
    ax.text(high + 0.25, y, f"{fmt(gap, sign=True)}  ({fmt(low, sign=True)} to {fmt(high, sign=True)})", color=INK, fontsize=10.5, va="center", ha="left")
    note("2 what physics adds", f"{name}: points (low, high)", (round(float(gap), 2), round(float(low), 2), round(float(high), 2)), source)
ax.axvline(0, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(-0.15, -0.55, "no difference", color=SOFT, fontsize=9.5, ha="right", va="center")
ax.set_yticks(range(len(gaps)))
ax.set_yticklabels([g[0] for g in gaps], color=INK, fontsize=10.5)
ax.set_ylim(len(gaps) - 0.5, -0.75)
ax.set_xlim(min(g[2][0] for g in gaps) - 1.2, max(g[2][1] for g in gaps) + 4.6)
ax.set_xlabel("points of balanced accuracy gained by adding the physics inputs", color=SOFT, fontsize=10)
tidy(ax)
footer(fig, "Each pair is scored on its own held-out days. Models A2 and A4 share the same newest days, so their two results are not independent.")
fig.savefig(f"{OUT}/2_what_physics_adds.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graph 3. Precision: when a model calls a big move, how often is it right?
# ---------------------------------------------------------------------------------------------
base_ab = {v: 100 * (true == v).mean() for v in (-1, 1)}
calls = [   # label, model precision, baseline precision, base rate, source
    ("Model A says “strong buy”", precision(pred_a["predicted"].values, 1), precision(pred_b["predicted"].values, 1), base_ab[1], "frozen prediction files"),
    ("Model A says “strong sell”", precision(pred_a["predicted"].values, -1), precision(pred_b["predicted"].values, -1), base_ab[-1], "frozen prediction files"),
    ("Model A2 says “big rise”", m11.loc["A2", "big rise: precision %"], m11.loc["control", "big rise: precision %"], b11["big rise %"], "results/step11_prediction_quality/"),
    ("Model A2 says “big fall”", m11.loc["A2", "big fall: precision %"], m11.loc["control", "big fall: precision %"], b11["big fall %"], "results/step11_prediction_quality/"),
    ("Model A4 says “big rise”", m12.loc["big rise: precision %", "Model A4"], m12.loc["big rise: precision %", "Control (no physics)"], b11["big rise %"], "results/step12_better_model/scores_median.csv"),
    ("Model A4 says “big fall”", m12.loc["big fall: precision %", "Model A4"], m12.loc["big fall: precision %", "Control (no physics)"], b11["big fall %"], "results/step12_better_model/scores_median.csv"),
]
fig, ax = plt.subplots(figsize=(11, 5.9))
fig.subplots_adjust(left=0.245, right=0.955, top=0.76, bottom=0.17)
above = sum(1 for _, model, _, base_rate, _ in calls if model > base_rate)
margin = max(model - base_rate for _, model, _, base_rate, _ in calls)
heading(fig, f"Precision: {above} of {len(calls)} kinds of call beat the base rate, by {fmt(margin)} points at most",
        "When the model says a big move is coming, how often is it right? The base rate is how often that move happens anyway.")
for y, (label, model, base, base_rate, source) in enumerate(calls):
    ax.plot([base_rate] * 2, [y - 0.3, y + 0.3], color=GREY, linewidth=3, solid_capstyle="round")
    ax.plot([min(model, base), max(model, base)], [y, y], color=GRID, linewidth=2, zorder=1)
    ax.plot(base, y, "o", color=ORANGE, markersize=9, markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    ax.plot(model, y, "o", color=BLUE, markersize=10, markeredgecolor="white", markeredgewidth=1.5, zorder=4)
    right = max(model, base, base_rate)
    ax.text(right + 0.7, y, f"{fmt(model)}%   (base rate {fmt(base_rate)}%)", color=INK, fontsize=10, va="center", ha="left")
    note("3 precision", f"{label}: model, baseline, base rate (%)", (round(float(model), 2), round(float(base), 2), round(float(base_rate), 2)), source)
ax.set_yticks(range(len(calls)))
ax.set_yticklabels([c[0] for c in calls], color=INK, fontsize=10.5)
ax.set_ylim(len(calls) - 0.5, -0.6)
ax.set_xlim(min(min(c[1], c[2], c[3]) for c in calls) - 2, max(max(c[1], c[2], c[3]) for c in calls) + 9)
ax.set_xlabel("how often the call was right, %", color=SOFT, fontsize=10)
tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=0, label="with the physics inputs"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=0, label="baseline: without them"),
           plt.Line2D([], [], color=GREY, linewidth=3, label="base rate: how often it happens anyway")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.855), ncol=3, labelcolor=INK)
footer(fig, "Median of 5 runs for Models A2 and A4, on their 861 newest days. Models A and B are single runs on their 751 test days. Exploratory.")
fig.savefig(f"{OUT}/3_precision_vs_base_rate.png", dpi=200)
plt.close(fig)

pd.DataFrame(log).to_csv(f"{OUT}/numbers_behind_the_graphs.csv", index=False)
summary = [
    f"Models A and B on their {len(true)} test days: balanced accuracy {fmt(score_a, 2)}% and {fmt(score_b, 2)}% (guessing = 33.3%)",
    f"their 95% ranges: {fmt(range_a[0])}% to {fmt(range_a[1])}% and {fmt(range_b[0])}% to {fmt(range_b[1])}%",
    f"Model A minus Model B: {fmt(gap_ab, 2, sign=True)} points, 95% range {fmt(gap_ab_range[0], sign=True)} to {fmt(gap_ab_range[1], sign=True)}",
    f"physics gaps whose 95% range clears zero: {clear} of {len(gaps)}",
    f"kinds of call with precision above the base rate: {above} of {len(calls)}; the largest margin is {fmt(margin)} points",
    f"models whose 95% range is wholly above guessing: {above_guess} of {len(pairs)}",
]
with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as f:       # saved so the docs can quote these lines
    f.write("\n".join(summary) + "\n")
print("\n".join(summary))
print("wrote", sorted(os.listdir(OUT)))
