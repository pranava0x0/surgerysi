"""AI Surgery offline controls. Only published counts and invented examples.

Source keys, locators, denominators and limitations are in
reports/cardiac-gyn-evidence-expansion.md. No external files or model inputs.
"""
from collections import Counter
from fractions import Fraction


# XG1 Table 1 and XG2 Table 2. Last column and row are printed margins.
PAPER = ((14, 25, 18, 12, 30, 17, 54, 170),
         (3, 4, 10, 3, 15, 12, 10, 57),
         (5, 16, 9, 5, 9, 15, 14, 73),
         (22, 45, 37, 20, 54, 44, 78, 300))
PAGE = ((14, 25, 18, 30, 17, 17, 54, 170),
        (3, 4, 10, 15, 12, 12, 10, 57),
        (5, 26, 9, 9, 15, 15, 14, 73),
        (22, 45, 20, 54, 44, 44, 78, 300))
# XG1 Table 2 and XG2 Table 3. Reordered to train, validation, test, all.
MASKS = ((663, 214, 139, 1016), (371, 107, 99, 577), (291, 89, 62, 442),
         (842, 283, 356, 1481), (630, 206, 238, 1074), (287, 92, 159, 538),
         (189, 81, 103, 373), (104, 50, 48, 202), (124, 55, 54, 233),
         (3501, 1127, 1258, 5936))
# XC1 section 3.2, full corpus, P0 to P11. Not validation frequencies.
PHASES = (12549, 20193, 5779, 11547, 4573, 1375, 2783, 9494, 6690,
          249730, 68078, 36703)


def residuals(table):
    """Computed minus printed, including the grand total on each axis."""
    if len(table) < 2 or len(table[0]) < 2 or len(set(map(len, table))) != 1:
        raise ValueError("need rectangular table including margins")
    def delta(rows):
        return tuple(sum(row[:-1]) - row[-1] for row in rows)
    return delta(table), delta(zip(*table))


def positional_mismatches(expected, observed):
    """Require homogeneous (id,) or (id, nonnegative integer tick) tuples."""
    for keys in (expected, observed):
        if not isinstance(keys, (list, tuple)) or not keys:
            raise ValueError("expected a nonempty sequence of tuple keys")
        for key in keys:
            if (type(key) is not tuple or len(key) not in (1, 2)
                    or len(key) != len(keys[0]) or type(key[0]) is not str
                    or not key[0] or key[0].strip() != key[0]
                    or (len(key) == 2 and (type(key[1]) is not int or key[1] < 0))):
                raise ValueError("malformed key")
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate key")
    if set(expected) != set(observed):
        raise ValueError("unmatched keys")
    return sum(a != b for a, b in zip(expected, observed))


def expected_crossings(edges, sizes):
    """Expected unordered overlap edges between each role pair under random slots."""
    n = sum(sizes)
    if len(sizes) != 3 or n < 2 or min(sizes) < 0 or not 0 <= edges < n:
        raise ValueError("need a forest of serial windows and three role counts")
    return tuple(Fraction(2 * edges * x * y, n * (n - 1))
                 for x, y in ((sizes[0], sizes[1]), (sizes[0], sizes[2]),
                              (sizes[1], sizes[2])))


def crossing_count(sequences):
    """Each sequence is a separate uninterrupted run of overlapping windows."""
    return sum(a != b for seq in sequences for a, b in zip(seq, seq[1:]))


# Invented strata, reported confidence in percent, eligible count, number correct.
# Confidence targets correctness of the proposed answer before deferral.
TOY = (("A", 90, 90, 90), ("B", 90, 10, 0),
       ("A", 54, 10, 9), ("B", 54, 90, 45))


def score(rows, cutoff):
    """Conditional calibration and error among retained predictions. Keep ties."""
    if not 0 <= cutoff <= 100:
        raise ValueError("invalid cutoff")
    total = 0
    counts, hits = Counter(), Counter()
    for _, confidence, n, correct in rows:
        if not (0 <= correct <= n and n > 0 and 0 <= confidence <= 100):
            raise ValueError("invalid bin")
        total += n
        if confidence >= cutoff:
            counts[confidence] += n
            hits[confidence] += correct
    if not total:
        raise ValueError("empty population")
    kept = sum(counts.values())
    if not kept:
        return total, 0, 0, None, None, None
    absolute = sum(abs(p * n - 100 * hits[p]) for p, n in counts.items())
    squared = sum(hits[p] * (100 - p)**2 + (n - hits[p]) * p**2
                  for p, n in counts.items())
    return (total, kept, sum(hits.values()), 1 - sum(hits.values()) / kept,
            absolute / (100 * kept), squared / (10000 * kept))


def main():
    for name, table in (("paper_motion", PAPER), ("page_motion", PAGE),
                        ("mask_counts", MASKS)):
        print(name, "row/column residuals", *residuals(table))
    print("TMVP frames", sum(PHASES), "P9 share %.4f" % (PHASES[9] / sum(PHASES)))
    # Distinct operation/frame keys. Numeric and lexical order disagree unpadded.
    keys = [("1", 0), ("2", 0), ("10", 0)]
    print("synthetic numeric vs lexical mismatches", positional_mismatches(keys, sorted(keys)))
    clips = [("a",), ("b",), ("c",)]
    print("synthetic label swap mismatches", positional_mismatches(clips, clips[::-1]))
    # XC5 hypothetical one contiguous run per case, no discarded interior windows.
    sizes = (4735, 1184, 1480)
    edges = sum(sizes) - 67
    means = expected_crossings(edges, sizes)
    print("hypothetical adjacent pairs", edges, "train-val/train-test/val-test",
          *(round(float(x), 2) for x in means), "total", round(float(sum(means)), 2))
    print("synthetic cutoff group eligible kept correct error ECE Brier")
    for cutoff in (0, 80, 100):
        for group in ("all", "A", "B"):
            rows = [r for r in TOY if group == "all" or r[0] == group]
            print(cutoff, group, *(round(x, 5) if x is not None else "NA"
                                    for x in score(rows, cutoff)))


if __name__ == "__main__":
    main()
