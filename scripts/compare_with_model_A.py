# Exploratory cross-check (18 Dec): are Models A2 and A4 really worse than Model A?
# Graph 1 of the presentation graphs shows Model A on its own 751 test days and Models A2 and A4 on the
# 861 newest days, each answering its own question. Here all three are scored on the SAME 751 days and
# the SAME question, from their saved daily predictions; nothing is retrained.
# Run from the repo's top folder:   python scripts/compare_with_model_A.py
# It writes results/presentation_graphs/compare_with_model_A.txt
import numpy as np, pandas as pd
exec(open("scripts/news_diagnosis/trading_tools.py").read())
exec(open("scripts/news_diagnosis/model_tools.py").read())
lines = []


def say(*parts):
    text = " ".join(str(p) for p in parts)
    print(text)
    lines.append(text)


def ba(p, t): return 100*np.mean([((p==v)&(t==v)).sum()/(t==v).sum() for v in (-1,0,1)])
SEEDS=[42,1,2,3,4]
pa = pd.read_csv("results/predictions_A.csv", index_col="date", parse_dates=True)
days = pa.index
touch = first_touch_label(build_features(load_prices("data/btc_daily_2014_to_dec2026.csv"))).loc[days].values
close5 = pa["actual"].values
s9 = pd.read_csv("results/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
a4 = pd.read_csv("results/step12_better_model/model_A4_predictions.csv", index_col=0, parse_dates=True)
say("A2 has all days:", days.isin(s9.index).all(), "| A4 has all days:", days.isin(a4.index).all())
pred = {"A2": {s: s9.loc[days, f"A2 seed {s}"].values for s in SEEDS}, "A4": {s: a4.loc[days, f"A4 seed {s}"].values for s in SEEDS}}
idx = bootstrap_indices(len(days), np.random.default_rng(BOOT_SEED))
a_pred = pa["predicted"].values
for qname, truth in (("which level is touched first (A2/A4's question)", touch), ("where is the close in 5 days (Model A's question)", close5)):
    a = ba(a_pred, truth); a_boot = np.array([ba(a_pred[i], truth[i]) for i in idx])
    say(f"\n{qname}: Model A {a:.2f}%")
    for m in ("A2", "A4"):
        runs = [ba(pred[m][s], truth) for s in SEEDS]
        boot = np.mean([[ba(pred[m][s][i], truth[i]) for i in idx] for s in SEEDS], axis=0)
        lo, hi = np.percentile(boot - a_boot, [2.5, 97.5])
        say(f"  Model {m}: average of 5 runs {np.mean(runs):.2f}%, runs ahead of Model A {sum(r > a for r in runs)} of 5, "
              f"difference {np.mean(runs) - a:+.2f} points (95% range {lo:+.1f} to {hi:+.1f})")

with open("results/presentation_graphs/compare_with_model_A.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
