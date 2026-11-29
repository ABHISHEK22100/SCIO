# 09 — PostgreSQL Integration

## 1. Objective

Integrate the SCIO data engineering workflow with PostgreSQL to provide structured, persistent and queryable storage for the Olist dataset.

SQLAlchemy is used for database connectivity, while Pandas and PyArrow support efficient Parquet-to-PostgreSQL data loading.

## 2. Technology Stack

- PostgreSQL 18 — Relational database
- SQLAlchemy — Database connectivity and engine management
- psycopg2-binary — PostgreSQL driver
- Pandas — Data handling
- PyArrow — Chunk-based Parquet reading
- python-dotenv — Environment variable management
- Python 3.11 — Runtime environment

## 3. Database Configuration

Database name: `scio_db`
Database user: `postgres`
Database host: `localhost`
Database port: `5432`

The database connection string is stored in the `.env` file using the `SCIO_DATABASE_URL` environment variable.

Sensitive credentials are excluded from version control through `.gitignore`.

## 4. Project Structure

```text
SCIO/
├── configs/
├── data/
│   └── processed/
│       └── olist/
├── docs/
│   └── 09_POSTGRESQL_INTEGRATION.md
├── sql/
│   └── 01_olist_schema.sql
└── src/
    └── database/
        ├── connection.py
        ├── schema_compatibility.py
        └── data_loader.py
```

## 5. Database Connection Module

File: `src/database/connection.py`

The connection module uses SQLAlchemy to create and return a reusable PostgreSQL engine.

Key responsibilities:

- Load environment variables.
- Retrieve the database connection URL.
- Validate that the connection URL is configured.
- Create a SQLAlchemy engine.
- Enable connection health checks using `pool_pre_ping=True`.

Connection testing was successful.

## 6. Database Schema

File: `sql/01_olist_schema.sql`

The Olist relational schema contains eight tables:

1. category_translation
2. customers
3. products
4. sellers
5. orders
6. order_items
7. payments
8. reviews

Primary keys and indexes were created to support relational integrity and query performance.

Schema compatibility was checked using the `schema_compatibility.py` module.

All eight tables passed the source-to-destination column compatibility check.

## 7. Parquet-to-PostgreSQL Data Loading

File: `src/database/data_loader.py`

The data loader transfers processed Parquet datasets into their corresponding PostgreSQL tables.

### Loading Strategy

- Read Parquet files from `data/processed/olist/`.
- Process records in batches of 5,000 rows.
- Insert records using Pandas `to_sql()`.
- Use append mode to preserve the existing table schema.
- Check whether the destination table already contains records.
- Stop loading if records already exist, preventing accidental duplicate insertion.
- Compare source, loaded and destination row counts.

### Error Handling

The loader checks:

- Source Parquet file existence.
- Destination table existence.
- Existing destination records.
- Source and destination row-count consistency.

Database transactions ensure that an unsuccessful loading operation does not leave a partially committed batch sequence.

## 8. Data Loading Results

All eight Olist tables were successfully loaded and verified.

| PostgreSQL Table | Source Rows | Loaded Rows |
|---|---:|---:|
| category_translation | 71 | 71 |
| customers | 99,441 | 99,441 |
| products | 32,951 | 32,951 |
| sellers | 3,095 | 3,095 |
| orders | 99,441 | 99,441 |
| order_items | 112,650 | 112,650 |
| payments | 103,886 | 103,886 |
| reviews | 99,224 | 99,224 |

**Total records loaded: 550,759**

Result: All eight tables passed row-count validation.

## 9. Database Verification

Database verification was performed using pgAdmin 4.

The following checks were performed:

- Confirmed that all eight tables exist.
- Retrieved table record counts.
- Inspected primary key and index definitions.
- Verified source and destination row counts.
- Confirmed schema compatibility.

The PostgreSQL database successfully contains all eight Olist tables.

## 10. Engineering Considerations

1. Raw and processed Parquet files remain separate from the database.
2. Database credentials are stored outside source code.
3. Chunk-based loading reduces peak memory consumption.
4. Existing records are protected against accidental duplicate loading.
5. Source-to-destination row counts are checked after loading.
6. Relational tables retain their original table-level structure.

## 11. Current Status

| Component | Status |
|---|---|
| PostgreSQL installation | COMPLETED |
| Database creation | COMPLETED |
| Python environment setup | COMPLETED |
| SQLAlchemy integration | COMPLETED |
| PostgreSQL driver setup | COMPLETED |
| Connection module | VALIDATED |
| Database schema creation | COMPLETED |
| Schema compatibility check | VALIDATED |
| Olist data loading | VALIDATED |
| Row-count verification | VALIDATED |

**DE-09 PostgreSQL Integration: VALIDATED**

Note: Row-count and schema compatibility checks establish successful data loading and structural compatibility. They do not independently prove every business relationship or data value is correct.
