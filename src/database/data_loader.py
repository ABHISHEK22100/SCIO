from pathlib import Path

import pyarrow.parquet as pq
from sqlalchemy import inspect, text

from database.connection import get_engine


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "olist"

# Tables arranged in foreign-key dependency order
TABLES = [
    "category_translation",
    "customers",
    "products",
    "sellers",
    "orders",
    "order_items",
    "payments",
    "reviews",
]

CHUNK_SIZE = 5000


def load_table(table_name: str) -> None:
    """
    Load one processed Parquet file into its PostgreSQL table.

    Features:
    - Validates table name and file existence.
    - Checks whether the destination table exists.
    - Prevents accidental duplicate loading.
    - Loads data in memory-efficient batches.
    - Validates source and destination row counts.
    - Rolls back the current table transaction if loading fails.
    """

    # Validate requested table
    if table_name not in TABLES:
        raise ValueError(f"Unsupported table: {table_name}")

    # Locate source Parquet file
    file_path = PROCESSED_DIR / f"{table_name}.parquet"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Parquet file not found: {file_path}"
        )

    engine = get_engine()

    try:
        # Check destination table
        inspector = inspect(engine)

        if not inspector.has_table(table_name, schema="public"):
            raise ValueError(
                f"PostgreSQL table does not exist: {table_name}"
            )

        # Read Parquet metadata without loading the full dataset
        parquet_file = pq.ParquetFile(file_path)
        source_rows = parquet_file.metadata.num_rows

        with engine.begin() as connection:

            # Prevent accidental duplicate loading
            existing_rows = connection.execute(
                text(
                    f'SELECT COUNT(*) FROM public."{table_name}"'
                )
            ).scalar_one()

            if existing_rows > 0:
                raise ValueError(
                    f"{table_name} already contains "
                    f"{existing_rows} rows. Loading stopped."
                )

            loaded_rows = 0

            # Process Parquet data in batches
            for batch in parquet_file.iter_batches(
                batch_size=CHUNK_SIZE
            ):
                chunk = batch.to_pandas()

                chunk.to_sql(
                    name=table_name,
                    con=connection,
                    schema="public",
                    if_exists="append",
                    index=False
                )

                loaded_rows += len(chunk)

            # Validate destination row count
            destination_rows = connection.execute(
                text(
                    f'SELECT COUNT(*) FROM public."{table_name}"'
                )
            ).scalar_one()

            if (
                loaded_rows != source_rows
                or destination_rows != source_rows
            ):
                raise ValueError(
                    f"Row count mismatch for {table_name}. "
                    f"Source={source_rows}, "
                    f"Loaded={loaded_rows}, "
                    f"Destination={destination_rows}"
                )

        # Success message after transaction commits
        print(
            f"PASS | {table_name} | "
            f"Source: {source_rows} | "
            f"PostgreSQL: {destination_rows}"
        )

    finally:
        engine.dispose()


if __name__ == "__main__":
    load_table("category_translation")