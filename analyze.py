#!/usr/bin/env python3
"""Analyze plant growth experiments with bacterial treatments.

Usage:
    python analyze.py data/plants.csv --control Control --out results

Reads one row per plant, summarizes each numeric trait per treatment
(mean, SD, n), draws box plots, and runs a one-way ANOVA across treatments.
"""
import argparse
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    from scipy import stats
except ImportError:  # ANOVA is optional
    stats = None

ID_COLUMNS = {"plant_id", "treatment", "plant_no", "date", "notes"}


def load(path):
    df = pd.read_csv(path)
    if "treatment" not in df.columns:
        raise SystemExit("The CSV must contain a 'treatment' column.")
    traits = [
        c for c in df.columns
        if c not in ID_COLUMNS and pd.api.types.is_numeric_dtype(df[c])
    ]
    return df, traits


def summarize(df, traits):
    summary = df.groupby("treatment")[traits].agg(["mean", "std", "count"])
    return summary.round(3)


def plot_trait(df, trait, out_dir):
    groups = [g[trait].dropna().values for _, g in df.groupby("treatment")]
    labels = [name for name, _ in df.groupby("treatment")]
    if not any(len(g) for g in groups):
        return
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.boxplot(groups)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels)
    ax.set_title(trait.replace("_", " "))
    ax.set_xlabel("Treatment")
    fig.tight_layout()
    fig.savefig(out_dir / f"{trait}.png", dpi=150)
    plt.close(fig)


def anova(df, traits):
    rows = []
    if stats is None:
        return pd.DataFrame(rows)
    for trait in traits:
        groups = [
            g[trait].dropna().values
            for _, g in df.groupby("treatment")
            if g[trait].notna().sum() >= 2
        ]
        if len(groups) >= 2:
            f, p = stats.f_oneway(*groups)
            rows.append({"trait": trait, "F": round(f, 4), "p_value": round(p, 4)})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv")
    ap.add_argument("--control", default="Control", help="name of the control group")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    df, traits = load(args.csv)
    summary = summarize(df, traits)
    summary.to_csv(out_dir / "summary_by_treatment.csv")

    # % change relative to control (means)
    means = df.groupby("treatment")[traits].mean()
    if args.control in means.index:
        pct = (means.sub(means.loc[args.control]).div(means.loc[args.control]) * 100).round(2)
        pct.to_csv(out_dir / "percent_change_vs_control.csv")
    else:
        print(f"Warning: control group '{args.control}' not found.")

    for trait in traits:
        plot_trait(df, trait, out_dir)

    res = anova(df, traits)
    if not res.empty:
        res.to_csv(out_dir / "anova.csv", index=False)
        print(res.to_string(index=False))
    elif stats is None:
        print("scipy not installed: skipped ANOVA.")

    print(f"Done. Results saved in {out_dir}/")


if __name__ == "__main__":
    main()
