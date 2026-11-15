# System Architecture & Technical Specifications
## Project: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine

---

### 1. High-Level System Architecture

```mermaid
flowchart TD
    subgraph Ingestion Layer
        F1[Source File A: Primary / Master Table<br/>Excel / CSV]
        F2[Source File B: Secondary / Counterparty Table<br/>Excel / CSV]
    end

    subgraph Profiler Module (src/profiler.py)
        P1[Semantic Column Type Detection]
        P2[12-Class Anomaly Scanner<br/>Dates, Floats, Whitespace, Math Mismatch]
        P3[Dataset Quality Scorecard Generator]
    end

    subgraph Self-Healing Module (src/healer.py)
        H1[Type Re-casting Engine]
        H2[Universal Multi-Format Date Parser]
        H3[String Normalizer & Casing Harmonizer]
        H4[Row-Level Mathematical Verifier]
        H5[Immutable Audit Changelog Generator]
    end

    subgraph Reconciliation Engine (src/reconciler.py)
        R1[Exact Primary Key Matching]
        R2[Fuzzy Token-Set Ratio Matcher<br/>RapidFuzz / TheFuzz]
        R3[Variance & Tolerance Evaluator]
        R4[Orphan & Exception Segregator]
    end

    subgraph Presentation & Reporting (src/reporter.py + app/main.py)
        UI[Interactive Streamlit Dashboard]
        XLS[Multi-Tab Formatted Excel Workbook]
        SUM[Executive Variance & Risk Summary]
    end

    F1 --> P1
    F2 --> P1
    P1 --> P2 --> P3
    P2 --> H1 --> H2 --> H3 --> H4 --> H5
    H5 --> R1 --> R2 --> R3 --> R4
    R4 --> UI
    R4 --> XLS
    R4 --> SUM
```

---

### 2. Module Specifications

#### 2.1 `src/profiler.py`
- **Class:** `DataProfiler`
- **Capabilities:**
  - Scans tabular schemas and detects semantic types (Currency, Phone, Email, Dates, Identifiers, Names, Amounts).
  - Detects 12 anomaly categories:
    1. Float-corrupted IDs (e.g. `1024.0` in ID/phone columns)
    2. Date formatting fragmentation (mixed delimiters `-`, `/`, `.`)
    3. Leading/trailing whitespace
    4. Casing inconsistency (e.g. `HDFC Bank` vs `hdfc bank` vs `HDFC BANK`)
    5. Special character corruption
    6. Missing / Null values in mandatory keys
    7. Duplicate primary keys
    8. Mathematical row mismatches (`Qty * Rate != Amount`)
    9. Negative values in non-negative columns
    10. Zero-variance / constant columns
    11. Extreme numerical outliers (Z-score > 3.5)
    12. Column header anomalies (embedded spaces, unstandardized symbols)

#### 2.2 `src/healer.py`
- **Class:** `SelfHealingEngine`
- **Capabilities:**
  - Executes non-destructive transformations on DataFrames.
  - Generates a granular `audit_changelog` DataFrame with schema:
    `[row_idx, column, original_value, cleaned_value, rule_applied, confidence]`
  - Normalizes headers to standard snake_case.

#### 2.3 `src/reconciler.py`
- **Class:** `UniversalReconciler`
- **Capabilities:**
  - Performs 2-stage matching:
    1. **Exact Key Matching:** High-speed dictionary join on cleaned keys.
    2. **Fuzzy String Matching:** Token Sort / Token Set ratio via `rapidfuzz` for residual records with configurable similarity threshold (default 85%).
  - Evaluates numerical variance on metric columns (e.g., `Amount_A - Amount_B`), flagging entries within or outside dollar/rupee tolerance thresholds.
  - Classifies records into 4 distinct sets:
    - **Fully Reconciled (Matched & Zero Variance)**
    - **Reconciled with Value Variance (Key matches, amounts differ)**
    - **Orphan in Table A (Unmatched in counterparty table)**
    - **Orphan in Table B (Unmatched in master table)**

#### 2.4 `src/reporter.py`
- **Class:** `ReconciliationReporter`
- **Capabilities:**
  - Compiles an openpyxl multi-tab Excel workbook with corporate styling, column auto-sizing, header styling, and conditional formatting.
  - Emits summary markdown metrics for C-suite readout.

#### 2.5 `app/main.py`
- Interactive Streamlit frontend featuring single-sheet hygiene audit, 2-table reconciliation waterfall, interactive data tables, anomaly charts, and 1-click downloads.
