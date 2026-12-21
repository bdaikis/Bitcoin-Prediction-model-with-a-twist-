# Audit: does every number in the docs appear in something that code produced?
#
# Why this exists: from 17 Dec 2026 the project's rule is that every number comes from code that
# was run. This script checks the numbers already written in the docs. For each number it looks
# for the same number in the saved result files, the notebooks' saved outputs, the data notes and
# the code itself (settings such as "500 trees" live in code).
#
# The trap: the repo holds about 80,000 code-made numbers, so a short number such as "54" is
# always found somewhere. Being found proves little. So the script asks for more: the number must
# sit in the SAME row or printed line as at least two of its neighbours from the doc. And it runs
# a control: six made-up numbers next to every real one go through the same test. The share of
# made-up numbers that pass tells you how much a pass is worth.
#
# Verdicts:
#   confirmed            found with its neighbours in one row of code output (3 digits or more)
#   found, no neighbours the number exists in code output, but not next to its neighbours
#   too short to check   1 or 2 digits: found, but a made-up number would be found as well
#   same-line arithmetic not found, but equal to a difference, sum, share or ratio of two numbers on its line
#   NOT FOUND            in no code output at all
#
# A pass does not prove the sentence around the number is right. A miss means somebody must look.
#
# Run from the repo's top folder:   python scripts/audit_doc_numbers.py
# It writes results/doc_number_audit/all_numbers.csv, to_review.csv and summary.csv.
# (Give another folder as the first argument to write somewhere else.)

import bisect
import csv
import glob
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict

OUT = sys.argv[1] if len(sys.argv) > 1 else "results/doc_number_audit"
OWN_OUTPUT = ("all_numbers.csv", "to_review.csv", "summary.csv")   # never read this script's own output as a source
# Parts of a doc that report on the audit itself (and quote old, wrong numbers on purpose) are
# fenced with these two comment lines and are not checked.
SKIP_FROM, SKIP_TO = "<!-- audit: skip -->", "<!-- audit: resume -->"

# ---------------------------------------------------------------------------------------------
# 1. Which docs are checked, and which are not
# ---------------------------------------------------------------------------------------------
DOCS = ["docs/results.md", "docs/decisions.md", "docs/method.md", "docs/progress.md", "docs/failures.md",
        "docs/glossary.md", "docs/why_news_did_not_help.md", "docs/how_model_A3_works.md", "docs/models_in_the_graphs.md", "docs/people.md", "README.md", "CLAUDE.md",
        "paper_trading/README.md"]
# Not checked: docs/abstract.md (the submitted text) and docs/research_who_profits.md (its numbers
# are quoted from published papers and web pages, with links; no code of ours produced them).

# ---------------------------------------------------------------------------------------------
# 2. Where each section of results.md should find its numbers (its "home")
#    A number found in its own step's outputs is a stronger match than one found somewhere else.
# ---------------------------------------------------------------------------------------------
BASE = ["results/run_notes.txt", "results/predictions_", "notebooks/model_A_vs_B.ipynb", "notebooks/ml_testing.ipynb",
        "notebooks/00_get_data.ipynb", "data/btc_daily_notes.txt"]
HOMES = {
    "Data and split": BASE,
    "Cross-check numbers": BASE,
    "A physics result about the label": ["results/experiments/", "notebooks/experiments_atr_xgboost_indicators.ipynb"],
    "Dr. Raif's three suggestions": ["results/experiments/", "notebooks/experiments_atr_xgboost_indicators.ipynb"],
    "Step 1 for": ["results/step1_walk_forward/", "notebooks/step1_walk_forward_model_A.ipynb"],
    "Step 2 for": ["results/step2_dimensionless/", "notebooks/step2_dimensionless_inputs.ipynb"],
    "Step 3 for": ["results/step3_label/", "notebooks/step3_label.ipynb"],
    "Step 4 for": ["results/step4_more_history/", "notebooks/step4_more_history.ipynb", "notebooks/00b_get_data_2014.ipynb",
                   "data/btc_daily_2014_notes.txt"],
    "Step 5 for": ["results/step5_forest_tuning/", "notebooks/step5_forest_tuning.ipynb"],
    "Step 6 for": ["results/step6_challengers/", "notebooks/step6_challengers.ipynb"],
    "Step 7 for": ["results/step7_new_physics_inputs/", "notebooks/step7_new_physics_inputs.ipynb"],
    "Final check of Model A2": ["results/final_check/", "notebooks/final_check_model_A2.ipynb",
                                "notebooks/00c_get_data_to_dec2026.ipynb", "data/btc_daily_2014_to_dec2026_notes.txt"],
    "Step 8:": ["results/step8_trend_family/", "notebooks/step8_trend_family_and_futures.ipynb",
                "notebooks/00d_get_market_and_event_data.ipynb", "data/market_and_event_data_notes.txt"],
    "Step 8b": ["results/step8b_round2/", "notebooks/step8b_round2_temperature_on_trend.ipynb"],
    "Step 9:": ["results/step9_events_and_ai/", "notebooks/step9_events_and_ai.ipynb", "notebooks/00e_get_news_sentiment.ipynb",
                "notebooks/00d_get_market_and_event_data.ipynb", "data/market_and_event_data_notes.txt"],
    "Step 9b": ["results/step9b_checks_and_round4/", "notebooks/step9b_checks_and_bitcoin_trend_filter.ipynb"],
    "Step 10": ["results/step10_other_coins/", "notebooks/step10_model_A2_on_other_coins.ipynb"],
    "Step 11": ["results/step11_prediction_quality/", "notebooks/step11_physics_and_prediction_quality.ipynb"],
    "Step 12": ["results/step12_better_model/", "notebooks/step12_better_model_A4.ipynb"],
    "Two method checks": ["results/method_checks/", "results/step8b_round2/"],
    "Graphs for presenting": ["results/presentation_graphs/"],
    "Step 17": ["results/step17_same_setup_as_model_A/", "results/predictions_A.csv", "results/presentation_graphs/"],
    "Step 14": ["results/step14_news_on_swing/", "notebooks/step14_news_on_the_swing_question.ipynb"],
    "Step 15": ["results/step15_inputs_offered/", "notebooks/step15_inputs_offered_per_question.ipynb"],
    "Step 16": ["results/step16_noise_range/", "notebooks/step16_noise_range_for_model_S1.ipynb"],
    "Step 13": ["results/step13_new_information/", "notebooks/step13_new_information_and_swing.ipynb",
                "notebooks/00f_get_hourly_data.ipynb", "data/btc_hourly_binance_notes.txt"],
}
WHOLE_DOC_HOMES = {"docs/why_news_did_not_help.md": ["results/news_diagnosis/", "scripts/news_diagnosis/"],
                   "docs/models_in_the_graphs.md": ["results/step17_same_setup_as_model_A/", "results/presentation_graphs/",
                                                    "scripts/step17_same_setup_as_model_A.py", "notebooks/model_A_vs_B.ipynb"],
                   "docs/how_model_A3_works.md": ["results/step9_events_and_ai/", "results/news_diagnosis/", "notebooks/step9_events_and_ai.ipynb",
                                                  "notebooks/00e_get_news_sentiment.ipynb", "data/market_and_event_data_notes.txt"]}

# ---------------------------------------------------------------------------------------------
# 3. Read every number that code produced
# ---------------------------------------------------------------------------------------------
NUMBER = re.compile(r"(?<![\w.])[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][-+]?\d+)?")


def parse(token):
    # "1,276" -> (1276.0, 0 decimals);  "-0.337" -> (-0.337, 3);  "1e-05" -> (0.00001, 5)
    text = token.replace(",", "").replace("−", "-")
    try:
        value = float(text)
    except ValueError:
        return None
    mantissa, _, exponent = text.lower().partition("e")
    decimals = len(mantissa.partition(".")[2]) - (int(exponent) if exponent else 0)
    return value, max(decimals, 0)


def numbers_in(text):
    return [n for n in (parse(m.group()) for m in NUMBER.finditer(text)) if n is not None]


def looks_like_a_day(cell):
    return bool(re.match(r"\d{4}-\d{2}-\d{2}", cell))


records = []                     # every "record" of code-made numbers: (file, where in the file, [(value, decimals), ...])
skipped = []                     # a record is one row of a table, one column of a table, or one line of printed text


def add_record(name, place, text_or_cells):
    cells = [text_or_cells] if isinstance(text_or_cells, str) else text_or_cells
    found = [n for cell in cells for n in numbers_in(cell)]
    if found:
        records.append((name, place, found))


def read_csv_file(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    # A long table with one row per day is raw material, not a result. Numbers taken from it need
    # their own code anyway, and its thousands of values would match almost anything by chance.
    if len(rows) > 400 and sum(looks_like_a_day(r[0]) for r in rows[1:] if r) > 0.8 * len(rows):
        skipped.append(path)
        return
    for i, row in enumerate(rows, start=1):
        add_record(path, f"row {i}", row)
    for j in range(max((len(r) for r in rows), default=0)):          # columns too: a doc table may be turned on its side
        add_record(path, f"column {j + 1}", [r[j] for r in rows if j < len(r)])


def read_text(name, text):
    for i, line in enumerate(text.splitlines(), start=1):
        add_record(name, f"line {i}", line)


def read_notebook(path):
    nb = json.load(open(path, encoding="utf-8"))
    for c, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue                                   # the words between the code are written by people
        read_text(f"{path} (code, cell {c})", "".join(cell["source"]))
        for out in cell.get("outputs", []):
            name = f"{path} (output, cell {c})"
            if out["output_type"] == "stream":
                read_text(name, "".join(out["text"]))
                continue
            data = out.get("data", {})
            read_text(name, "".join(data.get("text/plain", "")))
            if "text/html" in data:                    # a table: one record per table row
                for i, tr in enumerate("".join(data["text/html"]).split("</tr>"), start=1):
                    add_record(name, f"table row {i}", html.unescape(re.sub(r"<[^>]+>", " ", tr)))


for path in sorted(glob.glob("results/**/*", recursive=True)):
    if path.endswith(OWN_OUTPUT) and "doc_number_audit" in path:
        continue
    if path.endswith(".csv"):
        read_csv_file(path)
    elif path.endswith((".txt", ".json")):
        read_text(path, open(path, encoding="utf-8").read())
for path in sorted(glob.glob("data/*_notes.txt")):
    read_text(path, open(path, encoding="utf-8").read())
for path in sorted(glob.glob("paper_trading/*.csv")):
    read_csv_file(path)
for path in sorted(glob.glob("notebooks/*.ipynb")):
    read_notebook(path)
for path in sorted(glob.glob("scripts/**/*.py", recursive=True)):
    if not path.endswith("audit_doc_numbers.py"):
        read_text(path + " (code)", open(path, encoding="utf-8").read())

# one sorted list of every code-made number, each pointing back at its record
pairs = sorted((value, decimals, r) for r, (_, _, found) in enumerate(records) for value, decimals in found)
values = [p[0] for p in pairs]

# ---------------------------------------------------------------------------------------------
# 4. Pull the numbers out of a line of a doc
# ---------------------------------------------------------------------------------------------
MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*"
NOT_RESULTS = [                                         # things that contain digits but are not results
    r"`[^`]*`",                                         # code, file names, commit ids
    r"\]\([^)]*\)", r"<https?://[^>]*>", r"https?://\S+",   # links
    r"\d{4}-\d{2}-\d{2}",                               # 2026-12-15
    r"\b\d{1,2}(?:\s?[–-]\s?\d{1,2})? " + MONTH + r"(?: \d{4})?",   # 8 Dec 2026, 13–14 Dec
    MONTH + r" \d{4}",                                  # Aug 2017
    r"\b(?:19|20)\d{2}\b",                              # a year
    r"\b\d{1,2}[:.]\d{2}\s?(?:am|pm|UTC)?(?=\s|,|\)|$)(?<=am|pm|TC)",   # 3.41am, 01:44 UTC
    r"\b\d{1,2}:\d{2}\b",                               # 01:44
    r"\b[Ss]teps? \d+[a-z]?(?:(?:,| to| and) \d+[a-z]?)*", r"\bRounds? \d+", r"\bYear \d\b", r"\b[Ss]ections? \d+",
    r"§\s?\d+", r"\bSIX1022\b", r"\bModels? [A-Z]\d?\b", r"\b[A-Z]{1,3}\d{1,2}\b",       # S1, R1, P5, A2, Q1
    r"\bATR\(\d+\)", r"\b[A-Za-z]+_\d+(?:_\d+)?\b",     # ATR(14), RSI_14, Heat_5_14
    r"\b\d+(?:st|nd|rd|th)\b",                          # 5th
]
DOC_NUMBER = re.compile(r"(?P<sign>[-−+])?(?P<dollar>\$)?(?P<num>(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?P<pct>\s?%)?")


def lines_to_check(path):
    # The doc's lines, with fenced parts blanked out (so line numbers stay right).
    out, skipping = [], False
    for line in open(path, encoding="utf-8").read().splitlines():
        if SKIP_FROM in line:
            skipping = True
        out.append("" if skipping else line)
        if SKIP_TO in line:
            skipping = False
    return out


def doc_numbers(line):
    for pattern in NOT_RESULTS:
        line = re.sub(pattern, " ", line)
    found = []
    for m in DOC_NUMBER.finditer(line):
        before = line[m.start() - 1] if m.start() > 0 else " "
        if before.isalnum() or before in "._":
            # "3-5" is a range, not minus five; "A2" and "v1.2" are names
            if m.group("sign") and before.isdigit():
                pass
            else:
                continue
        value, decimals = parse(m.group("num"))
        negative = m.group("sign") in ("-", "−") and not before.isdigit()
        # whole numbers below 10 ("5 seeds", "3 classes") match everything, so they cannot be checked this way
        if decimals == 0 and value < 10 and not m.group("pct") and not m.group("dollar"):
            continue
        found.append({"text": m.group().strip(), "value": -value if negative else value, "decimals": decimals,
                      "signed": bool(m.group("sign")) and not before.isdigit(), "percent": bool(m.group("pct"))})
    return found


# ---------------------------------------------------------------------------------------------
# 5. Look one doc number up among the code-made numbers
# ---------------------------------------------------------------------------------------------
def matching_records(number):
    # Every record holding this number: {record: "same" or "rounded"}.
    #   "same"    : the same number, written to the same number of decimals
    #   "rounded" : a longer number that rounds to it (0.3371 or 33.71 for "33.7%")
    hits = {}
    for scale in ((1, 100) if number["percent"] else (1,)):
        for target in ((number["value"],) if number["signed"] else (number["value"], -number["value"])):
            half = 0.5 * 10 ** (-number["decimals"]) / scale
            centre = target / scale
            lo = bisect.bisect_left(values, centre - half * 1.000001 - 1e-12)
            hi = bisect.bisect_right(values, centre + half * 1.000001 + 1e-12)
            for value, decimals, r in pairs[lo:hi]:
                shown = decimals - (2 if scale == 100 else 0)          # decimals once written as a percentage
                if shown == number["decimals"] and abs(value * scale - target) < 1e-9:
                    hits[r] = "same"
                elif shown > number["decimals"]:
                    hits.setdefault(r, "rounded")
    return hits


def is_home(r, home_files):
    return bool(home_files) and any(records[r][0].startswith(h) for h in home_files)


def best_row(hits, other_hits, home_files, home_only):
    # The record (one table row, one short column, one printed line) that holds this number together
    # with the most of its neighbours. A long column does not count: 200 numbers hold almost anything.
    best = (-1, None)
    for r in hits:
        if records[r][1].startswith("column") and len(records[r][2]) > 40:
            continue
        if home_only and not is_home(r, home_files):
            continue
        n = sum(1 for other in other_hits if r in other)
        if n > best[0] or (n == best[0] and hits[r] == "same" and hits.get(best[1]) != "same"):
            best = (n, r)
    return best


def digits_of(number):
    # how many digits carry information: "54.2%" has 3, "1,276" has 4, "0.47" has 2
    return len(number["text"].replace(",", "").replace(".", "").strip("-−+$% ").lstrip("0")) or 1


def verdict(number, hits, other_hits, home_files):
    if not hits:
        return "NOT FOUND", None
    neighbours, r = best_row(hits, other_hits, home_files, home_only=bool(home_files))
    if r is None:                                        # exists, but not in its own step's outputs
        neighbours, r = best_row(hits, other_hits, home_files, home_only=False)
        if r is None:
            r = next(iter(hits))                         # only in a long column
        return ("too short to check" if digits_of(number) < 3 else "found, no neighbours"), r
    if digits_of(number) < 3:
        return "too short to check", r
    needed = 1 if digits_of(number) >= 4 else 2
    return ("confirmed" if neighbours >= needed else "found, no neighbours"), r


def derived(number, others):
    # Is it a difference, a sum, a share or a ratio of two other numbers on the same line?
    half = 0.5 * 10 ** (-number["decimals"]) * 1.000001
    target = abs(number["value"])
    for i, a in enumerate(others):
        for b in others[i + 1:]:
            x, y = abs(a["value"]), abs(b["value"])
            tries = {"difference": abs(x - y), "sum": x + y}
            if min(x, y) > 0:
                tries["share (%)"] = 100 * min(x, y) / max(x, y)
                tries["ratio"] = max(x, y) / min(x, y)
            for name, result in tries.items():
                if abs(result - target) <= half:
                    return f"{name} of {a['text']} and {b['text']}"
    return None


def fakes_of(number):
    # The control: six made-up numbers right next to the real one (1, 2 and 3 steps of the last digit
    # up and down). If made-up numbers "pass" as often as real ones, passing means nothing.
    step = 10 ** (-number["decimals"])
    return [dict(number, value=round(number["value"] + k * step, number["decimals"])) for k in (-3, -2, -1, 1, 2, 3)]


# ---------------------------------------------------------------------------------------------
# 6. Go through the docs
# ---------------------------------------------------------------------------------------------
STATUSES = ["confirmed", "found, no neighbours", "too short to check", "same-line arithmetic", "NOT FOUND"]
results_md_numbers = {(n["value"], n["decimals"]) for line in lines_to_check("docs/results.md") for n in doc_numbers(line)}
rows = []
fake_count = Counter()
for doc in DOCS:
    lines = lines_to_check(doc)
    per_line = [doc_numbers(line) for line in lines]
    section, home_files = "", WHOLE_DOC_HOMES.get(doc)
    for i, line in enumerate(lines):
        if line.startswith("## "):
            section = line[3:].strip()
            if doc == "docs/results.md":
                home_files = next((files for start, files in HOMES.items() if section.startswith(start)), None)
        numbers = per_line[i]
        if not numbers:
            continue
        hits = [matching_records(n) for n in numbers]
        # neighbours: the other numbers on the line; for a line with one number, the lines just above and below
        near = [n for j in (i - 1, i + 1) if 0 <= j < len(lines) for n in per_line[j]] if len(numbers) < 2 else []
        near_hits = [matching_records(n) for n in near]
        for k, number in enumerate(numbers):
            def different(n):
                return (n["value"], n["decimals"]) != (number["value"], number["decimals"])
            others = [h for n, h in zip(numbers + near, hits + near_hits) if different(n)]
            status, r = verdict(number, hits[k], others, home_files)
            where = f"{records[r][0]}, {records[r][1]} ({hits[k][r]})" if r is not None else ""
            if status == "NOT FOUND":
                how = derived(number, [n for n in numbers if different(n)])
                if how:
                    status, where = "same-line arithmetic", how
            for fake in fakes_of(number):
                fake_count[(digits_of(number) >= 3, verdict(fake, matching_records(fake), others, home_files)[0])] += 1
            rows.append({"doc": doc, "line": i + 1, "section": section, "number": number["text"], "status": status,
                         "also_in_results_md": "yes" if (number["value"], number["decimals"]) in results_md_numbers
                         or (not number["signed"] and (-number["value"], number["decimals"]) in results_md_numbers) else "no",
                         "found_in": where, "text": line.strip()[:240]})

os.makedirs(OUT, exist_ok=True)
fields = ["doc", "line", "section", "number", "status", "also_in_results_md", "found_in", "text"]
for name, chosen in (("all_numbers.csv", rows),
                     ("to_review.csv", [r for r in rows if r["status"] in ("found, no neighbours", "same-line arithmetic", "NOT FOUND")])):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(chosen)

count = Counter((r["doc"], r["status"]) for r in rows)
with open(f"{OUT}/summary.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["doc", "numbers checked"] + STATUSES)

    def line_out(label, per):
        writer.writerow([label, sum(per)] + per)
        print(f"{label:46s} {sum(per):6d} | " + " | ".join(f"{n:5d}" for n in per))

    for doc in DOCS + ["ALL"]:
        line_out(doc, [sum(v for (d, s), v in count.items() if s == status and doc in (d, "ALL")) for status in STATUSES])
    line_out("CONTROL: made-up numbers, 3 digits or more", [fake_count[(True, status)] for status in STATUSES])
    line_out("CONTROL: made-up numbers, 1 or 2 digits", [fake_count[(False, status)] for status in STATUSES])
print("columns:", " | ".join(STATUSES))
print(f"code-made numbers read: {len(values):,} in {len(records):,} records; day-by-day tables left out: {len(skipped)}")
