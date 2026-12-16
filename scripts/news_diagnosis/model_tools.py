import pandas_ta as ta
from sklearn.ensemble import RandomForestClassifier
import sklearn

# ---- Model A2's recipe, exactly as frozen for the final check ------------------------------------
TRAIN_START = "2019-10-20"          # Model A2 learns from here
LAST_DAY = "2026-12-12"
WF_START = "2020-10-19"             # first day with a walk-forward prediction
FIRST_TRAIN_DAYS = 365
RETRAIN_EVERY = 91                  # retrain every quarter
GAP = 5                             # leave out the 5 training days whose labels peek into the test days
SEEDS = [42, 1, 2, 3, 4]
FOREST = dict(n_estimators=500, max_depth=5, min_samples_leaf=1, max_features="sqrt")
N_TRADERS, TRADER_SEED = 2000, 42

INPUTS_A2 = ["RSI_14", "MACD_12_26_9", "MACDh_12_26_9", "MACDs_12_26_9",
             "Velocity_log", "Acceleration_log", "Spring_Stretch", "Temperature"]
SENTIMENT_INPUTS = ["FNG", "FNG_chg7", "News_tone7", "News_tone_chg"]
MACRO_INPUTS = ["VIX_rel", "DXY_ret20", "SPX_ret20", "Rate_chg20", "Event_tomorrow"]
EVENT_INPUTS = SENTIMENT_INPUTS + MACRO_INPUTS            # the nine event inputs of the frozen plan


def build_features(prices):
    # Dr. Raif's indicators, plus Model A2's physics inputs (steps 2 and 7)
    out = prices.copy()
    out.ta.rsi(length=14, append=True)
    out.ta.macd(append=True)
    out.ta.sma(length=25, append=True)
    out.ta.atr(length=14, append=True)
    out["Spring_Stretch"] = (out["Close"] - out["SMA_25"]) / out["SMA_25"]
    out["Velocity_log"] = np.log(out["Close"]).diff(4) / 4
    out["Acceleration_log"] = out["Velocity_log"].diff(4)
    gk_variance = (0.5 * np.log(out["High"] / out["Low"]) ** 2
                   - (2 * np.log(2) - 1) * np.log(out["Close"] / out["Open"]) ** 2)
    out["Temperature"] = np.sqrt(gk_variance.rolling(14).mean())
    return out


def first_touch_label(data, horizon=5, k=1.5):
    # Step 3's label: walk forward day by day; the first close beyond close +/- k x ATR(14) decides
    close, atr = data["Close"], data["ATRr_14"]
    upper, lower = close + k * atr, close - k * atr
    went_up = pd.Series(False, index=data.index)
    went_down = pd.Series(False, index=data.index)
    decided = pd.Series(False, index=data.index)
    for day in range(1, horizon + 1):
        future = close.shift(-day)
        up_now = ~decided & (future > upper)
        down_now = ~decided & (future < lower)
        went_up |= up_now
        went_down |= down_now
        decided |= up_now | down_now
    label = pd.Series(np.select([went_up, went_down], [1, -1], default=0), index=data.index, dtype=float)
    label[close.shift(-horizon).isna()] = np.nan
    return label


# ---- the nine event inputs: each uses only what was known by the day's close ---------------------
def event_inputs(index, fng, macro, fed_days, news):
    out = pd.DataFrame(index=index)
    # Fear & Greed: published at the start of each day
    level = fng["FNG"].reindex(index).ffill() / 100
    out["FNG"] = level
    out["FNG_chg7"] = level - level.shift(7)
    # News tone: FinBERT scores, averaged over the headlines of the last days (each headline counts once)
    count = news["n"].reindex(index).fillna(0.0)
    total = news["score_sum"].reindex(index).fillna(0.0)

    def tone(days):
        headlines = count.rolling(days).sum()
        return total.rolling(days).sum() / headlines.where(headlines > 0)
    out["News_tone7"] = tone(7)
    out["News_tone_chg"] = tone(3) - tone(30)
    # Market mood: weekday series; each calendar day takes the latest close on or before it
    vix, dxy = macro["VIX"].dropna(), macro["DXY"].dropna()
    spx, rate = macro["SPX"].dropna(), macro["US10Y"].dropna()
    out["VIX_rel"] = (vix / vix.rolling(60).mean() - 1).reindex(index, method="ffill")
    out["DXY_ret20"] = np.log(dxy / dxy.shift(20)).reindex(index, method="ffill")
    out["SPX_ret20"] = np.log(spx / spx.shift(20)).reindex(index, method="ffill")
    out["Rate_chg20"] = (rate - rate.shift(20)).reindex(index, method="ffill")
    # Calendar: is a scheduled Fed decision tomorrow? (the schedule is public months ahead)
    out["Event_tomorrow"] = pd.Series(index + pd.Timedelta(days=1), index=index).isin(fed_days).astype(float)
    return out


# ---- walk-forward predictions -----------------------------------------------------------------------
def walk_forward(features, seed):
    # Returns the model's signal for every test day (+1 buy, 0 hold, -1 sell) and the inputs' average importance
    predictions = pd.Series(0, index=test_days)
    importances = []
    for start in quarter_starts:
        end = min(start + RETRAIN_EVERY, len(period))
        train = period.iloc[:start - GAP]
        test = period.iloc[start:end]
        forest = RandomForestClassifier(**FOREST, random_state=seed, class_weight="balanced", n_jobs=-1)
        forest.fit(train[features], LABEL.loc[train.index])
        predictions.loc[test.index] = forest.predict(test[features])
        importances.append(forest.feature_importances_)
    return predictions, pd.Series(np.mean(importances, axis=0), index=features)


def shuffle_trips(model_position, rng):
    # Step 1's fair random trader: the same trips into Bitcoin, at random times
    p = np.asarray(model_position).astype(int)
    stretches, start = [], 0
    for day in range(1, len(p) + 1):
        if day == len(p) or p[day] != p[start]:
            stretches.append((p[start], day - start))
            start = day
    trips = [length for kind, length in stretches if kind == 1]
    cash = [length for kind, length in stretches if kind == 0]
    rng.shuffle(trips)
    rng.shuffle(cash)
    rebuilt, kind = [], stretches[0][0]
    while trips or cash:
        if kind == 1 and trips:
            rebuilt += [1] * trips.pop()
        elif kind == 0 and cash:
            rebuilt += [0] * cash.pop()
        kind = 1 - kind
    return np.array(rebuilt, dtype=float)


def beat_random_traders(position, coin_return):
    # % of 2,000 random traders (same trips, random times, same 0.1% fee) that end with less money
    def money(p):
        return np.prod(1 + p * coin_return - FEE * np.abs(np.diff(np.r_[0.0, p])))
    if position.sum() == 0:
        return np.nan
    rng = np.random.default_rng(TRADER_SEED)
    model_money = money(position)
    return 100 * np.mean([money(shuffle_trips(position, rng)) < model_money for _ in range(N_TRADERS)])
