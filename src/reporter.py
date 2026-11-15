# -*- coding: utf-8 -*-
"""
src/reporter.py
Executive Report & Multi-Tab Styled Excel Exporter
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import os
import pandas as pd
from typing import Dict, Any, Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ReconciliationReporter:
    """
    Compiles cleaned datasets, reconciliation matrices, and changelogs into an
    institutionally styled multi-tab Excel workbook using openpyxl.
    """

    def __init__(self, brand_color: str = "385522", accent_color: str = "C5DFB3"):
        self.brand_color = brand_color
        self.accent_color = accent_color

    def _style_worksheet(self, ws, title: str):
        """Applies executive styling, auto-column widths, and header styles."""
        header_fill = PatternFill(start_color=self.brand_color, end_color=self.brand_color, fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        thin_border = Border(
            left=Side(style='thin', color="E2E8F0"),
            right=Side(style='thin', color="E2E8F0"),
            top=Side(style='thin', color="E2E8F0"),
            bottom=Side(style='thin', color="E2E8F0")
        )

        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

            # Auto width
            max_len = max(len(str(ws.cell(row=r, column=col_idx).value or '')) for r in range(1, ws.max_row + 1))
            col_letter = get_column_letter(col_idx)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

        # Style data rows
        for row in range(2, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                c = ws.cell(row=row, column=col)
                c.border = thin_border
                c.font = Font(name="Calibri", size=10)
                if isinstance(c.value, float):
                    c.number_format = '#,##0.00'

    def export_reconciliation_workbook(
        self,
        output_filepath: str,
        df_a_cleaned: pd.DataFrame,
        df_b_cleaned: pd.DataFrame,
        reconciled_df: pd.DataFrame,
        orphans_a_df: pd.DataFrame,
        orphans_b_df: pd.DataFrame,
        changelog_df: pd.DataFrame,
        metrics: Dict[str, Any]
    ) -> str:
        """
        Builds the 6-tab executive Excel workbook.
        """
        wb = openpyxl.Workbook()
        # Remove default sheet
        wb.remove(wb.active)

        # Tab 1: Executive Summary
        ws_sum = wb.create_sheet(title="Executive_Summary")
        ws_sum.views.sheetView[0].showGridLines = True
        ws_sum.append(["KPI Parameter", "Metric Value", "Analytical Interpretation"])
        ws_sum.append(["Reconciliation Rate", f"{metrics.get('reconciliation_rate_pct', 0)}%", "Percentage of Table A transactions successfully matched"])
        ws_sum.append(["Matched Transactions", metrics.get('reconciled_count', 0), "Exact or high-confidence fuzzy matched records"])
        ws_sum.append(["Value Variances Detected", metrics.get('value_variance_count', 0), "Key matched but amount differs beyond tolerance"])
        ws_sum.append(["Table A Orphans (Unmatched)", metrics.get('orphans_table_a_count', 0), "Records in Master not found in Counterparty table"])
        ws_sum.append(["Table B Orphans (Unmatched)", metrics.get('orphans_table_b_count', 0), "Records in Counterparty not found in Master table"])
        ws_sum.append(["Net Variance Exposure", f"₹ {metrics.get('variance_exposure_amount', 0):,}", "Total delta dollar/rupee discrepancy"])
        ws_sum.append(["Total Unreconciled Risk Exposure", f"₹ {metrics.get('total_net_exposure', 0):,}", "Net exposure across variances and orphan items"])
        self._style_worksheet(ws_sum, "Executive_Summary")

        # Tab 2: Reconciled Transactions
        if not reconciled_df.empty:
            ws_rec = wb.create_sheet(title="Reconciled_Matches")
            for r in [list(reconciled_df.columns)] + reconciled_df.values.tolist():
                ws_rec.append(r)
            self._style_worksheet(ws_rec, "Reconciled_Matches")

        # Tab 3: Table A Orphans
        if not orphans_a_df.empty:
            ws_oa = wb.create_sheet(title="Orphans_Table_A")
            for r in [list(orphans_a_df.columns)] + orphans_a_df.values.tolist():
                ws_oa.append(r)
            self._style_worksheet(ws_oa, "Orphans_Table_A")

        # Tab 4: Table B Orphans
        if not orphans_b_df.empty:
            ws_ob = wb.create_sheet(title="Orphans_Table_B")
            for r in [list(orphans_b_df.columns)] + orphans_b_df.values.tolist():
                ws_ob.append(r)
            self._style_worksheet(ws_ob, "Orphans_Table_B")

        # Tab 5: Cleaned Table A
        if not df_a_cleaned.empty:
            ws_a = wb.create_sheet(title="Cleaned_Source_A")
            for r in [list(df_a_cleaned.columns)] + df_a_cleaned.values.tolist():
                ws_a.append(r)
            self._style_worksheet(ws_a, "Cleaned_Source_A")

        # Tab 6: Cleaned Table B
        if not df_b_cleaned.empty:
            ws_b = wb.create_sheet(title="Cleaned_Source_B")
            for r in [list(df_b_cleaned.columns)] + df_b_cleaned.values.tolist():
                ws_b.append(r)
            self._style_worksheet(ws_b, "Cleaned_Source_B")

        # Tab 7: Audit Changelog
        if not changelog_df.empty:
            ws_cl = wb.create_sheet(title="Audit_Changelog")
            for r in [list(changelog_df.columns)] + changelog_df.values.tolist():
                ws_cl.append(r)
            self._style_worksheet(ws_cl, "Audit_Changelog")

        os.makedirs(os.path.dirname(output_filepath), exist_ok=True)
        wb.save(output_filepath)
        return output_filepath
