# Failures, bugs and lessons

What went wrong, how it was found, what was done, and what to learn from it. Read this before building the next model, so the group doesn't repeat these. *Last updated: 6 Dec 2026.*

Finding problems is part of doing science; several of these make good Q&A answers. **Add an entry** whenever you hit a problem, even a small one: the date, what happened, the fix, and the lesson.

## Summary

| Date | Problem | Kind | Status |
| --- | --- | --- | --- |
| 3 Dec | 13 pandas-ta indicators secretly use future prices | Look-ahead | Avoided: an automatic check removes them |
| 3 Dec | Random Forest with all the indicators never says buy | Method | Explained (units); left out |
| 3 Dec | Tuning the ATR on the test period would have been data snooping | Method | Avoided: choose on practice exams |
| 3 Dec | Dr. Raif's XGBoost line crashes on our labels | Bug | Fixed in the experiments notebook |
| 3 Dec | A statistical drift check missed the dollar-unit columns | Method | Replaced by a units test |
| 3 Dec | Experiment advice was written before reading the 2 Dec scope | Process | Corrected the same day |
| 2 Dec | Colab got stuck in a restart loop | Bug | Fixed |
| 30 Nov | Dollar-unit inputs drift between training and test | Limitation | Stated; fix after the pitch |
| 30 Nov | Dr. Raif's built-in luck test doesn't test luck | Method | Not used; replaced |
| 30 Nov | Comments in Dr. Raif's notebook didn't match the code | Documentation | Comments fixed; code unchanged |
| 30 Nov | Ticker typed in at run time | Reproducibility | Fixed: BTC-USD fixed in our copy |
| 30 Nov | Reading the CSV could change the last digit of prices | Reproducibility | Fixed |

## Look-ahead and method traps

### 3 Dec: 13 indicators secretly use future prices
- **What happened:** Dr. Raif suggested training on all the pandas-ta indicators. `df.ta.study("All")` gives 270 columns, and 13 of them use prices from *after* the day they describe:
  - `DPO_20` (its default `centered=True` shifts it into the future);
  - the Ichimoku Chikou span `ICS_26`;
  - `TOS_STDEVALL` (7 columns);
  - `ZIGZAG` (3 columns);
  - `VHM_610`.
- **How it was found:** each indicator was computed twice, once on all the data and once with everything after the training period cut off. A column that changes when the future is removed is peeking.
- **What it would have done:** adding just one leaky column to Model A turns $1 into a fake $6.63, beats 100% of random traders, and more than doubles precision. It would have looked like a breakthrough.
- **Lessons:**
  - "All the indicators" is not safe by default.
  - **A result that looks too good is a reason to check for leaks, not to celebrate.**
  - The testing teams can't catch this from the predictions files. It has to be caught at the model-building stage.

### 3 Dec: the Random Forest with all the indicators never says buy
- **What happened:** with all 233 safe extra columns, the Random Forest gave 0 buy signals on the test period, so $1 stayed $1.00. Its practice score was 49%, no better than random.
- **Likely reason:** about half the columns are in dollars or volume units, and the test-period prices sit above most of the training range. Its most-used input, `LDECAY_1`, is outside its training range on 88% of test days. A tree model can't extrapolate beyond what it trained on.
- **Lesson:** more inputs isn't automatically better. Check the units of every input (next items).

### 3 Dec: tuning on the test period would have been data snooping
- **What happened:** 20 ATR settings were tried. On the test period, 7 of them beat 90% of random traders, and the best beat 99%. But the training-period ranking and the test-period ranking disagreed: rank agreement −0.27. Dr. Raif's setting was 1st on the practice exams and 18th on the test.
- **What we did instead:** chose the setting on three "practice exams" inside the training period, and used the test period only to report.
- **Lesson:** this is the **look-elsewhere effect**. Look in enough places and something looks significant by chance. It's one reason particle physics asks for 5σ before claiming a discovery. Never pick the best of many versions on the test period.

### 3 Dec: a statistical drift check missed the dollar columns
- **What happened:** while building the experiments notebook, the first attempt at spotting drifting columns used the training period alone, and it hardly flagged the dollar-unit columns. (That first check wasn't kept in the notebook.) Bitcoin already rose from about $5k to $73k inside the training period, so drift looked "normal" there.
- **Fix:** a **dimensional-analysis test**. Recompute every indicator with all prices doubled and volume tripled. A column that changes has units; one that doesn't is dimensionless. On the test period, columns with units were outside their training range on a median 75% of days; dimensionless ones on only 2%.
- **Lesson:** a physics idea (units) gave a cleaner test than a statistical rule. But dimensionless doesn't guarantee steady: `NVI_1` is a ratio that still builds up over time like a price.

### 30 Nov: dollar-unit inputs drift between training and test
- **What happened:** Velocity, Acceleration and MACD are in dollars. In a trial run on 30 Nov, their typical size in the test period was about 2.5 times the training period's, and 15–18% of test days fell outside the training data's middle 95% (5% would be normal). RSI (3%) and Spring_Stretch (1%) are unit-free and don't drift.
- **Status:** a limitation to state on the slides. Model A can't change before 8 Dec.
- **Suggested fix after the pitch:** percentage versions (velocity as % change, MACD divided by price). See [decisions.md](decisions.md).

### 30 Nov: Dr. Raif's built-in luck test doesn't test luck
- **What happened:** cell 6 of the starter notebook resamples the strategy's own daily returns 2,000 times (a bootstrap) and t-tests the average profit against a 10% target. That shows the range of the model's *own* profit, but it never compares the model with what random trading would earn, so it can't tell skill from luck. And the t-test becomes "significant" just by running more simulations: the t-value grows with the square root of the number of runs.
- **What we did instead:** the shuffled-signal random-trader test (hypothesis testing). Shuffle the model's buy/sell/hold signals across the days, and see how many random traders the real model beats.
- **Lesson:** a test has to compare against what *luck alone* would produce. Never quote cell 6's t-test or its "Ready for deployment" verdict.

## Bugs

### 3 Dec: Dr. Raif's XGBoost line crashes on our labels
- **What happened:** uncommented as written, the XGBoost line stops with an error. XGBoost needs the classes numbered 0, 1, 2, but our labels are −1, 0, +1. With only the labels shifted, it runs, but says "hold" on 672 of 751 test days, because XGBoost has no `class_weight='balanced'` option.
- **Fix:** shift the labels by +1 for training (and back by −1 after predicting), and pass `sample_weight=compute_sample_weight('balanced', y)`.
- **Lesson:** a commented-out line in a starter notebook is an idea, not tested code.

### 2 Dec: Colab got stuck in a restart loop
- **What happened:** Dr. Raif's install cell uses `pip install "numpy<2.3" --force-reinstall`, which reinstalls numpy every time it runs. Each reinstall asks Colab to restart, and "Run all" after the restart ran the install again, in a loop.
- **Fix:** the install cell first tries to load `pandas_ta`. If that works, it skips the install. If not, it runs Dr. Raif's two install commands unchanged and stops on purpose until the session is restarted.
- **Lesson:** install cells should check before they install.

### 30 Nov: the ticker was typed in at run time
- **What happened:** the starter notebook asks for the coin with `ticker = input(...)`. Each run could use a different coin, and the saved outputs were from ETH.
- **Fix:** our copy sets `ticker = "BTC-USD"` and loads the saved data file, so every run is identical.

### 30 Nov: reading the CSV could change the last digit of prices
- **What happened:** pandas' default CSV reader can change the 16th significant digit of a price. That's tiny, but it means two runs aren't exactly identical.
- **Fix:** every notebook reads the data with `pd.read_csv("data/btc_daily.csv", index_col="Date", parse_dates=True, float_precision="round_trip")`.

## Documentation and process

### 30 Nov: comments in Dr. Raif's notebook didn't match the code
- **What happened:** several comments described different numbers from the code:
  - `diff(4)` described as 3 days;
  - `SMA_25` described as 50;
  - a 10% profit target described as 20%;
  - 2,000 simulations described as 1,000;
  - p < 0.01 described as p < 0.05.
- **Fix:** comments and printed text corrected to match the code. No calculation changed. The as-received version is commit `652239f`.
- **Lesson:** trust the code over the comment, and check both.

### 3 Dec: experiment advice was written before reading the 2 Dec scope
- **What happened:** the first write-up of Dr. Raif's suggestions (by an AI assistant) recommended them for the slides, without first reading the earlier sessions. There, Bhanu had set the scope on 2 Dec: better models come after the presentation, and each team keeps to one or two tasks. The write-up also didn't warn that the experiments notebook prints the random-trader scores the hypothesis testing team was meant to produce themselves.
- **Fix:** corrected the same day: backup Q&A slide at most, and not shared with the testing teams before 5 Dec.
- **Lesson (for people and AI agents):** read [decisions.md](decisions.md) and the latest [progress.md](progress.md) before proposing anything. Mark new ideas as suggestions until the group agrees.
