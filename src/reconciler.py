# -*- coding: utf-8 -*-
"""
src/reconciler.py
Two-Table Multi-Source Fuzzy Reconciliation Engine
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional
from rapidfuzz import fuzz


class UniversalReconciler:
    """
    Reconciles records across two disparate enterprise tables using exact key matching,
    fuzzy string distance (RapidFuzz), and numerical variance tolerance testing.
    """

    def __init__(self, fuzzy_threshold: float = 80.0, amount_tolerance: float = 1.0):
        self.fuzzy_threshold = fuzzy_threshold
        self.amount_tolerance = amount_tolerance

    def reconcile(
        self,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame,
        key_a: str,
        key_b: str,
        amt_col_a: Optional[str] = None,
        amt_col_b: Optional[str] = None,
        fuzzy_text_col_a: Optional[str] = None,
        fuzzy_text_col_b: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes complete reconciliation between df_a and df_b.
        """
        matched_records = []
        matched_indices_a = set()
        matched_indices_b = set()

        # Normalize keys for matching
        a_keys = df_a[key_a].astype(str).str.strip().str.upper()
        b_keys = df_b[key_b].astype(str).str.strip().str.upper()

        b_key_to_idx = {k: idx for idx, k in b_keys.items()}

        # ─── STAGE 1: EXACT KEY MATCHING ─────────────────────────────────────
        for idx_a, k_a in a_keys.items():
            if k_a in b_key_to_idx:
                idx_b = b_key_to_idx[k_a]
                matched_indices_a.add(idx_a)
                matched_indices_b.add(idx_b)

                val_a = float(df_a.at[idx_a, amt_col_a]) if amt_col_a and pd.notna(df_a.at[idx_a, amt_col_a]) else 0.0
                val_b = float(df_b.at[idx_b, amt_col_b]) if amt_col_b and pd.notna(df_b.at[idx_b, amt_col_b]) else 0.0
                delta = round(val_a - val_b, 2)

                if abs(delta) <= self.amount_tolerance:
                    status = "MATCHED_EXACT"
                else:
                    status = "VALUE_VARIANCE"

                record = {
                    "Match_Type": "Exact Key",
                    "Status": status,
                    "Key_Value": k_a,
                    "Amount_Table_A": val_a,
                    "Amount_Table_B": val_b,
                    "Variance_Amount": delta,
                    "Similarity_Score": 100.0,
                    "Index_A": idx_a,
                    "Index_B": idx_b
                }
                # Attach extra descriptor fields
                if fuzzy_text_col_a:
                    record["Desc_A"] = df_a.at[idx_a, fuzzy_text_col_a]
                if fuzzy_text_col_b:
                    record["Desc_B"] = df_b.at[idx_b, fuzzy_text_col_b]

                matched_records.append(record)

        # ─── STAGE 2: RESIDUAL FUZZY STRING MATCHING ──────────────────────────
        unmatched_a = [i for i in df_a.index if i not in matched_indices_a]
        unmatched_b = [i for i in df_b.index if i not in matched_indices_b]

        if fuzzy_text_col_a and fuzzy_text_col_b and unmatched_a and unmatched_b:
            for idx_a in unmatched_a:
                str_a = str(df_a.at[idx_a, fuzzy_text_col_a]).strip().lower()
                best_score = 0.0
                best_idx_b = None

                for idx_b in unmatched_b:
                    if idx_b in matched_indices_b:
                        continue
                    str_b = str(df_b.at[idx_b, fuzzy_text_col_b]).strip().lower()
                    score = fuzz.token_set_ratio(str_a, str_b)
                    if score > best_score:
                        best_score = score
                        best_idx_b = idx_b

                if best_score >= self.fuzzy_threshold and best_idx_b is not None:
                    matched_indices_a.add(idx_a)
                    matched_indices_b.add(best_idx_b)

                    val_a = float(df_a.at[idx_a, amt_col_a]) if amt_col_a and pd.notna(df_a.at[idx_a, amt_col_a]) else 0.0
                    val_b = float(df_b.at[best_idx_b, amt_col_b]) if amt_col_b and pd.notna(df_b.at[best_idx_b, amt_col_b]) else 0.0
                    delta = round(val_a - val_b, 2)

                    matched_records.append({
                        "Match_Type": "Fuzzy Text Match",
                        "Status": "MATCHED_FUZZY" if abs(delta) <= self.amount_tolerance else "VALUE_VARIANCE",
                        "Key_Value": f"{df_a.at[idx_a, key_a]} ~ {df_b.at[best_idx_b, key_b]}",
                        "Amount_Table_A": val_a,
                        "Amount_Table_B": val_b,
                        "Variance_Amount": delta,
                        "Similarity_Score": round(best_score, 1),
                        "Desc_A": df_a.at[idx_a, fuzzy_text_col_a],
                        "Desc_B": df_b.at[best_idx_b, fuzzy_text_col_b],
                        "Index_A": idx_a,
                        "Index_B": best_idx_b
                    })

        # ─── STAGE 3: SEGREGATE ORPHANS & EXCEPTIONS ──────────────────────────
        orphans_a_indices = [i for i in df_a.index if i not in matched_indices_a]
        orphans_b_indices = [i for i in df_b.index if i not in matched_indices_b]

        orphans_a_df = df_a.loc[orphans_a_indices].copy()
        orphans_b_df = df_b.loc[orphans_b_indices].copy()

        reconciled_df = pd.DataFrame(matched_records)

        # ─── STAGE 4: EXECUTIVE KPI CALCULATIONS ──────────────────────────────
        total_a = len(df_a)
        total_b = len(df_b)
        matched_count = len(reconciled_df[reconciled_df["Status"].isin(["MATCHED_EXACT", "MATCHED_FUZZY"])]) if not reconciled_df.empty else 0
        variance_count = len(reconciled_df[reconciled_df["Status"] == "VALUE_VARIANCE"]) if not reconciled_df.empty else 0
        orphan_a_count = len(orphans_a_df)
        orphan_b_count = len(orphans_b_df)

        reconciliation_rate = round((matched_count / max(total_a, 1)) * 100, 1)

        total_var_amt = abs(reconciled_df["Variance_Amount"]).sum() if not reconciled_df.empty else 0.0
        orphan_a_amt = orphans_a_df[amt_col_a].sum() if (amt_col_a and not orphans_a_df.empty) else 0.0
        orphan_b_amt = orphans_b_df[amt_col_b].sum() if (amt_col_b and not orphans_b_df.empty) else 0.0
        net_exposure = round(total_var_amt + orphan_a_amt + orphan_b_amt, 2)

        return {
            "summary_metrics": {
                "total_records_a": total_a,
                "total_records_b": total_b,
                "reconciled_count": matched_count,
                "value_variance_count": variance_count,
                "orphans_table_a_count": orphan_a_count,
                "orphans_table_b_count": orphan_b_count,
                "reconciliation_rate_pct": reconciliation_rate,
                "variance_exposure_amount": round(total_var_amt, 2),
                "orphan_a_exposure": round(orphan_a_amt, 2),
                "orphan_b_exposure": round(orphan_b_amt, 2),
                "total_net_exposure": net_exposure
            },
            "reconciled_df": reconciled_df,
            "orphans_a_df": orphans_a_df,
            "orphans_b_df": orphans_b_df
        }
