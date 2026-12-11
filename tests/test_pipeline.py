"""Automated tests for the penguins ETL pipeline.

All tests use tests/sample.csv, a fixed 5-row file:
    row 1  Adelie  Torgersen  3750 g   -> valid
    row 2  Adelie  Torgersen  3800 g   -> valid
    row 3  Gentoo  Biscoe     4500 g   -> valid
    row 4  Adelie  Torgersen  NA       -> rejected (missing body mass)
    row 5  Gentoo  Biscoe     "abc"    -> rejected (invalid body mass)
Expected result: tests/expected_summary.csv
"""

from pathlib import Path

import pandas as pd

from penguins_etl.extract import REQUIRED_COLUMNS, extract
from penguins_etl.load import load_csv
from penguins_etl.pipeline import run_pipeline
from penguins_etl.transform import transform

TESTS_DIR = Path(__file__).parent
SAMPLE = TESTS_DIR / "sample.csv"
EXPECTED_SUMMARY = TESTS_DIR / "expected_summary.csv"


def test_extraction_returns_5_records_with_expected_fields():
    """Extraction: the 5-row sample gives 5 records with all 8 columns."""
    df = extract(SAMPLE)

    assert len(df) == 5
    assert list(df.columns) == REQUIRED_COLUMNS
    assert df.loc[0, "species"] == "Adelie"
    assert df.loc[0, "body_mass_g"] == "3750"


def test_transformation_converts_grams_to_kg_and_averages():
    """Transformation: 3750 g -> 3.75 kg; Adelie/Torgersen average is (3.75 + 3.8) / 2 = 3.775."""
    clean, _, summary = transform(extract(SAMPLE))

    assert clean.loc[0, "body_mass_kg"] == 3.75
    adelie = summary[(summary["species"] == "Adelie") & (summary["island"] == "Torgersen")]
    assert adelie["avg_body_mass_kg"].iloc[0] == 3.775


def test_missing_and_invalid_body_mass_rows_are_rejected():
    """Invalid/missing data: the NA row and the "abc" row are rejected; 3 rows remain."""
    clean, rejected, _ = transform(extract(SAMPLE))

    assert len(clean) == 3
    assert len(rejected) == 2
    assert rejected["body_mass_g"].isna().all()


def test_loading_saves_expected_fields_and_values(tmp_path):
    """Loading: the saved CSV has the expected columns and exactly the values passed in."""
    summary = pd.DataFrame({
        "species": ["Adelie", "Gentoo"],
        "island": ["Torgersen", "Biscoe"],
        "avg_body_mass_kg": [3.775, 4.5],
    })

    path = load_csv(summary, tmp_path)

    saved = pd.read_csv(path)
    assert list(saved.columns) == ["species", "island", "avg_body_mass_kg"]
    pd.testing.assert_frame_equal(saved, summary)


def test_complete_pipeline_produces_expected_output(tmp_path):
    """Complete pipeline: the sample produces expected_summary.csv and correct metrics."""
    metrics = run_pipeline(SAMPLE, tmp_path)

    saved = pd.read_csv(tmp_path / "summary_by_species_island.csv")
    expected = pd.read_csv(EXPECTED_SUMMARY)
    pd.testing.assert_frame_equal(saved, expected)
    assert metrics["records_read"] == 5
    assert metrics["records_rejected"] == 2
    assert metrics["records_written"] == 2