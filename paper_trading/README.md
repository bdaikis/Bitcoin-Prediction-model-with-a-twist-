# Paper trading log

A dated record of what each frozen strategy would hold on **Bitcoin**, starting **13 Dec 2026**. No real money is involved.

**Its role (from 16 Dec 2026): a demo.** It shows people how the work behaves in real time. It is not used to test or choose models. Today it logs five trend rules; logging the model's own predictions is an open suggestion in [docs/decisions.md](../docs/decisions.md).

**Why it started:** every Bitcoin day up to 12 Dec 2026 was looked at while building and testing strategies. The future is the only data nobody can have peeked at. See "Stage 3" in [docs/decisions.md](../docs/decisions.md).

| File | Holds |
| --- | --- |
| `positions_log.csv` | One row per decision: the day it was decided, the day it is held, the coin, the strategy, the position (0 to 1), and when the row was written. Rows are only ever added. |
| `prices/BTC.csv` | Bitcoin's daily prices after 12 Dec 2026 that the decisions were based on |
| `prices/` (other files) | The 13 Dec 2026 prices of the 16 retired coins. No longer updated |
| `results_latest.csv` | Bitcoin paper results so far |

**To update it:** run `notebooks/paper_trading.ipynb` (any day, as often as you like), then commit this folder. Yahoo can take a few hours after midnight UTC (8am in Kuala Lumpur) to publish the finished day, so late morning or later works best. The commit date proves each position was written before its result was known.

**Strategies logged, on Bitcoin:** B0 buy-and-hold, B1 the 50-day trend rule, P1 blend, P2 blend + temperature, P5 trend rule + temperature. Their rules are in the notebook and never change.

**Retired on 16 Dec 2026 (Bitcoin only from here on):**

- The same five strategies on 16 other coins: logged for 13 and 14 Dec 2026 only.
- Z1 and Z2, two rules for other coins that use Bitcoin's trend as a filter: logged for 14 Dec 2026 only.
- Their 192 rows stay in `positions_log.csv`. No more are added, and none were measured as results.

**Reading the log:** `logged_utc` shows when a row was written. If it is later than the `held_on` day, the row was added late and proves less.

**When to judge:** not before about a year of days, and then only for big differences (for example, against buy-and-hold). A small edge like P5's over the trend rule would take many years to tell from luck (see "Can an edge this small ever be proven?" in [docs/results.md](../docs/results.md)).
