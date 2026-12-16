# Q1b (exploratory): where does the money gap between A2 and A3 come from, and could it be luck?
exec(open("scripts/news_diagnosis/common.py").read())

saved = pd.read_csv("results/step9_events_and_ai/model_signals.csv", index_col=0, parse_dates=True)
MODELS = ["A2", "A3", "A2 + sentiment", "A2 + market mood"]


def model_run(name, seed, start, end):
    s = saved[f"{name} seed {seed}"].reindex(btc.index)
    return strategy_returns(s.clip(lower=0), btc, start, end)      # buy -> hold Bitcoin the next day, 0.1% fee (as in step 9)


print("A. $1 became, median of 5 seeds (same rule as step 9)")
rows = {}
for block, (a, b) in BLOCKS.items():
    for m in MODELS:
        money = [measures(model_run(m, s, a, b)[0])["$1 became"] for s in SEEDS]
        rows[(block, m)] = {"$1 became (median)": round(np.median(money), 2), "min": round(min(money), 2), "max": round(max(money), 2)}
    rows[(block, "buy-and-hold")] = {"$1 became (median)": round(btc["Close"].loc[b] / btc["Close"].loc[a], 2)}
print(pd.DataFrame(rows).T.to_string())

print("\nB. Block bootstrap of the daily log-growth gap (5-seed average returns), 5000 resamples, mean block 20 days")
for block, (a, b) in BLOCKS.items():
    daily = {m: pd.concat([model_run(m, s, a, b)[0] for s in SEEDS], axis=1).mean(axis=1) for m in MODELS}
    idx = bootstrap_indices(len(daily["A2"]), np.random.default_rng(BOOT_SEED))
    for m in MODELS[1:]:
        d = (np.log1p(daily[m]) - np.log1p(daily["A2"])).values
        boot = d[idx].sum(axis=1)
        print(f"  {block}: {m} minus A2, total log growth {d.sum():+.2f} (95% range {np.percentile(boot, 2.5):+.2f} to {np.percentile(boot, 97.5):+.2f}); "
              f"resamples where {m} is ahead: {100 * np.mean(boot > 0):.1f}%")

print("\nC. Which days make the gap? Days where A2 holds Bitcoin and A3 does not, and the other way round (seed by seed, then averaged)")
ret = btc["Close"].pct_change()
nxt = 100 * ret.shift(-1)
rows = {}
for block, (a, b) in BLOCKS.items():
    acc = {"both buy": [], "only A2 buys": [], "only A3 buys": [], "neither buys": []}
    for s in SEEDS:
        a2, a3 = saved[f"A2 seed {s}"].loc[a:b] == 1, saved[f"A3 seed {s}"].loc[a:b] == 1
        r = nxt.loc[a2.index]
        for k, mask in [("both buy", a2 & a3), ("only A2 buys", a2 & ~a3), ("only A3 buys", ~a2 & a3), ("neither buys", ~a2 & ~a3)]:
            acc[k].append((mask.sum(), r[mask].mean(), r[mask].sum()))
    for k, v in acc.items():
        v = np.array(v)
        rows[(block, k)] = {"days (avg of seeds)": round(v[:, 0].mean()), "avg next-day return %": round(v[:, 1].mean(), 3),
                            "sum of next-day returns, % points": round(v[:, 2].mean(), 1)}
print(pd.DataFrame(rows).T.to_string())

print("\nD. The biggest single days: share of Bitcoin's whole-period log growth that came from its 20 best days")
r = np.log1p(ret.loc[WF_START:LAST_DAY])
print(f"  total log growth {r.sum():.2f}; 20 best days sum to {r.nlargest(20).sum():.2f}; 20 worst days sum to {r.nsmallest(20).sum():.2f} (of {len(r)} days)")
for name in ["A2", "A3"]:
    held = np.mean([(saved[f"{name} seed {s}"].shift(1).loc[r.nlargest(20).index] == 1).mean() for s in SEEDS])
    held_bad = np.mean([(saved[f"{name} seed {s}"].shift(1).loc[r.nsmallest(20).index] == 1).mean() for s in SEEDS])
    print(f"  {name}: held Bitcoin on {100 * held:.0f}% of the 20 best days and {100 * held_bad:.0f}% of the 20 worst days")
