# -*- coding: utf-8 -*-
"""
src/healer.py
Autonomous Self-Healing Data Cleansing Engine with Immutable Audit Trail
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import re
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any
from dateutil.parser import parse as date_parse


class SelfHealingEngine:
    """
    Applies deterministic, non-destructive cleaning transformations to tabular data
    and records every modification in an immutable audit changelog.
    """

    def __init__(self):
        self.changelog: List[Dict[str, Any]] = []

    def clean_header(self, col: str) -> str:
        """Converts column headers to standard clean format."""
        cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', str(col).strip())
        cleaned = re.sub(r'_+', '_', cleaned).strip('_')
        return cleaned

    def parse_universal_date(self, val: Any) -> Tuple[str, bool]:
        """Parses mixed date strings into ISO YYYY-MM-DD."""
        if pd.isna(val) or val is None or str(val).strip() == "":
            return val, False

        val_str = str(val).strip()

        # If already YYYY-MM-DD
        if re.match(r'^\d{4}-\d{2}-\d{2}$', val_str):
            return val_str, False

        try:
            # Handle dayfirst heuristic for standard Indian/UK format (DD/MM/YYYY)
            dayfirst = True if re.search(r'^\d{2}[-/.]\d{2}[-/.]\d{4}', val_str) else False
            dt = date_parse(val_str, dayfirst=dayfirst)
            return dt.strftime('%Y-%m-%d'), True
        except Exception:
            return val_str, False

    def heal_identifier(self, val: Any) -> Tuple[str, bool]:
        """Cleans floated IDs (e.g., 'PO-8801.0' -> 'PO-8801', '1042.0' -> '1042')."""
        if pd.isna(val):
            return val, False
        val_str = str(val).strip()
        if val_str.endswith(".0"):
            return val_str[:-2], True
        return val_str, False

    def heal_dataframe(self, df: pd.DataFrame, profiler_metadata: Dict[str, Any] = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Executes complete self-healing pipeline on a DataFrame.
        Returns:
            cleaned_df: pd.DataFrame
            audit_changelog: pd.DataFrame
        """
        self.changelog = []
        cleaned_df = df.copy()

        # 1. Header Cleaning
        orig_cols = list(cleaned_df.columns)
        new_cols = [self.clean_header(c) for c in orig_cols]
        col_rename_map = dict(zip(orig_cols, new_cols))
        cleaned_df.rename(columns=col_rename_map, inplace=True)

        for orig_c, new_c in col_rename_map.items():
            if orig_c != new_c:
                self.changelog.append({
                    "row_index": "Header",
                    "column": orig_c,
                    "original_value": orig_c,
                    "cleaned_value": new_c,
                    "rule_applied": "Header Snake-Case Normalization",
                    "confidence": 1.0
                })

        # Process each column
        for col in cleaned_df.columns:
            col_lower = str(col).lower()
            is_id = any(k in col_lower for k in ["id", "code", "no", "num", "ref", "key", "po", "voucher", "txn"])
            is_date = any(k in col_lower for k in ["date", "time", "day", "period", "timestamp"])
            is_entity = any(k in col_lower for k in ["name", "vendor", "supplier", "account", "customer", "client", "employee", "description"])
            is_currency = any(k in col_lower for k in ["amount", "price", "rate", "cost", "total", "balance", "debit", "credit"])

            for idx in cleaned_df.index:
                val = cleaned_df.at[idx, col]
                if pd.isna(val):
                    continue

                orig_val = val
                cleaned_val = val

                # Rule 1: Trim Leading / Trailing Whitespace
                if isinstance(cleaned_val, str):
                    trimmed = cleaned_val.strip()
                    trimmed = re.sub(r'\s+', ' ', trimmed)
                    if trimmed != cleaned_val:
                        self.changelog.append({
                            "row_index": idx,
                            "column": col,
                            "original_value": f"'{cleaned_val}'",
                            "cleaned_value": f"'{trimmed}'",
                            "rule_applied": "Whitespace Sanitization",
                            "confidence": 1.0
                        })
                        cleaned_val = trimmed

                # Rule 2: Float ID Healing
                if is_id:
                    healed_id, changed = self.heal_identifier(cleaned_val)
                    if changed:
                        self.changelog.append({
                            "row_index": idx,
                            "column": col,
                            "original_value": str(orig_val),
                            "cleaned_value": str(healed_id),
                            "rule_applied": "Float-to-Clean Identifier Cast",
                            "confidence": 1.0
                        })
                        cleaned_val = healed_id

                # Rule 3: Universal Date Standardization
                if is_date:
                    healed_date, changed = self.parse_universal_date(cleaned_val)
                    if changed:
                        self.changelog.append({
                            "row_index": idx,
                            "column": col,
                            "original_value": str(orig_val),
                            "cleaned_value": str(healed_date),
                            "rule_applied": "ISO-8601 Date Standardization",
                            "confidence": 0.98
                        })
                        cleaned_val = healed_date

                # Rule 4: Text Casing Harmonization (for Entity Names)
                if is_entity and isinstance(cleaned_val, str) and not is_id:
                    # Ignore all-caps short acronyms (<= 4 chars like TCS, HDFC, L&T, AWS)
                    if len(cleaned_val) > 4:
                        title_val = cleaned_val.title()
                        if title_val.lower() == cleaned_val.lower() and title_val != cleaned_val:
                            self.changelog.append({
                                "row_index": idx,
                                "column": col,
                                "original_value": str(orig_val),
                                "cleaned_value": str(title_val),
                                "rule_applied": "Entity Name Title-Casing",
                                "confidence": 0.95
                            })
                            cleaned_val = title_val

                # Rule 5: Currency / Float Cleanup
                if is_currency and isinstance(cleaned_val, str):
                    numeric_clean = re.sub(r'[^0-9.-]', '', cleaned_val)
                    try:
                        f_val = float(numeric_clean)
                        if str(f_val) != str(orig_val):
                            self.changelog.append({
                                "row_index": idx,
                                "column": col,
                                "original_value": str(orig_val),
                                "cleaned_value": f_val,
                                "rule_applied": "Currency Symbol & String Cleansing",
                                "confidence": 1.0
                            })
                            cleaned_val = f_val
                    except Exception:
                        pass

                cleaned_df.at[idx, col] = cleaned_val

        # Rule 6: Row-Level Mathematical Consistency Check
        # Check if Quantity * Unit_Price == Total_Amount exists
        cols = list(cleaned_df.columns)
        qty_col = next((c for c in cols if any(k in c.lower() for k in ["qty", "quantity", "units"])), None)
        rate_col = next((c for c in cols if any(k in c.lower() for k in ["rate", "price", "unit_price"])), None)
        amt_col = next((c for c in cols if any(k in c.lower() for k in ["total", "amount", "invoice_total"])), None)

        if qty_col and rate_col and amt_col:
            for idx in cleaned_df.index:
                try:
                    q = float(cleaned_df.at[idx, qty_col])
                    r = float(cleaned_df.at[idx, rate_col])
                    actual_amt = float(cleaned_df.at[idx, amt_col])
                    expected_amt = round(q * r, 2)
                    if abs(actual_amt - expected_amt) > 0.05:
                        self.changelog.append({
                            "row_index": idx,
                            "column": amt_col,
                            "original_value": str(actual_amt),
                            "cleaned_value": str(expected_amt),
                            "rule_applied": f"Math Discrepancy Flag ({qty_col}*{rate_col} != {amt_col})",
                            "confidence": 0.90
                        })
                except Exception:
                    pass

        changelog_df = pd.DataFrame(self.changelog)
        return cleaned_df, changelog_df
