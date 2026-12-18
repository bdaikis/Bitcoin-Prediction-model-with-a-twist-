# Decisions and open questions

Carried over from the claude.ai project chats (up to 30 Nov 2026). "Decided" means the group or Bhanu settled it; "Open" means it was suggested but not yet adopted.

## Decided

### Scope for the 8 Dec pitch

- Model building starts from Dr. Raif's starter notebook, swapping ETH for Bitcoin.
- Event/news data is deferred until after the presentation.
- Model A changes **only the ticker**. Comments may be corrected to match what the code does; the code itself stays as it is.
- Both models use the notebook's own split: the first 70% of dates for training, the last 30% for testing. (The earlier idea of a 2017–2023 / 2024–2026 split was dropped.)
- The earlier "calculate velocity on log price" step was removed, because it would change Dr. Raif's model.

### Model A and Model B (an ablation study)

- **Model A:** Dr. Raif's notebook on BTC-USD, unchanged. Uses 7 features: RSI_14, the three MACD columns, and the three physics features (velocity, acceleration, spring stretch).
- **Model B:** Model A without the three physics features — 4 features (RSI_14 + three MACD columns). Everything else identical.
- The moving averages and ATR are computed but are not model inputs: SMA_25 feeds the spring stretch, ATR feeds the label.
- Expect a Q&A question: if A wins, is it the physics or just having more inputs?
- **Both models live in one notebook** (`notebooks/model_A_vs_B.ipynb`), not two (30 Nov). It first runs Dr. Raif's main cell on BTC (Model A as received, ticker and data source only), then runs A and B through one shared function that takes the feature list. Model B still *computes* the physics columns but doesn't use them as inputs, so both models keep exactly the same rows.
- **Data loading line**, used by every notebook in place of `yf.download(...)`: `pd.read_csv("data/btc_daily.csv", index_col="Date", parse_dates=True, float_precision="round_trip")`. The last argument reads prices back exactly; pandas' default reader can change the 16th digit.

### Testing scope before 8 Dec (Bhanu, 2 Dec)

Models A and B are learning models, built to understand the method; better models come after the presentation. To avoid confusion, each testing team has two tasks:

- **ML testing (Jonah, Asyraf):** (1) precision and recall for buy and sell, A and B, next to the base rates; (2) a backtest chart of A, B and buy-and-hold ($1, 6 Aug 2024 → 26 Aug 2026) with each final value. Starter: `notebooks/ml_testing.ipynb`.
- **Hypothesis testing (Anis, Nadira):** (1) shuffle Model A's signals 2,000 times (seed 42), backtest each random trader, histogram with Model A marked → "Model A beat X% of random traders"; (2) the same for Model B.
- **Backtest rule, both teams:** a sell signal (−1) means **cash** (sell and sit out), not short. Hold (0) also means out of the market, as in Dr. Raif's position rule; only a buy (+1) puts money in. A signal on day t earns day t+1's return. No trading fee. Slides state that we used cash and why; shorting is a next step.
- **Dropped until after the pitch:** short vs cash comparison, fees, max drawdown, number of trades, win rate, testing whether A's lead over B beats chance, t-tests, random-walk price simulations.

### After the pitch: Model A2 (13 Dec)

- **The group is fine with any changes the model team makes to the model, and will adjust** (13 Dec). The Model A2 plan under Open is therefore being carried out step by step, without asking for approval at each step.
- **What stays frozen:** Model A, Model B, their files in `results/`, and `data/btc_daily.csv` remain the 8 Dec record.
- **Data:** new data goes in **new files**. `data/btc_daily_2014.csv` (Yahoo BTC-USD from 17 Sep 2014) was added on 13 Dec. It is identical to `data/btc_daily.csv` on every shared day.

### Final check of Model A2: plan frozen before running (13 Dec)

Written and committed **before** the new data was downloaded and before Model A2 was scored on any of these days. Recipe as of commit `7858fa0` (step 7).

- **Model A2, frozen:**
  - **Inputs:** RSI_14, MACD_12_26_9, MACDh_12_26_9, MACDs_12_26_9, Velocity_log, Acceleration_log, Spring_Stretch, Temperature (Garman–Klass, 14 days). All are calculated from the full price history since 17 Sep 2014.
  - **Label:** first touch within 5 days, ± 1.5 × ATR(14).
  - **Model:** RandomForestClassifier(n_estimators=500, max_depth=5, min_samples_leaf=1, max_features="sqrt", class_weight="balanced"), seeds 42, 1, 2, 3, 4.
  - **Walk-forward:** learns from 20 Oct 2019. Retrained every 91 days on the same grid as steps 1–7, continued forward, on every day so far minus a 5-day gap.
  - **Trading:** buy = own Bitcoin the next day for 1 day; hold or sell = cash; 0.1% fee per buy or sell.
- **Compared with (all frozen):**
  - Model A2's control (the same without the physics inputs);
  - Model A with settled inputs (Dr. Raif's 100-tree forest and 5-day label, retrained the same way);
  - buy-and-hold;
  - the 50-day trend rule.
  - For stretch (a) only, also Model A as frozen on 8 Dec (`results/predictions_A.csv`, trained once).
- **Two stretches, scored once, reported separately:**
  - **(a)** 6 Aug 2024 – 26 Aug 2026 (Model A's test period, in the existing data). No Model A2 version has been scored here. But this period was used for Model A experiments before 8 Dec, and some ideas behind Model A2 were first seen there. So (a) is not fully clean.
  - **(b)** 1 Sep 2026 to the latest complete daily close, from a **new data file**. It must match `data/btc_daily_2014.csv` exactly on every shared day. Nobody has looked at these days. It is only about 3 months long, so it's noisy.
- **What we report:** what $1 became (median over 5 seeds); random-trader tests 1 and 2 (2,000 traders, seed 42); buy precision against the base rate; max drawdown; Sharpe ratio; days in Bitcoin; year by year; the fee table.
- **The questions, answered yes or no for each stretch:**
  1. Does Model A2 beat buy-and-hold (median $1 became)?
  2. Does it beat its control on at least 4 of 5 seeds (the physics test)?
  3. Does it beat Model A on at least 4 of 5 seeds?
  4. Does it beat the trend rule?
  5. Does it beat at least 95% of random traders in test 2 (the Task Briefs' bar for skill)?
- **Rules:** nothing is changed after seeing the results. Every number is reported, whether good or bad.
- **Done 13 Dec** in `notebooks/final_check_model_A2.ipynb` (numbers in [results.md](results.md)).
  - **Stretch (a): "no" to all five questions.** Model A2 made $1.09; buy-and-hold $1.41, its control $1.13, Model A $1.15, the trend rule $1.58.
  - **Stretch (b): "yes" to 1 and 2, "no" to 3–5.** It mostly stayed in cash during a crash ($0.95 against buy-and-hold's $0.61).
  - **Conclusion:** Model A2's gains on 2020–2024 were mostly overfitting. **Model A2 is not an improvement we can claim.**

### Overnight search for something better: plan frozen before running (14 Dec, 00:57 Kuala Lumpur time, commit `73d251a`)

Written and pushed **before** any candidate below was computed on any data. Asked for by the group on 13 Dec: keep working until something performs at least slightly better than the other methods, test futures (both perpetual swaps and CME), add the news/events/AI feature, and be honest.

**The problem with testing.** Every Bitcoin day up to 12 Dec 2026 has now been looked at, so no clean Bitcoin history is left. This plan handles that in three ways:

1. **A small family of candidates, fixed now,** each with a reason from physics or published research.
2. **Confirmation on 16 other coins** that this project has never touched.
3. **A luck check that counts every candidate tried** (White's Reality Check, below).

The only fully clean test is the future, so the plan ends by starting a paper-trading log.

**Data (all saved as new files; nothing is overwritten):**

- **Bitcoin:** `data/btc_daily_2014_to_dec2026.csv`.
- **16 confirmation coins,** chosen by a rule fixed before looking at their prices. Start from the top 20 by market value on CoinMarketCap's snapshot of 12 Nov 2017, the first weekly snapshot after Yahoo's coin data begins. Take out Bitcoin, the stablecoin Tether, and two coins Yahoo doesn't have for those years (IOTA and HyperCash). That leaves ETH, BCH, XRP, DASH, LTC, XMR, NEO, XEM, ETC, QTUM, ZEC, OMG, LSK, ADA, EOS and XLM. Several of these later collapsed; they stay in, so the list isn't just survivors. Daily data from 9 Nov 2017.
- **Futures costs:** real perpetual-swap funding rates from Binance's public files, and CME Bitcoin futures prices from Yahoo (`BTC=F`).
- **Events and sentiment:** the Crypto Fear & Greed Index, market mood from Yahoo (VIX, US dollar index, S&P 500, 10-year US yield), scheduled Fed decision days and CPI release days from official pages, and Bitcoin news headlines scored by FinBERT (an AI language model trained on financial text). If a source can't be collected, its input is dropped and that is reported.

**Trading rules for every strategy:**

- Decide at the day's close; hold the position the next day.
- Fee: 0.1% of the money for each full buy or sell (in proportion for part changes).
- No leverage: the position is always between −1 and +1.
- A long position is held as the coin itself. A short position is held as a futures short. Its daily return is −(position size) × the coin's return, plus the funding it receives (perpetual swap) or the basis it earns (CME, Bitcoin only).
- If a day's high is 90% or more above the previous close, an open short loses all of its margin (liquidation).

**Baselines:**

- **B0:** buy-and-hold.
- **B1:** the 50-day trend rule (own the coin the day after a close above its 50-day average).

**Stage 1 candidates (the "physics trend family"):**

| Name | Position | Why |
| --- | --- | --- |
| **P1 Blend** | The average of four trend signals: is the close above its 20-, 50-, 100- and 200-day average? (0, ¼, ½, ¾ or 1) | Velocity over several time scales; doesn't depend on one lucky length |
| **P2 Blend + temperature sizing** | P1 × min(1, T_typical ÷ T). T is the 14-day Garman–Klass volatility (Model A2's Temperature). T_typical is the median of T over all of that coin's earlier days (at least 200) | Hold less when the price jiggles hard; published support (volatility-managed portfolios) |
| **P3 Blend long/short** | 2 × P1 − 1 (from −1 to +1) | Earn in downtrends too: the futures question |
| **P4 Blend long/short + temperature sizing** | P3 × min(1, T_typical ÷ T) | Both ideas together |
| **F1 Trend-50 long/short** (reference) | +1 above the 50-day average, −1 below | The direct answer to "what if we short?" |

- Short legs use real perpetual-swap funding, on the days funding data exists. For Bitcoin, the CME cost model is also run.
- Report only, not candidates: everything held on perpetual swaps (the long leg pays funding too), and a 0.25% fee.

**Measures:** what $1 became, Sharpe ratio, worst fall from a peak, share of days in the market, and a year-by-year table.

**What counts as "better" (fixed now):**

- Against **both** baselines (B0 and B1):
  - **Tier 1, clear win:** more final money **and** a higher Sharpe ratio.
  - **Tier 2, risk-adjusted win:** a higher Sharpe ratio **and** a smaller worst fall, but less money.
- Judged separately on (i) Bitcoin and (ii) the **16-coin panel** (each day, the plain average of the 16 coins' strategy returns). A candidate must pass on the **panel** to be called better. Bitcoin is reported too, but it was used to design the candidates.
- **Luck check:** White's Reality Check on daily log-return differences against each baseline, over **all** candidates tried (stationary block bootstrap, average block 20 days, 5,000 resamples, seed 42). Below 5% = "statistically supported". Otherwise the most we can say is "better on paper, not proven".
- Also reported: on how many of the 16 coins, and in how many calendar years, each candidate beats each baseline.

**Stage 2: events and the AI feature (Bitcoin, 19 Oct 2020 – 12 Dec 2026):**

- **Nine event inputs,** each known by the day's close:
  - Fear & Greed level, and its 7-day change;
  - news tone over the last 7 days, and the last 3 days minus the last 30 days (FinBERT score = chance positive − chance negative, averaged over headlines);
  - VIX against its 60-day average;
  - 20-day change in the dollar index, the S&P 500 and the 10-year yield;
  - whether a scheduled Fed decision or CPI release is tomorrow.
- **News timing:** a headline with an exact time counts on its own day (UTC). A headline with only a date counts one day later, so it can't leak the future.
- **Model A3** = Model A2 + the nine event inputs, as one block. The control is Model A2. Same walk-forward as the final check (learn from 20 Oct 2019, retrain every 91 days, 5-day gap, 500 trees, 5 seeds, hold 1 day, 0.1% fee).
- **Keep rule:** A3 is better than A2 if the median final money is higher and it's ahead on at least 4 of 5 seeds, over the whole walk-forward. Stretches are reported separately.
- **AI as a filter on the trend strategy:** G0 = P1, but in cash whenever Model A2 says "sell"; G1 = the same with Model A3. These join the candidate count for the luck check.
- **Sell-signal check:** Model A2's sell precision against its base rate, the average next-day return on sell days, and "Model A2 long/short" as a reference.
- **Exploratory tables** (no claims): next-day return by Fear & Greed bucket, VIX level, event days and news tone.
- Bitcoin 2020–2026 has been looked at before, so Stage 2 can show promise, not proof.

**Stage 3: paper trading.** Freeze the baselines and candidates and start a dated log of their daily positions from 13 Dec 2026. No real money. This is the only fully clean test.

**Rules:**

- Nothing above changes after results are seen.
- Every number is reported, good or bad.
- If a new candidate is added after seeing results, it is labelled "added after seeing results" and joins the luck-check count.

**Stage 1 done (14 Dec, about 01:10 Kuala Lumpur time)** in `notebooks/step8_trend_family_and_futures.ipynb` (numbers in [results.md](results.md)).

- **No candidate passed.** The 50-day trend rule stayed the best method on Bitcoin and on the 16-coin panel. The luck check supports none of the five (p from 0.67 to 0.99 against the trend rule).
- **Shorting made things worse,** badly so on the 16 coins.
- **Temperature sizing** raised the Sharpe ratio and cut the worst fall in all five comparisons, but made less money without leverage in four of the five (all but Panel A).
- **CME basis:** it couldn't be measured day by day from Yahoo's data, so the CME cost model uses a constant 5% a year (0% and 10% as sensitivity).
- **CPI release days:** they couldn't be collected, so the "event tomorrow" input uses Fed decision days only.

**Round 2: added after seeing Stage 1's results (frozen 14 Dec, 01:12 Kuala Lumpur time, commit `7671b2b`, before running).** Everything in Round 2 carries the label "added after seeing results".

- **Why:** temperature sizing helped the blend's risk every time, but the blend was the weaker base. So put it on the stronger base.
- **P5 Trend-50 + temperature sizing:** B1's position × min(1, typical Temperature ÷ Temperature). No leverage.
- **P6 Trend-50 + temperature targeting, up to 2× leverage:** B1's position × min(2, typical Temperature ÷ Temperature).
  - **Why:** it asks whether a risk-adjusted edge can be turned into more money by holding more in calm times.
  - **Cost:** the part above 1 is held as a futures long and pays real funding (CME model: 5% a year).
  - **Liquidation:** if the day's low takes a leveraged position's loss to 90% or more, everything is lost that day.
  - **Where:** only where funding data exists.
- **Report only:** the single trend lengths 20, 100 and 200 days, to see why the blend lost.
- **Judged by** the same measures and the same Tier rule, plus:
  - the luck check over all **seven** candidates tried so far;
  - a Sharpe-ratio version of the luck check (same resamples; the statistic is the best Sharpe lead), because P5 can only win on risk-adjusted terms;
  - consistency: on how many of the 16 coins, in how many years, and in both halves of the period, each one beats B1.
- **Its real test is paper trading** (Stage 3), because the idea came from data it is then scored on.

**Round 2 done (14 Dec)** in `notebooks/step8b_round2_temperature_on_trend.ipynb` (numbers in [results.md](results.md)).

- **P5 passes on the panel as a Tier 2 (risk-adjusted) win:** a higher Sharpe ratio and a smaller worst fall than both baselines on both panels. It makes less money than the trend rule.
- **A control shows what is real.** The smaller worst fall is mechanical: the trend rule at a constant smaller size does even better on that measure. The Sharpe lead (about 0.05 on the panels) does come from the timing of the sizing, and it holds for other Temperature windows (9 of 9 cases).
- **It is not proven.** The Sharpe-ratio luck check over the seven candidates gives p = 0.57 to 0.81 on the panels.
- **P6 (up to 2×) does not pass.** It made more money on Bitcoin, but was worse on the 16 coins, with deeper worst falls everywhere.
- **Status: P5 is "slightly better on paper, risk-adjusted, not proven".** It goes into the paper-trading log.

**Round 3: the AI filter on the 16 coins (frozen 14 Dec, 01:32 Kuala Lumpur time, before Stage 2 was run).**

- **Why:** Stage 2 tests the AI filter on Bitcoin, where every day has been looked at before. The Bitcoin model's "sell" vote is a statement about the whole crypto market, and the 16 coins have never been used with any AI or event filter. So they can check whether the filter helps beyond Bitcoin.
- **Candidates,** for each of the 16 coins (all long-only, so no funding is needed):
  - **X0, X1:** the coin's 50-day trend rule (B1), in cash whenever the **Bitcoin** Model A2 (X0) or Model A3 (X1) votes "sell" (at least 3 of 5 seeds).
  - **Y0, Y1:** the same filters on the coin's P5 position.
- **Window:** the walk-forward days, 19 Oct 2020 – 12 Dec 2026.
- **It runs whatever Stage 2 shows on Bitcoin,** and is reported either way.
- **Judged by** the same Tier rule against B0 and B1 on the 16-coin panel, plus the luck check over every candidate computable on that window.
- **A caution fixed in advance:** the 16 coins move with Bitcoin, so this is a robustness check, not independent proof.

**Two additions before Stage 2 was run (14 Dec, 02:43 Kuala Lumpur time; no Stage 2 result had been seen).**

- **A timing control for every AI filter.** Round 2 showed that a strategy can look safer just by holding less. So each filter is also compared with 1,000 copies of itself whose sell days are slid to random places on the calendar (at least 30 days away, seed 42). The count of sell days and how they clump stay the same; only the timing is broken. A filter whose timing carries information should beat 95% or more of the copies. About 50% means its timing is worth nothing.
- **The headline file uses the full collection.** The collector asks for one day at a time, in three passes. The first plan was to stop after two passes to save time. A check of the saved file showed that two passes cover the dates unevenly (one date in three is asked for twice, the others once). So the run waits for all three passes, where every date is asked for twice.

**Stage 2 and Round 3 were run once (14 Dec, 03:49–04:00 Kuala Lumpur time; the raw output is commit `0b42f27`).** In short: the event inputs made Model A2 worse; the AI filter hurt on Bitcoin; on the 16 coins the Model A2 filter passed the frozen Tier rule over the whole window. The full record is under "Stage 2 and Round 3 done" below.

**Round 4: Bitcoin's own trend as the filter (frozen 14 Dec, 04:05 Kuala Lumpur time, before anything was run on days before 19 Oct 2020).**

- **Where it came from.** A first check split Round 3's result at 29 Jul 2024, the last day used to design Model A2. The Model A2 filter's lead was all in the design years. After them it lost to the plain 50-day rule ($0.88 against $1.27). As a one-line control, the same test was run with **Bitcoin's own 50-day trend** as the filter. The control held on both sides of the split ($3.89 against $2.52 before, $1.38 against $1.27 after; re-run and saved on 17 Dec by `scripts/plain_loop_check_round4.py`).
- **So this round is "added after seeing results".** The candidates below have been seen on 19 Oct 2020 – 12 Dec 2026. Nothing has been looked at before 19 Oct 2020.
- **Candidates,** for each of the 16 coins (all long-only):
  - **Z1:** the coin's 50-day trend rule (B1), in cash whenever Bitcoin's close is not above Bitcoin's own 50-day average.
  - **Z2:** the same filter on the coin's P5 position.
  - **W1** (report only): hold the coin whenever Bitcoin is above its 50-day average, ignoring the coin's own trend.
- **The test:** the same Tier rule against B0 and B1 on the 16-coin panel, on
  - **the unseen block,** 10 Jun 2018 – 18 Oct 2020;
  - the whole panel window, 10 Jun 2018 – 12 Dec 2026.
- **To be called "better on paper", a candidate must pass on both.** If it fails on the unseen block, it is dropped.
- **Also reported:** each calendar year, the count of coins, the timing control (1,000 copies of Bitcoin's trend signal slid to random times), and the luck check over every long-only strategy tried on the panel that can be worked out from 2018 (P1, P2, P5, the three single trend lengths, Z1, Z2, W1 = 9). The AI filters need the model, which starts in Oct 2020, so they are not in this count.
- **Limits fixed in advance:**
  - For Bitcoin itself this filter changes nothing (Z1 on Bitcoin is just B1). It can only say something about trading other coins.
  - The panel has been used several times tonight. Only the 2018–2020 block is new for this rule, and it is short (2.4 years).

**Stage 2 and Round 3 done (14 Dec)** in `notebooks/step9_events_and_ai.ipynb`, checked in `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb` (numbers in [results.md](results.md)).

- **The event inputs are dropped.** Model A3 was behind Model A2 on 5 of 5 seeds ($2.63 against $6.96).
- **The AI filter is dropped on Bitcoin.** It cut the 50-day rule from $14.29 to $6.05, and was behind in every stretch.
- **Shorting on the model's sell signal is not supported.** Sell precision was 16.8%, below the base rate of 17.8%.
- **Nothing beat the 50-day rule on Bitcoin.** Luck check over 14 candidates: p = 0.92.
- **Round 3's pass is not accepted.** On the 16 coins the Model A2 filter (X0) passed the frozen Tier rule over the whole window ($4.98 against $3.22). A split at 29 Jul 2024, the last day used to design Model A2, shows all of the lead is in the design years. After them X0 lost ($0.88 against $1.27) and beat only 32% of its slid copies. **Status: overfitting, dropped.**
- **What was wrong with Round 3's plan:** its window included Model A2's design years. The 16 coins move with Bitcoin, so they were not new information for those years.

**Round 4 done (14 Dec)** in `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb` (numbers in [results.md](results.md)).

- **Z1 and Z2 pass the frozen rule:** Tier 1 on the unseen block (Z1: $2.54 against $1.87 for the 50-day rule) and on the whole window (Z1: $13.73 against $6.08). Z2 made $2.48 and $9.97.
- **Checks that support it:** more money than the coin's own rule on 14 of 16 coins in the unseen block; it beat 98.8% of its slid copies there; it holds with a 0.25% fee and with the filter one day late.
- **Checks that weaken it:** with Bitcoin's 20-day or 200-day average as the filter it did worse than the plain rule. The luck check against the 50-day rule gives p = 0.28 to 0.43.
- **Status: Z1 and Z2 are "better on paper, not proven".** This is the strongest lead so far. It applies to other coins only (on Bitcoin, Z1 is just the 50-day rule). Both go into the paper-trading log from 14 Dec 2026.

### Step 10: Model A2 on other cryptocurrencies (decided 14 Dec; plan frozen before running)

- **Decision (14 Dec):** other coins come into the project as a **comparison**. Run the model on them, to learn about the model and about how cryptocurrencies differ from each other. This answers the open question "do other coins belong in the project?".
- **This is not a search for a winner.** Model A2 failed its final check on Bitcoin, so it is not expected to win elsewhere. The aim is insight.
- **What runs.** The frozen Model A2 recipe, with nothing changed and no per-coin settings, trained separately on each of the 16 coins of the panel and on Bitcoin (17 in all):
  - the same 8 inputs, first-touch label (5 days, ± 1.5 × ATR(14)), 500-tree Random Forest, learning from 20 Oct 2019, retrained every 91 days with a 5-day gap, 5 seeds, hold 1 day after a buy, 0.1% fee;
  - tested on 19 Oct 2020 – 12 Dec 2026;
  - **the control:** the same recipe without the four physics inputs (velocity, acceleration, spring stretch, temperature).
- **Three questions, fixed now:**
  1. **Does the model work on other coins?** For each coin: Model A2 against buy-and-hold and against the 50-day trend rule, buy precision against its base rate, and the random-trader test.
  2. **Do the physics inputs help?** For each coin: Model A2 against its control, with the usual keep rule (higher median money and ahead on at least 4 of 5 seeds).
  3. **How do the coins differ?** A table of each coin's properties: temperature (volatility), how closely it moves with Bitcoin, how often big swings happen, fat tails, and the half-life of its "spring" (how fast the price returns to its 25-day average). Plus which inputs the forest relied on for each coin.
- **The fair block.** Model A2's recipe was chosen by looking at Bitcoin up to 29 Jul 2024, and the coins move with Bitcoin. So every result is split into the design years and the days after. **Headline counts come from the days after (30 Jul 2024 – 12 Dec 2026).**
- **What would count as support (fixed now):** "yes" to question 1 or 2 needs **12 or more of the 16 other coins** in the days after. By coin-flipping, 12 of 16 happens about 4% of the time. The coins move together, so even 12 would be a lead, not proof.
- **Everything is reported,** good or bad. Exploratory, not official.

**Step 10 done (14 Dec)** in `notebooks/step10_model_A2_on_other_coins.ipynb` (numbers in [results.md](results.md)).

- **Question 1, does the model work on other coins: no skill shown.** It beat buy-and-hold on 12 of 16 coins in the days after, which just reaches the bar. But 11 of the 16 fell and the model is mostly in cash. It beat 95% of random traders on 1 coin of 16, and lost to the 50-day trend rule on 9.
- **Question 2, do the physics inputs help: not supported.** They passed the keep rule on 8 of 16 coins (the bar was 12); the control passed on 4.
- **Question 3, how the coins differ:** Bitcoin is the calmest and has the slowest "spring"; the others follow it; most of 2017's top coins lost money.
- **What was wrong with the bar:** "beats buy-and-hold on 12 of 16" is too easy in a falling market. The random-trader test should have been the bar.
- **Status:** Model A2 stays a negative result, now on 17 coins instead of one. The 50-day trend rule stays the baseline.

### The project's question from here on (decided 14 Dec)

- **The question:** how do physics features affect a model that predicts Bitcoin swing points? The model is judged on **how well it predicts**, not on how much money a trading rule makes.
- **Bitcoin only.** No more tests on other coins: they are not this project's task. Steps 8 to 10 stay in the repo as a record of what was tried, and nothing in them is deleted.
- **Profit is now secondary.** The abstract promises signals "judged on profit against buy-and-hold". That work exists (the final check, and steps 1 to 9), so the report keeps it as a short section. It is no longer the main result.
- **What stays the same:** the ablation design (the same model with and without the physics inputs), no look-ahead, walk-forward testing, and plans written down before they are run.
- **Paper trading is Bitcoin-only too (decided 16 Dec).** The log keeps B0, B1, P1, P2 and P5 on Bitcoin. The 16 other coins and the two other-coin rules (Z1, Z2) are retired: no new rows are added for them. Their 192 existing rows stay in the log, unedited.

### Step 11: do the physics inputs change how well the model predicts? (plan frozen before running, 14 Dec)

- **What is compared.** On Bitcoin: Model A2 (8 inputs) against its control (the same recipe without velocity, acceleration, spring stretch and temperature). Their daily predictions already exist from step 10 (5 seeds each, walk-forward, 19 Oct 2020 – 12 Dec 2026). Nothing is retrained and nothing is tuned.
- **What a prediction is scored against:** the label, known 5 days later. Each day is one of three classes: a big rise came first, a big fall came first, or neither.
- **The main measure, fixed now: balanced accuracy.** For each class, the share of its days the model caught (recall); then the average of the three. Guessing gives 33%. It is used because the classes are unequal in size: a model that always says "neither" scores well on plain accuracy and 33% here.
- **Also reported:** precision and recall for "big rise" and for "big fall" against their base rates, how often each model gives each answer, how often the two models agree, and who is right on the days they disagree.
- **The fair block.** Model A2's inputs and label were chosen by looking at Bitcoin up to 29 Jul 2024, and they were chosen because they made more money there. So the design years flatter the physics inputs. **The verdict comes from the days after (30 Jul 2024 – 12 Dec 2026).**
- **The verdict, fixed now.** On the fair days, the physics inputs **improve** prediction only if all three hold:
  - Model A2's median balanced accuracy over the 5 seeds is higher than the control's;
  - it is ahead on at least 4 of 5 seeds;
  - a 95% range for the difference, from resampling the days in blocks 5,000 times (average block 20 days), lies above zero.
  
  If the mirror image holds they **worsen** it. Anything else is **"no measurable effect"**.
- **Exploratory, no claims:** the same scores split by how hot the market was (temperature in thirds).
- **Limits known in advance:** one coin and about 860 fair days, so only a large effect can show. The seeds measure the forest's randomness, not the market's; the resampling is there for that.

**Step 11 done (14 Dec)** in `notebooks/step11_physics_and_prediction_quality.ipynb` (numbers in [results.md](results.md)).

- **Verdict by the frozen rule: the physics inputs improve prediction on the fair days.** Balanced accuracy 33.7% against 29.6%, ahead on 5 of 5 seeds, 95% range of the difference +0.2 to +8.0.
- **It is a narrow pass, and it needs its context.** There is no effect in the design years or over the whole period. And neither model can be told apart from guessing (33.3%): the difference is "at guessing level" against "below it".
- **What the physics inputs clearly do** is change the model's answers: it calls "big fall" much more often.
- **Status:** "the physics inputs affect the model; weak evidence that they help; no evidence that the model predicts swing points". This is the current answer to the project's question.

### The main goal from 16 Dec: the most accurate and precise swing-point model (decided 16 Dec)

- **The goal, until the group says otherwise:** build the most accurate and precise model that predicts Bitcoin's swing points.
- **Paper trading is a demo only.** It shows people how the model works in real time. It is not a test of the model and not a way to choose between models. No real money, as before.
- **What this changes.** On 14 Dec the first question was how physics features affect the model. That comparison stays, because the abstract promises it. But the aim of new work is now the best prediction.
- **Not changed:** Bitcoin only; models are judged on prediction (the label), not on trading profit; no look-ahead; plans are written down before they are run.
- **Where it starts from:** the best model measured so far is Model A2, at 33.7% balanced accuracy on the fair days. Guessing gives 33.3%, so nothing yet predicts swing points better than guessing (numbers in [results.md](results.md)).

### The paper-trading demo logs the model's predictions (decided 16 Dec)

- **What is logged each day:** Model A2's prediction for Bitcoin's next 5 days (big rise, neither, big fall), written at the day's close, before the outcome is known. Later runs mark it right or wrong.
- **Which model:** Model A2 exactly as frozen: the same inputs, label, forest settings and retraining days (every 91 days; the next is 11 Jan 2027). Nothing is tuned for the demo.
- **One answer from five forests:** the answer most of the five seeds give; a tie counts as "neither".
- **A paper position too:** hold Bitcoin the day after a "big rise" prediction, otherwise cash. It is a new entry in the positions log, with its own start date (15 Dec 2026).
- **Start:** the first prediction is for the close of 14 Dec 2026. It was written on 16 Dec, a day late; the log shows this.
- **The five trend rules stay in the demo (decided 16 Dec).** They are logged next to the model for comparison: buy-and-hold, the 50-day rule, the blend, and the two temperature-sized versions.
- **Still a demo.** The scorecard is not used to test or choose models, and Model A2 has not been shown to beat guessing.

### What "accurate" and "precise" mean, and the days kept back (decided 16 Dec)

- **Accurate = balanced accuracy.** For each of the three outcomes (big rise, neither, big fall), the share of its days the model caught; then the average of the three. Guessing gives 33.3%. Plain accuracy is not used: always saying "neither" would score about 60%.
- **Precise = precision of the "big rise" and "big fall" calls,** each next to its base rate (how often that outcome happens anyway).
- **The label does not change:** within 5 days, which comes first, a close above today's close + 1.5 × ATR(14) or a close below today's close − 1.5 × ATR(14). Changing it would change the question.
- **Days kept back: 30 Jul 2024 – 12 Dec 2026.** No new model is chosen, tuned or compared on them. The final model is scored there **once**.
- **Honest limit:** these days are not untouched. Model A2 was scored on them, and we know Bitcoin fell late in 2026. They are the cleanest days available without waiting for new ones.
- **The target, fixed now.** A new model counts as **better** only if, on the kept-back days, all three hold:
  1. its balanced accuracy has a 95% range that lies wholly above 33.3%;
  2. it beats Model A2's balanced accuracy on the same days, with a 95% range for the difference above zero;
  3. its precision for "big rise" and for "big fall" are both above their base rates.

### Step 12: building a better swing-point model (plan frozen before running, 16 Dec)

- **Where models are chosen: the development days.** Walk-forward test days from April 2016 to 29 Jul 2024, with each model learning from 2015 onwards and retrained every 91 days with a 5-day gap. That is about 8 years, twice as long as Model A2's design years, so differences between models are less noisy. Bitcoin only, from `data/btc_daily_2014_to_dec2026.csv`.
- **The idea behind the new inputs.** The label asks two questions at once: *will a big move come?* and *which way?* The first is about volatility, which is known to come in bursts; the second is about direction, where the only thing with evidence so far is the trend. So the inputs are added in two families.
- **The steps, in this fixed order.** Each step is kept only if the median balanced accuracy over 5 seeds rises **and** it is ahead on at least 4 of 5 seeds, on the development days.

  | Step | What is added or changed | The plain idea |
  | --- | --- | --- |
  | 0 | Start: Model A2's 8 inputs, learning from 2015 | More history to learn from |
  | 1 | Heat and squeeze: temperature over 5 days ÷ over 14 days; over 14 ÷ over 60; the 20-day price range in ATRs; the biggest daily move of the last 5 days in units of temperature | Is the market heating up or coiled tight? Big moves follow both |
  | 2 | Day of the week | Bitcoin is calmer at weekends, and the 5-day window covers different weekdays |
  | 3 | Volume: today's volume ÷ its 20-day average; the 5-day average ÷ the 60-day average | Big moves tend to come with heavy trading |
  | 4 | Trend state: close ÷ 50-day average − 1; close ÷ 200-day average − 1; the 20-day log return; the fall from the 1-year high | In an uptrend a rise is more likely to come first |
  | 5 | Place in the recent range: where the close sits between the 20-day low and high; distance to the 20-day high and to the 20-day low, in ATRs | A close near the edge of its range is one push from a breakout |
  | 6 | Two questions, two forests: one predicts "swing or not", the other "up or down" (trained on swing days only) | Answer the easier question separately from the harder one |
  | 7 | A steadier forest: each leaf must hold at least 20 days | Fewer rules built on a handful of days |

- **Everything else stays as in Model A2:** a 500-tree Random Forest, depth 5, balanced class weights, 5 seeds, the same label. No fees or trading are involved: this is about prediction.
- **The result is called Model A4** (A3 was the news model). It is then run on through the kept-back days and scored once, against the target above.
- **The physics comparison, as the abstract promises:** Model A4 is also scored without its physics inputs (velocity, acceleration, spring stretch, temperature, and the heat-and-squeeze inputs if step 1 is kept). This is the one other model scored on the kept-back days.
- **Known in advance:** 8 choices are made on the development days, so Model A4's score there will flatter it. Only the kept-back score counts. One coin and about 860 kept-back days can only show a fairly large improvement.

**Step 12 done (16 Dec)** in `notebooks/step12_better_model_A4.ipynb` (numbers in [results.md](results.md)).

- **Model A4 is not a better model.** It met 0 of the 3 conditions. On the kept-back days it scored 33.9% balanced accuracy against Model A2's 33.7%; guessing gives 33.3%.
- **Only the volume inputs were kept** from the seven steps. Model A4 is Model A2's 8 inputs plus 2 volume inputs, learning from 2015.
- **The model family did beat guessing in the older years** (39.0% for Apr 2016 – Oct 2020, 95% range 35.1% to 42.8%), and has not clearly done so since.
- **The physics inputs again separated "at guessing level" from "below it"** on the kept-back days (+4.3 points, 95% range +1.0 to +7.6).
- **Status:** Model A2 stays the model in the demo. Model A4 is recorded, not adopted. The kept-back days have now been used once for this model family; a second model scored on them is no longer a clean test.

**Step 9 re-read (16 Dec):** a diagnosis of why the news and event inputs did not help is in [why_news_did_not_help.md](why_news_did_not_help.md).

- **The decision stands:** the nine event inputs stay out of the model. Nothing shows that they help.
- **The reason changes.** They lowered the trading result, but prediction quality did not measurably change, and nine columns of slow random noise did the same damage. So the test showed "more slow columns, same data", not "news is harmful".
- **For any future input:** run a noise control next to it.

### Step 13: new information, and a narrower question (decided 16 Dec; plan frozen before running)

- **Decision (16 Dec):** try both directions from the open list: inputs that are not made from daily prices, and the narrower question "is a big move coming, either way?".
- **Two questions, scored separately.**
  - **Which first?** (as before): big rise, big fall or neither. Balanced accuracy over three outcomes; guessing gives 33.3%.
  - **Swing or not?** (new): does a big move come within 5 days, in either direction? It is the same label with rise and fall merged. Balanced accuracy over two outcomes; guessing gives 50%.
- **New data, saved as a new file:** hourly Bitcoin bars with buy-side volume from Binance's public files, Aug 2017 – Nov 2026 (`data/btc_hourly_binance.csv.gz`). Funding rates were already in `data/funding_daily.csv` (from 2020).
- **The families of new inputs.** Each is built from one day's data and known at that day's close.

  | Family | Inputs | The plain idea | Exists from |
  | --- | --- | --- | --- |
  | Hourly shape (4) | today's hourly volatility ÷ its 14-day average; how straight the day's path was (net move ÷ total hourly movement); the last 6 hours' move in units of the day's volatility; the biggest hourly move against the day's typical one | *How* the price moved during the day, which the daily row hides | Oct 2017 |
  | Buying pressure (3) | share of the day's volume bought by takers; the same over 7 days; average trade size against its 20-day median | Who was pushing: buyers or sellers, small or large | Oct 2017 |
  | Funding (3) | today's funding rate; its 7-day average; the 7-day average minus the 30-day average | What futures traders pay to stay long: a measure of crowding | Feb 2020 |
  | Heat and squeeze (4), for "swing or not" only | as in step 12 | Made for exactly this question. It was dropped in step 12 for "which first" and is not retried there | 2015 |

- **The starting model** for both questions is Model A4's 10 inputs with the same forest.
- **Each family is tested on its own** against the starting model, on the same development days (walk-forward test days up to 29 Jul 2024; from Oct 2018 for the hourly families and heat, from 31 Jan 2021 for funding).
- **The keep rule, stricter than before.** A family is kept only if all three hold on the development days:
  1. the median balanced accuracy over 5 seeds is higher than the starting model's;
  2. it is ahead on at least 4 of 5 seeds;
  3. it also beats a **noise control**: the same number of columns of slow random numbers, tried three times. The family's median must be above all three.
- **Why the noise control:** the news diagnosis showed that adding columns changes a model even when the columns are random. A family must do better than that.
- **The finished models:** Model A4's inputs plus every kept family, learning from the first day all its inputs exist. **Model A5** answers "which first?" (only if a family is kept; otherwise Model A4 stands and nothing new is scored). **Model S1** answers "swing or not?".
- **Kept-back days: 30 Jul 2024 – 30 Nov 2026,** scored once per finished model. They end on 30 Nov because the hourly and funding files do.
- **Honest limit:** these days were already used once, for Model A4. We know both earlier models sat at guessing level there for "which first?". Nothing about "swing or not?" or about the new inputs has been looked at on them.
- **Targets, fixed now.**
  - **Model A5** ("which first?"): the same three conditions as Model A4's target.
  - **Model S1** ("swing or not?"): (1) its balanced accuracy has a 95% range wholly above 50%; (2) its "swing" calls are right more often than the base rate, with a 95% range for that gap above zero.
- **The physics comparison:** each finished model is also scored without its physics inputs.
- **Known in advance:** development days for funding are short (about 3.5 years), so that family is tested with less power.

**Step 13 done (16 Dec)** in `notebooks/step13_new_information_and_swing.ipynb` (numbers in [results.md](results.md)).

- **"Which first?": no new model.** No new-information family passed the keep rule; a noise control did better than all three. Model A4 stands, at guessing level on recent days.
- **"Swing or not?": Model S1 did not meet its target, narrowly.** On the kept-back days it scored 54.2% balanced accuracy (95% range 49.5% to 59.2%; guessing 50%), and its "swing" calls were right 40.4% of the time against a base rate of 35.8% (gap −0.5 to +11.9 points).
- **A one-line rule does almost as well** (53.3%): "swing if this week was hotter than this fortnight".
- **The noise control earned its place.** Without it, three families would have been added to the "which first?" model on gains of 0.1 to 0.3 points.
- **Status:** Model S1 is "leans above guessing, not proven". Model A2 stays in the demo. The kept-back days have now been used twice.

### Step 14: the news and event inputs on Model S1's question (decided 18 Dec; plan frozen before running)

- **Decision (18 Dec, the user's idea):** copy Model S1 and add Model A3's news and event inputs to the copy, then test it. Model S1 itself stays frozen.
- **Why it is worth one test:** the news inputs were only ever tried on "which comes first, a rise or a fall?". They were never tried on "is a big move coming?". News, fear and Fed days are about *how much* a market moves more than *which way*.
- **The starting model** is Model S1 exactly: its 20 inputs, learning from Feb 2020, the same forest.
- **The families.** Each is added to Model S1's inputs on its own. All inputs use only what was known by the day's close.

  | Family | Inputs | The plain idea |
  | --- | --- | --- |
  | All nine of Model A3's event inputs | the nine from step 9, unchanged | The copy that was asked for |
  | News tone (FinBERT), 2 | 7-day headline tone; 3-day tone minus 30-day tone | The AI feature alone, as in Model A3 |
  | News attention, 2 (new) | headlines in the last 3 days ÷ the daily average of the last 30; the size of the 7-day tone, ignoring its sign | Is Bitcoin in the news more than usual, and is the feeling strong, good or bad? |
  | Mood and markets, 6 | Fear & Greed and its 7-day change; VIX against its 60-day average; 20-day changes of the dollar, the S&P 500 and the 10-year rate | Stress outside Bitcoin |
  | Fed calendar, 2 | a scheduled Fed decision tomorrow; a scheduled Fed decision within the next 5 days (new) | The label looks 5 days ahead, so the flag should too |

- **Development days only:** walk-forward test days from 31 Jan 2021 to 29 Jul 2024, the same days Model S1's funding inputs were tested on.
- **The keep rule, as in step 13.** A family is kept only if all three hold:
  1. its median balanced accuracy over 5 seeds is higher than Model S1's;
  2. it is ahead of Model S1 on at least 4 of 5 seeds;
  3. its median is above all three noise controls of the same width (2, 6 or 9 columns of slow random numbers).
- **A check built in:** the starting model's predictions on the development days must equal Model S1's saved predictions from step 13, for all 5 seeds.
- **If no family is kept:** there is no new model. Model S1 stands, and the kept-back days are not opened.
- **If any family is kept:** the new model, **Model S2**, is Model S1's inputs plus every kept family. It is scored **once** on the kept-back days (30 Jul 2024 – 30 Nov 2026), next to Model S1's saved predictions and next to its own twin without physics.
- **Targets for Model S2, fixed now:** the same two as Model S1's. And to count as better than Model S1: a higher median balanced accuracy, ahead on at least 4 of 5 seeds.
- **Honest limits, known in advance.**
  - This would be the **third** use of the kept-back days. Whatever Model S2 scores there is weaker evidence than a first look.
  - The development days are short (about 3.5 years) and five families are tried, so the noise control matters.
  - Slow inputs such as news tone can look useful by tracking the calendar. The noise columns are slow for that reason.
  - Headlines only, from one source, most of them counted a day late.

**Step 14 done (18 Dec)** in `notebooks/step14_news_on_the_swing_question.ipynb` (numbers in [results.md](results.md)).

- **No family was kept.** Every news or event family scored at or below Model S1 on the development days. The copy with all nine of Model A3's event inputs was behind on all 5 seeds.
- **No Model S2, and the kept-back days were not opened.** Model S1 stands.
- **The noise control mattered again:** one set of random columns scored well above Model S1 and above every real family.
- **Status of the news idea:** tried on both questions, with a control each time, and it helped on neither. It is not retried without new information, such as timed news or full articles.

### Step 15: how many inputs should a tree be offered at each question? (decided 18 Dec; plan frozen before running)

- **Decision (18 Dec, the user's question):** "can't each tree take in every input?" Test it now.
- **Background.** At each yes/no question, a tree is offered only some of the inputs, picked at random: 4 of Model S1's 20. Adding nine news columns makes the useful inputs turn up less often. Offering more inputs would undo that, but it also makes the trees more alike, which weakens the vote.
- **What is run,** on the development days only (31 Jan 2021 – 29 Jul 2024), for "swing or not?", 5 seeds each:

  | Offered at each question | Model S1 (20 inputs) | Model S1 + nine event inputs (29) | Model S1 + nine random columns (29), three draws |
  | --- | --- | --- | --- |
  | Standard: the square root | 4 | 5 | 5 |
  | Half | 10 | 14 | 14 |
  | All | 20 | 29 | 29 |

- **Nothing else changes:** the same 500 trees, depth, seeds, retraining and days as Model S1.
- **Three questions, with their rules fixed now.**
  1. **Does offering more inputs make Model S1 itself better?** A setting counts as better than the standard only if its median balanced accuracy is higher and it is ahead on at least 4 of 5 seeds.
  2. **With more inputs offered, does the news copy beat Model S1?** At the same setting, it must have a higher median, be ahead on at least 4 of 5 seeds, and be above all three random-column copies at that setting.
  3. **Is the news copy's gap to Model S1 dilution?** If it is, the gap should shrink as more inputs are offered, for the news columns and for the random columns alike. This one is a description, with no pass mark.
- **A check built in:** at the standard setting, the three kinds of run must reproduce step 14's scores exactly.
- **The kept-back days are not opened in this step, whatever it shows.** If a setting passes question 1 or 2, it is logged as a lead, and opening the kept-back days for it is a separate decision.
- **Honest limits, known in advance.** Two new settings are tried, so one may look better by luck. Step 14 showed that these 1,276 days cannot tell a 3-point gain from luck. Step 5 tried this dial once before, on another model and judged on trading profit, and more inputs did worse.

**Step 15 done (18 Dec)** in `notebooks/step15_inputs_offered_per_question.ipynb` (numbers in [results.md](results.md)).

- **Question 1: no.** Model S1 scored highest with the standard setting. Offering half or all of the inputs lowered it slightly.
- **Question 2: no.** The news copy was behind Model S1 on all 5 seeds at every setting.
- **Question 3: the gap is not dilution.** It did not shrink when more inputs were offered. Random columns cost only a few tenths of a point.
- **A hint, added after seeing the result:** the news copy scored below every random-column copy at every setting. *Step 16 tested this with 30 sets, and it did not hold for the news inputs as a whole.*
- **Model S1 keeps its standard setting.** The kept-back days were not opened.

### Step 16: many more noise controls for Model S1 (decided 18 Dec; plan frozen before running)

- **Decision (18 Dec, the user):** run the first of the two checks logged under Open. Steps 14 and 15 hinted that the news and event inputs cost Model S1 more than random columns do, but with only three sets of random columns.
- **What is run,** on the development days only (31 Jan 2021 – 29 Jul 2024), for "swing or not?", 5 seeds each, Model S1's standard forest: Model S1 plus random columns, **30 sets of each kind and width.**

  | Kind of random column | How it moves | Widths |
  | --- | --- | --- |
  | Slow, as in steps 13 to 15 | each day is 0.9 × the day before, plus a fresh random step | 2, 6 and 9 columns |
  | Very slow (new) | 0.96 × the day before, plus a random step: about as slow as the news tone itself | 6 and 9 columns |

- **Why a second kind:** the news and market inputs change slowly. A slow random column is the fairer comparison for them, so the verdict must hold against both kinds.
- **What is compared:** each family's median score from step 14 (already saved, not re-run) against the 30 medians of the same width.
- **The rule, fixed now.**
  - A family is **worse than random columns** if at most 1 of the 30 sets scores below it. For the two families with 6 or 9 inputs this must hold for both kinds of random column.
  - A family is **better than random columns** if at most 1 of the 30 sets scores above it, on the same terms.
  - Anything in between: **no different from random columns.**
- **Also reported, as descriptions:** how far random columns move Model S1 (lowest, middle and highest of the 30), and how many sets score above Model S1 itself.
- **A check built in:** sets 1 to 3 of the slow kind must reproduce step 14's noise controls exactly.
- **The kept-back days are not opened.** No model changes, whatever this shows.
- **Honest limits, known in advance.** Five families are compared, so one could land in a tail by luck. The rule looks at each family's median of 5 seeds, on one stretch of 1,276 days. "Worse than random" here would mean worse on these days, with these kinds of random column.

**Step 16 done (18 Dec)** in `notebooks/step16_noise_range_for_model_S1.ipynb` (numbers in [results.md](results.md)).

- **Four of the five families are no different from random columns,** including the AI news tone (in the middle of the 30 sets) and the copy with all nine event inputs (at the low end, but 5 of 30 very slow sets scored lower).
- **"Mood and markets" came out worse than random columns** against both kinds. With five families compared, that is a lead, not a proven harm.
- **Step 15's hint is withdrawn for the news inputs as a whole.** It rested on three sets of random columns.
- **No model changes.** The kept-back days were not opened. The second logged check (do the inputs' links to swings flip between periods?) is still open.

### Step 17: Models A2 and A4's inputs, trained exactly like Model A (decided 18 Dec; plan frozen before running)

- **Decision (18 Dec, the user):** train Models A2 and A4 on the same data and with the same method as Model A, and test them on the same days. Until now, Models A2 and A4 were trained and scored differently from Model A, so the three could not be compared fairly.
- **Kept the same as Model A, for every model:** the data file (`data/btc_daily.csv`); the label (the close 5 days later beyond ± 1.5 × ATR(14)); the days (Model A's 1,752 training days and 751 test days, 6 Aug 2024 – 26 Aug 2026); one training run, no retraining; the forest (100 trees, depth 5, balanced class weights).
- **The only thing that changes is the inputs:**

  | Version | Inputs |
  | --- | --- |
  | Model A | RSI, 3 MACD columns, Velocity, Acceleration, Spring_Stretch (as frozen) |
  | Model B | RSI, 3 MACD columns (as frozen). Also the no-physics version of Model A2's inputs |
  | Model A2's inputs | RSI, 3 MACD columns, Velocity_log, Acceleration_log, Spring_Stretch, Temperature |
  | Model A4's inputs | Model A2's inputs plus Rel_volume and Volume_trend |
  | Model A4's inputs, no physics | RSI, 3 MACD columns, Rel_volume, Volume_trend |

- **All inputs are worked out from `data/btc_daily.csv`** with the same formulas as before. Volume_trend needs 60 days of history, so the few earliest training days without it are left out of the two versions that use it; their test days are unchanged.
- **Seeds:** 42 (Model A's) and 1, 2, 3, 4, for every version. Seed 42 must reproduce the frozen Model A and Model B predictions on all 751 test days.
- **What is reported:** balanced accuracy (guessing = 33.3%), with 95% ranges from the usual block resampling (5,000 resamples, mean block 20 days, seed 42); the precision of rise and fall calls against their base rates; and these differences: Model A2's inputs minus Model A, Model A4's inputs minus Model A, Model A2's inputs minus Model B, Model A4's inputs minus its no-physics version.
- **The rule, fixed now.** A difference is **ahead** if its 95% range (average of 5 seeds) is wholly above zero, **behind** if wholly below, and **cannot be told apart** otherwise. The number of seeds on which the version is ahead is reported too.
- **Honest limits, known in advance.** The 751 test days are inside the kept-back days, which have already been looked at (steps 11 to 13). This is a fair-comparison check, not a way to choose a model: no model changes, whatever it shows. Model A's training ends right where its test days start, with no gap, so the labels of the last 5 training days look into the first test days; this is kept, because it is Model A's method, and it is the same for every version.

**Step 17 done (18 Dec)** in `scripts/step17_same_setup_as_model_A.py` (numbers in [results.md](results.md)).

- **Seed 42 reproduced the frozen Model A and Model B predictions** on all 751 test days.
- **Model A2's inputs scored highest** with Model A's method, ahead of Model A on 5 of 5 seeds, but the difference cannot be told apart from luck.
- **Model A4's inputs scored below Model A** on 5 of 5 seeds; this cannot be told apart from luck either.
- **Physics inputs against none:** Model A and Model A2's inputs are both ahead of Model B (95% ranges wholly above zero).
- **No model changes.**

**Step 17, added after seeing the result (18 Dec; plan written before this part was run):** Model A3's inputs are trained the same way, so the AI/news model can sit in the same presentation graph.

- **Model A3's inputs:** Model A2's inputs plus the nine event inputs of step 9 (market mood, AI-scored news tone, world markets, Fed meeting days), built by the same code as in step 9, with the news one day late as before and blanks set to 0.
- **Everything else is step 17's method.** Compared with Model A2's inputs, by the same rule: ahead or behind only if the 95% range leaves out zero.
- **Labelled "added after seeing the result"** wherever it is reported. No model changes.
- **Done (18 Dec):** Model A3's inputs scored 0.24 points below Model A2's inputs (−4.3 to +4.2), ahead on 1 of 5 seeds: cannot be told apart. Numbers in [results.md](results.md).

### Model S1 joins the paper-trading demo (decided 16 Dec)

- **What is logged:** Model S1's call for each day from 1 Dec 2026, the first day after its kept-back days: "swing" or "no swing" within 5 days, with the five forests' votes. Later runs mark each call right or wrong.
- **The model is Model S1 exactly as frozen in step 13:** the same 20 inputs, learning from Feb 2020, retrained every 91 days (the next is 24 Jan 2027).
- **Its calls arrive late, by about a month.** It needs the futures funding rate. From here that is only available as Binance's public monthly file, which is published after the month ends. Binance's live data service is not available from this cloud session, and no way around that was tried.
- **Why late rows still count:** the recipe is frozen in the repo, with a dated commit, before the days happen. Nobody chooses anything after seeing an outcome.
- **No paper position:** Model S1 says nothing about direction.
- **New days for Model S1 are a clean test,** unlike the kept-back days, which have been used twice. How many days are needed before judging it is still to be decided.

### The one-line rule (R1) joins the paper-trading demo (decided 17 Dec)

- **Why:** Model S1's "swing or not?" calls arrive about a month late. The demo needs an answer to the same question every day.
- **The rule, named R1:** say "swing" when the 5-day temperature divided by the 14-day temperature (the input `Heat_5_14`) is above 1; otherwise "no swing". A swing is a close beyond the close ± 1.5 × ATR(14) within 5 days, the same label as always.
- **It is the rule from step 13, unchanged.** There it scored 53.3% balanced accuracy on the kept-back days (95% range 48.3% to 58.1%; guessing 50%), next to Model S1's 54.2%. It has not been shown to beat guessing.
- **It is a rule, not a model.** Nothing is trained and nothing can be tuned. It is a yardstick: if Model S1 cannot beat one line of arithmetic on new days, its 20 inputs add nothing.
- **What is logged:** one row per day from the close of 15 Dec 2026 in `paper_trading/rule_R1_predictions_log.csv`, with a scorecard rebuilt on every run. The first row was written late, on 17 Dec.
- **No paper position:** like Model S1, the rule says nothing about direction.
- **This does not change the main model.** Model A2 stays the demo's main model. R1 is not a candidate for "best model" on the strength of the demo; the demo is not used to choose models.

### Each graph's baseline changes only one thing (decided 18 Dec)

- **What:** in the presentation graphs, each model is compared with a baseline that differs from it in one thing only.
  - Models A, A2 and A4: the same model without the physics inputs (Model B for Model A, the controls for A2 and A4).
  - Model A3, the AI/news model: Model A2. Model A3 is Model A2 plus the nine AI/news and event inputs, and nothing else changes.
  - The version with the most physics inputs: Model A2's inputs.
- **Why:** if a model and its baseline differ in several ways, a gap between them cannot be pinned on any one change. Model A differs from Model A3 in five ways: the label, the history learned from, how often it retrains, the physics inputs, and the news inputs.
- **History:** earlier on 18 Dec, Model A was made Model A3's baseline. It was switched back to Model A2 the same day, on the reason above. The Model A comparison is kept in [results.md](results.md) as a cross-check.

### Every number comes from code that was run (decided 17 Dec)

- **The rule:** the AI assistant never works out a number itself. Every number in a reply or a document must come from code that was actually run, or from a model's saved output, and be copied from that output.
- **This covers small things too:** counts, percentages, differences between two numbers, numbers of days between dates, and rounding.
- **Why:** an AI assistant can state a wrong number with full confidence (this is called hallucinating). A number printed by code can be checked and reproduced by anyone in the group.
- **If a number cannot be produced by code,** write *to confirm* instead of a number.
- **The numbers already in the docs were audited the same day,** at the user's request. What was checked, corrected and left unchecked is in [results.md](results.md) ("Audit of the numbers in these docs").
- **Rounding:** round once, from the longest saved value. Write an exact half out in full (88.5%) instead of rounding it.

## What the notebook does (facts checked from the file)

- Ticker is asked for at run time (`ticker = input(...)`); the saved run used `ETH-USD`. Replace with `ticker = "BTC-USD"` so runs are identical.
- Date range: 1 Sep 2019 to 1 Sep 2026. Train ≈ Oct 2019 – early Aug 2024 (~1,750 days); test ≈ Aug 2024 – end Aug 2026 (~750 days).
- Label (swing point): the price 5 days later moves more than 1.5 × ATR.
- Model: `RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, class_weight='balanced')`. An XGBoost line is present but commented out.
  - *Checked 3 Dec:* uncommented as written, the XGBoost line crashes on our labels: XGBoost needs classes 0/1/2, not −1/0/+1. It also has no `class_weight='balanced'`. With only the labels shifted, it says "hold" on 672 of 751 test days. Fix: shift the labels and pass `sample_weight=compute_sample_weight('balanced', y)`.
- Libraries: pandas, numpy, yfinance, scikit-learn, matplotlib, xgboost (imported, unused), `pandas-ta` (needs numpy < 2.3, which is why the first cell reinstalls numpy — in Colab, restart the session after that cell). `seaborn` is installed but unused.
- Comment/code mismatches, **fixed in comments only (30 Nov)**: `diff(4)` vs "3", `SMA_25` vs "50", 10% vs 20% profit target; in cell 6, "1000" simulations vs 2000 in code and p < 0.05 in the comment vs 0.01 in code. Cell 6's printed messages and chart labels were also corrected to 2000 simulations and the 10% target (display text only, same calculations).

## Working build plan (Model A and B)

1. **Set up (1 Dec):** Google Colab. Run `notebooks/00_get_data.ipynb` once: it downloads BTC-USD with Dr. Raif's exact settings, runs five data checks, and saves `data/btc_daily.csv` plus `data/btc_daily_notes.txt` (date range, row count, versions) for documentation. **Done 30 Nov:** 2,557 rows, 1 Sep 2019 – 31 Aug 2026, no missing days, all checks OK (yfinance 1.8.0). Nobody re-downloads; every notebook loads this file.
2. **Model A (1–2 Dec):** in `model_A_vs_B.ipynb`, run Dr. Raif's main cell on BTC. Four checks before trusting any result:
   1. No future-price column in the feature list.
   2. Split by date, nothing shuffled; last training date before first test date.
   3. Check label counts (if ~80% are "hold", accuracy is misleading). Tell ML testing the split.
   4. NaN rows from rolling indicators are dropped.
   - **Done 30 Nov (official run, in the cloud session — agreed with Bhanu; Colab re-run is a cross-check only):** all four checks OK. Check 1 is stronger than a name check: features are rebuilt with all post-training data removed and must not change. Train 20 Oct 2019 – 5 Aug 2024 (1,752 days), test 6 Aug 2024 – 26 Aug 2026 (751 days). Test base rates: sell 14.0%, hold 72.0%, buy 14.0%. Files in `results/`: `predictions_A.csv`, `feature_importance_A.png`, `run_notes.txt` (includes the data file's SHA-256 fingerprint and library versions).
3. **Model B (3–4 Dec):** in the same notebook, run both models through one shared function so the feature list is the only difference. Confirm the function's Model A predictions match the Step 2 run exactly.
   - **Done 1 Dec:** `prepare_data()` builds the data once for both models; `run_model(data, features)` trains and predicts. All four fairness checks OK: same 2,503 days/features/labels as Dr. Raif's cell; the function reproduces Model A on 751 of 751 test days; B = A minus the three physics features; same test days and labels. `predictions_A.csv` unchanged. Files: `results/predictions_B.csv`, `feature_importance_B.png`, `run_notes.txt` (now A + B).
   - *First look (not official):* A and B agree on 83.8% of test days; buy/sell precision is 12–14% for both, at the 14% base rate. The A vs B gap looks small, so whether it beats chance is for hypothesis testing to decide.
4. **Hand-off (by 5 Dec), all in `results/`:** `predictions_A.csv` and `predictions_B.csv` (columns `date, close_price, actual, predicted`, test period only), Model A's feature-importance chart, and `run_notes.txt` (date range, train/test dates, RF settings, seed, library versions).
5. **Slides (6–7 Dec):** Bhanu and Haqim present "How it works" and take model questions.

### Not doing before 8 Dec

- No event or news data.
- No changes to Dr. Raif's features, windows, label rule, hyperparameters or split.
- No XGBoost, LSTMs or hyperparameter tuning.
- No physics improvements yet (log-price velocity, energy terms, damped oscillator).
- No new swing-point definition.
- Don't quote the notebook's own backtest / Monte Carlo / t-test numbers as official results.

### Limitations to state

- Velocity is in dollars, so a $500 move in 2019 and in 2025 mean very different things.
  - *Evidence (trial run on BTC, 30 Nov, not an official result):* in the test period the typical size of Velocity, Acceleration and MACD is about 2.5× the training period's (the trial run's output was not saved, so this one number can't be re-checked), and 15–18% of test days fall outside the training data's middle 95% (5% would be normal). Spring_Stretch (1%) and RSI (3%) are unitless and don't drift. A random forest can't extrapolate beyond the values it trained on, so this probably hurts both models. MACD is also in dollars, so Model B is affected too, but less.
  - *Suggestion (after the pitch):* percentage-based versions (velocity as % change, MACD divided by price). Not for Model A or B before 8 Dec.
- The 5-day label horizon overlaps the train/test boundary slightly (small effect at about 2,500 rows).

## Open (suggested, not yet adopted)

- **Two follow-up checks on step 14 (logged 18 Dec at the user's request). The first was run the same day as step 16 (see Decided); the second is not started.** Step 14 showed that the news and event inputs did not help Model S1. It did not show whether they *hurt* it, or only did what any extra columns do. Two small checks, on the development days only, would say which. Each needs its plan written down before it runs.
  - **More noise controls.** *Done 18 Dec, step 16: with 30 sets per kind and width, only "mood and markets" fell below the random columns.* *Step 15 (18 Dec) gave a first hint: the news copy scored below all three random-column copies at each of three settings. Three sets are still too few to be sure.* Step 14 used three sets of random columns per width. Run many more (for example 30 per width) to see the full range of what random columns do to Model S1. Then check whether "all nine event inputs" (−1.44 points) and "mood and markets" (−1.66) fall below that range.
  - **Do the links flip?** For each news and event input, compare how often a swing followed its low, middle and high third, in three periods. The news diagnosis did this for the direction question and found that 7 of 9 inputs flipped from one period to the next. It has not been done for the "swing or not?" question.

- **Re-run two checks whose outputs were not saved (suggestion, 17 Dec).** *Done 18 Dec, at the user's request: both were written again as saved scripts, with settings committed before the full runs. Numbers in [results.md](results.md). The 6 Dec horizon run has not been redone.* The luck-check simulation (method.md, section 19) and step 11's check on made-up random predictions (section 24) are marked *to confirm* since the audit. Running them again from saved code would put their numbers back. The 6 Dec horizon run could be redone the same way, if its numbers are ever to be quoted.

- **After step 12: where a better model could come from (suggestions, 16 Dec).** *The first two are being tried in step 13 (see Decided); "let the model forget" is still open.* Re-mixing daily prices and volume has now been tried about 40 ways without beating guessing on recent days. Three directions that bring something new:
  - **New information, not new arithmetic.** Inputs that are not made from daily price and volume: what futures traders are paying to hold positions (the funding rate, already in `data/funding_daily.csv` from 2020), or prices by the hour instead of by the day.
  - **A narrower question.** "Will a big move come in the next 5 days, either way?" is about volatility, which is easier to predict than direction. It is still a swing-point prediction, but the group must agree it answers the project's question.
  - **Let the model forget.** The model predicted well in 2016–2020 and not since. A model that learns only from the last few years, or weights recent days more, may fit today's market better.
  - **How any of these would be scored:** the kept-back days have now been used once. A new model needs new days (the demo log collects them) or an honest label that its score is on days already seen.
- **Dr. Raif's suggestions after seeing A and B (3 Dec): tune the ATR, try XGBoost, use all the pandas-ta indicators.** Explored in `notebooks/experiments_atr_xgboost_indicators.ipynb` (files in `results/experiments/`). Models A and B and their files are unchanged. Versions were chosen on three "practice exams" inside the training period (`TimeSeriesSplit(n_splits=3, gap=5)`, scored by the % of 2,000 shuffled-signal random traders beaten); the test period was used only to report. *Exploratory, not official:*
  - **ATR:** of 20 settings (ATR length 7–28, k 0.5–2.5), the practice exams picked Dr. Raif's 1.5 × ATR(14). The length barely changes the label; k does. Physics: 1.5 × ATR(14) ≈ 1σ of a 5-day random walk. 31.5% of training days fall beyond it, and a Gaussian walk predicts 32.6%; above k ≈ 2 the data have fat tails. On the test period, 7 of the 20 settings beat 90% of random traders, and the practice and test rankings didn't agree (rank agreement −0.27). So tuning on the test period would be data snooping.
  - **XGBoost:** after the two fixes above, it was behind the Random Forest on the practice exams (A's inputs: 84% vs 97%; B's: 72% vs 89%).
  - **All indicators:** `df.ta.study("All")` gives 270 columns. 13 use future prices (`DPO_20` with its default `centered=True`, Ichimoku `ICS_26`, `TOS_STDEVALL` ×7, `ZIGZAG` ×3, `VHM_610`). Adding just one of them to Model A fakes $1 → $6.63. Of the 233 safe new columns, 120 are in dollars or volume units (dimensional-analysis test: prices ×2, volume ×3). On the test period those are outside their training range on a median 75% of days, against 2% for the dimensionless ones. The Random Forest with all of them never says buy.
  - **Leads (not results):** on the test period, Model A + the dimensionless indicators (RF: $1.75, beat 98%) and Model A + all with XGBoost ($1.24, 95%) did better than Model A ($1.10, 65%). But the practice exams ranked both below Model A, and the dimensionless idea was tried after seeing the test period.
  - **Not for the main 8 Dec talk.** Bhanu's 2 Dec scope ("better models after our presentation", one or two tasks per team "to avoid any confusion") still holds. Suggested use: the reply to Dr. Raif, plus at most a backup slide for Q&A ("Did you try XGBoost or more indicators?"). Bhanu to decide.
  - **Before 5 Dec:** don't point the testing teams at this notebook. It prints Model A's and Model B's random-trader scores, which hypothesis testing is meant to produce themselves.
- **Confirm the leads on unseen data (after the pitch):** `data/btc_daily.csv` ends on 31 Aug 2026, so September to November 2026 hasn't been looked at by anyone. Freeze one version first (e.g. Model A + dimensionless indicators), then test it once next to Model A. This needs a new download, which goes against "nobody re-downloads", so it needs the group's OK. If it goes ahead, save it as a separate holdout file and never overwrite `btc_daily.csv`. It's only about 3 months, so walk-forward testing is still needed for a firm answer.
- **Look 7 days ahead instead of 5 (future test, after the pitch; logged 7 Dec at Bhanu's request).** *Tested 13 Dec in Model A2 step 3 and dropped: with the walk-forward yardstick and k scaled by √t, it made $3.40 against $4.88 (see [results.md](results.md)).* The label would use the close 7 days later; everything else stays as in Model A. Model A keeps 5 days for the 8 Dec pitch.
  - *Why (exploratory run, 6 Dec, not official):* the experiments notebook's recipe with the horizon made adjustable: ATR(14), k = 0.5–2.5, Random Forest with Model A's inputs, chosen on the three practice exams (`gap` = the horizon or 5, whichever is larger). Average practice score by horizon: 1 day 67%, 2 days 69%, 3 days 76%, 4 days 87%, **5 days 89%**, **7 days 94%**, 10 days 90%. 7 days scored 92–97% whatever k; 5 days 81–97%, depending on k. On the test period (reported only), 7 days beat 92–99.5% of random traders for every k, against 65% for Model A. Possible reason, untested: Bitcoin trades 7 days a week, so 7 days is a full week; 5 days is a week only for stocks.
  - *Why it's a lead, not a result:* about 75 settings have now been tried on the same test period. The Random Forest's seed alone moves Model A's practice score between 90% and 95% (seed 42 gives 97%), so differences under about 5 points are noise.
  - *How to test it:* pick k on the practice exams before looking at any new data. k = 0.5 scored best but labels 73% of days as swings; k = 2.0 (29% of days) is closer to Model A's 32%. Freeze that version, then test it once next to Model A on data nobody has seen (the Sep–Nov 2026 holdout above) and with walk-forward testing.
  - *Also tried in the same run:* ATR lengths of 1–4 days did worse (practice averages 79–86%, against 89–93% for 7–28 days), so ATR(14) stays.
  - *Audit note (17 Dec):* the 6 Dec run's outputs were not saved in the repo. Its numbers in the three bullets above can't be re-checked, except the 5-day ones (89%, 81–97%, 89–93%, 97%, 65%, 32%), which match `results/experiments/`.
- **Backtest additions (after the pitch):** 0.1% fee per position change; short as well as cash; max drawdown, number of trades, win rate. (Before 8 Dec the scope is the two tasks under Decided.)
- **Hypothesis test additions (after the pitch):** test whether the A vs B gap beats random shuffling; keep a bootstrap only as a profit range. (The shuffled-signal random-trader test itself is now Decided. Dr. Raif's cell 6 is not used: it reshuffles the strategy's own returns and t-tests against a 10% target, which doesn't test luck and becomes "significant" as simulations grow.)
- **"Hold" as keep-your-position (after the pitch):** today 0 means out of the market (Dr. Raif's rule). A trader might read hold as "keep what you have"; that changes the backtest and is worth comparing later.
- **Notebook hand-off split:** model team keeps phases 1–5 + feature importance; classification report and Phase 6 to ML testing; cell 6 to hypothesis testing, each reading from the predictions CSV.
- **Optional 5-day gap** between train and test (in both models if used).
- **Spring stiffness θ as a feature (after the pitch):** estimate it on a rolling window (x(t+1) ≈ φ·x(t), θ = −ln φ), report half-life ln 2/θ, chart θ over time, and feed it to the model.
- **Control for "more inputs" (before or after the pitch, group to decide):** a Model C with Model B's 4 inputs plus 3 columns of random noise. If A beats C, the physics features help beyond just adding columns, which directly answers the expected Q&A question. Cheap to add with `run_model`. **Bhanu, 1 Dec: not building it for now.** If adopted later, run it many times with fresh noise and see where Model A ranks.
- **Cross-check the data source (optional, any time):** compare `data/btc_daily.csv` closes with one exchange's daily closes (e.g. Coinbase or Binance BTC-USD, same UTC day) and report the typical % difference. Yahoo's BTC-USD is an average across exchanges (from CoinMarketCap), not one exchange's tradeable price; a small difference supports the choice in Q&A. The models keep using the Yahoo file either way.
- **Walk-forward testing (after the pitch):** train up to year N, test on N+1, repeat.
- **Event table (after the pitch):** *Partly done 14 Dec: `data/event_calendar.csv` holds the scheduled Fed decision days, and step 9 tested them with news and market-mood inputs (see Decided). The hand-built table below is still open.* ~40–80 hand-built, sourced events in a CSV (`date, type, description`): Fed decisions, CPI releases, halvings, ETF approval, FTX collapse, Ukraine war, Middle East escalations.
- **Model A2: a plan to make Model A better and more consistent (suggestion, 12 Dec; group to decide).** Event and news data are left out on purpose. Model A, Model B and their files stay frozen as the 8 Dec record. A2 is a new model built next to them.
  - **Keep the physics test fair.** Model B is the baseline for Model A's recipe only. If A2 changes the label, the algorithm, the settings or MACD, a gap between A2 and B could come from those changes rather than from the physics. So every A2 version gets its own control, "B2": the same recipe without the physics inputs. B2 is new; Model B is not touched.
  - **The test period is used up.** About 75 versions have already been scored on 6 Aug 2024 – 26 Aug 2026. Choose A2 on walk-forward folds inside the training years only. Then score it once on data nobody has seen (Sep 2026 onwards), next to Model A and B2.
  - **Change one thing at a time**, in this order, keeping a change only if it helps on the folds:
    1. **Fix the measuring first** (Model A itself, no model change): walk-forward folds, retraining as each fold moves forward, a 5-day gap between training and testing, a 0.1% fee per trade, and 5 seeds. *Why:* Model A was trained once, on data up to Aug 2024, then used unchanged for two years. Also, the label asks about the move over 5 days, but the backtest holds Bitcoin for only 1 day after a buy signal. Test holding for the label's 5 days as well.
       - **Done 12 Dec** in `notebooks/step1_walk_forward_model_A.ipynb`, inside the training period only (numbers in [results.md](results.md)). Exploratory. Model A, Model B and their files are unchanged. Main findings: retraining every quarter helps a lot; holding 5 days did worse than 1 day; and a one-line trend rule (own Bitcoin after a close above the 50-day average) beat Model A.
       - **Suggested yardstick for steps 2–7 (group to decide):**
         - retrain every quarter, with a 5-day gap and a 0.1% fee, over 5 seeds;
         - report both random-trader tests, and use test 2 (shuffled trips) when holding longer than 1 day;
         - compare every version with buy-and-hold **and the trend rule**;
         - keep the 1-day hold until the label is settled in step 3;
         - read the year-by-year table, not only the total.
    2. **Make the dollar inputs dimensionless.** Velocity and acceleration on the log of the price: v = ln(P_t / P_t−4) / 4 per day, a = v_t − v_t−4. Spring stretch measured in standard deviations. MACD divided by the price (in A2 and B2 alike). *Why:* the dollar inputs drift out of their training range (see Limitations), and a Random Forest can't extrapolate. The physics meaning stays: velocity of log price is the growth rate.
       - **Done 12 Dec** in `notebooks/step2_dimensionless_inputs.ipynb`, inside the training period only (numbers in [results.md](results.md)). Exploratory. Each change was tried one at a time, with the keep rule set before running: a higher median final value, and ahead on at least 4 of the 5 seeds. The log-price velocity and acceleration were **kept**. Spring stretch in standard deviations and MACD ÷ price were **dropped**. **Step 2's version of Model A2:** Model A with `Velocity_log` and `Acceleration_log` in place of `Velocity` and `Acceleration`; its control is Model B. Step 3 starts from it.
    3. **Look at the label:** 7 days instead of 5 (an earlier lead, above); a "triple-barrier" label (whichever comes first: a rise of k × ATR, a fall of k × ATR, or the time limit); or a buy-only label (big rise or not), since a sell signal only means cash.
       - **Done 13 Dec** in `notebooks/step3_label.ipynb`, inside the training period only (numbers in [results.md](results.md)). Exploratory. Four changes were tried one at a time with the same keep rule as step 2: 7 days (k scaled by √t to 1.77), first touch, buy only, and holding for the horizon. Only **first touch** was kept. 7 days, buy only and the 5-day hold were dropped. The 7-day lead above didn't hold up under this yardstick.
       - **Step 3's version of Model A2:** step 2's inputs, a first-touch label (within 5 days, whichever close crosses today's close ± 1.5 × ATR(14) first), and a 1-day hold. Its control has the same label and hold with Model B's inputs.
       - **A warning:** 7 changes have now been tried on the same training years. Only data nobody has seen can confirm the result.
    4. **Use more history:** BTC-USD on Yahoo starts in Sep 2014, which adds the 2017 boom and the 2018 crash. This only makes sense once the inputs are dimensionless. It needs a new, separate data file, never an overwrite of `btc_daily.csv`.
       - **Done 13 Dec** in `notebooks/step4_more_history.ipynb`, with `data/btc_daily_2014.csv`, tested on step 3's days (numbers in [results.md](results.md)). Exploratory. **Learning from 2014 was dropped** (ahead on 1 of 5 seeds). MACD ÷ price, tried again, was **dropped** (2 of 5).
       - **Correction found on the way:** steps 1–3 used inputs that were still settling in Oct–Dec 2019, because `btc_daily.csv` starts on 1 Sep 2019. Re-measured with settled inputs, steps 2 and 3's keep decisions still hold. **But Model A no longer beats Model B** ($3.42 against $3.67), so that finding is withdrawn (see [failures.md](failures.md)).
       - **Model A2 after step 4:** step 3's version (log-price velocity and acceleration, first-touch label, 1-day hold), learning from 20 Oct 2019, **with its inputs calculated from `data/btc_daily_2014.csv`** so they have settled. Median $5.33 on step 3's days; its control $4.22.
    5. **Light Random Forest tuning:** more trees (500, to cut the seed noise), `min_samples_leaf`, `max_features`, and a probability threshold (act on a buy only when the forest is confident enough).
       - **Done 13 Dec** in `notebooks/step5_forest_tuning.ipynb` (numbers in [results.md](results.md)). Exploratory. **500 trees kept**: the spread across seeds fell from $2.39 to $0.83. Bigger leaves (10, 30), more inputs per question (4, 7) and a confidence threshold (0.40, 0.50) were all **dropped**.
       - **Model A2 after step 5:** step 4's version with 500 trees; Dr. Raif's other forest settings are unchanged. Median $5.85 on step 3's days; its control $3.89. Max drawdown −43% against buy-and-hold's −77%.
       - **Done with it:** the research suggestion to report risk. Max drawdown and the Sharpe ratio are now in the results.
    6. **Challengers, not replacements:** XGBoost with strong regularisation (shallow trees, small learning rate), and logistic regression as a simple check. Keep the Random Forest unless a challenger wins on the folds. On 3 Dec, XGBoost was behind on the practice exams (84% vs 97%).
       - **Done 13 Dec** in `notebooks/step6_challengers.ipynb` (numbers in [results.md](results.md)). Exploratory. With settings fixed before running, a held-back XGBoost ($3.46) and logistic regression ($2.11) both lost to the 500-tree Random Forest ($5.85) on all 5 seeds. **The Random Forest stays; Model A2 is unchanged by step 6.**
    7. **New physics inputs, a few at a time:** spring stiffness θ (above), "temperature" (volatility as a fraction of price, including Garman–Klass volatility from daily open/high/low/close), kinetic energy ½v², and where the close sits in the day's range (a reversal trace in daily data).
       - **Done 13 Dec** in `notebooks/step7_new_physics_inputs.ipynb` (numbers in [results.md](results.md)). Exploratory. **Temperature (Garman–Klass volatility) was kept**: $6.79 against $5.85, ahead on all 5 seeds. Spring stiffness, kinetic energy and close location were **dropped**.
       - **Model A2, final:** RSI, three MACD columns, `Velocity_log`, `Acceleration_log`, `Spring_Stretch` and `Temperature`, all calculated from `data/btc_daily_2014.csv`. First-touch label (5 days, ± 1.5 × ATR(14)). A 500-tree Random Forest, retrained every quarter since 20 Oct 2019. Hold 1 day after a buy. On step 3's days: $6.79, max drawdown −40%, Sharpe ratio 1.54. Its control: $3.89.
       - **The plan's seven steps are complete.**
  - **Next: freeze Model A2 and test it once (suggestion, 13 Dec).** *Done: see "Final check of Model A2" under Decided.* About 22 versions were tried on the same 2020–2024 days, so the final version's score is optimistic. Suggested final check, with everything written down before running:
    - **Freeze** Model A2's recipe exactly as above, and the comparison set: Model A, Model A2's control, buy-and-hold and the 50-day trend rule, all with the step 1 yardstick.
    - **Score it once** on days no Model A2 version has been tested on:
      - **(a)** Model A's test period, 6 Aug 2024 – 26 Aug 2026. It's in the existing file. It's "used" for Model A variants, but no Model A2 version has been scored there.
      - **(b)** New data, 1 Sep 2026 to the latest close, saved as a new file.
    - **Report the result whatever it is,** with the same tables (money, both random-trader tests, drawdown, Sharpe ratio, year by year, fees).
  - **Intraday data (a separate study, not the first fix).** The label is a 5-day swing, and minute-by-minute crashes already show in the daily high, low and ATR. Yahoo gives hourly data for only the last 730 days and 1-minute data for only 7 days at a time. Binance's free bulk files (data.binance.vision) go back years, but they are one exchange's BTCUSDT price. Binance's live API often blocks US cloud servers, which may include Colab. Try 4-hour bars only after steps 1–3.
- **Lessons from how professionals trade Bitcoin (suggestions, 13 Dec; from [research_who_profits.md](research_who_profits.md)).** The review finds that steady profits mostly come from structure (market making, basis and funding trades, licensed ETF dealing), not from predicting price. On daily data, trend following has the best evidence, mainly because it sits out crashes. Suggested for Model A2:
  - **Make the trend rule an official benchmark,** fixed before any final test. Check whether 20-, 100- and 200-day versions agree with the 50-day one; if only 50 works, it may be luck. *Checked 13 Dec (step 7): 20 days $2.90, 50 days $9.56, 100 days $7.80, 200 days $5.69 (buy-and-hold $5.69). The trend effect holds for 50–100 days, not for all lengths.*
  - **Report risk, not just final dollars:** maximum drawdown, Sharpe ratio, time in the market and the year-by-year table.
  - **Find each strategy's break-even fee** (the cost per trade at which its edge disappears), and count trades per year. *Checked 13 Dec (step 7): Model A2 falls to about buy-and-hold at 0.25% per trade; the trend rule stays ahead of buy-and-hold up to a 0.5% fee ($7.30 against $5.66) and falls behind at 1% ($5.21 against $5.63). Corrected 17 Dec: this used to say "stays ahead even at 1%".*
  - **Count every version tried,** and be wary of gains smaller than the seed-to-seed spread. Use the test period once.
  - **No leverage, and a cap on position size,** if anything is ever traded for real.
- **After the final check: what next? (suggestions, 13 Dec; group to decide)**
  - **Report the negative result honestly.** "We improved the model a lot on the years we tuned it on, and the improvement vanished on new years" is a real, teachable finding about overfitting. It fits the research review: ML edges on daily Bitcoin data are fragile.
  - **Take the trend rule seriously as the baseline to beat.** It beat buy-and-hold in both final-check stretches, with about half the worst fall. Any future model should be judged against it first.
  - **Fewer tries, stronger tests.** Next time, decide a small number of versions in advance, and test on several separate periods (for example yearly walk-forward from 2016), not one.
  - **Event and news data** (the abstract's stated novelty) is still to come. Judge it the same way: a frozen plan, against the trend rule and buy-and-hold. *Done 14 Dec (step 9): the nine event inputs made Model A2 worse and were dropped.*
  - **Keep collecting new days.** From 13 Dec 2026, every new day is unseen. A frozen model could be paper-traded forward (no real money). *Done 14 Dec: see `paper_trading/`.*
- **Trade futures instead of spot: long on a buy, short on a sell (suggestion, 13 Dec; brainstorm, group to decide).** *Tested 14 Dec (steps 8 and 9, see Decided): shorting lost on Bitcoin and on the 16 coins, and the model's sell signal was no better than a guess.* Today a sell signal means cash. With futures it could mean a short position, so the model's −1 class finally gets a job.
  - **What changes:**
    - buy = long, sell = short, hold = flat;
    - costs: exchange fees, plus perpetual-swap **funding** (paid every 8 hours; usually longs pay shorts) or the CME futures **basis**;
    - the risk of **liquidation** if leverage is used.
  - **Why be careful:**
    - Bitcoin rose about 100 times from 2014 to 2026, so a short fights the drift.
    - Model A's sell precision on 8 Dec was about the base rate (14%).
    - Leverage multiplies volatility as well as gains. The long-run growth rate is about Lμ − L²σ²/2, so beyond a "best" leverage L\* = μ/σ² more leverage *lowers* growth. With Bitcoin's high volatility and a weak edge, L\* is below 1.
  - **Suggested test, with a plan frozen before running:**
    - 1× only (no leverage), with funding as a cost tried at 0%, 10% and 30% a year;
    - compare long/flat with long/short, for both the 50-day trend rule and Model A2;
    - measure money, max drawdown, Sharpe ratio and the two random-trader tests, with shorts counted as trips;
    - the 2024–2026 and Sep–Dec 2026 days have now been looked at, so a clean check means **paper trading forward** from 13 Dec 2026.
  - **No real money.** Check what Malaysia's Securities Commission allows before ever using an exchange: offshore leveraged exchanges are often not authorised there.
- **After the overnight search: what next? (suggestions, 14 Dec; group to decide)**
  - **Tell the news result as it is.** *Corrected 16 Dec: it lowered the trading result, did not measurably change prediction quality, and random noise columns did the same; see [why_news_did_not_help.md](why_news_did_not_help.md).* The abstract's novelty was tested with a frozen plan and it made the model worse. Say so, with the limits: headlines only, one source, daily data, news counted a day late.
  - **If news is tried again, change the question.** Don't feed it to the forest. Measure what the price did in the hours after each kind of event (an "event study"). That needs headlines with exact times and hourly prices.
  - **Follow the Fed-day lead carefully.** Bitcoin rose 1.16% on average on scheduled Fed decision days (63 days). It is one of 17 groups looked at, so treat it as a lead to test on new days, not a finding.
  - **Treat the Bitcoin-trend filter (Z1) as the main lead.** Keep the paper-trading log running. Decide in advance how long to wait and what result would drop it.
  - **Decide whether other coins belong in the project.** The title is about Bitcoin. Z1 is about using Bitcoin's trend to trade other coins. It could be a "further work" section rather than a main result. *Decided 14 Dec: other coins come in as a comparison (step 10, under Decided).*
  - **Stop adding strategies to the same data.** Tonight about 30 were tried on Bitcoin and the 16 coins. Each new try makes every result harder to trust. New claims need new days.
