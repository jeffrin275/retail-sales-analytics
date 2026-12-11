"""Step 2 & 3: Clean the raw data and engineer features (incl. RFM)."""
import pandas as pd
import numpy as np

df = pd.read_csv("data/superstore_raw.csv")

# ---------- 1. Inspect ----------
print("Shape:", df.shape)
print("Missing values:\n", df.isnull().sum()[df.isnull().sum() > 0])
print("Duplicates:", df.duplicated().sum())

# ---------- 2. Remove duplicates (they double-count sales) ----------
df = df.drop_duplicates().reset_index(drop=True)

# ---------- 3. Fix data types (text dates -> real dates) ----------
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d-%m-%Y")
df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%d-%m-%Y")

# ---------- 4. Missing values ----------
# Region: every state belongs to exactly one region, so we can look it up
state_to_region = (df.dropna(subset=["Region"]).drop_duplicates("State")
                     .set_index("State")["Region"].to_dict())
df["Region"] = df["Region"].fillna(df["State"].map(state_to_region))

# Sales: typical unit price of that product x quantity x (1 - discount)
unit_price = df["Sales"] / (df["Quantity"] * (1 - df["Discount"]))
median_price = unit_price.groupby(df["Product Name"]).transform("median")
est_sales = (median_price * df["Quantity"] * (1 - df["Discount"])).round(2)
missing_sales = df["Sales"].isnull()
df.loc[missing_sales, "Sales"] = est_sales[missing_sales]
# Profit for these rows was kept in the data, so margin stays logical.

# ---------- 5. Outliers (IQR rule, per Sub-Category) ----------
df["Profit"] = df["Profit"].astype(float)
n_out = 0
for sub, g in df.groupby("Sub-Category"):
    q1, q3 = g["Sales"].quantile([0.25, 0.75])
    upper = q3 + 3 * (q3 - q1)
    idx = g.index[g["Sales"] > upper]
    n_out += len(idx)
    ratio = upper / df.loc[idx, "Sales"]
    df.loc[idx, "Profit"] = (df.loc[idx, "Profit"] * ratio).round(2)  # keep margin consistent
    df.loc[idx, "Sales"] = round(upper, 2)
print("Outliers capped:", n_out)

# ---------- 6. Validation ----------
assert (df["Ship Date"] >= df["Order Date"]).all()
assert df.isnull().sum().sum() == 0
df.to_csv("data/superstore_clean.csv", index=False)
print("Clean shape:", df.shape)

# ---------- Feature engineering ----------
df["Year"] = df["Order Date"].dt.year
df["Month"] = df["Order Date"].dt.month
df["Month Name"] = df["Order Date"].dt.strftime("%b")
df["Quarter"] = df["Order Date"].dt.quarter
df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
df["Profit Margin %"] = (df["Profit"] / df["Sales"] * 100).round(2)
df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Is Loss"] = (df["Profit"] < 0).astype(int)

# ---------- RFM ----------
snapshot = df["Order Date"].max() + pd.Timedelta(days=1)
rfm = df.groupby("Customer ID").agg(
    Recency=("Order Date", lambda x: (snapshot - x.max()).days),
    Frequency=("Order ID", "nunique"),
    Monetary=("Sales", "sum")).reset_index()
rfm["R"] = pd.qcut(rfm["Recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

def label(r):
    if r["R"] >= 4 and r["F"] >= 4: return "Champions"
    if r["R"] >= 3 and r["F"] >= 3: return "Loyal"
    if r["R"] >= 4 and r["F"] <= 2: return "New Customers"
    if r["R"] <= 2 and r["F"] >= 3: return "At Risk"
    if r["R"] <= 2 and r["F"] <= 2: return "Lost"
    return "Potential"
rfm["Customer Segment"] = rfm.apply(label, axis=1)
rfm.to_csv("data/rfm_table.csv", index=False)

df = df.merge(rfm[["Customer ID", "R", "F", "M", "Customer Segment"]], on="Customer ID")
df.to_csv("data/superstore_features.csv", index=False)
print(rfm["Customer Segment"].value_counts())
