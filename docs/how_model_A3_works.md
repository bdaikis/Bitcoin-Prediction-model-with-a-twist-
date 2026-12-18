# How Model A3 works, and what to say when someone asks

Model A3 is Model A2 with news and market inputs added. It is the model that holds the group's stated novelty, and the one with a second AI inside it, so it is the one people ask about. This page explains it step by step and gives answers you can say out loud. *Written 18 Dec 2026. Every number is copied from saved code output; the last section says where each one comes from.*

## The 20-second answer

> "Model A3 is a Random Forest: 500 simple decision trees that each vote on what Bitcoin will do in the next 5 days. Every day it looks at 17 numbers. Eight come from the price, and four of those are physics ideas. Nine come from news and the wider market. The news number is made by a second AI, a language model called FinBERT, which reads each headline and scores it from −1 for bad news to +1 for good news. It is not a chatbot. It looks for patterns in past days and checks whether they repeat."

If you only have one more sentence, add the honest one:

> "On recent days its predictions were at guessing level, with or without the news, and showing that carefully is our result."

## The whole thing in one picture

```text
Daily Bitcoin prices ──► 8 price inputs ─────────────┐
(Yahoo Finance)          (4 of them physics)         │
                                                     ├─► Random Forest ──► big rise /
Headlines ──► FinBERT ──► score per headline ──┐     │   (500 trees vote)   neither /
(Google News)  (language AI)                   ├─► 9 event inputs          big fall
Fear & Greed, VIX, dollar, S&P 500, ───────────┘
interest rate, Fed decision days
```

## Step by step

### 1. Collect the data

- **Prices:** Bitcoin's daily open, high, low and close from Yahoo Finance.
- **News:** 44,769 Bitcoin headlines from Google News, Jul 2019 to Dec 2026. Headlines only, not the articles.
- **Mood and markets:** the crypto Fear & Greed Index, the VIX (a measure of fear in the US stock market), the US dollar index, the S&P 500 and the 10-year US interest rate.
- **Calendar:** the 63 scheduled US Federal Reserve decision days from 2019 to 2026.

### 2. Let FinBERT read the headlines

FinBERT is a language model that was trained on financial news. Give it a sentence and it returns three chances: positive, negative, neutral. Our score is the chance of positive minus the chance of negative, so it runs from −1 to +1.

Three test sentences we gave it:

| Sentence | Score |
| --- | --- |
| "Bitcoin crashes 20% as investors panic" | −0.48 |
| "Bitcoin surges to a record high on strong demand" | +0.91 |
| "Bitcoin price is unchanged on Tuesday" | −0.02 |

Most real headlines are dull: 54% score close to neutral, and the average over all headlines is −0.027.

FinBERT is the only part that "reads". It does not know what Bitcoin did next, and it does not predict anything. It only turns words into a number.

### 3. Turn everything into 17 numbers per day

| Group | Input | What it measures, in plain words |
| --- | --- | --- |
| Technical | RSI | Has the price risen or fallen a lot lately? |
| | MACD (three columns) | Is the short-term trend above or below the longer one? |
| Physics | Velocity | How fast the log price moved over the last 4 days |
| | Acceleration | Is that move speeding up or slowing down? |
| | Spring stretch | How far the price is from its 25-day average (Hooke's law: a stretched spring pulls back) |
| | Temperature | How hard the price jiggled over the last 14 days |
| News | News tone | The average headline score over the last 7 days |
| | Change in tone | The last 3 days' tone minus the last 30 days' |
| Mood | Fear & Greed | The index, and its change over 7 days |
| Markets | VIX | The VIX against its own 60-day average |
| | Dollar, S&P 500 | Their change over 20 trading days |
| | Interest rate | Change in the 10-year US rate over 20 trading days |
| Calendar | Fed day | Is a scheduled Fed decision tomorrow? |

The first 8 are Model A2's inputs. The last 9 are what Model A3 adds.

### 4. Define the answer it must learn

For each past day we look ahead 5 days and ask which happened first:

- **big rise:** a close above that day's close + 1.5 × ATR(14);
- **big fall:** a close below that day's close − 1.5 × ATR(14);
- **neither:** no such close within 5 days.

ATR is the average size of a day's price range over the last 14 days. So "big" means well beyond an ordinary day.

Only this answer uses future prices. The 17 inputs never do.

### 5. Train the forest

- **One decision tree** is a short list of yes/no questions about the inputs, such as "is the temperature high?" then "is the news tone falling?". At the end of each path it gives an answer: big rise, neither or big fall. The tree chooses its own questions and cut-off values from the past days it is shown.
- **One tree is unreliable.** So we grow 500, each on a random sample of the past days, and each allowed to look at only a random few of the inputs at every question. This makes the trees different from each other.
- **The forest's answer is the majority vote** of the 500 trees.
- **Each tree may ask at most 5 questions in a row.** This keeps it from memorising single days.
- **Rare answers count more.** Most days are "neither", so mistakes on rises and falls are given more weight. Otherwise the forest would learn to say "neither" every day.

### 6. Never let it see the future

- **Walk-forward testing.** The forest first learns from the first 365 days, starting on 20 Oct 2019 (less the 5-day gap below). It then predicts the next 91 days, which it has never seen. Then it is trained again on all the days so far, predicts the next 91, and so on: 25 rounds, giving 2,246 predicted days from 19 Oct 2020 to 12 Dec 2026.
- **A 5-day gap.** The last 5 training days before each test block are left out, because their answers depend on prices inside the test block.
- **News counts a day late.** Google gives most headlines a date but no time (95.6% of them). We cannot know whether such a headline came before or after the day's close, so it only counts from the next day.

### 7. Repeat five times

A forest has randomness in it, so we run the whole thing with 5 different random seeds and report the median. With 100 trees, the results of the 5 runs were spread over $2.39; with 500 trees, over $0.83.

## What the forest relied on

"Importance" is the share of the forest's splitting that an input did. It shows what the forest used, not what was useful.

| Input | Importance |
| --- | --- |
| MACD | 10.6% |
| MACD signal line | 10.5% |
| Temperature | 10.5% |
| RSI | 8.6% |
| Change in the interest rate | 7.8% |
| News tone | 6.6% |
| Dollar | 6.4% |
| VIX | 6.3% |
| Spring stretch | 6.0% |
| Fed day tomorrow | 0.0% |

The nine news and market inputs together took 42% of the importance. So the forest did use them. The Fed-day flag was hardly used at all (0.0%): there are too few such days to learn from.

## What we found

| Measure | Model A2 (no news) | Model A3 (with news) |
| --- | --- | --- |
| Balanced accuracy on the newest days (guessing = 33.3%) | 33.7% | 33.1% |
| What $1 became, Oct 2020 – Dec 2026 | $6.96 | $2.63 |

- **The prediction score did not change.** The gap is −0.5 points, with a 95% range of −4.4 to +3.6. Both models are at guessing level.
- **The trading result fell, but not because of news.** Replacing the nine inputs with nine columns of slowly changing random numbers left $1.72 to $2.43, much the same.
- **So Model A3 was dropped.** Model A2 is the model in the live demo.
- **Against 30 sets of random columns (step 16),** the AI news tone landed in the middle: 14 sets scored below it and 16 above. So it did what random numbers do.
- **The same inputs were tried on Model S1's question** ("is a big move coming?") on 18 Dec, step 14. They did not help there either: the copy with all nine scored 51.96% on the development days against 53.40% for Model S1 alone.
- **Why daily news does not help:** the tone of the headlines follows the price. It describes what just happened. The full story is in [why_news_did_not_help.md](why_news_did_not_help.md).

## Questions you may get

**"Is this AI like ChatGPT?"**
No. The predictor is a Random Forest, a much simpler kind of machine learning: 500 decision trees voting. The only language model is FinBERT, and its one job is to score headlines.

**"So the AI reads the news and decides?"**
FinBERT reads headlines and gives each a score. That score becomes one of 17 inputs. The forest decides, and to the forest the news is just another column of numbers.

**"How does it learn?"**
It is shown past days with their inputs and what happened next. Each tree looks for yes/no questions that separate the days before a big rise, the days before a big fall, and the rest. Nobody tells it the rules.

**"Does every tree look at all 17 inputs?"**
No. Every tree is *allowed* to use any of them, but at each question it is offered only 4, picked at random, and must choose the best of those. A tree asks at most 5 questions in a row, so in practice each tree ends up using only some of the inputs. Different trees get different offers, which is what makes them disagree usefully.

**"Can't you just show every tree every input?"**
We tried it on Model S1 (step 15). It did not help: the score was 53.40% with the standard few inputs offered, 53.03% with half and 52.87% with all. When every tree sees everything, the trees tend to come out alike, and a vote among look-alikes corrects less.

**"Why 500 trees and not one?"**
One tree changes a lot if you change the data slightly. Averaging many different trees cancels much of that noise. We measured it: the spread between runs fell from $2.39 to $0.83 when we went from 100 to 500 trees.

**"Could it be cheating by seeing the future?"**
We guard against that in three ways: it is always tested on days after the ones it learned from; the 5 days whose answers overlap the test block are left out; and headlines without a time stamp count a day late.

**"What is the physics in it?"**
Four inputs. Velocity and acceleration of the log price. Spring stretch: the distance from the 25-day average, like a spring that pulls back. Temperature: how hard the price jiggles. These are in Model A2 and Model A3 alike.

**"Does it work?"**
Not as a predictor. On the newest days it scored 33.1% where guessing scores 33.3%. What we can show is narrower: the physics inputs lifted Model A2 above its twin without them, and the news inputs changed nothing we could measure.

**"Why didn't the news help?"**
Headlines mostly report what the price has just done, so they add little the price inputs don't already hold. We only had headlines, from one source, counted a day late. And random number columns hurt the trading result as much as the news did.

**"Then why show it?"**
Because a careful "no" is a result. We promised to test news and events, we tested them with a control, and we report what happened.

**"Did an AI build this for you?"**
An AI coding assistant (Claude Code) helped write and run the notebooks, check for errors and audit the numbers. The group made the decisions and checked the work. It is credited on the last slide.

**"Can I trade with it?"**
No. No real money was used, it is not financial advice, and its predictions are at guessing level.

## Words to be careful with

| Don't say | Say instead |
| --- | --- |
| "The AI predicts Bitcoin." | "The model makes a call each day. On recent days its calls were at guessing level." |
| "News made the model worse." | "News did not measurably change the predictions. The trading result fell, and random noise columns did the same." |
| "The AI understands the news." | "A language model scores each headline from −1 to +1." |
| "It learned the market." | "It looks for patterns in past days. Most did not repeat." |

## Where each number comes from

| Number | Source |
| --- | --- |
| 44,769 headlines; 54% near neutral; average −0.027; the three test sentences | Saved output of `notebooks/00e_get_news_sentiment.ipynb` |
| 95.6% of headlines with a date only | [results.md](results.md), step 9 |
| 63 Fed decision days | `data/market_and_event_data_notes.txt` |
| 17 inputs; 365 and 91 days; 25 rounds; 2,246 days; 500 trees; at most 5 questions | Code and saved output of `notebooks/step9_events_and_ai.ipynb` |
| Importance of each input; 42% | `results/step9_events_and_ai/model_A3_input_importance.csv` and the notebook's output |
| 33.7% against 33.1%; −0.5 points (−4.4 to +3.6) | `results/news_diagnosis/` and [results.md](results.md), step 9 |
| $6.96 and $2.63; $1.72 to $2.43 | `results/step9_events_and_ai/` and `results/news_diagnosis/` |
| Spread of $2.39 and $0.83 | [results.md](results.md), step 5 |
