"""Pre-registered analysis of the paired sniff-window comparison (see PROTOCOL.md)."""
import random

EQUIVALENCE_MARGIN = 0.02
DISCORDANT_FLOOR = 10
BOOT_SEED = 44
BOOT_N = 10000


def paired_summary(control, treatment, dialect_changed):
    """control, treatment: {file: file_score}; dialect_changed: {file: bool}. Returns the endpoint record."""
    files = sorted(control)
    if sorted(treatment) != files:
        raise ValueError("arms cover different files")
    diffs = [treatment[f] - control[f] for f in files]
    n = len(diffs)
    mean = sum(diffs) / n
    rng = random.Random(BOOT_SEED)
    boots = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOT_N))
    lo, hi = boots[int(0.025 * BOOT_N)], boots[int(0.975 * BOOT_N) - 1]
    nonzero = [f for f, d in zip(files, diffs) if abs(d) > 1e-12]
    better = sum(1 for f in nonzero if treatment[f] > control[f])
    return {
        "n_files": n, "mean_diff": mean, "ci95": [lo, hi],
        "discordant": len(nonzero), "treatment_better": better, "treatment_worse": len(nonzero) - better,
        "mechanism_nonzero_with_dialect_change": sum(1 for f in nonzero if dialect_changed[f]),
        "verdict": verdict(lo, hi, len(nonzero)),
    }


def verdict(lo, hi, discordant):
    if -EQUIVALENCE_MARGIN < lo and hi < EQUIVALENCE_MARGIN:
        return "tie"
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive"
    if lo > 0:
        return "prefix sniff better"
    if hi < 0:
        return "prefix sniff worse"
    return "inconclusive"
