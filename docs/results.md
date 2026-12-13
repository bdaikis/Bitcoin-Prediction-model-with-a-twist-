# Results

The testing teams' official results aren't kept in this repo. This page collects every number that is here and says how much weight each one can carry. *Last updated: 13 Dec 2026.*

## How much to trust each number

| Label | Meaning | On the slides? |
| --- | --- | --- |
| **Official** | Produced by the team that owns the measure, with the agreed rules in [decisions.md](decisions.md) | Yes |
| **Fact** | A property of the data or the setup, not a model score (dates, counts) | Yes |
| **Cross-check** | Worked out by the model team with the same rules, to compare against the official numbers | Only once the official numbers agree |
| **Exploratory** | From experiments that tried many versions on the same test period | Only as "a lead, not a result", on a backup slide |
| **Don't quote** | Numbers from steps that are known to be misleading (listed at the end) | No |

## Data and split (fact)

| Item | Value |
| --- | --- |
| Data | Bitcoin, BTC-USD daily, Yahoo Finance via yfinance. 1 Sep 2019 to 31 Aug 2026: 2,557 days, none missing |
| Days the models can use | 2,503. Early days are dropped while the indicators warm up; the last days are dropped because they have no 5-day-ahead price |
| Training period | 20 Oct 2019 to 5 Aug 2024: 1,752 days, the first 70% |
| Test period | 6 Aug 2024 to 26 Aug 2026: 751 days, the last 30%. Never seen in training |
| Data fingerprint (SHA-256) | `5382763566c455976205db2bf63a61b3e0b44cbe89009bd99e2e9907042fb5d1` |

**How often each label really happened.** These are the base rates: the score a model gets by guessing.

| Label | Training days | Training % | Test days | Test % |
| --- | --- | --- | --- | --- |
| Strong sell (−1) | 221 | 12.6 | 105 | 14.0 |
| Hold (0) | 1,200 | 68.5 | 541 | 72.0 |
| Strong buy (+1) | 331 | 18.9 | 105 | 14.0 |

Source: `results/run_notes.txt`.

## Cross-check numbers (not official)

The model team worked these out with the same rules as the testing teams. The money, random-trader and precision figures come from `notebooks/experiments_atr_xgboost_indicators.ipynb`, the agreement rate from Step 8 of `model_A_vs_B.ipynb`, and recall straight from the prediction files. The rules:
- buy = own Bitcoin; sell or hold = cash; act the next day; no fee;
- 2,000 shuffled-signal random traders, seed 42. "Beat" means ending with strictly more money.

| Measure | Model A | Model B | Buy-and-hold |
| --- | --- | --- | --- |
| What $1 became | $1.10 | $1.08 | $1.41 |
| % of random traders beaten | 65% | 58% | n/a |
| Buy signals (precision) | 70 (14.3%) | 81 (12.3%) | n/a |
| Sell signals (precision) | 400 (14.2%) | 359 (12.5%) | n/a |
| Buy recall | 10 of 105 (9.5%) | 10 of 105 (9.5%) | n/a |
| Sell recall | 57 of 105 (54.3%) | 45 of 105 (42.9%) | n/a |
| Base rate, buy and sell | 14.0% | 14.0% | n/a |

Models A and B give the same signal on 83.8% of test days.

**What these mean (cross-check numbers, not official):**
- **No sign of skill beyond chance yet, for either model.** The Task Briefs set the bar at beating 95% of random traders. 65% and 58% sit in the middle, which the briefs call "probably luck".
- **The signals are right about as often as guessing.** Buy and sell precision is 12–14%, and the base rate is 14%.
- **Neither model beat buy-and-hold** on this test period ($1.10 and $1.08 against $1.41). Model A said buy on only 70 of 751 days, so it sat in cash most of the time while Bitcoin rose.
- **A is ahead of B or level on every measure in this table.** Buy recall is tied at 9.5%. Whether A's lead is more than luck is a test the group moved to after the pitch.

These are learning models. A clear, honest "not yet" is a valid result for the pitch. It also gives the after-pitch work a clear target (see [failures.md](failures.md) and the Open section of [decisions.md](decisions.md)).

## A physics result about the label (exploratory, but robust)

The label calls a day a swing when the price 5 days later moves more than **1.5 × ATR(14)**. Dr. Raif chose 1.5; the experiments give it a physical meaning:
- **1.5 × ATR(14) is about one standard deviation of a 5-day random walk** (0.98 of one, to be exact).
  - A random walk spreads out as √t, so a typical 5-day move is √5 ≈ 2.2 times a typical daily move σ.
  - In the training period, ATR(14) is typically about 1.46σ, so 1.5 × ATR ≈ 2.2σ: almost exactly one 5-day standard deviation.
- **A Gaussian random walk would put 32.6% of days beyond this threshold. Bitcoin's training days: 31.5%.**
- **For thresholds above about 2 × ATR, Bitcoin has more big moves than a bell curve allows.** At 3 × ATR: 10.9% of days, against 4.9% predicted. These are the **fat tails** that financial markets are known for.

Chart: `results/experiments/atr_threshold_random_walk.png`. This could be a slide: *a swing is a 5-day move bigger than one standard deviation of a random walk.*

## Dr. Raif's three suggestions (exploratory)

From `notebooks/experiments_atr_xgboost_indicators.ipynb`, run on 3 Dec. Versions were **chosen** on three "practice exams" inside the training period. The test period was used **only to report**.

| Version | Inputs | Practice score | $1 became (test) | Random traders beaten (test) |
| --- | --- | --- | --- | --- |
| Random Forest, A's inputs (= Model A) | 7 | **97%** | $1.10 | 65% |
| Random Forest, B's inputs (= Model B) | 4 | 89% | $1.08 | 58% |
| XGBoost, A's inputs | 7 | 84% | $0.99 | 39% |
| XGBoost, B's inputs | 4 | 72% | $1.17 | 71% |
| Random Forest, A + all indicators | 240 | 49% | $1.00 (never buys) | n/a |
| XGBoost, A + all indicators | 240 | 70% | $1.24 | 95% |
| Random Forest, A + dimensionless indicators | 120 | 73% | $1.75 | 98% |
| XGBoost, A + dimensionless indicators | 120 | 79% | $1.25 | 88% |

"Practice score" is the average % of random traders beaten across the three practice exams. All rows: `results/experiments/summary.csv`.

**What it shows:**
1. **Choosing fairly picks Model A unchanged.** It has the best practice score.
2. **ATR tuning:** 20 settings were tried (ATR length 7–28 days, multiplier 0.5–2.5). The practice exams picked Dr. Raif's own 1.5 × ATR(14). The multiplier does almost all the work; the length hardly matters. Details: `results/experiments/atr_tuning.csv`.
   - **Check the slides:** Slide Facts Q5 (4 Dec) says "I did not tune it yet, trying other ATR values is future work." That's true of Model A, which keeps Dr. Raif's value. If asked in Q&A, it's also accurate to say: "we tried 20 settings on the training period, and his 1.5 × ATR(14) came first". Bhanu to decide which answer to give.
3. **XGBoost** needs one fix to run on our labels (classes numbered 0/1/2), and a second (balancing weights) for a fair comparison. After both, it was behind the Random Forest on the practice exams with both input sets.
4. **"All the indicators"** gives 270 columns, and **13 of them secretly use future prices** (see [failures.md](failures.md)). Of the safe ones, about half are in dollar or volume units and drift out of range in the test period. The Random Forest with all of them never says buy.
5. **Leads, not results:** "Random Forest, A + dimensionless indicators" ($1.75, 98%) and "XGBoost, A + all" ($1.24, 95%) beat Model A on the test period. But they scored lower on the practice exams, and many versions were tried, so one or two scoring high by luck is expected. Confirming them needs data nobody has looked at (an open suggestion in [decisions.md](decisions.md)).

Suggested use (Bhanu to decide): the reply to Dr. Raif, and at most one backup slide for Q&A. Not for the main talk, under Bhanu's 2 Dec scope.

## Step 1 for Model A2: Model A measured with walk-forward tests (exploratory)

From `notebooks/step1_walk_forward_model_A.ipynb`, run on 12 Dec. **Model A's recipe is unchanged** (the notebook checks it reproduces `predictions_A.csv` on 751 of 751 days). Only the measuring changed. **The 2024–2026 test period was not used.** All tests sit inside the training period.

**How it was measured:**
- **Walk-forward:** the first model trains on one year, then retrains every 91 days on all days so far. That gives 16 quarters and predictions for 1,382 days, 19 Oct 2020 to 31 Jul 2024.
- **Gap:** the 5 training days just before each quarter are left out, because their labels peek into it.
- **Fee:** 0.1% per buy or sell. **Seeds:** 5 (42, 1, 2, 3, 4).
- **Two random-trader tests, 2,000 traders each:**
  - **Test 1:** the model's signals shuffled (the 2 Dec test).
  - **Test 2:** the model's trips into Bitcoin shuffled. Same days in Bitcoin, same number of trips.
- **Over the same days:** buy-and-hold turned $1 into **$5.50**, and the base rate of real +1 days was **18.7%**.

**Results:** median over 5 seeds (lowest–highest), 0.1% fee. Full tables in `results/step1_walk_forward/`.

| Way of measuring | $1 became | Test 1: random traders beaten | Test 2: random traders beaten | Days in Bitcoin (of 1,382) |
| --- | --- | --- | --- | --- |
| Retrain every quarter, hold 1 day | $4.33 ($3.32–4.53) | 100% (99–100%) | 96% (90–97%) | 446 |
| Retrain every quarter, hold 5 days | $2.53 ($2.16–3.58) | 23% (9–47%) | 65% (54–80%) | 670 |
| Train once, hold 1 day | $1.31 ($0.96–2.96) | 79% (57–98%) | 64% (38–95%) | 243 |
| Train once, hold 5 days | $2.00 ($1.69–3.31) | 46% (12–72%) | 63% (38–85%) | 532 |
| *Trend rule: own Bitcoin the day after a close above the 50-day average* | *$9.24* | *100%* | *98%* | *758* |

The test 1 figures with a fee aren't a fair comparison. Shuffled signals are spread out, so test-1 random traders trade more often and pay more fees. Test 2 is unchanged by the fee, because its random traders make exactly as many trips as the model.

**What it shows:**
- **Retraining matters a lot.** $4.33 against $1.31, and 96% against 64% in test 2. On 8 Dec, Model A was used the "train once" way.
- **The 0.1% fee cuts the final value by about 13%** when holding 1 day ($4.99 without the fee).
- **Holding for the label's 5 days did worse** than holding for 1 day.
- **Test 1 is unfair with a 5-day hold.** Its random traders owned Bitcoin on about 1,183 days against the model's 670 (see [failures.md](failures.md)).
- **Not consistent year to year.** Test 2 by year (hold 1 day): 94% in late 2020, 88% in 2021, 62% in 2022, 64% in 2023, 84% in 2024 to July.
- **Buy precision is 19.9%**, against a base rate of 18.7%.
- **Model A mostly acts as a trend follower.** 88% of its buy signals came on days when the price was above its 50-day average, against 55% of all days.
- **The one-line trend rule beat Model A and buy-and-hold** on these days. It was the only simple rule tried.

## Step 2 for Model A2: dimensionless inputs (exploratory)

From `notebooks/step2_dimensionless_inputs.ipynb`, run on 12 Dec. It uses step 1's yardstick: walk-forward inside the training period (1,382 days, 19 Oct 2020 to 31 Jul 2024), a 0.1% fee, a 1-day hold and 5 seeds. **The test period was not used.** Only the inputs change; the label and the Random Forest are Model A's. Three changes were tried one at a time, in the plan's order, with a rule set before running: keep a change only if it raises the median final value **and** is ahead on at least 4 of the 5 seeds.

Over the same days, buy-and-hold turned $1 into **$5.50** and the trend rule into **$9.24**.

| Version | $1 became: median (lowest–highest seed) | Test 2: random traders beaten | Decision |
| --- | --- | --- | --- |
| Model A | $4.33 ($3.32–4.53) | 96% | starting point |
| **A + change a**: velocity and acceleration on the log price | **$4.88** ($2.99–5.42) | 98% | **kept** (ahead on 4 of 5 seeds) |
| A + a + change b: spring stretch in standard deviations | $4.10 ($3.95–6.06) | 96% | dropped (2 of 5) |
| A + a + change c: MACD ÷ price | $2.51 ($2.18–3.99) | 86% | dropped (1 of 5) |
| Model B (control for a and b) | $3.00 ($2.58–3.31) | 84% | control |
| B2: RSI + MACD ÷ price (control for c) | $3.23 ($2.47–3.44) | 92% | control |

**What it shows:**
- **Change a helped a little.** The gain ($4.88 against $4.33) is small next to the seed noise, so it's a lead.
- **The physics inputs beat their control on all 5 seeds.** Model A beat Model B by a median $1.02; A + change a beat Model B by $1.99. On 8 Dec, one train-once run showed only $1.10 against $1.08.
- **Retraining had already removed most of the drift.** The median quarter had 0% of test days outside the training range for every input. In the worst quarter: MACD up to 87%, Velocity 26%, the log-price inputs 1% or less.
- **Change c hurt Model A2 but helped the control** ($3.23 against $3.00). Why is untested.
- **Still not consistent:** in 2022, A + change a made $0.70 against Model A's $0.82, but it did better in 2023 and 2024. It's still behind buy-and-hold and the trend rule.

Full tables: `results/step2_dimensionless/`.

## Step 3 for Model A2: the label (exploratory)

From `notebooks/step3_label.ipynb`, run on 13 Dec. It starts from step 2's version and changes only the label, then the holding period. The yardstick is step 1's: walk-forward inside the training period, a 0.1% fee and 5 seeds. **The test period was not used.**
- **Days:** 1,380, 19 Oct 2020 to 29 Jul 2024. This step stops 2 days earlier than steps 1–2, so a 7-day label stays inside the training period.
- **Gap:** before each test quarter, it equals the label's horizon.
- **Keep rule,** set before running and the same as step 2's: a higher median final value, and ahead on at least 4 of the 5 seeds.
- **Benchmarks over these days:** buy-and-hold turned $1 into **$5.69** and the trend rule into **$9.56**.

| Version | $1 became: median (lowest–highest seed) | Test 2: random traders beaten | Decision |
| --- | --- | --- | --- |
| Step 2 version (Model A's label) | $4.88 ($2.99–5.42) | 98% | starting point |
| + 7 days (k = 1.5 × √(7/5) ≈ 1.77) | $3.40 ($2.40–5.73) | 92% | dropped (2 of 5) |
| **+ first touch** (triple-barrier, 5 days, 1.5 × ATR) | **$6.02** ($4.74–7.24) | 98% | **kept** (5 of 5) |
| + first touch + buy only | $5.34 ($4.80–6.64) | 97% | dropped (2 of 5) |
| + first touch + hold 5 days | $3.65 ($1.91–4.45) | 81% | dropped (0 of 5) |
| Control: first touch, Model B's inputs | $4.69 ($3.66–5.59) | 96% | control |
| Model A, for reference | $4.33 ($3.32–4.53) | 96% | — |

**How often each label calls a buy** (+1 days on the walk-forward days): Model A's label 18.7%, 7 days 19.9%, first touch 23.8%.

**What it shows:**
- **First touch was the biggest gain so far:** ahead on all 5 seeds. It beat buy-and-hold on 4 of the 5 seeds.
- **Buy precision was 26.8%, against a base rate of 23.8%.** That's 3 points above guessing; earlier versions managed about 1.5.
- **The 6 Dec lead for 7 days didn't hold up** under this yardstick.
- **Holding 5 days lost again.**
- **The label helped the control too** ($3.00 → $4.69). The physics inputs still beat it on all 5 seeds (median +$1.17), but by only 2 points in test 2.
- **2022 is still weak:** $0.70 against the control's $0.88.
- **Still behind the trend rule.**

Full tables: `results/step3_label/`.

## Limitations to state

These are draft points for the documentation team's limitations list. The reasons are in [decisions.md](decisions.md) and [failures.md](failures.md).

- **Daily data only;** the model predicts 5 days ahead.
- **One test period** (6 Aug 2024 to 26 Aug 2026) with few signals: Model A said buy on 70 days. A few good or bad weeks move the scores a lot.
- **No trading fees or slippage.** Real profits would be a little lower.
- **A sell signal means cash, not a short sale.** Shorting is a next step.
- **Some inputs are in dollars.** Velocity, acceleration and MACD are dollar amounts, and test-period prices ($54k–$125k) are far above most training prices ($5k–$73k). A Random Forest can't extrapolate beyond the values it trained on. Only RSI and spring stretch are unit-free.
- **Price source:** Yahoo's BTC-USD is an average across many exchanges (from CoinMarketCap), not one exchange's tradeable price.
- **The 5-day label overlaps the train/test boundary slightly** (a small effect over about 2,500 days).
- **Event and news data aren't in the models yet.** They are the abstract's stated novelty and come after the pitch.
- **These are learning models, not ready for trading.**

## Don't quote

- **Dr. Raif's built-in Monte Carlo t-test and its "Ready for deployment" verdict** (cell 6 of his notebook). It resamples the strategy's own returns and tests them against a 10% target. That never compares the model with random trading, and it becomes "significant" just by running more simulations.
- **The classification report and backtest printed inside Dr. Raif's main cell** (Step 3 of `model_A_vs_B.ipynb`). They are a first look only. His backtest also treats a sell signal as a short sale, so it disagrees with the group's cash rule.
- **The best setting on the test period from the ATR table.** Picking the best of 20 on the test period is data snooping (see [failures.md](failures.md)).
- **$1.75 / 98% or any other experiment lead, as a result.**
- **The $6.63 from the leaky indicator.** It's fake by construction; quote it only as a warning.
