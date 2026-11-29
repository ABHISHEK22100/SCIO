# 3. Olist Dataset — Data Dictionary

## 3.1 Customers Table

**Table Name:** `customers`

**Description:** Contains customer identification and geographical information associated with Olist transactions.

**Dataset Statistics:**
- Total Records: 99,441
- Total Columns: 5
- Missing Values: 0
- Unique Customer Records: 99,441
- Unique Customer Identities: 96,096

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| `customer_id` | string | Identifier of the customer record associated with an order. |
| `customer_unique_id` | string | Persistent identifier representing an individual customer across orders. |
| `customer_zip_code_prefix` | int64 | Prefix of the customer's ZIP code. |
| `customer_city` | string | City associated with the customer's address. |
| `customer_state` | string | State associated with the customer's address. |

### Important Observations

1. No missing values were detected in the inspected table.
2. `customer_id` has 99,441 unique values.
3. `customer_unique_id` has 96,096 unique values, indicating that multiple customer records can belong to the same customer identity.
4. The table provides geographical information that can support customer and regional analysis.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

## 3.2 Geolocation Table

**Table Name:** `geolocation`

**Description:** Contains geographical coordinates and location information associated with ZIP code prefixes.

**Dataset Statistics:**
- Total Records: 1,000,163
- Total Columns: 5
- Missing Values: 0
- Unique ZIP Code Prefixes: 19,015
- Unique Cities: 801
- Unique States: 27

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| `geolocation_zip_code_prefix` | int64 | ZIP code prefix associated with a geographical location. |
| `geolocation_lat` | float64 | Latitude coordinate of the geographical location. |
| `geolocation_lng` | float64 | Longitude coordinate of the geographical location. |
| `geolocation_city` | string | City associated with the geographical location. |
| `geolocation_state` | string | State associated with the geographical location. |

### Important Observations

1. No missing values were detected in the inspected table.
2. The dataset contains 1,000,163 records.
3. 261,831 exact duplicate rows were identified during the initial dataset inspection.
4. Multiple geographical records may be associated with the same ZIP code prefix.
5. Duplicate removal has not yet been performed.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

## 3.3 Order Items Table

**Table Name:** `order_items`

**Description:** Contains individual product items associated with customer orders, including seller information, product pricing and freight charges.

**Dataset Statistics:**
- Total Records: 112,650
- Total Columns: 7

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| order_id | string | Unique identifier of the order associated with the item. |
| order_item_id | int64 | Sequential number identifying an item within an order. |
| product_id | string | Identifier of the purchased product. |
| seller_id | string | Identifier of the seller fulfilling the item. |
| shipping_limit_date | datetime | Deadline by which the seller should hand over the item for shipment. |
| price | float64 | Price of the individual product item. |
| freight_value | float64 | Shipping cost associated with the individual item. |

### Important Observations

1. Each row represents an individual item within an order.
2. A single order can contain multiple items.
3. `order_id` can therefore appear multiple times.
4. `product_id` and `seller_id` connect this table with the Products and Sellers tables.
5. `price` and `freight_value` are important monetary attributes.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

## 3.4 Payments Table

**Table Name:** `payments`

**Description:** Contains payment transaction details associated with customer orders, including payment methods, installment information and transaction values.

**Dataset Statistics:**
- Total Records: 103,886
- Total Columns: 5

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| order_id | string | Identifier of the associated order. |
| payment_sequential | int64 | Sequential number identifying a payment within an order. |
| payment_type | string | Payment method used by the customer. |
| payment_installments | int64 | Number of installments selected for the payment. |
| payment_value | float64 | Monetary value of the payment transaction. |

### Important Observations

1. An order can have multiple payment records.
2. `order_id` connects the Payments table with the Orders table.
3. `payment_type` identifies the payment method.
4. `payment_installments` indicates the number of installments.
5. `payment_value` represents the recorded payment amount.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

## 3.5 Reviews Table

**Table Name:** `reviews`

**Description:** Contains customer feedback and review information associated with completed orders, including review scores, comments and timestamps.

**Dataset Statistics:**
- Total Records: 99,224
- Total Columns: 7

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| review_id | string | Unique identifier of the customer review. |
| order_id | string | Identifier of the order associated with the review. |
| review_score | int64 | Customer rating given to the order, typically on a scale of 1 to 5. |
| review_comment_title | string | Title or summary of the customer's review. |
| review_comment_message | string | Detailed feedback provided by the customer. |
| review_creation_date | datetime | Date when the review was created. |
| review_answer_timestamp | datetime | Timestamp when the review was answered or recorded. |

### Important Observations

1. Each record represents a customer review.
2. `order_id` connects the Reviews table with the Orders table.
3. `review_score` represents customer satisfaction at the order level.
4. Review comments provide qualitative customer feedback.
5. Review timestamps can help understand the timing of customer feedback.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

## 3.6 Products Table

**Table Name:** `products`

**Description:** Contains product-level information, including product categories and physical dimensions.

**Dataset Statistics:**
- Total Records: 32,951
- Total Columns: 9

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| product_id | string | Unique identifier of the product. |
| product_category_name | string | Original product category name in Portuguese. |
| product_name_lenght | float64 | Length of the product name. |
| product_description_lenght | float64 | Length of the product description. |
| product_photos_qty | float64 | Number of photos associated with the product. |
| product_weight_g | float64 | Product weight in grams. |
| product_length_cm | float64 | Product length in centimeters. |
| product_height_cm | float64 | Product height in centimeters. |
| product_width_cm | float64 | Product width in centimeters. |

### Important Observations

1. Each record represents a product.
2. `product_id` identifies the product.
3. `product_category_name` contains the original Portuguese category name.
4. Physical dimensions and weight can support logistics and shipping analysis.
5. Product category translation is available in a separate dataset.
6. Missing values and data quality issues will be investigated in the Data Quality Assessment phase.

**Source:** Olist Brazilian E-Commerce Public Dataset.

**Documentation Status:** Initial schema-based documentation.

### 3.7 Sellers Table

**Dataset:** Olist
**Table:** `sellers`
**Total Records:** 3,095
**Total Columns:** 4

#### Column-Level Data Dictionary

| Column Name | Data Type | Description |
|---|---|---|
| `seller_id` | object/string | Unique identifier assigned to each seller. |
| `seller_zip_code_prefix` | int64 | Seller's ZIP code prefix. |
| `seller_city` | object/string | City where the seller is located. |
| `seller_state` | object/string | Brazilian state where the seller is located. |

#### Business Understanding

- Each row represents one seller registered on the Olist platform.
- `seller_id` identifies a seller uniquely.
- Seller location can be used to understand geographical distribution.
- Seller information can be connected with the `order_items` table using `seller_id`.

#### Supply Chain Relevance

Seller-level information can support:
- Seller-wise order volume analysis.
- Geographical supplier distribution.
- Seller performance analysis.
- Understanding the relationship between seller location and delivery operations.

**Data Quality Note:** This section documents the original ingested structure. Data cleaning and quality treatment will be performed in later phases.

### 3.8 Orders Table

**Dataset:** Olist
**Table:** `orders`
**Total Records:** 99,441
**Total Columns:** 8

#### Column-Level Data Dictionary

| Column Name | Data Type | Description |
|---|---|---|
| `order_id` | object/string | Unique identifier assigned to an order. |
| `customer_id` | object/string | Identifier of the customer associated with the order. |
| `order_status` | object/string | Current or recorded status of the order. |
| `order_purchase_timestamp` | datetime | Timestamp when the customer placed the order. |
| `order_approved_at` | datetime | Timestamp when the payment/order was approved. |
| `order_delivered_carrier_date` | datetime | Timestamp when the order was handed over to the logistics carrier. |
| `order_delivered_customer_date` | datetime | Timestamp when the order was delivered to the customer. |
| `order_estimated_delivery_date` | datetime | Estimated delivery date communicated for the order. |

#### Business Understanding

- Each row represents one order.
- `order_id` identifies an order.
- `customer_id` connects orders with the `customers` table.
- `order_status` helps identify the order lifecycle stage.
- Timestamp columns help understand the movement of an order through the delivery process.

#### Supply Chain Relevance

This table can support:

- Order lifecycle analysis.
- Actual vs estimated delivery analysis.
- Delivery delay measurement.
- Order fulfillment performance.
- Order approval and dispatch timeline analysis.

#### Important Data Consideration

Some delivery-related timestamps may contain missing values. For example, canceled or unavailable orders may not have completed delivery timestamps.

These values must be interpreted according to order status rather than blindly treated as ordinary missing data.

**Data Quality Note:** This section documents the original ingested structure. Detailed missing-value analysis and treatment will be performed in later phases.

### 3.9 Product Category Translation Table

**Dataset:** Olist
**Table:** `product_category_name_translation`
**Total Records:** 71
**Total Columns:** 2

#### Column-Level Data Dictionary

| Column Name | Data Type | Description |
|---|---|---|
| `product_category_name` | object/string | Original product category name in Portuguese. |
| `product_category_name_english` | object/string | English translation of the corresponding product category. |

#### Business Understanding

- Each row represents a product category and its English translation.
- The table connects Portuguese category names with their English equivalents.
- `product_category_name` can be used to connect this table with the `products` table.

#### Supply Chain Relevance

This table helps in:
- Understanding product categories in English.
- Category-wise sales and demand analysis.
- Creating readable business reports and dashboards.
- Standardizing product category labels for downstream analysis.

**Data Quality Note:** This table documents the original ingested structure. Data cleaning and validation will be handled in later phases.

### 3.10 Store Item Demand Dataset

**Dataset:** Store Item Demand
**Source Files:** `train.csv`, `test.csv`, `sample_submission.csv`

#### A. Train Table

**Total Records:** 913,000
**Total Columns:** 4

| Column Name | Data Type | Description |
|---|---|---|
| `date` | datetime | Date on which product sales were recorded. |
| `store` | int64 | Identifier of the store. |
| `item` | int64 | Identifier of the product/item. |
| `sales` | int64 | Number of units sold for the given item at the given store on that date. |

**Business Understanding:**
- Each row represents the daily sales of one item at one store.
- `store` and `item` together identify a store-item combination.
- `sales` represents the historical demand observation.

#### B. Test Table

**Total Records:** 45,000
**Total Columns:** 4

| Column Name | Data Type | Description |
|---|---|---|
| `id` | int64 | Identifier for the test observation. |
| `date` | datetime | Date for which sales need to be predicted. |
| `store` | int64 | Identifier of the store. |
| `item` | int64 | Identifier of the product/item. |

**Business Understanding:**
- Test data contains future or unseen observations for which actual sales values are not provided.
- It provides the dates, stores and items for prediction.
- It does not contain the target column `sales`.

#### C. Sample Submission Table

**Total Records:** 45,000
**Total Columns:** 2

| Column Name | Data Type | Description |
|---|---|---|
| `id` | int64 | Identifier matching the corresponding test observation. |
| `sales` | float64 | Predicted sales value to be submitted for that observation. |

**Business Understanding:**
- This file defines the expected prediction submission structure.
- Predicted `sales` values must correspond to the matching `id` in the test dataset.

#### Supply Chain Relevance

This dataset can support:
- Historical demand analysis.
- Store-level demand understanding.
- Item-level demand understanding.
- Daily demand forecasting.
- Demand variability analysis.

#### Important Data Considerations

1. The `test` dataset must remain separate from model training.
2. The `sales` column in the training dataset is the target variable.
3. The `sample_submission` file is a submission-format reference, not training data.
4. Date-based data splitting must respect chronological order to prevent temporal data leakage.

**Data Quality Note:** This section documents the dataset structure and business meaning. Detailed quality assessment and preprocessing will be performed in later phases.

### 3.11 Synthetic Inventory Dataset

**Dataset:** Synthetic Inventory
**Source File:** `supply_chain_dataset1.csv`
**Total Records:** 91,250
**Total Columns:** 15
**Date Range:** 2024-01-01 to 2024-12-30

#### Column-Level Data Dictionary

| Column Name | Data Type | Description |
|---|---|---|
| `Date` | object → datetime | Date of the inventory and sales observation. |
| `SKU_ID` | object/string | Unique identifier representing a Stock Keeping Unit (SKU). |
| `Warehouse_ID` | object/string | Identifier of the warehouse associated with the record. |
| `Supplier_ID` | object/string | Identifier of the supplier associated with the SKU. |
| `Region` | object/string | Geographical region associated with the record. |
| `Units_Sold` | int64 | Number of units sold during the recorded period. |
| `Inventory_Level` | int64 | Recorded inventory quantity available. |
| `Supplier_Lead_Time_Days` | int64 | Supplier lead time measured in days. |
| `Reorder_Point` | int64 | Inventory threshold at which replenishment should be considered. |
| `Order_Quantity` | int64 | Quantity associated with a replenishment order. |
| `Unit_Cost` | float64 | Cost per unit. |
| `Unit_Price` | float64 | Selling price per unit. |
| `Promotion_Flag` | int64 | Indicator representing whether a promotion was active. |
| `Stockout_Flag` | int64 | Indicator representing whether a stockout occurred. |
| `Demand_Forecast` | float64 | Forecasted demand quantity. |

#### Dataset Structure

- 50 SKUs
- 5 warehouses
- 10 suppliers
- 4 geographical regions

#### Business Understanding

This dataset represents inventory-related observations across multiple SKUs, warehouses, suppliers and dates.

It contains information about:
- Product sales and inventory levels.
- Supplier lead times.
- Reorder thresholds and order quantities.
- Unit costs and selling prices.
- Promotional activity.
- Forecasted demand and stockout indicators.

#### Supply Chain Relevance

This dataset can support:
- Inventory monitoring.
- Replenishment analysis.
- Demand and inventory comparison.
- Supplier lead-time analysis.
- Stockout-related analysis.
- Inventory cost analysis.

#### Important Data Considerations

1. `Stockout_Flag` was observed to contain only zero values in the initial inspection. It cannot currently serve as a useful target for stockout classification.
2. `Order_Quantity` was observed to contain zero values in approximately 94.49% of records. Its business meaning and distribution require further investigation.
3. The dataset is synthetic. Its records must not be presented as real operational supply-chain transactions.
4. The date range ends on 2024-12-30; 2024-12-31 is not present in the inspected file.

**Data Quality Note:** These observations come from the initial dataset inspection. Detailed quality assessment and treatment will be performed in later phases.

### 3.12 Automotive Supply Chain Dataset

**Dataset:** Automotive Supply Chain
**Source Format:** XLSB (Excel Binary Workbook)
**Total Worksheets:** 12
**Total Records Across Worksheets:** 143,558
**Total Columns Across Worksheets:** 49

**Dataset Purpose:**

This dataset represents an automotive supply-chain network containing products, nodes, transportation arcs, bills of materials, demand, inventory and production operations.

The dataset can help understand multi-level supply-chain structures and resource allocation.

> **Documentation note:** Column descriptions below are interpreted from the actual column names and schema. They represent our current business understanding and should be cross-checked against the original dataset documentation before being treated as definitive definitions.

#### A. Arcs Table

**Records:** 11 | **Columns:** 4

| Column | Data Type | Description |
|---|---|---|
| `starting_node_i` | str | Starting node of a transportation or supply-chain connection. |
| `ending_node_j` | str | Destination node of the connection. |
| `process_lead_time_l_ij` | int64 | Lead time associated with the connection from node i to node j. |
| `group_g` | str | Product or flow group associated with the connection. |

**Business Relevance:** Represents the network connections and their associated lead times.

#### B. BOM Table

**Records:** 87,059 | **Columns:** 3

| Column | Data Type | Description |
|---|---|---|
| `mother` | str | Parent product or component. |
| `child` | str | Child component required by the parent product. |
| `individual_input_quantity_q_mc` | int64 | Input quantity of the child component required per parent unit. |

**Business Relevance:** Represents the Bill of Materials (BOM), which describes product-component relationships and material requirements.

#### C. Capacity at Arc Table

**Records:** 154 | **Columns:** 4

| Column | Data Type | Description |
|---|---|---|
| `starting_node_i` | str | Starting node of the network connection. |
| `ending_node_j` | str | Destination node of the network connection. |
| `period_t` | int64 | Time period associated with the capacity. |
| `capacity_c_ijt` | int64 | Available capacity on the connection during the specified period. |

**Business Relevance:** Supports transportation capacity planning and network flow constraints.

#### D. Demands Table

**Records:** 28,000 | **Columns:** 4

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Node associated with the demand. |
| `product_p` | int64 | Product identifier. |
| `demand_d_npt` | int64 | Demand quantity for the product at the node. |
| `period_t` | int64 | Time period associated with the demand. |

**Business Relevance:** Represents product demand across nodes and time periods.

#### E. Initial Flows Table

**Records:** 117 | **Columns:** 5

| Column | Data Type | Description |
|---|---|---|
| `starting_node_i` | str | Starting node of the flow. |
| `ending_node_j` | str | Destination node of the flow. |
| `product_p` | str | Product associated with the flow. |
| `period_t` | int64 | Time period of the recorded initial flow. |
| `initial_flow` | int64 | Initial quantity flowing between the two nodes. |

**Business Relevance:** Provides initial network flow information for supply-chain planning.

#### F. Initial Inventories Table

**Records:** 82 | **Columns:** 6

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Node where the inventory is located. |
| `product_p` | str | Product identifier. |
| `initial_inventory_I_np0` | int64 | Initial inventory quantity of the product at the node. |
| `safety_stock` | int64 | Safety stock quantity associated with the product and node. |
| `max_inventory` | int64 | Maximum inventory limit. |
| `period_t` | int64 | Associated time period. |

**Business Relevance:** Provides initial inventory conditions and inventory constraints for planning.

#### G. Maximum Flow Group per Arc Table

**Records:** 20 | **Columns:** 5

| Column | Data Type | Description |
|---|---|---|
| `starting_node_i` | str | Starting node of the connection. |
| `ending_node_j` | str | Destination node of the connection. |
| `group_g` | str | Product or flow group. |
| `period_t` | int64 | Associated time period. |
| `planned_flow` | int64 | Planned flow limit or quantity for the group on the connection. |

**Business Relevance:** Represents group-level flow planning constraints.

#### H. Maximum Flow Product per Arc Table

**Records:** 365 | **Columns:** 5

| Column | Data Type | Description |
|---|---|---|
| `starting_node_i` | str | Starting node of the connection. |
| `ending_node_j` | str | Destination node of the connection. |
| `product_p` | str | Product identifier. |
| `period_t` | int64 | Associated time period. |
| `planned_flow` | int64 | Planned flow limit or quantity for the product on the connection. |

**Business Relevance:** Supports product-level flow planning and transportation constraints.

#### I. Nodes Table

**Records:** 12 | **Columns:** 1

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Unique identifier of a supply-chain network node. |

**Business Relevance:** Defines the nodes that form the supply-chain network.

#### J. Nodes Inflow Table

**Records:** 44 | **Columns:** 2

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Supply-chain node identifier. |
| `product_p` | str | Product identifier associated with the node inflow. |

**Business Relevance:** Represents node-product combinations associated with inflow information.

#### K. Operations Table

**Records:** 15 | **Columns:** 7

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Node where the operation takes place. |
| `input_product_group_x` | str | Input product group required by the operation. |
| `output_product_group_y` | str | Output product group produced by the operation. |
| `input_quantity_in_nxy` | int64 | Input quantity required by the operation. |
| `output_quantity_out_nxy` | int64 | Output quantity generated by the operation. |
| `alpha_nxy` | int64 | Operation parameter; exact business definition requires source documentation. |
| `beta_nxy` | int64 | Operation parameter; exact business definition requires source documentation. |

**Business Relevance:** Represents transformation or production operations within the supply-chain network.

#### L. Products Table

**Records:** 28,049 | **Columns:** 3

| Column | Data Type | Description |
|---|---|---|
| `product_p` | str | Unique product identifier. |
| `group_g` | str | Product group classification. |
| `transportation_size_s` | int64 | Transportation-size parameter associated with the product. |

**Business Relevance:** Defines products, their group classifications and transportation-related attributes.

#### Dataset-Level Observations

1. The workbook contains 12 worksheets and 49 columns.
2. The schema report shows zero missing values across all 12 tables.
3. Product identifiers have different data types across tables. For example, `demands.product_p` is int64, while `products.product_p` is str.
4. `initial_flows` and `initial_inventories` contain product identifiers stored as strings.
5. The meaning of `alpha_nxy` and `beta_nxy` requires further investigation using the original dataset documentation.
6. Planned-flow periods and demand periods should be checked for temporal consistency during later data-quality assessment.

#### Supply Chain Relevance

This dataset can support:

- Supply-chain network modelling.
- Bill of Materials analysis.
- Production and transformation planning.
- Transportation capacity analysis.
- Demand allocation.
- Initial inventory planning.
- Network flow optimization.

**Data Quality Note:** This section documents the ingested schema and current business interpretation. Data cleaning, identifier standardization and detailed quality assessment will be performed in subsequent phases.

#### Additional Verified Column Definitions

**1. `alpha_nxy` — Operations Table**

Represents a synchronization parameter for output product groups at a node.

Operations having the same alpha value for multiple output groups are required to flow simultaneously.

**Source:** Quetschlich, Moetz & Otto (2021), mathematical model, Section 3.

**Verification:** RESEARCH-PAPER VERIFIED.

**2. `beta_nxy` — Operations Table**

A binary parameter that determines whether an operation uses general input quantities or individual product-specific BOM quantities.

- `0`: General operation input quantities are used.
- `1`: Individual BOM quantities are used, overriding the general input quantities.

**Source:** Quetschlich, Moetz & Otto (2021), Section 3.

**Verification:** RESEARCH-PAPER VERIFIED.

**3. `transportation_size_s` — Products Table**

Represents the transportation capacity consumed by an item.

Special case: For transportation equipment, this parameter represents the equipment's transportation capacity.

**Source:** Quetschlich, Moetz & Otto (2021), mathematical model parameters.

**Verification:** RESEARCH-PAPER VERIFIED.

**4. `planned_flow` — Maximum Flow Tables**

Represents a planned-flow quantity recorded for a product or product group on a network connection during a particular period.

The exact constraint semantics of this workbook-specific field have not been established from the research paper.

**Verification:** PROVISIONAL — WORKBOOK SEMANTICS REQUIRE CONFIRMATION.

**5. `nodes_inflow` — Nodes Inflow Table**

Contains node-product combinations associated with inflow in the supply-chain network.

The research paper discusses incoming product groups at network nodes, but does not explicitly define this worksheet or its exact schema-level role.

**Verification:** PROVISIONAL — WORKBOOK SEMANTICS REQUIRE CONFIRMATION.

#### Updated Business Interpretation

**1. Nodes Inflow Table**

**Records:** 44
**Columns:** 2

| Column | Data Type | Description |
|---|---|---|
| `node_n` | str | Identifier of a supply-chain network node. |
| `product_p` | str | Product associated with the node's inflow mapping. |

**Business Meaning:**

Defines node-product combinations associated with incoming product flows in the supply-chain network.

This table represents a mapping rather than actual inflow quantities.

**Evidence:** Actual Parquet records inspected.

**Verification:** STRUCTURE VERIFIED; BUSINESS INTERPRETATION BASED ON SCHEMA AND RECORDS.

**2. Planned Flow — Maximum Flow Tables**

The `planned_flow` column appears in:

- `max_flow_group_per_arc`
- `max_flow_product_per_arc`

| Table | Level | Description |
|---|---|---|
| `max_flow_group_per_arc` | Group-level | Flow constraint associated with a product group, network arc and time period. |
| `max_flow_product_per_arc` | Product-level | Flow constraint associated with an individual product, network arc and time period. |

**Business Meaning:**

Represents the maximum permitted flow quantity associated with a specified network connection and time period, at either group or product level.

It should not be interpreted as an actual realized shipment quantity.

**Evidence:** Table names, column structure and actual Parquet records.

**Verification:** WORKBOOK STRUCTURE VERIFIED; MATHEMATICAL CONSTRAINT INTERPRETATION SHOULD BE CONFIRMED AGAINST THE ORIGINAL MODEL EQUATIONS.
