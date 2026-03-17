An Interactive MIS Dashboard built using Streamlit, Pandas and Plotly to analyze Sales and Purchase Registers.
This dashboard helps businesses track sales performance, purchase trends, GST insights, customer & supplier analytics, and profit comparison.

## 🚀 Project Overview

* Upload multiple Sales & Purchase Excel files
* Automatically clean and merge data
* Provide real-time business insights
* Track Monthly / Quarterly performance
* Analyze GST liabilities & input credits
* Compare Sales vs Purchase profitability

---

##  Features

### Sales Dashboard

* Executive MIS (Total Sales, Invoice Count, Customers)
* Monthly Sales Trend Analysis
* Customer-wise Sales Performance with Growth %
* Customer Sales Distribution (Pie Chart)
* GST Dashboard (CGST, SGST, IGST)
* Invoice Count Analysis

### Purchase Dashboard

* Executive Purchase MIS (Total Purchase, Suppliers, Invoices)
* Supplier-wise Purchase Distribution (Top N + Others)
* GST Input Credit Analysis
* Freight & Charges Dashboard
* Supplier Invoice Count Analysis

### Sales vs Purchase Comparison

* Monthly Sales vs Purchase Chart
* Purchase % of Sales
* Gross Profit %
* KPI Summary Metrics

### Smart Filters

* Year Filter
* Month / Quarter Filter
* Customer Filter
* Supplier Filter
* View Type Selection (Monthly / Quarterly)

### Multiple File Upload

* Upload multiple Sales & Purchase Excel files
* Automatic Data Cleaning
* Missing GST Columns handled automatically
* Invalid Dates removed

---

## Expected Excel Format

### Sales Register Columns

* Date
* Particulars (Customer Name)
* Gross Total
* Quantity
* Voucher No
* CGST *(optional)*
* SGST *(optional)*
* IGST *(optional)*

### Purchase Register Columns

* Date
* Particulars (Supplier Name)
* Gross Total
* CGST / SGST / IGST *(optional)*
* Freight / Shipping / Transport / Courier / Packing Charges *(optional)*

## Technologies Used

* Python
* Streamlit
* Pandas
* Plotly
