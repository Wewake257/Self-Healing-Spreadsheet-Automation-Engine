# Project Rules & Standards
## Project: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine

1. **Deterministic Data Integrity:**
   - Never invent or fabricate data. All cleaning transformations must follow auditable, deterministic mathematical and regex rules.
   - Any modification must be explicitly logged in the `audit_changelog`.

2. **Non-Destructive Processing:**
   - Raw data files are never overwritten in-place.
   - Cleaned outputs and audit workbooks are saved to `data/processed/` or exported via user download.

3. **Performance Standards:**
   - Sub-3 second execution for datasets up to 10,000 rows.
   - Vectorized Pandas / NumPy operations preferred over iterative row-by-row loops.

4. **Security & Privacy:**
   - Zero external cloud/API transmission of proprietary financial, payroll, or operational spreadsheet data.
   - All profiling, cleaning, and reconciliation logic executes 100% locally on-premise.

5. **Code Quality:**
   - Type hints on all functions and classes.
   - Modular separation between profiler, healer, reconciler, reporter, and UI.
   - 100% passing unit tests in `tests/`.
