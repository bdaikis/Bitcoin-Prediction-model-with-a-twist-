# Does the luck check work? A test on made-up markets where the truth is known.
#
# The luck check (steps 8, 8b, 9, 9b) asks: "several candidates were tried; could the best one's
# lead over the baseline be luck?" It answers with a p-value, and p below 0.05 counts as an alarm:
# "probably not luck". Before trusting it, we should know two things:
#   1. When NO candidate is truly better, how often does it raise a false alarm? (Should be rare.)
#   2. When one candidate IS truly better, how often does it notice? (Depends on how much better.)
#
# A version of this test was run on 14 Dec 2026, but its code and output were not saved. This
# script is a new, saved version, written on 18 Dec. Its settings were fixed and committed before
# the full run. Its numbers need not equal the lost ones.
#
# How a made-up world is built:
#   - The baseline is the real 50-day trend rule on Bitcoin (its saved daily returns from step 9),
#     with its days resampled in blocks. So every world has realistic calm and wild stretches.
#   - Each of 7 candidates is a blend: mostly the baseline's own ups and downs, plus its own random
#     noise, scaled so that its TRUE average return and its TRUE size of swings equal the
#     baseline's. Day-by-day correlation with the baseline: 0.9. So no candidate is truly better.
#   - In the "one better candidate" worlds, candidate 1 gets a fixed extra return every day.
#
# Run from the repo's top folder:   python scripts/check_luck_check_on_simulated_data.py
# It takes about 20 minutes. It writes results/method_checks/luck_check_simulation.csv and .txt.
# The luck-check code itself is not copied here: it is taken from the step 8b notebook as it is.

import io
import json
import os
import sys
import time
from contextlib import redirect_stdout

os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import pandas as pd

# ---- settings, fixed before the full run ---------------------------------------------------------
N_WORLDS = 120                       # made-up worlds per scenario
N_CANDIDATES = 7                     # as many as the real rounds tried
CORRELATION = 0.9                    # each candidate's day-by-day correlation with the baseline
EXTRA_PER_YEAR = [0.0, 0.10, 0.50]   # candidate 1's true extra return per year: none, small, large
ALARM_BELOW = 0.05                   # the luck check "raises an alarm" when p is below this
WORLD_BLOCK = 20                     # average block length, in days, when resampling the baseline
FIRST_SEED = 1000                    # world number w uses random seed FIRST_SEED + w, in every scenario:
                                     # the three scenarios use the same worlds, and only the extra return differs
OUT = "results/method_checks"

# A dry run tests the code on 3 worlds with other seeds, so that no real result is seen early.
DRY_RUN = os.environ.get("DRY_RUN") == "1"
if DRY_RUN:
    N_WORLDS, FIRST_SEED, OUT = 3, 900000, os.environ["DRY_OUT"]


def notebook_functions(notebook, cell_number):
    # Runs one code cell of a notebook (a cell that only defines functions) and returns what it defined.
    cells = json.load(open(notebook, encoding="utf-8"))["cells"]
    code = "".join(cells[cell_number]["source"])
    assert "to_csv" not in code and "savefig" not in code, "this cell writes a file"
    space = {"__name__": "notebook"}
    with redirect_stdout(io.StringIO()):
        exec(compile(code, f"{notebook} cell {cell_number}", "exec"), space)
    return space


def resample_in_blocks(values, rng):
    # A new path as long as the old one: copy runs of consecutive days, starting at random places.
    n = len(values)
    index = np.empty(n, dtype=int)
    index[0] = rng.integers(0, n)
    for t in range(1, n):
        index[t] = rng.integers(0, n) if rng.random() < 1.0 / WORLD_BLOCK else (index[t - 1] + 1) % n
    return values[index]


def make_world(real_baseline, extra_per_day, seed):
    rng = np.random.default_rng(seed)
    baseline = resample_in_blocks(real_baseline, rng)
    centre, size = real_baseline.mean(), real_baseline.std()        # the true average and size of swings
    noise = rng.normal(0.0, 1.0, (len(baseline), N_CANDIDATES))
    candidates = centre + CORRELATION * (baseline[:, None] - centre) + np.sqrt(1 - CORRELATION ** 2) * size * noise
    candidates[:, 0] += extra_per_day
    days = pd.RangeIndex(len(baseline))
    return (pd.DataFrame(candidates, index=days, columns=[f"candidate {j + 1}" for j in range(N_CANDIDATES)]),
            pd.Series(baseline, index=days))


def main():
    nb = notebook_functions("notebooks/step8b_round2_temperature_on_trend.ipynb", 2)
    luck_check, luck_check_sharpe = nb["luck_check"], nb["luck_check_sharpe"]
    saved = pd.read_csv("results/step9_events_and_ai/daily_returns_bitcoin.csv", index_col=0, parse_dates=True)
    real = saved["B1 Trend-50"].values
    yearly_swing = real.std() * np.sqrt(365)

    lines = []

    def say(text=""):
        print(text, flush=True)
        lines.append(text)

    say("The luck check, tested on made-up worlds" + (" (DRY RUN: 3 worlds, other seeds)" if DRY_RUN else ""))
    say(f"Baseline: the 50-day trend rule's saved daily returns, {len(real)} days "
        f"({saved.index[0].date()} to {saved.index[-1].date()}); its swings: {100 * yearly_swing:.1f}% a year")
    say(f"Each scenario: {N_WORLDS} worlds, {N_CANDIDATES} candidates, correlation with the baseline {CORRELATION}; "
        f"luck check as in the notebook ({nb['N_BOOT']} resamples, blocks of {nb['MEAN_BLOCK']} days); alarm when p < {ALARM_BELOW}")
    say()

    rows, started = [], time.time()
    for extra in EXTRA_PER_YEAR:
        for w in range(N_WORLDS):
            candidates, baseline = make_world(real, extra / 365, FIRST_SEED + w)
            p_money, _ = luck_check(candidates, baseline)
            p_sharpe, sharpe_leads = luck_check_sharpe(candidates, baseline)
            best_money = candidates.columns[np.argmax(np.log1p(candidates.clip(lower=-0.99)).mean().values)]
            rows.append({"candidate 1's true extra return per year": extra, "world": w, "seed": FIRST_SEED + w,
                         "p (money)": p_money, "p (Sharpe ratio)": p_sharpe,
                         "best candidate by money": best_money, "best candidate by Sharpe ratio": sharpe_leads.idxmax(),
                         "correlation of candidate 2 with the baseline": float(np.corrcoef(candidates.iloc[:, 1], baseline)[0, 1])})
        print(f"   ... extra {extra:.2f} a year done after {(time.time() - started) / 60:.1f} minutes", flush=True)
    worlds = pd.DataFrame(rows)

    say("Result (an alarm = the luck check says 'probably not luck'):")
    say()
    table = []
    for extra, block in worlds.groupby("candidate 1's true extra return per year"):
        truly_better = extra > 0
        table.append({
            "candidate 1's true extra return": "none" if not truly_better else f"+{100 * extra:.0f} points a year",
            "the same as a Sharpe-ratio lead of": f"{extra / yearly_swing:.2f}",
            "worlds": len(block),
            "alarms, money check": int((block["p (money)"] < ALARM_BELOW).sum()),
            "alarms, Sharpe check": int((block["p (Sharpe ratio)"] < ALARM_BELOW).sum()),
            "alarms, money check, % of worlds": round(100 * (block["p (money)"] < ALARM_BELOW).mean(), 1),
            "alarms, Sharpe check, % of worlds": round(100 * (block["p (Sharpe ratio)"] < ALARM_BELOW).mean(), 1),
            "median p, money check": round(block["p (money)"].median(), 3),
            "median p, Sharpe check": round(block["p (Sharpe ratio)"].median(), 3),
            "worlds where candidate 1 made the most money": int((block["best candidate by money"] == "candidate 1").sum()),
        })
    table = pd.DataFrame(table).set_index("candidate 1's true extra return")
    say(table.T.to_string())
    say()
    say("How to read it: in the 'none' column every alarm is a FALSE alarm. A good check gives few (about 5% or fewer).")
    say("In the other columns an alarm is a correct catch. Few catches means the check cannot see an edge of that size.")
    say(f"Check on the worlds themselves: average correlation of a candidate with the baseline = "
        f"{worlds['correlation of candidate 2 with the baseline'].mean():.3f} (meant to be {CORRELATION})")

    os.makedirs(OUT, exist_ok=True)
    worlds.to_csv(f"{OUT}/luck_check_simulation_worlds.csv", index=False)
    table.to_csv(f"{OUT}/luck_check_simulation.csv")
    with open(f"{OUT}/luck_check_simulation.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
