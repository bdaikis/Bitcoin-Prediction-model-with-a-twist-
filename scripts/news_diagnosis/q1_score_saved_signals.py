# Q1 (exploratory): score A2, A3, A2+sentiment, A2+market mood on PREDICTION quality, from the signals step 9 saved.
exec(open("scripts/news_diagnosis/common.py").read())

saved = pd.read_csv("results/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
MODELS = ["A2", "A3", "A2 + sentiment", "A2 + market mood"]
pred = {(m, s): saved[f"{m} seed {s}"] for m in MODELS for s in SEEDS}
print("saved signals:", saved.shape, saved.index[0].date(), "to", saved.index[-1].date())
print("label index matches saved days:", saved.index.equals(test_days), "| days with known label:", len(truth),
      truth.index[0].date(), "to", truth.index[-1].date())

base = pd.DataFrame({b: {f"{n} %": 100 * (truth.loc[a:e] == v).mean() for n, v in CLASSES.items()} | {"days": len(truth.loc[a:e])}
                     for b, (a, e) in BLOCKS.items()}).T
print("\nBase rates:\n", base.round(1).to_string())

rows = {}
for b, (a, e) in BLOCKS.items():
    true = truth.loc[a:e]
    for m in MODELS:
        for s in SEEDS:
            rows[(b, m, s)] = scores(pred[(m, s)].loc[true.index], true)
per_seed = pd.DataFrame(rows).T
per_seed.index.names = ["block", "model", "seed"]
per_seed.to_csv(OUT + "/q1_per_seed.csv")
median = per_seed.groupby(level=["block", "model"]).median()
ORDER = ["balanced accuracy %", "plain accuracy %", "big rise: precision %", "big rise: recall %", "big rise: times said",
         "big fall: precision %", "big fall: recall %", "big fall: times said", "neither: precision %", "neither: recall %", "neither: times said"]
for b in BLOCKS:
    print(f"\n{b.upper()} {BLOCKS[b]} ({int(base.loc[b, 'days'])} days), median of 5 seeds")
    print(median.loc[b].loc[MODELS, ORDER].T.round(1).to_string())
    ba = per_seed.loc[b]["balanced accuracy %"].unstack("model")[MODELS]
    print("balanced accuracy seed by seed:\n", ba.round(1).to_string())
    print("mean of seeds:", ba.mean().round(2).to_dict())

# predictions as share of days
print("\nShare of days each class is said (%), median of seeds:")
for b, (a, e) in BLOCKS.items():
    n = base.loc[b, "days"]
    print(b, (100 * median.loc[b].loc[MODELS, ["big rise: times said", "neither: times said", "big fall: times said"]] / n).round(1).to_dict("index"))


def resampled(start, end):
    true = truth.loc[start:end]
    idx = bootstrap_indices(len(true), np.random.default_rng(BOOT_SEED))
    was = {v: (true.values == v) for v in CLASSES.values()}
    total = {}
    for m in MODELS:
        total[m] = np.zeros(N_BOOT)
        for s in SEEDS:
            p = pred[(m, s)].loc[true.index].values
            for v in CLASSES.values():
                hit = (p == v) & was[v]
                total[m] += 100 * hit[idx].sum(axis=1) / np.maximum(was[v][idx].sum(axis=1), 1)
        total[m] /= len(SEEDS) * len(CLASSES)
    return total


print(f"\nBlock bootstrap of days ({N_BOOT} resamples, mean block {MEAN_BLOCK} days, seed {BOOT_SEED}); average of 5 seeds")
out = {}
for b, (a, e) in BLOCKS.items():
    r = resampled(a, e)
    ba = per_seed.loc[b]["balanced accuracy %"].unstack("model")
    for m in MODELS:
        lo, hi = np.percentile(r[m], [2.5, 97.5])
        out[(b, m, "vs guessing 33.3%")] = {"point (mean of seeds)": round(ba[m].mean(), 2), "95% low": round(lo, 1), "95% high": round(hi, 1)}
    for m in MODELS[1:]:
        d = r[m] - r["A2"]
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[(b, m, "minus A2")] = {"point (mean of seeds)": round(ba[m].mean() - ba["A2"].mean(), 2), "95% low": round(lo, 1), "95% high": round(hi, 1),
                                   "seeds behind A2": int((ba[m] < ba["A2"]).sum()), "resamples diff>=0 %": round(100 * np.mean(d >= 0), 1)}
res = pd.DataFrame(out).T
print(res.to_string())
res.to_csv(OUT + "/q1_bootstrap.csv")

# agreement between A2 and A3 predictions, and where they differ
print("\nHow often A3 says the same as A2 (same seed), % of days:")
for b, (a, e) in BLOCKS.items():
    true = truth.loc[a:e]
    agree = np.mean([(pred[("A3", s)].loc[true.index] == pred[("A2", s)].loc[true.index]).mean() for s in SEEDS])
    print(f"  {b}: {100 * agree:.1f}%")

# by year
print("\nBalanced accuracy by calendar year (mean of 5 seeds):")
yr = {}
for y in sorted(set(truth.index.year)):
    t = truth[truth.index.year == y]
    yr[y] = {m: np.mean([balanced_accuracy(pred[(m, s)].loc[t.index], t) for s in SEEDS]) for m in MODELS} | {"days": len(t)}
print(pd.DataFrame(yr).T.round(1).to_string())
