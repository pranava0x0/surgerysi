"""Audit published aggregate counts, Netter et al. (2025), Figure 2.

https://encov.ip.uca.fr/publications/pubfiles/2025_Netter_etal_JMIG_endometriosis.pdf
Figure axis: actual rows, predicted columns. Off-diagonal lesion-to-lesion
entries are all zero. The final column/row supplies misses/false alerts.
"""
from statistics import mean

# Name, matched, missed, false alerts, Table 2 reported instances
ROWS = [
    ("Dense adhesion", 424, 203, 115, 630),
    ("Filmy adhesion", 1, 96, 10, 105),
    ("Superficial black", 44, 5, 0, 49),
    ("Superficial white", 3, 14, 2, 19),
    ("Superficial red", 7, 30, 11, 37),
    ("Superficial subtle", 38, 9, 16, 48),
    ("Ovarian endometrioma", 96, 17, 94, 113),
    ("Ovarian chocolate fluid", 47, 4, 16, 51),
    ("Deep endometriosis", 111, 76, 25, 187),
]


def summarize(label, rows):
    matched = sum(row[1] for row in rows)
    missed = sum(row[2] for row in rows)
    false_alerts = sum(row[3] for row in rows)
    actual = matched + missed
    predicted = matched + false_alerts
    print(
        f"{label}: recall {matched}/{actual} = {matched / actual:.1%}; "
        f"precision {matched}/{predicted} = {matched / predicted:.1%}"
    )


if __name__ == "__main__":
    summarize("All classes", ROWS)
    summarize("Red and white", ROWS[3:5])
    summarize("Red, white and filmy", [ROWS[1], *ROWS[3:5]])
    summarize("Superficial black", [ROWS[2]])
    macro_recall = mean(row[1] / (row[1] + row[2]) for row in ROWS)
    print(f"Unweighted mean class recall: {macro_recall:.1%}")
    print(f"Table 2 instances: {sum(row[4] for row in ROWS)}")
