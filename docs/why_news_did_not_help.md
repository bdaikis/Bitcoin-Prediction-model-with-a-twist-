# Why the news and event inputs did not help Model A2

*Exploratory diagnosis, 16 Dec 2026. Bitcoin only. Nothing here is an official result.*

This page explains the result of step 9 ([results.md](results.md)). It was produced by an AI sub-agent asked to test each possible reason, and its main numbers were then checked a second time. Every number comes from a script in `scripts/news_diagnosis/` (listed at the end), with outputs in `results/news_diagnosis/`. Nothing was tuned to make news "work".

## The short answer

- **The prediction score did not change.** On the fair days (30 Jul 2024 to 12 Dec 2026), Model A3 scored 33.1% balanced accuracy and Model A2 scored 33.7%. The gap is about half a percentage point, and its 95% range runs from 4.4 points worse to 3.6 points better. Guessing gives 33.3%. So both models sit at guessing, with or without the event inputs.
- **What got worse was the trading money.** A3 called "big rise" on fewer of the right days, and a few big days decide the money ($2.63 against $6.96).
- **Nine columns of slow random noise did the same damage.** Added to Model A2, they left $1.72 to $2.43 on the same test. So the lesson is mostly "more slow columns, same amount of data", not "news is harmful".
- **The news tone follows the price.** It is tied to yesterday's and today's price move (correlation +0.18) and not to tomorrow's (+0.02).
- **We can't say news is useless.** This test only sees effects larger than about 2.5 to 4 percentage points, and the early news data is mostly noise.

## Words used here

- **Balanced accuracy:** the average of the three recalls (big rise, neither, big fall). Guessing gives 33.3%.
- **Percentage point:** the gap between two percentages. 34% against 33% is 1 percentage point.
- **95% range:** we resample the days 5,000 times in blocks (20 days on average) and take the middle 95% of the answers. If the range includes zero, the gap could be luck.
- **Design years:** 19 Oct 2020 to 29 Jul 2024. Model A2's recipe was chosen while looking at these days.
- **Fair days:** 30 Jul 2024 to 12 Dec 2026. Nobody looked at them when choosing the recipe. The prediction scores use the 861 of these days whose outcome is known (the last is 7 Dec 2026).
- **Correlation:** a number from −1 to +1. Zero means no straight-line link.

## 1. What got worse: the money, not the prediction score

**Test.** Score the predictions that step 9 saved. Median of 5 seeds.

Fair days (861 days):

| Measure | A2 | A3 | A2 + sentiment | A2 + market mood |
| --- | --- | --- | --- | --- |
| Balanced accuracy | 33.7% | 33.1% | 34.2% | 31.0% |
| Big rise: precision (base rate 17.3%) | 18.9% | 16.2% | 16.7% | 13.3% |
| Big rise: recall | 16.8% | 15.4% | 14.8% | 12.1% |
| Big fall: precision (base rate 18.8%) | 17.9% | 18.4% | 18.3% | 17.1% |
| Big fall: recall | 53.7% | 48.1% | 51.9% | 45.7% |
| Days it says "big rise" | 15.4% | 16.5% | 15.8% | 15.8% |
| Days it says "big fall" | 56.6% | 51.0% | 53.4% | 50.6% |

Design years (1,380 days):

| Measure | A2 | A3 | A2 + sentiment | A2 + market mood |
| --- | --- | --- | --- | --- |
| Balanced accuracy | 34.7% | 34.1% | 35.1% | 35.1% |
| Big rise: precision (base rate 23.8%) | 27.3% | 23.9% | 25.8% | 25.6% |
| Big rise: recall | 37.4% | 28.6% | 29.8% | 34.3% |
| Big fall: precision (base rate 17.2%) | 15.9% | 17.9% | 17.4% | 17.6% |
| Big fall: recall | 36.1% | 40.3% | 44.1% | 32.4% |
| Days it says "big rise" | 32.8% | 28.6% | 27.8% | 32.0% |
| Days it says "big fall" | 39.3% | 39.1% | 43.2% | 32.0% |

Change in balanced accuracy against Model A2 (average of 5 seeds), with its 95% range, in percentage points:

| Model | Design years | Fair days | Whole period |
| --- | --- | --- | --- |
| A3 | −0.3 (−4.0 to +3.3) | −0.5 (−4.4 to +3.6) | −0.6 (−3.4 to +2.2) |
| A2 + sentiment | +0.6 (−2.2 to +3.6) | +0.2 (−3.8 to +4.3) | +0.3 (−2.1 to +2.8) |
| A2 + market mood | +0.5 (−3.2 to +4.0) | −2.7 (−5.2 to −0.1) | −0.7 (−3.3 to +1.9) |

**What this shows.**

- **No measurable change in prediction quality.** Eight of the nine ranges include zero.
- **All four models are at guessing.** Every model's own 95% range includes 33.3% (for example A2 on the fair days: 28.5% to 38.6%).
- **A3 was behind on 5 of 5 seeds on the fair days, but only by 0.4 to 0.6 points each.** The seeds agree because they all see the same days. The 95% range shows that a different set of days could flip the gap.
- **One exception: market mood on the fair days** (−2.7 points, range −5.2 to −0.1). It is one of nine comparisons, so one such result can appear by luck. Section 2 gives a possible reason.

**Then why did the money fall?** (whole period, 19 Oct 2020 to 12 Dec 2026)

- **A3 caught fewer real rises.** Its "big rise" recall was 24.3% against 30.9% for A2 (5 seeds pooled). The gap is −6.6 points, range −11.6 to −1.2. Its precision was 21.9% against 25.3% (gap −3.4 points, range −7.2 to +0.2).
- **Trading only used the "big rise" call.** The rule was: buy after a "big rise" call, hold one day.
- **The days A3 dropped were good ones.** On days only A2 bought (186 days), Bitcoin rose 0.50% on average the next day. On days only A3 bought (133 days), it fell 0.11%.
- **A few days decide the money.** Bitcoin's whole-period log growth was 1.42. Its 20 best days alone add up to 2.13. A2 held Bitcoin on 46% of those 20 days; A3 on 30%.
- **The money gap itself is larger than day-to-day luck** (A3 was ahead in 0.6% of resamples). But section 5 shows that random noise columns produce the same gap. So the gap is real, and it is not about news.

## 2. No single event input has a steady link to the label

**Test.** Split each input into thirds (low, middle, high) inside three periods of about 860 days each. Compare how often a big rise followed the high third and the low third.

- P1: 20 Oct 2019 to 28 Feb 2022.
- P2: 1 Mar 2022 to 29 Jul 2024.
- P3: 30 Jul 2024 to 7 Dec 2026 (the fair days).

Share of big rises after the high third minus after the low third, in percentage points. A star means the 95% range excludes zero.

| Input | P1 | P2 | P3 | Same sign in all three? |
| --- | --- | --- | --- | --- |
| FNG (Fear & Greed level) | +15.3* | +6.1 | +7.9 | yes |
| FNG_chg7 | +11.3* | +1.1 | −3.5 | no |
| News_tone7 | −5.6 | −8.2 | +5.6 | no, it flips |
| News_tone_chg | −2.1 | +2.4 | −7.7* | no |
| VIX_rel | +2.9 | +3.4 | +0.7 | yes, but tiny |
| DXY_ret20 (dollar) | −5.9 | −4.7 | +2.1 | no |
| SPX_ret20 (S&P 500) | +9.2 | +5.1 | −0.9 | no |
| Rate_chg20 (interest rate) | +4.0 | −2.0 | +8.0 | no |
| Event_tomorrow (Fed day) | +2.2 | −6.8 | −1.6 | no (only 18 or 19 flagged days per period) |

**What this shows.**

- **Seven of nine inputs change sign between periods.** A forest that learns the P1 and P2 pattern meets the opposite pattern later.
- **News tone flipped.** In P1 and P2, the most negative third of news tone was followed by *more* rises (30.9% against 25.3%, then 25.5% against 17.3%). In P3 it was followed by *fewer* (13.9% against 19.5%).
- **The interest-rate input flipped too.** In P2, big falls followed the high third 24.5% of the time against 13.3% for the low third (+11.2 points, range +0.6 to +21.6). In P3 the gap was −2.4 points. The model learned "rising rates, falling Bitcoin" from 2022, and it stopped holding. This may be why market mood did worst on the fair days.
- **Few links stand out at all.** We made 81 checks (9 inputs, 3 periods, 3 measures). Eight ranges exclude zero (a ninth ends just below zero and is hidden by rounding). Luck alone gives about 4. None repeats in all three periods.
- **Fear & Greed is the only steady one, and it is not new information.** Model A2's inputs predict 57% of its ups and downs (it moves with MACD, rank correlation +0.79). RSI shows the same pattern on its own (+23.3, +8.2 and +2.8 points).
- **The Fed-day flag has too few days to learn from:** 18 or 19 flagged days per period.

## 3. News follows the price; it does not lead it

**Test.** Correlate each day's news tone with Bitcoin's return on the days before and after (20 Oct 2019 to 7 Dec 2026). "Tone day" is the date printed on the headline.

| Bitcoin's return on... | Correlation with the tone | 95% range |
| --- | --- | --- |
| 3 days before | +0.11 | +0.07 to +0.15 |
| 2 days before | +0.13 | +0.09 to +0.17 |
| the day before | +0.18 | +0.14 to +0.22 |
| the same day | +0.18 | +0.13 to +0.23 |
| the day after | +0.02 | −0.02 to +0.06 |
| 2 days after | 0.00 | −0.04 to +0.04 |
| 3 days after | +0.01 | −0.03 to +0.045 |

**What this shows.**

- **Headlines describe what the price just did.** Past and same-day returns explain 10.6% of the daily tone. The next five days' returns explain 0.0%.
- **Price headlines carry most of the tone.** 40.3% of headlines contain a price-move word or a dollar figure ("Bitcoin dives below $75K"). They supply 55.6% of the total size of the scores. Their tone has correlation +0.21 with yesterday's return; the other headlines' tone has +0.04.
- **The model's input is a blurred copy of inputs it already had.** `News_tone7` has correlation +0.49 with RSI and +0.47 with Spring_Stretch. Its correlation with the next 5 days' return is −0.03 (range −0.12 to +0.05).

**What the one-day delay costs.** Almost nothing we can measure.

- Link with the next day's return: +0.005 for the delayed tone the model used, +0.018 for tone with no delay. Both ranges include zero.
- The delayed and not-delayed 7-day tones are nearly the same series (correlation 0.95).
- We refitted A3 with the news *not* delayed (unsafe, for diagnosis only; 2 seeds). Balanced accuracy went from 34.3% to 33.4%. Money went from $2.31 to $2.87. Both moves are inside the spread of the noise runs in section 5.

**One hint that stays open.** In the fair days only, the tone had a small link with the *next* day's return: +0.10 with no delay (range +0.02 to +0.17) and +0.07 with the delay (range −0.01 to +0.13). In P1 and P2 it was −0.01 and −0.02 (with the delay). This is one check among many, and the no-delay version may be a time-zone overlap. It is a lead, not a finding.

## 4. Slow inputs give the forest few independent examples

**Test.** Measure how slowly each input changes, and compare training accuracy with test accuracy.

| Input | Correlation with its own value the day before | Days until that falls below 0.5 | Independent examples in the first training year (360 days) | In all 2,606 days |
| --- | --- | --- | --- | --- |
| FNG | 0.97 | 38 | about 10 | about 19 |
| Rate_chg20 | 0.96 | 16 | about 8 | about 81 |
| VIX_rel | 0.94 | 16 | about 9 | about 77 |
| SPX_ret20 | 0.96 | 14 | about 14 | about 100 |
| DXY_ret20 | 0.96 | 16 | about 18 | about 80 |
| News_tone7 | 0.94 | 7 | about 26 | about 31 |
| The label "big rise", for comparison | 0.64 | 2 | about 65 | about 488 |

**What this shows.**

- **A slow input is a clock.** Its value barely changes from day to day, so its value tells the forest roughly *when* a day was. The forest can then learn "this stretch was a rising stretch" instead of a rule.
- **Stretches do not repeat.** In 91-day blocks, the share of big rises ranged from 4.4% to 56.0%. One block's share says nothing about the next block's (correlation −0.01).
- **Training accuracy went up; test accuracy did not.** Averaged over the 25 retrains (2 seeds), balanced accuracy on the training days was 67.5% for A2 and 74.7% for A3. On new days it was 34.9% and 34.3%. With the nine event inputs alone it was 73.8% in training and 33.0% on new days.
- **The first retrain is the worst case.** With 360 training days, A3 scored 90.9% in training (A2: 86.1%).

**Two things this test did not support.**

- **"Test values fall outside the training range."** They rarely do. On average 0% to 3.2% of test days were outside the training minimum and maximum for the event inputs. Model A2's own three MACD columns were worse (3.6%, 6.8% and 8.4%), because MACD is in dollars.
- **"Only the event inputs are slow."** Model A2's own inputs are slow too (RSI: about 17 independent examples in the first year; MACD: about 14). A forest could already tell the date fairly well from A2's eight inputs: 47.6% of the variation in the day number at depth 5, against 49.2% with the nine event inputs added. So the event inputs made an existing weakness worse. They did not create it.

## 5. More columns, same data: the noise control

**Test.** Refit the walk-forward with the nine event inputs replaced by nine columns that cannot know anything about Bitcoin. Three draws of each kind, seeds 42 and 1 (6 runs per kind).

- **White noise:** nine columns of random numbers.
- **Shuffled:** the nine real inputs with their days shuffled.
- **Slow random:** nine random columns made slow (correlation 0.96 with the day before).
- **Slid in time:** the nine real inputs moved by 2 to 6 years, so they keep their slowness but no longer line up with the price.

The refits of A2, A3, A2 + sentiment and A2 + market mood gave exactly the predictions step 9 saved.

| Model | Runs | Balanced accuracy, training days | Balanced accuracy, test days | Importance given to the 9 extra columns | $1 became (lowest – median – highest) |
| --- | --- | --- | --- | --- | --- |
| A2 | 2 | 67.5% | 34.9% | | $6.96 – $7.69 – $8.42 |
| A3 (real event inputs) | 2 | 74.7% | 34.3% | 42% | $1.99 – $2.31 – $2.63 |
| A2 + 9 white-noise columns | 6 | 70.4% | 34.7% | 27% | $3.14 – $4.71 – $7.48 |
| A2 + 9 shuffled real inputs | 6 | 70.2% | 34.6% | 24% | $2.42 – $3.49 – $4.17 |
| A2 + 9 slow random columns | 6 | 76.5% | 34.5% | 49% | $1.72 – $1.92 – $2.43 |
| A2 + 9 real inputs slid in time | 6 | 75.8% | 35.2% | 44% | $1.59 – $2.29 – $3.42 |
| The 9 event inputs alone | 2 | 73.8% | 33.0% | | $0.99 – $1.24 – $1.49 |

**What this shows.**

- **Pure noise costs money too.** Over the whole period, 23 of the 24 noise runs ended below Model A2 with the same seed. In the design years all 24 did ($1.58 to $6.19, against $6.79 to $7.14 for A2).
- **Slow noise costs as much as the real event inputs.** A3's two runs made $1.99 and $2.63. The six slow-noise runs made $1.72 to $2.43: all six less than A3's better run, three of them less than A3's worse run, and all of them far less than Model A2 ($6.96 and $8.42).
- **Slow noise costs more than fast noise.** The two ranges do not overlap ($1.72 to $2.43 against $3.14 to $7.48). This supports section 4.
- **The balanced accuracy cannot tell any of them apart.** The 24 noise runs scored 32.9% to 37.0% on the test days. A2 scored 34.9% and A3 34.3%.
- **"42% of the importance" was not evidence of usefulness.** Slow random columns got 49%. A forest splits on whatever columns it is given.
- **On the fair days, the real inputs did slightly worse than noise for money.** A3 made $0.72 on both seeds. The 24 noise runs made $0.74 to $1.63; A2 made $1.03 and $1.18; buy-and-hold made $0.72. This is a small sample, so treat it as a hint.

**Our reading (interpretation, not a test).** Model A2's recipe was picked because it did well in the design years. Any change, even adding noise, moves it away from that lucky spot. That is why "A3 made less money than A2" looked like strong evidence against news when it was mostly a property of the comparison.

## 6. Did the forest get anything real from the event inputs?

**Test.** Train A3 as usual. Then shuffle the event columns inside each test quarter and score again. If a column carries nothing, the score should not move.

- **Shuffling all nine event columns lowered A3's balanced accuracy by 2.2 percentage points** (95% range −4.1 to −0.1 for seed 42). The same test on 12 noise runs moved the score by −0.6 to +1.3 points.
- **Two columns cause most of it:** `News_tone7` (−1.6 points; −2.3 on the fair days) and `VIX_rel` (−1.2 points). `FNG` did nothing (+0.1 points).
- **Shuffling Model A2's own eight columns inside A3 cost only 0.8 points.**

**What this shows, and what it doesn't.** A3's forest does lean on the news tone on new days. But A3 is not better than A2 overall. Our reading (interpretation): the forest swapped part of what it got from the price inputs for the news tone, which is a blurred copy of them (correlation +0.49 with RSI). The swap gained nothing. We could not separate this from "news tone holds a little real information that the extra noise cancels out". Both fit the numbers.

## 7. Data-quality limits that could hide a real effect

**Test.** Look at the headlines themselves (44,769 headlines).

| Year | Headlines per day | Share of `News_tone7`'s ups and downs that is sampling noise | Reliability of `News_tone7` (0 to 1) | Headlines naming Bitcoin or BTC | Headlines with a price word |
| --- | --- | --- | --- | --- | --- |
| 2020 | 5.8 | 48% | 0.57 | 53.7% | 23.6% |
| 2021 | 13.6 | 37% | 0.67 | 73.5% | 27.3% |
| 2022 | 10.5 | 47% | 0.78 | 63.4% | 27.5% |
| 2023 | 10.0 | 64% | 0.44 | 68.0% | 29.6% |
| 2024 | 18.9 | 34% | 0.72 | 78.8% | 38.3% |
| 2025 | 25.2 | 17% | 0.84 | 83.1% | 39.0% |
| 2026 | 37.8 | 7% | 0.90 | 95.3% | 58.3% |

"Reliability" comes from splitting the headlines into two random halves and checking whether the two halves give the same 7-day tone. 1 means they agree fully.

**What this shows.**

- **Early news tone is mostly noise.** One headline's score has a spread (standard deviation) of 0.48. On days with 1 to 5 headlines, the daily tone's spread (0.238) is what sampling noise alone would give (0.243). The model learned from these years first.
- **The input is not the same instrument through time.** Cut-offs learned on 2019 to 2021 put 6% of 2024's days in the "negative" third and 65% in the "positive" third. In 2026 they put 52% in the "negative" third.
- **The mix of headlines changed.** In 2019, 47.3% named Bitcoin and 20.1% had a price word. In 2026, 95.3% and 58.3%.
- **Some headlines are off topic or misread.** Two examples from a random sample: "Facebook account hacked, friends solicited in growing scheme" scored −0.87. "Nigerians Turn to Crypto Assets as Currency Weakens" scored −0.92, though it describes people buying crypto. These are examples, not a count.
- **54% of headlines score close to neutral** (within ±0.2), so few headlines move the tone.
- **A small mismatch with the docs, now corrected:** the scored file marks 95.6% of headlines as date-only. The docs said about 97 in 100, which was the share before duplicates were removed.

## What would have to change for news to have a chance

These are suggestions drawn from the evidence above. None is tested or decided.

1. **A sharper test first.** The score's 95% range is about ±2.5 to 4 percentage points, and noise columns alone score 32.9% to 37.0%. Any new input should be run next to a noise control. Otherwise we can't tell a real effect from luck (sections 1 and 5).
2. **Add one fast input at a time, not nine slow ones.** Slow columns did the most damage (sections 4 and 5).
3. **Take the price out of the news.** Most of the tone is the price talking (section 3). An input built from non-price headlines, or from the part of tone that past returns do not explain, would at least be new information.
4. **Use timed news and faster prices.** The tone's link is with the same day and the day before. Only 4.4% of headlines have an exact time. Daily bars with a one-day delay cannot see a reaction that takes hours (section 3).
5. **Use news only where there is enough of it.** Reliability was 0.57 in 2020 and 0.90 in 2026 (section 7). The small next-day link appeared only in 2024 to 2026.
6. **Don't expect much from the slow market inputs.** Their links to the label changed sign between periods (section 2).

## Limits of this diagnosis

- **Everything here is exploratory** and was done after seeing step 9's results.
- **The noise control used 2 seeds and 3 draws of each kind** (6 runs per kind). The dollar ranges across runs are not a formal test.
- **Balanced accuracy is a blunt tool here.** It cannot see effects smaller than about 2.5 to 4 percentage points. "No measurable change" is not "no effect".
- **Many checks were made**, so one or two will stand out by luck. We flagged this where it matters.
- **The thirds in section 2 are cut inside each period.** They describe the data; they are not usable inputs.
- **The shuffle test in section 6 is hard to read** when inputs are tied to each other, as news tone and RSI are.
- **The headline word search is crude.** "Price word" and "names Bitcoin" are simple text matches.
- **One news source, headlines only, one language model (FinBERT).** Nothing here tests full articles, other sources or other models.
- **The headlines were collected in Dec 2026.** What Google returns today for a 2019 date may differ from what a reader saw in 2019. We did not test this.
- **The money figures use the step 9 trading rule.** The project no longer judges models on money; they are here only to explain the step 9 result.

## Scripts (in `scripts/news_diagnosis/`)

Run each from the repo folder, for example `python scripts/news_diagnosis/q1_score_saved_signals.py`. They need the same libraries as the step 9 notebook. Tables and printed outputs (`*_out.txt`) are in `results/news_diagnosis/`. Before running `q5_refit_controls.py` again, delete `results/news_diagnosis/q5_runs.csv` and `q5_quarters.csv`, because it adds to them.

| Script | Answers |
| --- | --- |
| `common.py`, `model_tools.py`, `trading_tools.py` | shared setup: data, label, scoring (the same code as steps 9 and 11) |
| `q1_score_saved_signals.py` | section 1 tables and 95% ranges |
| `q1b_money_gap.py` | where the money gap comes from |
| `q1c_buy_signal_ranges.py` | ranges for precision and recall |
| `q2_single_input_signal.py` | section 2 |
| `q3_lead_lag.py`, `q3b_no_delay_refit.py` | section 3 |
| `q4_calendar.py` | section 4, and how much the event inputs repeat A2's inputs |
| `q5_refit_controls.py`, `q5b_summarise.py` | section 5 (about 25 minutes) |
| `q5c_shuffle_in_test.py`, `q5d_shuffle_groups.py` | section 6 (about 25 minutes) |
| `q6_data_quality.py` | section 7 |
