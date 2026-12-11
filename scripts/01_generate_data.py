"""Step 1: Create a realistic, intentionally messy retail dataset (synthetic Superstore)."""
import os
import pandas as pd
import numpy as np

os.makedirs("data", exist_ok=True)
np.random.seed(42)
N = 5200

catalog = {
    "Furniture": {
        "Chairs": (["Ergo Chair", "Office Chair", "Task Chair"], 250),
        "Tables": (["Conference Table", "Study Table", "Coffee Table"], 450),
        "Bookcases": (["Oak Bookcase", "Steel Shelf"], 300),
        "Furnishings": (["Desk Lamp", "Wall Clock", "Photo Frame"], 40),
    },
    "Technology": {
        "Phones": (["Smartphone X", "Desk Phone", "Headset Pro"], 400),
        "Machines": (["Laser Printer", "Copier Mini", "Fax Machine"], 600),
        "Accessories": (["Wireless Mouse", "Keyboard", "USB Hub"], 50),
        "Copiers": (["Office Copier A", "Office Copier B"], 900),
    },
    "Office Supplies": {
        "Binders": (["Ring Binder", "Heavy Binder"], 20),
        "Paper": (["A4 Paper Box", "Notebook Pack"], 15),
        "Storage": (["File Box", "Storage Cabinet"], 80),
        "Art": (["Marker Set", "Pencil Pack"], 12),
    },
}
regions = {
    "West": ["California", "Washington", "Oregon"],
    "East": ["New York", "Pennsylvania", "Massachusetts"],
    "Central": ["Texas", "Illinois", "Ohio"],
    "South": ["Florida", "Georgia", "North Carolina"],
}
segments = ["Consumer", "Corporate", "Home Office"]

# 800 customers; activity weights make some customers buy far more often
customers = pd.DataFrame({
    "Customer ID": [f"CU-{i:04d}" for i in range(1, 801)],
    "Segment": np.random.choice(segments, 800, p=[0.52, 0.30, 0.18]),
})
weights = np.random.gamma(1.2, 1.0, 800)
weights /= weights.sum()

rows = []
start = pd.Timestamp("2023-01-01")
for i in range(N):
    c = customers.iloc[np.random.choice(800, p=weights)]
    region = np.random.choice(list(regions), p=[0.32, 0.28, 0.22, 0.18])
    state = np.random.choice(regions[region])
    cat = np.random.choice(list(catalog), p=[0.25, 0.20, 0.55])
    sub = np.random.choice(list(catalog[cat]))
    products, base = catalog[cat][sub]
    product = np.random.choice(products)

    # Order date with growth over years and a Nov/Dec seasonal peak
    year = np.random.choice([2023, 2024, 2025], p=[0.28, 0.34, 0.38])
    if np.random.rand() < 0.16:
        month = np.random.choice([11, 12])
    else:
        month = np.random.randint(1, 13)
    od = pd.Timestamp(year=int(year), month=int(month), day=int(np.random.randint(1, 28)))
    sd = od + pd.Timedelta(days=int(np.random.randint(1, 8)))

    qty = int(np.random.randint(1, 8))
    disc = float(np.random.choice([0, .1, .2, .3, .4, .5], p=[.45, .15, .15, .12, .08, .05]))
    price = base * np.random.uniform(0.8, 1.2)
    sales = round(price * qty * (1 - disc), 2)

    margin = np.random.normal(0.25, 0.08) - disc * 0.9
    if sub in ["Tables", "Binders"]:
        margin -= 0.10
    if region == "South":
        margin -= 0.03
    profit = round(sales * margin, 2)

    rows.append([f"ORD-{100000+i}", od, sd, c["Customer ID"], c["Segment"], region, state,
                 cat, sub, product, sales, qty, disc, profit])

df = pd.DataFrame(rows, columns=["Order ID", "Order Date", "Ship Date", "Customer ID", "Segment",
                                 "Region", "State", "Category", "Sub-Category", "Product Name",
                                 "Sales", "Quantity", "Discount", "Profit"])

# Make data dirty on purpose
df.loc[df.sample(60, random_state=1).index, "Sales"] = np.nan
df.loc[df.sample(40, random_state=2).index, "Region"] = np.nan
out_idx = df.sample(5, random_state=4).index
df.loc[out_idx, "Sales"] = df.loc[out_idx, "Sales"] * 25          # outliers
df = pd.concat([df, df.sample(35, random_state=3)], ignore_index=True)  # duplicates
df["Order Date"] = df["Order Date"].dt.strftime("%d-%m-%Y")
df["Ship Date"] = df["Ship Date"].dt.strftime("%d-%m-%Y")

df.to_csv("data/superstore_raw.csv", index=False)
print("Raw data:", df.shape)
