"""Extract stage: read raw penguin records from a CSV file."""

from pathlib import Path

import pandas as pd

# Columns the rest of the pipeline needs.
REQUIRED_COLUMNS = [
    "species", "island", "bill_length_mm", "bill_depth_mm",
    "flipper_length_mm", "body_mass_g", "sex", "year",
]


def extract(csv_path):
    """Read the penguins CSV and return it as a DataFrame.

    Everything is read as text (dtype=str) so converting to numbers happens
    explicitly in the transform stage. "NA" and empty cells become missing.

    Raises FileNotFoundError if the file doesn't exist, and ValueError if a
    required column is missing.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    df = pd.read_csv(path, dtype=str, na_values=["NA", ""], keep_default_na=False)
    df.columns = [col.strip().lower() for col in df.columns]

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Input file is missing required columns: {missing}")

    return df[REQUIRED_COLUMNS]
