# Graphs for presenting: are the models better than their baselines, and better than chance?
#
# Two graphs, written for a general audience. Every number drawn is read from step 17's saved results
# (results/step17_same_setup_as_model_A/): every version trained and tested exactly like Model A, on the
# same 751 test days, only the inputs differing. Nothing is retrained here.
#
#   1_accuracy_vs_baseline.png   each model against its baseline: does adding the inputs help?
#   2_precision_vs_chance.png    when a model calls a big move, is it right more often than chance?
#
# Each baseline differs from its model in one thing only (decided 18 Dec, docs/decisions.md):
#   Model A against Model B (no physics); Models A2 and A4 against the same model without physics;
#   Model A3, the AI/news model, against Model A2 (Model A3 = Model A2 + nine AI/news and event inputs).
# Model S1 is left out (asked for on 18 Dec); its numbers stay in docs/results.md, steps 13 to 16.
# Earlier comparisons that are not drawn (Models A and B as single frozen runs, Model A3 against Model A,
# step 12's version with the most physics inputs) are kept in summary.txt as cross-checks.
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
BLUE_TEXT, ORANGE_TEXT = "#1a62b8", "#c2501d"     # darker shades of the dot colours, so the names stay easy to read


def coloured_names(ax, names, gap):
    # Writes each row's two names left of the plot: the model in blue (beside its blue dot or line),
    # its baseline in orange (beside the orange one), so every dot can be matched to its name at a glance.
    ax.set_yticks([])
    for y, (model, baseline) in enumerate(names):
        ax.text(-0.02, y - gap, model, transform=ax.get_yaxis_transform(), color=BLUE_TEXT, fontsize=10.5, ha="right", va="center")
        ax.text(-0.02, y + gap, baseline, transform=ax.get_yaxis_transform(), color=ORANGE_TEXT, fontsize=10.5, ha="right", va="center")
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
    "Model A": "The original model (8 Dec): price-pattern inputs (RSI, MACD) plus 3 physics inputs (velocity, acceleration, spring stretch).",
    "Model B": "Model A with its physics inputs taken out: price-pattern inputs only.",
    "Model A2": "Model A with better physics inputs (without units) plus temperature (how much the price jiggles).",
    "Model A4": "Model A2 plus two trading-volume inputs.",
    "Model A3": "The AI/news model: Model A2 plus market mood, AI-read news tone, world markets and Fed meeting days.",
    "no physics": "The same model with its physics inputs taken out; nothing else changes.",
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

for old in os.listdir(OUT):                              # remove graphs from earlier versions of this script
    if old.endswith(".png"):
        os.remove(f"{OUT}/{old}")


def verdict(low):
    # Plain words for a 95% range of a difference: does it rule out "no difference"?
    return "unlikely to be luck" if low > 0 else "could be luck"


# ---------------------------------------------------------------------------------------------
# Graph 1. Does adding the inputs help? Each model against its baseline
# ---------------------------------------------------------------------------------------------
S17 = "results/step17_same_setup_as_model_A"
s17 = pd.read_csv(f"{S17}/balanced_accuracy.csv", index_col="version")
d17 = pd.read_csv(f"{S17}/differences.csv", index_col="difference")
p17 = pd.read_csv(f"{S17}/precision.csv", index_col=["version", "call"])
A3_17 = "Model A3's inputs (added after)"


def score17(version):
    row = s17.loc[version]
    return float(row["average of 5 seeds %"]), float(row["95% low"]), float(row["95% high"])


def diff17(first, second):
    row = d17.loc[f"{first} minus {second}"]
    return float(row["points (average of 5 seeds)"]), float(row["95% low"]), float(row["95% high"])


rows = [   # label, model (score, low, high), baseline (score, low, high), difference (points, low, high), what was added, source
    ("Model A\nvs Model B", score17("Model A"), score17("Model B"), diff17("Model A", "Model B"), "physics", S17),
    ("Model A2\nvs no physics", score17("Model A2's inputs"), score17("Model B"), diff17("Model A2's inputs", "Model B"), "physics", S17),
    ("Model A4\nvs no physics", score17("Model A4's inputs"), score17("Model A4's inputs, no physics"),
     diff17("Model A4's inputs", "Model A4's inputs, no physics"), "physics", S17),
    ("Model A3 (AI/news)\nvs Model A2", score17(A3_17), score17("Model A2's inputs"), diff17(A3_17, "Model A2's inputs"), "AI/news", S17),
]
guess = 100 / 3
physics_rows = [r for r in rows if r[4] == "physics"]
physics_up = sum(1 for r in physics_rows if r[3][0] > 0)
news_up = sum(1 for r in rows if r[4] == "AI/news" and r[3][0] > 0)
above_guess = sum(1 for r in rows if r[1][1] > guess)                       # models whose whole range is above guessing
title = ("Adding physics raised the score in " + (f"all {physics_up} models" if physics_up == len(physics_rows) else f"{physics_up} of {len(physics_rows)} models") + "; adding AI/news "
         + ("did not" if news_up == 0 else "did too"))

fig, ax = plt.subplots(figsize=(11, 5.4))
fig.subplots_adjust(left=0.19, right=0.66, top=0.74, bottom=0.17)
heading(fig, title, f"Score on the same {len(true)} unseen days, every model trained the same way (balanced accuracy). Guessing scores {fmt(guess)}%. Lines = likely range.")
for y, (label, model, base, diff, added, source) in enumerate(rows):
    for offset, (value, low, high), colour in ((-0.16, model, BLUE), (0.16, base, ORANGE)):
        ax.plot([low, high], [y + offset] * 2, color=colour, linewidth=2, solid_capstyle="round")
        ax.plot(value, y + offset, "o", color=colour, markersize=9, markeredgecolor="white", markeredgewidth=1.5)
    words = f"{fmt(model[0])}% vs {fmt(base[0])}%:  {fmt(diff[0], sign=True)} points,\n{verdict(diff[1])}"
    ax.text(1.04, y, words, transform=ax.get_yaxis_transform(), color=INK, fontsize=10.5, ha="left", va="center", linespacing=1.4)
    note("1 accuracy", f"{label.replace(chr(10), ' ')}: model % (low, high)", tuple(round(float(x), 2) for x in model), source)
    note("1 accuracy", f"{label.replace(chr(10), ' ')}: baseline % (low, high)", tuple(round(float(x), 2) for x in base), source)
    note("1 accuracy", f"{label.replace(chr(10), ' ')}: difference in points (low, high)", tuple(round(float(x), 2) for x in diff), source)
ax.axvline(guess, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(guess + 0.15, -0.62, "random guessing", color=SOFT, fontsize=9.5, ha="left", va="bottom")
coloured_names(ax, [r[0].split("\n") for r in rows], 0.16)
ax.set_ylim(len(rows) - 0.5, -0.75)
ax.set_xlim(min(min(r[1][1], r[2][1]) for r in rows) - 0.8, max(max(r[1][2], r[2][2]) for r in rows) + 0.8)
ax.set_xlabel("score, %", color=SOFT, fontsize=10)
tidy(ax)
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=2, label="with the added inputs"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=2, label="baseline: without them")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.865), ncol=2, labelcolor=INK)
footer(fig, "Average of 5 runs each; differences use unrounded scores. Test days 6 Aug 2024 to 26 Aug 2026 (step 17). Exploratory.")
add_key(fig, ["Model A", "Model B", "Model A2", "Model A4", "Model A3", "no physics"])
fig.savefig(f"{OUT}/1_accuracy_vs_baseline.png", dpi=200)
plt.close(fig)
clear = sum(1 for r in physics_rows if r[3][1] > 0)

# ---------------------------------------------------------------------------------------------
# Graph 2. When a model calls a big move, is it right more often than chance?
# Each dot = how often the call was right (precision) minus how often that move happens anyway (base rate).
# ---------------------------------------------------------------------------------------------
calls = []   # label, model precision, baseline precision, base rate, source
baseline_names = []
for name, version, baseline in (("Model A", "Model A", "Model B"), ("Model A2", "Model A2's inputs", "Model B"),
                                ("Model A4", "Model A4's inputs", "Model A4's inputs, no physics"),
                                ("Model A3 (AI/news)", A3_17, "Model A2's inputs")):
    for call in ("rise", "fall"):
        baseline_names.append({"Model B": "vs Model B", "Model A2's inputs": "vs Model A2"}.get(baseline, "vs no physics"))
        calls.append((f"{name}: {call} calls", float(p17.loc[(version, call), "precision % (median of 5 seeds)"]),
                      float(p17.loc[(baseline, call), "precision % (median of 5 seeds)"]), float(p17.loc[(version, call), "base rate %"]), S17))
edge = [(label, model - rate, base - rate) for label, model, base, rate, _ in calls]
above = sum(1 for _, m, _ in edge if m > 0)
margin = max(m for _, m, _ in edge)
fig, ax = plt.subplots(figsize=(11, 6.8))
fig.subplots_adjust(left=0.25, right=0.86, top=0.78, bottom=0.13)
heading(fig, f"Big-move calls beat chance in {above} of {len(calls)} cases, and by {fmt(margin)} points at most",
        "How often a call was right, minus how often that move happens anyway. Right of the line = better than chance.")
for y, (label, m, b) in enumerate(edge):
    ax.plot([min(m, b), max(m, b)], [y, y], color=GRID, linewidth=2, zorder=1)
    ax.plot(b, y, "o", color=ORANGE, markersize=9, markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    ax.plot(m, y, "o", color=BLUE, markersize=10, markeredgecolor="white", markeredgewidth=1.5, zorder=4)
for (label, model, base, rate, source), (_, m, b) in zip(calls, edge):
    note("2 precision", f"{label}: model, baseline, base rate (%)", (round(float(model), 2), round(float(base), 2), round(float(rate), 2)), source)
ax.axvline(0, color=GREY, linewidth=1.2, linestyle=(0, (4, 3)), zorder=0)
ax.text(0.12, -0.75, "no better than chance", color=SOFT, fontsize=9.5, ha="left", va="bottom")
coloured_names(ax, [(e[0], b) for e, b in zip(edge, baseline_names)], 0.2)
ax.set_ylim(len(edge) - 0.5, -0.85)
reach = max(abs(v) for _, m, b in edge for v in (m, b)) + 0.6
ax.set_xlim(-reach, reach)
ax.set_xlabel("points better (+) or worse (−) than chance", color=SOFT, fontsize=10)
tidy(ax)
for y, (_, m, _) in enumerate(edge):
    ax.text(1.03, y, f"{fmt(m, sign=True)} points", transform=ax.get_yaxis_transform(), color=INK, fontsize=10.5, ha="left", va="center")
handles = [plt.Line2D([], [], marker="o", color=BLUE, markersize=8, linewidth=0, label="the model"),
           plt.Line2D([], [], marker="o", color=ORANGE, markersize=8, linewidth=0, label="its baseline (as in graph 1)")]
fig.legend(handles=handles, frameon=False, fontsize=10, loc="upper left", bbox_to_anchor=(0.035, 0.865), ncol=2, labelcolor=INK)
footer(fig, f"A \"rise call\" means the model said a big rise is coming. Middle of 5 runs; the same {len(true)} days as graph 1 (step 17). Exploratory.")
add_key(fig, ["Model A", "Model B", "Model A2", "Model A4", "Model A3", "no physics"])
fig.savefig(f"{OUT}/2_precision_vs_chance.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------------------------------------
# Numbers not drawn, kept as cross-checks: step 12's version with the most physics inputs
# ---------------------------------------------------------------------------------------------
start12, heat12 = search12.loc["0 start: Model A2's inputs, learning from 2015"], search12.loc["1 heat and squeeze"]
more_physics = int(heat12["inputs"]) - int(start12["inputs"])                      # the four "heat and squeeze" inputs
most_physics = len(PHYSICS_A2) + more_physics
start_runs, heat_runs = [start12[f"seed {seed}"] for seed in SEEDS], [heat12[f"seed {seed}"] for seed in SEEDS]
heat_ahead = int((np.array(heat_runs) > np.array(start_runs)).sum())

pd.DataFrame(log).to_csv(f"{OUT}/numbers_behind_the_graphs.csv", index=False)
summary = [
    f"not drawn (single frozen runs): Models A and B on their {len(true)} test days: balanced accuracy {fmt(score_a, 2)}% and {fmt(score_b, 2)}% (guessing = 33.3%)",
    f"their 95% ranges: {fmt(range_a[0])}% to {fmt(range_a[1])}% and {fmt(range_b[0])}% to {fmt(range_b[1])}%",
    f"Model A minus Model B: {fmt(gap_ab, 2, sign=True)} points, 95% range {fmt(gap_ab_range[0], sign=True)} to {fmt(gap_ab_range[1], sign=True)}",
    f"graph 1: physics raised the score in {physics_up} of {len(physics_rows)} models; its 95% range clears zero in {clear} of {len(physics_rows)}",
    f"graph 1: models whose 95% range is wholly above guessing: {above_guess} of {len(rows)}",
    f"graph 2: kinds of call with precision above the base rate: {above} of {len(calls)}; the largest margin is {fmt(margin)} points",
    f"not drawn (news diagnosis, A2's own method): Model A3 against Model A2 on the 861 newest days: {fmt(float(a3_new['point (mean of seeds)']), 2)}% and {fmt(float(a2_new['point (mean of seeds)']), 2)}% (averages of 5 runs); "
    f"medians {fmt(np.median(a3_runs_new))}% and {fmt(np.median(a2_runs_new))}%; difference {fmt(float(a3_minus_a2['point (mean of seeds)']), 2, sign=True)} points "
    f"({fmt(float(a3_minus_a2['95% low']), sign=True)} to {fmt(float(a3_minus_a2['95% high']), sign=True)}); Model A3 ahead on {a3_ahead_a2} of {len(SEEDS)} runs",
    f"cross-check, Model A3 on Model A's 751 test days: balanced accuracy {fmt(a3_score, 2)}% (average of 5 runs; {fmt(a3_range[0])}% to {fmt(a3_range[1])}%) against Model A's {fmt(score_a, 2)}%; "
    f"difference {fmt(a3_gap, 2, sign=True)} points ({fmt(a3_gap_range[0], sign=True)} to {fmt(a3_gap_range[1], sign=True)}); Model A3 ahead on {a3_ahead} of {len(SEEDS)} runs",
    "cross-check, both models on the same question (Model A, then Model A3 average of 5 runs): "
    + "; ".join(f"{q}: {fmt(a, 2)}% and {fmt(b, 2)}%" for q, (a, b) in same_question.items()),
    f"not drawn: most physics inputs in one version: {most_physics} (step 12); medians of 5 runs: {fmt(np.median(heat_runs))}% against {fmt(np.median(start_runs))}% with {len(PHYSICS_A2)}; ahead on {heat_ahead} of {len(SEEDS)} runs",
]
with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as f:       # saved so the docs can quote these lines
    f.write("\n".join(summary) + "\n")
print("\n".join(summary))
print("wrote", sorted(os.listdir(OUT)))
