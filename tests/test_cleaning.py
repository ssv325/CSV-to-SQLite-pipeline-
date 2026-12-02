import unittest

import pandas as pd

from clean_and_load import clean_orders, parse_date

PRODUCTS = {"P001", "P002"}


def make_orders(rows):
    return pd.DataFrame(rows, columns=["order_id", "customer", "product_id", "quantity", "order_date", "country"])


class ParseDateTests(unittest.TestCase):
    def test_known_formats(self):
        self.assertEqual(parse_date("2025-03-09"), "2025-03-09")
        self.assertEqual(parse_date("09/03/2025"), "2025-03-09")
        self.assertEqual(parse_date("09.03.2025"), "2025-03-09")
        self.assertEqual(parse_date("09 Mar 2025"), "2025-03-09")

    def test_invalid_dates_return_none(self):
        self.assertIsNone(parse_date("31/02/2025"))
        self.assertIsNone(parse_date("not a date"))
        self.assertIsNone(parse_date(None))


class CleanOrdersTests(unittest.TestCase):
    def test_good_row_is_kept_and_normalised(self):
        raw = make_orders([["A1", "  ana POP ", "p001", " 3 ", "09/03/2025", " romania"]])
        clean, report = clean_orders(raw, PRODUCTS)
        row = clean.iloc[0]
        self.assertEqual(row["customer"], "Ana Pop")
        self.assertEqual(row["product_id"], "P001")
        self.assertEqual(row["quantity"], 3)
        self.assertEqual(row["order_date"], "2025-03-09")
        self.assertEqual(row["country"], "Romania")
        self.assertEqual(report["rows_out"], 1)

    def test_bad_rows_are_removed_and_counted(self):
        raw = make_orders([
            ["A1", "Ana", "P001", "2", "2025-01-01", "Romania"],
            ["A1", "Ana", "P001", "2", "2025-01-01", "Romania"],   # exact duplicate
            ["A2", "Ana", "P001", "-1", "2025-01-01", "Romania"],  # negative quantity
            ["A3", "Ana", "P001", "two", "2025-01-01", "Romania"], # quantity not a number
            ["A4", "Ana", "P001", "1", "31/02/2025", "Romania"],   # impossible date
            ["A5", "Ana", "P999", "1", "2025-01-01", "Romania"],   # unknown product
            ["A6", "Ana", "", "1", "2025-01-01", "Romania"],       # missing product id
        ])
        clean, report = clean_orders(raw, PRODUCTS)
        self.assertEqual(list(clean["order_id"]), ["A1"])
        self.assertEqual(report["removed_exact_duplicates"], 1)
        self.assertEqual(report["removed_bad_quantity"], 2)
        self.assertEqual(report["removed_bad_date"], 1)
        self.assertEqual(report["removed_unknown_product"], 1)
        self.assertEqual(report["removed_missing_ids"], 1)

    def test_repeated_order_id_keeps_first(self):
        raw = make_orders([
            ["A1", "Ana", "P001", "2", "2025-01-01", "Romania"],
            ["A1", "Mihai", "P002", "5", "2025-02-02", "Germany"],
        ])
        clean, report = clean_orders(raw, PRODUCTS)
        self.assertEqual(len(clean), 1)
        self.assertEqual(clean.iloc[0]["customer"], "Ana")
        self.assertEqual(report["removed_repeated_order_id"], 1)

    def test_missing_country_becomes_unknown(self):
        raw = make_orders([["A1", "Ana", "P001", "2", "2025-01-01", None]])
        clean, _ = clean_orders(raw, PRODUCTS)
        self.assertEqual(clean.iloc[0]["country"], "Unknown")


if __name__ == "__main__":
    unittest.main()
