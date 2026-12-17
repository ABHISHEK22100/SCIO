# DE/FE — Automotive Supply Chain Feature Engineering

## 1. Objective

Develop BOM-based Product Intelligence features to support material requirement analysis, production planning and supply chain optimization.

## 2. Source Datasets

Location: `data/processed/automotive/`

| Dataset | Records |
|---|---:|
| BOM | 87,059 |
| Products | 28,049 |
| Demands | 28,000 |

## 3. Data Validation

| Validation | Result |
|---|---:|
| Master Products | 28,049 |
| Demand Products | 28,000 |
| BOM Components | 49 |
| Demand Products Missing in Master | 0 |
| BOM Mother Products in Master | 28,049 |
| BOM Child Components in Master | 49 |
| Duplicate Demand Keys | 0 |
| Duplicate Product IDs | 0 |

Product IDs were standardized to string format for referential integrity validation.

## 4. Product Role Analysis

Two distinct product roles were identified:

| Product Role | Count |
|---|---:|
| Finished / Demand Products | 28,000 |
| BOM Components | 49 |
| Total | 28,049 |

No product simultaneously belongs to both categories in the supplied dataset.

### Product Feature Grain

The final feature dataset contains one record per unique product.

- Finished / Demand Products: 28,000
- BOM Components: 49
- Total unique products: 28,049

Product roles were validated to ensure that no product was simultaneously classified as a demand product and a BOM component in the supplied dataset.

## 5. Engineered Features

### BOM Parent Features

**component_count**

Number of unique child components required by a parent product.

**total_input_quantity**

Sum of individual input quantities associated with the parent product.

### BOM Component Features

**used_in_product_count**

Number of unique parent products using a component.

**total_component_input_quantity**

Aggregated input quantity across parent products using the component.

### BOM Aggregation Logic

BOM features were generated using product-level aggregations:

- component_count: Count of unique child components grouped by parent product.
- total_input_quantity: Sum of individual component input quantities grouped by parent product.
- used_in_product_count: Count of unique parent products grouped by child component.
- total_component_input_quantity: Sum of component input quantities grouped by child component across parent products.

These aggregations describe the structural relationships between parent products and their components.

### Product Role Features

**Has_Demand**

Binary indicator identifying products present in the demand dataset.

**Is_BOM_Component**

Binary indicator identifying products used as BOM components.

## 6. Missing Value Handling

The following component-level features were missing for finished products:

- used_in_product_count
- total_component_input_quantity

These missing values represent structural absence of component relationships, not unknown measurements.

They were replaced with zero after validating product roles.

Final missing values: 0.

This transformation was applied only after validating product roles. Zero therefore represents the absence of a BOM relationship, rather than an unknown component measurement.

## 7. Final Dataset

**Output:**

`data/processed/automotive/features/automotive_product_features.parquet`

| Property | Value |
|---|---:|
| Rows | 28,049 |
| Columns | 9 |
| Original Product Columns | 3 |
| Engineered Features | 6 |
| Missing Values | 0 |

## 8. Business Applications

The engineered dataset can support:

- Product dependency analysis
- BOM-based material requirement planning
- Component criticality analysis
- Production planning
- Product classification
- Inventory optimization

## 9. Limitations

1. Demand quantity is constant at 1 across the supplied demand records.
2. Transportation size is constant at zero.
3. The dataset does not support conventional demand forecasting using the supplied demand quantity.
4. BOM features describe structural product relationships and do not independently calculate time-dependent material requirements.
5. Actual production planning requires operational capacity, inventory and period constraints.
6. BOM structure and product relationships must be available as of the intended prediction timestamp. Historical modeling must avoid using product structure information that became available only after the prediction date.
7. The engineered product features describe structural relationships and should not be interpreted as actual production or inventory observations.

## 10. Artifact Verification

The saved Parquet dataset was reloaded and validated.

- Expected shape: 28,049 × 9
- Actual shape: 28,049 × 9
- Missing values: 0
- Data equality check: Passed

## 11. Final Status

Automotive BOM-based Product Intelligence: COMPLETE.

Final feature artifact saved and verified.