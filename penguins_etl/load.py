"""Load stage: save results to a CSV file and (optionally) MongoDB."""

from pathlib import Path

from pymongo import MongoClient


def load_csv(df, output_dir, filename="summary_by_species_island.csv"):
    """Write df to output_dir/filename (creating the folder if needed).

    Returns the path of the saved file.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / filename
    df.to_csv(path, index=False)
    return path


def load_mongodb(df, uri, database, collection):
    """Replace the documents in a MongoDB collection with the rows of df.

    Old documents are deleted first, so re-running doesn't create duplicates.
    Returns the number of documents inserted.
    """
    client = MongoClient(uri)
    try:
        coll = client[database][collection]
        coll.delete_many({})
        coll.insert_many(df.to_dict("records"))
    finally:
        client.close()
    return len(df)