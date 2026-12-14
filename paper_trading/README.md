# Paper trading log

A dated record of what each frozen strategy would hold, starting **13 Dec 2026**. No real money is involved.

**Why:** every Bitcoin day up to 12 Dec 2026 was looked at while building and testing strategies. The future is the only data nobody can have peeked at, so this log is the only fully clean test. See "Stage 3" in [docs/decisions.md](../docs/decisions.md).

| File | Holds |
| --- | --- |
| `positions_log.csv` | One row per decision: the day it was decided, the day it is held, the coin, the strategy, the position (0 to 1), and when the row was written. Rows are only ever added. |
| `prices/` | The daily prices after 12 Dec 2026 that the decisions were based on |
| `results_latest.csv` | Paper results so far (appears once there are at least 2 days) |
| `results_latest_with_Z.csv` | The 16-coin panel from 14 Dec 2026, with Z1 and Z2 next to B0, B1 and P5 |

**To update it:** run `notebooks/paper_trading.ipynb` (any day, as often as you like), then commit this folder. Yahoo can take a few hours after midnight UTC (8am in Kuala Lumpur) to publish the finished day, so late morning or later works best. The commit date proves each position was written before its result was known.

**Strategies logged:**
- **From 13 Dec 2026,** on Bitcoin and on the 16-coin panel: B0 buy-and-hold, B1 the 50-day trend rule, P1 blend, P2 blend + temperature, P5 trend rule + temperature.
- **From 14 Dec 2026,** on the 16 coins only: Z1 (the coin's 50-day rule, in cash whenever Bitcoin is not above its own 50-day average) and Z2 (the same filter on P5). They were added after step 9b, so they have their own start date.

Their rules are in the notebook and never change.

**When to judge:** not before about a year of days, and then only for big differences (for example, against buy-and-hold). A small edge like P5's over the trend rule would take many years to tell from luck (see "Can an edge this small ever be proven?" in [docs/results.md](../docs/results.md)).
