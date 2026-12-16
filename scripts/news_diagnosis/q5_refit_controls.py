# Q5 (exploratory): is it plain overfitting from more inputs?  Refits of the step 9 walk-forward with controls.
# Usage: python q5_refit_controls.py <seed> [<seed> ...]      (results are appended to q5_runs.csv / q5_quarters.csv)
import sys
import time
exec(open("scripts/news_diagnosis/common.py").read())

RUN_SEEDS = [int(s) for s in sys.argv[1:]] or [42]
N_JOBS = 3
saved = pd.read_csv("results/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
P = period.copy()
n = len(P)

# ---- control columns (all made without looking at the label) ----------------------------------------
REAL = EVENT_INPUTS
ctrl_rng = np.random.default_rng(2026)
CONTROL_SETS = {}
for rep in range(3):
    # (a) nine columns of white noise
    cols = [f"noise{rep}_{i}" for i in range(9)]
    P[cols] = ctrl_rng.normal(size=(n, 9))
    CONTROL_SETS[f"A2 + 9 white-noise columns (draw {rep + 1})"] = INPUTS_A2 + cols
    # (b) nine shuffled copies of the real inputs: same values, order destroyed
    cols = [f"shuf{rep}_{c}" for c in REAL]
    for c, new in zip(REAL, cols):
        P[new] = ctrl_rng.permutation(P[c].values)
    CONTROL_SETS[f"A2 + 9 shuffled real inputs (draw {rep + 1})"] = INPUTS_A2 + cols
    # (c) nine real inputs slid in time by a random 1 to 6 years (wrapping round): they keep their slowness and their
    #     links to each other, but no longer line up with Bitcoin's price.  "Slow noise".
    shift = int(ctrl_rng.integers(365, n - 365))
    cols = [f"slid{rep}_{c}" for c in REAL]
    for c, new in zip(REAL, cols):
        P[new] = np.roll(P[c].values, shift)
    CONTROL_SETS[f"A2 + 9 real inputs slid by {shift} days (draw {rep + 1})"] = INPUTS_A2 + cols
# (d) nine independent random walks made slow like the market inputs: AR(1) with lag-1 autocorrelation 0.96
for rep in range(3):
    cols = [f"ar{rep}_{i}" for i in range(9)]
    e = ctrl_rng.normal(size=(n + 500, 9))
    x = np.zeros_like(e)
    for t in range(1, len(e)):
        x[t] = 0.96 * x[t - 1] + e[t]
    P[cols] = x[500:]
    CONTROL_SETS[f"A2 + 9 slow-noise columns, autocorr 0.96 (draw {rep + 1})"] = INPUTS_A2 + cols

MODELS = {"A2": INPUTS_A2, "A3": INPUTS_A2 + EVENT_INPUTS, "A2 + sentiment": INPUTS_A2 + SENTIMENT_INPUTS,
          "A2 + market mood": INPUTS_A2 + MACRO_INPUTS, "event inputs only (9)": EVENT_INPUTS} | CONTROL_SETS

lab = LABEL.loc[P.index]


def run(features, seed, permute_cols=None):
    pred = pd.Series(0, index=test_days)
    quarters, importances, permuted = [], [], []
    rng = np.random.default_rng(seed + 1000)
    for start in quarter_starts:
        end = min(start + RETRAIN_EVERY, n)
        train, test = P.iloc[:start - GAP], P.iloc[start:end]
        forest = RandomForestClassifier(**FOREST, random_state=seed, class_weight="balanced", n_jobs=N_JOBS)
        forest.fit(train[features], lab.loc[train.index])
        p_test = forest.predict(test[features])
        pred.loc[test.index] = p_test
        p_train = forest.predict(train[features])
        known = lab.loc[test.index].notna().values
        quarters.append({"quarter start": test.index[0].date(), "train days": len(train),
                         "train balanced accuracy %": balanced_accuracy(p_train, lab.loc[train.index].values),
                         "train plain accuracy %": 100 * (p_train == lab.loc[train.index].values).mean(),
                         "test plain accuracy %": 100 * (p_test[known] == lab.loc[test.index].values[known]).mean()})
        importances.append(forest.feature_importances_)
        if permute_cols:                      # shuffle the event columns inside the test quarter: does the forest's use of them help out of sample?
            reps = []
            for _ in range(5):
                shuffled = test[features].copy()
                order = rng.permutation(len(test))
                shuffled[permute_cols] = test[permute_cols].values[order]
                reps.append(forest.predict(shuffled))
            permuted.append(np.array(reps))
    imp = pd.Series(np.mean(importances, axis=0), index=features)
    return pred, pd.DataFrame(quarters), imp, (np.concatenate(permuted, axis=1) if permute_cols else None)


runs, quarter_rows = [], []
for seed in RUN_SEEDS:
    for name, features in MODELS.items():
        t0 = time.time()
        extra = [c for c in features if c not in INPUTS_A2]
        pred, quarters, imp, perm = run(features, seed, permute_cols=extra if name == "A3" else None)
        row = {"model": name, "seed": seed, "inputs": len(features)}
        if f"{name} seed {seed}" in saved.columns:
            row["same as saved step 9 signals"] = bool((pred.values == saved[f"{name} seed {seed}"].values).all())
        for block, (a, b) in BLOCKS.items():
            t = truth.loc[a:b]
            s = scores(pred.loc[t.index], t)
            row[f"{block}: balanced accuracy %"] = s["balanced accuracy %"]
            row[f"{block}: big rise precision %"] = s["big rise: precision %"]
            row[f"{block}: big rise recall %"] = s["big rise: recall %"]
            row[f"{block}: big fall precision %"] = s["big fall: precision %"]
            row[f"{block}: big fall recall %"] = s["big fall: recall %"]
            row[f"{block}: big rise said % of days"] = 100 * s["big rise: times said"] / len(t)
            if perm is not None:
                loc = test_days.get_indexer(t.index)
                row[f"{block}: balanced accuracy %, event columns shuffled in test"] = np.mean([balanced_accuracy(p[loc], t.values) for p in perm])
        row["train balanced accuracy % (avg of quarters)"] = quarters["train balanced accuracy %"].mean()
        row["importance on the extra columns %"] = 100 * imp[extra].sum() if extra and name != "event inputs only (9)" else np.nan
        row["seconds"] = round(time.time() - t0, 1)
        runs.append(row)
        quarters.insert(0, "seed", seed)
        quarters.insert(0, "model", name)
        quarter_rows.append(quarters)
        pred.rename(f"{name} seed {seed}").to_frame().to_csv(OUT + f"/q5_pred_{name.replace(' ', '_').replace('+', 'plus').replace(',', '').replace('(', '').replace(')', '')}_seed{seed}.csv")
        print(f"seed {seed} | {name}: whole BA {row['whole: balanced accuracy %']:.2f}, design {row['design years: balanced accuracy %']:.2f}, "
              f"fair {row['fair days: balanced accuracy %']:.2f}, train {row['train balanced accuracy % (avg of quarters)']:.1f} "
              f"| saved match: {row.get('same as saved step 9 signals', '-')} | {row['seconds']} s", flush=True)

import os
runs = pd.DataFrame(runs)
runs.to_csv(OUT + "/q5_runs.csv", mode="a", header=not os.path.exists(OUT + "/q5_runs.csv"), index=False)
q = pd.concat(quarter_rows)
q.to_csv(OUT + "/q5_quarters.csv", mode="a", header=not os.path.exists(OUT + "/q5_quarters.csv"), index=False)
