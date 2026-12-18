# Does step 11's scoring code give "guessing" the score it should? A test with made-up predictions.
#
# Step 11 scores a model's predictions with balanced accuracy: the average of the three classes'
# recalls. A predictor with no skill should score about 33.3%, however it guesses. If our scoring
# code gave made-up predictions anything else, every score in steps 11 to 13 would be suspect.
#
# This check was first run on 14 Dec 2026, but its output was not saved. This script is a new,
# saved version, written on 18 Dec. Its settings were fixed and committed before the full run.
#
# Four kinds of made-up predictions, on the real test days with a known outcome:
#   1. "any answer"       each of the three answers equally likely, every day
#   2. "base rates"       answers drawn as often as the three outcomes really happened
#   3. "shuffled model"   Model A2's own answers (seed 42), put in a random order in time.
#                         This keeps how often it says each answer and destroys any timing skill.
#   4. "always neither"   the same answer every day
#
# Run from the repo's top folder:   python scripts/check_scoring_on_random_predictions.py
# It takes under a minute. It writes results/method_checks/random_predictions_check.csv and .txt.
# The scoring function is not copied here: it is taken from the step 11 notebook as it is.

import io
import json
import os
from contextlib import redirect_stdout

os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import pandas as pd

# ---- settings, fixed before the full run ---------------------------------------------------------
N_DRAWS = 1000          # made-up prediction sets of each kind
SEED = 42
OUT = "results/method_checks"

DRY_RUN = os.environ.get("DRY_RUN") == "1"       # a dry run: few draws, another seed, another folder
if DRY_RUN:
    N_DRAWS, SEED, OUT = 20, 900000, os.environ["DRY_OUT"]


def run_cells(notebook, cell_numbers):
    # Runs some code cells of a notebook, in order, and returns everything they defined.
    cells = json.load(open(notebook, encoding="utf-8"))["cells"]
    space = {"__name__": "notebook"}
    with redirect_stdout(io.StringIO()):
        for n in cell_numbers:
            code = "".join(cells[n]["source"])
            assert "to_csv" not in code and "savefig" not in code, f"cell {n} writes a file"
            exec(compile(code, f"{notebook} cell {n}", "exec"), space)
    return space


def main():
    # cells 4 and 5 define the tools; cell 7 loads the saved predictions, builds the label and defines scores()
    nb = run_cells("notebooks/step11_physics_and_prediction_quality.ipynb", [4, 5, 7])
    scores, truth, predictions, blocks = nb["scores"], nb["truth"], nb["predictions"], nb["BLOCKS"]
    answers = np.array([1, 0, -1])                       # big rise, neither, big fall
    model = predictions[("A2", 42)]

    lines = []

    def say(text=""):
        print(text, flush=True)
        lines.append(text)

    say("Step 11's scoring code, tested on made-up predictions" + (" (DRY RUN)" if DRY_RUN else ""))
    say(f"{N_DRAWS} made-up prediction sets of each kind; random seed {SEED}")
    say()

    rng = np.random.default_rng(SEED)
    rows = []
    for block, (first, last) in blocks.items():
        true = truth.loc[first:last]
        n = len(true)
        base_rates = np.array([(true == a).mean() for a in answers])
        model_here = model.loc[true.index].values
        kinds = {
            "1. any answer (1 in 3 each)": lambda: rng.choice(answers, size=n),
            "2. base rates": lambda: rng.choice(answers, size=n, p=base_rates),
            "3. shuffled model (Model A2, seed 42)": lambda: rng.permutation(model_here),
            "4. always neither": lambda: np.zeros(n),
        }
        for kind, draw in kinds.items():
            draws = 1 if kind.startswith("4") else N_DRAWS
            got = [scores(pd.Series(draw(), index=true.index), true) for _ in range(draws)]
            balanced = np.array([g["balanced accuracy %"] for g in got])
            plain = np.array([g["plain accuracy %"] for g in got])
            rows.append({"days": block, "number of days": n, "made-up predictions": kind, "sets": draws,
                         "balanced accuracy %: average": round(balanced.mean(), 2),
                         # how far the average of this many sets would wander by chance alone
                         "standard error of that average": round(balanced.std(ddof=1) / np.sqrt(draws), 3) if draws > 1 else 0.0,
                         "average minus 33.33, in standard errors": round((balanced.mean() - 100 / 3) / (balanced.std(ddof=1) / np.sqrt(draws)), 1) if draws > 1 else 0.0,
                         "middle 95% of sets: from": round(float(np.percentile(balanced, 2.5)), 1),
                         "to": round(float(np.percentile(balanced, 97.5)), 1),
                         "lowest": round(balanced.min(), 1), "highest": round(balanced.max(), 1),
                         "plain accuracy %: average": round(plain.mean(), 1)})
        real = scores(model.loc[true.index], true)
        rows.append({"days": block, "number of days": n, "made-up predictions": "for comparison: Model A2's real answers (seed 42)",
                     "sets": 1, "balanced accuracy %: average": round(real["balanced accuracy %"], 2),
                     "plain accuracy %: average": round(real["plain accuracy %"], 1)})
    table = pd.DataFrame(rows).set_index(["days", "made-up predictions"])
    say(table.to_string(na_rep=""))
    say()
    made_up = table[~table.index.get_level_values(1).str.startswith("for comparison")]
    worst_points = (made_up["balanced accuracy %: average"] - 100 / 3).abs().max()
    worst_errors = made_up["average minus 33.33, in standard errors"].abs().max()
    say(f"Guessing should score 33.33%. Furthest average of any made-up kind from that: {worst_points:.2f} points, "
        f"or {worst_errors:.1f} standard errors.")
    # The pass mark, fixed before the full run: every average within 3 standard errors of 33.33%.
    # (With 12 averages, one beyond 2 standard errors is ordinary luck; beyond 3 would be a real difference.)
    say("OK       the scoring code gives made-up predictions the guessing score (all within 3 standard errors)" if worst_errors < 3
        else "PROBLEM  made-up predictions do not score like guessing (an average is 3 or more standard errors away)")
    say("Note the plain accuracy: it changes with how the guesses are made, which is why step 11 does not use it.")

    os.makedirs(OUT, exist_ok=True)
    table.to_csv(f"{OUT}/random_predictions_check.csv")
    with open(f"{OUT}/random_predictions_check.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
