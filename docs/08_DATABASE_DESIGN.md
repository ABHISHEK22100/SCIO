# DE-08: PostgreSQL Database Design

## 1. Objective

Design and implement a relational database schema for the Olist E-Commerce dataset using PostgreSQL.

The objective is to establish structured tables, primary keys, foreign keys, constraints and indexes while maintaining referential integrity.

## 2. Database Configuration

| Property | Value |
|---|---|
| Database System | PostgreSQL |
| PostgreSQL Version | 18 |
| Database Name | scio_db |
| Schema | public |
| Database GUI | pgAdmin 4 |
| SQL Script | sql/01_olist_schema.sql |

## 3. Database Tables

The following 8 tables were created:

1. category_translation
2. customers
3. order_items
4. orders
5. payments
6. products
7. reviews
8. sellers

## 4. Primary Key Design

| Table | Primary Key |
|---|---|
| category_translation | product_category_name |
| customers | customer_id |
| order_items | order_id, order_item_id |
| orders | order_id |
| payments | order_id, payment_sequential |
| products | product_id |
| reviews | review_id, order_id |
| sellers | seller_id |

Composite primary keys are used where multiple columns jointly identify a record.

## 5. Foreign Key Relationships

The following relationships were implemented:

| Child Table | Foreign Key | Referenced Table |
|---|---|---|
| orders | customer_id | customers |
| order_items | order_id | orders |
| order_items | product_id | products |
| order_items | seller_id | sellers |
| payments | order_id | orders |
| reviews | order_id | orders |

These constraints enforce referential integrity between related tables.

## 6. Constraints and Indexes

Implemented database constraints:

- 8 Primary Key constraints
- 6 Foreign Key constraints
- 16 Check constraints

Total: 30 constraints.

A total of 13 indexes were verified, including primary-key indexes and additional indexes for frequently used lookup columns.

Additional indexes:

- orders.customer_id
- order_items.product_id
- order_items.seller_id
- payments.order_id
- reviews.order_id

## 7. Implementation and Verification

The SQL schema was executed in PostgreSQL using pgAdmin 4.

Verification was performed using PostgreSQL system catalog views:

- information_schema.tables
- information_schema.table_constraints
- pg_indexes

Verified results:

| Verification | Result |
|---|---|
| Database creation | PASS |
| Table creation | 8 tables |
| Primary Keys | 8 |
| Foreign Keys | 6 |
| Check Constraints | 16 |
| Total Constraints | 30 |
| Total Indexes | 13 |

## 8. Implementation Status

- Database design: COMPLETED
- SQL schema implementation: COMPLETED
- Constraint verification: COMPLETED
- Index verification: COMPLETED

**DE-08 Status: VALIDATED**

## 9. Scope and Limitations

This phase covers database structure and schema implementation.

Actual dataset loading, Python database connectivity, SQLAlchemy integration and automated data validation are handled in subsequent phases.