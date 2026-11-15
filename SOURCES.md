# Sources & Data Provenance
## Project: Self-Healing Spreadsheet Data Hygiene & Universal Reconciliation Engine

### 1. Synthetic Enterprise Test Datasets
All sample datasets in `data/raw/` are realistically structured synthetic enterprise datasets modeling authentic production operational scenarios:
- **Finance Scenario (`bank_statement_vs_erp_ledger.xlsx`):** Modeled after standard commercial banking statements (HDFC/ICICI CSV extracts) and SAP/Tally General Ledger journal vouchers.
- **Operations Scenario (`warehouse_po_vs_vendor_invoice.xlsx`):** Modeled after FMCG/Retail Purchase Order fulfillment manifests and vendor delivery notes.
- **HR Operations Scenario (`biometric_punches_vs_hrms_roster.xlsx`):** Modeled after biometric access-card timestamps and HRMS master rosters.

All datasets are generated deterministically to test edge cases:
- Trailing whitespace
- Mixed date formats (`DD-MM-YYYY`, `YYYY/MM/DD`, `MM/DD/YYYY`, epoch timestamps)
- Floated numeric identifiers (`10423.0`)
- Casing drift (`Tata Motors` vs `TATA MOTORS` vs `tata motors`)
- Typographical variances in counterparty names
- Deliberate dollar/rupee variances to evaluate reconciliation tolerances
