"""Merge attributed description codes; missing codes remain missing."""

from pathlib import Path

import pandas as pd

from .aggregate import valid_runs

CODE_FIELDS = ("specific_false", "generic", "modern_confusion")
CSV_FIELDS = ("run_id", "coder", "coded_at", *CODE_FIELDS, "note")
VLM_ROUTES = {"codex_cli", "claude_cli", "agy_cli", "ollama", "manual"}


def merge_coding(df, path):
    rows = df.drop(columns=[name for name in CSV_FIELDS if name != "run_id" and name in df]).copy()
    path = Path(path)
    if path.exists():
        codes = pd.read_csv(path, dtype={"run_id": str})
        if "run_id" not in codes or codes["run_id"].isna().any() or codes["run_id"].duplicated().any():
            raise ValueError("Description codes require one unique, nonempty run_id per row")
        for name in CODE_FIELDS:
            if name in codes:
                if not codes[name].dropna().isin([0, 1]).all():
                    raise ValueError(f"{name} must be 0, 1 or blank")
                codes[name] = codes[name].astype("Int64")
        columns = [name for name in CSV_FIELDS if name in codes]
        rows = rows.merge(codes[columns], on="run_id", how="left", validate="one_to_one", sort=False)
    for name in CODE_FIELDS:
        if name not in rows:
            rows[name] = pd.Series(pd.NA, index=rows.index, dtype="Int64")
    return rows


def coding_rates(df):
    rows = valid_runs(df)
    if "repeat" in rows:
        rows = rows[rows["repeat"].eq(1)]
    if "route" in rows:
        rows = rows[rows["route"].isin(VLM_ROUTES)]
    result = {}
    for reader, group in rows.groupby("reader_id", sort=True):
        rates = {}
        for name in CODE_FIELDS:
            values = group[name].dropna() if name in group else pd.Series(dtype=float)
            rates[name] = float(values.mean()) if len(values) else None
        present = group.reindex(columns=CODE_FIELDS).notna().any(axis=1)
        rates["n_coded"] = int(present.sum())
        rates["n_eligible"] = len(group)
        actors = group.loc[present, "coder"] if "coder" in group else pd.Series(None, index=group.index[present])
        names = actors.astype("string").fillna("").str.strip()
        ai = names.str.startswith("AI:")
        rates["n_ai_coded"] = int(ai.sum())
        rates["n_human_coded"] = int((~ai & names.ne("")).sum())
        rates["n_unattributed_coded"] = int(names.eq("").sum())
        rates["coders"] = sorted(set(names[names.ne("")]))
        result[reader] = rates
    return result
