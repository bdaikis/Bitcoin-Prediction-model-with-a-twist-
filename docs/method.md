# How the models work

Models A and B are Random Forest classifiers. Each looks at today's indicators and predicts whether Bitcoin will make a big move up, a big move down, or neither over the next 5 days. Model A also gets three physics inputs; Model B doesn't. Comparing them shows whether the physics helps. *Last updated: 18 Dec 2026.*

The code is in `notebooks/model_A_vs_B.ipynb`. The exact settings of the official run are in `results/run_notes.txt`. Terms are defined in [glossary.md](glossary.md).

## The pipeline at a glance

```mermaid
flowchart LR
    D["data/btc_daily.csv<br/>2,557 days of BTC-USD"] --> F["Inputs<br/>RSI, MACD, physics"]
    D --> L["Label<br/>big move in 5 days?"]
    F --> S["Split by date<br/>first 70% train, last 30% test"]
    L --> S
    S --> M["Random Forest<br/>A: 7 inputs · B: 4 inputs"]
    M --> P["predictions_A.csv<br/>predictions_B.csv"]
    P --> T1["ML testing<br/>precision, recall, backtest"]
    P --> T2["Hypothesis testing<br/>random traders"]
    T1 --> R["Slides"]
    T2 --> R
```

## 1. Data

- **What:** Bitcoin in US dollars (`BTC-USD`), one row per day, with Open, High, Low, Close and Volume.
- **Where from:** Yahoo Finance, through the `yfinance` library. Yahoo takes Bitcoin's price from CoinMarketCap, an average across many exchanges.
- **Dates:** 1 Sep 2019 to 31 Aug 2026. That's 2,557 days, none missing. These are Dr. Raif's dates.
- **Downloaded once,** on 30 Nov by `notebooks/00_get_data.ipynb`, and saved as `data/btc_daily.csv`. Every model notebook loads this file, so every run uses identical numbers. **Nobody re-downloads.**

## 2. The inputs (features)

| Input | How it's calculated | Units | What it measures | Model A | Model B |
| --- | --- | --- | --- | --- | --- |
| `RSI_14` | Relative Strength Index over 14 days | none (0–100) | Momentum: recent gains against recent losses. Above 70 is called "overbought", below 30 "oversold" | Yes | Yes |
| `MACD_12_26_9` | 12-day average of the price minus 26-day average (exponential averages) | $ | Trend: a fast average against a slow one | Yes | Yes |
| `MACDs_12_26_9` | 9-day average of the MACD (the "signal line") | $ | A smoothed MACD | Yes | Yes |
| `MACDh_12_26_9` | MACD minus its signal line (the "histogram") | $ | Whether the trend is speeding up or slowing down | Yes | Yes |
| `Velocity` | `Close.diff(4)`: today's close minus the close 4 days ago | $ per 4 days | **Physics:** first derivative of price, v ≈ Δx/Δt | Yes | No |
| `Acceleration` | `Velocity.diff(4)`: today's velocity minus velocity 4 days ago | $ per (4 days)² | **Physics:** second derivative, a ≈ Δv/Δt | Yes | No |
| `Spring_Stretch` | `(Close − SMA_25) / SMA_25`: how far the price is from its 25-day average, as a fraction | none | **Physics:** Hooke's law displacement x from equilibrium. A spring pulls back with F = −kx; the idea is that prices stretched far from their average tend to snap back | Yes | No |

**Calculated but not inputs:**

- `SMA_25` feeds the spring stretch.
- `ATRr_14` (the 14-day Average True Range) feeds the label.
- `SMA_50` and `ATRr_20` are calculated by Dr. Raif's code but aren't inputs. `SMA_50` still matters: the notebook drops every row with a blank in any column, so its 50-day warm-up sets the first usable day (20 Oct 2019).

**In physics terms:** with Δt = 4 days, Velocity is a discrete first difference and Acceleration a discrete second difference:

```math
v_t = x_t - x_{t-4}, \qquad a_t = v_t - v_{t-4} = x_t - 2x_{t-4} + x_{t-8}
```

Here x is the closing price and t counts days.

**Units matter.** Velocity, Acceleration and MACD are in dollars, so a $500 move means something very different at $5,000 and at $100,000. Only RSI and Spring_Stretch are unit-free. This is a stated limitation (see [failures.md](failures.md)).

## 3. The label: what counts as a swing point

For each day, look at the close **5 days later** and compare it with today's close, plus or minus 1.5 × ATR(14):

| Label | Rule | Meaning |
| --- | --- | --- |
| **+1, strong buy** | Close in 5 days > today's Close + 1.5 × ATR(14) | A big rise is coming |
| **−1, strong sell** | Close in 5 days < today's Close − 1.5 × ATR(14) | A big fall is coming |
| **0, hold** | Anything in between | No big move: noise |

- **The label uses future prices on purpose.** It's the answer the model is trying to predict. The inputs must never use future prices.
- **Why 1.5 × ATR:** it was Dr. Raif's choice. The experiments show it is about one standard deviation of a 5-day random walk, and that tuning doesn't find a clearly better value (see [results.md](results.md)).
- **How often each label happens:** in the test period, 14% sell, 72% hold, 14% buy. These **base rates** are what any score must beat.

## 4. Training and test periods

- After dropping the early days (while the indicators warm up, `SMA_50` being the slowest) and the last 5 days (which have no 5-day-ahead price), **2,503 days** remain.
- **Training:** the first 70%, from 20 Oct 2019 to 5 Aug 2024 (1,752 days).
- **Test:** the last 30%, from 6 Aug 2024 to 26 Aug 2026 (751 days). The models never see these days while learning.
- **Split by date, never shuffled.** Shuffling would let the model learn from days *after* the ones it's tested on, which is impossible in real trading.

## 5. The classifier

Both models use the same settings, from Dr. Raif's notebook:

```python
RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, class_weight='balanced')
```

- **Random Forest:** 100 decision trees, each a flowchart of yes/no questions about the inputs ("Is RSI above 68?"). Each tree learns from a random sample of the training days and considers a random few inputs at each question. The forest then combines the trees' answers (it averages their probabilities for each label) and picks the most likely label.
- **`max_depth=5`:** each tree asks at most 5 questions in a row, which limits how much it can memorise.
- **`random_state=42`:** fixes the randomness, so every run gives identical results.
- **`class_weight='balanced'`:** "hold" is 68.5% of training days (72% of test days). Without balancing, the model could say "hold" every day and look about 70% accurate. Balancing makes mistakes on the rarer buy and sell days count for more.

**Model B is an ablation:** the same model with one part removed (the three physics inputs). Everything else is identical, so a difference in results is caused by removing the physics inputs. The notebook proves the two are set up identically: it runs both models through one shared function, and that function reproduces Model A's predictions on 751 of 751 test days. Whether a small difference is more than luck needs a test (moved to after the pitch).

## 6. How the predictions are judged

The two testing teams judge the models (see [people.md](people.md)). The rules below were set on 2 Dec ([decisions.md](decisions.md)).

**Precision and recall** (ML testing), for buy and for sell separately:

- **Precision:** when the model says buy, how often was it really a buy day? Compare it with the base rate (14%). That's what you'd get by guessing.
- **Recall:** of all the real buy days, how many did the model catch?

**Backtest** (ML testing): start with $1 on 6 Aug 2024.

- A **buy** signal means own Bitcoin the next day. **Hold** or **sell** means sit in cash. No short selling, no fees.
- Compare the final value with **buy-and-hold**: buy on day one and never sell.

**Random-trader test** (hypothesis testing): could the result be luck?

- Shuffle the model's signals randomly across the test days 2,000 times (seed 42). Each shuffle is a "random trader" who makes the same number of buys, holds and sells, at random times.
- Backtest every random trader the same way. The score is the % of random traders the real model beats (ends with strictly more money).
- The Task Briefs' bar: **95% or more suggests real skill; the middle of the pack suggests luck.**

**Not used:**

- Dr. Raif's built-in backtest treats a sell as a short sale, which goes against the group's cash rule.
- His cell 6 t-test doesn't test luck (see [failures.md](failures.md)).

## 7. Checks that protect the results

Before trusting Model A, the notebook runs four checks. Each prints OK or PROBLEM.

1. **No look-ahead:** every input is rebuilt with all data after the training period deleted. An input that only uses the past comes out identical. One that peeks at the future would change.
2. **Split by date:** every training day comes before every test day.
3. **Label counts:** the base rates above.
4. **No blanks** reach the model.

For Model B, four fairness checks:

- same days, inputs and labels as Dr. Raif's cell;
- the shared function reproduces Model A exactly;
- B is exactly A minus the three physics inputs;
- the same test days and labels.

All checks passed on 30 Nov and 1 Dec.

## 8. The hand-off files

`results/predictions_A.csv` and `results/predictions_B.csv` hold one row per test day (751 rows):

| Column | Meaning |
| --- | --- |
| `date` | The trading day (6 Aug 2024 to 26 Aug 2026) |
| `close_price` | Bitcoin's closing price that day, in US dollars |
| `actual` | The true label: +1 buy, 0 hold, −1 sell (known only 5 days later) |
| `predicted` | The model's signal: +1, 0 or −1 |

## 9. Software versions (official run)

Python 3.13.18, pandas 3.0.5, numpy 2.2.6, scikit-learn 1.9.1, pandas-ta 0.4.71b0, xgboost 3.4.1 (imported, not used by A or B). The data was downloaded with yfinance 1.8.0. `pandas-ta` needs numpy below 2.3; that's why Colab must restart after the install cell.

## 10. The exploratory notebook (Dr. Raif's suggestions)

`notebooks/experiments_atr_xgboost_indicators.ipynb` is **not** part of Models A or B. It tests Dr. Raif's 3 Dec suggestions with extra safeguards:

- **"Practice exams":** three date-ordered train/test splits *inside* the training period (`TimeSeriesSplit(n_splits=3, gap=5)`). Versions are chosen on these, and the real test period is only used to report. This avoids the look-elsewhere trap.
- **XGBoost fixes:** labels shifted to 0/1/2, and balanced sample weights.
- **A look-ahead check for every indicator** (the same idea as check 1 above).
- **A units test:** prices ×2 and volume ×3. A column that changes has units.

Results are in [results.md](results.md); what went wrong is in [failures.md](failures.md).

## 11. Step 1 for Model A2: measuring Model A with walk-forward tests

`notebooks/step1_walk_forward_model_A.ipynb` (12 Dec, exploratory) keeps Model A's recipe and changes only how it is measured. It is the yardstick suggested for later Model A2 steps ([decisions.md](decisions.md), Open).

- **Only the training period is used** (20 Oct 2019 to 31 Jul 2024; the last 5 days are dropped because their labels use test-period prices). The 2024–2026 test period is kept for one final check.
- **Walk-forward:** train on the first 365 days, predict the next 91, retrain on everything so far, and repeat, leaving out the 5 training days just before each test quarter (their labels would peek into it).
- **Backtest:** as in section 6, plus a 0.1% fee per buy or sell, and a holding period of 1 or 5 days after a buy signal.
- **Two random-trader tests:**
  - **Test 1:** shuffled signals, as in section 6.
  - **Test 2:** shuffled trips. Each random trader makes the model's trips into Bitcoin, with the same lengths, at random times.
- **A simple rule to beat:** own Bitcoin the day after a close above its 50-day average.
- **5 seeds**, reported as the median and the range.

## 12. Step 2 for Model A2: dimensionless inputs

`notebooks/step2_dimensionless_inputs.ipynb` (12 Dec, exploratory) keeps Model A's label and Random Forest, and the measuring from section 11. It tries three changes to the inputs, one at a time:

| Change | New input | Formula | Kept? |
| --- | --- | --- | --- |
| a | `Velocity_log`, `Acceleration_log` | ln(Close ÷ Close 4 days ago) ÷ 4, and its change over 4 days | Yes |
| b | `Spring_Stretch_Z` | (Close − SMA_25) ÷ 25-day standard deviation of Close | No |
| c | MACD columns `_rel` | each MACD column ÷ Close | No |

- **The keep rule,** set before running: a higher median final value over the 5 seeds, and ahead on at least 4 of the 5 seeds.
- **Each new input is checked** for look-ahead (rebuilt without the future, it must not change) and for units (with every price doubled, it must not change).
- **Change c touches MACD,** so it was compared with its own control, B2 (RSI + MACD ÷ price), as well as with Model B.

## 13. Step 3 for Model A2: the label

`notebooks/step3_label.ipynb` (13 Dec, exploratory) starts from step 2's version (section 12). It changes only the label, then the holding period, and keeps the measuring from section 11, with a gap equal to the label's horizon. One function, `make_label`, builds every label tried. With 5 days, k = 1.5 and "end", it gives exactly Model A's label (checked).

| Change | Label or rule | Kept? |
| --- | --- | --- |
| 1 | 7 days ahead, k = 1.5 × √(7/5) ≈ 1.77 (√t keeps the barrier at about one random-walk standard deviation) | No |
| 2 | **First touch (triple-barrier):** walk forward day by day for up to 5 days. +1 if a close goes above today's close + 1.5 × ATR(14) first, −1 if a close goes below today's close − 1.5 × ATR(14) first, 0 if neither | **Yes** |
| 3 | Buy only: +1 for a big rise, 0 for everything else | No |
| 4 | Hold Bitcoin for the label's horizon after a buy, instead of 1 day | No |

The keep rule is the same as step 2's. The final version is compared with a control that has the same label and hold and Model B's inputs.

## 14. Step 4 for Model A2: more history, and settled inputs

`notebooks/step4_more_history.ipynb` (13 Dec, exploratory) uses `data/btc_daily_2014.csv`: Yahoo BTC-USD from 17 Sep 2014, made by `notebooks/00b_get_data_2014.ipynb`, and identical to `data/btc_daily.csv` from 1 Sep 2019.

- **Same test days as step 3,** with the same quarters. Only what each model learns from changes.
- **Settled inputs:** RSI, MACD and ATR are calculated from the 2014 file, so they have settled by the time training starts (20 Oct 2019). Calculated from `btc_daily.csv`, RSI and the MACD columns were still up to 14% to 31% of their typical size off in Oct–Dec 2019 (ATR under 1%).
- **Two changes tried,** with the usual keep rule: learning from Nov 2014 instead of Oct 2019 (dropped), and MACD ÷ price again (dropped).
- **Report only:** the version that learns from 2014 is also walked forward from Jan 2016, to see how it did in the 2017 boom and the 2018 crash. No decision uses those years.

## 15. Step 5 for Model A2: light Random Forest tuning

`notebooks/step5_forest_tuning.ipynb` (13 Dec, exploratory) keeps step 4's inputs, label and measuring, and tries forest settings one at a time:

| Change | Setting | Options | Kept? |
| --- | --- | --- | --- |
| 1 | `n_estimators` (number of trees) | 100 → 500 | **Yes** (kept because it narrows the seed-to-seed spread) |
| 2 | `min_samples_leaf` (fewest days in a final group) | 1 → 10 or 30 | No |
| 3 | `max_features` (inputs each question may choose from) | √7 ≈ 2 → 4 or 7 | No |
| 4 | Confidence threshold: a buy counts only if P(buy) ≥ t | none → 0.40 or 0.50 | No |

For changes 2–4, the option with the best median was compared with the current version using the usual keep rule. The notebook also reports **maximum drawdown** (worst fall from a previous peak) and the **Sharpe ratio** (mean daily return ÷ its standard deviation × √365) for the models and the benchmarks.

## 16. Step 6 for Model A2: challengers

`notebooks/step6_challengers.ipynb` (13 Dec, exploratory) keeps everything from step 5 and swaps only the kind of model:

- **XGBoost, held back:** 300 trees, each 2 questions deep, learning rate 0.05, 80% of days and 80% of inputs per tree, `min_child_weight = 5`. It uses the two fixes from 3 Dec: labels shifted to 0/1/2, and balanced sample weights.
- **Logistic regression:** inputs standardised first (average 0, spread 1), balanced class weights, `C = 1`.

The settings were fixed before running. A challenger would replace the Random Forest only with a higher median and ahead on at least 4 of 5 seeds. Neither did. Each model was also compared with itself without the physics inputs.

## 17. Step 7 for Model A2: new physics inputs

`notebooks/step7_new_physics_inputs.ipynb` (13 Dec, exploratory) keeps everything from step 6 and tries four new inputs, one at a time, with the usual keep rule. All four have no units, and none uses future prices (both checked).

| Change | Input | Formula | Kept? |
| --- | --- | --- | --- |
| 1 | `Spring_Stiffness` (θ) | Fit x(t) ≈ φ·x(t−1) over the last 60 days, where x = `Spring_Stretch`: φ = Σ x(t)x(t−1) ÷ Σ x(t−1)², kept between 0.01 and 0.999. Then θ = −ln φ per day. Half-life = ln 2 / θ | No |
| 2 | `Temperature` | Garman–Klass volatility: square root of the 14-day average of ½[ln(H/L)]² − (2 ln 2 − 1) × [ln(C/O)]² | **Yes** |
| 3 | `Kinetic_Energy` | ½ × `Velocity_log`² | No |
| 4 | `Close_Location` | (Close − Low) ÷ (High − Low); 0.5 if High = Low | No |

**Model A2, final:**

- **Inputs:** RSI, three MACD columns, `Velocity_log`, `Acceleration_log`, `Spring_Stretch`, `Temperature` (from the 2014 file).
- **Label:** first touch, 5 days, ± 1.5 × ATR(14).
- **Model:** Random Forest (500 trees, depth 5, balanced), retrained every 91 days on everything since 20 Oct 2019, with a 5-day gap.
- **Trading:** hold 1 day after a buy.

Its control drops every physics input.

## 18. The final check of Model A2

`notebooks/final_check_model_A2.ipynb` (13 Dec) scores the frozen step-7 recipe **once**, following a plan committed before running (commit `a9c7331`, in [decisions.md](decisions.md)).

- **Data:** `data/btc_daily_2014_to_dec2026.csv` (made by `00c_get_data_to_dec2026.ipynb`), identical to the earlier files up to 31 Aug 2026, plus 103 new days.
- **One walk-forward:** a single continuous run from 19 Oct 2020 to 12 Dec 2026, on the same 91-day grid. First it reproduces step 7 on the 2020–2024 days. Then two stretches are cut out:
  - **(a)** 6 Aug 2024 – 26 Aug 2026;
  - **(b)** 1 Sep – 12 Dec 2026.
- **Compared with:**
  - Model A2's control;
  - Model A (settled inputs, retrained quarterly);
  - Model A as frozen on 8 Dec (stretch (a) only);
  - buy-and-hold;
  - the 50-day trend rule.
- **Five yes/no questions,** fixed in advance: beats buy-and-hold; beats its control on ≥ 4 of 5 seeds; beats Model A on ≥ 4 of 5 seeds; beats the trend rule; beats ≥ 95% of random traders in test 2.

## 19. Steps 8 and 8b: the trend family, futures, and the luck check

`notebooks/step8_trend_family_and_futures.ipynb` and `notebooks/step8b_round2_temperature_on_trend.ipynb` (14 Dec, exploratory). These are rule-based strategies, not machine learning. The plan for each was pushed before it ran ([decisions.md](decisions.md)).

**Positions.** A strategy's position is a number decided at each day's close and held the next day: 1 = all money in the coin, 0 = cash, −1 = a short of the same size.

| Name | Position |
| --- | --- |
| B0 | always 1 (buy-and-hold) |
| B1 | 1 if Close > its 50-day average, else 0 |
| P1 | average of that signal for 20, 50, 100 and 200 days |
| P2 | P1 × min(1, T_typical ÷ T) |
| P3, P4 | 2 × P1 − 1, and the same × min(1, T_typical ÷ T) |
| F1 | +1 if Close > its 50-day average, else −1 |
| P5 (Round 2) | B1 × min(1, T_typical ÷ T) |
| P6 (Round 2) | B1 × min(2, T_typical ÷ T) |

- **T** is the Temperature (14-day Garman–Klass volatility, section 17). **T_typical** is the median of T over all of that coin's earlier days (at least 200).

**Costs and risks modelled:**

- **Fee:** 0.1% of the money per full buy or sell (in proportion for part changes).
- **Shorts** are held as futures: the daily return is −size × the coin's return + size × funding.
  - **Perpetual swaps:** real Binance funding rates, summed per UTC day (2020 – Nov 2026).
  - **CME (Bitcoin only):** a constant 5% a year. This is the long-run average; the daily basis can't be measured from Yahoo data.
- **Liquidation:** a short loses its whole margin if the day's high is 90% or more above the last close. A leveraged long (P6) loses everything if the day's low takes its loss to 90% or more.
- **Leverage (P6 only):** the part of a position above 1 pays the funding rate.

**Where it is tested:**

- **Bitcoin,** in three windows: from Apr 2015 (long-only); from 2020 with real funding; from 2018 with the CME cost model.
- **A 16-coin panel:** ETH, BCH, XRP, DASH, LTC, XMR, NEO, XEM, ETC, QTUM, ZEC, OMG, LSK, ADA, EOS, XLM.
  - **Chosen by rule:** the top 20 by market value on 12 Nov 2017 (CoinMarketCap), minus Bitcoin, Tether, and two coins Yahoo lacks.
  - **Panel result:** the daily average over the 16 coins' strategy returns.
  - **Two windows:** Jun 2018 – Dec 2026 (long-only), and each coin's days with funding data (2020 – Nov 2026).

**What counts as better** (fixed before running), against both B0 and B1:

- **Tier 1:** more final money and a higher Sharpe ratio.
- **Tier 2:** a higher Sharpe ratio and a smaller worst fall, but less money.
- A candidate must pass on the panel.

**The luck check (White's Reality Check).** Several candidates were tried, so the best one may have won by luck.

- **How:** resample the days 5,000 times in blocks (average 20 days). In each resample, measure how big the best candidate's lead would be if the true lead were zero.
- **p-value:** the share of resamples in which that lucky lead is at least as big as the real one.
- **Two versions:** money growth, and the Sharpe ratio.
- **It counts every candidate tried.**
- **Checked on simulated data** where the truth is known: re-run on 18 Dec with saved code (`scripts/check_luck_check_on_simulated_data.py`; numbers in [results.md](results.md)). With no truly better candidate it raised a false alarm (p below 0.05) in 8 of 120 made-up worlds for money and 7 of 120 for the Sharpe ratio; 6 of 120 would be the 5% a sound check gives, and 120 worlds cannot tell these apart. With one clearly better candidate (+50 points a year) it found it in 120 of 120. With a small edge (+10 points a year, a Sharpe lead of 0.25) it missed it in 99 of 120. So it can only detect large edges: a small one looks the same as luck.

**Checks in the notebooks:**

- the code reproduces the known trend-rule and buy-and-hold figures;
- it matches hand-worked examples (long, short, funding, fees, liquidation, leverage);
- positions don't change when later data is removed.

## 20. Paper trading

`notebooks/paper_trading.ipynb` keeps a dated log (`paper_trading/positions_log.csv`) of the positions of B0, B1, P1, P2 and P5 on Bitcoin, from 13 Dec 2026. Until 16 Dec 2026 it also logged the 16 other coins, and Z1 and Z2 (section 22) on those coins. They were retired when the project became Bitcoin-only; their rows stay in the log.

- **The model's predictions (from 16 Dec):** each run also trains Model A2's five forests for the current quarter and logs the day's prediction in `paper_trading/model_predictions_log.csv`: the answer most of the five give (a tie counts as "neither"), the votes, and the two price levels that decide the outcome. The model's paper position is 1 the day after a "big rise" prediction, else 0.
- **Model S1's calls (from 16 Dec):** the notebook also brings Model S1's data up to date from Binance's public files (hourly bars, published daily; funding rates, published once a month), trains its five forests for the current quarter, and logs "swing" when at least 3 of 5 say so (`paper_trading/model_S1_predictions_log.csv`). A day's funding counts only when all three of its payments are in the files. Because of the monthly funding file, the calls arrive about a month late.
- **The one-line rule R1 (from 17 Dec):** each run also logs "swing" when `Heat_5_14` (5-day temperature ÷ 14-day temperature) is above 1, else "no swing", for every day from the close of 15 Dec 2026 (`paper_trading/rule_R1_predictions_log.csv`). It needs only daily prices, so it is logged every day. Its scorecard is `paper_trading/rule_R1_scorecard.csv`.
- **The scorecard** (`paper_trading/model_scorecard.csv`) is rebuilt on every run. A prediction's outcome is the first close beyond either level within 5 days, or "neither" after 5 days.
- **Checks in the notebook:** on the days step 10 already predicted, the forests give exactly the saved answers; wherever the model's own label is known, the scorecard's outcome is the same.
- **Each run** downloads the newest complete days, adds new rows and never rewrites old ones.
- **Its role (from 16 Dec):** a demo, to show people how the model works in real time. It is not used to test or choose models. It still has one useful property: every row is written before its outcome is known.

## 21. Step 9: news, events and the AI feature

`notebooks/00e_get_news_sentiment.ipynb` and `notebooks/step9_events_and_ai.ipynb` (14 Dec, exploratory). The plan was pushed before the run ([decisions.md](decisions.md)).

**From headlines to a number (the "AI feature"):**

1. **Collect.** `scripts/collect_google_news.py` asks Google News for "bitcoin" headlines, one day at a time, from 1 Jul 2019 to 12 Dec 2026. Every date is asked for twice. After removing duplicates there are 44,769 headlines.
2. **Score.** FinBERT, a language model trained on financial news, reads each headline and gives the chances that it is positive, negative or neutral. **Score = chance positive − chance negative** (−1 to +1).
3. **Time it safely.** About 96 in 100 headlines carry only a date (midnight US Pacific time), so they could have appeared after our day's close. They count **one day later**. Headlines with an exact time count on their own UTC day.
4. **Save.** `data/news_sentiment_daily.csv` holds, for each day, the number of headlines and the sum of their scores.

**Why FinBERT and not a chatbot:** it runs on a laptop for free, gives the same answer every time, and has never seen a Bitcoin price chart. A large chatbot may "remember" what happened next, which would be a hidden look-ahead.

**The nine event inputs** (each known by the day's close):

| Group | Input | What it is |
| --- | --- | --- |
| Sentiment | `FNG`, `FNG_chg7` | Crypto Fear & Greed Index (0 to 1), and its change over 7 days |
| | `News_tone7` | average headline score over the last 7 days |
| | `News_tone_chg` | the last 3 days' tone minus the last 30 days' |
| Market mood | `VIX_rel` | the VIX against its 60-day average |
| | `DXY_ret20`, `SPX_ret20` | 20-day log change of the dollar index and of the S&P 500 |
| | `Rate_chg20` | 20-day change of the 10-year US interest rate |
| Calendar | `Event_tomorrow` | 1 if a scheduled Fed interest-rate decision is tomorrow |

- Stock-market series have no weekend values. Each day takes the latest close on or before it.
- US inflation (CPI) release days were planned but couldn't be collected ([failures.md](failures.md)).

**Models.** Model A3 = Model A2 + the nine inputs. The control is Model A2. Both use the final check's recipe (section 18): learn from 20 Oct 2019, retrain every 91 days with a 5-day gap, 5 seeds, hold 1 day after a buy, 0.1% fee, 19 Oct 2020 – 12 Dec 2026.

- **Keep rule (fixed before running):** A3 is better only if its median final money is higher **and** it's ahead on at least 4 of 5 seeds.

**AI filters.** The trend strategy decides how much to hold. The model can only say "not now": if at least 3 of its 5 seeds predict a fall, the strategy is in cash the next day.

| Name | Base strategy | Filter | Tested on |
| --- | --- | --- | --- |
| G0, G1 | P1 (blend) | Model A2, Model A3 | Bitcoin |
| H0, H1 (added after step 8) | B1 (50-day rule) | Model A2, Model A3 | Bitcoin |
| X0, X1 (Round 3) | each coin's B1 | the **Bitcoin** Model A2, Model A3 | 16-coin panel |
| Y0, Y1 (Round 3) | each coin's P5 | the **Bitcoin** Model A2, Model A3 | 16-coin panel |

**The timing control.** A filter spends extra days in cash, and that alone lowers risk. So each filter is compared with 1,000 copies of itself whose sell days are slid to random places on the calendar. A filter whose timing carries information should beat 95% or more of the copies.

**Checks in the notebook:**

- Model A2 reproduces the final check's numbers, seed by seed;
- the event inputs don't change when every source is cut off at 5 Aug 2024;
- FinBERT gives the obvious sign to hand-written test sentences;
- the fast code used for the timing control gives exactly the same daily returns as the main code.

## 22. Step 9b: checking the AI filter, and Round 4

`notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb` (14 Dec, exploratory, added after seeing step 9's results). It reads the model's saved signals, so nothing is retrained.

**Part 1: the split check.** Model A2's recipe was chosen by looking at Bitcoin up to 29 Jul 2024. So a result that uses Model A2 is split into:

- the **design years** (19 Oct 2020 – 29 Jul 2024), and
- the days **after** (30 Jul 2024 – 12 Dec 2026).

Only the days after are a fair test. The timing control (section 21) is run inside each part.

**Part 2: Round 4, a filter with no model.** The plan was pushed before it was run on any day before 19 Oct 2020.

| Name | Position (16 coins only) |
| --- | --- |
| Z1 | the coin's B1, or 0 whenever Bitcoin's close is not above Bitcoin's own 50-day average |
| Z2 | the coin's P5, with the same filter |
| W1 (report only) | 1 whenever Bitcoin is above its 50-day average |

- **The test:** the Tier rule of section 19 against B0 and B1 on the 16-coin panel, on the **unseen block** (10 Jun 2018 – 18 Oct 2020) and on the whole window (10 Jun 2018 – 12 Dec 2026). A candidate must pass on both.
- **Also run:** the timing control (Bitcoin's trend signal slid to random times), a count of coins and years, the luck check over the nine long-only strategies tried on the panel, a 0.25% fee, the filter one day late, and other lengths for Bitcoin's average (20, 100, 200 days).
- **Second calculation:** B1 and Z1 were worked out again with separately written code (plain loops, `scripts/plain_loop_check_round4.py`). The numbers match.

## 23. Step 10: Model A2 on other coins

`notebooks/step10_model_A2_on_other_coins.ipynb` (14 Dec, exploratory). The plan was pushed before the run ([decisions.md](decisions.md)).

- **What is trained:** Model A2's recipe (section 18), unchanged and with no per-coin settings, once for each of 17 coins: Bitcoin and the 16 of the panel. Each coin's model learns only from that coin's own prices. Its **control** is the same recipe without the four physics inputs. 5 seeds each, so 170 models.
- **Saved signals:** training takes 1 to 2 hours, so every model's daily signal is saved in `results/step10_other_coins/model_signals.csv`. The notebook reads that file. It retrains two models to check the file is what the code produces.
- **Two blocks:** the design years (19 Oct 2020 – 29 Jul 2024) and the days after (30 Jul 2024 – 12 Dec 2026). Headline counts come from the days after (section 22 explains why).
- **Measures per coin:** what $1 became for the model, the control, buy-and-hold and the 50-day rule; buy precision against its base rate; the share of 2,000 random traders beaten (section 11).
- **The bar, fixed before running:** 12 or more of the 16 other coins. By coin-flipping that happens about 4% of the time.
- **Coin properties:**
  - *moves with Bitcoin:* the correlation of daily log returns with Bitcoin's;
  - *beta:* covariance with Bitcoin ÷ Bitcoin's variance (the % a coin moves when Bitcoin moves 1%);
  - *fat tails:* the share of days with a log return beyond 3 standard deviations;
  - *spring half-life:* fit x(t+1) = φ · x(t) to the spring stretch; half-life = ln 2 ÷ (−ln φ).
- **Checks in the notebook:** Bitcoin's Model A2 reproduces the final check; Ethereum's two models retrained for seed 42 match the saved signals; all 17 coins have complete inputs on the same days.

## 24. Step 11: scoring the predictions themselves

`notebooks/step11_physics_and_prediction_quality.ipynb` (14 Dec, exploratory). From 14 Dec the project judges the model on prediction first ([decisions.md](decisions.md)). Bitcoin only.

- **What is scored:** each day's prediction (big rise, neither, big fall) against the label, known 5 days later. Model A2 against its control (section 23), 5 seeds each, using the predictions saved in step 10.
- **Recall** for a class: of the days that class really happened, the share the model caught.
- **Precision** for a class: of the days the model said that class, the share it was right. Compare it with the class's base rate.
- **Balanced accuracy, the main measure:** the average of the three recalls. Guessing gives 33.3%, whatever the class sizes.
- **Why not plain accuracy:** about 6 days in 10 are "neither", so always saying "neither" scores about 60% and has learned nothing.
- **The verdict rule (fixed before running),** on the fair days: higher median balanced accuracy, ahead on at least 4 of 5 seeds, and a 95% range for the difference that lies above zero.
- **The 95% range:** resample the days 5,000 times in blocks (average 20 days, because neighbouring days share most of their 5-day label), work out the score each time, and take the middle 95%. The seeds only show the forest's randomness; this shows how much the score depends on which days happened.
- **Checks in the notebook:** the predictions are the same ones step 9 saved; the scoring function matches a 6-day example worked by hand. On made-up random predictions the same code gives 33.3% on average, as it should (four kinds of guessing, 1,000 sets each; re-run on 18 Dec with saved code, `scripts/check_scoring_on_random_predictions.py`).

## 25. Step 12: searching for a better model (Model A4)

`notebooks/step12_better_model_A4.ipynb` (16 Dec, exploratory). The plan was pushed before the run ([decisions.md](decisions.md)). Bitcoin only; models are judged on prediction, as in section 24.

- **Two sets of days.** Models are chosen on the **development days** (walk-forward test days, 3 Apr 2016 – 29 Jul 2024). The finished model is scored once on the **kept-back days** (30 Jul 2024 – 12 Dec 2026).
- **A longer history.** Models learn from 4 Apr 2015, the first day every input has settled, instead of from 20 Oct 2019. Retraining is every 91 days with a 5-day gap, as before.
- **New inputs tried,** all ratios or percentages built from open, high, low, close and volume:

  | Family | Inputs |
  | --- | --- |
  | Heat and squeeze | temperature over 5 days ÷ over 14; over 14 ÷ over 60; the 20-day high-to-low range ÷ ATR(14); the biggest daily move of the last 5 days ÷ temperature |
  | Calendar | day of the week |
  | Volume | ln(volume ÷ its 20-day average); ln(5-day average volume ÷ 60-day average) |
  | Trend state | close ÷ 50-day average − 1; close ÷ 200-day average − 1; 20-day log return; close ÷ 1-year high − 1 |
  | Place in the range | (close − 20-day low) ÷ (20-day high − 20-day low); distance to the 20-day high and low, in ATRs |

- **Two-forest design tried:** one forest predicts "swing or not"; a second, trained on swing days only, predicts "up or down".
- **The search:** the steps are tried in a fixed order. A step is kept only if the median balanced accuracy over 5 seeds rises and it is ahead on at least 4 of 5 seeds, on the development days.
- **The target on the kept-back days** is in [decisions.md](decisions.md): a 95% range above guessing, a 95% range above Model A2, and both precisions above their base rates.
- **Checks in the notebook:** the inputs don't change when later days are removed; Model A4 retrained for one seed matches the saved predictions; a placebo fed random numbers scores about 33%.

## 26. Step 13: new-information inputs and the "swing or not?" question

`notebooks/00f_get_hourly_data.ipynb` and `notebooks/step13_new_information_and_swing.ipynb` (16 Dec, exploratory). The plan was pushed before the run ([decisions.md](decisions.md)). Bitcoin only.

**New data.** Hourly bars for Bitcoin against USDT from Binance's public files, Aug 2017 – Nov 2026: open, high, low, close, volume, buy-side ("taker buy") volume and number of trades. Times are UTC, so a day's 24 bars end when Yahoo's daily bar closes. It is one exchange's price, so only ratios are built from it.

**New inputs,** each known at the day's close:

| Family | Input | How it is worked out |
| --- | --- | --- |
| Hourly shape | `Hour_heat` | the day's volatility from its hourly moves ÷ the 14-day average of the same |
| | `Straightness` | size of the day's net move ÷ the sum of the sizes of its hourly moves (1 = one straight push) |
| | `Late_push` | the last 6 hours' log return ÷ the day's hourly volatility |
| | `Biggest_hour` | the biggest hourly move ÷ the typical hourly move that day |
| Buying pressure | `Buy_share` | buy-side volume ÷ volume, that day |
| | `Buy_share_7` | the same over the last 7 days |
| | `Trade_size` | ln(average trade size ÷ its 20-day median) |
| Funding | `Funding_now` | that day's funding on Bitcoin perpetual swaps, as % a year |
| | `Funding_7` | its 7-day average |
| | `Funding_change` | the 7-day average − the 30-day average |

- A day with fewer than 20 hourly bars takes the previous day's values (11 days: the 10 with fewer than 20 bars, and the file's first day).

**Two questions.** "Which first?" is the usual three-outcome label. "Swing or not?" merges big rise and big fall into one outcome, "swing"; guessing gives 50% balanced accuracy.

**The noise control.** For each family, the starting model is also given the same number of columns of slow random numbers (each day's value is 0.9 × the day before plus a random step), three times. A family is kept only if it beats the starting model on the median and on 4 of 5 seeds, **and** beats all three noise controls.

**Scoring the finished model.** Once, on the kept-back days (30 Jul 2024 – 30 Nov 2026), with 95% ranges from block resampling as in section 24. For "swing or not?" the precision of "swing" calls is compared with the base rate inside each resample.

**Checks in the notebook:** the hourly file's fingerprint; the new inputs don't change when all three data files are cut off at 30 Jun 2022; Model S1 retrained for one seed matches the saved predictions.

## 27. Checking the numbers in the docs (17 Dec)

From 17 Dec every number in a doc must come from code that was run ([decisions.md](decisions.md)). The numbers written before that were audited in two ways. The findings are in [results.md](results.md).

- **A matching script** (`scripts/audit_doc_numbers.py`) reads every number in the docs and looks for it in the saved result files, the notebooks' saved outputs, the data notes and the code. A number counts as confirmed only when it sits in the same row of code output as at least two of its neighbours in the doc.
- **Its control:** made-up numbers, a few steps of the last digit away from each real one, go through the same test. The share of made-up numbers that pass shows how much a pass is worth. For short numbers it is worth almost nothing.
- **Independent readers:** AI sub-agents, each given one part of the docs and the saved outputs, traced each number to its source row and recomputed derived numbers with code.
- **A re-check by code** (`scripts/audit_recheck.py`): every flag was recomputed from the saved files before a doc was changed. Where a number had no saved output, the script re-runs the notebook cells that build the inputs or the daily returns, and nothing else.
- **A second calculation** (`scripts/plain_loop_check_round4.py`): step 9b's trend rule and Bitcoin-trend filter, written again with plain loops.
- **Rounding rule:** round once, from the longest saved value, and write an exact half out in full.
- **Parts of a doc that report on the audit itself** are fenced with two comment lines and are not checked.
- **To run it again:** `python scripts/audit_doc_numbers.py` from the repo's top folder. `to_review.csv` lists the numbers it could not confirm.

## 28. Step 14: the news and event inputs on the "swing or not?" question (18 Dec)

`notebooks/step14_news_on_the_swing_question.ipynb` (exploratory; plan frozen first in [decisions.md](decisions.md); numbers in [results.md](results.md)).

- **The starting model** is Model S1 exactly: its 20 inputs, learning from Feb 2020.
- **Five families,** each added to it on its own: all nine of Model A3's event inputs (section 21); the FinBERT news tone alone; news attention; mood and markets; the Fed calendar.
- **Three inputs are new:**
  - `News_volume`: headlines in the last 3 days ÷ the daily average of the last 30;
  - `Tone_strength`: the size of the 7-day news tone, ignoring its sign;
  - `Event_in_5`: 1 if a scheduled Fed decision falls on any of the next 5 days. The schedule is published months ahead, so this uses nothing from the future.
- **The keep rule** is step 13's (section 26): a higher median than the starting model, ahead on at least 4 of 5 seeds, and above all three noise controls of the same width.
- **Development days only.** The kept-back days were to be opened only if a family was kept. None was.
- **Checks in the notebook:** no blank values in the inputs; the inputs before 30 Jun 2022 do not change when later data is removed; the starting model's predictions equal Model S1's saved ones on every development day; one family trained again gives exactly its saved score.

## 29. Step 15: the number of inputs a tree is offered (18 Dec)

`notebooks/step15_inputs_offered_per_question.ipynb` (exploratory; plan frozen first in [decisions.md](decisions.md); numbers in [results.md](results.md)).

- **The dial.** At each yes/no question a tree is offered a random few of the inputs and picks the best of those. The standard number is the whole-number part of the square root of the input count: 4 of Model S1's 20. This step also tries half of the inputs, and all of them.
- **What is compared,** at each setting: Model S1; a copy with the nine event inputs; three copies with nine columns of slow random numbers.
- **Nothing else changes:** the same trees, depth, seeds, retraining and development days as step 14.
- **The rules** for "better" are the usual ones: a higher median and ahead on at least 4 of 5 seeds; the news copy must also be above all three random-column copies.
- **Dilution test.** If extra columns hurt only by crowding out useful inputs, the gap to Model S1 should shrink as more inputs are offered.
- **Checks in the notebook:** the standard setting reproduces step 14's scores exactly; one run trained again gives exactly its saved score.

## 30. Step 16: the range of the noise control (18 Dec)

`notebooks/step16_noise_range_for_model_S1.ipynb` (exploratory; plan frozen first in [decisions.md](decisions.md); numbers in [results.md](results.md)).

- **Why:** steps 13 to 15 used three sets of random columns as the noise control. Three cannot show how widely random columns scatter.
- **What is run:** Model S1 plus random columns, 30 sets of each kind and width, 5 seeds each, on the development days.
- **Two kinds of random column.** *Slow:* each day is 0.9 × the day before plus a fresh random step (the kind used before). *Very slow:* 0.96 × the day before, which changes about as slowly as the news tone, the fear index and the market inputs do.
- **The rule:** a family from step 14 is "worse than random columns" if at most 1 of the 30 sets scores below it, and "better" if at most 1 scores above it. Families with 6 or 9 inputs must get the same verdict against both kinds.
- **Checks in the notebook:** sets 1 to 3 of the slow kind reproduce step 14's noise controls exactly; one set trained again gives exactly its saved score.
- **Note for later steps:** a noise control should have enough sets to show its own spread, and should be about as slow as the inputs it stands in for.

## 31. Step 17: other models' inputs, trained exactly like Model A (18 Dec)

`scripts/step17_same_setup_as_model_A.py` (exploratory; plan frozen first in [decisions.md](decisions.md); numbers in [results.md](results.md)).

- **Why:** Models A2 and A4 were trained and scored differently from Model A (another label, retraining every 91 days, other test days), so their scores could not be compared fairly with Model A's.
- **What is kept from Model A:** the data file `data/btc_daily.csv`, the label (the close 5 days later beyond ± 1.5 × ATR(14)), the 70 / 30 split by date (1,752 training days, 751 test days), one training run, and the forest (100 trees, depth 5, balanced).
- **What changes:** only the inputs. Five versions: Model A, Model B, Model A2's inputs, Model A4's inputs, and Model A4's inputs without physics. Every input is worked out from the same file with the same formulas as before.
- **Added after seeing the result:** Model A3's inputs (Model A2's inputs plus the nine event inputs of step 9), so the AI/news model can be compared the same way.
- **Seeds:** 42, 1, 2, 3 and 4 for every version; scores are reported for seed 42 and as the average of the 5.
- **Check in the script:** seed 42 reproduces the frozen Model A and Model B predictions on every test day.
