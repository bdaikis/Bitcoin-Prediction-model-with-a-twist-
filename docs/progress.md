# Progress

The group presentation was given on 8 Dec 2026, and it went fine. The models are done. The testing results and slides aren't in the repo yet. *Last updated: 11 Dec 2026.*

This page has three parts: what's due and its status, what's coming up, and a dated log of what has happened (newest first). Who did what is in [people.md](people.md). Why things were decided is in [decisions.md](decisions.md).

## Deliverables

**Status words:** *Done* (in the repo, or recorded with a date) · *To confirm* (due, but not in the repo, so nobody here can tell) · *Upcoming*.

| Deliverable | Owner | Due | Status | Where |
| --- | --- | --- | --- | --- |
| Shared data file | Model building | 1 Dec | Done 30 Nov | `data/btc_daily.csv`, `data/btc_daily_notes.txt` |
| Model A predictions | Haqim, Bhanu | 3 Dec | Done 30 Nov | `results/predictions_A.csv` |
| Model B predictions | Haqim, Bhanu | 5 Dec | Done 1 Dec | `results/predictions_B.csv` |
| Run notes, feature-importance charts | Haqim, Bhanu | 5 Dec | Done 1 Dec | `results/run_notes.txt`, `results/feature_importance_*.png` |
| Precision and recall, A and B (ML task 1) | Jonah, Asyraf | 5 Dec | To confirm | Starter: `notebooks/ml_testing.ipynb` |
| Backtest chart, A vs B vs buy-and-hold (ML task 2) | Jonah, Asyraf | 5 Dec | To confirm | The starter saves `results/backtest_A_vs_B.png` |
| "Model A beat X% of random traders" + histogram (HT task 1) | Anis, Nadira | 5 Dec | To confirm | Not in the repo |
| The same for Model B (HT task 2) | Anis, Nadira | 5 Dec | To confirm | Not in the repo |
| Answers to the slide questions | Bhanu, for Documentation | n/a | Done 4 Dec | `docs/SIX1022_Slide_Facts.docx` |
| Decision log | Putri, Faris | Ongoing | `decisions.md` is current to 3 Dec. Whether Documentation keeps its own log: to confirm | `docs/decisions.md` |
| Limitations list | Putri, Faris | 6 Dec | Draft points in [results.md](results.md#limitations-to-state). Slide version: to confirm | |
| 7 slides, a part for each member | Putri, Faris | 6 Dec | To confirm | |
| Reply to Dr. Raif on his three suggestions | Bhanu | n/a | Draft ready; whether it was sent: to confirm | Step 21 of `notebooks/experiments_atr_xgboost_indicators.ipynb` |
| Rehearsal | Everyone | 7 Dec | To confirm | Date from the Task Briefs |
| Group presentation | Everyone | 8 Dec | Done 8 Dec. It went fine. Feedback and questions asked: to fill in | |

When a testing team finishes, commit the numbers and charts to `results/`, add them to [results.md](results.md), and change the row above to *Done*.

## Against the abstract's four commitments

| # | Commitment ([abstract.md](abstract.md)) | Where it stood at the 8 Dec presentation |
| --- | --- | --- |
| 1 | Technical-analysis features plus velocity, acceleration and spring stretch | Delivered: Model A |
| 2 | Real-world event data as inputs (the stated novelty) | Not yet. Moved to after the pitch (decided 30 Nov) |
| 3 | Buy, sell and hold signals, judged on profit against buy-and-hold | Signals delivered. The backtest is ML testing's task 2: to confirm |
| 4 | Show the physics and event features improve on a baseline | Physics: Model A vs Model B, judged by both testing teams (to confirm). Events: after the pitch |

## Coming up

- **Next deadline:** *to fill in.*
- **Now that the pitch is done:** the after-pitch items in [decisions.md](decisions.md) (under Open and Limitations). The main ones:
  - add the event and news data (the abstract's stated novelty);
  - make the dollar-based inputs dimensionless (velocity, acceleration, MACD);
  - test a label that looks 7 days ahead instead of 5;
  - walk-forward testing;
  - fees and shorting in the backtest;
  - a fresh test period (Sep to Nov 2026) to confirm the leads from the experiments.

## Log (newest first)

| Date | What happened | Where |
| --- | --- | --- |
| 8 Dec | Group presentation given. It went fine. Feedback, questions asked and who presented which part: *to fill in*. | |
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
| *To fill in* | Abstract submitted to AI POW2026. | [abstract.md](abstract.md) |

**Add a row** whenever something is finished, handed to another team, or decided. Put the newest row at the top.
