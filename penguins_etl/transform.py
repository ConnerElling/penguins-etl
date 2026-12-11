"""Transform stage: convert types, reject invalid rows, convert units, summarize."""

import pandas as pd

NUMERIC_COLUMNS = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]


def convert_types(df):
    """Convert measurement columns from text to numbers.

    Values that can't be parsed (e.g. "abc") become missing (NaN).
    """
    out = df.copy()
    for col in NUMERIC_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def reject_invalid(df):
    """Split rows into (valid, rejected).

    A row is rejected if body_mass_g is missing or not positive, because it
    can't be used in the average mass calculation.
    """
    is_valid = df["body_mass_g"] > 0  # NaN compares as False, so missing is rejected too
    return df[is_valid].reset_index(drop=True), df[~is_valid].reset_index(drop=True)


def add_body_mass_kg(df):
    """Add body_mass_kg: body mass converted from grams to kilograms."""
    out = df.copy()
    out["body_mass_kg"] = out["body_mass_g"] / 1000
    return out


def summarize(df):
    """Average body mass (kg) by species and island."""
    summary = df.groupby(["species", "island"], as_index=False)["body_mass_kg"].mean()
    summary = summary.rename(columns={"body_mass_kg": "avg_body_mass_kg"})
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(3)
    return summary


def transform(raw):
    """Run all transformations. Returns (clean, rejected, summary)."""
    typed = convert_types(raw)
    clean, rejected = reject_invalid(typed)
    clean = add_body_mass_kg(clean)
    return clean, rejected, summarize(clean)