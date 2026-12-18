# Graphs for presenting: how good is each model compared with its baseline?
#
# Every graph answers one question about quality, and every number in it is read from a saved
# result file (or, for Models A and B, worked out here from their frozen prediction files).
#
#   1. accuracy_vs_baseline.png     each model and its baseline, against guessing
#   2. what_physics_adds.png        model minus baseline, with the range luck allows
#   3. precision_vs_base_rate.png   when a model calls a big move, how often is it right?
#   4. news_model_vs_model_A2.png   Model A3 (Model A2 + the AI/news and event inputs) against Model A2
#   5. most_physics_inputs_vs_model_A2.png   the version with the most physics inputs (8) against the one with 4
#
# "Baseline" means: for Models A, A2 and A4, the same model with the physics inputs removed (Model B for
# Model A, and the "control" for Models A2 and A4). For Model A3, the AI/news model, the baseline is
# Model A2: Model A3 is Model A2 plus the nine AI/news and event inputs, so only one thing changes
# (decided 18 Dec). Graph 2 is about physics only, so Model A3 is not in it. In graph 5 the baseline
# is Model A2's inputs. A comparison of Model A3 with Model A is kept in summary.txt as a cross-check.
# Model S1 is left out of these graphs (asked for on 18 Dec); its numbers stay in docs/results.md, steps 13 to 16.
#
# Run from the repo's top folder:   python scripts/make_presentation_graphs.py
# It writes results/presentation_graphs/*.png, numbers_behind_the_graphs.csv and summary.txt.

import os
import re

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


# Plain-language description of every model named in the graphs, shown under each graph
WHO = {
    "Model A": "Dr. Raif's original model, presented on 8 Dec: RSI and MACD, plus 3 physics inputs (velocity, acceleration, spring stretch) in dollars. Trained once.",
    "Model B": "Model A without its 3 physics inputs (RSI and MACD only). The project's original baseline.",
    "Model A2": "The improved Model A: physics inputs without units, plus temperature (how much the price jiggles). Relearns every 91 days.",
    "Model A3": "The AI/news model: Model A2 plus 9 inputs on market mood, AI-scored news tone, world markets and Fed meeting days.",
    "Model A4": "Model A2 plus 2 trading-volume inputs, learning from 2015 instead of 2019.",
    "no physics": "The same model with its physics inputs removed; everything else is identical. Used as the baseline.",
    "+ 4 physics": "Two heat ratios (short- against longer-term temperature), squeeze (20-day range against ATR) and shock (biggest move in 5 days).",
}
KEY_LINE, KEY_GAP = 0.27, 0.42          # inches per key line, and the space kept for the footer below the key


def add_key(fig, names):
    # Makes the figure taller and writes one line per model under the plot ("who's who").
    # Everything already drawn keeps its distance from the top, and the footer keeps its place at the bottom.
    old_h = fig.get_size_inches()[1]
    extra = KEY_GAP + KEY_LINE * (len(names) + 1)
    new_h = old_h + extra
    for ax in fig.axes:
        box = ax.get_position()
        ax.set_position([box.x0, (box.y0 * old_h + extra) / new_h, box.width, box.height * old_h / new_h])
    for text in fig.texts:
        x, y = text.get_position()
        y_in = y * old_h
        text.set_y(y_in / new_h if y_in < 0.3 else (y_in + extra) / new_h)          # the footer stays at the bottom
    for legend in fig.legends:
        anchor = legend.get_bbox_to_anchor()
        x = anchor.x0 / (fig.dpi * fig.get_size_inches()[0])
        y_in = anchor.y0 / fig.dpi
        legend.set_bbox_to_anchor((x, (y_in + extra) / new_h), transform=fig.transFigure)
    fig.set_size_inches(fig.get_size_inches()[0], new_h)
    top = KEY_GAP + KEY_LINE * len(names)
    fig.text(0.04, top / new_h, "Who's who", fontsize=10, fontweight="bold", color=INK, ha="left", va="bottom")
    for i, name in enumerate(names):
        y = (top - KEY_LINE * (i + 1)) / new_h
        fig.text(0.04, y, name, fontsize=9.5, fontweight="bold", color=INK, ha="left", va="bottom")
        fig.text(0.135, y, WHO[name], fontsize=9.5, color=SOFT, ha="left", va="bottom")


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


def precision(pred, value, outcome=None):
    outcome = true if outcome is None else outcome
    said = pred == value
    return 100 * (said & (outcome == value)).sum() / said.sum()


s11 = pd.read_csv(f"{R}/step11_prediction_quality/against_guessing.csv", index_col=[0, 1]).loc["fair days"]
v11 = pd.read_csv(f"{R}/step11_prediction_quality/verdict.csv", index_col=0)["fair days"]
m11 = pd.read_csv(f"{R}/step11_prediction_quality/scores_median.csv").set_index(["block", "model"]).loc["fair days"]
b11 = pd.read_csv(f"{R}/step11_prediction_quality/base_rates.csv", index_col=0).loc["fair days"]
s12 = pd.read_csv(f"{R}/step12_better_model/kept_back_against_guessing.csv", index_col=0)
d12 = pd.read_csv(f"{R}/step12_better_model/kept_back_differences.csv", index_col=0).loc["Model A4 - its control (the physics inputs)"]
m12 = pd.read_csv(f"{R}/step12_better_model/scores_median.csv", header=[0, 1], index_col=0)["kept-back days"]
# Model A3 (Model A2 + nine AI/news and event inputs), against Model A on Model A's 751 test days.
# Model A3's daily predictions were saved by step 9 (5 runs). Each model is scored on its own question:
# Model A on "where is the close in 5 days?" (the "actual" column), Model A3 on step 3's "which level is
# touched first?". Both have three outcomes, so guessing scores 33.3% for both.
exec(open("scripts/news_diagnosis/trading_tools.py").read())     # load_prices (and its data fingerprint check)
exec(open("scripts/news_diagnosis/model_tools.py").read())       # build_features, first_touch_label, as in step 9
SEEDS = [42, 1, 2, 3, 4]
signals9 = pd.read_csv(f"{R}/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
days_a = pd.to_datetime(pred_a["date"])
assert days_a.isin(signals9.index).all()                                           # Model A3 has a prediction on every one of Model A's days
touch = first_touch_label(build_features(load_prices("data/btc_daily_2014_to_dec2026.csv"))).loc[days_a].values
assert not np.isnan(touch).any()
a3_pred = {seed: signals9.loc[days_a, f"A3 seed {seed}"].values for seed in SEEDS}
a3_runs = [balanced_accuracy(a3_pred[seed], touch) for seed in SEEDS]
a3_score = float(np.mean(a3_runs))                                                  # average of the 5 runs, as in the news diagnosis
a3_boot = np.mean([[balanced_accuracy(a3_pred[seed][i], touch[i]) for i in idx] for seed in SEEDS], axis=0)   # same resampled days as Model A
a3_range = np.percentile(a3_boot, [2.5, 97.5])
a3_gap, a3_gap_range = a3_score - score_a, np.percentile(a3_boot - boot["A"], [2.5, 97.5])
a3_ahead = int(sum(run > score_a for run in a3_runs))
# Model A3 and Model A2 on the 861 newest days (30 Jul 2024 to 12 Dec 2026): scored by the news diagnosis
q1 = pd.read_csv(f"{R}/news_diagnosis/q1_per_seed.csv")
q1 = q1[q1["block"] == "fair days"].set_index(["model", "seed"])
q1_ranges = pd.read_csv(f"{R}/news_diagnosis/q1_bootstrap.csv")
q1_ranges.columns = ["block", "model", "what"] + list(q1_ranges.columns[3:])
q1_ranges = q1_ranges[q1_ranges["block"] == "fair days"].set_index(["model", "what"])
a3_new, a2_new, a3_minus_a2 = q1_ranges.loc[("A3", "vs guessing 33.3%")], q1_ranges.loc[("A2", "vs guessing 33.3%")], q1_ranges.loc[("A3", "minus A2")]
a3_runs_new = [q1.loc[("A3", seed), "balanced accuracy %"] for seed in SEEDS]
a2_runs_new = [q1.loc[("A2", seed), "balanced accuracy %"] for seed in SEEDS]
a3_ahead_a2 = int((np.array(a3_runs_new) > np.array(a2_runs_new)).sum())
# Cross-check: Model A3 and Model A scored against the same question (each label in turn)
same_question = {"which level is touched first": (balanced_accuracy(pred_a["predicted"].values, touch), float(np.mean([balanced_accuracy(a3_pred[s], touch) for s in SEEDS]))),
                 "where is the close in 5 days": (score_a, float(np.mean([balanced_accuracy(a3_pred[s], true) for s in SEEDS])))}
# The search of step 12: Model A2's inputs, and the same with four more physics inputs ("heat and squeeze")
search12 = pd.read_csv(f"{R}/step12_better_model/search_on_development_days.csv").set_index("step")
notes12 = open(f"{R}/step12_better_model/run_notes.txt", encoding="utf-8").read()
PHYSICS_A2 = ["Velocity_log", "Acceleration_log", "Spring_Stretch", "Temperature"]

pairs = [   # name, days, guessing, model (score, low, high), baseline (score, low, high), source
    ("Model A  vs  Model B (no physics)", "751 test days", 100 / 3, (score_a, *range_a), (score_b, *range_b), "worked out here from results/predictions_A.csv and predictions_B.csv"),
    ("Model A2  vs  no physics", "861 newest days", 100 / 3, (float(s11.iloc[0, 0]), *low_high(s11.iloc[0, 1])), (float(s11.iloc[1, 0]), *low_high(s11.iloc[1, 1])), "results/step11_prediction_quality/against_guessing.csv"),
    ("Model A3  vs  Model A2", "861 newest days", 100 / 3, (float(a3_new["point (mean of seeds)"]), float(a3_new["95% low"]), float(a3_new["95% high"])),
     (float(a2_new["point (mean of seeds)"]), float(a2_new["95% low"]), float(a2_new["95% high"])), "results/news_diagnosis/q1_bootstrap.csv"),
    ("Model A4  vs  no physics", "861 newest days", 100 / 3, (float(s12.iloc[0, 0]), *low_high(s12.iloc[0, 1])), (float(s12.iloc[1, 0]), *low_high(s12.iloc[1, 1])), "results/step12_better_model/kept_back_against_guessing.csv"),
]
for name, days, guess, model, base, source in pairs:
    note("1 accuracy", f"{name}: with physics, balanced accuracy % (low, high)", tuple(round(float(x), 2) for x in model), source)
    note("1 accuracy", f"{name}: baseline (low, high)", tuple(round(float(x), 2) for x in base), source)

# ---------------------------------------------------------------------------------------------
# Graph 1. Accuracy: each model and its baseline, against guessing
# ---------------------------------------------------------------------------------------------
guess = 100 / 3
higher = sum(1 for _, _, _, model, base, _ in pairs if model[0] > base[0])         # models scoring above their baseline
above_guess = sum(1 for _, _, _, model, _, _ in pairs if model[1] > guess)          # models whose whole range is above guessing
fig, ax = plt.subplots(figsize=(11, 6.3))
fig.subplots_adjust(left=0.27, right=0.955, top=0.73, bottom=0.15)
heading(fig, f"{higher} of {len(pairs)} models score above their baseline",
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
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=2, label="the model"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=2, label="its baseline (named on the left)")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.875), ncol=2, labelcolor=INK)
footer(fig, "Model A asks a slightly different question from the others (where the price closes in 5 days, not which level is touched first). Exploratory, not official results.")
add_key(fig, ["Model A", "Model B", "Model A2", "Model A3", "Model A4", "no physics"])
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
add_key(fig, ["Model A", "Model B", "Model A2", "Model A4", "no physics"])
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
    ("Model A3 says “big rise”", q1.loc["A3", "big rise: precision %"].median(), q1.loc["A2", "big rise: precision %"].median(), b11["big rise %"], "results/news_diagnosis/q1_per_seed.csv"),
    ("Model A3 says “big fall”", q1.loc["A3", "big fall: precision %"].median(), q1.loc["A2", "big fall: precision %"].median(), b11["big fall %"], "results/news_diagnosis/q1_per_seed.csv"),
    ("Model A4 says “big rise”", m12.loc["big rise: precision %", "Model A4"], m12.loc["big rise: precision %", "Control (no physics)"], b11["big rise %"], "results/step12_better_model/scores_median.csv"),
    ("Model A4 says “big fall”", m12.loc["big fall: precision %", "Model A4"], m12.loc["big fall: precision %", "Control (no physics)"], b11["big fall %"], "results/step12_better_model/scores_median.csv"),
]
fig, ax = plt.subplots(figsize=(11, 6.8))
fig.subplots_adjust(left=0.245, right=0.955, top=0.79, bottom=0.15)
above = sum(1 for _, model, _, base_rate, _ in calls if model > base_rate)
margin = max(model - base_rate for _, model, _, base_rate, _ in calls)
heading(fig, f"Precision: {above} of {len(calls)} kinds of call beat the base rate, by {fmt(margin)} points at most",
        "When the model says a big move is coming, how often is it right? The base rate is how often that move happens anyway.")
for y, (label, model, base, base_rate, source) in enumerate(calls):
    ax.plot([base_rate] * 2, [y - 0.3, y + 0.3], color=GREY, linewidth=3, solid_capstyle="round")
    if base is not None:
        ax.plot([min(model, base), max(model, base)], [y, y], color=GRID, linewidth=2, zorder=1)
        ax.plot(base, y, "o", color=ORANGE, markersize=9, markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    ax.plot(model, y, "o", color=BLUE, markersize=10, markeredgecolor="white", markeredgewidth=1.5, zorder=4)
    right = max(v for v in (model, base, base_rate) if v is not None)
    ax.text(right + 0.7, y, f"{fmt(model)}%   (base rate {fmt(base_rate)}%)", color=INK, fontsize=10, va="center", ha="left")
    note("3 precision", f"{label}: model, baseline, base rate (%)", (round(float(model), 2), None if base is None else round(float(base), 2), round(float(base_rate), 2)), source)
ax.set_yticks(range(len(calls)))
ax.set_yticklabels([c[0] for c in calls], color=INK, fontsize=10.5)
ax.set_ylim(len(calls) - 0.5, -0.6)
shown = [v for c in calls for v in c[1:4] if v is not None]
ax.set_xlim(min(shown) - 2, max(shown) + 9)
ax.set_xlabel("how often the call was right, %", color=SOFT, fontsize=10)
tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=0, label="the model"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=0, label="its baseline (as in graph 1)"),
           plt.Line2D([], [], color=GREY, linewidth=3, label="base rate: how often it happens anyway")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.875), ncol=3, labelcolor=INK)
footer(fig, "Models A2, A3 and A4: median of 5 runs on the 861 newest days; Model A3's baseline is Model A2. Models A and B: single runs on their 751 test days.")
add_key(fig, ["Model A", "Model B", "Model A2", "Model A3", "Model A4", "no physics"])
fig.savefig(f"{OUT}/3_precision_vs_base_rate.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Graphs 4 and 5. What extra inputs add to Model A2: the AI/news inputs, and more physics inputs
# ---------------------------------------------------------------------------------------------
SEEDS = [42, 1, 2, 3, 4]


def extra_inputs_graph(file, title, subtitle, foot, rows, graph, source, key):
    # rows: (label, the five runs' scores in the order of SEEDS, colour). The first row is the baseline.
    fig, ax = plt.subplots(figsize=(11, 4.3))
    fig.subplots_adjust(left=0.285, right=0.955, top=0.74, bottom=0.21)
    heading(fig, title, subtitle)
    base_runs = np.array(rows[0][1], dtype=float)
    everything = np.concatenate([np.array(r[1], dtype=float) for r in rows])
    text_x = everything.max() + 0.1 * (everything.max() - everything.min())       # one column of labels, right of every dot
    for y, (label, runs, colour) in enumerate(rows):
        runs = np.array(runs, dtype=float)
        ax.plot(runs, [y] * len(runs), "o", color=colour, alpha=0.45, markersize=7)
        ax.plot([np.median(runs)] * 2, [y - 0.26, y + 0.26], color=colour, linewidth=4, solid_capstyle="round")
        ahead = int((runs > base_runs[0]).sum() if len(base_runs) == 1 else (runs > base_runs).sum())
        extra = "" if y == 0 else f"\nahead of the baseline on {ahead} of {len(runs)} runs"
        what = "one run" if len(runs) == 1 else "middle run"
        ax.text(text_x, y, f"{what}: {fmt(np.median(runs))}%{extra}", color=INK, fontsize=10.5, va="center", ha="left")
        note(graph, f"{label.replace(chr(10), ' ')}: median of 5 runs %", round(float(np.median(runs)), 2), source)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=INK, fontsize=10.5)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(everything.min() - 0.1 * (everything.max() - everything.min()), everything.max() + 0.75 * (everything.max() - everything.min()))
    ax.set_xlabel("balanced accuracy, % (guessing scores 33.3%)", color=SOFT, fontsize=10)
    tidy(ax)
    footer(fig, foot)
    add_key(fig, key)
    fig.savefig(f"{OUT}/{file}", dpi=200)
    plt.close(fig)


# Graph 4: the AI/news model against Model A2
news_verdict = "did not beat" if np.median(a3_runs_new) <= np.median(a2_runs_new) or a3_ahead_a2 < 4 else "beat"
extra_inputs_graph(
    "4_news_model_vs_model_A2.png",
    f"The AI/news model {news_verdict} Model A2",
    f"Balanced accuracy on the 861 newest days. Dots = runs; bar = the middle run. Difference of the averages: "
    f"{fmt(float(a3_minus_a2['point (mean of seeds)']), sign=True)} points ({fmt(float(a3_minus_a2['95% low']), sign=True)} to {fmt(float(a3_minus_a2['95% high']), sign=True)}).",
    "Nothing else changes between the two models. Source: results/news_diagnosis/. Exploratory.",
    [("Model A2\n(the baseline here)", a2_runs_new, BLUE),
     ("Model A3 = Model A2 + nine\nAI/news and event inputs", a3_runs_new, AQUA)],
    "4 news model", "results/news_diagnosis/q1_per_seed.csv", ["Model A2", "Model A3"])

# Graph 5: the version with the most physics inputs
start12, heat12 = search12.loc["0 start: Model A2's inputs, learning from 2015"], search12.loc["1 heat and squeeze"]
more_physics = int(heat12["inputs"]) - int(start12["inputs"])                      # the four "heat and squeeze" inputs
most_physics = len(PHYSICS_A2) + more_physics
start_runs, heat_runs = [start12[f"seed {seed}"] for seed in SEEDS], [heat12[f"seed {seed}"] for seed in SEEDS]
heat_ahead = int((np.array(heat_runs) > np.array(start_runs)).sum())
heat_verdict = "did not beat" if np.median(heat_runs) <= np.median(start_runs) or heat_ahead < 4 else "beat"
dev_days = re.search(r"Development:\s+test days \('([\d-]+)', '([\d-]+)'\)", notes12)
extra_inputs_graph(
    "5_most_physics_inputs_vs_model_A2.png",
    f"The version with the most physics inputs ({most_physics}) {heat_verdict} the one with {len(PHYSICS_A2)}",
    "Balanced accuracy on the days used for choosing the model (step 12). Small dots = each of 5 runs; bar = the middle run.",
    f"Test days {dev_days.group(1)} to {dev_days.group(2)}. They were looked at while building, so scores run higher than on new days. Source: results/ of step 12. Exploratory.",
    [(f"Model A2's inputs: {len(PHYSICS_A2)} physics inputs\n(the baseline here)", start_runs, BLUE),
     (f"+ {more_physics} more physics inputs: {most_physics} in all\n(heat ratios, squeeze and shock)", heat_runs, AQUA)],
    "5 most physics", "results/step12_better_model/search_on_development_days.csv", ["Model A2", "+ 4 physics"])

pd.DataFrame(log).to_csv(f"{OUT}/numbers_behind_the_graphs.csv", index=False)
summary = [
    f"Models A and B on their {len(true)} test days: balanced accuracy {fmt(score_a, 2)}% and {fmt(score_b, 2)}% (guessing = 33.3%)",
    f"their 95% ranges: {fmt(range_a[0])}% to {fmt(range_a[1])}% and {fmt(range_b[0])}% to {fmt(range_b[1])}%",
    f"Model A minus Model B: {fmt(gap_ab, 2, sign=True)} points, 95% range {fmt(gap_ab_range[0], sign=True)} to {fmt(gap_ab_range[1], sign=True)}",
    f"physics gaps whose 95% range clears zero: {clear} of {len(gaps)}",
    f"kinds of call with precision above the base rate: {above} of {len(calls)}; the largest margin is {fmt(margin)} points",
    f"models whose 95% range is wholly above guessing: {above_guess} of {len(pairs)}",
    f"Model A3 against its baseline, Model A2, on the 861 newest days: {fmt(float(a3_new['point (mean of seeds)']), 2)}% and {fmt(float(a2_new['point (mean of seeds)']), 2)}% (averages of 5 runs); "
    f"medians {fmt(np.median(a3_runs_new))}% and {fmt(np.median(a2_runs_new))}%; difference {fmt(float(a3_minus_a2['point (mean of seeds)']), 2, sign=True)} points "
    f"({fmt(float(a3_minus_a2['95% low']), sign=True)} to {fmt(float(a3_minus_a2['95% high']), sign=True)}); Model A3 ahead on {a3_ahead_a2} of {len(SEEDS)} runs",
    f"cross-check, Model A3 on Model A's 751 test days: balanced accuracy {fmt(a3_score, 2)}% (average of 5 runs; {fmt(a3_range[0])}% to {fmt(a3_range[1])}%) against Model A's {fmt(score_a, 2)}%; "
    f"difference {fmt(a3_gap, 2, sign=True)} points ({fmt(a3_gap_range[0], sign=True)} to {fmt(a3_gap_range[1], sign=True)}); Model A3 ahead on {a3_ahead} of {len(SEEDS)} runs",
    "cross-check, both models on the same question (Model A, then Model A3 average of 5 runs): "
    + "; ".join(f"{q}: {fmt(a, 2)}% and {fmt(b, 2)}%" for q, (a, b) in same_question.items()),
    f"most physics inputs in one version: {most_physics} (step 12); medians of 5 runs: {fmt(np.median(heat_runs))}% against {fmt(np.median(start_runs))}% with {len(PHYSICS_A2)}; ahead on {heat_ahead} of {len(SEEDS)} runs",
]
with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as f:       # saved so the docs can quote these lines
    f.write("\n".join(summary) + "\n")
print("\n".join(summary))
print("wrote", sorted(os.listdir(OUT)))
