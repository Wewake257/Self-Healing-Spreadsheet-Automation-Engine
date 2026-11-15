# -*- coding: utf-8 -*-
"""
generate_sample_datasets.py
Generates 3 authentic, cross-departmental messy datasets for testing:
1. Finance: Bank Statement vs ERP General Ledger
2. Operations: Purchase Orders vs Vendor Invoices
3. HR Ops: Biometric Timecard vs HRMS Employee Roster
"""

import os
import pandas as pd
import numpy as np

OUTPUT_DIR = r"D:\Resume\projects\Self_Healing_Spreadsheet_Automation_Engine\data\raw"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ═════════════════════════════════════════════════════════════════════════════
# 1. FINANCE SCENARIO: BANK STATEMENT VS ERP GENERAL LEDGER
# ═════════════════════════════════════════════════════════════════════════════
bank_data = [
    {"Bank_Txn_ID": "TXN-9021.0", "Txn_Date": "14/03/2026", "Description": "NEFT-INFOSYS TECH LTD  ", "Amount": 145000.0, "Reference_No": "REF-INF-01", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9022.0", "Txn_Date": "2026-03-14", "Description": "CMS-TATA CONSULTANCY SVCS", "Amount": 284500.0, "Reference_No": "REF-TCS-02", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9023.0", "Txn_Date": "03/15/2026", "Description": "ACH DEBIT-RELIANCE JIO", "Amount": 12450.0, "Reference_No": "REF-JIO-03", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9024.0", "Txn_Date": "15-Mar-2026", "Description": "HDFC BANK CHARGES", "Amount": 850.0, "Reference_No": "REF-HDFC-99", "Status": "CLEARED"}, # Orphan in Bank
    {"Bank_Txn_ID": "TXN-9025.0", "Txn_Date": "16/03/2026", "Description": "RTGS-LARSEN & TOUBRO LTD", "Amount": 920000.0, "Reference_No": "REF-LT-04", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9026.0", "Txn_Date": "2026/03/16", "Description": "NEFT-WIPRO ENTERPRISES ", "Amount": 67800.0, "Reference_No": "REF-WIP-05", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9027.0", "Txn_Date": "17/03/2026", "Description": "UPI-SWIGGY CORPORATE", "Amount": 4250.0, "Reference_No": "REF-SWG-06", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9028.0", "Txn_Date": "18/03/2026", "Description": "NEFT-BHARTI AIRTEL LTD", "Amount": 38900.0, "Reference_No": "REF-AIR-07", "Status": "CLEARED"}, # Variance: 38900 vs 39000
    {"Bank_Txn_ID": "TXN-9029.0", "Txn_Date": "2026-03-19", "Description": "IMPS-AMAZON WEB SERVICES", "Amount": 115200.0, "Reference_No": "REF-AWS-08", "Status": "CLEARED"},
    {"Bank_Txn_ID": "TXN-9030.0", "Txn_Date": "20/03/2026", "Description": "DIVIDEND CREDIT-HUL", "Amount": 45000.0, "Reference_No": "REF-HUL-10", "Status": "CLEARED"}
]

erp_data = [
    {"Voucher_No": "VCH-1001", "Posting_Date": "2026-03-14", "Account_Name": "infosys technologies limited", "Debit_Credit": "Debit", "Amount": 145000.0, "Match_Ref": "REF-INF-01"},
    {"Voucher_No": "VCH-1002", "Posting_Date": "14/03/2026", "Account_Name": "Tata Consultancy Services", "Debit_Credit": "Debit", "Amount": 284500.0, "Match_Ref": "REF-TCS-02"},
    {"Voucher_No": "VCH-1003", "Posting_Date": "15/03/2026", "Account_Name": "Reliance Jio Infocomm", "Debit_Credit": "Debit", "Amount": 12450.0, "Match_Ref": "REF-JIO-03"},
    {"Voucher_No": "VCH-1004", "Posting_Date": "16/03/2026", "Account_Name": "Larsen and Toubro Limited", "Debit_Credit": "Debit", "Amount": 920000.0, "Match_Ref": "REF-LT-04"},
    {"Voucher_No": "VCH-1005", "Posting_Date": "16/03/2026", "Account_Name": "Wipro Enterprises Ltd.", "Debit_Credit": "Debit", "Amount": 67800.0, "Match_Ref": "REF-WIP-05"},
    {"Voucher_No": "VCH-1006", "Posting_Date": "17/03/2026", "Account_Name": "Swiggy Corporate Meals", "Debit_Credit": "Debit", "Amount": 4250.0, "Match_Ref": "REF-SWG-06"},
    {"Voucher_No": "VCH-1007", "Posting_Date": "18/03/2026", "Account_Name": "Bharti Airtel Telecom", "Debit_Credit": "Debit", "Amount": 39000.0, "Match_Ref": "REF-AIR-07"}, # ₹100 discrepancy vs bank
    {"Voucher_No": "VCH-1008", "Posting_Date": "19/03/2026", "Account_Name": "Amazon Web Services Inc", "Debit_Credit": "Debit", "Amount": 115200.0, "Match_Ref": "REF-AWS-08"},
    {"Voucher_No": "VCH-1009", "Posting_Date": "20/03/2026", "Account_Name": "Unrecorded Vendor Expense", "Debit_Credit": "Debit", "Amount": 55000.0, "Match_Ref": "REF-UNREC-99"} # Orphan in ERP
]

df_bank = pd.DataFrame(bank_data)
df_erp = pd.DataFrame(erp_data)

fin_path = os.path.join(OUTPUT_DIR, "finance_bank_statement_vs_erp_ledger.xlsx")
with pd.ExcelWriter(fin_path, engine="openpyxl") as writer:
    df_bank.to_excel(writer, sheet_name="Bank_Statement", index=False)
    df_erp.to_excel(writer, sheet_name="ERP_General_Ledger", index=False)

df_bank.to_csv(os.path.join(OUTPUT_DIR, "bank_statement.csv"), index=False)
df_erp.to_csv(os.path.join(OUTPUT_DIR, "erp_ledger.csv"), index=False)
print(f"Generated Finance Scenario: {fin_path}")

# ═════════════════════════════════════════════════════════════════════════════
# 2. OPERATIONS SCENARIO: PURCHASE ORDERS VS VENDOR INVOICES
# ═════════════════════════════════════════════════════════════════════════════
po_data = [
    {"PO_Number": "PO-8801.0", "Order_Date": "01/04/2026", "SKU_Code": "SKU-4401.0", "Vendor_Name": "DELHI PAPER PACKAGING", "Quantity": 500, "Unit_Price": 45.0, "Total_Amount": 22500.0},
    {"PO_Number": "PO-8802.0", "Order_Date": "2026-04-02", "SKU_Code": "SKU-4402.0", "Vendor_Name": "MUMBAI CORRUGATED BOXES ", "Quantity": 1200, "Unit_Price": 18.5, "Total_Amount": 22200.0},
    {"PO_Number": "PO-8803.0", "Order_Date": "04/03/2026", "SKU_Code": "SKU-4403.0", "Vendor_Name": "CHENNAI PLASTICS LTD", "Quantity": 300, "Unit_Price": 120.0, "Total_Amount": 36000.0},
    {"PO_Number": "PO-8804.0", "Order_Date": "04-Apr-2026", "SKU_Code": "SKU-4404.0", "Vendor_Name": "KOLKATA PRINTING WORKS", "Quantity": 800, "Unit_Price": 32.0, "Total_Amount": 25600.0},
    {"PO_Number": "PO-8805.0", "Order_Date": "2026/04/05", "SKU_Code": "SKU-4405.0", "Vendor_Name": "HYDERABAD SEALS & TAPE", "Quantity": 1500, "Unit_Price": 8.0, "Total_Amount": 12000.0}
]

inv_data = [
    {"Invoice_No": "INV-7701", "PO_Ref": "PO-8801", "Invoice_Date": "2026-04-03", "Supplier": "Delhi Paper Packaging Corp", "Billed_Qty": 500, "Billed_Rate": 45.0, "Invoice_Total": 22500.0},
    {"Invoice_No": "INV-7702", "PO_Ref": "PO-8802", "Invoice_Date": "03/04/2026", "Supplier": "Mumbai Corrugated Boxes", "Billed_Qty": 1200, "Billed_Rate": 19.0, "Invoice_Total": 22800.0}, # Rate variance (+₹600)
    {"Invoice_No": "INV-7703", "PO_Ref": "PO-8803", "Invoice_Date": "04/04/2026", "Supplier": "Chennai Plastics Ltd", "Billed_Qty": 250, "Billed_Rate": 120.0, "Invoice_Total": 30000.0}, # Short delivery (250 vs 300)
    {"Invoice_No": "INV-7704", "PO_Ref": "PO-8804", "Invoice_Date": "05/04/2026", "Supplier": "Kolkata Printing Works", "Billed_Qty": 800, "Billed_Rate": 32.0, "Invoice_Total": 25600.0},
    {"Invoice_No": "INV-7799", "PO_Ref": "PO-8899", "Invoice_Date": "06/04/2026", "Supplier": "Unknown Express Freight", "Billed_Qty": 10, "Billed_Rate": 500.0, "Invoice_Total": 5000.0} # Orphan invoice
]

df_po = pd.DataFrame(po_data)
df_inv = pd.DataFrame(inv_data)

ops_path = os.path.join(OUTPUT_DIR, "operations_po_vs_vendor_invoice.xlsx")
with pd.ExcelWriter(ops_path, engine="openpyxl") as writer:
    df_po.to_excel(writer, sheet_name="Purchase_Orders", index=False)
    df_inv.to_excel(writer, sheet_name="Vendor_Invoices", index=False)

print(f"Generated Operations Scenario: {ops_path}")

# ═════════════════════════════════════════════════════════════════════════════
# 3. HR OPERATIONS SCENARIO: BIOMETRIC PUNCHES VS HRMS ROSTER
# ═════════════════════════════════════════════════════════════════════════════
bio_data = [
    {"Card_ID": "EMP-301.0", "Punch_Date": "01/05/2026", "Device_Location": "GATE-01 NORTH", "Employee_Name": "vivek kumar ", "Hours_Logged": 9.2},
    {"Card_ID": "EMP-302.0", "Punch_Date": "2026-05-01", "Device_Location": "GATE-02 SOUTH", "Employee_Name": "ANANYA SHARMA", "Hours_Logged": 8.5},
    {"Card_ID": "EMP-303.0", "Punch_Date": "05/01/2026", "Device_Location": "TURNSTILE-03", "Employee_Name": "rahul r. verma", "Hours_Logged": 7.8},
    {"Card_ID": "EMP-304.0", "Punch_Date": "01-May-2026", "Device_Location": "GATE-01 NORTH", "Employee_Name": "PRIYA NAIR", "Hours_Logged": 8.0},
    {"Card_ID": "EMP-399.0", "Punch_Date": "01/05/2026", "Device_Location": "VISITOR DESK", "Employee_Name": "Contract Worker 99", "Hours_Logged": 6.5} # Orphan in biometric
]

hrms_data = [
    {"Emp_Code": "EMP-301", "Roster_Date": "2026-05-01", "Department": "Analytics", "Full_Name": "Vivek Kumar", "Scheduled_Hours": 8.5},
    {"Emp_Code": "EMP-302", "Roster_Date": "2026-05-01", "Department": "Finance", "Full_Name": "Ananya Sharma", "Scheduled_Hours": 8.5},
    {"Emp_Code": "EMP-303", "Roster_Date": "2026-05-01", "Department": "Operations", "Full_Name": "Rahul Verma", "Scheduled_Hours": 8.5},
    {"Emp_Code": "EMP-304", "Roster_Date": "2026-05-01", "Department": "Marketing", "Full_Name": "Priya Nair", "Scheduled_Hours": 8.5},
    {"Emp_Code": "EMP-305", "Roster_Date": "2026-05-01", "Department": "Legal", "Full_Name": "Deepak Mehta", "Scheduled_Hours": 8.5} # On leave / Absent (Orphan in HRMS)
]

df_bio = pd.DataFrame(bio_data)
df_hrms = pd.DataFrame(hrms_data)

hr_path = os.path.join(OUTPUT_DIR, "hr_biometric_vs_hrms_attendance.xlsx")
with pd.ExcelWriter(hr_path, engine="openpyxl") as writer:
    df_bio.to_excel(writer, sheet_name="Biometric_Logs", index=False)
    df_hrms.to_excel(writer, sheet_name="HRMS_Roster", index=False)

print(f"Generated HR Ops Scenario: {hr_path}")
print("All datasets successfully generated!")
