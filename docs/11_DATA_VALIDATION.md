# DE-11: Data Validation

## 1. Objective

The objective of this phase is to verify the quality, consistency, and integrity of data across the SCIO data engineering system.

This phase ensures that processed datasets and PostgreSQL tables satisfy defined data validation rules.

## 2. Scope

The following validation checks will be performed:

1. Schema validation
2. Missing value assessment
3. Duplicate record detection
4. Primary key uniqueness
5. Foreign key integrity
6. Data type validation
7. Row count reconciliation
8. Date range validation
9. PostgreSQL and Parquet consistency
10. Pipeline output verification

## 3. Validation Approach

Validation will be performed using Python, Pandas, SQLAlchemy, and PostgreSQL.

Each validation check will produce measurable results and a corresponding status.

Possible statuses:

- PASS: Validation condition satisfied.
- REVIEW: Requires manual investigation.
- FAIL: Validation condition not satisfied.

## 4. Existing Validation Evidence

The PostgreSQL schema compatibility check has already been executed.

| Metric | Result |
|---|---:|
| Total tables checked | 8 |
| Passed | 8 |
| Review required | 0 |
| Failed | 0 |

The check confirms that source and destination table columns match.

Note: This check does not independently establish primary key, foreign key, or row-level data integrity.

## 5. Pending Validation Activities

The following activities remain to be implemented and verified:

- Missing value validation
- Duplicate record validation
- Primary key validation
- Foreign key validation
- Data type validation
- Row count reconciliation
- Date range validation
- PostgreSQL and Parquet consistency
- Pipeline output validation

## 6. Validation Reports

Validation results will be stored in the `reports/` directory.

Planned report:

`reports/final_data_validation_report.csv`

## 7. Conclusion

DE-11 will be considered complete after the required validation checks have been implemented, executed, reviewed, and documented.

**Status: IN PROGRESS**