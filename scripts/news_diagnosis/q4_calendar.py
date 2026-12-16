# Q4 (exploratory): do the slow inputs act like a calendar?
exec(open("scripts/news_diagnosis/common.py").read())
from sklearn.ensemble import RandomForestRegressor

ALL = INPUTS_A2 + EVENT_INPUTS
P = period.loc[:"2026-12-07"]                      # days with a known label
print("days:", len(P), P.index[0].date(), "to", P.index[-1].date())


def acf(x, k):
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    return float((x[k:] * x[:-k]).sum() / (x ** 2).sum())


def effective_n(x, max_lag=400):
    # Number of "effectively independent" observations for a mean: N / (1 + 2 * sum of autocorrelations),
    # summing the autocorrelations until they first drop to zero or below.
    total = 0.0
    for k in range(1, min(max_lag, len(x) - 2)):
        r = acf(x, k)
        if r <= 0:
            break
        total += r
    return len(x) / (1 + 2 * total), k


def half_life(x):
    for k in range(1, 400):
        if acf(x, k) < 0.5:
            return k
    return np.nan


rows = {}
first_train = P.iloc[:FIRST_TRAIN_DAYS - GAP]
for col in ALL + ["label: big rise", "label: big fall"]:
    if col.startswith("label"):
        x = (LABEL.loc[P.index] == (1 if "rise" in col else -1)).astype(float)
    else:
        x = P[col]
    n_all, _ = effective_n(x.values)
    n_first, _ = effective_n(x.loc[first_train.index].values)
    rows[col] = {"autocorr lag 1": round(acf(x, 1), 3), "lag 5": round(acf(x, 5), 3), "lag 20": round(acf(x, 20), 3), "lag 60": round(acf(x, 60), 3),
                 "days until autocorr < 0.5": half_life(x.values),
                 f"effective N, first training window ({len(first_train)} days)": round(n_first, 0),
                 f"effective N, all {len(P)} days": round(n_all, 0)}
persist = pd.DataFrame(rows).T
print("\nA. PERSISTENCE")
print(persist.to_string())
persist.to_csv(OUT + "/q4_persistence.csv")

# B. how often do test-quarter values fall outside what training saw?
rows = {}
n_q = 0
for start in quarter_starts:
    end = min(start + RETRAIN_EVERY, len(period))
    train, test = period.iloc[:start - GAP], period.iloc[start:end]
    n_q += 1
    for col in ALL:
        lo, hi = train[col].min(), train[col].max()
        p5, p95 = train[col].quantile([0.05, 0.95])
        r = rows.setdefault(col, {"outside min-max %": [], "outside 5-95% band %": [], "test mean, in training SDs": []})
        r["outside min-max %"].append(100 * ((test[col] < lo) | (test[col] > hi)).mean())
        r["outside 5-95% band %"].append(100 * ((test[col] < p5) | (test[col] > p95)).mean())
        r["test mean, in training SDs"].append(abs(test[col].mean() - train[col].mean()) / train[col].std())
oor = pd.DataFrame({c: {"avg % of test days outside training min-max": np.mean(v["outside min-max %"]),
                        "quarters with >10% of days outside min-max": int(np.sum(np.array(v["outside min-max %"]) > 10)),
                        "avg % of test days outside training 5-95% band (10% expected)": np.mean(v["outside 5-95% band %"]),
                        "worst quarter: % outside 5-95% band": np.max(v["outside 5-95% band %"]),
                        "avg |test mean - train mean| in SDs": np.mean(v["test mean, in training SDs"])} for c, v in rows.items()}).T
print(f"\nB. TEST QUARTER AGAINST TRAINING RANGE ({n_q} quarters)")
print(oor.round(2).to_string())
oor.to_csv(OUT + "/q4_out_of_range.csv")

# C. a quarter is a tiny sample of a slow input: how much of its whole-history spread does one test quarter cover?
rows = {}
for col in ALL:
    spans, sds = [], []
    for start in quarter_starts:
        end = min(start + RETRAIN_EVERY, len(period))
        train, test = period.iloc[:start - GAP], period.iloc[start:end]
        if len(test) < 60:
            continue
        spans.append((test[col].max() - test[col].min()) / (train[col].quantile(0.99) - train[col].quantile(0.01)))
        sds.append(test[col].std() / train[col].std())
    rows[col] = {"test-quarter SD / training SD (median)": np.median(sds), "test-quarter range / training 1-99% range (median)": np.median(spans)}
print("\nC. HOW MUCH OF AN INPUT'S SPREAD ONE QUARTER SEES")
print(pd.DataFrame(rows).T.round(2).to_string())

# D. the calendar test: can a forest tell WHICH DAY it is from the inputs alone?
# Target = the day number. Out-of-bag R^2: each tree is scored on days it did not train on, but their NEIGHBOURS were in training.
# A slow input has nearly the same value on neighbouring days, so it gives the date away; a fast input does not.
print("\nD. CAN A FOREST TELL THE DATE FROM THE INPUTS? (out-of-bag R^2 of predicting the day number, %; 300 trees, depth 5 like the model, and unlimited depth)")
day_number = np.arange(len(P), dtype=float)
GROUPS = {"Model A2's 8 inputs": INPUTS_A2, "A2 without the 3 MACD columns (5)": [c for c in INPUTS_A2 if "MACD" not in c],
          "9 event inputs": EVENT_INPUTS, "4 sentiment inputs": SENTIMENT_INPUTS,
          "5 market-mood inputs": MACRO_INPUTS, "A3: all 17": ALL, "9 white-noise columns": None}
rng = np.random.default_rng(0)
rows = {}
for name, cols in GROUPS.items():
    X = rng.normal(size=(len(P), 9)) if cols is None else P[cols].values
    out = {}
    for depth in [5, None]:
        f = RandomForestRegressor(n_estimators=300, max_depth=depth, oob_score=True, random_state=0, n_jobs=3, max_features="sqrt").fit(X, day_number)
        out[f"depth {depth}"] = round(100 * f.oob_score_, 1)
    rows[name] = out
cal = pd.DataFrame(rows).T
print(cal.to_string())
cal.to_csv(OUT + "/q4_calendar_test.csv")
print("\nSame test, one input at a time (unlimited depth):")
single = {}
for col in ALL:
    f = RandomForestRegressor(n_estimators=200, oob_score=True, random_state=0, n_jobs=3, min_samples_leaf=5).fit(P[[col]].values, day_number)
    single[col] = round(100 * f.oob_score_, 1)
print(pd.Series(single).to_string())

# E. the label's class shares drift from quarter to quarter: that is what a calendar can memorise
lab = LABEL.loc[P.index]
q = pd.Series(np.arange(len(P)) // 91, index=P.index)
shares = pd.DataFrame({"big rise %": 100 * (lab == 1).groupby(q).mean(), "big fall %": 100 * (lab == -1).groupby(q).mean()})
print("\nE. LABEL SHARES BY 91-DAY BLOCK: min, median, max")
print(shares.describe().loc[["min", "50%", "max", "std"]].round(1).to_string())
print("correlation of a block's big-rise share with the NEXT block's: %.2f ; big-fall: %.2f"
      % (shares["big rise %"].autocorr(1), shares["big fall %"].autocorr(1)))
# expected spread if every day were an independent draw with the overall share
for c in shares:
    p = shares[c].mean() / 100
    print(f"  {c}: SD across blocks {shares[c].std():.1f} pp; if days were independent it would be {100 * np.sqrt(p * (1 - p) / 91):.1f} pp")

# F. redundancy: how much do the event inputs repeat what Model A2's inputs already say?
print("\nF. CORRELATION OF EACH EVENT INPUT WITH MODEL A2's INPUTS (largest in size), and R^2 from a forest on the 8 A2 inputs (blocked 5-fold, no shuffling)")
from sklearn.model_selection import KFold
rows = {}
for col in EVENT_INPUTS:
    c = P[INPUTS_A2].corrwith(P[col], method="spearman")
    best = c.abs().idxmax()
    pred = np.zeros(len(P))
    for tr, te in KFold(5, shuffle=False).split(P):
        f = RandomForestRegressor(n_estimators=200, max_depth=5, random_state=0, n_jobs=3).fit(P[INPUTS_A2].values[tr], P[col].values[tr])
        pred[te] = f.predict(P[INPUTS_A2].values[te])
    r2 = 100 * (1 - ((P[col].values - pred) ** 2).sum() / ((P[col].values - P[col].mean()) ** 2).sum())
    rows[col] = {"most related A2 input": best, "rank corr": round(c[best], 2), "R^2 from A2 inputs, blocked folds %": round(r2, 1)}
red = pd.DataFrame(rows).T
print(red.to_string())
red.to_csv(OUT + "/q4_redundancy.csv")
