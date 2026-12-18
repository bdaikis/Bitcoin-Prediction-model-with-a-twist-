# Glossary

Plain-language meanings of the terms used in this project, in alphabetical order. *Last updated: 18 Dec 2026.* Add a term whenever someone in the group has to ask what one means.

| Term | What it means | Where it matters here |
| --- | --- | --- |
| **Ablation study** | Remove one part of a model and see how much worse it gets. The drop shows what that part was worth. | Model B is Model A with the physics inputs removed. |
| **95% range (confidence interval)** | A range that would contain the true value about 95 times in 100. Here it is found by resampling the days many times. If the range for a difference includes zero, the difference may be luck. | Step 11: the difference in balanced accuracy is +0.2 to +8.0 points on the fair days. |
| **Acceleration** | Change in velocity over time. Here: today's Velocity minus the Velocity 4 days ago. | A physics input in Model A. In dollars. |
| **ATR (Average True Range)** | The average size of a day's price range over the last N days (here 14), including any jump from the previous day's close. It measures how much the price usually moves. | Sets the label's threshold: 1.5 × ATR(14). |
| **Backtest** | Replay the past as if you had followed the model's signals, and see how much money you'd have made. | ML testing task 2: $1 from 6 Aug 2024 to 26 Aug 2026. |
| **Balanced accuracy** | The average of the recalls of each class. With three classes, guessing gives 33%. Unlike plain accuracy, it can't be raised by always naming the most common class. | Step 11's main measure: 33.7% with physics, 29.6% without, on the fair days. |
| **Base rate** | How often something happens anyway. A model must beat it to be useful. | 14% of test days are buy days, so buy precision has to beat 14%. |
| **Basis** | How far a futures price is above the spot price. It shrinks to zero at the contract's expiry. | A CME short earns it; we could only measure its average, about 5% a year (step 8). |
| **Beta** | How far one thing moves when another moves 1%. A beta of 1.1 to Bitcoin: when Bitcoin rises 1%, the coin rises about 1.1% on average. | Step 10: the 16 other coins have betas of 0.84 to 1.17. |
| **Bitcoin-trend filter** | A rule for other coins: only hold a coin while Bitcoin itself is above its own 50-day average. | Z1 and Z2 in step 9b: the strongest lead so far, not proven. |
| **Buy-and-hold** | Buy on the first day and never sell. The simplest strategy, and the usual benchmark. | The backtest compares A and B against it: $1 became $1.41. |
| **Class weight (balanced)** | Make mistakes on rare labels count more during training, so the model doesn't just predict the common label. | Without it, a model could say "hold" (68.5% of training days) all the time. |
| **Control** | The same model without the part being tested. The difference between the two shows what that part is worth. | Model B is Model A's control; B2 was the control for MACD ÷ price in step 2. |
| **Correlation** | A number from −1 to +1 for how closely two things move together. +1: always together; 0: unrelated. | Step 10: other coins' daily returns have a correlation of 0.40 to 0.82 with Bitcoin's. |
| **Cross-check** | A number worked out a second time, by someone else, to see if both agree. | In [results.md](results.md), the model team's numbers to compare with the testing teams' official ones. |
| **Data snooping** | Trying many versions on the test data and keeping the best. The winner is partly luck, so its score is too optimistic. | Why ATR settings were chosen on practice exams, not the test period. |
| **Design years** | The days that were looked at while choosing a model's recipe. Results on them are too good to be true; only later days are a fair test. | For Model A2: up to 29 Jul 2024. The AI filter's win was all in these years (step 9b). |
| **Development days / kept-back days** | Development days are used to choose what goes into a model. Kept-back days are left alone until the model is finished, then used once to score it. | Step 12: development Apr 2016 – Jul 2024; kept back 30 Jul 2024 – 12 Dec 2026. |
| **Dimensional analysis** | Checking the units of a quantity. Here: double every price and see if the column changes. If it does, it has units. | Used to sort the pandas-ta indicators. |
| **Dimensionless** | Having no units: a ratio or a percentage. It means the same at any price level. | RSI and Spring_Stretch are dimensionless; Velocity, Acceleration and MACD are in dollars and drift. |
| **Double rounding** | Rounding a number that was already rounded. −86.499 rounds to −86, but printed first as −86.50 and rounded again it becomes −87. Always round from the longest value. | The 17 Dec audit found this in several places ([failures.md](failures.md)). |
| **Exploratory** | Results from trying ideas, not from the agreed plan. Useful as leads, not as findings. | The experiments notebook. |
| **False alarm (false positive)** | A test saying "something is there" when nothing is. A test with a 5% threshold should do this about 5 times in 100. | The luck check gave 8 and 7 false alarms in 120 made-up worlds; 6 would be 5% ([results.md](results.md)). |
| **Fat tails** | Big moves happen more often than a bell curve (Gaussian) predicts. | 5-day moves bigger than 3 × ATR happen on 10.9% of days, against 4.9% for a bell curve. |
| **Fear & Greed Index** | A daily 0–100 score of the crypto market's mood, built from price swings, trading volume, social media and searches. 0 is extreme fear, 100 is extreme greed. | Two of the nine event inputs in step 9 (its level and its 7-day change). |
| **Feature (input)** | A number the model looks at to make its prediction. | A has 7, B has 4 (see [method.md](method.md)). |
| **Feature importance** | How much a Random Forest relied on each input. | `results/feature_importance_A.png`, `_B.png`. |
| **Filter (AI filter)** | A rule that can only say "not now". The strategy decides how much to hold; the filter moves it to cash on days the model predicts a fall. | Step 9: G0, G1, H0, H1 on Bitcoin and X0, X1, Y0, Y1 on the 16 coins. |
| **FinBERT** | A language model trained on financial news. It reads a sentence and gives the chances that it is positive, negative or neutral. | It scores every Bitcoin headline: the project's "AI feature" (`00e_get_news_sentiment.ipynb`). |
| **Funding rate** | A small fee the two sides of a perpetual swap pay each other, usually every 8 hours. When positive, longs pay shorts. | Bitcoin's averaged 11.6% a year over 2020–2026 (step 8). |
| **Garman–Klass volatility** | An estimate of how much the price jiggles each day, using the open, high, low and close, not just the close. | Model A2's `Temperature` input (step 7). |
| **Gradient boosting** | Building trees one after another, each one fixing the mistakes of the trees so far. XGBoost is a popular version. | Tried in step 6 as a challenger; lost to the Random Forest. |
| **Half-life** | How long something takes to fall to half its size. For the spring: ln 2 ÷ stiffness θ. | A stretch from the 25-day average halves in about 11 days on a typical day (step 7). |
| **Hooke's law** | A spring pulls back with a force proportional to how far it's stretched: F = −kx. | The idea behind Spring_Stretch: prices far from their average tend to snap back. |
| **Hyperparameter** | A setting chosen before training, not learned from data (number of trees, depth...). | Model A keeps Dr. Raif's: 100 trees, depth 5. |
| **Label (target)** | The right answer the model learns to predict. | +1 buy, 0 hold, −1 sell, from the price 5 days later. |
| **Leverage** | Holding more than your own money by borrowing (or through futures). 2× doubles both gains and losses. | P6 used up to 2×; it made worst falls deeper (step 8b). |
| **Liquidation** | When losses use up the money backing a futures position, the exchange closes it and that money is gone. | Shorts on the 16 coins were liquidated 18 times in step 8. |
| **Log return** | ln(today's price ÷ an earlier price). For small moves it's almost the % change. It has no units, so it means the same at $5k and $100k. | Step 2's `Velocity_log` and `Acceleration_log`, kept in Model A2. |
| **Logistic regression** | The simplest classifier: a weighted sum of the inputs, turned into a probability for each label. | Tried in step 6 as a challenger; lost to the Random Forest. |
| **Long / short** | Long: you own it and gain when the price rises. Short: a bet that gains when the price falls. | Shorting lost money in step 8. |
| **Look-ahead (leak)** | When an input secretly uses information from the future. It makes results look far better than they could ever be in real trading. | 13 pandas-ta indicators leak; one alone fakes $1 → $6.63. |
| **Look-elsewhere effect** | Search in enough places and something will look significant by chance. A physics term from particle searches. | Why the best of 20 ATR settings on the test period means little. |
| **MACD** | Moving Average Convergence Divergence: a fast (12-day) price average minus a slow (26-day) one, plus its smoothed "signal line" and the gap between them ("histogram"). | Three inputs in both models. In dollars. |
| **Max drawdown** | The worst fall from a previous peak, in %. Buy-and-hold Bitcoin fell 77% at worst in 2020–2024. | Reported from step 5. Funds are judged on it. |
| **Monte Carlo** | Answering a question by running many random simulations. | The random-trader test is a Monte Carlo. |
| **Noise control** | The same test with the new inputs replaced by random numbers. If random numbers do as much as the real inputs, the test can't tell them apart. | The news diagnosis: slow random columns cost Model A2 as much money as the real news inputs. |
| **One-line rule (R1)** | A "swing or not?" call from one line of arithmetic: say "swing" when this week's temperature is above this fortnight's. Nothing is trained. | The yardstick for Model S1: 53.3% against Model S1's 54.2% on the kept-back days (step 13). Logged daily in the demo since 17 Dec. |
| **Out-of-sample** | Data the model never saw during training. | The test period. |
| **Overfitting** | When a model (or a series of choices) fits the quirks of the data it was tuned on, so it looks better there than it will on new data. | Model A2's gains on 2020–2024 vanished in the final check (13 Dec). |
| **pandas-ta** | A Python library of technical-analysis indicators. | Calculates RSI, MACD, SMA and ATR; needs numpy below 2.3. |
| **Panel** | Several assets tested side by side with the same rule. | The 16 other coins used to confirm results (step 8). |
| **Paper trading** | Following a strategy on paper, with no real money, to see how it does on days that haven't happened yet. | The log started on 13 Dec 2026 (`paper_trading/`). From 16 Dec it is a demo only. |
| **Perpetual swap** | A futures contract with no expiry date; funding payments keep its price near the real price. | The realistic way to short a coin; used in step 8 with real funding rates. |
| **Placebo** | A fake version of the thing being tested, which should do nothing. If the placebo also "works", the test is broken. | Step 12: a forest fed random numbers scored about 33%, as it should. |
| **Practice exams** | Date-ordered train/test splits *inside* the training period, used to choose between versions without touching the real test period. | The experiments notebook (`TimeSeriesSplit`, 3 splits). |
| **Pre-registration** | Writing down exactly what you'll test, and how you'll judge it, before you see the results. | The final check of Model A2 (plan committed before running). |
| **Precision** | When the model says buy, how often it's right. | ML testing task 1. Compare with the 14% base rate. |
| **Probability threshold** | Act on a signal only when the model is at least this sure (e.g. a buy only when the forest gives buy 50% or more). | Suggested for Model A2. |
| **Purging (gap)** | Leave out the last few training days before a test stretch, because their labels use prices from inside it. | Step 1 leaves out 5 days, the label's horizon. |
| **Random Forest** | Many decision trees, each trained on a random sample of the data, combining their answers. | The classifier in Models A and B. |
| **Random trader** | A fake strategy that makes the same number of buys, holds and sells as the model, at random times. | Hypothesis testing: "Model A beat X% of random traders". |
| **Random walk** | A path where each step is random and independent of the last. It spreads out as √t, like diffusion. | 1.5 × ATR ≈ one standard deviation of a 5-day random walk. |
| **Reality Check (White's)** | A test of whether the best of many tried strategies could have won by luck alone. | The luck check in steps 8, 8b and 9. |
| **Recall** | Of all the real buy days, how many the model caught. | ML testing task 1. |
| **RSI (Relative Strength Index)** | A 0–100 score comparing recent gains with recent losses. High means it's been rising hard. | Input in both models. Dimensionless. |
| **Seed** | A starting number for the random number generator, so "random" results repeat exactly. | 42 for Models A and B. The later notebooks use five seeds (42, 1, 2, 3, 4) and report the median. |
| **Sentiment (news tone)** | The mood of a text as a number. Here: the chance a headline is positive minus the chance it is negative (−1 to +1), averaged over the headlines of the last days. | `News_tone7` and `News_tone_chg` in step 9. |
| **Sharpe ratio** | Average return ÷ how much the returns wobble (standard deviation), scaled to a year. Higher means steadier gains. | Reported from step 5: Model A2 1.42, buy-and-hold 1.04, trend rule 1.54. |
| **SMA (Simple Moving Average)** | The average closing price over the last N days. | SMA_25 is the "equilibrium" for Spring_Stretch. |
| **Spring stretch** | (Close − SMA_25) ÷ SMA_25: how far the price is from its 25-day average, as a fraction. | A physics input in Model A. |
| **Survivorship bias** | Looking only at the things that survived, which makes the past look better than it was. | Why the 16 coins were chosen from a 2017 list, including coins that later collapsed. |
| **Swing point** | A moment just before the price makes a big move up or down. | What the models try to predict. Defined by the label rule. |
| **Taker buy volume (buying pressure)** | The part of the traded volume bought by people who paid the asking price to buy at once. Above half of the volume means buyers were the ones pushing. | The "buying pressure" inputs in step 13. |
| **Temperature** | In a gas, how hard the molecules jiggle. Here: how hard the price jiggles (Garman–Klass volatility). | Model A2's best new input (step 7). |
| **Test period** | The last 30% of dates, kept hidden while training: 6 Aug 2024 to 26 Aug 2026. | All official scores come from here. |
| **Timing control (slid filter)** | A test of whether a filter's timing matters. Slide its sell days to random places on the calendar, many times, and count how often the real filter does better. | Step 9: each AI filter against 1,000 slid copies of itself. |
| **Training period** | The first 70% of dates, which the model learns from: 20 Oct 2019 to 5 Aug 2024. | |
| **Trend following** | Owning an asset while its price is rising, e.g. while it's above its 50-day average. | Model A mostly behaves like this (step 1, 12 Dec). |
| **Trip** | One unbroken stretch of days spent owning Bitcoin. | Test 2 shuffles the model's trips (step 1). |
| **Triple-barrier label** | Set three "barriers": a price rise of a set size, a fall of a set size, and a time limit. The label is whichever is hit first. | Step 3's label for Model A2, kept on 13 Dec ("first touch", 5 days, ±1.5 × ATR(14), using daily closes). |
| **Velocity** | Change in price over time. Here: today's close minus the close 4 days ago. | A physics input in Model A. In dollars. |
| **VIX** | The US stock market's "fear index": how big a swing in the S&P 500 traders expect over the next 30 days. | `VIX_rel` in step 9: the VIX against its own 60-day average. |
| **Volatility targeting (temperature sizing)** | Holding less when the price is swinging more than usual, so the risk stays steadier. | P2 and P5 (steps 8 and 8b): it cut the worst falls. |
| **Walk-forward testing** | Train on the days so far, test on the next stretch, then move forward and repeat. It gives many test periods instead of one. | Step 1 retrains Model A every 91 days. |
| **Warm-up (settling)** | The time a running average needs before its values stop depending on where the data started. RSI, MACD and ATR need months, not days. | `btc_daily.csv` starts on 1 Sep 2019, so these inputs were still settling in Oct–Dec 2019 (step 4). |
| **XGBoost** | Gradient-boosted trees: trees built one after another, each fixing the last one's mistakes. | Dr. Raif's suggestion. Tried on 3 Dec; behind the Random Forest on the practice exams. |
