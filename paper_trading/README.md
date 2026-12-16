# Paper trading: a live demo of the model

A dated record of what **Model A2 predicts for Bitcoin each day**, and of what the model and five simple trend rules would hold. No real money is involved.

**Its role: a demo.** It shows people how the model works in real time. It is not used to test or choose models ([docs/decisions.md](../docs/decisions.md), 16 Dec 2026).

**Read this before showing it to anyone:** Model A2 has not been shown to predict better than guessing. On the days after it was designed its balanced accuracy was 33.7%, and guessing gives 33.3% ([docs/results.md](../docs/results.md), step 11). The demo shows *how* the model works, not *that* it works.

| File | Holds |
| --- | --- |
| `model_predictions_log.csv` | One row per day since 14 Dec 2026: Model A2's prediction (big rise, neither, big fall), the five forests' votes, the close, and the two price levels that decide the outcome. Rows are only ever added. |
| `model_scorecard.csv` | Rebuilt on every run: each logged prediction with its outcome and whether it was right, once known |
| `positions_log.csv` | One row per decision: the day it was decided, the day it is held, the coin, the strategy, the position (0 to 1), and when the row was written. Rows are only ever added. |
| `prices/BTC.csv` | Bitcoin's daily prices after 12 Dec 2026 that the decisions were based on |
| `prices/` (other files) | The 13 Dec 2026 prices of the 16 retired coins. No longer updated |
| `results_latest.csv` | Paper results of the five trend rules since 13 Dec 2026 |
| `results_latest_with_model.csv` | The model next to the trend rules since 15 Dec 2026 (appears once there are 2 days) |

**To update it:** run `notebooks/paper_trading.ipynb` (any day, as often as you like), then commit this folder. Yahoo can take a few hours after midnight UTC (8am in Kuala Lumpur) to publish the finished day, so late morning or later works best. The commit date proves each row was written before its result was known.

**How a prediction is scored.** At a day's close the model names what comes first within 5 days:

- **big rise:** a close above that day's close + 1.5 × ATR(14);
- **big fall:** a close below that day's close − 1.5 × ATR(14);
- **neither:** no such close within 5 days.

The answer logged is the one most of the model's five forests give; a tie counts as "neither". The scorecard marks it right or wrong as soon as the outcome is decided.

**Strategies in `positions_log.csv`, on Bitcoin:**

- **A2, from 15 Dec 2026:** hold Bitcoin the day after Model A2 says "big rise"; otherwise cash.
- **From 13 Dec 2026:** B0 buy-and-hold, B1 the 50-day trend rule, P1 blend, P2 blend + temperature, P5 trend rule + temperature.

Their rules are in the notebook and never change.

**Retired on 16 Dec 2026 (Bitcoin only from here on):**

- The five trend rules on 16 other coins: logged for 13 and 14 Dec 2026 only.
- Z1 and Z2, two rules for other coins that use Bitcoin's trend as a filter: logged for 14 Dec 2026 only.
- Their 192 rows stay in `positions_log.csv`. No more are added, and none were measured as results.

**Reading the logs:** `logged_utc` shows when a row was written. If it is later than the day the row is about, the row was added late and proves less. The model's first prediction (close of 14 Dec) was written on 16 Dec.

**When to judge:** this is a demo, so it is not for judging. A few hundred predictions would be needed before the scorecard meant anything.
