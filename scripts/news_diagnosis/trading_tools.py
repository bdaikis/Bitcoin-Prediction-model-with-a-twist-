import os
import hashlib

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

if not os.path.exists("data/btc_daily.csv") and os.path.exists("../data/btc_daily.csv"):
    os.chdir("..")

# ---- settings (all fixed in the frozen plan) -------------------------------------------------
FEE = 0.001                          # 0.1% of the money for each full buy or sell
TREND_LENGTHS = [20, 50, 100, 200]   # days in each moving average
TEMPERATURE_WINDOW = 14              # days averaged for the Temperature (as in Model A2)
MIN_HISTORY = 200                    # earlier days needed before the "typical" Temperature exists
LIQUIDATION_MOVE = 0.90              # a short loses its margin if the day's high is 90% above the last close
N_BOOT, MEAN_BLOCK, BOOT_SEED = 5000, 20, 42      # the luck check (White's Reality Check)
COINS = ["ETH", "BCH", "XRP", "DASH", "LTC", "XMR", "NEO", "XEM", "ETC", "QTUM", "ZEC", "OMG", "LSK", "ADA", "EOS", "XLM"]
BASELINES = ["B0", "B1"]
STAGE1 = ["P1", "P2", "P3", "P4", "F1"]            # the five frozen candidates of step 8
ROUND2 = ["P5", "P6"]                               # added after seeing step 8's results
CANDIDATES = STAGE1 + ROUND2
MAX_LEVERAGE = 2.0                                  # P6 may hold up to twice its money
NAMES = {"B0": "B0 Buy-and-hold", "B1": "B1 Trend-50", "P1": "P1 Blend", "P2": "P2 Blend + temperature",
         "P3": "P3 Blend long/short", "P4": "P4 Blend long/short + temperature", "F1": "F1 Trend-50 long/short",
         "P5": "P5 Trend-50 + temperature", "P6": "P6 Trend-50 + temperature, up to 2x",
         "T20": "Trend-20", "T100": "Trend-100", "T200": "Trend-200"}
BTC_FINGERPRINT = "77b7191d94896da29130acb365de5f9cb5ed90f2d5331394a99247b2dc2e17c6"


def report(ok, message):
    print(("OK       " if ok else "PROBLEM  ") + message)


def load_prices(path):
    return pd.read_csv(path, index_col="Date", parse_dates=True, float_precision="round_trip")


# ---- the rules: what each strategy wants to hold, decided at each day's close -----------------
def temperature(prices):
    # Garman-Klass volatility per day, averaged over 14 days (Model A2's Temperature)
    gk_variance = (0.5 * np.log(prices["High"] / prices["Low"]) ** 2
                   - (2 * np.log(2) - 1) * np.log(prices["Close"] / prices["Open"]) ** 2)
    return np.sqrt(gk_variance.rolling(TEMPERATURE_WINDOW).mean().clip(lower=0))


def targets(prices):
    # Returns one column per strategy: the position it wants for TOMORROW, using data up to today's close.
    close = prices["Close"]
    above = pd.DataFrame(index=prices.index)
    for n in TREND_LENGTHS:
        average = close.rolling(n).mean()
        above[n] = (close > average).astype(float).where(average.notna())
    blend = above.mean(axis=1, skipna=False)                      # 0, 0.25, 0.5, 0.75 or 1

    T = temperature(prices)
    T_typical = T.expanding(min_periods=MIN_HISTORY).median().shift(1)   # median over all EARLIER days
    size = (T_typical / T.where(T > 0)).clip(upper=1.0)                  # hold less when hotter than usual
    size = size.where(T > 0, 1.0).where(T_typical.notna())
    size_up_to_2 = (T_typical / T.where(T > 0)).clip(upper=MAX_LEVERAGE).where(T > 0, 1.0).where(T_typical.notna())

    out = pd.DataFrame({
        "B0": 1.0,
        "B1": above[50],
        "P1": blend,
        "P2": blend * size,
        "P3": 2 * blend - 1,
        "P4": (2 * blend - 1) * size,
        "F1": 2 * above[50] - 1,
        "P5": above[50] * size,                                   # Round 2: sizing on the 50-day rule
        "P6": above[50] * size_up_to_2,                           # Round 2: the same, but up to 2x in calm times
        "T20": above[20], "T100": above[100], "T200": above[200],  # single lengths, report only
    }, index=prices.index)
    ready = blend.notna() & size.notna()                          # every rule starts on the same day
    return out.where(ready), size.where(ready)


# ---- turning positions into daily returns -------------------------------------------------------
def strategy_returns(target, prices, start, end, short_income=None, long_cost=None, fee=FEE, leverage_cost=None):
    # target: position wanted for tomorrow (one column). Returns (daily returns, positions, days liquidated).
    # leverage_cost: daily cost of the part of a long position above 1 (it is held as a futures long).
    position = target.shift(1).loc[start:end].copy()               # today's position was decided yesterday
    position.iloc[0] = 0.0                                         # every test starts in cash on its first day
    window = prices.loc[position.index[0]:position.index[-1]]
    coin_return = (prices["Close"] / prices["Close"].shift(1) - 1).loc[window.index].fillna(0.0)
    high_move = (prices["High"] / prices["Close"].shift(1) - 1).loc[window.index].fillna(0.0)

    long_part = position.clip(lower=0)
    short_part = (-position).clip(lower=0)
    income = 0.0 if short_income is None else short_income.reindex(position.index).fillna(0.0)
    short_leg = -short_part * coin_return + short_part * income     # a short gains when the coin falls
    liquidated = (short_part > 0) & (high_move >= LIQUIDATION_MOVE)
    short_leg = short_leg.where(~liquidated, -short_part)           # liquidation: the short's margin is lost
    daily = long_part * coin_return + short_leg
    if long_cost is not None:                                       # only for "everything on futures" rows
        daily = daily - long_part * long_cost.reindex(position.index).fillna(0.0)
    above_one = (long_part - 1).clip(lower=0)                       # the leveraged part of a long position
    if leverage_cost is not None:
        daily = daily - above_one * leverage_cost.reindex(position.index).fillna(0.0)
    low_move = (prices["Low"] / prices["Close"].shift(1) - 1).loc[window.index].fillna(0.0)
    wiped_out = (above_one > 0) & (long_part * low_move <= -LIQUIDATION_MOVE)
    daily = daily.where(~wiped_out, -1.0)                           # a leveraged long that loses 90% intraday loses everything
    daily = daily - fee * position.diff().abs().fillna(0.0)         # fee on every change of position
    return daily, position, int(liquidated.sum() + wiped_out.sum())


def measures(daily, position=None):
    growth = (1 + daily).cumprod()
    out = {"$1 became": growth.iloc[-1],
           "Sharpe": daily.mean() / daily.std() * np.sqrt(365) if daily.std() > 0 else np.nan,
           "worst fall %": 100 * (growth / growth.cummax() - 1).min()}
    if position is not None:
        out["avg position %"] = 100 * position.abs().mean()
    return out


# ---- the luck check ------------------------------------------------------------------------------
def bootstrap_indices(n_days, rng):
    # Stationary bootstrap: resample days in blocks of random length (average MEAN_BLOCK days)
    idx = np.empty((N_BOOT, n_days), dtype=np.int32)
    idx[:, 0] = rng.integers(0, n_days, N_BOOT)
    jump = rng.random((N_BOOT, n_days)) < 1.0 / MEAN_BLOCK
    fresh = rng.integers(0, n_days, (N_BOOT, n_days))
    for t in range(1, n_days):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % n_days)
    return idx


def luck_check(candidates, baseline):
    # candidates: DataFrame of daily returns (one column per candidate); baseline: Series, same days.
    # Returns the Reality Check p-value for "the best candidate grows money faster than the baseline",
    # and for each candidate alone: the share of resamples in which its Sharpe lead disappears.
    rng = np.random.default_rng(BOOT_SEED)
    log_c = np.log1p(candidates.clip(lower=-0.99).values)
    log_b = np.log1p(baseline.clip(lower=-0.99).values)
    diff = log_c - log_b[:, None]                                   # daily log-growth lead of each candidate
    n_days = len(diff)
    idx = bootstrap_indices(n_days, rng)
    observed = np.sqrt(n_days) * diff.mean(axis=0)
    best_resampled = np.empty(N_BOOT)
    sharpe_lead_gone = np.zeros(candidates.shape[1])
    c, b = candidates.values, baseline.values
    for start in range(0, N_BOOT, 250):                             # in chunks, to save memory
        rows = idx[start:start + 250]
        d = diff[rows]                                              # (chunk, days, candidates)
        best_resampled[start:start + 250] = (np.sqrt(n_days) * (d.mean(axis=1) - diff.mean(axis=0))).max(axis=1)
        cs, bs = c[rows], b[rows]
        sharpe_c = cs.mean(axis=1) / cs.std(axis=1)
        sharpe_b = bs.mean(axis=1) / bs.std(axis=1)
        sharpe_lead_gone += (sharpe_c <= sharpe_b[:, None]).sum(axis=0)
    p_best = float(np.mean(best_resampled >= observed.max()))
    return p_best, pd.Series(sharpe_lead_gone / N_BOOT, index=candidates.columns)


def verdict(candidate, table):
    # The frozen rule: against BOTH baselines.
    c = table.loc[candidate]
    more_money = all(c["$1 became"] > table.loc[b, "$1 became"] for b in BASELINES)
    higher_sharpe = all(c["Sharpe"] > table.loc[b, "Sharpe"] for b in BASELINES)
    smaller_fall = all(c["worst fall %"] > table.loc[b, "worst fall %"] for b in BASELINES)   # falls are negative
    if more_money and higher_sharpe:
        return "Tier 1: clear win"
    if higher_sharpe and smaller_fall:
        return "Tier 2: risk-adjusted win"
    return "no win"


def luck_check_sharpe(candidates, baseline):
    # Reality Check on the Sharpe ratio: could the best candidate's Sharpe lead over the baseline be luck?
    rng = np.random.default_rng(BOOT_SEED)
    c, b = candidates.values, baseline.values
    observed = c.mean(axis=0) / c.std(axis=0) - b.mean() / b.std()
    idx = bootstrap_indices(len(c), rng)
    best_resampled = np.empty(N_BOOT)
    for start in range(0, N_BOOT, 250):
        rows = idx[start:start + 250]
        cs, bs = c[rows], b[rows]
        lead = cs.mean(axis=1) / cs.std(axis=1) - (bs.mean(axis=1) / bs.std(axis=1))[:, None]
        best_resampled[start:start + 250] = (lead - observed).max(axis=1)
    return float(np.mean(best_resampled >= observed.max())), pd.Series(observed * np.sqrt(365), index=candidates.columns)
