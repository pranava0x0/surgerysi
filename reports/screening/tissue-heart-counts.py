"""Recalculate published aggregate graft counts from Desai et al., Tables 3–4."""
import csv
from pathlib import Path

with Path(__file__).with_name("tissue-heart-paired.csv").open(newline="") as source:
    rows = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(source)]

for label, method in (("ICG", "icg_abnormal"), ("TTFM", "ttfm_abnormal")):
    counts = {(ref, test): 0 for ref in (0, 1) for test in (0, 1)}
    for row in rows:
        counts[row["reference_abnormal"], row[method]] += row["grafts"]
    tp, fp, tn, fn = (counts[cell] for cell in ((1, 1), (0, 1), (0, 0), (1, 0)))
    print(f"{label}: TP={tp} FP={fp} TN={tn} FN={fn}")
    print(f"  Sensitivity={tp / (tp + fn):.1%}, specificity={tn / (tn + fp):.1%}")
    print(f"  PPV={tp / (tp + fp):.1%}, NPV={tn / (tn + fn):.1%}")

total = sum(row["grafts"] for row in rows)
checked = sum(row["grafts"] for row in rows if not row["ttfm_abnormal"])
recovered = sum(
    row["grafts"]
    for row in rows
    if not row["ttfm_abnormal"] and row["icg_abnormal"] and row["reference_abnormal"]
)
print(f"ICG on every TTFM-negative graft: {checked}/{total} rechecks, {recovered} recovered misses")
