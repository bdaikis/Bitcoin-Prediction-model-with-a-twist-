# Audit, part 2: the evidence behind every correction made to the docs on 17 Dec 2026.
#
# Eleven independent readers went through the docs and flagged numbers that looked wrong, were
# attached to the wrong thing, or had no code output behind them. This script re-checks each flag
# from the saved files, so that no correction rests on anybody's arithmetic.
#
# Run from the repo's top folder:   python scripts/audit_recheck.py
# It prints its findings and saves the same text in results/doc_number_audit/recheck.txt.
# It needs pandas, numpy and pandas_ta (the same libraries as the notebooks). Nothing is trained.

import io
import json
import os
import sys

os.environ.setdefault("MPLBACKEND", "Agg")     # the notebooks draw charts; here nothing is shown
from contextlib import redirect_stdout

import numpy as np
import pandas as pd

R = "results"
pd.set_option("display.width", 250)


def title(text):
    print("\n" + "=" * 100 + "\n" + text + "\n" + "=" * 100)


def school_round(value, decimals=0):
    # Rounding the way it is taught at school: a 5 always rounds away from zero. Python's own
    # round() and its print formats send some exact halves to the even neighbour (88.5 -> "88"),
    # which surprises a reader with a calculator.
    scale = 10 ** decimals
    return float(np.sign(value) * np.floor(abs(value) * scale + 0.5) / scale)


def main():
    # -----------------------------------------------------------------------------------------
    title("1. Numbers rounded twice (the doc rounded a number the notebook had already rounded)")
    together = pd.read_csv(f"{R}/step10_other_coins/sixteen_coins_together.csv", index_col=[0, 1])
    print("Step 10, 16 coins together, buy-and-hold worst fall %:",
          together.loc[("whole", "B0 Buy-and-hold"), "worst fall %"], "(whole),",
          together.loc[("design years", "B0 Buy-and-hold"), "worst fall %"], "(design years)  -> to a whole number:",
          school_round(together.loc[("whole", "B0 Buy-and-hold"), "worst fall %"]))
    r3 = pd.read_csv(f"{R}/step9_events_and_ai/round3_panel.csv", index_col=0)
    r4 = pd.read_csv(f"{R}/step9b_checks_and_round4/round4_panel.csv", index_col=[0, 1])
    print("Step 9 Round 3 panel, B0 worst fall %:", r3.loc["B0", "worst fall %"],
          "| Step 9b Round 4, B0 worst fall %: whole window", r4.loc[("whole window", "B0"), "worst fall %"],
          ", already seen", r4.loc[("already seen", "B0"), "worst fall %"])
    props = pd.read_csv(f"{R}/step10_other_coins/coin_properties.csv", index_col=0)
    others = props.drop("BTC")
    print("Step 10, lowest 'big rise %' among the 16 other coins:", others["big rise %"].idxmin(),
          others["big rise %"].min(), "-> to 1 decimal:", school_round(others["big rise %"].min(), 1))
    luck3 = pd.read_csv(f"{R}/step9_events_and_ai/round3_panel_luck_check.csv", index_col=0)
    print("Step 9, panel luck check against the trend rule, money p:", luck3.loc["Panel vs B1 Trend-50", "money: Reality Check p"])
    seeds9 = pd.read_csv(f"{R}/step9_events_and_ai/models_per_seed.csv")
    a2 = seeds9[(seeds9.model == "A2") & (seeds9.stretch == "whole walk-forward")]["random traders beaten %"]
    print("Step 9, Model A2 random traders beaten %, per seed:", a2.tolist(), "| median", a2.median(), "| highest", a2.max())
    summary3 = pd.read_csv(f"{R}/step3_label/summary.csv", index_col=0)
    print("Step 3, test 2 % (median):", summary3["test 2 % (median)"].to_dict())
    year1 = pd.read_csv(f"{R}/step1_walk_forward/by_year.csv")
    print("Step 1, test 2 by year, hold 1 day:",
          year1[year1["hold days"] == 1].set_index("year")["test 2: beat % (median)"].to_dict())
    pred_a = pd.read_csv(f"{R}/predictions_A.csv")
    said = pred_a["predicted"] == -1
    print("Model A sell signals:", int(said.sum()), "| right:", int((said & (pred_a["actual"] == -1)).sum()),
          "| precision %:", 100 * (said & (pred_a["actual"] == -1)).sum() / said.sum())
    drift = pd.read_csv(f"{R}/step2_dimensionless/input_checks_and_drift.csv", index_col=0)
    print("Step 2, % of test days outside the training range, worst quarter:", drift["% (worst quarter)"].to_dict())

    # -----------------------------------------------------------------------------------------
    title("2. Day counts and the dates they belong to (a label needs 5 later days, so scored days end 5 days early)")
    prices = pd.read_csv("data/btc_daily_2014_to_dec2026.csv", index_col=0, parse_dates=True)
    for first, last in [("2024-07-30", "2026-12-12"), ("2024-07-30", "2026-12-07"), ("2020-10-19", "2026-12-12"),
                        ("2020-10-19", "2026-12-07"), ("2024-07-30", "2026-11-30"), ("2024-07-30", "2026-11-25"),
                        ("2019-10-20", "2019-12-31"), ("2019-09-01", "2019-10-19")]:
        print(f"days from {first} to {last}: {len(prices.loc[first:last])}")
    for day in ("2026-08-31", "2026-12-12"):
        close = float(prices.loc[day, "Close"])
        print(f"Bitcoin's close on {day}: {close:.2f} -> to the nearest $100: {school_round(close, -2):,.0f}")
    s1 = pd.read_csv(f"{R}/step13_new_information/model_predictions.csv", index_col=0, parse_dates=True)
    print("Step 13 saved predictions from 30 Jul 2024: rows", len(s1.loc["2024-07-30":]), "| last day", s1.index[-1].date())
    notes = open(f"{R}/run_notes.txt", encoding="utf-8").read()
    print("results/run_notes.txt, three kinds of line:")
    for line in notes.splitlines():
        if line.startswith(("Rows after", "Hold (0)", "Run on")):
            print("   ", line.strip())
    print("Hold share of training days, from the counts in results.md (1,200 of 1,752):", 100 * 1200 / 1752)

    # -----------------------------------------------------------------------------------------
    title("3. Step 8b: sentences about P5 (trend rule + temperature) against B1 (trend rule)")
    halves = pd.read_csv(f"{R}/step8b_round2/two_halves.csv", index_col=0)
    gap = halves["P5 Sharpe"] - halves["B1 Sharpe"]
    print(halves[["B1 Sharpe", "P5 Sharpe"]].assign(P5_minus_B1=gap.round(4)).to_string())
    print("P5's Sharpe ratio higher:", int((gap > 0).sum()), "| equal:", int((gap == 0).sum()), "| lower:", int((gap < 0).sum()),
          "| P5 worst fall smaller in", int((halves["P5 fall %"] > halves["B1 fall %"]).sum()), "of", len(halves))
    luck = pd.read_csv(f"{R}/step8b_round2/luck_check.csv", index_col=0)
    print(luck[["candidates counted", "Sharpe: Reality Check p", "best Sharpe lead"]].to_string())
    control = pd.read_csv(f"{R}/step8b_round2/control_and_sensitivity.csv", index_col=0)
    sharpe = control[[c for c in control.columns if c.endswith("Sharpe")]]
    lead = sharpe.sub(sharpe.loc["B1 Trend-50"], axis=1).round(4)
    print(lead.to_string())
    others3 = lead.loc[[i for i in lead.index if i.startswith("P5 with")]]
    all4 = lead.loc[[i for i in lead.index if i.startswith("P5")]]
    print(f"three other versions of P5: ahead in {int((others3 > 0).sum().sum())} of {others3.size} cases, leads {others3.min().min()} to {others3.max().max()}")
    print(f"all four versions (with the frozen one): ahead in {int((all4 > 0).sum().sum())} of {all4.size} cases, leads {all4.min().min()} to {all4.max().max()}")
    money = control[[c for c in control.columns if c.endswith("$1 became")]]
    print(money.loc[["P5 (as frozen: 14-day T, typical = all earlier days)", "Control: B1 at a constant size (P5's average)"]].to_string())

    # -----------------------------------------------------------------------------------------
    title("4. Step 8 and the final check: sentences that are wider than the saved tables")
    by_year = pd.read_csv(f"{R}/step8_trend_family/by_year.csv", index_col=[0, 1]).loc["Bitcoin"]
    for short, long_only in [("P3", "P1"), ("P4", "P2"), ("F1", "B1")]:
        print(f"Bitcoin, years in which {short} (with shorts) ended above {long_only}:", by_year.index[by_year[short] > by_year[long_only]].tolist())
    summary8 = pd.read_csv(f"{R}/step8_trend_family/summary.csv", index_col=[0, 1])
    print("Step 8 summary, '$1 became' of P1 and P2 in each dataset:")
    print(summary8.loc[(slice(None), ["P1", "P2"]), ["$1 became", "Sharpe", "worst fall %"]].to_string())
    money8 = summary8["$1 became"].unstack()
    print("datasets (of", len(money8), ") in which P2 (with temperature sizing) ended with less money than P1:", int((money8["P2"] < money8["P1"]).sum()),
          "| with more:", money8.index[money8["P2"] > money8["P1"]].tolist())
    for stretch in ("a", "b"):
        runs = pd.read_csv(f"{R}/final_check/stretch_{stretch}_runs.csv")
        fall = runs.groupby("strategy")["max drawdown %"].median()
        print(f"final check, stretch ({stretch}), worst fall %:", fall.round(2).to_dict())
        trend = [k for k in fall.index if "rend" in k][0]
        hold = [k for k in fall.index if "hold" in k.lower()][0]
        print(f"   trend rule's worst fall as a share of buy-and-hold's: {fall[trend] / fall[hold]:.2f}")
        if stretch == "b":
            a2b = runs[runs.strategy == "Model A2 (frozen)"]
            print("   Model A2, days in Bitcoin per seed:", a2b["days in BTC"].tolist(), "| median", a2b["days in BTC"].median(),
                  "| precision % per seed:", a2b["precision %"].tolist())

    # -----------------------------------------------------------------------------------------
    title("5. Steps 2 to 7: which change gained most, the fee table, and how a 'gain' is measured")

    def gain(folder, new, old):
        runs = pd.read_csv(f"{R}/{folder}/runs.csv").pivot_table(index="seed", columns="version", values="$1 became")
        return (round(runs[old].median(), 2), round(runs[new].median(), 2), round(runs[new].median() - runs[old].median(), 4),
                round((runs[new] - runs[old]).median(), 4), int((runs[new] > runs[old]).sum()))

    for folder in ("step2_dimensionless", "step3_label", "step5_forest_tuning", "step6_challengers", "step7_new_physics_inputs"):
        versions = pd.read_csv(f"{R}/{folder}/runs.csv")["version"].unique().tolist()
        print(f"{folder}: versions = {versions}")
    print("(old median, new median, difference of medians, median of per-seed gaps, seeds ahead)")
    print("step 3, first touch against the step 2 version:", gain("step3_label", "Step 2 version + first touch", "Step 2 version"))
    print("step 7, Temperature against Model A2 (step 6):", gain("step7_new_physics_inputs", "Model A2 (step 6) + Temperature", "Model A2 (step 6)"))
    for folder, model, control in [("step5_forest_tuning", "Model A2 (step 4) + 500 trees", "Control (no physics inputs)"),
                                   ("step6_challengers", "Random Forest (Model A2)", "Random Forest (Model A2): control"),
                                   ("step6_challengers", "XGBoost, held back", "XGBoost, held back: control"),
                                   ("step7_new_physics_inputs", "Model A2 (step 6) + Temperature", "Control (no physics inputs)")]:
        print(f"{folder}: {model} against its control:", gain(folder, model, control))
    print(pd.read_csv(f"{R}/step7_new_physics_inputs/fees.csv", index_col=0).to_string())
    for folder, model, base in [("step5_forest_tuning", None, None), ("step6_challengers", None, None), ("step7_new_physics_inputs", None, None)]:
        runs = pd.read_csv(f"{R}/{folder}/runs.csv").pivot_table(index="seed", columns="version", values="$1 became")
        controls = [c for c in runs.columns if "ontrol" in c]
        print(f"{folder}: control columns = {controls}")
    for name, numbers in [("step 3, first touch", gain("step3_label", "Step 2 version + first touch", "Step 2 version")),
                          ("step 7, Temperature", gain("step7_new_physics_inputs", "Model A2 (step 6) + Temperature", "Model A2 (step 6)"))]:
        print(f"{name}: difference of medians to 2 decimals: {school_round(float(numbers[2]), 2):.2f}")
    s3 = summary3
    print("Step 3, buy precision minus base rate, in points:",
          (s3["buy precision % (median)"] - s3["buy base rate %"]).round(2).to_dict())
    print("   to 1 decimal:", {k: school_round(v, 1) for k, v in (s3["buy precision % (median)"] - s3["buy base rate %"]).items()})
    count = {}
    for folder in ("step2_dimensionless", "step3_label", "step4_more_history", "step5_forest_tuning", "step6_challengers", "step7_new_physics_inputs"):
        count[folder] = pd.read_csv(f"{R}/{folder}/runs.csv")["version"].nunique()
    print("versions listed in each step's runs.csv (starting points and controls included):", count, "| total", sum(count.values()))
    # A "changed version" is one whose name adds something to a starting point ("... + first touch"),
    # plus step 6's two challenger models. Starting points, controls and reference rows are not counted.
    changed = {}
    for folder in count:
        names = pd.read_csv(f"{R}/{folder}/runs.csv")["version"].unique()
        changed[folder] = [n for n in names if (" + " in n and not n.startswith("Control"))
                           or n in ("XGBoost, held back", "Logistic regression")]
    print("changed versions per step:", {k: len(v) for k, v in changed.items()}, "| total", sum(len(v) for v in changed.values()))
    days = pd.read_csv("data/btc_daily_2014.csv", index_col=0, parse_dates=True)
    print("test days of step 2 (19 Oct 2020 to 31 Jul 2024):", len(days.loc["2020-10-19":"2024-07-31"]),
          "| of steps 3 to 7 (to 29 Jul 2024):", len(days.loc["2020-10-19":"2024-07-29"]))

    # -----------------------------------------------------------------------------------------
    title("6. Step 9, 9b and 10: statements that named the wrong thing")
    print("Round 4, coins (of 16) with more money than the coin's own 50-day rule:")
    print(pd.read_csv(f"{R}/step9b_checks_and_round4/round4_coin_wins.csv", index_col=[0, 1]).to_string())
    print(r4.loc[[("unseen block", "Z1"), ("unseen block", "Z2"), ("whole window", "Z1"), ("whole window", "Z2"),
                  ("unseen block", "B1"), ("whole window", "B1")], ["$1 became", "Sharpe"]].to_string())
    cands = pd.read_csv(f"{R}/step9_events_and_ai/all_candidates_bitcoin.csv", index_col=0)
    b1 = cands.loc["B1 Trend-50"]
    print("Step 9, Bitcoin candidates with more money than the trend rule:", cands.index[cands["$1 became"] > b1["$1 became"]].tolist(),
          "| with a higher Sharpe ratio:", cands.index[cands["Sharpe"] > b1["Sharpe"]].tolist())
    print(cands.loc[cands["$1 became"] > b1["$1 became"], ["$1 became", "Sharpe", "against both baselines"]].to_string())
    print("to 2 decimals:", {k: f"{school_round(v, 2):.2f}" for k, v in cands.loc[cands["$1 became"] >= b1["$1 became"], "$1 became"].items()})
    imp = pd.read_csv(f"{R}/step10_other_coins/model_A2_importance_by_coin.csv", index_col=0)
    eight = imp.drop(columns="physics inputs together")
    va = eight[["Velocity_log", "Acceleration_log"]]
    print("Step 10, importance of velocity and acceleration over 17 coins: lowest", va.min().min(), "highest", va.max().max())
    bottom_two = eight.apply(lambda row: set(row.nsmallest(2).index) == {"Velocity_log", "Acceleration_log"}, axis=1)
    print("coins where velocity and acceleration are the two least important inputs:", int(bottom_two.sum()), "of", len(eight),
          "| not on:", bottom_two.index[~bottom_two].tolist())
    top = eight.idxmax(axis=1)
    print("most important input, coin by coin:", top.value_counts().to_dict(), "| coins where it is Temperature, MACD or the MACD signal line:",
          int(top.isin(["Temperature", "MACD_12_26_9", "MACDs_12_26_9"]).sum()), "of", len(top))
    print("rounded to whole numbers: velocity/acceleration", school_round(va.min().min()), "to", school_round(va.max().max()))
    tmm = eight[["Temperature", "MACD_12_26_9", "MACDs_12_26_9"]]
    print("Temperature, MACD, MACD signal: lowest", tmm.min().min(), "highest", tmm.max().max(),
          "| physics inputs together: lowest", imp["physics inputs together"].min(), "highest", imp["physics inputs together"].max())
    links = pd.read_csv(f"{R}/step10_other_coins/property_links.csv", index_col=0)
    print("Step 10, links between coin properties and results (rank correlations):")
    print(links.round(3).to_string())

    # -----------------------------------------------------------------------------------------
    title("7. Steps 12 and 13")
    search = pd.read_csv(f"{R}/step13_new_information/search_on_development_days.csv")
    which = search[search.question == "which first"]
    for window, block in which.groupby("development days"):
        start = block[block.setup.str.startswith("start")]["median"].iloc[0]
        print(window, "| start", round(start, 2))
        for _, row in block.iterrows():
            if not row.setup.startswith("start"):
                print(f"     {row.setup:40s} median {row['median']:.2f}  against the start {row['median'] - start:+.2f}"
                      f"  (to 1 decimal: {school_round(row['median'] - start, 1):+.1f})")
    when = pd.read_csv(f"{R}/step12_better_model/when_it_worked.csv", index_col=[0, 1])
    print(when.to_string())
    follow = pd.read_csv(f"{R}/step13_new_information/model_S1_follow_up.csv")
    print(follow.to_string())
    hourly = pd.read_csv("data/btc_hourly_binance.csv.gz")
    stamp = pd.to_datetime(hourly.iloc[:, 0])
    close_col = [c for c in hourly.columns if c.lower() == "close"][0]
    day = stamp.dt.floor("D")
    bars = hourly.groupby(day.values)[close_col].count()
    moves = np.log(hourly[close_col]).diff().groupby(day.values).count()
    all_days = pd.date_range(day.min(), day.max(), freq="D")
    print("hourly file: days", len(all_days), "| days with fewer than 20 bars:", int((bars < 20).sum()),
          "| days with fewer than 20 hourly moves:", int((moves < 20).sum()),
          "| days with no bar at all:", len(all_days) - len(bars), "| first day", day.min().date(), "has", int(bars.iloc[0]), "bars")

    # -----------------------------------------------------------------------------------------
    title("8. docs/why_news_did_not_help.md")
    seeds = pd.read_csv(f"{R}/news_diagnosis/q1_per_seed.csv")
    ba = seeds.pivot_table(index=["block", "seed"], columns="model", values="balanced accuracy %")
    means = ba.groupby("block").mean()
    print("balanced accuracy %, mean of seeds:")
    print(means.round(3).to_string())
    print("each model minus A2 (mean of seeds):")
    print(means.sub(means["A2"], axis=0).round(4).to_string())
    print("medians of seeds:")
    print(ba.groupby("block").median().round(2).to_string())
    fair = ba.loc["fair days"] if "fair days" in ba.index.get_level_values(0) else None
    if fair is not None:
        print("fair days, A2 minus A3 per seed:", (fair["A2"] - fair["A3"]).round(3).to_dict())
    boot = pd.read_csv(f"{R}/news_diagnosis/q1_bootstrap.csv", header=0)
    print(boot[boot.iloc[:, 2].astype(str).str.contains("minus")].to_string())
    thirds = pd.read_csv(f"{R}/news_diagnosis/q2_thirds.csv", index_col=[0, 1, 2])
    print(thirds.loc["News_tone7", ["days", "big rise %", "big fall %"]].round(4).to_string())
    print("Event_tomorrow, days in the 'high' third per period:", thirds.loc["Event_tomorrow"].xs("high", level=1)["days"].tolist())
    print(pd.read_csv(f"{R}/news_diagnosis/q3_leadlag_published.csv").to_string())
    money5 = pd.read_csv(f"{R}/news_diagnosis/q5_runs_with_money.csv")
    whole_col = [c for c in money5.columns if c.startswith("whole") and "$1" in c][0]
    money5["family"] = money5["model"].str.replace(r" \(draw \d+\)$", "", regex=True).str.replace(r"slid by \d+ days", "slid in time", regex=True)
    print(f"'{whole_col}' by family of run (lowest, highest, runs):")
    print(money5.groupby("family")[whole_col].agg(["min", "max", "count"]).round(4).to_string())
    slow = money5[money5["model"].str.contains("slow-noise")][whole_col]
    a3 = money5[money5["model"] == "A3"][whole_col]
    a2 = money5[money5["model"] == "A2"][whole_col]
    print(f"A2 runs: {a2.round(2).tolist()} | A3 runs: {a3.round(2).tolist()} | slow-noise runs: {sorted(slow.round(2).tolist())}")
    print(f"slow-noise runs below A3's lower run: {int((slow < a3.min()).sum())} of {len(slow)} | below A3's higher run: {int((slow < a3.max()).sum())} of {len(slow)}"
          f" | below A2's lower run: {int((slow < a2.min()).sum())} of {len(slow)}")
    print("fair days, mean of seeds to 1 decimal: A2", school_round(means.loc["fair days", "A2"], 1), "| A3", school_round(means.loc["fair days", "A3"], 1))

    # -----------------------------------------------------------------------------------------
    title("9. Small counts")
    notes_text = open("data/market_and_event_data_notes.txt", encoding="utf-8").read()
    for item in ["panel", "btc_cme_futures.csv", "macro_daily.csv", "fear_greed.csv", "funding_daily.csv", "event_calendar.csv", "btc_hourly_binance"]:
        print(f"data/market_and_event_data_notes.txt mentions {item}: {item in notes_text}")
    log = pd.read_csv("paper_trading/positions_log.csv")
    print("paper_trading/positions_log.csv: rows", len(log), "| rows for coins other than Bitcoin:", int((log["coin"] != "BTC").sum()),
          "| rows written at 2026-12-14 07:38:", int((log["logged_utc"] == "2026-12-14 07:38").sum()))
    old = pd.read_csv("data/btc_daily.csv", index_col=0, parse_dates=True)
    print("data/btc_daily.csv: rows", len(old), "| first day", old.index[0].date(), "| rows before 20 Oct 2019:", len(old.loc[:"2019-10-19"]))

    part_b()


def run_cells(notebook, cell_numbers):
    # Runs some code cells of a notebook, in order, and hands back everything they defined.
    # Only cells that load data and define functions are chosen below: none of them saves a file.
    cells = json.load(open(notebook, encoding="utf-8"))["cells"]
    space = {"__name__": "notebook"}
    quiet = io.StringIO()
    with redirect_stdout(quiet):
        for n in cell_numbers:
            code = "".join(cells[n]["source"])
            assert "to_csv" not in code and "savefig" not in code, f"cell {n} of {notebook} writes a file"
            exec(compile(code, f"{notebook} cell {n}", "exec"), space)
    return space


def part_b():
    # -----------------------------------------------------------------------------------------
    title("10. Step 4: how far off were the inputs in Oct-Dec 2019, when calculated from the short file?")
    print("(Re-running the step 4 notebook's own cells 4, 6 and 8, which build the inputs from both data files.)")
    nb4 = run_cells("notebooks/step4_more_history.ipynb", [4, 6, 8])
    short_all, long_all = nb4["short_all"], nb4["long_all"]
    rows = {}
    days = short_all.loc["2019-10-20":"2019-12-31"].index
    for column in ["RSI_14", "MACD_12_26_9", "MACDs_12_26_9", "MACDh_12_26_9", "ATRr_14"]:
        a, b = short_all.loc[days, column], long_all.loc[days, column]
        typical = (short_all[column] - long_all[column].reindex(short_all.index)).abs() / long_all[column].reindex(short_all.index).abs().median()
        rows[column] = {"largest difference, % of typical size": 100 * (a - b).abs().max() / b.abs().median(),
                        "median difference, % of typical size": 100 * (a - b).abs().median() / b.abs().median(),
                        "last day the difference is 1 part in a billion or more": typical[typical >= 1e-9].index[-1].date()}
    print(f"days from 20 Oct to 31 Dec 2019: {len(days)}")
    table = pd.DataFrame(rows).T
    print(table.to_string())
    print("largest differences to whole numbers:", {k: school_round(v) for k, v in table["largest difference, % of typical size"].items()},
          "| median differences to 1 decimal:", {k: school_round(v, 1) for k, v in table["median difference, % of typical size"].items()})
    check = short_all.loc["2020-10-19":nb4["LAST_DAY"]].index
    worst = max(float(100 * (short_all.loc[check, c] - long_all.loc[check, c]).abs().max() / long_all.loc[check, c].abs().median())
                for c in ["RSI_14", "MACD_12_26_9", "MACDs_12_26_9", "MACDh_12_26_9", "ATRr_14"])
    print(f"on the test days (from 19 Oct 2020): largest difference {worst:.2e} % of typical size = {worst / 100:.2e} as a fraction"
          f" = 1 part in {100 / worst:.1e}")

    # -----------------------------------------------------------------------------------------
    title("11. Step 7: the spring's half-life (the chart is capped at 60 days; these are the numbers behind it)")
    print("(Re-running the step 7 notebook's own cells 4, 6 and 8, which build the inputs.)")
    nb7 = run_cells("notebooks/step7_new_physics_inputs.ipynb", [4, 6, 8])
    period = nb7["period"]
    half_life = np.log(2) / period["Spring_Stiffness"]
    print(f"training days: {len(half_life)} ({half_life.index[0].date()} to {half_life.index[-1].date()})")
    print(f"median {half_life.median():.1f} days; middle half {half_life.quantile(0.25):.1f} to {half_life.quantile(0.75):.1f} days")
    for level in (40, 60):
        long_days = half_life[half_life >= level]
        print(f"days with a half-life of {level} days or more: {len(long_days)} ({100 * len(long_days) / len(half_life):.1f}% of days)")
    print(f"longest: {half_life.max():.0f} days (the fit is stopped at phi = 0.999, which is this value)")
    months = half_life[half_life >= 40].index.to_period("M").value_counts().sort_index()
    print("months holding the days of 40 or more:", {str(k): int(v) for k, v in months.items()})

    # -----------------------------------------------------------------------------------------
    title("12. Step 8b: how alike are P5 and B1 day by day, and how many years would settle a lead that small?")
    print("(Re-running the step 8b notebook's own cells 2, 3, 5, 7 and 9, which rebuild the daily returns.)")
    nb8 = run_cells("notebooks/step8b_round2_temperature_on_trend.ipynb", [2, 3, 5, 7, 9])
    saved = pd.read_csv(f"{R}/step8b_round2/summary.csv", index_col=[0, 1])
    for label, daily, saved_name in [("Bitcoin, full history", nb8["btc_full_daily"], "Bitcoin full history"), ("Panel A", nb8["panelA"], "Panel A")]:
        b1, p5 = daily["B1"], daily["P5"]
        growth = {k: float((1 + daily[k]).prod()) for k in ("B1", "P5")}
        sharpe = {k: float(daily[k].mean() / daily[k].std() * np.sqrt(365)) for k in ("B1", "P5")}
        same = all(abs(growth[k] - saved.loc[(saved_name, k), "$1 became"]) < 1e-3 for k in ("B1", "P5"))
        corr = float(b1.corr(p5))
        lead = sharpe["P5"] - sharpe["B1"]
        # Two strategies with daily-return correlation rho: over T years the gap between their Sharpe
        # ratios has a standard error of about sqrt(2 (1 - rho) / T). "Settled" here means the lead is
        # twice that error: T = 8 (1 - rho) / lead^2. A rule of thumb, not an exact test.
        years = 8 * (1 - corr) / lead ** 2
        print(f"{label}: {len(daily)} days ({len(daily) / 365.25:.1f} years) | rebuilt $1 became B1 {growth['B1']:.4f}, P5 {growth['P5']:.4f}"
              f" ({'same as' if same else 'DIFFERENT FROM'} the saved summary) | correlation of daily returns {corr:.4f}"
              f" | Sharpe lead {lead:.4f} | years needed {years:.1f}")

    # -----------------------------------------------------------------------------------------
    title("13. Rule-of-thumb widths in docs/why_news_did_not_help.md")
    boot = pd.read_csv(f"{R}/news_diagnosis/q1_bootstrap.csv")
    diff = boot[boot.iloc[:, 2].astype(str).str.contains("minus")]
    half = (diff["95% high"] - diff["95% low"]) / 2
    out4 = pd.read_csv(f"{R}/news_diagnosis/q4_out_of_range.csv", index_col=0).iloc[:, 0]
    print("average % of test days outside the training minimum and maximum, MACD columns:",
          {k: round(v, 2) for k, v in out4.items() if k.startswith("MACD")})
    print("half-widths of the nine 95% ranges for 'model minus A2', in points: lowest", round(half.min(), 2), "highest", round(half.max(), 2))


if __name__ == "__main__":
    os.makedirs("results/doc_number_audit", exist_ok=True)
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        main()
    text = buffer.getvalue()
    sys.stdout.write(text)
    with open("results/doc_number_audit/recheck.txt", "w", encoding="utf-8") as f:
        f.write(text)
