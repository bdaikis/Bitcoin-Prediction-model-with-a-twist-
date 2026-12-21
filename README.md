# SIX1022: Predicting Bitcoin swing points with physics-informed machine learning

A Universiti Malaya Year 1 Physics group project for SIX1022, advised by Dr. Raif Rafideen Norisam.

**Full title:** *Predicting Market Microstructure Reversals: A Physics-Informed Machine Learning Approach to Bitcoin Price Swing Points.*

**The question:** does a Bitcoin model that "sees" physics features predict big price moves better than the same model without them? The physics features are price velocity, acceleration and a Hooke's-law "spring stretch". We answer it by comparing two models:

- **Model A:** Dr. Raif's starter model, run on Bitcoin, with the physics features.
- **Model B:** the same model with the three physics features removed.

**Group presentation:** given on **8 Dec 2026**. Dr. Raif said it was good.

## Where things stand (18 Dec 2026)

- **Done:** the data file, Models A and B, and their prediction files (30 Nov to 1 Dec). The group presentation (8 Dec).
- **Explored:** Dr. Raif's three follow-up suggestions (3 Dec). The fair choice is still Model A unchanged.
- **The main goal from 16 Dec on:** build the most accurate and precise model that predicts Bitcoin's swing points. Bitcoin only. Paper trading is a demo of the model in real time, not a test.
  - **First attempt (step 12, Model A4):** a longer history and 14 intuitive new inputs did not give a better model. On the kept-back days it scores 33.9% balanced accuracy against Model A2's 33.7%; guessing gives 33.3%. The model family did beat guessing in 2016–2020.
  - **How far random numbers move the model (step 16):** adding the AI news tone to Model S1 did what adding random columns does; all nine news inputs together were at the low end of the random sets, not beyond them.
  - **Showing every tree every input (step 15):** it did not help. Model S1 did best with the standard setting, and the news copy stayed behind at every setting.
  - **News on the narrower question (step 14):** Model A3's news and event inputs were added to a copy of Model S1. None helped; random columns did as well or better. Model S1 is unchanged.
  - **Second attempt (step 13):** hourly prices, buying pressure and funding rates did not help predict *which way* a big move goes. For the narrower question "is a big move coming, either way?" a new model (S1) scored 54.2% against 50% for guessing on the kept-back days. That narrowly missed its target, and a one-line rule does almost as well.
- **The question from 14 Dec on:** how do physics features affect a model that predicts Bitcoin swing points? Prediction quality first, trading profit second.
  - **First answer (step 11):** the physics inputs change what the model says, and on the newest days it scored better with them than without (balanced accuracy 33.7% against 29.6%). But neither version can be told apart from guessing (33.3%).
- **Overnight search, 14 Dec** (every plan frozen before it ran):
  - **Trend strategies and futures:** none beat the 50-day trend rule on Bitcoin. Shorting lost. The trend rule with "temperature sizing" (P5) was slightly better risk-adjusted on paper.
  - **News and events, the abstract's novelty:** 44,769 headlines were scored by an AI language model (FinBERT) and added to Model A2 with market-mood and Fed-day inputs. They lowered its trading result, but a later check (16 Dec) showed its prediction quality did not measurably change, and that random noise columns did the same damage ([docs/why_news_did_not_help.md](docs/why_news_did_not_help.md)).
  - **The AI model as a filter:** it hurt on Bitcoin. It looked like a clear win on 16 other coins, but a check showed that was overfitting.
  - **The strongest lead:** for other coins, follow the 50-day rule only while Bitcoin itself is above its 50-day average. It passed a test on days nobody had looked at. Better on paper, not proven, and it says nothing new about trading Bitcoin itself.
  - **The model on 16 other coins (step 10):** no skill carried over, and the physics inputs helped on only 8 of 16 coins, which is what luck gives. Bitcoin is the calmest coin and the others follow it.
  - A paper-trading demo runs from 13 Dec 2026 (Bitcoin only). Since 16 Dec it logs Model A2's daily prediction before the outcome is known, and Model S1's "swing or not?" calls, which arrive about a month late. Since 17 Dec a one-line rule (R1) answers "swing or not?" every day.
- **After the pitch, Model A2 (12–13 Dec):** a seven-step plan to improve Model A, built on the 2020–2024 training years. It looked much better there. Then the frozen version was scored once on days it was never chosen on (the final check). **It did not beat buy-and-hold, its control or Model A on 2024–2026, so its gains were mostly overfitting.** The simple 50-day trend rule beat buy-and-hold in both final-check stretches.

Details are in [docs/progress.md](docs/progress.md).

## Start here

| If you want to... | Read |
| --- | --- |
| Understand the project in 5 minutes | This page, then [docs/method.md](docs/method.md) |
| Know who does what and how far each person has got | [docs/people.md](docs/people.md) |
| See what has happened so far and what's next | [docs/progress.md](docs/progress.md) |
| Find a number for the slides, and how much it can be trusted | [docs/results.md](docs/results.md) |
| Avoid repeating a mistake | [docs/failures.md](docs/failures.md) |
| Look up a word (ATR, precision, look-ahead...) | [docs/glossary.md](docs/glossary.md) |
| Know why something was decided, or suggest a change | [docs/decisions.md](docs/decisions.md) |
| Understand why the news and event inputs did not help | [docs/why_news_did_not_help.md](docs/why_news_did_not_help.md) |
| Explain how the model with news (Model A3) works, and answer questions about it | [docs/how_model_A3_works.md](docs/how_model_A3_works.md) |
| Explain what every model in the presentation graphs is | [docs/models_in_the_graphs.md](docs/models_in_the_graphs.md) |
| Check what the group promised in the abstract | [docs/abstract.md](docs/abstract.md) |
| Work on this repo as an AI agent | [CLAUDE.md](CLAUDE.md) first, then [docs/decisions.md](docs/decisions.md) |

Each team's step-by-step brief lives in the shared [SIX1022 Team Task Briefs](https://claude.ai/artifact/VXL6txFGEg1Ei3RhEc93SZ) doc, not in this repo.

## Documentation map

| File | What it holds | Updated by (suggested) |
| --- | --- | --- |
| [docs/abstract.md](docs/abstract.md) | The submitted abstract, full names, and the four commitments | Nobody: it's the submitted record |
| [docs/decisions.md](docs/decisions.md) | Decisions (most dated) and their reasons, plus open suggestions | Whoever makes or proposes a decision |
| [docs/people.md](docs/people.md) | Members, roles, and each person's contributions | Each member, for their own entry |
| [docs/progress.md](docs/progress.md) | Deliverable status and a dated log | Documentation team (Putri, Faris) |
| [docs/results.md](docs/results.md) | Every number, labelled by how much it can be trusted (official, fact, cross-check, exploratory, don't quote) | The team that produced the number |
| [docs/failures.md](docs/failures.md) | Bugs, traps and lessons | Whoever finds the problem |
| [docs/method.md](docs/method.md) | How the data, features, label, models and tests work | Model building team |
| [docs/glossary.md](docs/glossary.md) | Plain-language definitions | Anyone |
| [docs/research_who_profits.md](docs/research_who_profits.md) | Research review (13 Dec): do quants and big players consistently make money trading Bitcoin, and how? Built from search summaries, so check numbers against the sources | Model building |
| [docs/SIX1022_Slide_Facts.docx](docs/SIX1022_Slide_Facts.docx) | Bhanu's answers to the documentation team's slide questions (4 Dec) | Bhanu |

## What's in the repo

```text
data/
  btc_daily.csv              The one Bitcoin data file every model notebook loads (downloaded once, 30 Nov)
  btc_daily_notes.txt        Where and when it was downloaded, rows, date range
  btc_daily_2014.csv         Longer history for Model A2 (17 Sep 2014 to 31 Aug 2026); same values as btc_daily.csv from 2019
  btc_daily_2014_notes.txt   Where and when it was downloaded, and its checks
  btc_daily_2014_to_dec2026.csv
                             Up to 12 Dec 2026, for Model A2's final check; same values as btc_daily_2014.csv up to 31 Aug 2026
  btc_daily_2014_to_dec2026_notes.txt
                             Where and when it was downloaded, and its checks
  panel/                     Daily prices of 16 other coins, 9 Nov 2017 to 12 Dec 2026 (the confirmation panel)
  btc_cme_futures.csv        CME Bitcoin futures, daily (Yahoo BTC=F)
  funding_daily.csv          Perpetual-swap funding rates per day, Bitcoin and the 16 coins (Binance)
  macro_daily.csv            VIX, US dollar index, S&P 500, 10-year US yield
  fear_greed.csv             Crypto Fear & Greed Index, daily
  event_calendar.csv         Scheduled Fed decision days, 2019-2026
  btc_hourly_binance.csv.gz  Hourly Bitcoin bars with buy-side volume, Aug 2017 to Nov 2026 (Binance public files), with a notes file
  market_and_event_data_notes.txt
                             Sources, dates and fingerprints for the six items above the hourly file
  news_sentiment_daily.csv   News tone per day: number of Bitcoin headlines and the sum of their FinBERT scores
  news/                      The collected headlines (Google News, Jul 2019 to 12 Dec 2026), the scored headlines, and notes
notebooks/
  00_get_data.ipynb          Downloads the data and checks it (already run; don't re-run)
  00b_get_data_2014.ipynb    Downloads the longer history from 2014 and checks it (already run; don't re-run)
  00c_get_data_to_dec2026.ipynb
                             Downloads data up to 12 Dec 2026 for the final check (already run; don't re-run)
  model_A_vs_B.ipynb         Builds Model A (Part 1) and Model B (Part 2): the official models
  ml_testing.ipynb           Starter notebook for the ML testing team (saved without outputs)
  experiments_atr_xgboost_indicators.ipynb
                             Exploratory: Dr. Raif's ATR / XGBoost / all-indicators suggestions
  step1_walk_forward_model_A.ipynb
                             Exploratory: Model A measured with walk-forward tests (Model A2, step 1)
  step2_dimensionless_inputs.ipynb
                             Exploratory: dimensionless inputs for Model A2 (step 2)
  step3_label.ipynb          Exploratory: the label for Model A2 (step 3)
  step4_more_history.ipynb   Exploratory: more history from 2014, and settled inputs (step 4)
  step5_forest_tuning.ipynb  Exploratory: light Random Forest tuning, plus risk measures (step 5)
  step6_challengers.ipynb    Exploratory: XGBoost and logistic regression against the Random Forest (step 6)
  step7_new_physics_inputs.ipynb
                             Exploratory: new physics inputs, and the final Model A2 (step 7)
  final_check_model_A2.ipynb The frozen Model A2, scored once on 2024-2026 and on Sep-Dec 2026
  00d_get_market_and_event_data.ipynb
                             Downloads the 16 coins, futures, funding, mood and event data (already run; don't re-run)
  step8_trend_family_and_futures.ipynb
                             Exploratory: trend strategies, long and short, on Bitcoin and 16 coins (plan frozen first)
  step8b_round2_temperature_on_trend.ipynb
                             Exploratory: temperature sizing on the 50-day rule (added after seeing step 8)
  00e_get_news_sentiment.ipynb
                             Scores the collected headlines with FinBERT, an AI language model (already run; don't re-run)
  step9_events_and_ai.ipynb  Exploratory: news, events and the AI feature; AI filters on Bitcoin and 16 coins (plan frozen first)
  step9b_checks_and_bitcoin_trend_filter.ipynb
                             Exploratory: the AI filter checked, and Bitcoin's own trend as the filter (added after seeing step 9)
  step10_model_A2_on_other_coins.ipynb
                             Exploratory: Model A2 trained on 16 other coins, and how the coins differ (plan frozen first)
  step11_physics_and_prediction_quality.ipynb
                             Exploratory: Model A2 with and without physics, scored on prediction quality (plan frozen first)
  00f_get_hourly_data.ipynb  Downloads the hourly Bitcoin bars and checks them (already run; don't re-run)
  step12_better_model_A4.ipynb
                             Exploratory: a search for a better swing-point model, scored once on kept-back days (plan frozen first)
  step13_new_information_and_swing.ipynb
  step14_news_on_the_swing_question.ipynb
                             Step 14: the news and event inputs tried on Model S1's question (exploratory)
  step15_inputs_offered_per_question.ipynb
                             Step 15: offering each tree more inputs at every question (exploratory)
  step16_noise_range_for_model_S1.ipynb
                             Step 16: 30 sets of random columns added to Model S1, to judge the news inputs against (exploratory)
                             Exploratory: hourly, buying-pressure and funding inputs; the "swing or not?" question; a noise control (plan frozen first)
  paper_trading.ipynb        Live demo: logs Model A2's, Model S1's and the one-line rule's Bitcoin predictions and paper positions; re-run this one any day
  SIX-AI-PHYSICS-FINANCE-UM-Algo-Script.ipynb
                             Dr. Raif's starter notebook (comments fixed, code unchanged)
  probability_stat_data_plot_montecarlo.ipynb
                             Dr. Raif's course notebook on statistics and Monte Carlo (reading only)
results/
  predictions_A.csv          Model A's test-period predictions (hand-off to the testing teams)
  predictions_B.csv          Model B's test-period predictions
  feature_importance_A.png   Which inputs Model A relied on
  feature_importance_B.png   Which inputs Model B relied on
  run_notes.txt              Exact settings, dates, data fingerprint and library versions for A and B
  experiments/               Outputs of the exploratory notebook (not official results)
  step1_walk_forward/        Outputs of the step 1 notebook (not official results)
  step2_dimensionless/       Outputs of the step 2 notebook (not official results)
  step3_label/               Outputs of the step 3 notebook (not official results)
  step4_more_history/        Outputs of the step 4 notebook (not official results)
  step5_forest_tuning/       Outputs of the step 5 notebook (not official results)
  step6_challengers/         Outputs of the step 6 notebook (not official results)
  step7_new_physics_inputs/  Outputs of the step 7 notebook (not official results)
  final_check/               Outputs of the final check (not official results)
  step8_trend_family/        Outputs of step 8 (not official results)
  step8b_round2/             Outputs of step 8b (not official results)
  step9_events_and_ai/       Outputs of step 9 (not official results)
  step9b_checks_and_round4/  Outputs of step 9b (not official results)
  step10_other_coins/        Outputs of step 10, with the 170 models' saved daily signals (not official results)
  step11_prediction_quality/ Outputs of step 11 (not official results)
  step12_better_model/       Outputs of step 12, with Model A4's saved predictions (not official results)
  step13_new_information/    Outputs of step 13, with Model S1's saved predictions (not official results)
  step14_news_on_swing/      Outputs of step 14 (not official results)
  step15_inputs_offered/     Outputs of step 15 (not official results)
  step16_noise_range/        Outputs of step 16 (not official results)
  news_diagnosis/            Outputs of the news diagnosis scripts (not official results)
  doc_number_audit/          Outputs of the 17 Dec audit of the numbers in the docs (a check, not results)
  method_checks/             Outputs of two method checks re-run on 18 Dec: the luck check on made-up worlds, the scoring code on made-up predictions
  step17_same_setup_as_model_A/  Step 17: Models A2 and A4's inputs trained exactly like Model A (exploratory)
  presentation_graphs/       Two graphs for presenting: each model against its baseline, and whether its calls beat chance (18 Dec)
paper_trading/               The live demo's logs: daily predictions (Model A2, Model S1, the one-line rule), scorecards, and paper positions. No real money
scripts/                     collect_google_news.py: the slow headline collector behind the news sentiment (already run)
                             news_diagnosis/: the scripts behind docs/why_news_did_not_help.md
                             audit_doc_numbers.py, audit_recheck.py, plain_loop_check_round4.py: the 17 Dec audit of the numbers in the docs
                             check_luck_check_on_simulated_data.py, check_luck_check_follow_up.py, check_scoring_on_random_predictions.py: the 18 Dec method checks
                             make_presentation_graphs.py: draws the two graphs in results/presentation_graphs/
                             compare_with_model_A.py: scores Models A2 and A4 against Model A on the same days and question
                             step17_same_setup_as_model_A.py: step 17, Models A2 and A4's inputs trained exactly like Model A
docs/                        Project documentation (see the map above)
CLAUDE.md                    Instructions for AI agents working on this repo
.markdownlint.json           Settings for checking the markdown files (line length is not checked)
```

## How to run a notebook (Google Colab)

Open the notebook in Colab (`File → Upload notebook`, or open it from GitHub). Then:

**`model_A_vs_B.ipynb` and `experiments_atr_xgboost_indicators.ipynb`:**

1. `Runtime → Run all`. The **first time** in a session, the install cell installs the libraries and then **stops on purpose**.
2. `Runtime → Restart session`. This is needed because the install swaps the numpy version: `pandas-ta` needs numpy below 2.3.
3. `Runtime → Run all` again. When asked, upload `data/btc_daily.csv` from this repo.

**`step1_walk_forward_model_A.ipynb`, `step2_dimensionless_inputs.ipynb` and `step3_label.ipynb`:** the same three steps, but upload both `data/btc_daily.csv` and `results/predictions_A.csv` when asked. Each takes about 5–10 minutes.

**`step4_more_history.ipynb`:** the same, but also upload `data/btc_daily_2014.csv`. It takes about 10–15 minutes.

**`step5_forest_tuning.ipynb`, `step6_challengers.ipynb` and `step7_new_physics_inputs.ipynb`:** the same three steps; upload only `data/btc_daily_2014.csv`. Each takes about 15–40 minutes.

**`step8_trend_family_and_futures.ipynb` and `step8b_round2_temperature_on_trend.ipynb`:** no special libraries. `Runtime → Run all`, with the repo's `data` folder uploaded. About 3 minutes each.

**`paper_trading.ipynb`:** the one notebook meant to be re-run. It downloads the newest prices, logs Model A2's prediction for the day in `paper_trading/model_predictions_log.csv`, scores earlier predictions, and adds to `paper_trading/positions_log.csv`. The first time in a session it installs the libraries and stops; restart the session and run it again. Commit the `paper_trading/` folder after each run.

**`final_check_model_A2.ipynb`:** the same three steps; upload `data/btc_daily_2014_to_dec2026.csv` and `results/predictions_A.csv`. It takes about 15–30 minutes.

**`ml_testing.ipynb`:** nothing to install. `Runtime → Run all`, and upload `results/predictions_A.csv` and `results/predictions_B.csv` when asked.

**`00_get_data.ipynb`:** don't re-run it. It has already downloaded the data, and every run must use the same `data/btc_daily.csv` (see [docs/decisions.md](docs/decisions.md)).

## Ground rules (short version)

- **Before 8 Dec, Model A is Dr. Raif's model with only the ticker changed to BTC-USD.** No changes to its features, windows, label, settings or split.
- **No look-ahead.** The label may use future prices; the inputs never may. Split by date; never shuffle.
- **Same data for every run:** `data/btc_daily.csv`.
- **Event and news data come after the pitch**, even though they are the group's stated novelty.
- **New ideas are suggestions** until the group agrees: add them to "Open" in [docs/decisions.md](docs/decisions.md).

The full rules are in [CLAUDE.md](CLAUDE.md).
