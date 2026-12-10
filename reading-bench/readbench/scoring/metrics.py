"""Per-run localisation metrics from PLAN §5.1."""


def run_metrics(picks: list[str], key: list[str], n_cells: int = 16) -> dict:
    key_set = set(key)
    chance = len(key_set) / n_cells
    abstain = not picks
    precision = len(set(picks) & key_set) / len(picks) if picks else None
    return {
        "abstain": abstain,
        "precision": precision,
        "chance": chance,
        "lift": precision - chance if precision is not None else None,
        "top1": int(picks[0] in key_set) if picks else None,
        "false_alarm": bool(picks) if not key_set else None,
    }


def lenient_metrics(picks, key, *, background):
    metrics = run_metrics(picks, key)
    if background:
        metrics["false_alarm"] = bool(set(picks) - set(key))
    return metrics
