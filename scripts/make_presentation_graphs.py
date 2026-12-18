# Graphs for presenting: how good is each model compared with its baseline?
#
# Every graph answers one question about quality, and every number in it is read from a saved
# result file (or, for Models A and B, worked out here from their frozen prediction files).
#
#   1. accuracy_vs_baseline.png     each model and its baseline, against guessing
#   2. what_physics_adds.png        model minus baseline, with the range luck allows
#   3. precision_vs_base_rate.png   when a model calls a big move, how often is it right?
#   4. news_version_vs_baseline.png Model S1 with the news inputs, against Model S1 without them
#   5. model_S1_year_by_year.png    Model S1 and its baseline in each year
#
# "Baseline" means: the same model with the physics inputs removed (Model B for Model A, and the
# "control" for the later models). In graph 4 the baseline is Model S1 itself.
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
s13 = pd.read_csv(f"{R}/step13_new_information/model_S1_against_guessing.csv", index_col=0)
m13 = pd.read_csv(f"{R}/step13_new_information/model_S1_kept_back_scores.csv", index_col=0)
t13 = pd.read_csv(f"{R}/step13_new_information/model_S1_target.csv")
swing_base = float(t13.iloc[1, 1].split("base rate of ")[1].split("%")[0])
# Model S1's physics gap and its range were printed by the step 13 notebook and copied into its run notes
notes13 = open(f"{R}/step13_new_information/run_notes.txt", encoding="utf-8").read()
import json, re
nb13 = json.load(open("notebooks/step13_new_information_and_swing.ipynb", encoding="utf-8"))
printed = "".join("".join(o.get("text", "")) for c in nb13["cells"] if c["cell_type"] == "code" for o in c.get("outputs", []) if o["output_type"] == "stream")
found = re.search(r"The physics inputs \(Model S1 minus its control\): \{'difference in points': np\.float64\(([-\d.]+)\), '95% range': '([^']+)'", printed)
gap_s1, gap_s1_range = float(found.group(1)), low_high(found.group(2))

pairs = [   # name, days, guessing, model (score, low, high), baseline (score, low, high), source
    ("Model A  vs  Model B", "751 test days", 100 / 3, (score_a, *range_a), (score_b, *range_b), "worked out here from results/predictions_A.csv and predictions_B.csv"),
    ("Model A2", "861 newest days", 100 / 3, (float(s11.iloc[0, 0]), *low_high(s11.iloc[0, 1])), (float(s11.iloc[1, 0]), *low_high(s11.iloc[1, 1])), "results/step11_prediction_quality/against_guessing.csv"),
    ("Model A4", "861 newest days", 100 / 3, (float(s12.iloc[0, 0]), *low_high(s12.iloc[0, 1])), (float(s12.iloc[1, 0]), *low_high(s12.iloc[1, 1])), "results/step12_better_model/kept_back_against_guessing.csv"),
    ("Model S1", "849 newest days", 50.0, (float(s13.iloc[0, 0]), *low_high(s13.iloc[0, 1])), (float(s13.iloc[1, 0]), *low_high(s13.iloc[1, 1])), "results/step13_new_information/model_S1_against_guessing.csv"),
]
for name, days, guess, model, base, source in pairs:
    note("1 accuracy", f"{name}: with physics, balanced accuracy % (low, high)", tuple(round(float(x), 2) for x in model), source)
    note("1 accuracy", f"{name}: baseline without physics (low, high)", tuple(round(float(x), 2) for x in base), source)

# ---------------------------------------------------------------------------------------------
# Graph 1. Accuracy: each model and its baseline, against guessing
# ---------------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), gridspec_kw={"width_ratios": [3, 1.25], "wspace": 0.32})
fig.subplots_adjust(left=0.19, right=0.965, top=0.70, bottom=0.17)
heading(fig, "With physics, every model scores above its baseline",
        "Balanced accuracy on days the model had not seen. Dot = score; line = the range it could plausibly be (95%). None is clearly above guessing.")
for ax, group, guess, label in ((axes[0], pairs[:3], 100 / 3, "Which comes first: a big rise, a big fall, or neither?"), (axes[1], pairs[3:], 50.0, "Is a big move coming?")):
    for y, (name, days, _, model, base, _) in enumerate(group):
        for offset, (value, low, high), colour in ((-0.17, model, BLUE), (0.17, base, ORANGE)):
            ax.plot([low, high], [y + offset] * 2, color=colour, linewidth=2, solid_capstyle="round")
            ax.plot(value, y + offset, "o", color=colour, markersize=9, markeredgecolor="white", markeredgewidth=1.5)
            ax.text(high + 0.35, y + offset, f"{fmt(value)}%", color=INK, fontsize=10, va="center", ha="left",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    ax.axvline(guess, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
    ax.text(guess + 0.2, -0.62, f"guessing: {fmt(guess)}%", color=SOFT, fontsize=9.5, ha="left", va="center")
    ax.set_yticks(range(len(group)))
    ax.set_yticklabels([f"{name}\n{days}" for name, days, *_ in group], color=INK, fontsize=10.5)
    ax.set_ylim(len(group) - 0.45, -0.72)
    ax.set_xlabel("balanced accuracy, %", color=SOFT, fontsize=10)
    ax.set_title(label, color=INK, fontsize=10.5, loc="left", pad=10)
    low_all = min(min(m[1], b[1]) for _, _, _, m, b, _ in group)
    high_all = max(max(m[2], b[2]) for _, _, _, m, b, _ in group)
    ax.set_xlim(low_all - 1.5, high_all + 4.2)
    tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=2, label="with the physics inputs"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=2, label="baseline: the same model without them")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.86), ncol=2, labelcolor=INK)
footer(fig, "Source: results/ of steps 11, 12 and 13; Models A and B from their frozen prediction files. Exploratory, not official results.")
fig.savefig(f"{OUT}/1_accuracy_vs_baseline.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graph 2. What the physics inputs add: model minus baseline
# ---------------------------------------------------------------------------------------------
gaps = [("Model A  minus  Model B", gap_ab, tuple(gap_ab_range), "worked out here from the two frozen prediction files"),
        ("Model A2  minus  its baseline", float(v11["difference, average of seeds"]), low_high(v11["95% range of the difference"]), "results/step11_prediction_quality/verdict.csv"),
        ("Model A4  minus  its baseline", float(d12["difference in points"]), low_high(d12["95% range"]), "results/step12_better_model/kept_back_differences.csv"),
        ("Model S1  minus  its baseline", gap_s1, gap_s1_range, "saved output of notebooks/step13_new_information_and_swing.ipynb")]
fig, ax = plt.subplots(figsize=(11, 5.2))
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
footer(fig, "Each pair is scored on its own held-out days. Models A2, A4 and S1 share the same newest days, so their three results are not independent.")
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
    ("Model S1 says “swing”", m13.loc["swing: precision %", "Model S1"], m13.loc["swing: precision %", "Model S1 without physics"], swing_base, "results/step13_new_information/"),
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
ax.set_xlim(8, 54)
ax.set_xlabel("how often the call was right, %", color=SOFT, fontsize=10)
tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=0, label="with the physics inputs"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=0, label="baseline: without them"),
           plt.Line2D([], [], color=GREY, linewidth=3, label="base rate: how often it happens anyway")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.855), ncol=3, labelcolor=INK)
footer(fig, "Median of 5 runs for Models A2, A4 and S1, on their newest days. Models A and B are single runs on their 751 test days. Exploratory.")
fig.savefig(f"{OUT}/3_precision_vs_base_rate.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graph 4. Model S1 with the news inputs, against Model S1 without them
# ---------------------------------------------------------------------------------------------
step14 = pd.read_csv(f"{R}/step14_news_on_swing/search_on_development_days.csv").set_index("setup")
sets = pd.read_csv(f"{R}/step16_noise_range/sets.csv")
random9 = sets[(sets["kind of random column"].str.startswith("very slow")) & (sets["random columns"] == 9)]["median"].values
seeds = [f"seed {s}" for s in (42, 1, 2, 3, 4)]
rows = [("Model S1\n(the baseline here)", step14.loc["start (Model S1's inputs)"], BLUE),
        ("Model S1 + all nine\nnews and event inputs", step14.loc["all nine of Model A3's event inputs"], AQUA),
        ("Model S1 + the AI\nnews tone only", step14.loc["news tone (FinBERT)"], AQUA)]
fig, ax = plt.subplots(figsize=(11, 5.6))
fig.subplots_adjust(left=0.235, right=0.955, top=0.78, bottom=0.17)
below = int((random9 < float(rows[1][1]["median"])).sum())
heading(fig, "Adding the news inputs did not beat the baseline",
        "Balanced accuracy on 1,276 comparison days. Small dots = each of 5 runs; bar = the middle run. Guessing scores 50%.")
for y, (label, row, colour) in enumerate(rows):
    ax.plot([float(row[s]) for s in seeds], [y] * 5, "o", color=colour, alpha=0.45, markersize=7)
    ax.plot([float(row["median"])] * 2, [y - 0.26, y + 0.26], color=colour, linewidth=4, solid_capstyle="round")
    extra = "" if y == 0 else f"   ahead of the baseline on {row['seeds ahead']} runs"
    ax.text(max(float(row[s]) for s in seeds) + 0.12, y, f"{fmt(float(row['median']))}%{extra}", color=INK, fontsize=10.5, va="center", ha="left")
    note("4 news version", f"{label.replace(chr(10), ' ')}: median of 5 runs %", round(float(row["median"]), 2), "results/step14_news_on_swing/search_on_development_days.csv")
y = len(rows)
rng = np.random.default_rng(0)
ax.plot(random9, y + rng.uniform(-0.14, 0.14, len(random9)), "o", color=GREY, alpha=0.55, markersize=7)
ax.text(random9.max() + 0.12, y, f"{below} of {len(random9)} scored below the news version", color=INK, fontsize=10.5, va="center", ha="left")
note("4 news version", "random-column copies scoring below the nine-input version", f"{below} of {len(random9)}", "results/step16_noise_range/sets.csv")
ax.axvline(50, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(50.06, -0.55, "guessing: 50%", color=SOFT, fontsize=9.5, ha="left", va="center")
ax.set_yticks(range(len(rows) + 1))
ax.set_yticklabels([r[0] for r in rows] + ["30 copies of Model S1 given\nnine columns of random numbers"], color=INK, fontsize=10.5)
ax.set_ylim(len(rows) + 0.55, -0.7)
ax.set_xlim(49.5, 57.6)
ax.set_xlabel("balanced accuracy, %", color=SOFT, fontsize=10)
tidy(ax)
footer(fig, "Comparison days: 31 Jan 2021 to 29 Jul 2024. Each grey dot is the middle of 5 runs. Source: results/ of steps 14 and 16. Exploratory.")
fig.savefig(f"{OUT}/4_news_version_vs_baseline.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graph 5. Model S1 and its baseline, year by year
# ---------------------------------------------------------------------------------------------
years = pd.read_csv(f"{R}/step13_new_information/model_S1_by_year.csv", index_col=0)
fig, ax = plt.subplots(figsize=(11, 5.4))
fig.subplots_adjust(left=0.075, right=0.86, top=0.78, bottom=0.17)
above_years = int((years["Model S1"] > 50).sum())
heading(fig, f"Model S1 scored above guessing in {above_years} of {len(years)} years",
        "Balanced accuracy for “is a big move coming?”, year by year. Guessing scores 50%.")
for column, colour, label in (("Model S1", BLUE, "Model S1"), ("without physics", ORANGE, "baseline:\nwithout physics")):
    ax.plot(years.index, years[column], "-o", color=colour, linewidth=2, markersize=8, markeredgecolor="white", markeredgewidth=1.5)
    ax.text(years.index[-1] + 0.12, years[column].iloc[-1], label, color=INK, fontsize=10.5, va="center", ha="left")
    for year, value in years[column].items():
        note("5 year by year", f"{column}, {year}: balanced accuracy %", round(float(value), 2), "results/step13_new_information/model_S1_by_year.csv")
for year, value in years["Model S1"].items():
    higher = value >= years.loc[year, "without physics"]            # put the number on the free side of the two lines
    ax.text(year, value + (1.0 if higher else -1.0), fmt(value), color=INK, fontsize=10, ha="center", va="bottom" if higher else "top")
ax.plot([years.index[0] - 0.3, years.index[-1] + 0.05], [50, 50], color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(years.index[-1] + 0.12, 50, "guessing: 50%", color=SOFT, fontsize=10, va="center", ha="left")
ax.set_xticks(years.index)
ax.set_xticklabels([str(y) for y in years.index])
ax.set_ylabel("balanced accuracy, %", color=SOFT, fontsize=10)
ax.set_ylim(42, 63)
tidy(ax, grid="y")
footer(fig, f"{int(years['days'].iloc[0])} days in {years.index[0]} and {int(years['days'].iloc[-1])} in {years.index[-1]}; full years between. Days up to 29 Jul 2024 were used while building the model; later days were kept back.")
fig.savefig(f"{OUT}/5_model_S1_year_by_year.png", dpi=200)
plt.close(fig)

pd.DataFrame(log).to_csv(f"{OUT}/numbers_behind_the_graphs.csv", index=False)
ahead_years = int((years["Model S1"] > years["without physics"]).sum())
summary = [
    f"Models A and B on their {len(true)} test days: balanced accuracy {fmt(score_a, 2)}% and {fmt(score_b, 2)}% (guessing = 33.3%)",
    f"their 95% ranges: {fmt(range_a[0])}% to {fmt(range_a[1])}% and {fmt(range_b[0])}% to {fmt(range_b[1])}%",
    f"Model A minus Model B: {fmt(gap_ab, 2, sign=True)} points, 95% range {fmt(gap_ab_range[0], sign=True)} to {fmt(gap_ab_range[1], sign=True)}",
    f"physics gaps whose 95% range clears zero: {clear} of {len(gaps)}",
    f"kinds of call with precision above the base rate: {above} of {len(calls)}; the largest margin is {fmt(margin)} points",
    f"random-column copies scoring below the nine-input news version: {below} of {len(random9)}",
    f"years Model S1 was above 50%: {above_years} of {len(years)}; years it was ahead of its baseline: {ahead_years} of {len(years)}",
]
with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as f:       # saved so the docs can quote these lines
    f.write("\n".join(summary) + "\n")
print("\n".join(summary))
print("wrote", sorted(os.listdir(OUT)))
