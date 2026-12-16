# Q1c (exploratory): 95% ranges for the change in precision and recall of each class, model minus A2 (saved step 9 signals).
exec(open("scripts/news_diagnosis/common.py").read())

saved = pd.read_csv("results/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
MODELS = ["A3", "A2 + sentiment", "A2 + market mood"]
rows = {}
for block, (a, b) in BLOCKS.items():
    true = truth.loc[a:b]
    idx = bootstrap_indices(len(true), np.random.default_rng(BOOT_SEED))
    for cname, value in [("big rise", 1), ("big fall", -1)]:
        was = (true.values == value)

        def prec_rec(model):
            # pooled over the 5 seeds inside each resample
            hit_sum, said_sum, was_sum = np.zeros(N_BOOT), np.zeros(N_BOOT), np.zeros(N_BOOT)
            h0 = s0 = 0
            for s in SEEDS:
                said = saved[f"{model} seed {s}"].loc[true.index].values == value
                hit = said & was
                hit_sum += hit[idx].sum(axis=1)
                said_sum += said[idx].sum(axis=1)
                was_sum += was[idx].sum(axis=1)
                h0 += hit.sum()
                s0 += said.sum()
            return (100 * hit_sum / np.maximum(said_sum, 1), 100 * hit_sum / np.maximum(was_sum, 1),
                    100 * h0 / s0, 100 * h0 / (len(SEEDS) * was.sum()))
        p2, r2, p2_point, r2_point = prec_rec("A2")
        base = 100 * was.mean()
        rows[(block, cname, "A2")] = {"precision % (5 seeds pooled)": round(p2_point, 1), "recall %": round(r2_point, 1), "base rate %": round(base, 1),
                                      "precision - base rate, 95% range": "%+.1f to %+.1f" % tuple(np.percentile(p2 - 100 * was[idx].mean(axis=1), [2.5, 97.5]))}
        for m in MODELS:
            p, r, p_point, r_point = prec_rec(m)
            rows[(block, cname, m)] = {"precision % (5 seeds pooled)": round(p_point, 1), "recall %": round(r_point, 1), "base rate %": round(base, 1),
                                       "precision - base rate, 95% range": "%+.1f to %+.1f" % tuple(np.percentile(p - 100 * was[idx].mean(axis=1), [2.5, 97.5])),
                                       "precision minus A2": round(p_point - p2_point, 1),
                                       "95% range (precision)": "%+.1f to %+.1f" % tuple(np.percentile(p - p2, [2.5, 97.5])),
                                       "recall minus A2": round(r_point - r2_point, 1),
                                       "95% range (recall)": "%+.1f to %+.1f" % tuple(np.percentile(r - r2, [2.5, 97.5]))}
out = pd.DataFrame(rows).T
print(out.to_string())
out.to_csv(OUT + "/q1c_ranges.csv")
