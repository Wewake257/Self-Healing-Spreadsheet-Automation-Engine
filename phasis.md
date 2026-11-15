# Implementation Roadmap & Phases (Phasis)
## Project: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine

- [x] **Phase 1: Project Architecture & Specification**
  - [x] Create PRD, Architecture, Rules, Design, Memory specs
  - [x] Set up folder structure (`src/`, `app/`, `data/`, `tests/`, `docs/`)
  - [x] Define requirements and environment

- [ ] **Phase 2: Data Synthesis & Authentic Messy Datasets**
  - [ ] Generate Scenario 1: Finance (Bank Statement vs. General Ledger)
  - [ ] Generate Scenario 2: Operations (Warehouse Purchase Orders vs. Vendor Invoices)
  - [ ] Generate Scenario 3: HR Operations (Biometric Access Telemetry vs. HRMS Roster)

- [ ] **Phase 3: Core Algorithmic Engineering (`src/`)**
  - [ ] Implement `src/profiler.py` (12 anomaly detection rules)
  - [ ] Implement `src/healer.py` (autonomous cleaning & audit changelog)
  - [ ] Implement `src/reconciler.py` (exact + fuzzy matching, variance math)
  - [ ] Implement `src/reporter.py` (multi-tab formatted Excel export)

- [ ] **Phase 4: Automated Testing & Verification**
  - [ ] Write unit tests in `tests/test_engine.py`
  - [ ] Verify 100% test pass rate on all 3 enterprise scenarios

- [ ] **Phase 5: Interactive Streamlit Web Application (`app/main.py`)**
  - [ ] Build branded dashboard with TISS green (`#385522`) / corporate styling
  - [ ] Tab 1: Single Sheet Self-Healing Mode + Health Scorecards
  - [ ] Tab 2: Two-Table Universal Reconciliation Mode
  - [ ] Tab 3: Executive Variance & AI Insights Brief
  - [ ] Export buttons for cleaned CSVs, Changelogs, and Reconciled Excel Workbooks

- [ ] **Phase 6: Project Packaging & Portfolio Documentation**
  - [ ] Write comprehensive institutional `README.md`
  - [ ] Author `docs/one-pager.md` and `docs/interview-script.md`
  - [ ] Document in Master Portfolio and CV projects
