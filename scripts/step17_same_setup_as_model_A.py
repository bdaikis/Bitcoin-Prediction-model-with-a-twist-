# Step 17 (exploratory, 18 Dec): Models A2 and A4's inputs, trained exactly like Model A.
#
# Plan frozen before running: docs/decisions.md, "Step 17" (commit 7eb808a).
# Model A3's inputs were added after seeing the first result, so the AI/news model can sit in the same
# graph (plan for that part written first, commit f273ff9). Its rows are marked "added after".
# Everything is Model A's method: the same data file, label, days, one training run and forest.
# Only the inputs change, so any difference in score comes from the inputs.
#
# Run from the repo's top folder:   python scripts/step17_same_setup_as_model_A.py
# It writes results/step17_same_setup_as_model_A/ (scores, differences, precision, run notes).

import os
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import pandas_ta as ta  # noqa: F401  (adds the .ta indicators used below)
from sklearn.ensemble import RandomForestClassifier

OUT = "results/step17_same_setup_as_model_A"
os.makedirs(OUT, exist_ok=True)
SEEDS = [42, 1, 2, 3, 4]                               # 42 is Model A's own seed
N_BOOT, MEAN_BLOCK, BOOT_SEED = 5000, 20, 42           # the usual 95% range settings
notes = []


def say(*parts):
    text = " ".join(str(p) for p in parts)
    print(text)
    notes.append(text)


# ---------------------------------------------------------------------------------------------
# 1. Data, inputs and label: Model A's code, plus the extra inputs of Models A2 and A4
# ---------------------------------------------------------------------------------------------
df = pd.read_csv("data/btc_daily.csv", index_col="Date", parse_dates=True, float_precision="round_trip")

# Model A's indicators, exactly as in its notebook
df.ta.rsi(length=14, append=True)
df.ta.macd(append=True)
df.ta.sma(length=50, append=True)
df.ta.sma(length=25, append=True)
df.ta.atr(length=14, append=True)
df.ta.atr(length=20, append=True)
df["Velocity"] = df["Close"].diff(4)
df["Acceleration"] = df["Velocity"].diff(4)
df["Spring_Stretch"] = (df["Close"] - df["SMA_25"]) / df["SMA_25"]

# Model A's label: the close 5 days later beyond +/- 1.5 x ATR(14)
future = df["Close"].shift(-5)
df["Target_Signal"] = np.select([future > df["Close"] + 1.5 * df["ATRr_14"], future < df["Close"] - 1.5 * df["ATRr_14"]], [1, -1], default=0)
df["Future_Close"] = future

# Model A keeps the rows with no blanks in its own columns. This fixes the days for every version.
model_a_columns = list(df.columns)
days = df.dropna(subset=model_a_columns).index

# Model A2's physics inputs (steps 2 and 7) and Model A4's volume inputs (step 12), same formulas as before
df["Velocity_log"] = np.log(df["Close"]).diff(4) / 4
df["Acceleration_log"] = df["Velocity_log"].diff(4)
gk_variance = 0.5 * np.log(df["High"] / df["Low"]) ** 2 - (2 * np.log(2) - 1) * np.log(df["Close"] / df["Open"]) ** 2
df["Temperature"] = np.sqrt(gk_variance.rolling(14).mean())
df["Rel_volume"] = np.log(df["Volume"] / df["Volume"].rolling(20).mean())
df["Volume_trend"] = np.log(df["Volume"].rolling(5).mean() / df["Volume"].rolling(60).mean())

# Model A3's nine event inputs (step 9's code: news one day late, blanks set to 0). Added after seeing the result.
exec(open("scripts/news_diagnosis/model_tools.py").read().split("def walk_forward")[0])     # EVENT_INPUTS and event_inputs()
events = event_inputs(df.index, pd.read_csv("data/fear_greed.csv", index_col="Date", parse_dates=True),
                      pd.read_csv("data/macro_daily.csv", index_col="Date", parse_dates=True),
                      pd.to_datetime(pd.read_csv("data/event_calendar.csv")["Date"]),
                      pd.read_csv("data/news_sentiment_daily.csv", index_col="Date", parse_dates=True)).fillna(0.0)
df = df.join(events)

data = df.loc[days]
split = int(len(data) * 0.7)                           # Model A's 70 / 30 split by date, never shuffled
train, test = data.iloc[:split], data.iloc[split:]
say(f"Days: {len(data)} ({data.index[0].date()} to {data.index[-1].date()}); training {len(train)} "
    f"({train.index[0].date()} to {train.index[-1].date()}); test {len(test)} ({test.index[0].date()} to {test.index[-1].date()})")

TA = ["RSI_14", "MACD_12_26_9", "MACDh_12_26_9", "MACDs_12_26_9"]
VERSIONS = {
    "Model A": TA + ["Velocity", "Acceleration", "Spring_Stretch"],
    "Model B": TA,
    "Model A2's inputs": TA + ["Velocity_log", "Acceleration_log", "Spring_Stretch", "Temperature"],
    "Model A4's inputs": TA + ["Velocity_log", "Acceleration_log", "Spring_Stretch", "Temperature", "Rel_volume", "Volume_trend"],
    "Model A4's inputs, no physics": TA + ["Rel_volume", "Volume_trend"],
    "Model A3's inputs (added after)": TA + ["Velocity_log", "Acceleration_log", "Spring_Stretch", "Temperature"] + EVENT_INPUTS,
}

# ---------------------------------------------------------------------------------------------
# 2. Train each version once per seed, with Model A's forest, and predict the test days
# ---------------------------------------------------------------------------------------------
pred = {}
for name, inputs in VERSIONS.items():
    usable = train.dropna(subset=inputs)               # Volume_trend needs 60 days of history
    assert test[inputs].notna().all().all()
    if len(usable) < len(train):
        say(f"{name}: {len(train) - len(usable)} earliest training days left out (no 60-day volume history); trains on {len(usable)} days")
    for seed in SEEDS:
        forest = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=seed, class_weight="balanced")
        forest.fit(usable[inputs], usable["Target_Signal"])
        pred[(name, seed)] = forest.predict(test[inputs])
true = test["Target_Signal"].values

# Check: seed 42 must reproduce the frozen Model A and Model B predictions on every test day
for name, file in (("Model A", "results/predictions_A.csv"), ("Model B", "results/predictions_B.csv")):
    frozen = pd.read_csv(file, index_col="date", parse_dates=True)
    same_days = frozen.index.equals(test.index)
    same = int((frozen["predicted"].values == pred[(name, 42)]).sum())
    say(f"Check, {name} with seed 42 against its frozen file: same days {same_days}; same prediction on {same} of {len(test)} days")
    assert same_days and same == len(test) and (frozen["actual"].values == true).all()

# ---------------------------------------------------------------------------------------------
# 3. Scores, 95% ranges, differences and precision
# ---------------------------------------------------------------------------------------------
def balanced_accuracy(p, t):
    return 100 * np.mean([((p == v) & (t == v)).sum() / (t == v).sum() for v in (-1, 0, 1)])


def bootstrap_indices(n_days, rng):
    # Stationary bootstrap: resample days in blocks of random length (average 20 days), as in every step since 8
    idx = np.empty((N_BOOT, n_days), dtype=np.int32)
    idx[:, 0] = rng.integers(0, n_days, N_BOOT)
    jump = rng.random((N_BOOT, n_days)) < 1.0 / MEAN_BLOCK
    fresh = rng.integers(0, n_days, (N_BOOT, n_days))
    for t in range(1, n_days):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % n_days)
    return idx


idx = bootstrap_indices(len(true), np.random.default_rng(BOOT_SEED))
was = {v: true == v for v in (-1, 0, 1)}


def resampled(name):
    # Balanced accuracy in every resample, averaged over the 5 seeds
    total = np.zeros(N_BOOT)
    for seed in SEEDS:
        for v in (-1, 0, 1):
            hit = (pred[(name, seed)] == v) & was[v]
            total += 100 * hit[idx].sum(axis=1) / np.maximum(was[v][idx].sum(axis=1), 1)
    return total / (len(SEEDS) * 3)


per_seed = pd.DataFrame({name: [balanced_accuracy(pred[(name, s)], true) for s in SEEDS] for name in VERSIONS}, index=[f"seed {s}" for s in SEEDS])
per_seed.T.round(3).to_csv(f"{OUT}/balanced_accuracy_per_seed.csv")
boots = {name: resampled(name) for name in VERSIONS}

rows = []
for name in VERSIONS:
    low, high = np.percentile(boots[name], [2.5, 97.5])
    rows.append({"version": name, "inputs": len(VERSIONS[name]), "seed 42 %": round(per_seed.loc["seed 42", name], 2),
                 "average of 5 seeds %": round(per_seed[name].mean(), 2), "95% low": round(low, 1), "95% high": round(high, 1)})
scores = pd.DataFrame(rows).set_index("version")
scores.to_csv(f"{OUT}/balanced_accuracy.csv")
say("\nBalanced accuracy on Model A's 751 test days (guessing = 33.3%):")
say(scores.to_string())


def verdict(low, high):
    return "ahead" if low > 0 else ("behind" if high < 0 else "cannot be told apart")


rows = []
for first, second in (("Model A2's inputs", "Model A"), ("Model A4's inputs", "Model A"),
                      ("Model A2's inputs", "Model B"), ("Model A4's inputs", "Model A4's inputs, no physics"), ("Model A", "Model B"),
                      ("Model A3's inputs (added after)", "Model A2's inputs")):
    diff = per_seed[first].mean() - per_seed[second].mean()
    low, high = np.percentile(boots[first] - boots[second], [2.5, 97.5])
    ahead = int((per_seed[first] > per_seed[second]).sum())
    rows.append({"difference": f"{first} minus {second}", "points (average of 5 seeds)": round(diff, 2), "95% low": round(low, 1),
                 "95% high": round(high, 1), "seeds ahead": f"{ahead} of {len(SEEDS)}", "verdict": verdict(low, high)})
differences = pd.DataFrame(rows).set_index("difference")
differences.to_csv(f"{OUT}/differences.csv")
say("\nDifferences (the rule fixed in the plan: ahead / behind only if the 95% range leaves out zero):")
say(differences.to_string())

rows = []
for name in VERSIONS:
    for label, v in (("rise", 1), ("fall", -1)):
        precisions = [100 * ((pred[(name, s)] == v) & (true == v)).sum() / max((pred[(name, s)] == v).sum(), 1) for s in SEEDS]
        rows.append({"version": name, "call": label, "precision % (median of 5 seeds)": round(float(np.median(precisions)), 2),
                     "base rate %": round(100 * (true == v).mean(), 2)})
precision = pd.DataFrame(rows).set_index(["version", "call"])
precision.to_csv(f"{OUT}/precision.csv")
say("\nPrecision of rise and fall calls against how often each move happens anyway:")
say(precision.to_string())

with open(f"{OUT}/run_notes.txt", "w", encoding="utf-8") as f:
    f.write("STEP 17: Models A2 and A4's inputs, trained exactly like Model A. EXPLORATORY. Plan frozen first (commit 7eb808a).\n")
    f.write(f"Versions: pandas {pd.__version__}, numpy {np.__version__}\n\n")
    f.write("\n".join(notes) + "\n")
