# Q3b (exploratory, diagnosis only): what does the one-day safety delay on the news cost the model?
# Rebuild the two news inputs from each headline's own dated day (NOT safe as a real feature: a date-only headline may
# have appeared after the day's close) and refit Model A3. If even this optimistic version is no better, the delay is not the reason.
import sys
import time
src = open("scripts/news_diagnosis/q5_refit_controls.py").read()
sys.argv = [sys.argv[0]]
exec(src.split("lab = LABEL.loc[P.index]")[0])
lab = LABEL.loc[P.index]

heads = pd.read_csv("data/news/google_news_bitcoin_headlines_scored.csv.gz", parse_dates=["available_day"])
heads["published_day"] = heads["available_day"] - pd.to_timedelta(heads["date_only"].astype(int), unit="D")
g = heads.groupby("published_day")["score"]
count = g.count().reindex(btc.index).fillna(0.0)
total = g.sum().reindex(btc.index).fillna(0.0)


def tone(days):
    headlines = count.rolling(days).sum()
    return total.rolling(days).sum() / headlines.where(headlines > 0)


P["News_tone7_nodelay"] = tone(7).reindex(P.index).fillna(0.0)
P["News_tone_chg_nodelay"] = (tone(3) - tone(30)).reindex(P.index).fillna(0.0)
print("corr of delayed and not-delayed inputs: tone7 %.3f, tone_chg %.3f"
      % (P.News_tone7.corr(P.News_tone7_nodelay), P.News_tone_chg.corr(P.News_tone_chg_nodelay)))
swap = {"News_tone7": "News_tone7_nodelay", "News_tone_chg": "News_tone_chg_nodelay"}
VARIANTS = {"A3 (news one day late, as used)": INPUTS_A2 + EVENT_INPUTS,
            "A3 with news NOT delayed (unsafe)": INPUTS_A2 + [swap.get(c, c) for c in EVENT_INPUTS],
            "A2 + sentiment (as used)": INPUTS_A2 + SENTIMENT_INPUTS,
            "A2 + sentiment, news NOT delayed (unsafe)": INPUTS_A2 + [swap.get(c, c) for c in SENTIMENT_INPUTS]}


def money(pred, a, b):
    return measures(strategy_returns(pred.reindex(btc.index).clip(lower=0), btc, a, b)[0])["$1 became"]


rows = []
for seed in [42, 1]:
    for name, features in VARIANTS.items():
        t0 = time.time()
        pred = pd.Series(0, index=test_days)
        for start in quarter_starts:
            end = min(start + RETRAIN_EVERY, n)
            train, test = P.iloc[:start - GAP], P.iloc[start:end]
            forest = RandomForestClassifier(**FOREST, random_state=seed, class_weight="balanced", n_jobs=N_JOBS)
            forest.fit(train[features], lab.loc[train.index])
            pred.loc[test.index] = forest.predict(test[features])
        row = {"model": name, "seed": seed}
        for block, (a, b) in BLOCKS.items():
            t = truth.loc[a:b]
            s = scores(pred.loc[t.index], t)
            row[f"{block}: balanced accuracy %"] = s["balanced accuracy %"]
            row[f"{block}: big rise precision %"] = s["big rise: precision %"]
            row[f"{block}: big rise recall %"] = s["big rise: recall %"]
            row[f"{block}: $1 became"] = money(pred, a, b)
        rows.append(row)
        print(f"seed {seed} | {name}: whole BA {row['whole: balanced accuracy %']:.2f}, fair {row['fair days: balanced accuracy %']:.2f}, "
              f"$ {row['whole: $1 became']:.2f} | {time.time() - t0:.0f} s", flush=True)
out = pd.DataFrame(rows)
out.to_csv(OUT + "/q3b_no_delay_refit.csv", index=False)
print(out.groupby("model").mean(numeric_only=True).drop(columns="seed").round(2).T.to_string())
