# Progress

The group presentation was given on 8 Dec 2026, and Dr. Raif said it was good. The models are done. *Last updated: 18 Dec 2026.*

This page has three parts: what's due and its status, what's coming up, and a dated log of what has happened (newest first). Who did what is in [people.md](people.md). Why things were decided is in [decisions.md](decisions.md).

## Deliverables

**Status words:** *Done* (in the repo, or recorded with a date) · *Ongoing*.

| Deliverable | Owner | Due | Status | Where |
| --- | --- | --- | --- | --- |
| Shared data file | Model building | 1 Dec | Done 30 Nov | `data/btc_daily.csv`, `data/btc_daily_notes.txt` |
| Model A predictions | Haqim, Bhanu | 3 Dec | Done 30 Nov | `results/predictions_A.csv` |
| Model B predictions | Haqim, Bhanu | 5 Dec | Done 1 Dec | `results/predictions_B.csv` |
| Run notes, feature-importance charts | Haqim, Bhanu | 5 Dec | Done 1 Dec | `results/run_notes.txt`, `results/feature_importance_*.png` |
| Answers to the slide questions | Bhanu, for Documentation | n/a | Done 4 Dec | `docs/SIX1022_Slide_Facts.docx` |
| Decision log | Putri, Faris | Ongoing | Ongoing | `docs/decisions.md` |
| Limitations list | Putri, Faris | 6 Dec | Draft points in [results.md](results.md#limitations-to-state) | |
| Reply to Dr. Raif on his three suggestions | Bhanu | n/a | Draft ready | Step 21 of `notebooks/experiments_atr_xgboost_indicators.ipynb` |
| Group presentation | Everyone | 8 Dec | Done 8 Dec. Dr. Raif said it was good | |
| Model A2, step 1: measure Model A with walk-forward tests | Model building | n/a | Done 12 Dec (exploratory) | `notebooks/step1_walk_forward_model_A.ipynb`, `results/step1_walk_forward/` |
| Model A2, step 2: dimensionless inputs | Model building | n/a | Done 12 Dec (exploratory) | `notebooks/step2_dimensionless_inputs.ipynb`, `results/step2_dimensionless/` |
| Model A2, step 3: the label | Model building | n/a | Done 13 Dec (exploratory) | `notebooks/step3_label.ipynb`, `results/step3_label/` |
| Model A2, step 4: more history | Model building | n/a | Done 13 Dec (exploratory) | `notebooks/step4_more_history.ipynb`, `results/step4_more_history/` |
| Model A2, step 5: light forest tuning | Model building | n/a | Done 13 Dec (exploratory) | `notebooks/step5_forest_tuning.ipynb`, `results/step5_forest_tuning/` |
| Model A2, step 6: challengers | Model building | n/a | Done 13 Dec (exploratory) | `notebooks/step6_challengers.ipynb`, `results/step6_challengers/` |
| Model A2, step 7: new physics inputs (final Model A2) | Model building | n/a | Done 13 Dec (exploratory) | `notebooks/step7_new_physics_inputs.ipynb`, `results/step7_new_physics_inputs/` |
| Final check of Model A2 (plan frozen first) | Model building | n/a | Done 13 Dec | `notebooks/final_check_model_A2.ipynb`, `results/final_check/` |
| Overnight plan, Stage 1: trend family and futures | Model building | n/a | Done 14 Dec (exploratory) | `notebooks/step8_trend_family_and_futures.ipynb`, `results/step8_trend_family/` |
| Overnight plan, Round 2: temperature sizing on the trend rule | Model building | n/a | Done 14 Dec (exploratory, added after seeing results) | `notebooks/step8b_round2_temperature_on_trend.ipynb`, `results/step8b_round2/` |
| Overnight plan, Stage 2: news, events and the AI feature | Model building | n/a | Done 14 Dec (exploratory). The event inputs lowered Model A2's trading result; prediction quality did not measurably change (diagnosis, 16 Dec) | `notebooks/00e_get_news_sentiment.ipynb`, `notebooks/step9_events_and_ai.ipynb`, `results/step9_events_and_ai/` |
| Overnight plan, Rounds 3 and 4: filters on the 16 coins | Model building | n/a | Done 14 Dec (exploratory). AI filter: overfitting. Bitcoin-trend filter: better on paper, not proven | `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb`, `results/step9b_checks_and_round4/` |
| Step 10: Model A2 on 16 other coins | Model building | n/a | Done 14 Dec (exploratory). No skill carried over; physics inputs not shown to help | `notebooks/step10_model_A2_on_other_coins.ipynb`, `results/step10_other_coins/` |
| Step 11: physics inputs and prediction quality (Bitcoin) | Model building | n/a | Done 14 Dec (exploratory). Narrow "improve" on the fair days; neither model beats guessing | `notebooks/step11_physics_and_prediction_quality.ipynb`, `results/step11_prediction_quality/` |
| Step 12: a better swing-point model (Model A4) | Model building | n/a | Done 16 Dec (exploratory). Not better: 0 of 3 target conditions met | `notebooks/step12_better_model_A4.ipynb`, `results/step12_better_model/` |
| Step 13: new information, and "swing or not?" (Model S1) | Model building | n/a | Done 16 Dec (exploratory). No new "which first?" model; Model S1 narrowly missed its target | `notebooks/step13_new_information_and_swing.ipynb`, `results/step13_new_information/` |
| Paper-trading demo | Model building | Ongoing | Started 13 Dec 2026; Bitcoin only since 16 Dec; logs Model A2's predictions daily and Model S1's calls about a month late | `notebooks/paper_trading.ipynb`, `paper_trading/` |

## Against the abstract's four commitments

| # | Commitment ([abstract.md](abstract.md)) | Where it stood at the 8 Dec presentation |
| --- | --- | --- |
| 1 | Technical-analysis features plus velocity, acceleration and spring stretch | Delivered: Model A |
| 2 | Real-world event data as inputs (the stated novelty) | Not yet. Moved to after the pitch (decided 30 Nov). **Tested 14 Dec (step 9, exploratory):** news tone, market mood and Fed days lowered Model A2's trading result without measurably changing its prediction quality, so they were dropped |
| 3 | Buy, sell and hold signals, judged on profit against buy-and-hold | Signals delivered. Backtest: cross-check numbers in [results.md](results.md) |
| 4 | Show the physics and event features improve on a baseline | Physics: Model A vs Model B, cross-check numbers in [results.md](results.md). Events: after the pitch. **14 Dec:** the event features did not improve on the baseline (step 9), and across 17 coins the physics inputs helped on about half (step 10). Scored on prediction, Bitcoin only (step 11): a narrow pass on the fair days, with both versions at guessing level |

## Coming up

- **Now that the pitch is done:** the after-pitch items in [decisions.md](decisions.md) (under Open and Limitations). The main ones:
  - add the event and news data (the abstract's stated novelty): *tested 14 Dec, step 9; it lowered the trading result and did not measurably change prediction quality*;
  - make the dollar-based inputs dimensionless (velocity, acceleration, MACD);
  - test a label that looks 7 days ahead instead of 5;
  - walk-forward testing;
  - fees and shorting in the backtest;
  - a fresh test period (Sep to Nov 2026) to confirm the leads from the experiments.

## Log (newest first)

| Date | What happened | Where |
| --- | --- | --- |
| 18 Dec | Plan for step 15 frozen before running: offer each tree more inputs at every question (the standard few, half, or all), for Model S1, its news copy and random-column copies, on the development days only. The user's question. | [decisions.md](decisions.md) |
| 18 Dec | Two follow-up checks on step 14 logged as open suggestions, to do later: many more noise controls, and whether the news inputs' links to swings flip between periods. | [decisions.md](decisions.md) |
| 18 Dec | Step 14 run (plan frozen first): Model A3's news and event inputs, and three new ones, were added to a copy of Model S1. No family passed the keep rule; the full copy scored below Model S1 on all 5 seeds, and a set of random columns scored higher than everything. No new model. The kept-back days were not opened. | `notebooks/step14_news_on_the_swing_question.ipynb`, [results.md](results.md) |
| 18 Dec | Plan for step 14 frozen before running: Model A3's news and event inputs are tried on Model S1's question ("is a big move coming?"), on the development days only, with the step 13 keep rule and noise control. The user's idea. | [decisions.md](decisions.md) |
| 18 Dec | New explainer for presenting: how Model A3 works step by step (the forest, the FinBERT headline scores, the 17 inputs, the guards against look-ahead), what it found, and answers to likely questions. | [how_model_A3_works.md](how_model_A3_works.md) |
| 18 Dec | Slides updated to the project's goal: prediction quality and what the physics inputs add. 15 slides are shown: the first attempt and its overfitting, the new measures, the with/without-physics comparison, Model A4, the corrected news result, Model S1, the live demo, and how we checked ourselves. The 4 trading and other-coin slides are kept as skipped slides at the end. The models were left as they stand, at the user's request. | [Slides](https://claude.ai/artifact/C2hJbBP6rjCEyVUStXT7bN) (private until shared) |
| 18 Dec | The two checks marked *to confirm* by the audit were run again from saved code, with settings committed before the full runs. The scoring code gives made-up predictions 33.3%, as it should. The luck check always found a large made-up edge, mostly missed a small one, and raised false alarms about as often as a sound check should (not the "2%" written on 14 Dec, which could not be reproduced). | [results.md](results.md), `scripts/`, `results/method_checks/` |
| 17 Dec | Audit of every number in the docs, at the user's request. A matching script (with a made-up-number control) and eleven independent AI readers compared the docs with the saved outputs, and every flag was re-checked by code. Rounding slips, sentences wider than their tables and a few numbers with no code behind them were corrected, in the docs and in the notebooks' explanatory text. No code cell, saved output or result file changed. Two checks are now marked *to confirm*. | [results.md](results.md), [failures.md](failures.md), `scripts/`, `results/doc_number_audit/` |
| 17 Dec | New working rule: every number must come from code that was run or from a model's saved output; the AI assistant never works one out itself. | [decisions.md](decisions.md), `CLAUDE.md` |
| 17 Dec | The one-line rule (named R1: "swing" when this week was hotter than this fortnight) added to the paper-trading demo, so there is a "swing or not?" call every day while Model S1 runs a month late. First call logged, for the close of 15 Dec: "no swing" (ratio 0.47). It is a yardstick, not a model. | `notebooks/paper_trading.ipynb`, `paper_trading/`, [decisions.md](decisions.md) |
| 16 Dec | Model S1 added to the paper-trading demo. Its calls start with 1 Dec 2026 and arrive about a month late, because the funding rate it needs is published monthly; none could be logged yet. Model A2's prediction for the close of 15 Dec logged: "neither" (all 5 forests). | `notebooks/paper_trading.ipynb`, `paper_trading/` |
| 16 Dec | Step 13 (plan frozen first). "Which first?": hourly shape, buying pressure and funding were all stopped by the noise control, so no new model. "Swing or not?": Model S1 (20 inputs) scored 54.2% balanced accuracy on the kept-back days against 50% for guessing; its 95% range starts at 49.5%, so it narrowly missed its target. A one-line rule scored 53.3%. | `notebooks/step13_new_information_and_swing.ipynb`, [results.md](results.md) |
| 16 Dec | New data: 81,301 hourly Bitcoin bars with buy-side volume from Binance's public files (Aug 2017 – Nov 2026), saved as a new file. Plan for step 13 frozen: new-information inputs, a second question ("swing or not?"), and a noise control in the keep rule. | `notebooks/00f_get_hourly_data.ipynb`, [decisions.md](decisions.md) |
| 16 Dec | Diagnosis of why the news and event inputs did not help (by an AI sub-agent, main numbers checked twice): the prediction score did not change (33.1% against 33.7%); the money fell, and slow random noise columns did the same damage; the news tone follows the price. The earlier wording "made the model worse" is corrected. | [why_news_did_not_help.md](why_news_did_not_help.md), `scripts/news_diagnosis/` |
| 16 Dec | Step 12 (plan frozen first): seven intuitive ideas tried on 8 years of development days; only volume was kept. The result, Model A4, was scored once on the kept-back days: 33.9% balanced accuracy against Model A2's 33.7% and guessing's 33.3%. It met none of the 3 target conditions. The model family beat guessing in 2016–2020 but not clearly since. | `notebooks/step12_better_model_A4.ipynb`, [results.md](results.md) |
| 16 Dec | Decided what "accurate" and "precise" mean (balanced accuracy; precision against base rates), which days are kept back (30 Jul 2024 – 12 Dec 2026, scored once), and the target a new model must meet. Plan for step 12 (Model A4) frozen before running. | [decisions.md](decisions.md) |
| 16 Dec | Decided: the five trend rules stay in the paper-trading demo, next to the model, for comparison. | [decisions.md](decisions.md) |
| 16 Dec | The paper-trading demo now logs Model A2's daily prediction for Bitcoin, with a scorecard and a paper position for the model. First prediction, for the close of 14 Dec: "neither" (all 5 forests), written a day late. | `notebooks/paper_trading.ipynb`, `paper_trading/` |
| 16 Dec | Main goal set: build the most accurate and precise model that predicts Bitcoin's swing points. Paper trading becomes a demo only. Three suggestions logged as open (what "accurate" and "precise" mean, days kept back, making the demo show the model). Markdown files linted. | [decisions.md](decisions.md) |
| 16 Dec | Paper trading made Bitcoin-only. The 16 other coins and the rules Z1 and Z2 are retired; their 192 rows stay in the log. Five Bitcoin rows added for 15 Dec (written late, on 16 Dec). The slides are not updated yet. | `notebooks/paper_trading.ipynb`, `paper_trading/` |
| 14 Dec | Step 11 (plan frozen first): Model A2 with and without the physics inputs, scored on prediction. On the fair days the physics version passed the pre-set test narrowly (balanced accuracy 33.7% against 29.6%), but neither can be told apart from guessing (33.3%). The physics inputs mainly make the model call "big fall" more often. | `notebooks/step11_physics_and_prediction_quality.ipynb`, [results.md](results.md) |
| 14 Dec | The project's question reframed: how physics features affect a model that predicts Bitcoin swing points. Bitcoin only, prediction quality first, profit second. No more tests on other coins. | [decisions.md](decisions.md) |
| 14 Dec | Paper-trading log updated at 07:38 UTC, once Yahoo had the 13 Dec close: 117 new rows for the positions held on 14 Dec, including the first Z1 and Z2 rows (all 32 in cash, because Bitcoin is below its 50-day average). No earlier row changed. | `paper_trading/positions_log.csv` |
| 14 Dec | Slides updated to 15: five new slides on the overnight search (shorting, news, the rejected AI-filter win, the Bitcoin-trend lead, the model on other coins), with the impact, next-steps and credits slides revised (private until shared). | [SIX1022 Model A2 slides](https://claude.ai/artifact/C2hJbBP6rjCEyVUStXT7bN) |
| 14 Dec | Step 10 (decided 14 Dec, plan frozen first): Model A2 trained separately on 16 other coins. It beat buy-and-hold on 12 of 16 in the fair block, but passed the random-trader test on 1 and lost to the trend rule on 9. The physics inputs helped on 8 of 16. Also a table of how the coins differ. | `notebooks/step10_model_A2_on_other_coins.ipynb`, [results.md](results.md) |
| 14 Dec | Paper-trading notebook run at 00:20 UTC: Yahoo had not yet published the 13 Dec close, so no rows were added. A guard against missing days was added to the notebook. The 14 Dec positions still need a later run. | `notebooks/paper_trading.ipynb`, [failures.md](failures.md) |
| 14 Dec | Z1 and Z2 added to the paper-trading log, on the 16 coins, from 14 Dec 2026. No earlier row was changed. Bitcoin is below its 50-day average, so both start in cash. | `paper_trading/`, `notebooks/paper_trading.ipynb` |
| 14 Dec | Round 4 (frozen before it ran on unseen days): the coins' 50-day rule with **Bitcoin's own trend** as a filter (Z1) passed on the unseen 2018–2020 block ($2.54 against $1.87) and on the whole window ($13.73 against $6.08). Better on paper, not proven: the luck check gives p = 0.28 to 0.43, and it fails for 20- and 200-day filters. | `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb`, [results.md](results.md) |
| 14 Dec | Round 3's apparent win checked and rejected. The AI filter beat the 50-day rule on the 16 coins over the whole window, but only in the years Model A2 was designed on. After them it lost ($0.88 against $1.27). | `notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb`, [failures.md](failures.md) |
| 14 Dec | Stage 2 (frozen first): the abstract's novelty tested. Nine news, mood and calendar inputs made Model A2 worse on 5 of 5 seeds ($2.63 against $6.96). The AI model as a filter hurt on Bitcoin, and its sell signal was no better than a guess. | `notebooks/step9_events_and_ai.ipynb`, [results.md](results.md) |
| 14 Dec | The AI feature built: 44,769 Bitcoin headlines (Jul 2019 – Dec 2026) collected from Google News and scored by FinBERT, a language model for financial news. | `notebooks/00e_get_news_sentiment.ipynb`, `data/news/`, `data/news_sentiment_daily.csv` |
| 14 Dec | Paper-trading log started: positions of five frozen strategies on Bitcoin and 16 coins, from 13 Dec 2026. On day one nearly everything is in cash (the market is below its averages). | `paper_trading/`, `notebooks/paper_trading.ipynb` |
| 14 Dec | Round 2 (added after seeing Stage 1): the trend rule with temperature sizing (P5) earns a risk-adjusted win on both coin panels, with a smaller worst fall on all 16 coins, but less money and no support from the luck check. A 2× leverage version does not pass. | `notebooks/step8b_round2_temperature_on_trend.ipynb`, [results.md](results.md) |
| 14 Dec | Stage 1 of the overnight plan (frozen first): five trend strategies, including futures shorts, tested on Bitcoin and 16 never-used coins. None beat the 50-day trend rule; shorting lost badly on the 16 coins. | `notebooks/step8_trend_family_and_futures.ipynb`, [results.md](results.md) |
| 14 Dec | New data collected as new files: 16 coins, CME futures, funding rates, market mood, Fear & Greed, Fed decision days. CPI release days and the GDELT news database could not be reached. | `notebooks/00d_get_market_and_event_data.ipynb`, `data/` |
| 14 Dec | Overnight plan frozen before running: candidates, costs, the 16 confirmation coins and what counts as "better". | [decisions.md](decisions.md) |
| 13 Dec | Slides drafted: a 10-slide deck on the Model A2 journey and the final check, following the 7-part presentation guideline (private until shared). Futures (long and short) logged as an open suggestion. | [SIX1022 Model A2 slides](https://claude.ai/artifact/C2hJbBP6rjCEyVUStXT7bN), [decisions.md](decisions.md) (Open) |
| 13 Dec | Final check of Model A2, run once from a plan pushed beforehand. On 2024–2026, Model A2 made $1.09 against buy-and-hold's $1.41 and lost to its control and to Model A: its training-year gains were mostly overfitting. On 103 new days (Sep–Dec 2026) it beat buy-and-hold by mostly sitting in cash during a crash. The 50-day trend rule beat buy-and-hold in both stretches. New data file saved up to 12 Dec 2026. | `notebooks/final_check_model_A2.ipynb`, `data/btc_daily_2014_to_dec2026.csv`, [results.md](results.md) |
| 13 Dec | Model A2, step 7 done, completing the plan: temperature (Garman–Klass volatility) kept ($6.79, ahead on all 5 seeds); spring stiffness, kinetic energy and close location dropped. Final Model A2: max drawdown −40%, Sharpe ratio 1.54 (buy-and-hold −77%, 1.04; trend rule −57%, 1.54). Next suggested: freeze it and test once on unseen data. Models A and B unchanged. | `notebooks/step7_new_physics_inputs.ipynb`, [results.md](results.md) |
| 13 Dec | Model A2, step 6 done: XGBoost ($3.46) and logistic regression ($2.11) both lost to the 500-tree Random Forest ($5.85) on all 5 seeds. The forest stays. Models A and B unchanged. | `notebooks/step6_challengers.ipynb`, [results.md](results.md) |
| 13 Dec | Model A2, step 5 done: 500 trees kept (seed spread $2.39 → $0.83, median $5.85); bigger leaves, more inputs per question and a confidence threshold dropped. Physics inputs beat the control on all 5 seeds. Max drawdown −43% against buy-and-hold's −77%. Models A and B unchanged. | `notebooks/step5_forest_tuning.ipynb`, [results.md](results.md) |
| 13 Dec | Model A2, step 4 done: learning from 2014 and MACD ÷ price were both dropped. Found that steps 1–3 used inputs still settling in Oct–Dec 2019. Re-measured: steps 2–3's decisions hold, but the finding that Model A beats Model B on every seed is withdrawn. Model A2 now calculates its inputs from the 2014 file. | `notebooks/step4_more_history.ipynb`, [results.md](results.md), [failures.md](failures.md) |
| 13 Dec | The group agreed the model team may change the model freely as Model A2 (Models A and B and `data/btc_daily.csv` stay frozen). Older Bitcoin data saved as a new file: 17 Sep 2014 to 31 Aug 2026, identical to `btc_daily.csv` on every shared day. Research review added: who makes money trading Bitcoin, and how. | `data/btc_daily_2014.csv`, `notebooks/00b_get_data_2014.ipynb`, [research_who_profits.md](research_who_profits.md), [decisions.md](decisions.md) |
| 13 Dec | Model A2, step 3 done: the first-touch (triple-barrier) label was kept ($6.02 against $4.88, ahead on all 5 seeds, on the training years). 7 days, buy only and a 5-day hold were dropped. Models A and B unchanged. | `notebooks/step3_label.ipynb`, [results.md](results.md) |
| 12 Dec | Model A2, step 2 done: the log-price velocity and acceleration were kept ($4.88 against Model A's $4.33, on the training years); spring stretch in standard deviations and MACD ÷ price were dropped. The physics inputs beat their control on all 5 seeds. Models A and B unchanged. | `notebooks/step2_dimensionless_inputs.ipynb`, [results.md](results.md) |
| 12 Dec | Model A2, step 1 done: Model A measured with walk-forward tests inside the training period. Retraining helps a lot; holding 5 days did worse; a one-line trend rule beat Model A. A fairer random-trader test (shuffled trips) added. Models A and B unchanged. | `notebooks/step1_walk_forward_model_A.ipynb`, [results.md](results.md) |
| 12 Dec | Suggested a plan for Model A2, a better Model A (event data left out). Model A and Model B stay frozen. | [decisions.md](decisions.md) (Open) |
| 12 Dec | Stopped tracking the last open questions: whether the reply to Dr. Raif was sent, Documentation's own decision log, the slide version of the limitations list, whether the abstract was submitted, and members' contributions in people.md. | `docs/` |
| 11 Dec | Stopped tracking the testing teams' official results, the slide file, the rehearsal, who presented which part and the next deadline. | `docs/` |
| 8 Dec | Group presentation given. Dr. Raif said it was good. | |
| 7 Dec | All work merged into `main` (data, Models A and B, experiments, docs). The old session branch `claude/zealous-wright-51mk7b` is no longer needed: everything on it is now in `main`. | `main` |
| 7 Dec | Logged a future test: label looking 7 days ahead instead of 5. An exploratory run on 6 Dec found it consistently strong; Model A keeps 5 days for the pitch. ATR lengths of 1–4 days were also tried and did worse. | [decisions.md](decisions.md) (Open) |
| 6 Dec | Repo documentation added: README, people, progress, results, failures, method, glossary. | `README.md`, `docs/` |
| 4 Dec | Bhanu answered the documentation team's nine slide questions (horizon, data, split, settings, why 1.5 × ATR, metrics, baselines, fees, paper trading). | `docs/SIX1022_Slide_Facts.docx` |
| 3 Dec | Dr. Raif's three suggestions explored. A fair choice (on the training period only) keeps Model A unchanged and keeps his 1.5 × ATR(14). 13 pandas-ta indicators found to use future prices. Exploratory, not official. | `notebooks/experiments_atr_xgboost_indicators.ipynb`, `results/experiments/` |
| 3 Dec | Dr. Raif saw Models A and B and suggested ATR tuning, XGBoost, and all the pandas-ta indicators. Logged as open suggestions. | [decisions.md](decisions.md) (Open) |
| 2 Dec | Bhanu cut the testing scope to two tasks per team: sell = cash, hold = cash, no fee. Extra measures move to after the pitch. | [decisions.md](decisions.md) (Testing scope) |
| 2 Dec | Starter notebook added for ML testing. | `notebooks/ml_testing.ipynb` |
| 2 Dec | Colab "restart loop" fixed in the model notebook: libraries now install once per session. | `notebooks/model_A_vs_B.ipynb`, [failures.md](failures.md) |
| 1 Dec | "Model C" (a noise control) put on hold by Bhanu. An optional check of the data source against an exchange logged as a suggestion. | [decisions.md](decisions.md) (Open) |
| 1 Dec | Model B built. All fairness checks pass. First look: buy and sell precision 12–14% for both models, against a 14% base rate. | `results/predictions_B.csv`, `results/run_notes.txt` |
| 30 Nov | Model A built on Bitcoin. All four checks pass. Hand-off files saved. | `notebooks/model_A_vs_B.ipynb`, `results/` |
| 30 Nov | Evidence recorded that the dollar-based inputs (velocity, acceleration, MACD) drift between the training and test periods. Listed as a limitation. | [decisions.md](decisions.md) (Limitations) |
| 30 Nov | Bitcoin data downloaded once: 2,557 days, 1 Sep 2019 to 31 Aug 2026, no gaps. Nobody re-downloads. | `data/btc_daily.csv` |
| 30 Nov | Decided: one notebook for both models. Data-download notebook added. | `notebooks/00_get_data.ipynb` |
| 30 Nov | Dr. Raif's notebook added. Comments and printed text corrected to match the code; no calculation changed. | `notebooks/SIX-AI-PHYSICS-FINANCE-UM-Algo-Script.ipynb` |
| 30 Nov | Project set up: CLAUDE.md, abstract, decision log. Task briefs written in the shared doc. | `CLAUDE.md`, `docs/`, [Task Briefs](https://claude.ai/artifact/VXL6txFGEg1Ei3RhEc93SZ) |

**Add a row** whenever something is finished, handed to another team, or decided. Put the newest row at the top.
