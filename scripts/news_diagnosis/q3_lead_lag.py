# Q3 (exploratory): does news tone follow the price or lead it? And what does the one-day delay cost?
exec(open("scripts/news_diagnosis/common.py").read())
from scipy.stats import rankdata

heads = pd.read_csv("data/news/google_news_bitcoin_headlines_scored.csv.gz", parse_dates=["available_day"])
print("headlines:", len(heads), "| date-only share: %.1f%%" % (100 * heads.date_only.mean()))
# published day: a date-only headline was moved one day later for safety, so its own day is available_day - 1
heads["published_day"] = heads["available_day"] - pd.to_timedelta(heads["date_only"].astype(int), unit="D")

ret = 100 * np.log(btc["Close"]).diff()                       # daily log return, %
START, END = "2019-10-20", "2026-12-07"


def daily_tone(day_col):
    g = heads.groupby(day_col)["score"]
    return (g.sum() / g.count()).reindex(btc.index)


tone_avail = daily_tone("available_day")       # what the model was allowed to see on each day (one day late)
tone_pub = daily_tone("published_day")         # the day the headline is dated (NOT safe as a feature; diagnosis only)
check = (news["score_sum"] / news["n"]).reindex(btc.index)
print("tone rebuilt from headlines matches data/news_sentiment_daily.csv:", np.allclose(tone_avail.dropna(), check.dropna(), atol=1e-4))


def lead_lag(tone, label, lags=range(-5, 6)):
    rows = {}
    d = pd.DataFrame({"tone": tone, "ret": ret}).loc[START:END]
    for k in lags:
        pair = pd.DataFrame({"tone": d["tone"], "r": d["ret"].shift(-k)}).dropna()
        idx = bootstrap_indices(len(pair), np.random.default_rng(BOOT_SEED))
        x, y = pair.tone.values, pair.r.values
        X, Y = x[idx] - x[idx].mean(axis=1, keepdims=True), y[idx] - y[idx].mean(axis=1, keepdims=True)
        rb = (X * Y).sum(axis=1) / np.sqrt((X ** 2).sum(axis=1) * (Y ** 2).sum(axis=1))
        rows[k] = {"corr": round(np.corrcoef(x, y)[0, 1], 3), "95% low": round(np.percentile(rb, 2.5), 3), "95% high": round(np.percentile(rb, 97.5), 3),
                   "rank corr": round(np.corrcoef(rankdata(x), rankdata(y))[0, 1], 3), "days": len(pair)}
    out = pd.DataFrame(rows).T
    out.index.name = "return day relative to tone day (k)"
    print(f"\n{label}\n(k < 0: the price move came BEFORE the news; k = 0: same day; k > 0: the price move came AFTER)")
    print(out.to_string())
    return out


a = lead_lag(tone_pub, "A. Tone of headlines DATED day t  vs  Bitcoin's return on day t+k")
b = lead_lag(tone_avail, "B. Tone the MODEL SAW on day t (one day late)  vs  Bitcoin's return on day t+k")
a.to_csv(OUT + "/q3_leadlag_published.csv")
b.to_csv(OUT + "/q3_leadlag_available.csv")

# by period: does the same-day / day-before link hold through time, and is there ever a forward link?
print("\nC. Same table for dated-day tone, by period (plain correlation)")
PERIODS = {"P1": ("2019-10-20", "2022-02-28"), "P2": ("2022-03-01", "2024-07-29"), "P3": ("2024-07-30", "2026-12-07")}
rows = {}
for p, (s, e) in PERIODS.items():
    d = pd.DataFrame({"tone": tone_pub, "ret": ret})
    rows[p] = {k: round(d["tone"].loc[s:e].corr(d["ret"].shift(-k).loc[s:e]), 3) for k in range(-5, 6)}
print(pd.DataFrame(rows).T.to_string())

# how much of the tone is explained by past and present price moves?
print("\nD. How much of the tone do price moves explain? (R^2 of a straight-line fit, %)")
import numpy.linalg as la


def r2(y, X):
    d = pd.concat([y, X], axis=1).dropna()
    Y, Z = d.iloc[:, 0].values, np.c_[np.ones(len(d)), d.iloc[:, 1:].values]
    beta = la.lstsq(Z, Y, rcond=None)[0]
    return 100 * (1 - ((Y - Z @ beta) ** 2).sum() / ((Y - Y.mean()) ** 2).sum()), len(d)


past = pd.DataFrame({f"ret t-{k}": ret.shift(k) for k in range(0, 6)})
future = pd.DataFrame({f"ret t+{k}": ret.shift(-k) for k in range(1, 6)})
for name, t in [("dated-day tone", tone_pub), ("tone the model saw", tone_avail)]:
    t = t.loc[START:END]
    print(f"  {name}: explained by returns of days t-5..t: {r2(t, past.loc[START:END])[0]:.1f}% | "
          f"by returns of days t+1..t+5: {r2(t, future.loc[START:END])[0]:.1f}%")

close = btc["Close"]
tone7 = events["News_tone7"].loc[START:END]
past7 = 100 * np.log(close / close.shift(7))
past8_1 = 100 * np.log(close.shift(1) / close.shift(8))        # the 7 days the delayed headlines are really about
fwd5 = 100 * np.log(close.shift(-5) / close)
print("\nE. The model's input News_tone7 (7-day tone, delayed) against price moves")
for name, s in [("Bitcoin's return over the SAME past 7 days (t-7..t)", past7), ("return over t-8..t-1 (the days the headlines are dated)", past8_1),
                ("return over the NEXT 5 days", fwd5), ("RSI_14 today", everything["RSI_14"]), ("Spring_Stretch today", everything["Spring_Stretch"]),
                ("Velocity_log today", everything["Velocity_log"])]:
    pair = pd.DataFrame({"x": tone7, "y": s}).loc[START:END].dropna()
    idx = bootstrap_indices(len(pair), np.random.default_rng(BOOT_SEED))
    x, y = pair.x.values, pair.y.values
    X, Y = x[idx] - x[idx].mean(axis=1, keepdims=True), y[idx] - y[idx].mean(axis=1, keepdims=True)
    rb = (X * Y).sum(axis=1) / np.sqrt((X ** 2).sum(axis=1) * (Y ** 2).sum(axis=1))
    print(f"  corr with {name}: {pair.x.corr(pair.y):+.3f}  (95% range {np.percentile(rb, 2.5):+.2f} to {np.percentile(rb, 97.5):+.2f})")

# F. cost of the delay: next-day and next-5-day link for the delayed tone vs a tone with no delay
print("\nF. What the one-day delay costs: link with FUTURE moves, delayed vs not delayed")
count_pub = heads.groupby("published_day")["score"].count().reindex(btc.index).fillna(0.0)
sum_pub = heads.groupby("published_day")["score"].sum().reindex(btc.index).fillna(0.0)
tone7_nodelay = sum_pub.rolling(7).sum() / count_pub.rolling(7).sum().where(lambda v: v > 0)
rows = {}
for name, t in [("1-day tone, delayed (as used)", tone_avail), ("1-day tone, no delay (unsafe)", tone_pub),
                ("7-day tone, delayed (as used) = News_tone7", events["News_tone7"]), ("7-day tone, no delay (unsafe)", tone7_nodelay)]:
    d = pd.DataFrame({"t": t, "next1": ret.shift(-1), "fwd5": fwd5, "rise": (LABEL == 1).astype(float).where(LABEL.notna()),
                      "fall": (LABEL == -1).astype(float).where(LABEL.notna())}).loc[START:END].dropna()
    rows[name] = {"corr with next-day return": round(d.t.corr(d.next1), 3), "corr with next-5-day return": round(d.t.corr(d.fwd5), 3),
                  "corr with 'big rise' label": round(d.t.corr(d.rise), 3), "corr with 'big fall' label": round(d.t.corr(d.fall), 3), "days": len(d)}
print(pd.DataFrame(rows).T.to_string())
print("\ncorr between delayed and not-delayed 7-day tone: %.3f" % events["News_tone7"].loc[START:END].corr(tone7_nodelay.loc[START:END]))
print("lag-1 autocorrelation of 1-day dated tone: %.3f ; of News_tone7: %.3f" % (tone_pub.loc[START:END].autocorr(1), tone7.autocorr(1)))

# G. by period, with ranges: the day-after link for dated tone (k=+1, may be a time-zone overlap) and the link the model could use (k=+2 dated = k=+1 delayed)
print("\nG. By period, with block-bootstrap 95% ranges")
rows = {}
for p, (s, e) in PERIODS.items():
    for label_, tone_, k in [("dated tone vs return t-1", tone_pub, -1), ("dated tone vs return same day", tone_pub, 0),
                             ("dated tone vs return t+1 (not usable: overlap/unsafe)", tone_pub, 1),
                             ("delayed tone (as used) vs return t+1 (usable)", tone_avail, 1)]:
        pair = pd.DataFrame({"x": tone_, "y": ret.shift(-k)}).loc[s:e].dropna()
        idx = bootstrap_indices(len(pair), np.random.default_rng(BOOT_SEED))
        x, y = pair.x.values, pair.y.values
        X, Y = x[idx] - x[idx].mean(axis=1, keepdims=True), y[idx] - y[idx].mean(axis=1, keepdims=True)
        rb = (X * Y).sum(axis=1) / np.sqrt((X ** 2).sum(axis=1) * (Y ** 2).sum(axis=1))
        rows[(label_, p)] = {"corr": round(pair.x.corr(pair.y), 3), "95% range": f"{np.percentile(rb, 2.5):+.2f} to {np.percentile(rb, 97.5):+.2f}", "days": len(pair)}
print(pd.DataFrame(rows).T.to_string())

# H. timing of the headlines that DO carry an exact time: which hour (UTC) are they published?
timed = heads[~heads.date_only]
print(f"\nH. Headlines with an exact time: {len(timed)} of {len(heads)} ({100 * len(timed) / len(heads):.1f}%); by year:")
print((100 * (~heads.date_only).groupby(heads.available_day.dt.year).mean()).round(1).to_string())
