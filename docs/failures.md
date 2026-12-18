# Failures, bugs and lessons

What went wrong, how it was found, what was done, and what to learn from it. Read this before building the next model, so the group doesn't repeat these. *Last updated: 18 Dec 2026.*

Finding problems is part of doing science; several of these make good Q&A answers. **Add an entry** whenever you hit a problem, even a small one: the date, what happened, the fix, and the lesson.

## Summary

| Date | Problem | Kind | Status |
| --- | --- | --- | --- |
| 18 Dec | A hint from three sets of random columns did not survive thirty | Method | Tested the same day (step 16); the hint is withdrawn for the news inputs as a whole and the docs say so |
| 18 Dec | News and event inputs did not help the "swing or not?" question either; random columns scored higher | Method | Reported as a negative result; Model S1 unchanged; the kept-back days were not opened |
| 18 Dec | A check that was never saved could not be reproduced: "2% false alarms" became 8 and 7 of 120 when run again | Method | The saved re-run replaces the old sentence; the difference is stated, not explained away |
| 17 Dec | An audit of the docs found rounding slips, sentences wider than their tables, and a few numbers with no code behind them | Documentation | Corrected; two checks marked *to confirm*, then re-run from saved code on 18 Dec; every number now has to come from code |
| 16 Dec | Model S1 can't predict in real time: its funding-rate input is published monthly | Data | The demo logs its calls about a month late; stated plainly |
| 16 Dec | The last day of the funding file (30 Nov 2026) holds 2 of its 3 payments | Data | No scored result is affected; the frozen value is kept |
| 16 Dec | Without a noise control, three useless input families would have been kept | Method | Avoided: the noise control was in the keep rule from the start of step 13 |
| 16 Dec | A data check found 43 hourly bars that don't start on the hour | Data | Moved to the start of their hour; documented |
| 16 Dec | "News made the model worse" was too strong a conclusion | Method | Corrected: the money fell, the prediction score did not; random noise did the same damage |
| 16 Dec | A longer history and 14 intuitive new inputs did not give a better model | Method | Reported as a negative result; the model predicted well only in older years |
| 16 Dec | A markdown auto-fix rewrote a formula as if it were a broken link | Documentation | Caught by reading the diff; formula restored |
| 14 Dec | A docs edit dropped a section heading, and a commit went out half-finished | Process | Heading restored; the edit scripts now stop the commit if any step fails |
| 14 Dec | The bar "beats buy-and-hold on 12 of 16 coins" was too easy for a falling market | Method | Reported next to the random-trader test, which says no skill |
| 14 Dec | Yahoo had not published the finished day 20 minutes after midnight UTC | Data | The paper-trading notebook adds nothing until the day appears, and now skips anything after a missing day |
| 14 Dec | The AI filter's "clear win" on 16 coins came only from the years the model was designed on | Method | Found by a split check; the win is not accepted |
| 14 Dec | News and event inputs made the model worse | Method | Reported as a negative result; inputs dropped |
| 14 Dec | A check in the news notebook failed because its pass mark was stricter than its wording | Bug | Pass mark corrected and the change stated; no score changed |
| 14 Dec | The headline file was almost frozen one request short, with uneven coverage | Bug | Caught by a coverage check before any result was seen; the full collection is used |
| 14 Dec | Shorting lost money on the 16 other coins, with 18 wipe-outs | Method | Reported; shorts dropped from further candidates |
| 14 Dec | The CME futures premium can't be measured day by day from Yahoo data | Data | A constant 5% a year used instead, with sensitivity |
| 14 Dec | The Fed calendar reader silently missed half the meetings | Bug | Caught by a count check; fixed |
| 14 Dec | Two news and event sources couldn't be reached | Data | Google News used for headlines; CPI release days dropped |
| 13 Dec | Model A2's gains on the training years vanished on new days | Method | Found by the frozen final check; reported as a negative result |
| 13 Dec | Inputs still settling in the first training months changed results by up to ±22% per seed | Method | Inputs now calculated from the 2014 file; one finding withdrawn |
| 12 Dec | Shuffled-signal random traders are unfair when the model holds for several days | Method | Replaced by shuffled trips |
| 12 Dec | Model A beat random traders but lost to a one-line trend rule | Method | Trend rule added as a benchmark |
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

### 18 Dec: a hint from three sets of random columns did not survive thirty

- **What happened:** in steps 14 and 15 the copy of Model S1 with the news inputs scored below all three copies fed random columns, at every setting tried. That looked like evidence that the news inputs do more harm than random numbers, and it was written up as a "strong hint".
- **What step 16 found:** with 30 sets of random columns, and a second, slower kind that is a fairer match for news inputs, the copy with all nine inputs sat at the low end of the random sets but not beyond them. The AI news tone sat in the middle. Only one family of six inputs came out worse.
- **Why the hint misled:** three sets say little about the range of thirty, and the same three were reused at every setting, so "below all three, three times" was one observation counted three times.
- **What we did:** ran the proper check the same day, withdrew the hint for the news inputs as a whole, and corrected the step 15 text.
- **Lesson:** a control needs enough repeats to show its own spread. And the same control reused is not new evidence.

### 18 Dec: news and event inputs did not help the "swing or not?" question either

- **What happened:** the idea was good on paper. News, fear and Fed days are about how much a market moves, and Model S1 asks exactly that. So Model A3's nine inputs, and three new ones made for the question, were added to a copy of Model S1 (step 14).
- **What we found:** no family beat Model S1 on the development days. The full copy was 1.44 points lower. One set of six random columns scored 3.25 points higher than Model S1.
- **What we did:** nothing was kept. Model S1 is unchanged, and the kept-back days stayed closed, as the plan said they would.
- **Lesson:** a good reason is not evidence. Test the idea next to random numbers before believing it. And write down beforehand what happens if it fails, so a "no" costs nothing.

### 18 Dec: a check that was never saved could not be reproduced

- **What happened:** on 14 Dec the luck check was tested on simulated data, and method.md recorded "a false alarm in 2% of 120 simulated worlds". The code and output were not saved. When the test was written again and run on 18 Dec, it gave 8 false alarms in 120 worlds for money and 7 for the Sharpe ratio.
- **Are the two in conflict?** Nobody can tell. The first run's way of building its simulated worlds is lost, so the two numbers may answer slightly different questions. The new numbers fit a sound check (6 of 120 expected), and they also fit one that alarms a little too often.
- **What we did:** the saved re-run replaces the old sentence. The docs say plainly that it is not the same number, and why it cannot be compared.
- **Lesson:** an unsaved result is a memory, not a result. The less flattering number with code behind it beats the nicer one without.

### 16 Dec: Model S1 can't predict in real time: its funding-rate input is published monthly

- **What happened:** Model S1 was to join the live demo. Its hourly bars are published daily, but the funding rate comes as one public file per month, after the month ends. Binance's live data service answered "not available" from this cloud session, and no way around that was tried.
- **What we did:** the demo uses the public files only. Model S1's calls for a month are logged early in the next month.
- **Lesson:** before adding an input to a model, check how quickly that input can be had on the day. A model is only as live as its slowest input.

### 16 Dec: the last day of the funding file (30 Nov 2026) holds 2 of its 3 payments

- **What happened:** a funding payment made at midnight belongs to the day that just ended. The payment at midnight after 30 Nov sits in December's file, which did not exist when `data/funding_daily.csv` was built. So that file's value for 30 Nov is short by one payment.
- **Does it matter?** Not for any scored result: the last scored day in step 13 is 25 Nov, and no forest was trained on 30 Nov. It slightly lowers the 7-day and 30-day funding averages in early December.
- **What we did:** the frozen file is not changed. The demo counts a new day's funding only when all three payments are present.
- **Lesson:** when data is grouped by day, check that the last day is complete.

### 16 Dec: without a noise control, three useless input families would have been kept

- **What happened:** in step 13, hourly shape, buying pressure and funding each raised the "which first?" score by 0.1 to 0.4 points and were ahead on 4 or 5 of 5 seeds. Step 12's keep rule would have kept all three.
- **What stopped it:** the new third rule. Four columns of random numbers, tried three times, moved the score by −0.5 to +2.6 points (for funding, three random columns: −2.0 to +1.5). One random draw beat every real family.
- **Lesson:** "ahead on 5 of 5 seeds" is weak evidence, because all five seeds see the same days. Compare a new input with random columns before believing it.

### 16 Dec: a data check found 43 hourly bars that don't start on the hour

- **What happened:** after an exchange outage in February 2018, Binance's hourly bars started at 28 minutes past the hour for two days. The first version of the download notebook printed PROBLEM for "every bar starts exactly on the hour", and the saved file mixed two time formats.
- **Fix:** each of those bars is moved to the start of its hour, the count is printed, and the file is saved with one time format.
- **Lesson:** check the shape of downloaded data before using it, even from a tidy source.

### 16 Dec: "news made the model worse" was too strong a conclusion

- **What was claimed (14 Dec):** adding nine news and event inputs made Model A2 worse, because $1 became $2.63 instead of $6.96, and the forest "used" the new inputs (42% of its importance).
- **What a closer look showed** ([why_news_did_not_help.md](why_news_did_not_help.md)):
  - The prediction score did not measurably change: 33.1% balanced accuracy against 33.7% on the fair days.
  - Nine columns of slow random noise, which cannot know anything, did the same damage to the money ($1.72 to $2.43) and got even more importance (49%).
  - Model A2's money came from a recipe picked on its design years. Almost any change to it, even noise, makes the money look worse.
- **Also found:** the news tone follows the price. It is tied to yesterday's and today's move (correlation +0.18) and not to tomorrow's (+0.02).
- **Lesson:** when testing a new input, run a noise control next to it. "The model got worse" means little until you know what adding useless columns does. And a forest's importance shows what it split on, not what was useful.

### 16 Dec: a longer history and 14 intuitive new inputs did not give a better model

- **What happened:** step 12 tried seven ideas that all sound sensible (is the market heating up, day of the week, volume, trend, place in the range, two forests, a steadier forest). Only volume passed the keep rule, by 0.4 points. The finished Model A4 scored the same as Model A2 on the kept-back days, at guessing level.
- **What the detail showed:** the model family predicted better than guessing in 2016–2020 (about 39%) and has not clearly done so since. So the weak recent scores are not for lack of inputs.
- **Lesson:** an idea being intuitive does not make it predictive. And before adding inputs, check *when* a model worked: if its skill has faded over time, more inputs of the same kind won't bring it back.

### 14 Dec: the bar "beats buy-and-hold on 12 of 16 coins" was too easy for a falling market

- **What happened:** step 10's plan said Model A2 "works on other coins" if it beat buy-and-hold on 12 or more of 16. It did, on exactly 12.
- **Why that proves little:** 11 of the 16 coins fell in those days, and the model holds a coin on about 28% of days. Anything that sits mostly in cash beats buy-and-hold when prices fall. It beat buy-and-hold on 10 of the 11 coins that fell and on 2 of the 5 that rose.
- **What the fair test said:** against random traders making the same trips at random times, the model beat 95% of them on 1 coin of 16.
- **Lesson:** choose a bar that a do-nothing strategy can't pass. Compare with a random trader who spends the same time in the market, not with buy-and-hold alone.

### 14 Dec: the AI filter's "clear win" on 16 coins came only from the years the model was designed on

- **What happened:** Round 3 was frozen in advance: use Bitcoin's Model A2 as a filter on the 16 coins' trend rule, over 19 Oct 2020 – 12 Dec 2026. It passed its own rule as a "Tier 1 clear win" ($4.98 against $3.22).
- **How it was found to be wrong:** the result was split at 29 Jul 2024, the last day used to design Model A2. In the design years the filter made $5.64 against $2.52. After them it made $0.88 against $1.27.
- **Why:** Model A2's recipe was chosen by looking at Bitcoin in 2020–2024. The 16 coins move with Bitcoin, so for those years they were not new information.
- **What we did:** the win is not accepted. The split is in `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb`.
- **Lesson:** freezing a plan stops you changing your mind after seeing results. It does not make the plan right. A test window must only hold days that had no part in building the thing being tested, and "different coins" are not "different days".

### 14 Dec: news and event inputs made the model worse

*Corrected on 16 Dec: see the entry "news made the model worse was too strong a conclusion" above.*

- **What happened:** nine inputs (news tone from an AI language model, Fear & Greed, VIX, dollar, S&P 500, interest rates, Fed days) were added to Model A2. Final money fell from $6.96 to $2.63, behind on 5 of 5 seeds.
- **Why (likely):** more inputs for the same number of days give a forest more ways to fit noise. The forest gave the new inputs 42% of its importance, so it did use them; the patterns just didn't repeat. Slow inputs such as interest rates can also act like a calendar, telling the forest *which period it is in* rather than what comes next.
- **Limits of the test:** headlines only, one news source, daily data, and news counted a day late to rule out look-ahead.
- **Lesson:** an input that sounds important is not always useful. Test each addition against a control, with the rule for "better" written down first.

### 14 Dec: shorting lost money on the 16 other coins

- **What happened:** the long/short strategies were tested on 16 coins with real funding rates. Each one ended far below its long-only version (for example $1.75 against $7.14 for the 50-day rule). Shorts were wiped out 18 times, on days when a coin's high was 90% or more above the previous close.
- **Why:** small coins can double in a day, and a short's loss has no ceiling. Downtrends in these coins are also full of sharp bounces.
- **Lesson:** "earn when the price falls" sounds symmetrical to "earn when it rises", but it isn't. The most a long can lose is 100%; a short can lose more than that in a day.

### 14 Dec: the CME futures premium can't be measured day by day from Yahoo data

- **What happened:** the plan was to measure the CME basis from Yahoo's `BTC=F` and `BTC-USD`. But the two closes are 2–3 hours apart. That adds about 1.5% of noise a day to a premium of about 0.3%, and the yearly estimates came out impossible (−20% a year in 2018–2019).
- **What we did:** used only what the data supports, the average rise of the premium with days to expiry (about 4–5% a year). The CME cost model is a constant 5% a year, with 0% and 10% shown.
- **Lesson:** two prices can only be compared if they were taken at the same moment.

### 14 Dec: the Fed calendar reader silently missed half the meetings

- **What happened:** the first version of the code that reads the Fed's meeting dates found only 4 meetings a year from 2021 on. The page gives alternate rows a different label, and the code only looked for one of them.
- **How it was found:** the notebook checks that there are 8 scheduled meetings a year. It printed PROBLEM.
- **Lesson:** when reading data from a web page, always check a count you already know.

### 14 Dec: two news and event sources couldn't be reached

- **What happened:**
  - GDELT, the news database planned for headlines, rate-limited every request from this session.
  - The official pages for US inflation (CPI) release dates refused or dropped every request.
- **What we did:**
  - **Headlines:** they come from Google News instead. About 96 in 100 of its headlines carry only a date, not a time. Those are counted one day late to be safe, so the news tone is about a day old.
  - **CPI days:** dropped. The dates were not typed from memory, because wrong dates would quietly spoil the test.

### 13 Dec: Model A2's gains on the training years vanished on new days

- **What happened:** steps 2–7 raised Model A2 from $3.42 to $6.79 on 2020–2024, beating buy-and-hold with about half the worst fall. Then the frozen version was scored once on 6 Aug 2024 – 26 Aug 2026. There it made $1.09, against $1.41 for buy-and-hold, $1.13 for its own control and $1.15 for Model A. It answered "no" to all five frozen questions.
- **Why:** about 22 versions were tried on the same 2020–2024 days. Each kept change passed a rule (higher median, ahead on 4 of 5 seeds), but with that many tries some changes pass by luck. They fit the quirks of those years: this is **overfitting**, also called the garden of forking paths. The look-elsewhere effect from 3 Dec, on a bigger scale.
- **What saved us:** the plan for the final check was written and pushed before the new data was downloaded, so the result couldn't be bent after the fact.
- **Lessons:**
  - Every choice made by looking at results uses up some of that data's honesty. Count the choices.
  - A rule like "ahead on 4 of 5 seeds" protects against seed noise, not against picking the best of many ideas.
  - Always keep untouched data for one final, frozen test, and write the plan down first.
  - A negative result honestly reported is worth more than an impressive number that won't repeat.

### 13 Dec: inputs still settling in the first training months

- **What happened:** step 4 recalculated the inputs from the new 2014 file. On the test days they agreed with the old ones to better than 1 part in 10¹², and the labels were identical. Yet step 3's version gave different results: −22% to +14% per seed.
- **Why:** RSI, MACD and ATR are running averages, so each day's value depends on all earlier days. `data/btc_daily.csv` starts on 1 Sep 2019. In Oct–Dec 2019 these inputs had not settled yet: RSI and the MACD columns were up to 14% to 31% of their typical size off the values calculated from 2014 (ATR under 1%). Dr. Raif's code drops only the first 49 days (the 50-day average's warm-up), which isn't long enough for them. Those early rows (73 of them up to 31 Dec 2019) were in every training set of steps 1–3, and in Models A and B.
- **What it changed:**
  - Re-measured with settled inputs, the keep decisions of steps 2 and 3 still hold (each ahead on 4 of 5 seeds).
  - **The finding that Model A's physics inputs beat Model B on every seed is withdrawn.** With settled inputs, Model A made $3.42 against Model B's $3.67, ahead on only 2 of 5 seeds.
- **Fix:** Model A2 now calculates its inputs from `data/btc_daily_2014.csv`, so they have had five years to settle, and still learns from 20 Oct 2019. Models A and B are frozen, so this goes on their limitations list.
- **Lessons:**
  - A running average needs a long warm-up. Dropping blank rows is not enough.
  - A reproduction check that "should obviously pass" is worth running. This one found the problem.
  - Our model's results move a lot when a few training rows change slightly. Differences between versions of that size are not evidence.

### 12 Dec: shuffled-signal random traders are unfair when the model holds for several days

- **What happened:** in step 1, Model A held Bitcoin for 5 days after each buy signal. Its buy signals come in clusters, and a cluster overlaps into one stay. Shuffling the signals spreads the buys out, so each random trader owned Bitcoin on about 1,183 days, against the model's 670. Bitcoin rose 5.5 times over those years, so more days in Bitcoin meant more money, whatever the timing. Model A seemed to beat only 23% of random traders. The 2023 numbers were the most extreme: 0% of random traders beaten, for every seed.
- **How it was found:** the notebook printed the days in Bitcoin for the model and for the random traders, and they were far apart.
- **Fix:** a second test that shuffles the model's **trips** (each unbroken stretch in Bitcoin) instead of its signals. Every random trader then owns Bitcoin on the same number of days, and trades as often, as the model. Only the timing differs. With it, the 5-day hold beat 65% of random traders.
- **Lesson:** a luck test must give the random traders the same chances as the model in everything except the thing being tested (here, timing). Always check what the random traders end up doing.

### 12 Dec: Model A beat random traders but lost to a one-line trend rule

- **What happened:** in step 1, retrained every quarter, Model A beat 96% of random traders. But 88% of its buy signals came on days when the price was above its 50-day average. The rule "own Bitcoin the day after a close above the 50-day average" turned $1 into $9.24 over the same days, against $4.33 for Model A and $5.50 for buy-and-hold.
- **Why the random-trader test missed it:** random traders act at random times, so any rule that stays in Bitcoin during rising stretches beats most of them. Beating them shows the timing isn't random. It doesn't show the model is better than a simple rule.
- **Fix:** compare every Model A2 version with the trend rule as well as with random traders.
- **Lesson:** always compare a model with the simplest rule that could do the same job.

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

- **What happened:** Velocity, Acceleration and MACD are in dollars. In a trial run on 30 Nov, their typical size in the test period was about 2.5 times the training period's (that run's output was not saved, so this number can't be re-checked), and 15–18% of test days fell outside the training data's middle 95% (5% would be normal). RSI (3%) and Spring_Stretch (1%) are unit-free and don't drift.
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

### 14 Dec: Yahoo had not published the finished day 20 minutes after midnight UTC

- **What happened:** the paper-trading notebook was run at 00:20 UTC on 14 Dec to log the positions for 14 Dec. Yahoo returned 12 Dec and then the unfinished 14 Dec, with 13 Dec missing. The notebook added no rows, which was right.
- **The hidden risk:** if a day stayed missing while later days arrived, every moving average would quietly shift by one day.
- **Fix:** the notebook now uses only the unbroken run of days after 12 Dec, and prints a message if a day is missing.
- **Lesson:** a download can have holes. Check that the dates are consecutive before calculating anything with a window. Run the notebook a few hours after midnight UTC (after about 11am in Kuala Lumpur).

### 14 Dec: a check failed because its pass mark was stricter than its wording

- **What happened:** the news notebook checks that FinBERT gives three test sentences "the obvious sign". The code asked for a score beyond ±0.5. "Bitcoin crashes 20% as investors panic" scored −0.48. That is clearly negative, but the check printed PROBLEM.
- **Fix:** the pass mark is now ±0.2, the line the same notebook already uses for "close to neutral". No headline score changed, and the notebook was run again so its saved output matches its code.
- **Lesson:** set a check's pass mark from what it is meant to test, before running it. Changing a pass mark after a failure is only fair if the reason is written down.

### 14 Dec: the headline file was almost frozen one request short, with uneven coverage

- **What happened:** the collector asks Google News for one day at a time, in three passes. To save time, a copy was to be frozen after two passes, at "1,814 requests". The right count was 1,815, so the copy missed the request for 10 Dec 2026. A second check showed that two passes also cover the dates unevenly: one date in three is asked for twice, the others once.
- **How it was found:** before the file was used, its request days were compared with the list of days the two passes should contain.
- **Fix:** the collector was left to finish all three passes, so every date is asked for twice. No result had been looked at.
- **Lesson:** don't count by hand what the code can count. Check a data file against what it should contain before using it.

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

### 17 Dec: an audit found rounding slips, loose sentences and numbers with no code behind them

- **What happened:** every number in the docs was checked against the saved outputs, by a matching script and by eleven independent AI readers. The table of what was found is in [results.md](results.md) ("Audit of the numbers in these docs"). No balanced-accuracy, precision or dollar figure in a results table was wrong. The slips were around them.
- **Why it happened:**
  - **Double rounding.** A number was copied from a notebook's printed table, already rounded, and then rounded again.
  - **Exact halves.** Python's print formats send some exact halves to the even digit, so a reader with a calculator gets a different answer.
  - **Sentences written from memory of a table,** not with the table open: "biggest gain", "in every case", "exactly the same".
  - **Numbers typed in without saved code.** A few were worked out during a session and written down. Most were right when recomputed. One sentence, about how far off the early inputs were, was not.
  - **Labels dropped on the way.** A count of scored days was written next to the period's last calendar day; an average was shown under a "median" heading.
- **What we did:** corrected the docs and the same sentences in the notebooks' explanatory text (no code cell or saved output changed). Saved the code for the recomputed numbers in `scripts/`. Marked two checks *to confirm* because their code was never saved.
- **A second lesson, about the audit itself:** the first version of the checking script "confirmed" almost every number. A control with made-up numbers showed it would have confirmed most of those too. A checker needs its own control, like any other test here.
- **Lesson:** round once, from the longest value. Write a sentence about a table with the table open. Save the code behind every number, even a small one. Test a checker on numbers you know are wrong.

### 30 Nov: comments in Dr. Raif's notebook didn't match the code

- **What happened:** several comments described different numbers from the code:
  - `diff(4)` described as 3 days;
  - `SMA_25` described as 50;
  - a 10% profit target described as 20%;
  - 2,000 simulations described as 1,000;
  - p < 0.01 described as p < 0.05.
- **Fix:** comments and printed text corrected to match the code. No calculation changed. The as-received version is commit `652239f`.
- **Lesson:** trust the code over the comment, and check both.

### 16 Dec: a markdown auto-fix rewrote a formula as if it were a broken link

- **What happened:** the markdown checker (`markdownlint`) was run with its automatic fix. It read the Garman–Klass formula `(2 ln 2 − 1)[ln(C/O)]²` in `method.md` as a link written backwards and swapped the brackets. It also removed a space inside `L* = μ/σ²` in `decisions.md`.
- **How it was found:** every changed line that was not a blank line was read before committing.
- **Fix:** both formulas were restored, with a `×` and escaped asterisks so the checker leaves them alone.
- **Lesson:** an automatic fix is a suggestion. Read the diff, above all where there is maths.

### 14 Dec: a docs edit dropped a section heading, and a commit went out half-finished

- **What happened:** an edit to `decisions.md` (by an AI assistant) replaced the heading "What the notebook does" instead of inserting text above it, so that section lost its title (commit `cf1a07b`). The next docs script then failed halfway, but the commit command still ran, so commit `2d74953` held the results page without the other docs.
- **How it was found:** the next script checks that the text it is about to replace exists exactly once. It didn't, so the script stopped.
- **Fix:** the heading was restored and the remaining docs were finished in the next commit.
- **Lesson:** check each edit exists exactly once before making it, and never commit after a step that failed.

### 3 Dec: experiment advice was written before reading the 2 Dec scope

- **What happened:** the first write-up of Dr. Raif's suggestions (by an AI assistant) recommended them for the slides, without first reading the earlier sessions. There, Bhanu had set the scope on 2 Dec: better models come after the presentation, and each team keeps to one or two tasks. The write-up also didn't warn that the experiments notebook prints the random-trader scores the hypothesis testing team was meant to produce themselves.
- **Fix:** corrected the same day: backup Q&A slide at most, and not shared with the testing teams before 5 Dec.
- **Lesson (for people and AI agents):** read [decisions.md](decisions.md) and the latest [progress.md](progress.md) before proposing anything. Mark new ideas as suggestions until the group agrees.
