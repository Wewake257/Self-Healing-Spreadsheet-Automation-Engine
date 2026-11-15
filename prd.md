# Product Requirements Document (PRD)
## Project Name: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine
**Codename:** Spreadsheet-Sentinel  
**Author:** Vivek Kumar | M.Sc. in Analytics, Tata Institute of Social Sciences (TISS), Mumbai  
**Target Roles:** AI Automation Consultant, Enterprise Solutions Architect, MIS & Analytics Lead  
**Classification:** Universal Cross-Departmental Enterprise Decision System  

---

### 1. Executive Summary & Problem Statement
In enterprise environments across Finance, HR, Supply Chain, and Sales, operational analysts spend **15–25 hours per week** manually cleaning corrupted spreadsheets and reconciling discrepancies across disparate operational systems (e.g., Bank Statement vs. ERP Ledger, POS Sales vs. Inventory Master, Biometric Logs vs. HRMS). 

Common failure modes include:
- **Corrupted Identifiers:** Phone numbers, GSTINs, and employee IDs cast as floating-point decimals (`"9810234567.0"`).
- **Date Format Fragmentation:** Mixed date formats (`DD-MM-YYYY`, `YYYY/MM/DD`, `MM/DD/YYYY`, serial timestamps) within a single column breaking lookup logic.
- **String Drift & Typos:** Inconsistent vendor/client casing, trailing spaces, and character variances preventing standard VLOOKUP / XLOOKUP matching.
- **Mathematical Inconsistency:** Row-level multiplication mismatches (`Quantity * Unit_Price != Total_Amount`) due to manual overwrites.
- **Unreconciled Variance Exposure:** Lack of automated cross-table matching creating financial risk, delayed period-end closings, and audit penalties.

### 2. Proposed Solution
An autonomous, rule-driven and AI-assisted data hygiene and reconciliation platform that:
1. **Profiles & Scores Dataset Health:** Automatically detects 12+ anomaly classes and computes a standardized Data Quality Score (0–100%).
2. **Applies Self-Healing Transformations:** Deterministically repairs corrupted types, dates, whitespaces, and mathematical mismatches without human intervention.
3. **Generates an Auditable Changelog:** Records every modified cell with `row_id`, `column`, `old_value`, `new_value`, `rule_applied`, and `confidence`.
4. **Executes Multi-Table Fuzzy Reconciliation:** Matches records across disparate source tables using exact keys and token-set fuzzy matching (RapidFuzz), segregating records into **Matched**, **Value Variance**, and **Unreconciled Orphans**.
5. **Produces Executive Deliverables:** One-click generation of multi-tab formatted Excel audit workbooks, executive variance summaries, and PDF briefs.

### 3. User Personas
- **The Finance & Accounts Manager:** Reconciles monthly bank statements against ERP general ledger entries.
- **The Operations / MIS Lead:** Harmonizes multi-branch daily sales, inventory levels, and supplier POs.
- **The HR Operations Analyst:** Audits biometric punch telemetry against HRMS rosters.
- **The Management Consultant:** Standardizes messy client data dumps during diagnostic engagements.

### 4. Success Metrics
- **Processing Speed:** < 2.5 seconds to profile, clean, and reconcile 5,000+ rows.
- **Reconciliation Precision:** >= 98.5% precision on fuzzy match thresholds (>= 85% token similarity).
- **Auditability:** 100% cell modification traceability via an immutable changelog.
- **Manual Effort Reduction:** Reduces routine period-end reconciliation time by > 80%.
