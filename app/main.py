# -*- coding: utf-8 -*-
"""
app/main.py
Spreadsheet-Sentinel: Self-Healing Data Hygiene & Universal Reconciliation Engine
Interactive Streamlit Application
Author: Vivek Kumar | TISS Mumbai M.Sc. in Analytics
"""

import os
import sys
import io
import time
import pandas as pd
import streamlit as st

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from profiler import DataProfiler
from healer import SelfHealingEngine
from reconciler import UniversalReconciler
from reporter import ReconciliationReporter

# Page Setup
st.set_page_config(
    page_title="Spreadsheet-Sentinel | Self-Healing Data Hygiene & Reconciliation",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Vivek's TISS Green #385522 + Slate Palette)
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.02rem;
        color: #475569;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 16px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.45rem;
        font-weight: 700;
        color: #385522;
    }
    .metric-label {
        font-size: 0.78rem;
        color: #64748B;
        text-transform: uppercase;
        font-weight: 600;
    }
    .badge-exact {
        background-color: #DEF7EC;
        color: #03543F;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .badge-var {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .badge-orphan {
        background-color: #FDE8E8;
        color: #9B1C1C;
        padding: 3px 8px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

DATA_RAW_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "raw"))

# ─── SIDEBAR CONFIGURATION ───────────────────────────────────────────────────
st.sidebar.markdown("## ⚙️ Operation & Scenario Controls")

scenario_options = {
    "💰 Finance: Bank Statement vs. ERP Ledger": "finance",
    "📦 Operations: Purchase Orders vs. Invoices": "operations",
    "👥 HR Ops: Biometric Logs vs. HRMS Roster": "hr",
    "📂 Custom File Upload": "custom"
}

selected_scenario_label = st.sidebar.selectbox("Select Enterprise Workflow", list(scenario_options.keys()))
scenario_key = scenario_options[selected_scenario_label]

fuzzy_threshold = st.sidebar.slider(
    "Fuzzy String Match Threshold (%)",
    min_value=60,
    max_value=100,
    value=80,
    help="Minimum token similarity required to match vendor/payee names."
)

amount_tolerance = st.sidebar.number_input(
    "Reconciliation Amount Tolerance (₹ / $)",
    min_value=0.0,
    max_value=100.0,
    value=1.0,
    step=0.5,
    help="Amounts differing within this tolerance are considered reconciled."
)

# Load Selected Scenario
df_a_raw = None
df_b_raw = None
sheet_a_name = "Table A"
sheet_b_name = "Table B"
default_key_a, default_key_b = "", ""
default_amt_a, default_amt_b = "", ""
default_desc_a, default_desc_b = "", ""

if scenario_key == "finance":
    fpath = os.path.join(DATA_RAW_DIR, "finance_bank_statement_vs_erp_ledger.xlsx")
    if os.path.exists(fpath):
        df_a_raw = pd.read_excel(fpath, sheet_name="Bank_Statement")
        df_b_raw = pd.read_excel(fpath, sheet_name="ERP_General_Ledger")
        sheet_a_name = "Bank_Statement"
        sheet_b_name = "ERP_General_Ledger"
        default_key_a, default_key_b = "Reference_No", "Match_Ref"
        default_amt_a, default_amt_b = "Amount", "Amount"
        default_desc_a, default_desc_b = "Description", "Account_Name"

elif scenario_key == "operations":
    fpath = os.path.join(DATA_RAW_DIR, "operations_po_vs_vendor_invoice.xlsx")
    if os.path.exists(fpath):
        df_a_raw = pd.read_excel(fpath, sheet_name="Purchase_Orders")
        df_b_raw = pd.read_excel(fpath, sheet_name="Vendor_Invoices")
        sheet_a_name = "Purchase_Orders"
        sheet_b_name = "Vendor_Invoices"
        default_key_a, default_key_b = "PO_Number", "PO_Ref"
        default_amt_a, default_amt_b = "Total_Amount", "Invoice_Total"
        default_desc_a, default_desc_b = "Vendor_Name", "Supplier"

elif scenario_key == "hr":
    fpath = os.path.join(DATA_RAW_DIR, "hr_biometric_vs_hrms_attendance.xlsx")
    if os.path.exists(fpath):
        df_a_raw = pd.read_excel(fpath, sheet_name="Biometric_Logs")
        df_b_raw = pd.read_excel(fpath, sheet_name="HRMS_Roster")
        sheet_a_name = "Biometric_Logs"
        sheet_b_name = "HRMS_Roster"
        default_key_a, default_key_b = "Card_ID", "Emp_Code"
        default_amt_a, default_amt_b = "Hours_Logged", "Scheduled_Hours"
        default_desc_a, default_desc_b = "Employee_Name", "Full_Name"

elif scenario_key == "custom":
    st.sidebar.markdown("### 📤 Upload Your Spreadsheets")
    up_a = st.sidebar.file_uploader("Upload Master / Table A (Excel or CSV)", type=["xlsx", "csv"], key="up_a")
    up_b = st.sidebar.file_uploader("Upload Counterparty / Table B (Excel or CSV)", type=["xlsx", "csv"], key="up_b")

    if up_a is not None:
        sheet_a_name = up_a.name
        df_a_raw = pd.read_excel(up_a) if up_a.name.endswith(".xlsx") else pd.read_csv(up_a)
    if up_b is not None:
        sheet_b_name = up_b.name
        df_b_raw = pd.read_excel(up_b) if up_b.name.endswith(".xlsx") else pd.read_csv(up_b)

# ─── MAIN HEADER ─────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🛡️ Spreadsheet-Sentinel</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Self-Healing Data Hygiene & Universal Multi-Table Reconciliation Engine · Vivek Kumar (TISS Mumbai)</div>', unsafe_allow_html=True)

if df_a_raw is None:
    st.info("👋 Select an enterprise scenario from the sidebar or upload custom spreadsheets to initiate the autonomous hygiene & reconciliation engine.")
    st.stop()

# Initialize Engines
profiler = DataProfiler()
healer = SelfHealingEngine()
reconciler = UniversalReconciler(fuzzy_threshold=fuzzy_threshold, amount_tolerance=amount_tolerance)
reporter = ReconciliationReporter()

# Run Profiling & Healing on Table A
profile_a = profiler.profile_dataframe(df_a_raw, sheet_a_name)
df_a_cleaned, changelog_a = healer.heal_dataframe(df_a_raw, profile_a)

# Run Profiling & Healing on Table B (if present)
profile_b = None
df_b_cleaned = None
changelog_b = None
if df_b_raw is not None:
    profile_b = profiler.profile_dataframe(df_b_raw, sheet_b_name)
    df_b_cleaned, changelog_b = healer.heal_dataframe(df_b_raw, profile_b)

# Combined Changelog
changelogs = [changelog_a]
if changelog_b is not None and not changelog_b.empty:
    changelogs.append(changelog_b)
combined_changelog = pd.concat(changelogs, ignore_index=True) if changelogs else pd.DataFrame()

# ─── TAB NAVIGATION ──────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "🧹 Tab 1: Single-Sheet Data Hygiene (Self-Healing)",
    "⚖️ Tab 2: Two-Table Universal Reconciliation",
    "📊 Tab 3: Executive Variance & AI Closing Brief"
])

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1: DATA HYGIENE & SELF-HEALING
# ═════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown(f"### 📋 Dataset Health Profile: **{sheet_a_name}**")

    # Scorecard Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{profile_a["health_score"]}%</div><div class="metric-label">Data Quality Score</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{profile_a["total_rows"]}</div><div class="metric-label">Total Ingested Rows</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{len(changelog_a)}</div><div class="metric-label">Self-Healed Cells</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-value">{profile_a["anomaly_count"]}</div><div class="metric-label">Anomalies Detected</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Anomaly Breakdown Table
    if profile_a["anomalies"]:
        with st.expander(f"⚠️ View {profile_a['anomaly_count']} Detected Anomaly Classes & Root Causes", expanded=False):
            st.dataframe(pd.DataFrame(profile_a["anomalies"]), use_container_width=True)

    # Side-by-Side Comparison
    col_raw, col_clean = st.columns(2)
    with col_raw:
        st.markdown(f"**Original Raw Data ({sheet_a_name})**")
        st.dataframe(df_a_raw, use_container_width=True, height=320)
    with col_clean:
        st.markdown(f"**Autonomous Self-Healed Data ({sheet_a_name})**")
        st.dataframe(df_a_cleaned, use_container_width=True, height=320)

    # Immutable Audit Changelog
    st.markdown("### 📜 Immutable Audit Changelog (Cell-Level Modifications)")
    if not changelog_a.empty:
        st.dataframe(changelog_a, use_container_width=True, height=220)
        csv_bytes = df_a_cleaned.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download Cleaned Dataset (CSV)",
            data=csv_bytes,
            file_name=f"cleaned_{sheet_a_name}.csv",
            mime="text/csv"
        )
    else:
        st.success("✅ Dataset is 100% clean. No cell-level modifications were required.")

# ═════════════════════════════════════════════════════════════════════════════
# TAB 2: TWO-TABLE UNIVERSAL RECONCILIATION
# ═════════════════════════════════════════════════════════════════════════════
with tab2:
    if df_b_cleaned is None:
        st.warning("Please provide or upload Table B to execute two-table reconciliation.")
    else:
        st.markdown(f"### ⚖️ Reconciling **{sheet_a_name}** with **{sheet_b_name}**")

        # Column Mapping Selectors
        with st.expander("🛠️ Key & Column Mapping Configuration", expanded=False):
            m1, m2 = st.columns(2)
            with m1:
                st.markdown(f"**{sheet_a_name} Columns**")
                cols_a = list(df_a_cleaned.columns)
                k_a = st.selectbox("Primary Match Key (Table A)", cols_a, index=cols_a.index(default_key_a) if default_key_a in cols_a else 0)
                amt_a = st.selectbox("Numeric / Amount Column (Table A)", [None] + cols_a, index=cols_a.index(default_amt_a)+1 if default_amt_a in cols_a else 0)
                desc_a = st.selectbox("Fuzzy Text / Payee Column (Table A)", [None] + cols_a, index=cols_a.index(default_desc_a)+1 if default_desc_a in cols_a else 0)
            with m2:
                st.markdown(f"**{sheet_b_name} Columns**")
                cols_b = list(df_b_cleaned.columns)
                k_b = st.selectbox("Primary Match Key (Table B)", cols_b, index=cols_b.index(default_key_b) if default_key_b in cols_b else 0)
                amt_b = st.selectbox("Numeric / Amount Column (Table B)", [None] + cols_b, index=cols_b.index(default_amt_b)+1 if default_amt_b in cols_b else 0)
                desc_b = st.selectbox("Fuzzy Text / Payee Column (Table B)", [None] + cols_b, index=cols_b.index(default_desc_b)+1 if default_desc_b in cols_b else 0)

        # Run Reconciliation
        rec_results = reconciler.reconcile(
            df_a_cleaned, df_b_cleaned,
            key_a=k_a, key_b=k_b,
            amt_col_a=amt_a, amt_col_b=amt_b,
            fuzzy_text_col_a=desc_a, fuzzy_text_col_b=desc_b
        )

        metrics = rec_results["summary_metrics"]
        reconciled_df = rec_results["reconciled_df"]
        orphans_a_df = rec_results["orphans_a_df"]
        orphans_b_df = rec_results["orphans_b_df"]

        # Executive Metric Cards
        rc1, rc2, rc3, rc4 = st.columns(4)
        with rc1:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{metrics["reconciliation_rate_pct"]}%</div><div class="metric-label">Reconciliation Rate</div></div>', unsafe_allow_html=True)
        with rc2:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{metrics["reconciled_count"]}</div><div class="metric-label">Matched Records</div></div>', unsafe_allow_html=True)
        with rc3:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{metrics["value_variance_count"]}</div><div class="metric-label">Value Variances</div></div>', unsafe_allow_html=True)
        with rc4:
            st.markdown(f'<div class="metric-card"><div class="metric-value">₹ {metrics["total_net_exposure"]:,}</div><div class="metric-label">Net Unreconciled Risk</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Reconciled Matches Table
        st.markdown("#### 🔗 Reconciled Transactions & Variances")
        if not reconciled_df.empty:
            st.dataframe(reconciled_df, use_container_width=True, height=280)
        else:
            st.warning("No records matched between the two tables.")

        # Orphans Table
        oc1, oc2 = st.columns(2)
        with oc1:
            st.markdown(f"**Orphans in {sheet_a_name} ({len(orphans_a_df)} records)**")
            st.dataframe(orphans_a_df, use_container_width=True, height=200)
        with oc2:
            st.markdown(f"**Orphans in {sheet_b_name} ({len(orphans_b_df)} records)**")
            st.dataframe(orphans_b_df, use_container_width=True, height=200)

        # 1-Click Excel Workbook Export
        st.markdown("---")
        out_excel_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "outputs", f"reconciled_{scenario_key}.xlsx"))
        reporter.export_reconciliation_workbook(
            out_excel_path,
            df_a_cleaned, df_b_cleaned,
            reconciled_df, orphans_a_df, orphans_b_df,
            combined_changelog, metrics
        )

        with open(out_excel_path, "rb") as f:
            excel_bytes = f.read()

        st.download_button(
            label="📥 Download Complete 6-Tab Formatted Excel Reconciliation Workbook (.xlsx)",
            data=excel_bytes,
            file_name=f"Reconciliation_Report_{scenario_key}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 3: EXECUTIVE SUMMARY & AI CLOSING BRIEF
# ═════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 📑 Period-End Operational Closing Brief")

    brief_md = f"""
    #### Executive Summary & Governance Readout
    - **Operational Domain:** `{selected_scenario_label}`
    - **Master Table ({sheet_a_name}):** {profile_a['total_rows']} total entries ingested with an initial Data Quality Score of **{profile_a['health_score']}%**.
    - **Autonomous Remediation:** The self-healing engine executed **{len(combined_changelog)} cell-level corrections** (standardizing date serials, stripping Whitespace, and re-casting float-corrupted identifiers) with 100% audit log coverage.
    - **Reconciliation Performance:**
      - Successfully reconciled **{metrics['reconciliation_rate_pct'] if df_b_cleaned is not None else 'N/A'}%** of total transaction records.
      - **{metrics['reconciled_count'] if df_b_cleaned is not None else 0}** entries matched via exact key / token-set fuzzy matching.
      - Identified **{metrics['value_variance_count'] if df_b_cleaned is not None else 0} value variances** representing an absolute variance exposure of **₹ {metrics['variance_exposure_amount'] if df_b_cleaned is not None else 0:,}**.
      - Identified **{metrics['orphans_table_a_count'] if df_b_cleaned is not None else 0} orphan items** in `{sheet_a_name}` and **{metrics['orphans_table_b_count'] if df_b_cleaned is not None else 0} orphan items** in `{sheet_b_name}`.
    
    #### Management Recommendations & Risk Mitigations
    1. **Immediate Escalation:** Investigate the `{metrics['orphans_table_b_count'] if df_b_cleaned is not None else 0}` unrecorded counterparty entries to prevent unbilled expenses or audit liabilities.
    2. **Tolerance Adjudication:** Review the `{metrics['value_variance_count'] if df_b_cleaned is not None else 0}` value variances against authorized tolerance limits (current threshold: ₹{amount_tolerance:.2f}).
    3. **ERP Upstream Validation:** Implement schema constraint checks at POS/system entry points to eliminate trailing float conversions (`.0`) at the source.
    """

    st.markdown(brief_md)
