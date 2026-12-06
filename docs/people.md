# People

Who is in the group, what each person owns, and what each has done so far. *Last updated: 6 Dec 2026.*

- **Status of each team's deliverables** (done, due, missing) is in [progress.md](progress.md).
- **Step-by-step task briefs** are in the shared [SIX1022 Team Task Briefs](https://claude.ai/artifact/VXL6txFGEg1Ei3RhEc93SZ) doc. This file doesn't copy them.
- Where the briefs and [decisions.md](decisions.md) disagree, **decisions.md wins**. It holds Bhanu's 2 Dec scope, which came after the briefs. For example, the briefs say a 0.1% fee and "1,000+" random traders; the 2 Dec scope says no fee and 2,000.

*To fill in* marks something nobody has recorded yet. Please replace it with the facts; don't guess.

## Advisor

**Dr. Raif Rafideen Norisam**, Physics Department, Faculty of Science, Universiti Malaya.
- Wrote the starter notebook that Model A is built from.
- After seeing Models A and B (3 Dec), suggested three things: tune the ATR, try XGBoost, and train on all the pandas-ta indicators. These are explored in `notebooks/experiments_atr_xgboost_indicators.ipynb`. The results are in [results.md](results.md).

## The group

Use the full names, spelled exactly as here, on slides and formal documents. They match [abstract.md](abstract.md).

| Name used here | Full name | Group role | Task | Task partner |
| --- | --- | --- | --- | --- |
| Bhanu | Bhanujeet Daiki Singh | Leader | Model building | Haqim |
| Nadira | Nur Nadira Mayani | Co-leader | Hypothesis testing | Anis |
| Haqim | Khairizam Haqim | Member | Model building | Bhanu |
| Jonah | Jonah Yeh Xian Rong | Member | ML testing | Asyraf |
| Asyraf | Muhammad Asyraf | Member | ML testing | Jonah |
| Anis | Anis Azreen | Member | Hypothesis testing | Nadira |
| Putri | Putri Nurfarahanim Nabila | Member | Documentation | Faris |
| Faris | Muhammad Faris Darwisy | Member | Documentation | Putri |

## How the four tasks connect

Each team hands one thing to the next, like a student, an exam marker, and an examiner checking for lucky guesses:

1. **Model building** trains Models A and B on the earlier dates and saves their predictions for the later dates.
2. **ML testing** scores those predictions: precision, recall, and a backtest against buy-and-hold.
3. **Hypothesis testing** checks whether the models beat traders who act at random.
4. **Documentation** turns all of it into the decision log, the limitations list and the slides.

The people grading the models aren't the people who built them. That separation is deliberate.

## Model building: Bhanu, Haqim

**Owns:** `notebooks/model_A_vs_B.ipynb`, `results/predictions_A.csv`, `results/predictions_B.csv`, and the run notes and feature-importance charts in `results/`.

**Presents:** "How it works", and takes questions about the models (planned in [decisions.md](decisions.md)).

### Bhanu (Bhanujeet Daiki Singh), leader
Bhanu built the models in Claude Code sessions; the commits in this repo come from those sessions.
- **30 Nov:** saved the one shared data file (`data/btc_daily.csv`) and built Model A. All four checks passed.
- **1 Dec:** built Model B through one shared recipe, so the only difference from A is the inputs. Model A was reproduced on 751 of 751 test days.
- **1 Dec:** decided not to build "Model C" (a noise control) for now.
- **2 Dec:** set the testing scope for before 8 Dec: two tasks per testing team; a sell signal means cash; no fee.
- **3 Dec:** explored Dr. Raif's three suggestions, made after he saw A and B (exploratory notebook).
- **4 Dec:** answered the documentation team's nine slide questions (`docs/SIX1022_Slide_Facts.docx`).
- **Still to decide:** whether to use one backup Q&A slide on Dr. Raif's suggestions, and what reply to send him. A draft reply is in Step 21 of the experiments notebook.

### Haqim (Khairizam Haqim)
- Model building partner; co-presents "How it works".
- **Contributions so far:** *to fill in.* Nothing in the repo records them yet.

## ML testing: Jonah, Asyraf

**Owns:** `notebooks/ml_testing.ipynb` (a starter notebook was added on 2 Dec, saved without outputs).

**Two tasks (2 Dec scope):**
1. Precision and recall for buy and sell, for A and B, next to the base rates.
2. A backtest chart of A, B and buy-and-hold from $1 (6 Aug 2024 to 26 Aug 2026), with each final value.

**Due:** 5 Dec.

- **Jonah (Jonah Yeh Xian Rong):** *to fill in.*
- **Asyraf (Muhammad Asyraf):** *to fill in.*

## Hypothesis testing: Anis, Nadira

**Two tasks (2 Dec scope):**
1. Shuffle Model A's signals 2,000 times (seed 42) and backtest each "random trader". Plot a histogram with Model A marked, giving "Model A beat X% of random traders".
2. The same for Model B.

**Due:** 5 Dec. Background reading on Monte Carlo: `notebooks/probability_stat_data_plot_montecarlo.ipynb` (Dr. Raif's course notebook).

- **Nadira (Nur Nadira Mayani), co-leader:** *to fill in* (testing work and co-leader duties).
- **Anis (Anis Azreen):** *to fill in.*

## Documentation: Putri, Faris

**Delivers:** the decision log, the limitations list, and 7 slides, with a part for each member to present. **Due:** slides 6 Dec, rehearsal 7 Dec (dates from the Task Briefs).

- **By 4 Dec:** asked nine slide questions. Bhanu answered them on 4 Dec (`docs/SIX1022_Slide_Facts.docx`).
- **Putri (Putri Nurfarahanim Nabila):** *to fill in.*
- **Faris (Muhammad Faris Darwisy):** *to fill in.*
- **Who presents which slide:** *to fill in.*

## How to update this file

- Add your own work under your name: the date, what you did, and where it is (a file or a link).
- If you hand something to another team, also add a row to the log in [progress.md](progress.md).
- Keep the names in the table exactly as in [abstract.md](abstract.md).
