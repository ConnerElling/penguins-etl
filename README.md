# Palmer Penguins ETL Pipeline

A containerized ETL pipeline that reads the Palmer Penguins dataset, cleans it,
converts body mass from grams to kilograms, and saves the **average body mass
by species and island**. The result is written to a CSV file in a mounted host
folder and, optionally, loaded into MongoDB Atlas. Each run prints metrics:
records read, rejected, and written, plus elapsed time.

## Architecture

![Architecture diagram](assets/architecture.png)

| Stage | File | Responsibility |
|---|---|---|
| Extract | `penguins_etl/extract.py` | Reads the CSV as text, treats `NA`/blank as missing, checks the 8 required columns. |
| Transform | `penguins_etl/transform.py` | 1. Converts measurements from text to numbers. 2. Rejects rows whose body mass is missing, non-numeric, or not positive. 3. Adds `body_mass_kg`. 4. Averages body mass by species and island. |
| Load | `penguins_etl/load.py` | Writes `summary_by_species_island.csv`. If `MONGODB_URI` is set, replaces the MongoDB collection with the summary rows. |
| Pipeline | `penguins_etl/pipeline.py` | Runs extract → transform → load and prints run metrics. |

## Data source

[Palmer Penguins](https://allisonhorst.github.io/palmerpenguins/) (`penguins.csv`):
344 penguins with species, island, bill, flipper, body mass, sex, and year.
A fixed copy is included at `data/penguins.csv`, so no account or internet
access is needed.

## Build, run, and test

Run these commands from the repository root. Only Docker is required.

**Build the image**
```bash
docker build -t penguins-etl:1.0.0 .
```

**Run the complete pipeline on the sample data**
```bash
docker run --rm -v "$(pwd)/output:/app/output" penguins-etl:1.0.0
```

**Run all automated tests inside the container**
```bash
docker run --rm penguins-etl:1.0.0 pytest -v
```

## Run the published image without building (GitHub Container Registry)

```bash
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/connerelling/penguins-etl:1.0.0
```

## Configuration (optional MongoDB load)

Credentials are read from environment variables. Without `MONGODB_URI`, the
MongoDB load is skipped and only the CSV is written.

```bash
cp .env.example .env    # then put your Atlas connection string in .env
docker run --rm --env-file .env -v "$(pwd)/output:/app/output" penguins-etl:1.0.0
```

| Variable | Default | Purpose |
|---|---|---|
| `MONGODB_URI` | not set (skip DB load) | MongoDB Atlas connection string |
| `MONGODB_DB` | `penguins_etl` | Database name |
| `MONGODB_COLLECTION` | `species_island_summary` | Collection name |

`.env` is listed in `.gitignore` and is never committed.

## Output

The pipeline writes `/app/output/summary_by_species_island.csv` inside the
container. Because `./output` on the host is mounted there, the file is saved
to **`output/summary_by_species_island.csv`** on your machine and remains after
the container exits. An example is in
[`expected_output/summary_by_species_island.csv`](expected_output/summary_by_species_island.csv):

| species | island | avg_body_mass_kg |
|---|---|---|
| Adelie | Biscoe | 3.71 |
| Adelie | Dream | 3.688 |
| Adelie | Torgersen | 3.706 |
| Chinstrap | Dream | 3.733 |
| Gentoo | Biscoe | 5.076 |

Example run metrics printed to the terminal:
```
Run metrics
  records_read: 344
  records_rejected: 2
  records_written: 5
  output_file: output/summary_by_species_island.csv
  mongodb_documents_written: 5
  elapsed_seconds: 0.46
```

## Tests

`tests/test_pipeline.py` uses the fixed 5-row file `tests/sample.csv`
(3 valid rows, 1 row with `NA` body mass, 1 row with body mass `abc`) and
compares results with `tests/expected_summary.csv`.

| Required case | Test |
|---|---|
| Extraction | `test_extraction_returns_5_records_with_expected_fields` |
| Transformation | `test_transformation_converts_grams_to_kg_and_averages` |
| Invalid or missing data | `test_missing_and_invalid_body_mass_rows_are_rejected` |
| Loading | `test_loading_saves_expected_fields_and_values` |
| Complete pipeline | `test_complete_pipeline_produces_expected_output` |

pytest reports each test as PASSED or FAILED and returns a non-zero exit
status if any test fails.

## Credits and license

- Data: Horst AM, Hill AP, Gorman KB (2020). *palmerpenguins: Palmer
  Archipelago (Antarctica) penguin data.* https://allisonhorst.github.io/palmerpenguins/
  (CC0). Data collected by Dr. Kristen Gorman and the Palmer Station LTER.
- Libraries: pandas, pymongo, pytest.
- Code: © 2026 Conner Elling, [MIT License](LICENSE).

## Extra credit evidence

- **GHCR image** `ghcr.io/connerelling/penguins-etl:1.0.0` (public): [package page](evidence/ghcr_package.png)
- **Run from GHCR without building, and MongoDB load:** [terminal output](evidence/terminal_runs.png) shows the published image pulling and running, then a run with `--env-file .env` writing 5 documents
- **MongoDB Atlas:** [the 5 documents in penguins_etl.species_island_summary](evidence/mongodb_atlas.png); credentials are read from environment variables (template in `.env.example`)
- **Run metrics:** records read, rejected, and written, plus elapsed time, printed on every run (see Output above)
