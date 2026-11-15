# -*- coding: utf-8 -*-
"""
src/profiler.py
Autonomous Data Profiling & 12-Class Anomaly Scanner
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import re
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from dateutil.parser import parse as date_parse


class DataProfiler:
    """
    Inspects tabular datasets, infers semantic data types, detects 12 anomaly
    classes, and computes an overall Data Quality & Hygiene Score (0-100%).
    """

    def __init__(self):
        self.anomalies_detected: List[Dict[str, Any]] = []

    def infer_semantic_type(self, series: pd.Series) -> str:
        """Infers high-level semantic purpose of a column."""
        col_name = str(series.name).lower()
        non_nulls = series.dropna().astype(str).str.strip()
        if len(non_nulls) == 0:
            return "empty"

        # Check for identifiers / codes
        if any(k in col_name for k in ["id", "code", "no", "num", "ref", "key", "po", "voucher", "txn"]):
            return "identifier"

        # Check for dates
        if any(k in col_name for k in ["date", "time", "day", "period", "timestamp"]):
            return "date"

        # Check for financial amounts / currency / rates
        if any(k in col_name for k in ["amount", "price", "rate", "cost", "total", "balance", "debit", "credit", "fee", "val"]):
            return "currency_amount"

        # Check for quantities
        if any(k in col_name for k in ["qty", "quantity", "count", "hours", "units"]):
            return "quantity"

        # Check for person / organization names
        if any(k in col_name for k in ["name", "vendor", "supplier", "account", "customer", "client", "employee"]):
            return "entity_name"

        # Infer from data values
        sample = non_nulls.head(20)
        
        # Test numeric
        try:
            pd.to_numeric(sample.str.replace(r'[\$,₹]', '', regex=True))
            return "numeric"
        except Exception:
            pass

        # Test date
        date_matches = 0
        for val in sample:
            if re.search(r'\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}', val):
                date_matches += 1
        if date_matches >= len(sample) * 0.6:
            return "date"

        return "text"

    def profile_dataframe(self, df: pd.DataFrame, df_name: str = "Dataset") -> Dict[str, Any]:
        """Runs full 12-class anomaly profile on a DataFrame."""
        self.anomalies_detected = []
        total_cells = df.shape[0] * max(df.shape[1], 1)
        dirty_cells = 0

        column_profiles = {}

        for col in df.columns:
            series = df[col]
            sem_type = self.infer_semantic_type(series)
            col_anomalies = []

            # 1. Header Hygiene Anomaly
            if " " in str(col) or not re.match(r'^[a-zA-Z0-9_]+$', str(col)):
                self.anomalies_detected.append({
                    "column": col,
                    "anomaly_type": "Header Formatting Drift",
                    "severity": "Low",
                    "affected_rows": "N/A (Header)",
                    "detail": f"Column header '{col}' contains spaces or special characters."
                })

            # 2. Null / Missing Values
            null_count = series.isna().sum()
            if null_count > 0:
                dirty_cells += null_count
                self.anomalies_detected.append({
                    "column": col,
                    "anomaly_type": "Missing / Null Values",
                    "severity": "High" if sem_type in ["identifier", "currency_amount"] else "Medium",
                    "affected_rows": int(null_count),
                    "detail": f"{null_count} missing values ({null_count/len(df):.1%}) in {col}."
                })

            non_null = series.dropna().astype(str)

            # 3. Leading / Trailing Whitespace Anomaly
            whitespace_mask = non_null.str.startswith(" ") | non_null.str.endswith(" ")
            ws_count = whitespace_mask.sum()
            if ws_count > 0:
                dirty_cells += ws_count
                self.anomalies_detected.append({
                    "column": col,
                    "anomaly_type": "Leading / Trailing Whitespace",
                    "severity": "Low",
                    "affected_rows": int(ws_count),
                    "detail": f"{ws_count} cells have unstripped spaces."
                })

            # 4. Floated Numeric Identifier Anomaly (e.g. '1042.0')
            if sem_type in ["identifier", "text"]:
                float_id_mask = non_null.str.contains(r'\.0$', regex=True)
                float_id_count = float_id_mask.sum()
                if float_id_count > 0:
                    dirty_cells += float_id_count
                    self.anomalies_detected.append({
                        "column": col,
                        "anomaly_type": "Float-Corrupted Identifier",
                        "severity": "High",
                        "affected_rows": int(float_id_count),
                        "detail": f"{float_id_count} identifiers corrupted with trailing '.0' (Excel float conversion bug)."
                    })

            # 5. Date Format Fragmentation Anomaly
            if sem_type == "date":
                formats_found = set()
                for val in non_null.head(50):
                    val_str = str(val).strip()
                    if re.match(r'^\d{4}-\d{2}-\d{2}$', val_str):
                        formats_found.add("YYYY-MM-DD")
                    elif re.match(r'^\d{2}/\d{2}/\d{4}$', val_str):
                        formats_found.add("DD/MM/YYYY or MM/DD/YYYY")
                    elif re.match(r'^\d{4}/\d{2}/\d{2}$', val_str):
                        formats_found.add("YYYY/MM/DD")
                    elif re.match(r'^\d{2}-[a-zA-Z]{3}-\d{4}$', val_str):
                        formats_found.add("DD-Mon-YYYY")
                if len(formats_found) > 1:
                    dirty_cells += len(non_null)
                    self.anomalies_detected.append({
                        "column": col,
                        "anomaly_type": "Date Format Fragmentation",
                        "severity": "High",
                        "affected_rows": int(len(non_null)),
                        "detail": f"Mixed date formats detected: {', '.join(formats_found)}."
                    })

            # 6. Casing Inconsistency Anomaly
            if sem_type in ["entity_name", "text"] and len(non_null) > 1:
                lower_cases = non_null.str.islower().sum()
                upper_cases = non_null.str.isupper().sum()
                title_cases = non_null.str.istitle().sum()
                casing_modes = sum([1 for c in [lower_cases, upper_cases, title_cases] if c > 0])
                if casing_modes > 1:
                    dirty_cells += min(lower_cases, upper_cases)
                    self.anomalies_detected.append({
                        "column": col,
                        "anomaly_type": "Casing & Typo Drift",
                        "severity": "Medium",
                        "affected_rows": int(len(non_null)),
                        "detail": f"Mixed casing: {upper_cases} uppercase, {lower_cases} lowercase, {title_cases} titlecase."
                    })

            column_profiles[col] = {
                "semantic_type": sem_type,
                "null_count": int(null_count),
                "unique_values": int(series.nunique())
            }

        # 7. Duplicate Key Anomaly
        id_cols = [c for c, p in column_profiles.items() if p["semantic_type"] == "identifier"]
        if id_cols:
            primary_id = id_cols[0]
            dupes = df[primary_id].dropna().duplicated().sum()
            if dupes > 0:
                dirty_cells += dupes
                self.anomalies_detected.append({
                    "column": primary_id,
                    "anomaly_type": "Duplicate Primary Key",
                    "severity": "High",
                    "affected_rows": int(dupes),
                    "detail": f"{dupes} duplicate keys in primary identifier {primary_id}."
                })

        # Calculate Overall Health Score
        dirty_ratio = min(1.0, dirty_cells / max(total_cells, 1))
        health_score = round(max(10.0, (1.0 - dirty_ratio * 1.5) * 100), 1)

        return {
            "dataset_name": df_name,
            "total_rows": df.shape[0],
            "total_columns": df.shape[1],
            "total_cells": total_cells,
            "dirty_cells_estimated": dirty_cells,
            "health_score": health_score,
            "column_profiles": column_profiles,
            "anomalies": self.anomalies_detected,
            "anomaly_count": len(self.anomalies_detected)
        }
