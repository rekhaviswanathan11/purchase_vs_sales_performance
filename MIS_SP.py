import streamlit as st
import pandas as pd
import plotly.express as px

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(layout="wide")
st.title("📊 Novatek MIS Dashboard")

# ==================================================
# HELPER FUNCTION: CLEAN COLUMNS
# ==================================================
def clean_columns(df):
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace(".", "", regex=False)
    )
    return df

# ==================================================
# FILE UPLOAD
# ==================================================
sales_files = st.sidebar.file_uploader(
    "Upload Sales Register", type=["xls", "xlsx"], accept_multiple_files=True
)
purchase_files = st.sidebar.file_uploader(
    "Upload Purchase Register", type=["xls", "xlsx"], accept_multiple_files=True
)

if not sales_files:
    st.info("Please upload at least one Sales file")
    st.stop()

# ==================================================
# READ & MERGE SALES FILES
# ==================================================
df_list = []
for file in sales_files:
    temp = pd.read_excel(file, header=6).dropna(axis=1, how="all")
    temp = clean_columns(temp)
    temp.rename(
        columns={
            "date": "date",
            "particulars": "customer",
            "gross_total": "total_sales",
            "quantity": "quantity",
            "voucher_no": "voucher_no",
        },
        inplace=True,
    )
    df_list.append(temp)
df_sales = pd.concat(df_list, ignore_index=True)

# ==================================================
# READ & MERGE PURCHASE FILES
# ==================================================
if purchase_files:
    pur_list = []
    for file in purchase_files:
        temp = pd.read_excel(file, header=6).dropna(axis=1, how="all")
        temp = clean_columns(temp)
        temp.rename(
            columns={"particulars": "supplier", "gross_total": "purchase_value"}, inplace=True
        )
        pur_list.append(temp)
    df_pur = pd.concat(pur_list, ignore_index=True)
    df_pur["date"] = pd.to_datetime(df_pur["date"], errors="coerce")
    df_pur["purchase_value"] = pd.to_numeric(df_pur["purchase_value"], errors="coerce").fillna(0)
    df_pur = df_pur.dropna(subset=["date"])
    df_pur["month"] = df_pur["date"].dt.to_period("M").dt.to_timestamp()
else:
    df_pur = pd.DataFrame()

# ==================================================
# DETECT GST COLUMNS
# ==================================================
for col in ["cgst","sgst","igst"]:
    if col not in df_sales.columns:
        df_sales[col] = 0
    if not df_pur.empty and col not in df_pur.columns:
        df_pur[col] = 0

# ==================================================
# DATA TYPE FIX
# ==================================================
df_sales["date"] = pd.to_datetime(df_sales["date"], errors="coerce")
df_sales["total_sales"] = pd.to_numeric(df_sales["total_sales"], errors="coerce").fillna(0)
df_sales["quantity"] = pd.to_numeric(df_sales.get("quantity",0), errors="coerce").fillna(0)
df_sales = df_sales.dropna(subset=["date"])
df_sales["voucher_no"] = df_sales["voucher_no"].astype(str) + "_" + df_sales["date"].dt.strftime("%Y%m%d")
df_sales["gst"] = df_sales["cgst"] + df_sales["sgst"] + df_sales["igst"]
df_sales["year"] = df_sales["date"].dt.year
df_sales["month"] = df_sales["date"].dt.to_period("M").dt.to_timestamp()
df_sales["quarter"] = df_sales["date"].dt.to_period("Q").astype(str)

if not df_pur.empty:
    df_pur["gst"] = df_pur["cgst"] + df_pur["sgst"] + df_pur["igst"]
    df_pur["year"] = df_pur["date"].dt.year
    df_pur["quarter"] = df_pur["date"].dt.to_period("Q").astype(str)

# ==================================================
# SIDEBAR FILTERS (Unified)
# ==================================================
st.sidebar.header("🔎 Filters")
view_type = st.sidebar.radio("View Type", ["Monthly", "Quarterly"])

# Years
all_years = list(df_sales["year"].unique())
if not df_pur.empty:
    all_years += list(df_pur["year"].unique())
year_filter = st.sidebar.multiselect("Select Year", options=sorted(set(all_years)), default=sorted(set(all_years)))

# Month / Quarter
if view_type == "Monthly":
    all_months = list(df_sales["month"].unique())
    if not df_pur.empty:
        all_months += list(df_pur["month"].unique())
    month_filter = st.sidebar.multiselect("Select Month", options=sorted(set(all_months)), default=sorted(set(all_months)))
else:
    all_quarters = list(df_sales["quarter"].unique())
    if not df_pur.empty:
        all_quarters += list(df_pur["quarter"].unique())
    quarter_filter = st.sidebar.multiselect("Select Quarter", options=sorted(set(all_quarters)), default=sorted(set(all_quarters)))

# Customer filter (Sales)
customer_filter = st.sidebar.multiselect("Select Customer", options=sorted(df_sales["customer"].unique()), default=sorted(df_sales["customer"].unique()))

# Supplier filter (Purchase)
if not df_pur.empty:
    supplier_filter = st.sidebar.multiselect("Select Supplier", options=sorted(df_pur["supplier"].unique()), default=sorted(df_pur["supplier"].unique()))

# ==================================================
# APPLY FILTERS
# ==================================================
# Filter Sales
df_sales = df_sales[df_sales["year"].isin(year_filter)]
df_sales = df_sales[df_sales["customer"].isin(customer_filter)]
if view_type == "Monthly":
    df_sales = df_sales[df_sales["month"].isin(month_filter)]
else:
    df_sales = df_sales[df_sales["quarter"].isin(quarter_filter)]

# Filter Purchase
if not df_pur.empty:
    df_pur = df_pur[df_pur["year"].isin(year_filter)]
    df_pur = df_pur[df_pur["supplier"].isin(supplier_filter)]
    if view_type == "Monthly":
        df_pur = df_pur[df_pur["month"].isin(month_filter)]
    else:
        df_pur = df_pur[df_pur["quarter"].isin(quarter_filter)]

# ==================================================
# SALES DASHBOARDS
# ==================================================
st.header("📊 SALES DASHBOARDS")

# Executive MIS
st.subheader("📌 Executive MIS")
invoice_df = df_sales.groupby("voucher_no", as_index=False).agg(
    total_sales=("total_sales","sum"),
    gst=("gst","sum"),
    customer=("customer","first"),
    month=("month","first")
)
c1,c2,c3 = st.columns(3)
c1.metric("Total Sales", f"₹ {invoice_df['total_sales'].sum():,.0f}")
c2.metric("Invoices", invoice_df["voucher_no"].nunique())
c3.metric("Customers", invoice_df["customer"].nunique())
trend = invoice_df.groupby("month", as_index=False)["total_sales"].sum()
trend["month"] = trend["month"].dt.strftime("%b-%Y")
st.plotly_chart(px.line(trend, x="month", y="total_sales", title="Monthly Sales Trend"), use_container_width=True)

# Sales Performance
st.subheader("📈 Sales Performance")

perf = df_sales.groupby(["month","customer"], as_index=False)["total_sales"].sum()

if not perf.empty:
    perf = perf.sort_values(["customer", "month"])  # VERY IMPORTANT

    perf["month_str"] = perf["month"].dt.strftime("%b-%Y")

    perf["growth_%"] = (
        perf.groupby("customer")["total_sales"]
        .pct_change() * 100
    ).fillna(0)

    st.dataframe(perf, use_container_width=True)

    st.plotly_chart(
        px.bar(
            perf,
            x="month_str",
            y="total_sales",
            color="customer",
            barmode="stack",
            title="Customer-wise Monthly Sales"
        ),
        use_container_width=True
    )

# Customer MIS
st.subheader("👥 Customer MIS")

cust = df_sales.groupby("customer", as_index=False)["total_sales"].sum() \
               .sort_values("total_sales", ascending=False)

st.dataframe(cust, use_container_width=True)

st.plotly_chart(
    px.pie(
        cust,
        names="customer",
        values="total_sales",
        title="Customer-wise Sales Distribution"
    ),
    use_container_width=True
)

# GST Dashboard
st.subheader("🧾 GST Dashboard")
gst_df = df_sales.groupby("month", as_index=False)[["cgst","sgst","igst"]].sum()
gst_df["TOTAL_GST"] = gst_df["cgst"] + gst_df["sgst"] + gst_df["igst"]
gst_df["month"] = gst_df["month"].dt.strftime("%b-%Y")
fig = px.bar(gst_df, x="month", y=["cgst","sgst","igst"], barmode="stack", title="Monthly GST")
fig.add_scatter(x=gst_df["month"], y=gst_df["TOTAL_GST"], mode="lines+markers", name="Total GST")
st.plotly_chart(fig,use_container_width=True)

# Invoice & Quantity
st.subheader("📦 Invoice Count MIS")
invoice_df2 = df_sales.groupby(["month","customer","voucher_no"], as_index=False).agg(invoice_value=("total_sales","sum"))
pivot_df = invoice_df2.pivot_table(index="customer", columns="month", values="voucher_no", aggfunc="nunique", fill_value=0)
pivot_df.columns = pivot_df.columns.strftime("%b-%Y")
st.dataframe(pivot_df.reset_index(), use_container_width=True)

# ==================================================
# PURCHASE DASHBOARDS
# ==================================================
if not df_pur.empty:
    st.header("📊 PURCHASE DASHBOARDS")

    # Executive Purchase MIS
    st.subheader("📌 Executive Purchase MIS")
    inv = df_pur.groupby("voucher_no", as_index=False).agg(
        purchase=("purchase_value","max"),
        supplier=("supplier","first"),
        period=("month","first")
    )
    c1,c2,c3 = st.columns(3)
    c1.metric("Total Purchase", f"₹ {inv['purchase'].sum():,.0f}")
    c2.metric("Invoices", inv["voucher_no"].nunique())
    c3.metric("Suppliers", inv["supplier"].nunique())
    trend = inv.groupby("period", as_index=False)["purchase"].sum()
    trend["period"] = trend["period"].dt.strftime("%b-%Y")
    st.plotly_chart(px.line(trend, x="period", y="purchase", title="Monthly Purchase Trend"), use_container_width=True)

    # ==================================================
    # Supplier-wise Purchase (Dynamic Top N + Others)
    # ==================================================
    st.subheader("📊 Supplier-wise Purchase")

    # --- User selection for Top N ---
    top_option = st.selectbox(
        "Show Suppliers",
        ["Top 10", "Top 20", "All"],
        index=0
    )

    # Convert selection to number
    if top_option == "Top 10":
        top_n = 10
    elif top_option == "Top 20":
        top_n = 20
    else:
        top_n = None  # Means show all

    # --- Aggregate supplier purchase ---
    sup = (
        df_pur.groupby("supplier", as_index=False)["purchase_value"]
        .sum()
        .sort_values("purchase_value", ascending=False)
    )

    # --- Apply Top N logic ---
    if top_n:
        top_sup = sup.head(top_n).copy()
        others_total = sup["purchase_value"].iloc[top_n:].sum()

        if others_total > 0:
            top_sup = pd.concat(
                [top_sup, pd.DataFrame({"supplier": ["Others"], "purchase_value": [others_total]})],
                ignore_index=True
            )
    else:
        top_sup = sup.copy()  # Show all suppliers

    # --- Display ---
    st.dataframe(top_sup, use_container_width=True)

    st.plotly_chart(
        px.pie(
            top_sup,
            names="supplier",
            values="purchase_value",
            title=f"Supplier Purchase Distribution ({top_option})"
        ),
        use_container_width=True
    )

    # GST Input Credit
    st.subheader("🧾 GST Input Credit")
    gst_df = df_pur.groupby("month", as_index=False)[["cgst","sgst","igst"]].sum()
    gst_df["TOTAL_GST"] = gst_df["cgst"] + gst_df["sgst"] + gst_df["igst"]
    gst_df["month"] = gst_df["month"].dt.strftime("%b-%Y")
    fig = px.bar(gst_df, x="month", y=["cgst","sgst","igst"], barmode="stack", title="Monthly GST Input Credit")
    fig.add_scatter(x=gst_df["month"], y=gst_df["TOTAL_GST"], mode="lines+markers", name="Total GST")
    st.plotly_chart(fig,use_container_width=True)

    # Freight & Charges
    st.subheader("🚚 Freight & Charges")
    charge_cols = ["freight","shipping_charges","transport_charges","courier_charges","packing__forwarding"]
    for col in charge_cols:
        if col not in df_pur.columns:
            df_pur[col] = 0
    chg = df_pur.groupby("month", as_index=False)[charge_cols].sum()
    chg["month_label"] = chg["month"].dt.strftime("%b-%Y")
    st.plotly_chart(px.bar(chg, x="month_label", y=charge_cols, barmode="stack", title="Freight & Charges"), use_container_width=True)

    # Invoice Count MIS
    st.subheader("📦 Invoice Count MIS")
    inv = df_pur.groupby(["month","supplier","voucher_no"], as_index=False).agg(invoice_value=("purchase_value","sum"))
    pivot = inv.pivot_table(index="supplier", columns="month", values="voucher_no", aggfunc="nunique", fill_value=0)
    pivot.columns = pivot.columns.strftime("%b-%Y")
    st.dataframe(pivot.reset_index(), use_container_width=True)

# ==================================================
# SALES vs PURCHASE COMPARISON
# ==================================================
# ==================================================
# SALES vs PURCHASE COMPARISON
# ==================================================
if not df_pur.empty:
    st.header("⚖ Sales vs Purchase Comparison")

    # Aggregate monthly totals
    sales_sum = df_sales.groupby("month", as_index=False)["total_sales"].sum()
    pur_sum = df_pur.groupby("month", as_index=False)["purchase_value"].sum()

    # Merge sales & purchase
    comp = pd.merge(sales_sum, pur_sum, on="month", how="outer").fillna(0)
    comp = comp.sort_values("month")
    comp["month_str"] = comp["month"].dt.strftime("%b-%Y")

    # ================= KPI SUMMARY =================
    total_sales_all = comp["total_sales"].sum()
    total_purchase_all = comp["purchase_value"].sum()

    purchase_percent_all = (total_purchase_all / total_sales_all * 100) if total_sales_all != 0 else 0
    profit_percent_all = 100 - purchase_percent_all

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Sales", f"₹ {total_sales_all:,.0f}")
    k2.metric("Total Purchase", f"₹ {total_purchase_all:,.0f}")
    k3.metric("Purchase % of Sales", f"{purchase_percent_all:.2f}%")
    k4.metric("Gross Profit %", f"{profit_percent_all:.2f}%")

    # ================= MONTHLY BAR CHART =================
    # ================= PERCENTAGE CALCULATION =================
comp["Total"] = comp["total_sales"] + comp["purchase_value"]
comp["Sales %"] = (comp["total_sales"] / comp["Total"] * 100).fillna(0)
comp["Purchase %"] = (comp["purchase_value"] / comp["Total"] * 100).fillna(0)

# ================= BAR CHART =================
fig1 = px.bar(
    comp,
    x="month_str",
    y=["purchase_value", "total_sales"],  # Purchase first
    barmode="group",
    title="Monthly Purchase vs Sales"
)

# Add labels with percentage
fig1.data[0].text = [f"{v:,.0f}\n({p:.1f}%)" for v, p in zip(comp["purchase_value"], comp["Purchase %"])]
fig1.data[1].text = [f"{v:,.0f}\n({p:.1f}%)" for v, p in zip(comp["total_sales"], comp["Sales %"])]

fig1.data[0].textfont = dict(size=16)
fig1.data[1].textfont = dict(size=16)

fig1.data[0].textposition = "outside"
fig1.data[1].textposition = "outside"

st.plotly_chart(fig1, use_container_width=True)
    

    
