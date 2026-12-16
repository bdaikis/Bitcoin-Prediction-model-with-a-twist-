# Q5b (exploratory): summarise the refits of q5_refit_controls.py, and add the trading money for every control.
exec(open("scripts/news_diagnosis/common.py").read())
import glob
import re

runs = pd.read_csv(OUT + "/q5_runs.csv")
quarters = pd.read_csv(OUT + "/q5_quarters.csv")
print("runs:", len(runs), "| seeds:", sorted(runs.seed.unique()))
print("A2, A3, A2 + sentiment, A2 + market mood refits equal the saved step 9 signals:", bool(runs["same as saved step 9 signals"].dropna().astype(bool).all()))


def family(name):
    for key in ["white-noise", "shuffled real", "slid by", "slow-noise"]:
        if key in name:
            return {"white-noise": "A2 + 9 white-noise columns", "shuffled real": "A2 + 9 shuffled copies of the real inputs",
                    "slid by": "A2 + 9 real inputs slid in time (slow, misaligned)", "slow-noise": "A2 + 9 slow random columns (autocorr 0.96)"}[key]
    return name


runs["family"] = runs.model.map(family)


def money(pred, a, b):
    s = pred.reindex(btc.index)
    return measures(strategy_returns(s.clip(lower=0), btc, a, b)[0])["$1 became"]


preds = {}
for path in glob.glob(OUT + "/q5_pred_*.csv"):
    p = pd.read_csv(path, index_col=0, parse_dates=True)
    preds[p.columns[0]] = p.iloc[:, 0]
for block, (a, b) in BLOCKS.items():
    runs[f"{block}: $1 became"] = [money(preds[f"{m} seed {s}"], a, b) for m, s in zip(runs.model, runs.seed)]
runs.to_csv(OUT + "/q5_runs_with_money.csv", index=False)

ORDER = ["A2", "A3", "A2 + sentiment", "A2 + market mood", "event inputs only (9)", "A2 + 9 white-noise columns",
         "A2 + 9 shuffled copies of the real inputs", "A2 + 9 slow random columns (autocorr 0.96)", "A2 + 9 real inputs slid in time (slow, misaligned)"]
cols = ["train balanced accuracy % (avg of quarters)", "design years: balanced accuracy %", "fair days: balanced accuracy %", "whole: balanced accuracy %",
        "whole: big rise precision %", "whole: big rise recall %", "whole: big rise said % of days", "importance on the extra columns %",
        "design years: $1 became", "fair days: $1 became", "whole: $1 became"]
g = runs.groupby("family")
summary = g[cols].mean().loc[ORDER]
summary.insert(0, "runs", g.size().loc[ORDER])
print("\nA. AVERAGE OVER RUNS (controls: 3 draws x seeds)")
print(summary.round(2).T.to_string())
print("\nB. RANGE OVER RUNS: whole-period balanced accuracy % and $1 became")
rng_tab = pd.DataFrame({"BA min": g["whole: balanced accuracy %"].min(), "BA max": g["whole: balanced accuracy %"].max(),
                        "fair-days BA min": g["fair days: balanced accuracy %"].min(), "fair-days BA max": g["fair days: balanced accuracy %"].max(),
                        "$ min": g["whole: $1 became"].min(), "$ median": g["whole: $1 became"].median(), "$ max": g["whole: $1 became"].max(),
                        "rise recall min": g["whole: big rise recall %"].min(), "rise recall max": g["whole: big rise recall %"].max()}).loc[ORDER]
print(rng_tab.round(2).to_string())
summary.to_csv(OUT + "/q5_summary.csv")
rng_tab.to_csv(OUT + "/q5_ranges.csv")

print("\nC. EVERY RUN")
print(runs[["model", "seed", "train balanced accuracy % (avg of quarters)", "design years: balanced accuracy %", "fair days: balanced accuracy %",
            "whole: balanced accuracy %", "whole: big rise recall %", "importance on the extra columns %", "whole: $1 became"]].round(2).to_string(index=False))

print("\nD. A3's forest with its nine event columns shuffled inside each test quarter (5 shuffles, averaged)")
a3 = runs[runs.model == "A3"]
for block in BLOCKS:
    print(f"  {block}: A3 as trained {a3[f'{block}: balanced accuracy %'].mean():.2f}%  ->  event columns shuffled in the test quarter "
          f"{a3[f'{block}: balanced accuracy %, event columns shuffled in test'].mean():.2f}%")

print("\nE. IN-SAMPLE vs OUT-OF-SAMPLE, quarter by quarter (average of seeds): training balanced accuracy for the first, middle and last quarters")
q = quarters[quarters.model.isin(["A2", "A3"])].groupby(["model", "quarter start"])[["train days", "train balanced accuracy %", "train plain accuracy %", "test plain accuracy %"]].mean()
for m in ["A2", "A3"]:
    t = q.loc[m]
    print(m, "\n", t.iloc[[0, 1, 6, 12, 18, 24]].round(1).to_string())
print("\nAverage training balanced accuracy over the 25 quarters:")
print(quarters.assign(family=quarters.model.map(family)).groupby("family")["train balanced accuracy %"].mean().loc[ORDER].round(1).to_string())
