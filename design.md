# Design System & UI Specification
## Project: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine

### 1. Visual Theme & Palette
- **Primary Brand Color:** `#385522` (TISS Forest Green)
- **Secondary Accent:** `#1E293B` (Corporate Navy Slate)
- **Sub-headers & Highlights:** `#C5DFB3` (Sage Light Green)
- **Card Backgrounds:** `#F8FAFC` (Slate Tint)
- **Alert / Variance Badges:**
  - Matched: `#10B981` (Emerald Green)
  - Variance: `#F59E0B` (Amber Warning)
  - Orphan / Anomaly: `#EF4444` (Ruby Red)
  - Cleaned / Healed: `#3B82F6` (Cobalt Blue)

### 2. Typography
- Header Font: Inter, -apple-system, Segoe UI, Roboto
- Monospace Data Font: SFMono-Regular, Consolas, Monaco (for transaction IDs, amounts, hashes)

### 3. Layout Architecture
- **Sidebar:** Mode selection (Single Sheet Hygiene vs Two-Table Reconciliation), Scenario selection, upload widget, tolerance sliders.
- **KPI Summary Ribbon:** Metric cards with large bold numbers, delta percentages, and descriptive sub-labels.
- **Split-Screen Diff Views:** Original vs. Healed DataFrames with colored badge counters.
- **Interactive DataTables:** Filterable, sortable AgGrid-style DataFrames.
