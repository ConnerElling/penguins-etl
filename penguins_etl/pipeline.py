"""Run the full ETL pipeline and report run metrics."""

import os
import time

from penguins_etl.extract import extract
from penguins_etl.load import load_csv, load_mongodb
from penguins_etl.transform import transform

INPUT_PATH = os.getenv("INPUT_PATH", "data/penguins.csv")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")

# MongoDB settings come from environment variables (see .env.example).
# If MONGODB_URI is not set, the database load is skipped.
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB", "penguins_etl")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "species_island_summary")


def run_pipeline(input_path, output_dir, mongodb_uri=None):
    """Extract, transform, and load. Returns a dict of run metrics."""
    start = time.perf_counter()

    raw = extract(input_path)
    clean, rejected, summary = transform(raw)
    output_path = load_csv(summary, output_dir)

    metrics = {
        "records_read": len(raw),
        "records_rejected": len(rejected),
        "records_written": len(summary),
        "output_file": str(output_path),
    }
    if mongodb_uri:
        metrics["mongodb_documents_written"] = load_mongodb(
            summary, mongodb_uri, MONGODB_DB, MONGODB_COLLECTION
        )
    else:
        metrics["mongodb_documents_written"] = "skipped (MONGODB_URI not set)"

    metrics["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    return metrics


def main():
    metrics = run_pipeline(INPUT_PATH, OUTPUT_DIR, MONGODB_URI)
    print("Run metrics")
    for name, value in metrics.items():
        print(f"  {name}: {value}")


if __name__ == "__main__":
    main()