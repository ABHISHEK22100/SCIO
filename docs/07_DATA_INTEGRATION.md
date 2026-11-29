# DE-07: Data Integration

## 1. Objective

Integrate related datasets using valid business relationships,
appropriate join keys and cardinality validation.

## 2. Olist Integration

### Category Translation Integration

- Left dataset: order_item_base
- Right dataset: category_translation
- Join key: product_category_name
- Join type: Left Join
- Cardinality: Many-to-One
- Duplicate translation keys: 0

### Integration Results

| Metric | Result |
|---|---:|
| Original rows | 112,650 |
| Integrated rows | 112,650 |
| Matched rows | 111,023 |
| Unmatched rows | 1,627 |
| Final columns | 39 |
| Duplicate composite keys | 0 |

### Unmatched Categories

| Category | Records |
|---|---:|
| Missing category | 1,603 |
| portateis_cozinha_e_preparadores_de_alimentos | 15 |
| pc_gamer | 9 |

Unmatched records were preserved. No records were deleted
or manually imputed.

### Output Artifact

`data/processed/olist/order_item_integrated.parquet`

Shape: 112,650 rows x 39 columns.

### Persistence Validation

- Dataset successfully reloaded from Parquet.
- Row count preserved.
- Duplicate composite keys: 0.
- English category column exists.
- Temporary merge indicator removed.

Status: VALIDATED

## 3. Other Dataset Integration Strategy

### Store Item Demand

Train and test datasets remain separate.
Their chronological separation is preserved.

### Inventory

Inventory records remain in their original consolidated
dataset. No artificial joins were introduced.

### Automotive

The 12 relational tables remain separate.
Relationships are validated using their relevant keys.
No unnecessary giant join was introduced.

## 4. Engineering Principles

- Preserve original raw and interim datasets.
- Use valid business relationships for joins.
- Validate join cardinality.
- Prevent unintended row multiplication.
- Preserve unmatched records.
- Keep independent datasets separate where no
  valid relationship exists.
- Persist integrated outputs in Parquet format.

## 5. Current Status

| Dataset | Integration Status |
|---|---|
| Olist | VALIDATED |
| Store Item Demand | VALIDATED |
| Inventory | VALIDATED |
| Automotive | VALIDATED |

### Final Artifact Audit

- Olist: 14 Parquet files available.
- Store Item Demand: 2 Parquet files available.
- Inventory: 1 Parquet file available.
- Automotive: 12 Parquet files available.
- Total: 29 processed Parquet files.

All expected processed artifacts are present.

DE-07: DATA INTEGRATION — VALIDATED.