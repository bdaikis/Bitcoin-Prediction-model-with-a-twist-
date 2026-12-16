# Q6 (exploratory): data-quality limits of the news input that could hide a real effect.
exec(open("scripts/news_diagnosis/common.py").read())

heads = pd.read_csv("data/news/google_news_bitcoin_headlines_scored.csv.gz", parse_dates=["available_day"])
heads["year"] = heads.available_day.dt.year
print("headlines:", len(heads), "| date-only: %.1f%%" % (100 * heads.date_only.mean()))

# A. how many headlines, by year, and how spread the scores are
by_year = heads.groupby("year").agg(headlines=("score", "size"), mean_score=("score", "mean"), sd_score=("score", "std"),
                                    near_neutral_pct=("score", lambda s: 100 * (s.abs() < 0.2).mean()),
                                    sources=("source", "nunique"))
days = news["n"].groupby(news.index.year).agg(["size", "mean", "median", "min"])
by_year["headlines per day (mean)"] = days["mean"]
by_year["headlines per day (median)"] = days["median"]
by_year["fewest in a day"] = days["min"]
print("\nA. BY YEAR")
print(by_year.round(3).to_string())
print("overall: mean score %.3f, SD of one headline's score %.3f, near neutral (|score| < 0.2) %.1f%%"
      % (heads.score.mean(), heads.score.std(), 100 * (heads.score.abs() < 0.2).mean()))

# B. is the daily tone noisier when there are few headlines?
daily = pd.DataFrame({"n": news["n"], "tone": news["score_sum"] / news["n"]}).loc["2019-10-20":"2026-12-07"].dropna()
daily["bin"] = pd.cut(daily["n"], [0, 5, 10, 20, 40, 1000], labels=["1-5", "6-10", "11-20", "21-40", "41+"])
sd_one = heads.score.std()
g = daily.groupby("bin", observed=True)
tab = pd.DataFrame({"days": g.size(), "avg headlines": g["n"].mean(), "SD of daily tone": g["tone"].std(),
                    "SD expected from sampling noise alone (SD of one headline / sqrt n)": sd_one / np.sqrt(g["n"].mean())})
print("\nB. DAILY TONE BY NUMBER OF HEADLINES THAT DAY")
print(tab.round(3).to_string())

# C. the model's input News_tone7: how much of its spread is sampling noise, by year?
count7 = news["n"].reindex(btc.index).fillna(0).rolling(7).sum()
tone7 = events["News_tone7"]
rows = {}
for y in range(2019, 2027):
    t = tone7.loc[f"{y}"].loc["2019-10-20":]
    c = count7.loc[t.index]
    noise_sd = (sd_one / np.sqrt(c)).mean()
    rows[y] = {"headlines in the 7-day window (mean)": c.mean(), "mean of News_tone7": t.mean(), "SD of News_tone7": t.std(),
               "sampling-noise SD of a 7-day average": noise_sd, "noise variance as % of the input's variance": 100 * noise_sd ** 2 / t.var()}
print("\nC. News_tone7 BY YEAR: spread of the input vs its sampling noise")
print(pd.DataFrame(rows).T.round(3).to_string())
whole = tone7.loc["2019-10-20":"2026-12-07"]
print("whole period: mean %.3f, SD %.3f" % (whole.mean(), whole.std()))

# D. split-half reliability: split each day's headlines into two random halves; do the two halves agree on the 7-day tone?
rng = np.random.default_rng(0)
heads["half"] = rng.integers(0, 2, len(heads))
halves = {}
for h in [0, 1]:
    part = heads[heads.half == h].groupby("available_day")["score"].agg(["sum", "count"]).reindex(btc.index).fillna(0.0)
    halves[h] = part["sum"].rolling(7).sum() / part["count"].rolling(7).sum().where(lambda v: v > 0)
both = pd.DataFrame(halves).loc["2019-10-20":"2026-12-07"].dropna()
print("\nD. SPLIT-HALF CHECK of the 7-day tone (two random halves of the headlines); correlation between the halves, by year")
for y in range(2019, 2027):
    b = both.loc[f"{y}"]
    r = b[0].corr(b[1])
    print(f"  {y}: corr {r:.2f}  -> reliability of the full 7-day tone (Spearman-Brown) {2 * r / (1 + r):.2f}")
r = both[0].corr(both[1])
print(f"  all years: corr {r:.2f} -> reliability {2 * r / (1 + r):.2f}")

# E. how many headlines are about Bitcoin's price, and how many do not name Bitcoin at all?
title = heads.title.fillna("").str.lower()
names_btc = title.str.contains(r"bitcoin|btc")
price_words = title.str.contains(r"price|surge|soar|rall|jump|rise|rises|climb|gain|high|record|plunge|crash|fall|falls|drop|slump|sink|tumble|dip|sell-off|selloff|low|\$[0-9]")
heads["names_btc"], heads["price_words"] = names_btc, price_words
print("\nE. WHAT THE HEADLINES ARE ABOUT (simple word search in the title)")
print("title names bitcoin/btc: %.1f%% ; title has a price-move word or a dollar figure: %.1f%%" % (100 * names_btc.mean(), 100 * price_words.mean()))
print(heads.groupby("year")[["names_btc", "price_words"]].mean().mul(100).round(1).to_string())
print("mean |score| when the title has a price word: %.3f ; when it has none: %.3f" % (heads.score[price_words].abs().mean(), heads.score[~price_words].abs().mean()))
print("share of the total |score| that comes from price-word headlines: %.1f%%" % (100 * heads.score[price_words].abs().sum() / heads.score.abs().sum()))
print("\ntop 15 sources (% of headlines):")
print((100 * heads.source.value_counts(normalize=True).head(15)).round(1).to_string())
print("\n12 random headlines with their scores:")
print(heads.sample(12, random_state=1)[["available_day", "score", "title"]].to_string(index=False))
print("\n8 random headlines that do NOT name bitcoin/btc:")
print(heads[~names_btc].sample(8, random_state=1)[["available_day", "score", "title"]].to_string(index=False))

# F. tone built only from headlines WITHOUT price words: does it still follow the price, and does it lead?
ret = 100 * np.log(btc["Close"]).diff()
heads["published_day"] = heads["available_day"] - pd.to_timedelta(heads["date_only"].astype(int), unit="D")
print("\nF. LEAD-LAG for tone from price-word headlines vs the rest (dated-day tone; plain correlation with the return on day t+k)")
rows = {}
for name, mask in [("price-word headlines", price_words), ("other headlines", ~price_words)]:
    g = heads[mask].groupby("published_day")["score"]
    tone = (g.sum() / g.count()).reindex(btc.index)
    rows[name] = {k: round(tone.loc["2019-10-20":"2026-12-07"].corr(ret.shift(-k).loc["2019-10-20":"2026-12-07"]), 3) for k in [-2, -1, 0, 1, 2]}
print(pd.DataFrame(rows).T.to_string())

# G. the news input is not the same instrument through time
print("\nG. THE SAME CUT-OFF MEANS DIFFERENT THINGS IN DIFFERENT YEARS: share of days with News_tone7 below the 2019-2021 lower-third cut")
early = tone7.loc["2019-10-20":"2021-12-31"]
cut_lo, cut_hi = early.quantile([1 / 3, 2 / 3])
print(f"cuts learned on 2019-10-20..2021-12-31: lower third below {cut_lo:.3f}, upper third above {cut_hi:.3f}")
for y in range(2020, 2027):
    t = tone7.loc[f"{y}"]
    print(f"  {y}: below lower cut {100 * (t < cut_lo).mean():.0f}% of days, above upper cut {100 * (t > cut_hi).mean():.0f}% of days")
