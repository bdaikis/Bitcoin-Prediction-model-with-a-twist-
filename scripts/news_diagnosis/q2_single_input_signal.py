# Q2 (exploratory): is there any signal in each event input on its own, and does it keep its sign over time?
exec(open("scripts/news_diagnosis/common.py").read())
from scipy.stats import rankdata

close = btc["Close"]
fwd5 = 100 * (close.shift(-5) / close - 1)                 # plain return over the next 5 days, %
PERIODS = {"P1 2019-10-20 to 2022-02-28": ("2019-10-20", "2022-02-28"),
           "P2 2022-03-01 to 2024-07-29": ("2022-03-01", "2024-07-29"),
           "P3 2024-07-30 to 2026-12-07 (fair days)": ("2024-07-30", "2026-12-07")}
data = pd.DataFrame({"label": LABEL, "fwd5": fwd5}).join(events).loc["2019-10-20":"2026-12-07"].dropna(subset=["label", "fwd5"])
print("days:", len(data))
for name, (a, b) in PERIODS.items():
    d = data.loc[a:b]
    print(f"{name}: {len(d)} days; big rise {100 * (d.label == 1).mean():.1f}%, big fall {100 * (d.label == -1).mean():.1f}%, "
          f"mean next-5-day return {d.fwd5.mean():+.2f}%")


def boot_corr(x, y, idx):
    # correlation of ranks, recomputed on each block-bootstrap resample of days
    xr, yr = rankdata(x), rankdata(y)
    X, Y = xr[idx], yr[idx]
    X = X - X.mean(axis=1, keepdims=True)
    Y = Y - Y.mean(axis=1, keepdims=True)
    return (X * Y).sum(axis=1) / np.sqrt((X ** 2).sum(axis=1) * (Y ** 2).sum(axis=1))


rows, thirds_rows = {}, {}
for col in EVENT_INPUTS:
    for name, (a, b) in PERIODS.items():
        d = data.loc[a:b]
        x = d[col]
        if col == "Event_tomorrow":
            group = x.map({0.0: "low", 1.0: "high"})
        else:
            group = pd.qcut(x, 3, labels=["low", "mid", "high"])       # thirds WITHIN the period (a description, not a feature)
        g = d.groupby(group, observed=True)
        t = pd.DataFrame({"days": g.size(), "big rise %": 100 * g["label"].apply(lambda s: (s == 1).mean()),
                          "big fall %": 100 * g["label"].apply(lambda s: (s == -1).mean()), "next-5-day return %": g["fwd5"].mean()})
        for third in t.index:
            thirds_rows[(col, name[:2], third)] = t.loc[third]
        idx = bootstrap_indices(len(d), np.random.default_rng(BOOT_SEED))
        r_ret = boot_corr(x.values, d.fwd5.values, idx)
        rise = (d.label == 1).astype(float).values
        fall = (d.label == -1).astype(float).values
        hi, lo = (group == "high").values, (group == "low").values

        def gap(v):
            return 100 * (v[idx] * hi[idx]).sum(axis=1) / np.maximum(hi[idx].sum(axis=1), 1) - 100 * (v[idx] * lo[idx]).sum(axis=1) / np.maximum(lo[idx].sum(axis=1), 1)
        g_rise, g_fall = gap(rise), gap(fall)
        point_r = np.corrcoef(rankdata(x.values), rankdata(d.fwd5.values))[0, 1] if x.nunique() > 1 else np.nan
        rows[(col, name[:2])] = {
            "rank corr with next-5-day return": round(point_r, 3),
            "95% range": f"{np.nanpercentile(r_ret, 2.5):+.2f} to {np.nanpercentile(r_ret, 97.5):+.2f}",
            "rise share, high - low (pp)": round(t.loc["high", "big rise %"] - t.loc["low", "big rise %"], 1),
            "95% range rise": f"{np.percentile(g_rise, 2.5):+.1f} to {np.percentile(g_rise, 97.5):+.1f}",
            "fall share, high - low (pp)": round(t.loc["high", "big fall %"] - t.loc["low", "big fall %"], 1),
            "95% range fall": f"{np.percentile(g_fall, 2.5):+.1f} to {np.percentile(g_fall, 97.5):+.1f}",
            "ret5, high - low (pp)": round(t.loc["high", "next-5-day return %"] - t.loc["low", "next-5-day return %"], 2)}
summary = pd.DataFrame(rows).T
thirds = pd.DataFrame(thirds_rows).T
print("\nSUMMARY per input and period (thirds within each period; block bootstrap 95% ranges, mean block 20 days)")
print(summary.to_string())
print("\nTHIRDS TABLE")
print(thirds.round(2).to_string())
summary.to_csv(OUT + "/q2_summary.csv")
thirds.to_csv(OUT + "/q2_thirds.csv")

# does any relation keep its sign across the three periods AND have a range that excludes zero?
print("\nSIGN CHECK (sign of high-minus-low in P1, P2, P3)")
check = {}
for col in EVENT_INPUTS:
    s = summary.loc[col]
    out = {}
    for m, rng in [("rise share, high - low (pp)", "95% range rise"), ("fall share, high - low (pp)", "95% range fall"),
                   ("rank corr with next-5-day return", "95% range")]:
        signs = "".join("+" if v > 0 else "-" for v in s[m])
        clear = sum(1 for r in s[rng] if (float(r.split(" to ")[0]) > 0) or (float(r.split(" to ")[1]) < 0))
        out[m] = f"{signs}  ({clear} of 3 ranges exclude zero)"
    check[col] = out
check = pd.DataFrame(check).T
print(check.to_string())
check.to_csv(OUT + "/q2_sign_check.csv")

# For comparison: the same summary for Model A2's own eight inputs
print("\nFOR COMPARISON: Model A2's eight inputs, same measure")
rows2 = {}
for col in INPUTS_A2:
    for name, (a, b) in PERIODS.items():
        d = data[[]].join(everything[col]).join(data[["label", "fwd5"]]).loc[a:b]
        x = d[col]
        group = pd.qcut(x, 3, labels=["low", "mid", "high"])
        rise = 100 * d.groupby(group, observed=True)["label"].apply(lambda s: (s == 1).mean())
        fall = 100 * d.groupby(group, observed=True)["label"].apply(lambda s: (s == -1).mean())
        rows2[(col, name[:2])] = {"rank corr with next-5-day return": round(np.corrcoef(rankdata(x.values), rankdata(d.fwd5.values))[0, 1], 3),
                                  "rise share, high - low (pp)": round(rise["high"] - rise["low"], 1),
                                  "fall share, high - low (pp)": round(fall["high"] - fall["low"], 1)}
a2tab = pd.DataFrame(rows2).T
print(a2tab.unstack().to_string())
a2tab.to_csv(OUT + "/q2_a2_inputs.csv")
