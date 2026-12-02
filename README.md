# CSV to SQLite Data Pipeline

A small Python pipeline that takes a messy CSV file of orders, cleans it, loads it into a SQLite database, and answers business questions with SQL.

It is a learning project built to practise the basic steps of data engineering: **extract** the raw data, **transform** (clean) it, **load** it into a database, then **query** it.

## What it does

1. **Reads** `data/orders_raw.csv` (115 messy rows) and `data/products.csv`.
2. **Cleans** the orders and reports how many rows each step removed.
3. **Loads** the clean data into a SQLite database (`warehouse.db`) with a proper schema: primary keys, a foreign key and a `CHECK` constraint.
4. **Queries** the database with SQL (joins, grouping, aggregations) and prints the results.

The sample data is synthetic. I generated it and deliberately added typical real-world problems.

## Cleaning steps

| Problem in the raw data | What the pipeline does |
|---|---|
| Extra spaces, inconsistent capitals (`"  ANA POP "`, `"romania"`) | Strips spaces and standardises the text (`Ana Pop`, `Romania`) |
| Exact duplicate rows | Removes them |
| Missing order id or product id | Removes the row |
| Missing customer or country | Fills in `Unknown` |
| Quantity blank, negative, zero or not a number (`"two"`) | Removes the row |
| Dates in four different formats, or impossible dates (`31/02/2025`) | Converts all valid dates to `YYYY-MM-DD`, removes the rest |
| Same order id appearing twice with different data | Keeps the first one |
| Product id that is not in the products table (`P999`) | Removes the row |

## Project structure

```
csv-to-sqlite-pipeline/
├── clean_and_load.py      # cleaning + loading into SQLite
├── run_queries.py         # runs the queries in queries.sql
├── queries.sql            # the SQL queries
├── data/
│   ├── orders_raw.csv     # messy sample orders
│   └── products.csv       # product list (clean)
├── tests/
│   └── test_cleaning.py   # unit tests for the cleaning logic
└── requirements.txt
```

## How to run

You need Python 3.9 or newer.

```bash
# 1. (optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. install the one dependency
pip install -r requirements.txt

# 3. clean the data and build the database
python clean_and_load.py

# 4. run the SQL queries
python run_queries.py

# 5. (optional) run the tests
python -m unittest discover -s tests
```

## Example output

```
Cleaning report
---------------
rows_in                       115
removed_exact_duplicates        4
removed_missing_ids             2
removed_bad_quantity            7
removed_bad_date                3
removed_repeated_order_id       1
removed_unknown_product         1
rows_out                       97

Saved 97 orders and 10 products to warehouse.db
```

```
Revenue by product category
---------------------------
   category  units_sold  revenue
   Displays          58   9162.0
Accessories         123   5545.0
      Audio          84   4325.7
  Furniture          62   1767.0
      Video          26   1297.4
```

## Design choices

- **Plain SQL, not an ORM.** The queries live in `queries.sql` so they are easy to read and reuse.
- **Constraints in the database.** Even if the Python code had a bug, SQLite would refuse a negative quantity or an order for a product that doesn't exist.
- **A cleaning report.** The script prints how many rows each step removed, so you can see what happened to your data instead of rows silently disappearing.
- **Tests for the cleaning logic.** Each rule has a small test, so a change that breaks one is caught straight away.

## Limitations and next steps

- The whole file is read into memory, which is fine for thousands of rows but not for millions. For larger data I would read it in chunks.
- Rows that fail a rule are dropped. A better version would save them to a separate "rejected rows" file with the reason, so they can be reviewed.
- The date formats are a fixed list, and a day/month ambiguity like `03/04/2025` is read as day first.
- A next step would be running the pipeline on a schedule and adding more tests with real-world data.
