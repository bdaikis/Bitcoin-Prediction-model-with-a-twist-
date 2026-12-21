# The models in the presentation graphs

A one-page guide to every model in `results/presentation_graphs/` (both graphs). *Written 21 Dec 2026.* The numbers themselves are in [results.md](results.md), step 17.

## What every model does

Each day, a model looks at Bitcoin's recent prices and predicts one of three things for the close 5 days later: a **big rise**, a **big fall**, or **neither**. "Big" means more than 1.5 × ATR(14), where ATR is the size of a typical day's price range over the last 14 days.

## Why they can be compared fairly

In both graphs, every model is trained and tested in exactly the same way: Model A's method from 8 Dec. Same data file, same question, one training run, the same Random Forest, and the same 751 test days (6 Aug 2024 – 26 Aug 2026). **The only thing that differs between models is the inputs they are given.** So any gap between two models comes from their inputs.

## The input groups

| Group | Inputs | What they measure |
| --- | --- | --- |
| **Price patterns** (technical analysis) | RSI, and three MACD values | Momentum and trend: the same tools traders use |
| **Physics, in dollars** | Velocity, Acceleration, Spring stretch | How fast the price moves, whether that speed is changing, and how far the price is from its 25-day average (Hooke's law: a stretched spring pulls back) |
| **Physics, without units** | Velocity and Acceleration as percentage-style changes, Spring stretch, Temperature | The same ideas, but a $500 move counts differently at $5,000 and at $100,000. Temperature is how much the price jiggles within each day |
| **Trading volume** | Relative volume, Volume trend | Whether more or less Bitcoin is being traded than usual |
| **AI/news and events** | Nine inputs | Market mood (the Fear & Greed index), news tone scored by an AI (FinBERT) that reads headlines, world markets (fear index, US dollar, US shares, interest rates), and whether a Fed meeting is tomorrow |

## The models

In the graphs, the **blue** name and dot are the model; the **orange** name and dot are its baseline.

| Model | Inputs | Count | Its baseline (orange) | What the comparison tests |
| --- | --- | --- | --- | --- |
| **Model A** | Price patterns + physics in dollars | 7 | Model B | Does physics help? (the original 8 Dec model) |
| **Model B** | Price patterns only | 4 | — | The "no physics" version of Model A and of Model A2 |
| **Model A2** | Price patterns + physics without units | 8 | Model B ("no physics") | Do the improved physics inputs help? |
| **Model A4** | Model A2 + trading volume | 10 | Price patterns + trading volume ("no physics", 6 inputs) | Does physics still help once volume is added? |
| **Model A3** (AI/news) | Model A2 + AI/news and events | 17 | Model A2 | Does adding the AI/news inputs help? |

Each baseline differs from its model in **one thing only**, so the gap shows the effect of that one thing.

## One thing to say if asked

Models A2, A3 and A4 were first built in a different way (relearning every 91 days, a slightly different question). In these graphs they are retrained with Model A's method, so here their names stand for **their sets of inputs**. That is what makes the comparison fair.
