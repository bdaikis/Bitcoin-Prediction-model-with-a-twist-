# Q5c (exploratory): does A3's forest get anything real out of its event columns on NEW days?
# Train as usual, then shuffle the nine extra columns inside each test quarter (10 shuffles) and score again.
# If the columns carry no information the score should not change. The same test on the noise controls shows how
# big a change appears by luck alone.
import sys
import time
src = open("scripts/news_diagnosis/q5_refit_controls.py").read()
sys.argv = [sys.argv[0]]
exec(src.split("lab = LABEL.loc[P.index]")[0])          # common setup + the same control columns as q5 (same random seed)
lab = LABEL.loc[P.index]
N_SHUFFLES = 10


def run(features, extra, seed):
    pred = pd.Series(0, index=test_days)
    shuffled_pred = np.zeros((N_SHUFFLES, len(test_days)), dtype=int)
    rng = np.random.default_rng(seed + 1000)
    pos = 0
    for start in quarter_starts:
        end = min(start + RETRAIN_EVERY, n)
        train, test = P.iloc[:start - GAP], P.iloc[start:end]
        forest = RandomForestClassifier(**FOREST, random_state=seed, class_weight="balanced", n_jobs=N_JOBS)
        forest.fit(train[features], lab.loc[train.index])
        pred.loc[test.index] = forest.predict(test[features])
        for r in range(N_SHUFFLES):
            x = test[features].copy()
            x[extra] = test[extra].values[rng.permutation(len(test))]
            shuffled_pred[r, pos:pos + len(test)] = forest.predict(x)
        pos += len(test)
    return pred, shuffled_pred


JOBS = [("A3", 42), ("A3", 1)] + [(name, 42) for name in CONTROL_SETS]
rows = []
for name, seed in JOBS:
    t0 = time.time()
    features = MODELS[name]
    extra = [c for c in features if c not in INPUTS_A2]
    pred, sh = run(features, extra, seed)
    row = {"model": name, "seed": seed}
    for block, (a, b) in BLOCKS.items():
        t = truth.loc[a:b]
        loc = test_days.get_indexer(t.index)
        trained = balanced_accuracy(pred.values[loc], t.values)
        shuffled = np.mean([balanced_accuracy(s[loc], t.values) for s in sh])
        row[f"{block}: as trained"] = trained
        row[f"{block}: extra columns shuffled"] = shuffled
        row[f"{block}: change"] = shuffled - trained
        if name == "A3":
            # paired block bootstrap of (shuffled - trained), averaging the 10 shuffles inside each resample
            idx = bootstrap_indices(len(t), np.random.default_rng(BOOT_SEED))
            was = {v: (t.values == v) for v in CLASSES.values()}

            def ba(p):
                return 100 * np.mean([((p == v) & was[v])[idx].sum(axis=1) / np.maximum(was[v][idx].sum(axis=1), 1) for v in CLASSES.values()], axis=0)
            d = np.mean([ba(s[loc]) for s in sh], axis=0) - ba(pred.values[loc])
            row[f"{block}: change 95% range"] = "%+.1f to %+.1f" % tuple(np.percentile(d, [2.5, 97.5]))
    rows.append(row)
    print(f"{name} seed {seed}: whole {row['whole: as trained']:.2f} -> {row['whole: extra columns shuffled']:.2f} "
          f"({row['whole: change']:+.2f}); fair {row['fair days: change']:+.2f}; design {row['design years: change']:+.2f} | {time.time() - t0:.0f} s", flush=True)
out = pd.DataFrame(rows)
out.to_csv(OUT + "/q5c_shuffle_in_test.csv", index=False)
print(out.round(2).to_string(index=False))
ctrl = out[out.model != "A3"]
print("\nControls (12 runs): change in balanced accuracy when their extra columns are shuffled in the test quarter")
for block in BLOCKS:
    c = ctrl[f"{block}: change"]
    print(f"  {block}: mean {c.mean():+.2f}, min {c.min():+.2f}, max {c.max():+.2f}   | A3: {out[out.model == 'A3'][f'{block}: change'].mean():+.2f}")
