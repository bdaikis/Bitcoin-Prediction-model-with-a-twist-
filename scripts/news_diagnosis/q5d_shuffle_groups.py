# Q5d (exploratory): A3's score falls when its nine event columns are shuffled in the test quarter (q5c).
# Which columns cause that: the 4 sentiment ones (largely predictable from Model A2's own inputs, see q4 F)
# or the 5 market-mood ones (not predictable from them)?  Shuffle each group alone, and each column alone.
import sys
import time
src = open("scripts/news_diagnosis/q5_refit_controls.py").read()
sys.argv = [sys.argv[0]]
exec(src.split("lab = LABEL.loc[P.index]")[0])
lab = LABEL.loc[P.index]
N_SHUFFLES = 10
features = INPUTS_A2 + EVENT_INPUTS
GROUPS = {"all 9 event columns": EVENT_INPUTS, "4 sentiment columns": SENTIMENT_INPUTS, "5 market-mood columns": MACRO_INPUTS,
          "the 8 Model A2 columns": INPUTS_A2} | {c: [c] for c in EVENT_INPUTS}

rows = []
for seed in [42, 1]:
    t0 = time.time()
    pred = np.zeros(len(test_days), dtype=int)
    sh = {g: np.zeros((N_SHUFFLES, len(test_days)), dtype=int) for g in GROUPS}
    rng = np.random.default_rng(seed + 2000)
    pos = 0
    for start in quarter_starts:
        end = min(start + RETRAIN_EVERY, n)
        train, test = P.iloc[:start - GAP], P.iloc[start:end]
        forest = RandomForestClassifier(**FOREST, random_state=seed, class_weight="balanced", n_jobs=N_JOBS)
        forest.fit(train[features], lab.loc[train.index])
        pred[pos:pos + len(test)] = forest.predict(test[features])
        for g, cols in GROUPS.items():
            for r in range(N_SHUFFLES):
                x = test[features].copy()
                x[cols] = test[cols].values[rng.permutation(len(test))]
                sh[g][r, pos:pos + len(test)] = forest.predict(x)
        pos += len(test)
    for g in GROUPS:
        row = {"shuffled in the test quarter": g, "seed": seed}
        for block, (a, b) in BLOCKS.items():
            t = truth.loc[a:b]
            loc = test_days.get_indexer(t.index)
            row[f"{block}: change in balanced accuracy (pp)"] = np.mean([balanced_accuracy(s[loc], t.values) for s in sh[g]]) - balanced_accuracy(pred[loc], t.values)
        rows.append(row)
    print(f"seed {seed} done in {time.time() - t0:.0f} s", flush=True)
out = pd.DataFrame(rows)
out.to_csv(OUT + "/q5d_shuffle_groups.csv", index=False)
print(out.groupby("shuffled in the test quarter", sort=False).mean(numeric_only=True).drop(columns="seed").round(2).to_string())
