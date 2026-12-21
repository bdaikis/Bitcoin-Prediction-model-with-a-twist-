# Results

The testing teams' official results aren't kept in this repo. This page collects every number that is here and says how much weight each one can carry. *Last updated: 18 Dec 2026.*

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
| Sell signals (precision) | 400 (14.25%) | 359 (12.5%) | n/a |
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
- **For thresholds of 1.75 × ATR and above, Bitcoin has more big moves than a bell curve allows.** At 3 × ATR: 10.9% of days, against 4.9% predicted. These are the **fat tails** that financial markets are known for.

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
5. **Leads, not results:** "Random Forest, A + dimensionless indicators" ($1.75, 98%) and "XGBoost, A + all" ($1.24, 95%) beat Model A on the test period. But they scored lower on the practice exams, and many versions were tried, so some scoring high by luck is expected. Confirming them needs data nobody has looked at (an open suggestion in [decisions.md](decisions.md)).

Suggested use (Bhanu to decide): the reply to Dr. Raif, and at most one backup slide for Q&A. Not for the main talk, under Bhanu's 2 Dec scope.

## Step 1 for Model A2: Model A measured with walk-forward tests (exploratory)

> **Corrected 13 Dec:** these numbers used inputs that were still settling in Oct–Dec 2019 (see step 4 below and [failures.md](failures.md)). Read them as a first measurement; step 4 gives the settled ones.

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

The test 1 figures with a fee aren't a fair comparison. Shuffled signals are spread out, so test-1 random traders trade more often and pay more fees. Test 2 hardly changes with the fee, because its random traders make exactly as many trips as the model.

**What it shows:**

- **Retraining matters a lot.** $4.33 against $1.31, and 96% against 64% in test 2. On 8 Dec, Model A was used the "train once" way.
- **The 0.1% fee cuts the final value by about 13%** when holding 1 day ($4.99 without the fee).
- **Holding for the label's 5 days did worse** than holding for 1 day.
- **Test 1 is unfair with a 5-day hold.** Its random traders owned Bitcoin on about 1,183 days against the model's 670 (see [failures.md](failures.md)).
- **Not consistent year to year.** Test 2 by year (hold 1 day): 94% in late 2020, 88.5% in 2021, 62% in 2022, 64% in 2023, 84% in 2024 to July.
- **Buy precision is 19.9%**, against a base rate of 18.7%.
- **Model A mostly acts as a trend follower.** 88% of its buy signals came on days when the price was above its 50-day average, against 55% of all days.
- **The one-line trend rule beat Model A and buy-and-hold** on these days. It was the only simple rule tried.

## Step 2 for Model A2: dimensionless inputs (exploratory)

> **Corrected 13 Dec:** these numbers used inputs that were still settling in Oct–Dec 2019 (see step 4 below and [failures.md](failures.md)). Read them as a first measurement; step 4 gives the settled ones.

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
- ~~**The physics inputs beat their control on all 5 seeds.**~~ **Withdrawn 13 Dec:** with settled inputs, Model A made $3.42 against Model B's $3.67, ahead on only 2 of 5 seeds (step 4). As first measured: Model A beat Model B by a median $1.02; A + change a beat Model B by $1.99. The train-once run of 3 Dec (the one shown on 8 Dec) had only $1.10 against $1.08.
- **Retraining had already removed most of the drift.** The median quarter had 0% of test days outside the training range for every input. In the worst quarter: MACD up to 87%, Velocity 26%, the log-price inputs about 1%.
- **Change c hurt Model A2 but helped the control** ($3.23 against $3.00). Why is untested.
- **Still not consistent:** in 2022, A + change a made $0.70 against Model A's $0.82, but it did better in 2023 and 2024. It's still behind buy-and-hold and the trend rule.

Full tables: `results/step2_dimensionless/`.

## Step 3 for Model A2: the label (exploratory)

> **Corrected 13 Dec:** these numbers used inputs that were still settling in Oct–Dec 2019 (see step 4 below and [failures.md](failures.md)). Read them as a first measurement; step 4 gives the settled ones.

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
| Control: first touch, Model B's inputs | $4.69 ($3.66–5.59) | 96.5% | control |
| Model A, for reference | $4.33 ($3.32–4.53) | 96.5% | — |

**How often each label calls a buy** (+1 days on the walk-forward days): Model A's label 18.7%, 7 days 19.9%, first touch 23.8%.

**What it shows:**

- **First touch was the biggest gain so far:** ahead on all 5 seeds. It beat buy-and-hold on 4 of the 5 seeds.
- **Buy precision was 26.8%, against a base rate of 23.8%.** That's 3 points above guessing; earlier versions managed 1.2 (Model A) and 1.6 (step 2's version).
- **The 6 Dec lead for 7 days didn't hold up** under this yardstick. (The 6 Dec run's own outputs were not saved, so its numbers can't be re-checked; see [decisions.md](decisions.md).)
- **Holding 5 days lost again.**
- **The label helped the control too** ($3.00 → $4.69). As first measured, the physics inputs still beat it on all 5 seeds (median +$1.17), but by only 2 points in test 2. With settled inputs (step 4): +$0.76, ahead on 4 of 5 seeds.
- **2022 is still weak:** $0.70 against the control's $0.88.
- **Still behind the trend rule.**

Full tables: `results/step3_label/`.

## Step 4 for Model A2: more history, and a correction (exploratory)

From `notebooks/step4_more_history.ipynb`, run on 13 Dec. It uses the new file `data/btc_daily_2014.csv` (Yahoo BTC-USD from 17 Sep 2014), which is identical to `data/btc_daily.csv` on every day from 1 Sep 2019.

- **Test days:** every version is tested on exactly step 3's days (1,380 days, 19 Oct 2020 to 29 Jul 2024), with the same quarters, a 0.1% fee, a 1-day hold and 5 seeds.
- **Keep rule:** the same as before.
- **Not used:** the test period.
- **Benchmarks over these days:** buy-and-hold turned $1 into $5.69; the trend rule $9.56.

**A correction to steps 1–3: unsettled inputs at the start of training.**

- **What went wrong:** RSI, MACD and ATR are running averages. Calculated from `data/btc_daily.csv`, which starts on 1 Sep 2019, they had not settled by Oct–Dec 2019. They were well off the values calculated from 2014. At the largest, RSI was off by 14% of its typical size, MACD by 15%, the MACD signal line by 25% and the MACD histogram by 31%. ATR was the exception: under 1%. By Jul 2020 every difference was below one part in a billion. (Recalculated on 17 Dec by `scripts/audit_recheck.py`; the earlier wording left out the histogram and wrongly included ATR.)
- **Why it mattered:** those early rows (73 of them from 20 Oct to 31 Dec 2019) were in every training set of steps 1–3. Removing the error, and changing nothing else, moved step 3's results by −22% to +14% per seed.
- **The re-measure:** with settled inputs (calculated from 2014, learning from 20 Oct 2019 as before):

| Version (settled inputs) | $1 became: median | As first measured (steps 1–3) |
| --- | --- | --- |
| Model A | $3.42 | $4.33 |
| Model B | $3.67 | $3.00 |
| Step 2 version (log-price velocity) | $3.82 | $4.88 |
| Step 3 version (+ first-touch label) | $5.33 | $6.02 |
| Control for step 3's version (no physics inputs) | $4.22 | $4.69 |

- **Steps 2 and 3's keep decisions still hold:** each is ahead on 4 of 5 seeds.
- **Model A no longer beats Model B:** $3.42 against $3.67, ahead on 2 of 5 seeds. The "physics helps on every seed" finding of steps 2–3 is withdrawn.
- **Step 3's version still beats its control:** median +$0.76, ahead on 4 of 5 seeds.
- **The changes are small next to the noise.** Changing the 73 earliest training rows, by under 2% on a typical day, moved results by up to ±22% per seed. Differences of this size between versions shouldn't be trusted without more evidence.

**The two step-4 changes** (starting from step 3's version with settled inputs, $5.33):

| Change | $1 became: median (lowest–highest seed) | Test 2 | Decision |
| --- | --- | --- | --- |
| Learn from Nov 2014 instead of Oct 2019 | $4.11 ($3.05–6.19) | 98% | dropped (1 of 5) |
| MACD ÷ price, tried again | $4.95 ($3.48–5.91) | 97% | dropped (2 of 5) |

**Report only: walking forward through 2016–2020.** The version that learns from 2014 was walked forward from 25 Jan 2016. These years were new to the project. No decision used them.

| Year | Model | Its control (no physics) | Buy-and-hold | Trend rule |
| --- | --- | --- | --- | --- |
| 2016 | $1.82 | $1.39 | $2.46 | $2.29 |
| 2017 | $3.74 | $1.89 | $14.18 | $6.61 |
| 2018 | $0.58 | $0.37 | $0.27 | $0.66 |
| 2019 | $1.12 | $1.24 | $1.87 | $1.86 |
| 25 Jan 2016 – 18 Oct 2020 | **$6.62** | $1.49 | **$29.31** | **$31.03** |

- **The model fell far behind buy-and-hold and the trend rule in the 2017 boom.**
- **In the 2018 crash it lost less than buy-and-hold** ($0.58 against $0.27), but not less than the trend rule ($0.66).
- **The physics inputs helped a lot in these years** ($6.62 against $1.49 for the control).

Full tables: `results/step4_more_history/`.

## Step 5 for Model A2: light Random Forest tuning (exploratory)

From `notebooks/step5_forest_tuning.ipynb`, run on 13 Dec. It starts from Model A2 after step 4 and changes only the forest's settings, one at a time. It uses settled inputs and is tested on step 3's days (1,380 days, 19 Oct 2020 to 29 Jul 2024), with a 0.1% fee, a 1-day hold and 5 seeds. **The test period was not used.**

The rules were set before running:

- **500 trees:** kept if it narrows the spread across the seeds.
- **Other changes:** take the option with the best median, then keep it only if its median is higher and it's ahead on at least 4 of 5 seeds.

Over these days, buy-and-hold turned $1 into $5.69 and the trend rule into $9.56.

| Version | $1 became: median (lowest–highest seed) | Test 2 | Decision |
| --- | --- | --- | --- |
| Model A2 after step 4 (100 trees) | $5.33 ($4.54–6.93) | 98% | starting point |
| **+ 500 trees** | **$5.85** ($5.18–6.02) | 98% | **kept** (spread $2.39 → $0.83) |
| + at least 10 days per leaf (30 did worse) | $5.37 ($4.91–6.22) | 97% | dropped (2 of 5) |
| + 4 inputs per question (7 did worse) | $5.51 ($4.87–5.69) | 98% | dropped (2 of 5) |
| + buy only if P(buy) ≥ 0.40 (0.50 did worse) | $3.91 ($3.18–4.15) | 97% | dropped (0 of 5) |
| Control: 500 trees, no physics inputs | $3.89 ($3.69–4.33) | 93% | control |

**Risk** (median over 5 seeds where relevant; 0.1% fee):

| Strategy | $1 became | Worst fall from a peak (max drawdown) | Sharpe ratio | Days in Bitcoin (of 1,380) |
| --- | --- | --- | --- | --- |
| Model A (settled inputs) | $3.42 | −28% | 1.09 | 438 |
| **Model A2 after step 5** | **$5.85** | **−43%** | **1.42** | 467 |
| Its control (no physics inputs) | $3.89 | −30% | 1.14 | 507 |
| Buy-and-hold | $5.69 | −77% | 1.04 | 1,379 |
| Trend rule (50-day average) | $9.56 | −57% | 1.54 | 756 |

**What it shows:**

- **500 trees cut the seed noise by about two-thirds,** as averaging should.
- **The other settings and the confidence threshold made things worse.** The threshold kept the model in cash too often while Bitcoin rose.
- **With less noise, the physics inputs clearly help Model A2's recipe:** +$1.85 over the control (the median of the five per-seed gaps), ahead on all 5 seeds. (Model A against Model B, with Dr. Raif's recipe, still shows no gain.)
- **Against buy-and-hold:**
  - Model A2 ended about level (ahead on 3 of 5 seeds);
  - its worst fall was much smaller (−43% against −77%);
  - its Sharpe ratio was higher (1.42 against 1.04).
- **The trend rule still leads on money and on Sharpe ratio.**
- **2022 is still weak:** $0.61.

Full tables: `results/step5_forest_tuning/`.

## Step 6 for Model A2: challengers to the Random Forest (exploratory)

From `notebooks/step6_challengers.ipynb`, run on 13 Dec. Same inputs, label, days and yardstick as step 5: settled inputs, the first-touch label, step 3's 1,380 days, a 0.1% fee, a 1-day hold and 5 seeds. **The test period was not used.**

The challengers' settings were fixed before running, not tuned:

- **XGBoost:** 300 trees, 2 questions deep, learning rate 0.05, 80% of days and inputs per tree.
- **Logistic regression:** inputs standardised, balanced class weights.

A challenger would replace the forest only with a higher median **and** ahead on at least 4 of 5 seeds.

| Model | $1 became: median (range) | Test 2 | Buy precision | Max drawdown | Sharpe ratio | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| **Random Forest, 500 trees (Model A2)** | **$5.85** ($5.18–6.02) | 98% | 27.5% | −43% | 1.42 | **stays** |
| XGBoost, held back | $3.46 ($2.94–3.93) | 93% | 27.6% | −36% | 1.11 | doesn't replace it (0 of 5 seeds) |
| Logistic regression | $2.11 (same every seed) | 76% | 28.1% | −33% | 0.83 | doesn't replace it (0 of 5) |
| Buy-and-hold | $5.69 | — | — | −77% | 1.04 | benchmark |
| Trend rule (50-day average) | $9.56 | — | — | −57% | 1.54 | benchmark |

**Physics inputs, by model** (each model against itself without the three physics inputs; report only):

| Model | Gain in $1 became (median of the per-seed gaps) | Seeds ahead |
| --- | --- | --- |
| Random Forest | +$1.85 | 5 of 5 |
| XGBoost | +$0.30 | 3 of 5 |
| Logistic regression | +$0.81 | (no randomness) |

**What it shows:**

- **The Random Forest stays.** Neither challenger beat it on any seed.
- **Precision was almost the same for all three.** The forest's lead comes from *when* it buys.
- **The challengers lost less in 2022** ($0.77 and $0.79, against $0.61), but trailed in every other year.

Full tables: `results/step6_challengers/`.

## Step 7 for Model A2: new physics inputs (exploratory)

From `notebooks/step7_new_physics_inputs.ipynb`, run on 13 Dec. It starts from Model A2 after step 6 and adds new inputs one at a time, with the usual keep rule. It uses step 3's 1,380 days, a 0.1% fee, a 1-day hold and 5 seeds. **The test period was not used.** Every new input passed the look-ahead and units checks.

Over these days, buy-and-hold turned $1 into $5.69 and the trend rule into $9.56.

| Change | $1 became: median (lowest–highest seed) | Test 2 | Decision |
| --- | --- | --- | --- |
| Model A2 after step 6 | $5.85 ($5.18–6.02) | 98% | starting point |
| + spring stiffness θ (60-day fit) | $5.55 ($4.83–5.77) | 98% | dropped (1 of 5) |
| **+ temperature** (Garman–Klass volatility, 14 days) | **$6.79** ($5.46–7.83) | 99% | **kept** (5 of 5) |
| + kinetic energy ½v² | $6.12 ($5.38–7.02) | 99% | dropped (2 of 5) |
| + close location in the day's range | $4.75 ($4.61–5.00) | 97% | dropped (0 of 5) |
| Control: final version without any physics inputs | $3.89 ($3.69–4.33) | 93% | control |

**The whole journey** (same days, retrained every quarter, 0.1% fee; models are the median over 5 seeds):

| Strategy | $1 became | Max drawdown | Sharpe ratio | Days in Bitcoin (of 1,380) |
| --- | --- | --- | --- | --- |
| Model A (settled inputs) | $3.42 | −28% | 1.09 | 438 |
| **Model A2, final** | **$6.79** | **−40%** | **1.54** | 452 |
| Its control (no physics inputs) | $3.89 | −30% | 1.14 | 507 |
| Buy-and-hold | $5.69 | −77% | 1.04 | 1,379 |
| Trend rule (50-day average) | $9.56 | −57% | 1.54 | 756 |

**Trend rule by length** (same days and fee): 20 days $2.90 (Sharpe 0.86); 50 days $9.56 (1.54); 100 days $7.80 (1.39); 200 days $5.69 (1.20).

**Fees** (what $1 became at 0% / 0.1% / 0.25% / 0.5% / 1% per trade):

- Model A2 (67 trips into Bitcoin): $7.75 / $6.79 / $5.57 / $4.00 / $2.05.
- Trend rule (34 trips): $10.22 / $9.56 / $8.64 / $7.30 / $5.21.
- Buy-and-hold: $5.69 with no fee, falling to $5.63 at a 1% fee.

**A physics result:** the spring's half-life (ln 2 / θ) is about **11 days** on a typical day (middle half of days: 8–17 days). On 104 of the 1,745 training days (6.0%) the half-life was 40 days or more: the spring goes slack. Those days come in clusters, in strong rises (Nov 2020 – Jan 2021, Feb–Mar 2024) and at other times too (Jan 2023, Oct–Dec 2023). The chart is capped at 60 days. Chart: `results/step7_new_physics_inputs/spring_half_life.png`.

**What it shows:**

- **Temperature was the biggest gain among the new physics inputs** (+$0.94 on the median). The first-touch label in step 3 gained more (+$1.14).
- **The physics inputs beat their control by +$2.93** (the median of the five per-seed gaps), ahead on all 5 seeds.
- **Against buy-and-hold and the trend rule:**
  - Model A2 beats buy-and-hold on 4 of 5 seeds, with about half the worst fall.
  - It matches the trend rule's Sharpe ratio with a smaller worst fall.
  - But it ends with less money than the trend rule, and it is more sensitive to fees.
- **2022 is still weak:** $0.65.
- **Not a result.** 22 changed versions were tried across steps 2 to 7, on these days (step 2 on 1,382 days, the later steps on these 1,380). The final check below shows these gains did **not** carry over to new days.

Full tables: `results/step7_new_physics_inputs/`.

## Final check of Model A2: the frozen version, scored once

From `notebooks/final_check_model_A2.ipynb`, run on 13 Dec, following a plan committed **before** running (commit `a9c7331`; see [decisions.md](decisions.md)). Nothing was changed after seeing the results.

- **Label:** exploratory. The testing teams didn't produce these numbers. But this is the most trustworthy measure of Model A2 we have, because it was chosen on other days.
- **First check:** the notebook reproduces step 7's per-seed results on the 2020–2024 days.
- **Setup:** median over 5 seeds where relevant; 0.1% fee; 1-day hold; retrained every quarter.

**Stretch (a): 6 Aug 2024 – 26 Aug 2026 (751 days, Model A's test period).** Not fully clean, because it was used for Model A experiments before 8 Dec.

| Strategy | $1 became | Test 2 | Buy precision (base rate) | Max drawdown | Sharpe | Days in Bitcoin |
| --- | --- | --- | --- | --- | --- | --- |
| **Model A2 (frozen)** | **$1.09** ($1.07–1.24) | 59% | 19.4% (17.8%) | −27% | 0.34 | 125 |
| Model A2's control (no physics) | $1.13 ($1.09–1.15) | 69% | 16.3% (17.8%) | −18% | 0.40 | 134 |
| Model A, settled inputs, retrained quarterly | $1.15 ($0.92–1.19) | 77% | 15.9% (14.0%) | −11% | 0.56 | 75 |
| Model A as frozen on 8 Dec (trained once) | $1.04 | 61% | 14.3% (14.0%) | −19% | 0.21 | 69 |
| Buy-and-hold | $1.41 | — | — | −53% | 0.59 | 750 |
| Trend rule (50-day average) | $1.58 | — | — | −26% | 0.92 | 390 |

**Stretch (b): 1 Sep – 12 Dec 2026 (103 brand-new days).** Bitcoin fell from about $78,500 to $47,600.

| Strategy | $1 became | Test 2 | Max drawdown | Sharpe | Days in Bitcoin |
| --- | --- | --- | --- | --- | --- |
| **Model A2 (frozen)** | **$0.95** ($0.95–0.97) | 9% | −5% | −2.97 | 3 |
| Model A2's control | $0.81 ($0.79–0.88) | 18% | −23% | −4.07 | 17 |
| Model A, settled inputs, retrained quarterly | $1.06 ($0.99–1.12) | 89% | −4% | 1.32 | 15 |
| Buy-and-hold | $0.61 | — | −50% | −2.81 | 102 |
| Trend rule (50-day average) | $1.05 | — | −7% | 0.78 | 51 |

**The five frozen questions:**

| Question | (a) | (b) |
| --- | --- | --- |
| 1. Model A2 beats buy-and-hold? | no ($1.09 vs $1.41) | yes ($0.95 vs $0.61) |
| 2. Beats its control on ≥ 4 of 5 seeds? | no (2 of 5) | yes (5 of 5) |
| 3. Beats Model A on ≥ 4 of 5 seeds? | no (2 of 5) | no (0 of 5) |
| 4. Beats the trend rule? | no ($1.09 vs $1.58) | no ($0.95 vs $1.05) |
| 5. Beats ≥ 95% of random traders (test 2)? | no (59%) | no (9%) |

**What it shows:**

- **Model A2's gains on 2020–2024 were mostly overfitting.** On (a) it lost to buy-and-hold, to its control and to Model A. It owned Bitcoin on only 17% of days.
- **Its "wins" in (b) came from sitting in cash during a crash.** On the median seed it owned Bitcoin on 3 of 103 days (4 on two of the five seeds), and every one of those buy signals was wrong.
- **The physics question is not settled.** The physics inputs helped on the training years and in (b), but not in (a).
- **The 50-day trend rule beat buy-and-hold in both stretches,** with about half the worst fall in stretch (a) and far less than half in stretch (b). It is the only idea in this project that held up out of sample. It is still one rule on one market path.

Full tables: `results/final_check/`.

## Step 8: a physics trend family and futures, on Bitcoin and 16 other coins (exploratory)

From `notebooks/step8_trend_family_and_futures.ipynb`, run on 14 Dec. The plan was frozen first (commit `73d251a`; see [decisions.md](decisions.md)): the candidates, costs, data and what counts as "better" were fixed before anything was computed.

- **Costs:** fee 0.1%. Shorts are held as futures, with real Binance perpetual-swap funding.
- **The 16 other coins** were chosen by rule (the top 20 of 12 Nov 2017) and had never been used in this project.
- **The code was checked first:** it reproduces the known trend-rule and buy-and-hold figures, and matches a hand-worked example.

**Strategies:** B0 buy-and-hold; B1 the 50-day trend rule; P1 a blend of 20/50/100/200-day trend signals; P2 = P1 with temperature sizing (hold less when volatility is above its usual level); P3 and P4 = long/short versions of P1 and P2; F1 = long/short on the 50-day average.

| | Bitcoin, 18 Apr 2015 – 12 Dec 2026 | | | Bitcoin, 2020 – Nov 2026 | | | 16-coin panel, 2020 – Nov 2026 | | |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Strategy** | **$1 became** | **Sharpe** | **Worst fall** | **$1 became** | **Sharpe** | **Worst fall** | **$1 became** | **Sharpe** | **Worst fall** |
| B0 Buy-and-hold | $212.91 | 1.03 | −83% | $8.26 | 0.82 | −77% | $2.93 | 0.60 | −86% |
| B1 Trend-50 | $715.63 | 1.43 | −58% | $24.54 | 1.34 | −57% | $7.14 | 0.83 | −61% |
| P1 Blend | $403.30 | 1.37 | −54% | $10.78 | 1.10 | −52% | $4.77 | 0.72 | −65% |
| P2 Blend + temperature | $225.27 | 1.53 | −46% | $8.28 | 1.12 | −46% | $4.65 | 0.79 | −53% |
| P3 Blend long/short | needs shorts | | | $4.92 | 0.71 | −57% | $0.99 | 0.28 | −78% |
| P4 Blend long/short + temperature | needs shorts | | | $7.06 | 0.89 | −42% | $1.77 | 0.41 | −63% |
| F1 Trend-50 long/short | needs shorts | | | $22.87 | 1.06 | −61% | $1.75 | 0.45 | −78% |

**Other windows:**

- **16-coin panel, long-only, Jun 2018 – Dec 2026:** B0 $0.71 (Sharpe 0.35, worst fall −86%); B1 $6.08 (0.69, −61%); P1 $4.94 (0.65, −67%); P2 $5.02 (0.71, −54%).
- **Bitcoin with the CME cost model** (shorts earn a constant 5% a year; 2018 – Dec 2026): B1 $29.98 (Sharpe 1.12, −57%); F1 $42.05 (0.97, −62%); P4 $18.23 (0.97, −42%).

**What it shows:**

- **No candidate passed the frozen rule.** The 50-day trend rule stayed the best method.
- **Shorting made things worse.** On the 16 coins, each long/short version ended far below its long-only version, and shorts were wiped out 18 times. On Bitcoin, the long/short blends were ahead of their long-only versions only in 2022 and 2026. The long/short 50-day rule (F1) was also ahead of the plain rule in 2021 and 2025.
- **The blend lost to the single 50-day rule:** on 11 of the 16 coins, and in every Bitcoin window.
- **Temperature sizing raised the Sharpe ratio and cut the worst fall in all five datasets** (P2 against P1), but made less money on Bitcoin without leverage.
- **Luck check (White's Reality Check):** against the trend rule, p = 0.67 to 0.99; against buy-and-hold, p = 0.11 to 0.47. Nothing is statistically supported.
- **The trend rule against buy-and-hold, for reference:** its Sharpe lead disappears in 1–3% of resampled histories on Bitcoin, 7% on the long-only panel and 17% on the 2020–2026 panel.
- **Holding longs on perpetual swaps is costly.** It cut B1 from $24.54 to $12.72, because Bitcoin funding averaged 11.6% a year over 2020–2026 (30.6% in 2021, 3.4% in 2026).

Full tables: `results/step8_trend_family/`.

## Step 8b (Round 2): temperature sizing on the 50-day trend rule (exploratory, added after seeing results)

From `notebooks/step8b_round2_temperature_on_trend.ipynb`, run on 14 Dec. The idea came from step 8's results, so every number here carries the label **added after seeing results**. The round's plan was still pushed before running (commit `7671b2b`).

- **P5** = the trend rule's position × min(1, typical Temperature ÷ Temperature). No leverage.
- **P6** = the same with the cap at 2 (up to 2× leverage through futures, paying real funding, with wipe-outs modelled).

| Dataset | B1 Trend-50: $1 became / Sharpe / worst fall | P5: $1 became / Sharpe / worst fall | P6: $1 became / Sharpe / worst fall |
| --- | --- | --- | --- |
| 16-coin panel, 2020 – Nov 2026 | $7.14 / 0.83 / −61% | $6.51 / 0.88 / −59% | $6.73 / 0.82 / −71% |
| 16-coin panel, Jun 2018 – Dec 2026 | $6.08 / 0.69 / −61% | $5.85 / 0.74 / −59% | needs futures |
| Bitcoin, Apr 2015 – Dec 2026 | $715.63 / 1.43 / −58% | $415.00 / 1.60 / −54% | needs futures |
| Bitcoin, 2020 – Nov 2026 | $24.54 / 1.34 / −57% | $16.17 / 1.33 / −54% | $29.56 / 1.34 / −61% |
| Bitcoin, CME cost model, 2018 – Dec 2026 | $29.98 / 1.12 / −57% | $22.96 / 1.17 / −54% | $50.55 / 1.21 / −61% |

**What it shows:**

- **P5 earns a Tier 2 (risk-adjusted) win on both panels** by the frozen rule: a higher Sharpe ratio and a smaller worst fall than both baselines. It makes less money than the trend rule in total.
- **Consistency:** against the trend rule, P5 had a smaller worst fall on 16 of 16 coins, a higher Sharpe ratio on 12, and more money on 12. Its worst fall was smaller in all 8 half-periods; its Sharpe ratio was higher in 6 and lower in 2 (in one of the two by less than 0.01).
- **The smaller worst fall is mechanical.** The trend rule held at a constant size equal to P5's average (a control) had an even smaller worst fall than P5 in all three datasets (−53%, −56%, −55% against P5's −54%, −59%, −59%). Holding less always shrinks falls.
- **The Sharpe lead is the real content.** The control's Sharpe ratio is the trend rule's on Bitcoin and within 0.005 of it on the panels; P5's is higher, and P5 ended with more money than the control ($415 against $354 on Bitcoin; $5.85 against $5.42 and $6.51 against $6.26 on the panels). So the timing of the sizing added a little.
- **Not fragile in direction:** with a 7-day or 30-day Temperature, or "typical" over the last 365 days, the Sharpe ratio stayed above the trend rule's in 9 of 9 cases (by 0.02 to 0.12). Counting the frozen version too, that is 12 of 12 (by up to 0.17). Nothing was switched to those versions.
- **Not proven:** the Sharpe-ratio luck check gives p = 0.81 on Panel B (seven candidates), and 0.57 on Panel A and 0.17 on Bitcoin's full history (three candidates each). Alone, P5's Sharpe lead disappears in 28% of resampled histories on the panels.
- **P6 does not pass.** More money on Bitcoin, but worse on the 16 coins, and a deeper worst fall everywhere. No position was wiped out.
- **Trend length (report only):** on Bitcoin the 50-day length was the best of 20/50/100/200. On the 16 coins the 20-day length was best ($8.66 against $6.08, Jun 2018 – Dec 2026). The 100- and 200-day lengths did badly on both.

**How to describe P5:** on paper it earns a little more per unit of risk than the trend rule (Sharpe ratio higher by about 0.05 on the 16 coins). It makes less money in total, and it is not proven.

**Can an edge this small ever be proven?** Not soon. P5's daily returns move almost exactly with the trend rule's (correlation 0.94 on Bitcoin, 0.97 on the panel). For a Sharpe lead of this size to stand two standard errors clear of zero would take roughly **16 years** of Bitcoin data (lead 0.17), or about **110 years** on the panel (lead 0.05). So the paper-trading log can catch a big difference, but it can't settle P5 against the trend rule in a year or two. (A rule of thumb, calculated in `scripts/audit_recheck.py`: years = 8 × (1 − correlation) ÷ lead².)

Full tables: `results/step8b_round2/`.

## Step 9: news, events and the AI feature (exploratory)

From `notebooks/00e_get_news_sentiment.ipynb` and `notebooks/step9_events_and_ai.ipynb`, run once on 14 Dec. The plan was pushed first ([decisions.md](decisions.md)). Fee 0.1%.

**Facts about the news data:**

- 2,722 daily requests to Google News for "bitcoin", 1 Jul 2019 – 12 Dec 2026; 83,006 headlines returned; **44,769** after removing duplicates.
- Headlines per day: about 6 in 2019–2020, 38 in 2026.
- About 96 in 100 headlines carry only a date (95.6% after removing duplicates), so they count one day late.
- FinBERT's average score was −0.03; 54% of headlines are close to neutral (within ±0.2).
- The 7-day tone was −0.10 in the week of the March 2020 crash, −0.19 after the May 2021 crash and −0.29 in the FTX week, against an average of −0.02.

**Does the event block help Model A2?** Bitcoin, 19 Oct 2020 – 12 Dec 2026, median of 5 seeds:

| Model | $1 became | Range over seeds | Sharpe ratio | Worst fall | Buy precision (base 21.3%) | Random traders beaten |
| --- | --- | --- | --- | --- | --- | --- |
| A2 (control) | $6.96 | $5.46–8.42 | 1.17 | −40% | 25.3% | 99.75% |
| A3 = A2 + nine event inputs | $2.63 | $1.99–3.29 | 0.69 | −42% | 21.8% | 91% |
| A2 + sentiment only | $2.81 | $2.47–3.08 | 0.72 | −43% | 23.4% | 94% |
| A2 + market mood only | $4.75 | $3.87–5.50 | 1.00 | −34% | 22.8% | 99% |

Buy-and-hold $4.05; 50-day trend rule $14.29.

- **Dropped by the frozen keep rule:** Model A3 was behind Model A2 on 5 of 5 seeds, over the whole period and in each of the three stretches.
- **How to read this (added 16 Dec, from [why_news_did_not_help.md](why_news_did_not_help.md)):** the event inputs lowered the *money*, not the *prediction score*. Balanced accuracy on the fair days was 33.1% for A3 against 33.7% for A2 (medians of 5 seeds). On the averages of the seeds, 33.1% against 33.6%, the difference is −0.5 points (95% range −4.4 to +3.6). Nine columns of slow random noise in place of the event inputs left $1.72 to $2.43, much the same damage as the event inputs in the same re-run ($1.99 and $2.63). So "news made the model worse" is too strong: this test cannot tell news from noise.
- **The forest used the event inputs** (42% of its importance; the Fed-day flag 0.0%), but using them did not pay.
- **Model A2's $6.96 is not a win.** Most of it comes from its design years (to 29 Jul 2024). After them it lost to buy-and-hold (the final check).

**The AI model as a filter on Bitcoin** (in cash whenever at least 3 of 5 seeds say "sell"), same days:

| Strategy | $1 became | Sharpe ratio | Worst fall | Slid copies beaten (money) |
| --- | --- | --- | --- | --- |
| B1 Trend-50, no filter | $14.29 | 1.28 | −57% | |
| H0: B1 with the Model A2 filter | $6.05 | 1.09 | −52% | 82% |
| H1: B1 with the Model A3 filter | $3.66 | 0.83 | −48% | 42% |
| P1 Blend, no filter | $8.15 | 1.10 | −52% | |
| G0: P1 with the Model A2 filter | $3.93 | 0.91 | −42% | 79% |
| G1: P1 with the Model A3 filter | $2.62 | 0.68 | −47% | 41% |

- **The filter hurt on Bitcoin,** in the whole period and in every stretch.
- **Sell signals carry no information.** Model A2's sell precision was 16.8% (base rate 17.8%). Bitcoin rose 0.09% on average the day after a sell signal, against 0.11% on all days. Long/short on Model A2's signals made $2.00, against $6.96 long-only (Model A3: $0.45 against $2.63). Both sides of this comparison end on 30 Nov 2026, where the funding data ends.
- **Luck check on Bitcoin, 14 candidates, 19 Oct 2020 – 30 Nov 2026:** against the trend rule p = 0.92 (money) and 0.99 (Sharpe ratio). Nothing passed the frozen rule against the trend rule. Two candidates ended with more money (F1 $16.74 and P6 $15.36, against $14.29), but none had a higher Sharpe ratio.

**Round 3: the Bitcoin model as a filter on the 16 coins** (frozen before the run), 19 Oct 2020 – 12 Dec 2026:

| Strategy | $1 became | Sharpe ratio | Worst fall | Frozen rule |
| --- | --- | --- | --- | --- |
| B0 Buy-and-hold | $1.38 | 0.46 | −86% | baseline |
| B1 Trend-50 | $3.22 | 0.64 | −61% | baseline |
| P5 | $3.08 | 0.68 | −59% | Tier 2 |
| X0: B1 with the Model A2 filter | $4.98 | 0.89 | −43% | Tier 1 |
| Y0: P5 with the Model A2 filter | $4.81 | 1.03 | −40% | Tier 1 |
| X1: B1 with the Model A3 filter | $2.76 | 0.64 | −47% | no win |
| Y1: P5 with the Model A3 filter | $3.00 | 0.78 | −44% | Tier 2 |

- X0 beat 95.5% of its slid copies; Y0 97.9%. Luck check (7 candidates) against the trend rule: p = 0.475 (money), 0.17 (Sharpe ratio).
- **Don't quote X0 or Y0 as a win.** The split below shows the lead is overfitting.

**Leads from the "day after" tables (no claims; 17 groups, so one or two stand out by luck):** scheduled Fed decision days +1.16% (63 days), against +0.12% on other days; "greed" days (56–75) +0.28%; the most negative third of news tone +0.25%.

Full tables: `results/step9_events_and_ai/`.

## Step 9b: the AI filter checked, and Round 4 (exploratory, added after seeing results)

From `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb`, run on 14 Dec. 16-coin panel, fee 0.1%.

**Part 1. Round 3 split at 29 Jul 2024, the last day used to design Model A2:**

| 16-coin panel | B1 Trend-50 | X0 | Y0 | X0: slid copies beaten |
| --- | --- | --- | --- | --- |
| Design years, 19 Oct 2020 – 29 Jul 2024: $1 became (Sharpe) | $2.52 (0.73) | $5.64 (1.25) | $4.94 (1.42) | 99.7% |
| After, 30 Jul 2024 – 12 Dec 2026: $1 became (Sharpe) | $1.27 (0.46) | $0.88 (−0.18) | $0.97 (0.02) | 32% |

- **All of X0's lead is in the design years.** After them it lost money while the plain rule made 27%.
- **The signal vanished.** The day after a sell vote the 16 coins averaged −0.13% in the design years (+0.33% on other days), and +0.02% after them (+0.01% on other days).
- **Not a matter of small choices:** with 1 to 5 seeds needed for a sell vote, X0 made $0.82 to $1.00 after the design years, always below $1.27.

**Part 2. Round 4: Bitcoin's own trend as the filter.** Z1 = each coin's 50-day rule, in cash whenever Bitcoin is not above its own 50-day average. Z2 = the same on P5. The plan was frozen (commit `871f869`) before anything was run on days before 19 Oct 2020.

| 16-coin panel | B0 Buy-and-hold | B1 Trend-50 | Z1 | Z2 |
| --- | --- | --- | --- | --- |
| **Unseen block,** 10 Jun 2018 – 18 Oct 2020: $1 became / Sharpe / worst fall | $0.50 / 0.09 / −81% | $1.87 / 0.83 / −38% | $2.54 / 1.14 / −29% | $2.48 / 1.17 / −28% |
| **Whole window,** 10 Jun 2018 – 12 Dec 2026 | $0.71 / 0.35 / −86% | $6.08 / 0.69 / −61% | $13.73 / 0.93 / −54% | $9.97 / 0.93 / −52% |
| Already seen, 19 Oct 2020 – 12 Dec 2026 | $1.38 / 0.46 / −86% | $3.22 / 0.64 / −61% | $5.38 / 0.85 / −54% | $3.99 / 0.82 / −52% |

**What it shows:**

- **Z1 and Z2 pass the frozen rule** (Tier 1 on the unseen block and on the whole window): "better on paper".
- **Breadth (Z1):** more money than the coin's own 50-day rule on 14 of 16 coins (unseen block) and 16 of 16 (whole window). Z2: 14 and 13. Ahead in 6 of 9 calendar years, level in 2020 and 2024, behind in 2025.
- **Timing control:** Z1 beat 98.8% of 1,000 slid copies in the unseen block and 99.5% over the whole window (on money; 95.2% and 98.3% on the Sharpe ratio).
- **Robust to:** a 0.25% fee ($2.40 against $1.75; $10.40 against $4.51) and Bitcoin's trend taken one day late ($2.40; $16.36).
- **Not robust to the length:** with Bitcoin's 100-day average, $2.29 and $15.40. With the 20-day average, $1.65 and $5.34; with the 200-day average, $1.31 and $5.79. Both are below the plain rule.
- **Not proven:** the luck check over nine long-only strategies gives p = 0.41 (money) and 0.28 (Sharpe ratio) against the trend rule over the whole window, and 0.38 and 0.43 in the unseen block. Against buy-and-hold the Sharpe-ratio lead is supported (p = 0.03).
- **Checked twice:** separately written code with plain loops gives the same numbers for B1 and Z1 (`scripts/plain_loop_check_round4.py`, saved on 17 Dec).

**How to describe Z1:** the strongest lead so far. It is a rule for other coins, using Bitcoin's trend as a filter. It is better on paper, passed one test on unseen days, and is not proven. On Bitcoin itself it changes nothing.

Full tables: `results/step9b_checks_and_round4/`.

## Step 10: Model A2 on 16 other coins (exploratory)

From `notebooks/step10_model_A2_on_other_coins.ipynb`, run on 14 Dec. The plan and the "12 of 16" bar were pushed first ([decisions.md](decisions.md)). The same Model A2 recipe, with nothing changed, was trained separately on each of 17 coins (Bitcoin and the 16 of the panel), next to its control (no physics inputs). Fee 0.1%, median of 5 seeds. (The "16 coins together" rows use the average of the 5 seeds' daily returns.)

**Headline counts, the 16 other coins, days after Model A2 was designed (30 Jul 2024 – 12 Dec 2026):**

| Measure | Count | Design years, for comparison |
| --- | --- | --- |
| Model A2 beat buy-and-hold | 12 of 16 | 9 |
| Model A2 beat the 50-day trend rule | 7 of 16 | 6 |
| Model A2 beat 95% of random traders | 1 of 16 (ETH) | not run |
| Model A2 ended above $1 | 7 of 16 | 8 |
| Buy precision above the base rate | 14 of 16 | 15 |
| 50-day trend rule beat buy-and-hold | 13 of 16 | 10 |
| Physics inputs passed the keep rule against the control | 8 of 16 | 4 |
| The control passed it instead | 4 of 16 | 7 |

**The 16 coins together** (each day, the average over the coins), what $1 became / Sharpe ratio / worst fall:

| Period | Buy-and-hold | 50-day trend rule | Control (no physics) | Model A2 |
| --- | --- | --- | --- | --- |
| Days after | $0.72 / 0.10 / −70% | $1.27 / 0.46 / −50% | $0.89 / −0.07 / −43% | $1.10 / 0.28 / −42% |
| Design years | $1.92 / 0.63 / −86% | $2.52 / 0.73 / −61% | $1.87 / 0.70 / −44% | $1.55 / 0.54 / −44% |
| Whole, 19 Oct 2020 – 12 Dec 2026 | $1.38 / 0.46 / −86% | $3.22 / 0.64 / −61% | $1.66 / 0.43 / −44% | $1.69 / 0.45 / −44% |

**What it shows:**

- **No skill carried over.** The 12 of 16 against buy-and-hold just reaches the bar, but 11 of the 16 coins fell and the model is in a coin on about 28% of days. It beat buy-and-hold on 10 of the 11 that fell and on 2 of the 5 that rose. Against random traders (the fair test) the typical coin beat 59%; no skill gives 50%.
- **The trend rule is still ahead:** Model A2 lost to it on 9 of 16 coins and on the 16 together.
- **The physics inputs are not shown to help:** 8 of 16 pass, 4 go the other way, 4 are undecided, and the result for the 16 together flips between periods.
- **One thing repeats:** buy precision is above its base rate on 14 of 16 coins (typically 22% against 17%). The model learns a little about the label everywhere, but not enough to earn money after fees with a 1-day hold.
- **Bitcoin in the same block:** Model A2 $1.03, control $0.90, trend rule $1.51, buy-and-hold $0.72; it beat 75% of random traders.

**How the 17 coins differ (facts about the data, 19 Oct 2020 – 12 Dec 2026):**

| Property | Bitcoin | The 16 others: lowest / middle / highest |
| --- | --- | --- |
| Temperature (average daily Garman–Klass volatility) | 2.8% | 3.6% / 4.6% / 6.5% |
| Correlation of daily returns with Bitcoin | 1 | 0.40 / 0.62 / 0.82 |
| Move when Bitcoin moves 1% (beta) | 1% | 0.84% / 1.08% / 1.17% |
| Days labelled "big rise first" | 21.3% | 14.1% / 18.4% / 22.3% |
| Days with a move beyond 3 standard deviations (a bell curve gives 0.27%) | 1.96% | 1.43% / 1.69% / 1.92% |
| Spring half-life (days for a stretch from the 25-day average to halve) | 13.2 | 6.0 / 9.6 / 12.0 |
| Buy-and-hold: what $1 became | $4.05 | $0.00 / $0.78 / $10.70 |
| Worst fall from a peak | −77% | −99.98% / −96% / −78% |

- Buy-and-hold lost money on 10 of the 16 coins; 4 lost more than 90% from start to end.
- **What the forests relied on is much the same everywhere:** Temperature, MACD or the MACD signal line is the most important input on 15 of 17 coins (12% to 19% each), and velocity and acceleration are the two least important on 16 of 17 (6% to 10%). The four physics inputs took 41% to 51% of the importance.
- **No property explains where the model did better.** The strongest link is trivial: the model's lead over buy-and-hold is biggest where the coin's own buy-and-hold did worst (rank correlation −0.77; next comes the coin's worst fall, −0.625).
- The spring half-life here (13 days for Bitcoin) is measured on 2020–2026; the "about 11 days" quoted earlier came from a different period.

Full tables: `results/step10_other_coins/`.

## Step 11: do the physics inputs change how well the model predicts? (exploratory)

From `notebooks/step11_physics_and_prediction_quality.ipynb`, run on 14 Dec. Bitcoin only. The measure and the verdict rule were pushed first ([decisions.md](decisions.md)). Model A2 against its control (no physics inputs), scored on the label (big rise / neither / big fall), median of 5 seeds.

| Balanced accuracy (guessing = 33.3%) | Model A2 (with physics) | Control (no physics) | Seeds where A2 is ahead | 95% range of the difference | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Fair days,** 30 Jul 2024 – 12 Dec 2026 (861 days with a known outcome, the last on 7 Dec) | 33.7% | 29.6% | 5 of 5 | +0.2 to +8.0 | improve |
| Design years, 19 Oct 2020 – 29 Jul 2024 (1,380 days) | 34.7% | 35.5% | 1 of 5 | −4.5 to +2.2 | no measurable effect |
| Whole period (2,241 days) | 34.9% | 33.8% | 5 of 5 | −1.8 to +3.6 | no measurable effect |

**Fair days in detail** (base rates: big rise 17.3%, big fall 18.8%, neither 63.9%):

| Measure | Model A2 (with physics) | Control (no physics) |
| --- | --- | --- |
| Plain accuracy | 32.6% | 34.5% |
| Big rise: precision / recall / times said | 18.9% / 16.8% / 133 | 15.3% / 16.1% / 156 |
| Big fall: precision / recall / times said | 17.9% / 53.7% / 487 | 14.7% / 32.1% / 355 |
| Neither: precision / recall / times said | 68.8% / 30.7% / 241 | 63.1% / 39.8% / 350 |

**What it shows:**

- **The frozen verdict is "improve", narrowly.** The 95% range of the difference starts at +0.2, and the effect is absent in the design years and over the whole period.
- **Neither model can be told apart from guessing** (added after seeing the verdict). Fair days: Model A2 33.6% (95% range 28.5% to 38.6%), control 29.5% (25.3% to 33.7%). The same holds in the design years and over the whole period.
- **The physics inputs change what the model says.** It calls "big fall" on 487 of 861 fair days against 355, and "neither" less often. Its higher recall for falls comes mostly from saying "fall" more.
- **Precision stays near the base rates** with physics, and slightly below them without.
- **The two models agree on 72% of fair days** (78% in the design years). On the days they disagree the control is right more often (450 against 367, 5 seeds added), because it says "neither" more.
- **Temperature thirds (exploratory):** on the fair days Model A2 led by 2.6 to 4.0 points in each third; in the design years it led only in the hot third.

**How to describe it:** the physics inputs change the model's habits, and on the newest days the model with them scored better than the one without. But that is the difference between guessing level and below it. There is no evidence yet that either model predicts Bitcoin swing points.

Full tables: `results/step11_prediction_quality/`.

## Step 12: building a better swing-point model, Model A4 (exploratory)

From `notebooks/step12_better_model_A4.ipynb`, run on 16 Dec. Bitcoin only. The steps, the keep rule, the kept-back days and the target were pushed first ([decisions.md](decisions.md)). Scores are for prediction, not money; median of 5 seeds.

**The search on the development days** (walk-forward test days 3 Apr 2016 – 29 Jul 2024, 3,040 days; models learn from 4 Apr 2015). Balanced accuracy; guessing = 33.3%:

| Step | Inputs | Median | Seeds ahead | Kept? |
| --- | --- | --- | --- | --- |
| 0. Start: Model A2's inputs, learning from 2015 | 8 | 37.75% | | start |
| 1. Heat and squeeze | 12 | 37.38% | 0 of 5 | dropped |
| 2. Day of the week | 9 | 38.03% | 3 of 5 | dropped |
| 3. Volume | 10 | 38.13% | 5 of 5 | **kept** |
| 4. Trend state | 14 | 38.41% | 2 of 5 | dropped |
| 5. Place in the recent range | 13 | 37.59% | 0 of 5 | dropped |
| 6. Two questions, two forests | 10 | 37.17% | 0 of 5 | dropped |
| 7. A steadier forest (leaf of 20 days) | 10 | 37.91% | 2 of 5 | dropped |

**Model A4** = Model A2's 8 inputs + `Rel_volume` and `Volume_trend`, one forest, learning from 2015.

**The kept-back days, scored once** (30 Jul 2024 – 12 Dec 2026: 861 days with a known outcome, the last on 7 Dec; base rates: big rise 17.3%, big fall 18.8%, neither 63.9%):

| Measure | Model A4 | A4 without physics | Model A2 |
| --- | --- | --- | --- |
| Balanced accuracy | 33.9% | 29.0% | 33.7% |
| Its 95% range (average of seeds) | 29.0% to 37.7% | 25.4% to 33.0% | 28.5% to 38.6% |
| Plain accuracy | 40.2% | 40.8% | 32.6% |
| Big rise: precision / recall / times said | 16.0% / 11.4% / 104 | 10.7% / 7.4% / 103 | 18.9% / 16.8% / 133 |
| Big fall: precision / recall / times said | 19.4% / 41.4% / 349 | 14.7% / 25.3% / 281 | 17.9% / 53.7% / 487 |

**The target: 0 of 3 conditions met.**

| Condition | What happened | Met? |
| --- | --- | --- |
| Balanced accuracy's 95% range wholly above 33.3% | 29.0% to 37.7% | no |
| Beats Model A2, with the range of the difference above zero | −0.2 points; range −3.8 to +3.3 | no |
| Both precisions above their base rates | big rise 16.0% (base 17.3%); big fall 19.4% (base 18.8%) | no |

**When the model predicted well (added after seeing the results):**

| Days | Model A4: balanced accuracy (average of 5 seeds) | 95% range | Against guessing |
| --- | --- | --- | --- |
| Development days, all (3,040) | 38.2% | 35.0% to 41.3% | above |
| Apr 2016 – Oct 2020 (1,660) | 39.0% | 35.1% to 42.8% | above |
| Oct 2020 – Jul 2024 (1,380) | 37.0% | 31.9% to 42.2% | cannot be told apart |
| Kept-back days (861) | 33.4% | 29.0% to 37.7% | cannot be told apart |

- **Year by year:** 2016 50.5%, 2017 36.2%, 2018 31.9%, 2019 39.8%, 2020 33.0%, 2021 39.0%, 2022 36.5%, 2023 30.8%, 2024 38.1%, 2025 32.0%, 2026 35.5%. Above 33.3% in 7 of 11 years. 2016 covers only 273 days.
- **A placebo** (the same recipe fed 10 columns of random numbers, 2 seeds) scored 34.1% and 34.3% on the development days and 31.5% and 31.9% on the kept-back days. So the scoring is not biased.

**The physics comparison:**

- **Kept-back days:** with physics 33.4%, without 29.2% (average of seeds); ahead on 5 of 5 seeds; 95% range of the difference +1.0 to +7.6 points.
- **Development days:** level (38.2% with, 38.4% without; averages of 5 seeds).
- As in step 11, "helps" means "at guessing level instead of below it".

**What Model A4 relies on:** RSI 17.2%, MACD 12.8%, Temperature 12.5%, MACD signal 12.1%, volume trend 11.1%, spring stretch 10.8%, MACD histogram 9.0%, relative volume 5.0%, velocity 5.0%, acceleration 4.4%.

**How to describe it:** no better model yet. Model A4 equals Model A2 on the days that count, and both are at guessing level there. The model family did beat guessing in 2016–2020 and has not clearly done so since.

Full tables: `results/step12_better_model/`.

## Step 13: new information, and the "swing or not?" question (exploratory)

From `notebooks/00f_get_hourly_data.ipynb` and `notebooks/step13_new_information_and_swing.ipynb`, run on 16 Dec. Bitcoin only. The families, the keep rule, the kept-back days and the targets were pushed first ([decisions.md](decisions.md)). Median of 5 seeds unless stated.

**Facts about the new data:** 81,301 hourly bars from Binance's public files, 17 Aug 2017 – 30 Nov 2026; 127 hours missing (0.16%); 10 days with fewer than 20 of their 24 bars. (Step 13 fills in 11 days from the day before: those 10 and the file's first day.) Binance's daily close differs from Yahoo's by 0.09% on a typical day, and the two daily returns have a correlation of 0.99.

**The search on the development days.** Balanced accuracy of the starting model (Model A4's 10 inputs), of each family added to it, and of the best and worst of three noise controls:

| Question (guessing) | Development days | Start | Family: median, seeds ahead | Noise controls | Kept? |
| --- | --- | --- | --- | --- | --- |
| Which first? (33.3%) | Oct 2018 – Jul 2024 | 36.64% | hourly shape 36.83%, 5 of 5 | 36.14% to 39.26% | dropped |
| | | | buying pressure 36.99%, 4 of 5 | | dropped |
| | Jan 2021 – Jul 2024 | 35.15% | funding 35.28%, 4 of 5 | 33.16% to 36.69% | dropped |
| Swing or not? (50%) | Oct 2018 – Jul 2024 | 56.64% | heat and squeeze 56.35%, 0 of 5 | 55.84% to 56.69% | dropped |
| | | | hourly shape 56.92%, 4 of 5 | | **kept** |
| | | | buying pressure 57.13%, 5 of 5 | | **kept** |
| | Jan 2021 – Jul 2024 | 51.59% | funding 52.68%, 5 of 5 | 50.56% to 52.35% | **kept** |

- **Which first?:** no family kept, so there is no Model A5. All three families were stopped by the noise control.
- **Swing or not?:** **Model S1** = Model A4's inputs + hourly shape + buying pressure + funding (20 inputs), learning from Feb 2020.

**Model S1 on the kept-back days, scored once** (30 Jul 2024 – 30 Nov 2026: 849 days with a known outcome, the last on 25 Nov; base rates: swing 35.8%, neither 64.2%):

| Measure | Model S1 | S1 without physics |
| --- | --- | --- |
| Balanced accuracy (median) | 54.1% | 51.3% |
| Average of seeds, with 95% range | 54.2% (49.5% to 59.2%) | 51.4% (46.6% to 56.1%) |
| Plain accuracy | 56.3% | 56.1% |
| "Swing": precision / recall / times said | 40.4% / 46.4% / 349 | 37.6% / 34.2% / 275 |
| "Neither": recall | 61.8% | 68.4% |

**The target: 0 of 2 conditions met, both narrowly.**

| Condition | What happened | Met? |
| --- | --- | --- |
| Balanced accuracy's 95% range wholly above 50% | 49.5% to 59.2% | no |
| "Swing" calls right more often than the base rate, with the range of the gap above zero | 40.4% against 35.8%; gap −0.5 to +11.9 points | no |

**Follow-ups (added after seeing the results):**

| Days | Model S1 (average of 5 seeds) | One-line rule: "swing if this week was hotter than this fortnight" |
| --- | --- | --- |
| Development days (1,276) | 53.3% (48.8% to 57.9%) | 51.6% (47.2% to 55.9%) |
| Kept-back days (849) | 54.2% (49.5% to 59.2%) | 53.3% (48.3% to 58.1%) |
| All its test days, Jan 2021 – Nov 2026 (2,125) | 53.9% (50.5% to 57.3%) | 52.2% (48.8% to 55.5%) |

- **Year by year, Model S1:** 2021 59.3%, 2022 52.6%, 2023 45.7%, 2024 55.9%, 2025 56.4%, 2026 55.1%. Above 50% in 5 of 6 years.
- **The physics comparison:** +2.8 points with the physics inputs (95% range +0.1 to +5.6), ahead on 5 of 5 seeds.
- **What Model S1 relies on most:** MACD 10.0%, MACD signal 8.8%, RSI 8.7%, Temperature 8.6%, funding change 8.4%. The seven hourly inputs take 19.7% together.

**How to describe it:** "swing or not?" is the first question where a model leans above guessing (about 54% against 50%), in most years. It did not pass the test set for it, and a one-line rule does almost as well. For "which first?", nothing has beaten guessing on recent days.

Full tables: `results/step13_new_information/`.

## Step 14: the news and event inputs on the "swing or not?" question (exploratory)

From `notebooks/step14_news_on_the_swing_question.ipynb`, run on 18 Dec. Bitcoin only. The families, the keep rule and what would follow were pushed first ([decisions.md](decisions.md), commit `062bf79`). The idea was the user's: copy Model S1, add Model A3's news and event inputs to the copy, and test it.

**The search on the development days** (31 Jan 2021 – 29 Jul 2024, 1,276 days). Balanced accuracy, median of 5 seeds; guessing = 50%. Each family is added to Model S1's 20 inputs on its own.

| Added to Model S1 | Median | Against Model S1 | Seeds ahead | Best noise control of its width | Result |
| --- | --- | --- | --- | --- | --- |
| Nothing: Model S1 itself | 53.40% | | | | start |
| All nine of Model A3's event inputs | 51.96% | −1.44 | 0 of 5 | 53.64% | dropped |
| News tone (FinBERT), 2 inputs | 53.00% | −0.40 | 1 of 5 | 53.32% | dropped |
| News attention, 2 inputs (new) | 52.58% | −0.81 | 1 of 5 | 53.32% | dropped |
| Mood and markets, 6 inputs | 51.73% | −1.66 | 0 of 5 | 56.64% | dropped |
| Fed calendar, 2 inputs | 53.40% | 0.00 | 2 of 5 | 53.32% | dropped |

- **No family was kept, so there is no Model S2.** Model S1 stands as it was.
- **The kept-back days were not opened.** They have still been used twice, not three times.
- **The copy that was asked for did worse than Model S1:** 51.96% against 53.40%, behind on all 5 seeds.
- **Random numbers did as well or better.** 4 of the 9 noise controls scored above Model S1. One set of six random columns scored 56.64%, which is 3.25 points above it. No real family came near that.
- **So these 1,276 days cannot tell a 3-point gain from luck.**
- **Check:** the starting model's predictions equal Model S1's saved predictions on all 1,276 days, for all 5 seeds.

**How to describe it:** the news and event inputs have now been tried on both questions, "which first?" (step 9) and "swing or not?" (here), with a control each time. They helped on neither. This is a result on the development days only.

## Step 15: how many inputs should a tree be offered at each question? (exploratory)

From `notebooks/step15_inputs_offered_per_question.ipynb`, run on 18 Dec. Bitcoin only, development days only (31 Jan 2021 – 29 Jul 2024, 1,276 days). The settings and the rules were pushed first ([decisions.md](decisions.md), commit `7159582`). The question was the user's: "can't each tree take in every input?"

A tree is normally offered only a few inputs at each yes/no question (the square root of how many there are). Here that number was raised to half, and to all. Balanced accuracy for "swing or not?", median of 5 seeds; guessing = 50%.

| Offered at each question | Model S1 (20 inputs) | Model S1 + nine event inputs (29) | Three copies with nine random columns | Average gap of those three to Model S1 |
| --- | --- | --- | --- | --- |
| Standard: 4 of 20, or 5 of 29 | 53.40% | 51.96% | 52.76%, 52.52%, 53.64% | −0.42 points |
| Half: 10 of 20, or 14 of 29 | 53.03% | 50.71% | 52.18%, 52.32%, 53.12% | −0.49 |
| All: 20 of 20, or 29 of 29 | 52.87% | 51.00% | 52.56%, 52.61%, 52.93% | −0.18 |

- **Offering more inputs did not make Model S1 better.** Half: 0.37 points lower, ahead on 2 of 5 seeds. All: 0.52 lower, ahead on 0 of 5. The standard setting was the best of the three.
- **The news copy did not catch up.** It was behind Model S1 by 1.44, 2.32 and 1.88 points, and behind on all 5 seeds at every setting.
- **So the news copy's gap is not dilution.** If the news columns only crowded out the useful inputs, the gap would shrink as more inputs are offered. It did not.
- **Dilution itself is small:** nine random columns cost a few tenths of a point on average, and least with every input offered.
- **The news and event inputs cost more than random columns** *(added after seeing the result)*. At every setting the news copy's median was below all three random-column copies. A random-column copy was ahead in 42 of 45 seed-by-seed comparisons. The same three sets of random columns are used at every setting, so this is a hint, not proof. **Step 16 then tested it with 30 sets, and it did not hold for the news inputs as a whole** (see below).
- **Check:** at the standard setting all 25 runs reproduce step 14's scores exactly.
- **The kept-back days were not opened.** Model S1 keeps its standard setting.

**How to describe it:** showing every tree every input does not help, and the news inputs do not fail because they are crowded out or crowd others out. Whether they do more harm than random numbers was left open here; step 16 found that, as a whole, they do not clearly do so.

## Step 16: how far do random columns move Model S1? (exploratory)

From `notebooks/step16_noise_range_for_model_S1.ipynb`, run on 18 Dec. Bitcoin only, development days only (31 Jan 2021 – 29 Jul 2024, 1,276 days). The kinds of random column, the number of sets and the rule were pushed first ([decisions.md](decisions.md), commit `456fc5c`). 750 runs: 30 sets of random columns of each kind and width, added to Model S1, 5 seeds each.

**What random columns do to Model S1** (each set's median of 5 seeds, minus Model S1's 53.40%):

| Kind of random column | Columns | Lowest | Middle | Highest | Average | Sets above Model S1 |
| --- | --- | --- | --- | --- | --- | --- |
| Slow (as in steps 13 to 15) | 2 | −1.61 | −0.37 | +1.00 | −0.38 | 7 of 30 |
| Slow | 6 | −2.21 | −0.21 | +3.25 | −0.11 | 13 of 30 |
| Slow | 9 | −1.71 | −0.64 | +0.73 | −0.55 | 6 of 30 |
| Very slow (like the news tone) | 6 | −2.02 | −0.35 | +1.69 | −0.22 | 11 of 30 |
| Very slow | 9 | −2.67 | −0.54 | +1.08 | −0.53 | 11 of 30 |

**Where each step 14 family falls among them.** The rule: "worse than random columns" if at most 1 of the 30 sets scores below it; for 6 or 9 inputs, against both kinds.

| Family added to Model S1 | Against Model S1 | Sets below it, slow kind | Sets below it, very slow kind | Verdict |
| --- | --- | --- | --- | --- |
| All nine of Model A3's event inputs | −1.44 | 1 of 30 | 5 of 30 | no different from random columns |
| News tone (FinBERT), 2 inputs | −0.40 | 14 of 30 | not run at this width | no different |
| News attention, 2 inputs | −0.81 | 8 of 30 | not run | no different |
| Mood and markets, 6 inputs | −1.66 | 1 of 30 | 1 of 30 | **worse than random columns** |
| Fed calendar, 2 inputs | 0.00 | 23 of 30 | not run | no different |

- **The AI news tone behaves like random numbers:** 14 random sets scored below it and 16 above.
- **The copy with all nine inputs is at the low end, not clearly beyond it.** Against very slow random columns, 5 of 30 sets scored lower still.
- **"Mood and markets" is the one family that came out worse,** against both kinds. Five families were compared, so one in a tail is not surprising: a lead, not a proven harm.
- **Random columns cost a little on average** (0.1 to 0.6 points) and scatter widely, from 2.67 points below Model S1 to 3.25 above.
- **This corrects step 15's hint.** Three sets of random columns were too few: the news inputs as a whole are not shown to do more harm than random numbers.
- **Checks:** sets 1 to 3 of the slow kind reproduce step 14's nine noise controls exactly (45 runs); one set trained again gives exactly its saved score.
- **No model changes, and the kept-back days were not opened.**

**How to describe it:** on these days, adding the AI news tone to Model S1 did what adding random numbers does. Adding all nine news and event inputs lowered it by about as much as the unluckier sets of random numbers do.

## Step 17: Models A2 and A4's inputs, trained exactly like Model A (exploratory)

`scripts/step17_same_setup_as_model_A.py`, outputs in `results/step17_same_setup_as_model_A/`. Plan frozen first in [decisions.md](decisions.md) (commit `7eb808a`; the Model A3 part, added after seeing the result, in commit `f273ff9`). Every version uses Model A's data file, label, days, single training run and forest; only the inputs change. Scored on Model A's 751 test days (6 Aug 2024 – 26 Aug 2026); 5 seeds each. Model A4's two versions trained on 1,742 days, not 1,752: their 10 earliest training days have no 60-day volume history.

**Check passed:** with seed 42, the script reproduces the frozen Model A and Model B predictions on 751 of 751 test days.

| Version | Inputs | Balanced accuracy, seed 42 | Average of 5 seeds | 95% range |
| --- | --- | --- | --- | --- |
| Model A | 7 | 34.27% | 35.07% | 30.7% to 39.7% |
| Model B (no physics) | 4 | 31.63% | 32.07% | 27.6% to 36.6% |
| Model A2's inputs | 8 | 36.12% | 36.35% | 31.4% to 41.3% |
| Model A4's inputs | 10 | 32.56% | 33.32% | 28.8% to 37.7% |
| Model A4's inputs, no physics | 6 | 29.52% | 32.31% | 27.7% to 37.2% |
| Model A3's inputs (AI/news; added after seeing the result) | 17 | 35.46% | 36.11% | 31.2% to 41.5% |

Guessing scores 33.3%. No version's 95% range is wholly above it.

| Difference (average of 5 seeds) | Points | 95% range | Seeds ahead | Verdict (rule fixed in the plan) |
| --- | --- | --- | --- | --- |
| Model A2's inputs minus Model A | +1.27 | −1.1 to +3.7 | 5 of 5 | cannot be told apart |
| Model A4's inputs minus Model A | −1.76 | −5.9 to +2.2 | 0 of 5 | cannot be told apart |
| Model A2's inputs minus Model B | +4.28 | +0.9 to +8.0 | 5 of 5 | ahead |
| Model A4's inputs minus its no-physics version | +1.01 | −2.3 to +4.1 | 3 of 5 | cannot be told apart |
| Model A minus Model B | +3.01 | +0.2 to +6.5 | 5 of 5 | ahead |
| Model A3's inputs minus Model A2's inputs (added after seeing the result) | −0.24 | −4.3 to +4.2 | 1 of 5 | cannot be told apart |

**Precision** (median of 5 seeds; base rate 13.98% for both rise and fall): Model A 15.38% rise, 14.87% fall; Model B 12.82%, 12.57%; Model A2's inputs 17.11%, 15.24%; Model A4's inputs 16.15%, 12.46%; Model A4's inputs without physics 15.08%, 11.11%; Model A3's inputs 15.20%, 15.14%. All in `precision.csv`.

**How to read it:**

- **Trained the same way, Model A2's inputs score highest** (36.35%), ahead of Model A on all 5 seeds. But the range of the difference includes zero, so it cannot be told apart from Model A.
- **Model A3's AI/news inputs did not help either** (added after seeing the first result, so the AI/news model could join the presentation graph): 0.24 points below Model A2's inputs, ahead on 1 of 5 seeds, cannot be told apart.
- **Model A4's volume inputs did not help here.** Model A4's inputs score below Model A on all 5 seeds, though this too cannot be told apart from luck.
- **The physics inputs help on these days.** Model A beats Model B, and Model A2's inputs beat Model B; both ranges are wholly above zero. With 5 seeds the Model A against Model B gap (+3.01, +0.2 to +6.5) clears zero; the single frozen run (+2.64, −0.9 to +6.8) did not.
- **So Models A2 and A4 looked worse than Model A mainly because of how they were trained and scored,** not because of their inputs. With Model A's method, Model A2's inputs do at least as well.
- **Limits:** one stretch of 751 days, already looked at in earlier steps; Model A's method has no gap between training and test days. A check, not a new model: nothing changes.

## Graphs for presenting: each model against its baseline (18 Dec; drawn from saved results)

Two graphs in `results/presentation_graphs/`, drawn by `scripts/make_presentation_graphs.py` and written for a general audience. Since 18 Dec they draw step 17's results: every model trained and tested exactly like Model A, on the same 751 test days, with only the inputs different. Nothing was retrained for the graphs. Every number drawn is listed in `numbers_behind_the_graphs.csv`, and the counts below are in `summary.txt`. Earlier the same day the graphs used each model's own method and days; those numbers stay below as cross-checks.

- **Baselines:** each baseline differs from its model in one thing only (decided 18 Dec, see [decisions.md](decisions.md)). Models A and A2: Model B (no physics). Model A3, the AI/news model: Model A2.
- **Model A4** is left out (asked for on 21 Dec). Its step 17 numbers stay in the step 17 section above.
- **"Unlikely to be luck"** in graph 1 means the 95% range of the difference is wholly above zero; "could be luck" means it includes zero.
- **Each graph has a "Who's who" key** under it: one plain-language line per model (the text is in the script's `WHO` list).
- **Model S1** is left out (asked for on 18 Dec). Its numbers stay in steps 13 to 16 above.

| Graph | What it shows |
| --- | --- |
| `1_accuracy_vs_baseline.png` | Each model beside its baseline, with 95% ranges, the guessing line, and the difference in points. Physics raised the score in 2 of 2 models (Models A and A2), and the range clears zero in both. Model A3 scores 0.24 points below Model A2. No model's range is wholly above guessing (0 of 3) |
| `2_precision_vs_chance.png` | For each kind of call, how often it was right minus how often that move happens anyway, for the model and its baseline. 6 of 6 kinds of call beat chance; the largest margin is 3.1 points |

**Model A3 against Model A (cross-check, not drawn).** For a short time on 18 Dec, Model A was Model A3's baseline in these graphs. It was switched back to Model A2 the same day, because Model A differs from Model A3 in several ways at once. The comparison is kept here as a cross-check and is still printed in `summary.txt`. These are new numbers. They were worked out from Model A3's daily predictions saved by step 9 (5 runs) and Model A's frozen prediction file, on Model A's 751 test days (6 Aug 2024 to 26 Aug 2026), with the same 95% range method as the later steps. Each model is scored on its own question: Model A on the close in 5 days, Model A3 on which level is touched first. Both have three outcomes, so guessing scores 33.3% for both.

| | Model A (baseline) | Model A3 (AI/news) | Model A3 minus Model A |
| --- | --- | --- | --- |
| Balanced accuracy | 34.27% (1 run) | 33.89% (average of 5 runs) | −0.38 points |
| 95% range | 29.8% to 39.1% | 28.7% to 39.4% | −5.8 to +4.8 |
| Runs ahead of Model A | | 1 of 5 | |

- **Cross-check, both on the same question:** on "which level is touched first", Model A scores 34.13% and Model A3 33.89%. On "where is the close in 5 days", Model A scores 34.27% and Model A3 34.33%.
- **How to read it:** Model A3 cannot be told apart from Model A. Its nine AI/news and event inputs, and everything else that changed from Model A to Model A2, did not make it predict better on these days.

**Are Models A2 and A4 worse than Model A? (cross-check, not drawn, 18 Dec).** In graph 1, Model A scores a little higher than Models A2 and A4, but on different days and a different question. `scripts/compare_with_model_A.py` scores all three on Model A's 751 test days and on the same question, from their saved daily predictions (output: `results/presentation_graphs/compare_with_model_A.txt`). Nothing was retrained.

| Scored on | Model A | Model A2 (average of 5 runs) | Model A4 (average of 5 runs) |
| --- | --- | --- | --- |
| Which level is touched first (A2 and A4's question) | 34.13% | 33.52%: −0.61 points (−6.2 to +4.8); ahead on 0 of 5 runs | 32.77%: −1.36 points (−6.5 to +3.7); ahead on 0 of 5 runs |
| Where the close is in 5 days (Model A's question) | 34.27% | 33.47%: −0.81 points (−7.3 to +5.4); ahead on 0 of 5 runs | 33.28%: −0.99 points (−6.8 to +4.8); ahead on 2 of 5 runs |

- **How to read it:** on the same days and question, Models A2 and A4 score slightly below Model A, but every 95% range of the difference includes zero. So none of the three can be told apart from the others, and none is clearly above guessing (33.3%).
- **Why the later models did not pull ahead:** their changes were chosen because they helped on the development days (up to 29 Jul 2024). On new days that gain did not carry over. Model A's recipe was never tuned, so it carries no such selection.

**The version with the most physics inputs (not drawn; it was graph 5 of the first set).** Models A2, A3 and A4 all have 4 physics inputs; Model A has 3. The most ever put in one version is 8: step 12 added four "heat and squeeze" inputs to Model A2's inputs. It was scored only on step 12's development days, where it had a median of 37.4% against 37.7% with 4 physics inputs, and was ahead on 0 of 5 runs, so it was dropped. Those days were looked at while building, so their scores run higher than on new days, and no 95% range was saved for this comparison.

**One new number (cross-check, not official):** the balanced accuracy of Models A and B was not on this page before. It is worked out from the two frozen prediction files, on their 751 test days, with the same 95% range method as the later steps. The files themselves were not changed.

| | Model A (with physics) | Model B (no physics) | Model A minus Model B |
| --- | --- | --- | --- |
| Balanced accuracy (guessing = 33.3%) | 34.27% | 31.63% | +2.64 points |
| 95% range | 29.8% to 39.1% | 26.7% to 36.5% | −0.9 to +6.8 |

**How to read it:** Model A scores above Model B, but the range of the difference includes zero, and both models' ranges include guessing. So on the 8 Dec models alone, the physics inputs cannot be told apart from luck.

**Say this when showing the graphs:** Models A2, A3 and A4 are scored on the same 861 newest days, and those days have been used more than once, so their results are not independent.

## Two method checks, re-run with saved code (18 Dec; checks, not results)

Both were first run on 14 Dec, but their code and output were not saved, so the 17 Dec audit marked them *to confirm*. They were written again as scripts. The settings were committed before the full runs (commit `da4bdad`), and only a small trial on other random seeds was looked at first. Outputs: `results/method_checks/`.

### Does the luck check work? (`scripts/check_luck_check_on_simulated_data.py`)

The luck check was run on made-up worlds where the truth is known. Each world has 2,234 days. The baseline is the real 50-day trend rule's daily returns, resampled in blocks. Seven candidates each move with the baseline (correlation 0.9) and have the same true average and the same true size of swings. In two of the three scenarios, one candidate is given a real extra return. An **alarm** means the check said "probably not luck" (p below 0.05).

| One candidate's true extra return | The same as a Sharpe-ratio lead of | Worlds | Alarms, money check | Alarms, Sharpe check |
| --- | --- | --- | --- | --- |
| None (every alarm is a false alarm) | 0.00 | 120 | 8 (6.7%) | 7 (5.8%) |
| +10 points a year (a small edge) | 0.25 | 120 | 21 (17.5%) | 20 (16.7%) |
| +50 points a year (a large edge) | 1.25 | 120 | 120 (100.0%) | 120 (100.0%) |

- **False alarms: about as often as they should be.** A sound check alarms in 5% of worlds with no real edge, which would be 6 of 120. It gave 8 and 7. With only 120 worlds, the true rate could be anywhere from 2.9% to 12.7% (money) or 2.4% to 11.6% (Sharpe ratio). If the true rate were exactly 5%, 8 or more alarms would still turn up in 25% of such experiments. So this run cannot tell the check from a sound one, and it cannot rule out that it alarms a little too often. *(This follow-up was added after seeing the result: `scripts/check_luck_check_follow_up.py`.)*
- **A large edge is always found:** 120 of 120.
- **A small edge is mostly missed:** 99 of 120 worlds (money) and 100 of 120 (Sharpe ratio). A Sharpe lead of 0.25 is bigger than the 0.17 that P5 showed against the trend rule on Bitcoin's full history. So a "no alarm" from the luck check does not prove there is no edge. It says any edge is too small to see in this much data.
- **What this means for the project.** Its conclusions rest on luck checks that did **not** alarm (nothing beat the trend rule). A check that may alarm slightly too often makes a missing alarm more telling, not less.
- **Not the same numbers as on 14 Dec.** The earlier sentence said "a false alarm in 2% of 120 simulated worlds". That run's code was not saved, so the two cannot be compared. The numbers above replace it.
- **Limits:** one way of building made-up worlds, one correlation (0.9), 120 worlds per row.

### Does step 11's scoring code give guessing the right score? (`scripts/check_scoring_on_random_predictions.py`)

Guessing should score 33.33% balanced accuracy however it guesses. The notebook's own scoring function was given 1,000 sets of made-up predictions of each kind, on the real test days.

| Made-up predictions | Fair days (861) | Design years (1,380) | Whole period (2,241) |
| --- | --- | --- | --- |
| Any answer, 1 in 3 each | 33.33% | 33.31% | 33.32% |
| Answers drawn at the real base rates | 33.32% | 33.30% | 33.35% |
| Model A2's own answers, shuffled in time | 33.43% | 33.35% | 33.32% |
| Always "neither" | 33.33% | 33.33% | 33.33% |

- **Passed.** The furthest average is 0.10 points from 33.33%, or 1.7 standard errors. The pass mark, fixed beforehand, was 3.
- **How far a single set of guesses can stray** (the middle 95% of the shuffled-model sets): 29.9% to 36.8% on the fair days, 30.6% to 36.3% in the design years, 31.1% to 35.6% over the whole period.
- **Model A2's real scores sit inside those ranges** (seed 42: 33.72%, 34.69% and 34.89%). That agrees with step 11: its balanced accuracy cannot be told apart from guessing. *(Noticed after the run; it is a by-product, not the purpose of the check.)*
- **Plain accuracy is no use here:** always saying "neither" scores 63.9% plain accuracy on the fair days, and 33.33% balanced accuracy.

## Audit of the numbers in these docs (17 Dec; a check, not a result)

<!-- audit: skip -->

From `scripts/audit_doc_numbers.py`, `scripts/audit_recheck.py` and `scripts/plain_loop_check_round4.py`. Their outputs are in `results/doc_number_audit/`. The reason: from 17 Dec every number must come from code that was run ([decisions.md](decisions.md)), so the numbers already written were checked.

**Check 1: matching by code.** The script reads every number in the docs and looks for it in the saved result files, the notebooks' saved outputs, the data notes and the code.

| Doc | Numbers checked | Confirmed | Found, but not beside its neighbours | Too short to check | Not found |
| --- | --- | --- | --- | --- | --- |
| `docs/results.md` | 1,873 | 780 | 207 | 886 | 0 |
| `docs/decisions.md` | 497 | 92 | 63 | 340 | 2 |
| `docs/method.md` | 232 | 23 | 29 | 179 | 1 |
| `docs/progress.md` | 102 | 23 | 27 | 52 | 0 |
| `docs/failures.md` | 162 | 20 | 27 | 113 | 2 |
| `docs/glossary.md` | 80 | 13 | 12 | 55 | 0 |
| `docs/why_news_did_not_help.md` | 445 | 143 | 64 | 237 | 1 |
| `docs/how_model_A3_works.md` | 106 | 9 | 39 | 58 | 0 |
| `docs/models_in_the_graphs.md` | 9 | 0 | 3 | 5 | 1 |
| `docs/people.md` | 8 | 3 | 2 | 3 | 0 |
| `README.md` | 36 | 5 | 5 | 26 | 0 |
| `CLAUDE.md` | 1 | 0 | 0 | 1 | 0 |
| `paper_trading/README.md` | 16 | 3 | 4 | 9 | 0 |
| **All docs** | 3,567 | 1,114 | 482 | 1,964 | 7 |
| *Control: made-up numbers, 3 digits or more* | 9,618 | 915 | 6,635 | 0 | 2,068 |
| *Control: made-up numbers, 1 or 2 digits* | 11,784 | 0 | 0 | 11,743 | 41 |

Code-made numbers read: 114,343, in 15,689 rows, columns and printed lines. 47 day-by-day tables were left out as raw material. Whole numbers below 10 are not checked at all: they match everything. Copied by code from `results/doc_number_audit/summary.csv` (last run 18 Dec).

- **Being found proves little.** The last two rows are the control: made-up numbers, one to three steps of the last digit away from each real one. Short made-up numbers were found almost every time, because the repo holds so many code-made numbers that a short one always matches something.
- **"Confirmed" asks for more:** the number must sit in the same row of code output as at least two of its neighbours in the doc. Some made-up numbers pass even this.
- **The numbers still "not found" are not errors:** "about 860 days" in three places (the code says 861 scored days), an example price of $100,000 in method.md, and the two request counts of a one-off event in failures.md.
- **So this check is a net with wide holes.** It can catch a mistyped long number. It cannot check a short one such as "12 of 16". The second check is the one that matters.

**Check 2: eleven independent readers.** Each was an AI sub-agent given one part of the docs and the saved outputs. Each was told to trace every number to its source row, to recompute anything derived with code, and never to do arithmetic in its head. Every flag they raised was then re-checked by code (`results/doc_number_audit/recheck.txt`) before a doc was changed.

**What was found and corrected:**

| Kind of problem | Examples (old → corrected) |
| --- | --- |
| Rounded twice | Worst fall of the 16 coins −87% → −86% (the saved value is −86.499; the notebook printed −86.50, and that was rounded again). Lowest "big rise" share 14.2% → 14.1%. Luck-check p 0.48 → 0.475. Random traders beaten 100% → 99.75% |
| An exact half, rounded down by Python | 14.2% → 14.25%; 88% → 88.5%; 96% → 96.5% |
| A day count beside the wrong end date | "861 days" and "849 days" count the days with a known outcome. Those end 5 days before the period's last day |
| A sentence wider than its table | "Temperature was the biggest single gain in the plan" (step 3's first-touch label gained more). "The trend rule stays ahead even at a 1% fee" (it falls behind buy-and-hold at 1%). "Exactly the trend rule's Sharpe ratio". "12 of 12 cases". "Shorts helped only in 2022 and 2026". Model A3 "sits inside" the slow-noise range |
| An average under a "median" heading | Model A4's and Model S1's follow-up tables (now labelled) |
| No code behind it; recomputed and confirmed | Step 8b's correlations (0.94 and 0.97) and its "16 years" and "110 years". Z1's $3.89 and $1.38 in decisions.md. The plain-loop second calculation of step 9b |
| No code behind it; recomputed and corrected | "RSI, MACD and ATR up to about 14–25% off" → RSI 14%, MACD 15%, MACD signal line 25%, MACD histogram 31%, ATR under 1% |
| No code behind it; cannot be reproduced | The luck-check simulation and the random-prediction check in [method.md](method.md): marked *to confirm* on 17 Dec, then run again from saved code on 18 Dec (section above) |

**Every balanced-accuracy, precision, recall and dollar figure in the results tables matched its saved file.** The wrong table cells were all rounding slips.

**What could not be checked:**

- Numbers from runs whose outputs were never saved: the 6 Dec horizon run, and one figure from the 30 Nov trial run. They are marked in [decisions.md](decisions.md) and [failures.md](failures.md).
- Quotes from documents outside the repo (the Task Briefs, the slide facts).
- One-off events described in [failures.md](failures.md), such as what a web service returned on a given night.
- Three rough estimates in decisions.md ("about 75 settings", "about 40 ways", "about 30 were tried").
- The saved result files themselves. The audit compares the docs with saved outputs. It did not re-run the models, apart from the recomputations in the table above.
- The readers are AI and can miss things. A number that passed both checks is traced to a source, not proven.

<!-- audit: resume -->

## Limitations to state

These are draft points for the documentation team's limitations list. The reasons are in [decisions.md](decisions.md) and [failures.md](failures.md).

- **Daily data only;** the model predicts 5 days ahead.
- **One test period** (6 Aug 2024 to 26 Aug 2026) with few signals: Model A said buy on 70 days. A few good or bad weeks move the scores a lot.
- **No trading fees or slippage.** Real profits would be a little lower.
- **A sell signal means cash, not a short sale.** Shorting is a next step.
- **Some inputs are in dollars.** Velocity, acceleration and MACD are dollar amounts, and test-period prices ($54k–$125k) are far above most training prices ($5k–$73k). A Random Forest can't extrapolate beyond the values it trained on. Only RSI and spring stretch are unit-free.
- **Price source:** Yahoo's BTC-USD is an average across many exchanges (from CoinMarketCap), not one exchange's tradeable price.
- **The 5-day label overlaps the train/test boundary slightly** (a small effect over about 2,500 days).
- **The first ~10 weeks of training data have unsettled inputs.** `data/btc_daily.csv` starts on 1 Sep 2019, so RSI, MACD and ATR are still settling in Oct–Dec 2019 (RSI and the MACD columns up to 14% to 31% of their typical size off; ATR under 1%). This affects Models A and B; Model A2 calculates its inputs from the 2014 file instead (13 Dec).
- **Event and news data aren't in Models A and B.** They were tested after the pitch (step 9, 14 Dec): Model A2's trading result fell, but its prediction quality did not measurably change. That test used headlines only, one news source, and news counted a day late, and it could not tell news from random noise columns.
- **These are learning models, not ready for trading.**

## Don't quote

- **Dr. Raif's built-in Monte Carlo t-test and its "Ready for deployment" verdict** (cell 6 of his notebook). It resamples the strategy's own returns and tests them against a 10% target. That never compares the model with random trading, and it becomes "significant" just by running more simulations.
- **The classification report and backtest printed inside Dr. Raif's main cell** (Step 3 of `model_A_vs_B.ipynb`). They are a first look only. His backtest also treats a sell signal as a short sale, so it disagrees with the group's cash rule.
- **The best setting on the test period from the ATR table.** Picking the best of 20 on the test period is data snooping (see [failures.md](failures.md)).
- **$1.75 / 98% or any other experiment lead, as a result.**
- **X0's or Y0's "Tier 1 clear win" on the 16 coins (step 9).** The lead is all in the years Model A2 was designed on; after them the filter lost (step 9b).
- **Model A2's $6.96 in step 9, as a win.** It is the control there, and most of it comes from its design years.
- **"Model A2 beat buy-and-hold on 12 of 16 coins" (step 10), on its own.** Most of those coins fell and the model was mostly in cash. Quote it only with the random-trader result (1 of 16).
- **The $6.63 from the leaky indicator.** It's fake by construction; quote it only as a warning.
