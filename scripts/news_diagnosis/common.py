# Shared setup for the "why did news not help" diagnosis (exploratory, Bitcoin only).
# Run every script with the repo as the working directory. Outputs go to results/news_diagnosis/.
import warnings
warnings.filterwarnings("ignore")
import matplotlib
matplotlib.use("Agg")

import numpy as np
import pandas as pd

HERE = "scripts/news_diagnosis"
OUT = "results/news_diagnosis"
exec(open(HERE + "/trading_tools.py").read())      # load_prices, bootstrap_indices, N_BOOT, MEAN_BLOCK, BOOT_SEED (as in steps 8 to 12)
exec(open(HERE + "/model_tools.py").read())        # the Model A2 recipe, build_features, first_touch_label, event_inputs (as in step 9)

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)

DESIGN_END = "2024-07-29"
BLOCKS = {"design years": (WF_START, DESIGN_END), "fair days": ("2024-07-30", LAST_DAY), "whole": (WF_START, LAST_DAY)}
CLASSES = {"big rise": 1, "neither": 0, "big fall": -1}

btc = load_prices("data/btc_daily_2014_to_dec2026.csv")
fng = pd.read_csv("data/fear_greed.csv", index_col="Date", parse_dates=True)
macro = pd.read_csv("data/macro_daily.csv", index_col="Date", parse_dates=True)
fed_days = pd.to_datetime(pd.read_csv("data/event_calendar.csv")["Date"])
news = pd.read_csv("data/news_sentiment_daily.csv", index_col="Date", parse_dates=True)

events = event_inputs(btc.index, fng, macro, fed_days, news).fillna(0.0)     # as in step 9
everything = build_features(btc).join(events)
LABEL = first_touch_label(everything)
period = everything.loc[TRAIN_START:LAST_DAY].dropna(subset=INPUTS_A2 + ["ATRr_14"])
quarter_starts = list(range(FIRST_TRAIN_DAYS, len(period), RETRAIN_EVERY))
test_days = period.index[FIRST_TRAIN_DAYS:]
truth = LABEL.loc[test_days].dropna()             # test days whose label is known (the last 5 days are not)


def scores(pred, true):
    # Same scoring as step 11: precision, recall, times said per class; balanced accuracy = mean of 3 recalls
    out = {}
    for name, value in CLASSES.items():
        said, was = pred == value, true == value
        out[f"{name}: times said"] = int(said.sum())
        out[f"{name}: precision %"] = 100 * (said & was).sum() / said.sum() if said.sum() else np.nan
        out[f"{name}: recall %"] = 100 * (said & was).sum() / was.sum()
    out["balanced accuracy %"] = np.mean([out[f"{name}: recall %"] for name in CLASSES])
    out["plain accuracy %"] = 100 * (pred == true).mean()
    return out


def balanced_accuracy(pred, true):
    pred, true = np.asarray(pred), np.asarray(true)
    return 100 * np.mean([((pred == v) & (true == v)).sum() / max((true == v).sum(), 1) for v in CLASSES.values()])
