"""Run every query in queries.sql against warehouse.db and print the results.

Run:
    python run_queries.py
"""

import argparse
import sqlite3

import pandas as pd


def read_queries(path):
    """Split queries.sql into (name, sql) pairs using the '-- name:' marker lines."""
    queries = []
    name, lines = None, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("-- name:"):
                if name:
                    queries.append((name, "".join(lines).strip()))
                name, lines = line.split(":", 1)[1].strip(), []
            elif name:
                lines.append(line)
    if name:
        queries.append((name, "".join(lines).strip()))
    return queries


def main():
    parser = argparse.ArgumentParser(description="Run the SQL queries in queries.sql.")
    parser.add_argument("--db", default="warehouse.db")
    parser.add_argument("--queries", default="queries.sql")
    args = parser.parse_args()

    with sqlite3.connect(args.db) as conn:
        for name, sql in read_queries(args.queries):
            print(f"\n{name}\n{'-' * len(name)}")
            print(pd.read_sql_query(sql, conn).to_string(index=False))


if __name__ == "__main__":
    main()
