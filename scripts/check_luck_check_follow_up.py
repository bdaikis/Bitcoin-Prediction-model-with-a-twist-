# Follow-up to the luck-check simulation. ADDED AFTER SEEING ITS RESULT (18 Dec 2026).
#
# The simulation found a few more false alarms than the 5% a sound check should give. Two questions
# need arithmetic, so they are answered here in code, from the saved worlds (nothing is re-run):
#   1. Is that count compatible with a true false-alarm rate of 5%, given only 120 worlds?
#   2. How many of the worlds with a truly better candidate were missed?
#
# Run from the repo's top folder:   python scripts/check_luck_check_follow_up.py
# It writes results/method_checks/luck_check_simulation_follow_up.txt.

import pandas as pd
from scipy.stats import binom, binomtest

ALARM_BELOW = 0.05
worlds = pd.read_csv("results/method_checks/luck_check_simulation_worlds.csv")
lines = []


def say(text=""):
    print(text)
    lines.append(text)


say("Follow-up to the luck-check simulation (added after seeing its result)")
say()
none = worlds[worlds["candidate 1's true extra return per year"] == 0]
say("1. Worlds with NO truly better candidate: are the false alarms compatible with a true rate of 5%?")
for check in ("p (money)", "p (Sharpe ratio)"):
    alarms, n = int((none[check] < ALARM_BELOW).sum()), len(none)
    low, high = binomtest(alarms, n).proportion_ci(confidence_level=0.95, method="exact")
    at_least = binom.sf(alarms - 1, n, 0.05)          # chance of this many alarms or more, if the true rate is 5%
    say(f"   {check:17s}: {alarms} false alarms in {n} worlds = {100 * alarms / n:.1f}%. "
        f"95% range for the true rate: {100 * low:.1f}% to {100 * high:.1f}%. "
        f"If the true rate were 5%, {alarms} or more alarms would turn up in {100 * at_least:.0f}% of such experiments "
        f"(expected count: {0.05 * n:.0f}).")
both = int(((none["p (money)"] < ALARM_BELOW) & (none["p (Sharpe ratio)"] < ALARM_BELOW)).sum())
say(f"   worlds where both checks raised a false alarm: {both}")
say()
say("2. Worlds WITH a truly better candidate: how many were caught, and how many missed?")
for extra, block in worlds[worlds["candidate 1's true extra return per year"] > 0].groupby("candidate 1's true extra return per year"):
    for check in ("p (money)", "p (Sharpe ratio)"):
        caught = int((block[check] < ALARM_BELOW).sum())
        say(f"   extra return +{100 * extra:.0f} points a year, {check:17s}: caught {caught} of {len(block)}, missed {len(block) - caught} "
            f"({100 * (len(block) - caught) / len(block):.1f}% missed)")
with open("results/method_checks/luck_check_simulation_follow_up.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
