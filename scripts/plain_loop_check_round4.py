# An independent re-check of step 9b's Round 4 (the 50-day trend rule, B1, and the same rule with
# Bitcoin's own trend as a filter, Z1) on the 16 other coins.
#
# Why this exists: the notebook uses pandas. This file uses plain Python loops and only the price
# files, written separately, so a mistake in one is unlikely to be repeated in the other.
# It also gives the two numbers the notebook did not save: Z1 before and after 29 Jul 2024.
#
# Run from the repo's top folder:   python scripts/plain_loop_check_round4.py
# It prints its findings and saves them in results/doc_number_audit/plain_loop_check_round4.txt.
import csv, math, os, sys
REPO = "."
FEE = 0.001
COINS = ["ETH", "BCH", "XRP", "DASH", "LTC", "XMR", "NEO", "XEM", "ETC", "QTUM", "ZEC", "OMG", "LSK", "ADA", "EOS", "XLM"]
LINES = []


def say(text):
    print(text)
    LINES.append(text)


def read_close(path):
    days, close = [], []
    for row in csv.DictReader(open(path)):
        days.append(row["Date"][:10]); close.append(float(row["Close"]))
    return days, close

def above(close, n):
    out = [False] * len(close)
    for i in range(n - 1, len(close)):
        out[i] = close[i] > sum(close[i - n + 1:i + 1]) / n
    return out

btc_days, btc_close = read_close(f"{REPO}/data/btc_daily_2014_to_dec2026.csv")
btc_up = dict(zip(btc_days, above(btc_close, 50)))

def panel(start, end, use_filter, fee=FEE):
    per_coin = []
    for coin in COINS:
        days, close = read_close(f"{REPO}/data/panel/{coin}.csv")
        own = above(close, 50)
        daily, previous, first = {}, 0.0, True
        for i, day in enumerate(days):
            if day < start or day > end: continue
            if first: position = 0.0; first = False
            else:
                yesterday = days[i - 1]
                position = 1.0 if own[i - 1] and (btc_up[yesterday] or not use_filter) else 0.0
            daily[day] = position * (close[i] / close[i - 1] - 1) - fee * abs(position - previous)
            previous = position
        per_coin.append(daily)
    return {d: sum(c[d] for c in per_coin) / len(per_coin) for d in per_coin[0]}

def summary(daily):
    v = list(daily.values()); money, peak, worst = 1.0, 1.0, 0.0
    for x in v:
        money *= 1 + x; peak = max(peak, money); worst = min(worst, money / peak - 1)
    mean = sum(v) / len(v); sd = math.sqrt(sum((x - mean) ** 2 for x in v) / (len(v) - 1))
    return round(money, 4), round(mean / sd * math.sqrt(365), 4), round(100 * worst, 2)

saved = {(r["block"], r["strategy"]): r for r in csv.DictReader(open(f"{REPO}/results/step9b_checks_and_round4/round4_panel.csv"))}
ok = True
for block, (a, b) in {"unseen block": ("2018-06-10", "2020-10-18"), "whole window": ("2018-06-10", "2026-12-12")}.items():
    for name, use in [("B1", False), ("Z1", True)]:
        mine = summary(panel(a, b, use))
        r = saved[(block, name)]
        theirs = (round(float(r["$1 became"]), 4), round(float(r["Sharpe"]), 4), round(float(r["worst fall %"]), 2))
        match = all(abs(x - y) < 2e-3 for x, y in zip(mine, theirs)); ok &= match
        say(f"{block}, {name}: plain loops {mine}  notebook {theirs}  {'MATCH' if match else 'DIFFERENT'}")
say("ALL MATCH" if ok else "SOMETHING DIFFERS")

# The same code on the two sides of 29 Jul 2024 (the last day used to design Model A2).
# The notebook saved the plain rule's values for these blocks (step 10), but not Z1's.
say("")
say("($1 became, Sharpe ratio, worst fall %)")
with open(f"{REPO}/results/step10_other_coins/sixteen_coins_together.csv") as f:
    saved10 = {(row[0], row[1]): row for row in list(csv.reader(f))[1:]}
for block, key, (a, b) in [("design years", "design years", ("2020-10-19", "2024-07-29")), ("after the design years", "after", ("2024-07-30", "2026-12-12"))]:
    plain, filtered = summary(panel(a, b, False)), summary(panel(a, b, True))
    say(f"{block} ({a} to {b}): B1 {plain}  Z1 {filtered}  | step 10 saved for B1: $1 became {saved10[(key, 'B1 Trend-50')][2]}")
os.makedirs(f"{REPO}/results/doc_number_audit", exist_ok=True)
with open(f"{REPO}/results/doc_number_audit/plain_loop_check_round4.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
