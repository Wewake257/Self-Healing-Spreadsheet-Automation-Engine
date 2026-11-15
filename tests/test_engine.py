# -*- coding: utf-8 -*-
"""
tests/test_engine.py
Automated Verification Suite for Spreadsheet-Sentinel
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import os
import sys
import unittest
import pandas as pd

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from profiler import DataProfiler
from healer import SelfHealingEngine
from reconciler import UniversalReconciler
from reporter import ReconciliationReporter


class TestSpreadsheetSentinel(unittest.TestCase):

    def setUp(self):
        # Create a sample dirty DataFrame
        self.dirty_df = pd.DataFrame({
            "Emp_ID": ["101.0", "102.0", "103.0"],
            "Join_Date": ["14/03/2026", "2026-03-15", "16-Mar-2026"],
            "Employee_Name": ["  VIVEK KUMAR  ", "ananya sharma", "RAHUL VERMA "],
            "Salary": ["₹ 1,45,000", "₹ 2,84,500", "₹ 92,000"]
        })

    def test_profiler_anomalies(self):
        profiler = DataProfiler()
        profile = profiler.profile_dataframe(self.dirty_df, "Test_Employee")
        self.assertGreater(profile["anomaly_count"], 0)
        self.assertLess(profile["health_score"], 100.0)
        types_found = [a["anomaly_type"] for a in profile["anomalies"]]
        self.assertIn("Float-Corrupted Identifier", types_found)
        self.assertIn("Leading / Trailing Whitespace", types_found)
        print(" [PASS] DataProfiler detected expected anomalies.")

    def test_healer_transformations(self):
        healer = SelfHealingEngine()
        cleaned_df, changelog = healer.heal_dataframe(self.dirty_df)

        # Verify Float ID healed
        self.assertEqual(cleaned_df.at[0, "Emp_ID"], "101")
        # Verify Whitespace trimmed
        self.assertEqual(cleaned_df.at[0, "Employee_Name"], "Vivek Kumar")
        # Verify Dates harmonized
        self.assertTrue(cleaned_df.at[0, "Join_Date"].startswith("2026-03"))
        # Verify Changelog generated
        self.assertGreater(len(changelog), 0)
        print(f" [PASS] SelfHealingEngine applied {len(changelog)} logged corrections.")

    def test_reconciliation_exact_and_variance(self):
        df_a = pd.DataFrame({
            "PO_No": ["PO-101", "PO-102", "PO-103"],
            "Vendor": ["Tata Steel", "Reliance Jio", "Larsen & Toubro"],
            "Amount": [100000.0, 50000.0, 75000.0]
        })
        df_b = pd.DataFrame({
            "PO_Ref": ["PO-101", "PO-102", "PO-104"], # PO-104 is orphan in B; PO-103 is orphan in A
            "Supplier": ["tata steel ltd", "reliance jio", "Adani Power"],
            "Invoice_Amount": [100000.0, 50500.0, 30000.0] # PO-102 has 500 variance
        })

        reconciler = UniversalReconciler(fuzzy_threshold=80.0, amount_tolerance=1.0)
        res = reconciler.reconcile(
            df_a, df_b,
            key_a="PO_No", key_b="PO_Ref",
            amt_col_a="Amount", amt_col_b="Invoice_Amount",
            fuzzy_text_col_a="Vendor", fuzzy_text_col_b="Supplier"
        )

        metrics = res["summary_metrics"]
        self.assertEqual(metrics["reconciled_count"], 1) # PO-101 exact
        self.assertEqual(metrics["value_variance_count"], 1) # PO-102 variance
        self.assertEqual(metrics["orphans_table_a_count"], 1) # PO-103 orphan
        self.assertEqual(metrics["orphans_table_b_count"], 1) # PO-104 orphan
        print(f" [PASS] UniversalReconciler completed matching: Rate = {metrics['reconciliation_rate_pct']}%.")

    def test_reporter_excel_export(self):
        df_a = pd.DataFrame({"ID": ["A1"], "Amount": [100.0]})
        df_b = pd.DataFrame({"ID": ["A1"], "Amount": [100.0]})
        reconciled = pd.DataFrame([{"Key": "A1", "Status": "MATCHED", "Variance": 0.0}])
        orphans_a = pd.DataFrame()
        orphans_b = pd.DataFrame()
        changelog = pd.DataFrame([{"col": "ID", "old": "A1.0", "new": "A1"}])
        metrics = {"reconciliation_rate_pct": 100.0}

        reporter = ReconciliationReporter()
        out_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "outputs", "test_report.xlsx"))
        reporter.export_reconciliation_workbook(
            out_path, df_a, df_b, reconciled, orphans_a, orphans_b, changelog, metrics
        )
        self.assertTrue(os.path.exists(out_path))
        print(f" [PASS] ReconciliationReporter generated valid multi-tab Excel: {out_path}")


if __name__ == "__main__":
    unittest.main()
