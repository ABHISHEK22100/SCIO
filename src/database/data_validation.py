import pandas as pd

from pathlib import Path
import pyarrow.parquet as pq

import logging
from sqlalchemy import inspect, text

from database.connection import get_engine


# ==========================================
# 1. LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# 2. DATABASE TABLE CONFIGURATION
# ==========================================



# ==========================================
# PROCESSED DATASET CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = (
    PROJECT_ROOT / "data" / "processed" / "olist"
)

TABLE_FILES = {
    "customers": "customers.parquet",
    "orders": "orders.parquet",
    "products": "products.parquet",
    "sellers": "sellers.parquet",
    "category_translation": "category_translation.parquet",
    "order_items": "order_items.parquet",
    "payments": "payments.parquet",
    "reviews": "reviews.parquet",
}

# ==========================================
# PRIMARY KEY CONFIGURATION
# ==========================================

PRIMARY_KEYS = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "category_translation": ["product_category_name"],
    "order_items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id", "order_id"],
}


# ==========================================
# FOREIGN KEY CONFIGURATION
# ==========================================

FOREIGN_KEYS = {
    "orders": {
        "customer_id": ("customers", "customer_id")
    },

    "order_items": {
        "order_id": ("orders", "order_id"),
        "product_id": ("products", "product_id"),
        "seller_id": ("sellers", "seller_id")
    },

    "payments": {
        "order_id": ("orders", "order_id")
    },

    "reviews": {
        "order_id": ("orders", "order_id")
    }
}



# ==========================================
# DATE COLUMN CONFIGURATION
# ==========================================

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],

    "order_items": [
        "shipping_limit_date"
    ],

    "reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ]
}

EXPECTED_TABLES = [
    "customers",
    "orders",
    "products",
    "sellers",
    "category_translation",
    "order_items",
    "payments",
    "reviews"
]


# ==========================================
# 3. DATABASE CONNECTION CHECK
# ==========================================

def check_database_connection():

    engine = get_engine()

    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar()

        logger.info("Database connection successful.")
        logger.info("Connected database: %s", database_name)

        return database_name

    except Exception:
        logger.exception("Database connection failed.")
        raise

    finally:
        engine.dispose()


# ==========================================
# 4. TABLE EXISTENCE CHECK
# ==========================================

def check_table_existence():

    engine = get_engine()

    try:
        inspector = inspect(engine)

        existing_tables = inspector.get_table_names()

        results = []

        for table in EXPECTED_TABLES:

            status = (
                "PASS"
                if table in existing_tables
                else "FAIL"
            )

            results.append({
                "table_name": table,
                "status": status
            })

            logger.info(
                "Table: %s | Status: %s",
                table,
                status
            )

        return results

    finally:
        engine.dispose()


# ==========================================
# 5. ROW COUNT RECONCILIATION
# ==========================================

def check_row_counts():

    engine = get_engine()
    results = []

    try:
        with engine.connect() as connection:

            for table_name, file_name in TABLE_FILES.items():

                file_path = PROCESSED_DIR / file_name

                if not file_path.is_file():
                    raise FileNotFoundError(
                        f"Parquet file not found: {file_path}"
                    )

                parquet_file = pq.ParquetFile(file_path)

                parquet_rows = parquet_file.metadata.num_rows

                postgres_rows = connection.execute(
                    text(
                        f'SELECT COUNT(*) FROM public."{table_name}"'
                    )
                ).scalar_one()

                status = (
                    "PASS"
                    if parquet_rows == postgres_rows
                    else "FAIL"
                )

                results.append({
                    "table_name": table_name,
                    "parquet_rows": parquet_rows,
                    "postgres_rows": postgres_rows,
                    "status": status
                })

                logger.info(
                    "Table: %s | Parquet: %s | PostgreSQL: %s | Status: %s",
                    table_name,
                    parquet_rows,
                    postgres_rows,
                    status
                )

        return results

    finally:
        engine.dispose()


# ==========================================
# 6. MISSING VALUE VALIDATION
# ==========================================

def check_missing_values():

    engine = get_engine()
    results = []

    try:
        with engine.connect() as connection:

            for table_name, file_name in TABLE_FILES.items():

                file_path = PROCESSED_DIR / file_name

                if not file_path.is_file():
                    raise FileNotFoundError(
                        f"Parquet file not found: {file_path}"
                    )

                # Read Parquet data
                df = pd.read_parquet(file_path)

                # Get PostgreSQL column names
                inspector = inspect(engine)
                columns = [
                    column["name"]
                    for column in inspector.get_columns(
                        table_name,
                        schema="public"
                    )
                ]

                for column in columns:

                    # Missing values in Parquet
                    parquet_missing = int(
                        df[column].isna().sum()
                    )

                    # Missing values in PostgreSQL
                    query = text(
                        f'''
                        SELECT COUNT(*)
                        FROM public."{table_name}"
                        WHERE "{column}" IS NULL
                        '''
                    )

                    postgres_missing = connection.execute(
                        query
                    ).scalar_one()

                    status = (
                        "PASS"
                        if parquet_missing == postgres_missing
                        else "FAIL"
                    )

                    review = (
                        "REVIEW"
                        if parquet_missing > 0
                        else "CLEAN"
                    )

                    results.append({
                        "table_name": table_name,
                        "column_name": column,
                        "parquet_missing": parquet_missing,
                        "postgres_missing": postgres_missing,
                        "status": status,
                        "review": review
                    })

                    logger.info(
                        "%s.%s | Parquet: %s | PostgreSQL: %s | %s | %s",
                        table_name,
                        column,
                        parquet_missing,
                        postgres_missing,
                        status,
                        review
                    )

        return results

    finally:
        engine.dispose()

# ==========================================
# 7. PRIMARY KEY DUPLICATE VALIDATION
# ==========================================

def check_primary_key_duplicates():

    engine = get_engine()
    results = []

    try:
        with engine.connect() as connection:

            for table_name, pk_columns in PRIMARY_KEYS.items():

                file_name = TABLE_FILES[table_name]
                file_path = PROCESSED_DIR / file_name

                if not file_path.is_file():
                    raise FileNotFoundError(
                        f"Parquet file not found: {file_path}"
                    )

                df = pd.read_parquet(
                    file_path,
                    columns=pk_columns
                )

                # Check null values in primary keys
                null_pk_rows = int(
                    df[pk_columns].isna().any(axis=1).sum()
                )

                # Check duplicate primary key combinations
                parquet_duplicates = int(
                    df.duplicated(
                        subset=pk_columns,
                        keep=False
                    ).sum()
                )

                # PostgreSQL duplicate check
                pk_expression = ", ".join(
                    f'"{column}"' for column in pk_columns
                )

                query = text(
                    f'''
                    SELECT COUNT(*)
                    FROM (
                        SELECT {pk_expression}
                        FROM public."{table_name}"
                        GROUP BY {pk_expression}
                        HAVING COUNT(*) > 1
                    ) AS duplicate_keys
                    '''
                )

                postgres_duplicates = connection.execute(
                    query
                ).scalar_one()

                status = (
                    "PASS"
                    if (
                        null_pk_rows == 0
                        and parquet_duplicates == 0
                        and postgres_duplicates == 0
                    )
                    else "FAIL"
                )

                results.append({
                    "table_name": table_name,
                    "primary_key": ", ".join(pk_columns),
                    "null_pk_rows": null_pk_rows,
                    "parquet_duplicate_rows": parquet_duplicates,
                    "postgres_duplicate_keys": postgres_duplicates,
                    "status": status
                })

                logger.info(
                    "%s | Null PK rows: %s | Parquet duplicates: %s | "
                    "PostgreSQL duplicates: %s | Status: %s",
                    table_name,
                    null_pk_rows,
                    parquet_duplicates,
                    postgres_duplicates,
                    status
                )

        return results

    finally:
        engine.dispose()

def check_foreign_key_integrity():

    engine = get_engine()

    try:
        results = []

        with engine.connect() as connection:

            for child_table, foreign_keys in FOREIGN_KEYS.items():

                for fk_column, (parent_table, parent_column) in foreign_keys.items():

                    query = text(f"""
                        SELECT COUNT(*)
                        FROM {child_table} AS child
                        WHERE child.{fk_column} IS NOT NULL
                        AND NOT EXISTS (
                            SELECT 1
                            FROM {parent_table} AS parent
                            WHERE parent.{parent_column} = child.{fk_column}
                        )
                    """)

                    orphan_count = connection.execute(query).scalar()

                    status = "PASS" if orphan_count == 0 else "FAIL"

                    results.append({
                        "child_table": child_table,
                        "foreign_key": fk_column,
                        "parent_table": parent_table,
                        "parent_key": parent_column,
                        "orphan_rows": orphan_count,
                        "status": status
                    })

                    logger.info(
                        "%s.%s -> %s.%s | Orphan rows: %s | Status: %s",
                        child_table,
                        fk_column,
                        parent_table,
                        parent_column,
                        orphan_count,
                        status
                    )

        return results

    except Exception:
        logger.exception("Foreign key integrity validation failed.")
        raise

    finally:
        engine.dispose()


# ==========================================
# 8. DATE RANGE VALIDATION
# ==========================================

def check_date_range():

    engine = get_engine()
    results = []

    try:
        with engine.connect() as connection:

            for table_name, date_columns in DATE_COLUMNS.items():

                file_name = TABLE_FILES[table_name]
                file_path = PROCESSED_DIR / file_name

                if not file_path.is_file():
                    raise FileNotFoundError(
                        f"Parquet file not found: {file_path}"
                    )

                # Read Parquet data
                df = pd.read_parquet(file_path)

                for column in date_columns:

                    # ----------------------------------
                    # 1. PARQUET DATE VALIDATION
                    # ----------------------------------

                    parquet_dates = pd.to_datetime(
                        df[column],
                        errors="coerce"
                    )

                    # Original missing values
                    parquet_missing = int(
                        df[column].isna().sum()
                    )

                    # Invalid date values
                    parquet_invalid = int(
                        (
                            df[column].notna()
                            & parquet_dates.isna()
                        ).sum()
                    )

                    # Minimum and maximum dates
                    parquet_min = parquet_dates.min()
                    parquet_max = parquet_dates.max()

                    # ----------------------------------
                    # 2. POSTGRESQL DATE VALIDATION
                    # ----------------------------------

                    query = text(f"""
                        SELECT
                            MIN("{column}") AS min_date,
                            MAX("{column}") AS max_date,
                            COUNT(*) FILTER (
                                WHERE "{column}" IS NULL
                            ) AS missing_count
                        FROM public."{table_name}"
                    """)

                    db_result = (
                        connection.execute(query)
                        .mappings()
                        .one()
                    )

                    postgres_min = db_result["min_date"]
                    postgres_max = db_result["max_date"]

                    postgres_missing = int(
                        db_result["missing_count"]
                    )

                    # ----------------------------------
                    # 3. NORMALIZE DATE VALUES
                    # ----------------------------------

                    parquet_min = (
                        pd.Timestamp(parquet_min)
                        if pd.notna(parquet_min)
                        else None
                    )

                    parquet_max = (
                        pd.Timestamp(parquet_max)
                        if pd.notna(parquet_max)
                        else None
                    )

                    postgres_min = (
                        pd.Timestamp(postgres_min)
                        if postgres_min is not None
                        else None
                    )

                    postgres_max = (
                        pd.Timestamp(postgres_max)
                        if postgres_max is not None
                        else None
                    )

                    # ----------------------------------
                    # 4. COMPARE VALIDATION RESULTS
                    # ----------------------------------

                    min_match = (
                        parquet_min == postgres_min
                    )

                    max_match = (
                        parquet_max == postgres_max
                    )

                    missing_match = (
                        parquet_missing == postgres_missing
                    )

                    # ----------------------------------
                    # 5. FINAL VALIDATION STATUS
                    # ----------------------------------

                    status = (
                        "PASS"
                        if (
                            min_match
                            and max_match
                            and missing_match
                            and parquet_invalid == 0
                        )
                        else "FAIL"
                    )

                    # ----------------------------------
                    # 6. STORE VALIDATION RESULTS
                    # ----------------------------------

                    results.append({
                        "table_name": table_name,
                        "column_name": column,

                        "parquet_min_date": parquet_min,
                        "postgres_min_date": postgres_min,

                        "parquet_max_date": parquet_max,
                        "postgres_max_date": postgres_max,

                        "parquet_missing": parquet_missing,
                        "parquet_invalid_dates": parquet_invalid,
                        "postgres_missing": postgres_missing,

                        "min_match": min_match,
                        "max_match": max_match,
                        "missing_match": missing_match,

                        "status": status
                    })

                    # ----------------------------------
                    # 7. LOG VALIDATION RESULTS
                    # ----------------------------------

                    logger.info(
                        "%s.%s | Min: %s | Max: %s | "
                        "Missing: %s | Invalid: %s | Status: %s",

                        table_name,
                        column,
                        min_match,
                        max_match,
                        missing_match,
                        parquet_invalid,
                        status
                    )

        return results

    except Exception:
        logger.exception(
            "Date range validation failed."
        )
        raise

    finally:
        engine.dispose()


def check_data_types():
    """
    Validate Parquet column data types against PostgreSQL column types.

    Checks:
    1. String compatibility and maximum length.
    2. Integer compatibility and value range.
    3. Numeric precision and scale.
    4. Datetime compatibility.
    5. String-to-timestamp parsing.
    """

    from decimal import Decimal, InvalidOperation

    engine = get_engine()
    results = []

    INTEGER_MIN = -(2**31)
    INTEGER_MAX = (2**31) - 1

    try:
        inspector = inspect(engine)

        for table_name, file_name in TABLE_FILES.items():

            file_path = PROCESSED_DIR / file_name

            if not file_path.is_file():
                raise FileNotFoundError(
                    f"Parquet file not found: {file_path}"
                )

            df = pd.read_parquet(file_path)

            db_columns = inspector.get_columns(
                table_name,
                schema="public"
            )

            db_column_map = {
                column["name"]: column["type"]
                for column in db_columns
            }

            for column_name in df.columns:

                if column_name not in db_column_map:
                    results.append({
                        "table_name": table_name,
                        "column_name": column_name,
                        "parquet_dtype": str(df[column_name].dtype),
                        "postgres_dtype": "NOT FOUND",
                        "compatibility": "Column missing",
                        "status": "FAIL"
                    })
                    continue

                series = df[column_name]
                parquet_dtype = series.dtype
                postgres_type = db_column_map[column_name]

                postgres_dtype = str(postgres_type).upper()
                postgres_type_name = type(postgres_type).__name__.upper()

                non_null = series.dropna()

                compatibility = ""
                status = "REVIEW"
                details = ""

                # ---------------------------------
                # 1. STRING VALIDATION
                # ---------------------------------

                if postgres_type_name in {
                    "VARCHAR", "CHAR", "TEXT"
                }:

                    if (
                        pd.api.types.is_object_dtype(parquet_dtype)
                        or pd.api.types.is_string_dtype(parquet_dtype)
                    ):

                        non_string_count = int(
                            non_null.map(
                                lambda value: not isinstance(value, str)
                            ).sum()
                        )

                        if non_string_count > 0:

                            compatibility = "String type mismatch"
                            status = "FAIL"
                            details = (
                                f"{non_string_count} non-string values found"
                            )

                        else:

                            max_length = (
                                int(non_null.str.len().max())
                                if len(non_null) > 0
                                else 0
                            )

                            postgres_length = getattr(
                                postgres_type, "length", None
                            )

                            if (
                                postgres_length is not None
                                and max_length > postgres_length
                            ):

                                compatibility = "String length exceeded"
                                status = "FAIL"
                                details = (
                                    f"Maximum length: {max_length}, "
                                    f"PostgreSQL limit: {postgres_length}"
                                )

                            else:

                                compatibility = "String compatible"
                                status = "PASS"
                                details = (
                                    f"Maximum string length: {max_length}"
                                )

                    else:

                        compatibility = "Unexpected Parquet dtype"
                        status = "FAIL"
                        details = "Expected string values"

                # ---------------------------------
                # 2. INTEGER VALIDATION
                # ---------------------------------

                elif postgres_type_name in {
                    "INTEGER", "SMALLINTEGER", "BIGINTEGER"
                }:

                    if pd.api.types.is_integer_dtype(parquet_dtype):

                        if len(non_null) > 0:

                            min_value = int(non_null.min())
                            max_value = int(non_null.max())

                            if postgres_type_name == "SMALLINTEGER":
                                lower_limit = -(2**15)
                                upper_limit = (2**15) - 1

                            elif postgres_type_name == "BIGINTEGER":
                                lower_limit = -(2**63)
                                upper_limit = (2**63) - 1

                            else:
                                lower_limit = INTEGER_MIN
                                upper_limit = INTEGER_MAX

                            if (
                                min_value < lower_limit
                                or max_value > upper_limit
                            ):

                                compatibility = "Integer range exceeded"
                                status = "FAIL"

                            else:

                                compatibility = "Integer compatible"
                                status = "PASS"

                            details = (
                                f"Min: {min_value}, Max: {max_value}"
                            )

                        else:

                            compatibility = "Integer compatible"
                            status = "PASS"
                            details = "Column contains only NULL values"

                    else:

                        compatibility = "Integer type mismatch"
                        status = "FAIL"
                        details = "Expected integer dtype"

                # ---------------------------------
                # 3. NUMERIC VALIDATION
                # ---------------------------------

                elif postgres_type_name in {
                    "NUMERIC", "DECIMAL"
                }:

                    if pd.api.types.is_numeric_dtype(parquet_dtype):

                        precision = getattr(
                            postgres_type, "precision", None
                        )

                        scale = getattr(
                            postgres_type, "scale", None
                        )

                        invalid_values = 0
                        max_absolute_value = Decimal("0")

                        for value in non_null:

                            try:
                                decimal_value = Decimal(str(value))

                                if not decimal_value.is_finite():
                                    invalid_values += 1
                                    continue

                                max_absolute_value = max(
                                    max_absolute_value,
                                    abs(decimal_value)
                                )

                                if precision is not None and scale is not None:

                                    max_integer_digits = precision - scale

                                    if abs(decimal_value) >= (
                                        Decimal(10) ** max_integer_digits
                                    ):
                                        invalid_values += 1
                                        continue

                                    quantized_value = decimal_value.quantize(
                                        Decimal(1).scaleb(-scale)
                                    )

                                    if decimal_value != quantized_value:
                                        invalid_values += 1

                            except (
                                InvalidOperation,
                                ValueError,
                                TypeError
                            ):
                                invalid_values += 1

                        if invalid_values > 0:

                            compatibility = "Numeric precision/scale issue"
                            status = "FAIL"

                        else:

                            compatibility = "Numeric compatible"
                            status = "PASS"

                        details = (
                            f"Invalid numeric values: {invalid_values}; "
                            f"Maximum absolute value: {max_absolute_value}"
                        )

                    else:

                        compatibility = "Numeric type mismatch"
                        status = "FAIL"
                        details = "Expected numeric dtype"

                # ---------------------------------
                # 4. DATETIME VALIDATION
                # ---------------------------------

                elif postgres_type_name in {
                    "TIMESTAMP", "DATETIME"
                }:

                    if pd.api.types.is_datetime64_any_dtype(parquet_dtype):

                        compatibility = "Datetime compatible"
                        status = "PASS"
                        details = "Parquet datetime dtype"

                    elif (
                        pd.api.types.is_object_dtype(parquet_dtype)
                        or pd.api.types.is_string_dtype(parquet_dtype)
                    ):

                        parsed_dates = pd.to_datetime(
                            series,
                            errors="coerce"
                        )

                        invalid_dates = int(
                            (
                                series.notna()
                                & parsed_dates.isna()
                            ).sum()
                        )

                        if invalid_dates == 0:

                            compatibility = (
                                "String-to-timestamp compatible"
                            )
                            status = "PASS"

                        else:

                            compatibility = "Invalid timestamp values"
                            status = "FAIL"

                        details = (
                            f"Invalid dates: {invalid_dates}"
                        )

                    else:

                        compatibility = "Datetime type mismatch"
                        status = "FAIL"
                        details = "Expected datetime or parseable string"

                # ---------------------------------
                # 5. UNSUPPORTED TYPE
                # ---------------------------------

                else:

                    compatibility = "Type not explicitly validated"
                    status = "REVIEW"
                    details = (
                        f"Parquet: {parquet_dtype}; "
                        f"PostgreSQL: {postgres_dtype}"
                    )

                results.append({

                    "table_name": table_name,
                    "column_name": column_name,
                    "parquet_dtype": str(parquet_dtype),
                    "postgres_dtype": postgres_dtype,
                    "compatibility": compatibility,
                    "details": details,
                    "status": status

                })

        return results

    except Exception:

        logger.exception("Data type validation failed.")
        raise

    finally:

        engine.dispose()