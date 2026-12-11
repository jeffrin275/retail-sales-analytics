"""Step 4: Exploratory Data Analysis - 12 charts, each with a business insight."""
import os
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import seaborn as sns

os.makedirs("charts", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams.update({"figure.dpi": 130, "axes.titlesize": 13, "axes.titleweight": "bold"})
BLUE, ORANGE, GREY, RED = "#4C72B0", "#DD8452", "#BBBBBB", "#C44E52"
money = mt.FuncFormatter(lambda x, p: f"${x/1000:,.0f}K" if abs(x) >= 1000 else f"${x:,.0f}")

df = pd.read_csv("data/superstore_features.csv", parse_dates=["Order Date", "Ship Date"])
def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
def save(name):
    plt.tight_layout(); plt.savefig(f"charts/{name}.png", bbox_inches="tight"); plt.close()

# 1. KPIs
tot_s, tot_p = df.Sales.sum(), df.Profit.sum()
print(f"KPI sales={tot_s:,.0f} profit={tot_p:,.0f} margin={tot_p/tot_s*100:.1f}% "
      f"orders={df['Order ID'].nunique()} AOV={tot_s/df['Order ID'].nunique():,.0f} "
      f"avgdisc={df.Discount.mean()*100:.1f}% ship={df['Shipping Days'].mean():.2f} loss_rows={df['Is Loss'].mean()*100:.1f}%")

# 2. Monthly sales & profit trend
m = df.groupby("YearMonth")[["Sales", "Profit"]].sum()
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(m.index, m.Sales, color=BLUE, lw=2, label="Sales"); ax.plot(m.index, m.Profit, color=ORANGE, lw=2, label="Profit")
ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m.index[::3], rotation=45)
ax.yaxis.set_major_formatter(money); ax.legend(); clean(ax)
ax.set_title("Chart 1: Monthly Sales vs Profit"); save("01_monthly_trend")
print("peak month:", m.Sales.idxmax(), round(m.Sales.max()))

# 3. Yearly growth
y = df.groupby("Year")[["Sales", "Profit"]].sum()
ax = y.plot(kind="bar", figsize=(7, 4.5), color=[BLUE, ORANGE]); ax.yaxis.set_major_formatter(money)
ax.set_xticklabels(y.index, rotation=0); clean(ax); ax.set_title("Chart 2: Yearly Sales and Profit"); save("02_yearly")
print("yearly\n", y.round(0), "\nmargin by year\n", (y.Profit / y.Sales * 100).round(1))

# 4. Seasonality - avg sales by month
s = df.groupby("Month")["Sales"].sum()
fig, ax = plt.subplots(figsize=(9, 4.5))
cols = [ORANGE if v == s.max() or i + 1 in (11, 12) else GREY for i, v in enumerate(s)]
ax.bar(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"], s.values, color=cols)
ax.yaxis.set_major_formatter(money); clean(ax); ax.set_title("Chart 3: Seasonality - Sales by Calendar Month"); save("03_seasonality")
print("month sales share Nov+Dec:", round(s[[11, 12]].sum() / s.sum() * 100, 1))

# 5. Category performance (sales + margin)
c = df.groupby("Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")); c["Margin"] = c.Profit / c.Sales * 100
fig, axs = plt.subplots(1, 2, figsize=(11, 4.5))
c.Sales.sort_values().plot(kind="barh", ax=axs[0], color=BLUE); axs[0].xaxis.set_major_formatter(money); axs[0].set_title("Sales by Category")
c.Margin.sort_values().plot(kind="barh", ax=axs[1], color=ORANGE); axs[1].set_title("Profit Margin % by Category")
for a in axs: clean(a)
fig.suptitle("Chart 4: Category Analysis", fontweight="bold"); save("04_category")
print("category\n", c.round(1))

# 6. Sub-category profit (loss makers highlighted)
sc = df.groupby("Sub-Category")["Profit"].sum().sort_values()
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh(sc.index, sc.values, color=[RED if v < 0 else BLUE for v in sc.values]); ax.xaxis.set_major_formatter(money)
ax.axvline(0, color="black", lw=.8); clean(ax); ax.set_title("Chart 5: Profit by Sub-Category (red = loss)"); save("05_subcategory_profit")
print("subcat profit\n", sc.round(0))

# 7. Region performance
r = df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")); r["Margin"] = r.Profit / r.Sales * 100
ax = r[["Sales", "Profit"]].sort_values("Sales").plot(kind="barh", figsize=(8, 4.5), color=[BLUE, ORANGE])
ax.xaxis.set_major_formatter(money); clean(ax); ax.set_title("Chart 6: Region - Sales and Profit"); save("06_region")
print("region\n", r.round(1))

# 8. Region x Category profit heatmap
h = df.pivot_table(index="Region", columns="Category", values="Profit", aggfunc="sum")
fig, ax = plt.subplots(figsize=(7, 4.5)); sns.heatmap(h, annot=True, fmt=",.0f", cmap="RdBu", center=0, ax=ax)
ax.set_title("Chart 7: Profit Heatmap - Region x Category"); save("07_region_category_heatmap")

# 9. Discount vs profit margin
d = df.groupby("Discount").agg(Margin=("Profit Margin %", "mean"), Profit=("Profit", "sum"), Orders=("Order ID", "count"))
fig, axs = plt.subplots(1, 2, figsize=(11, 4.5))
axs[0].bar((d.index * 100).astype(int).astype(str) + "%", d.Margin, color=[RED if v < 0 else BLUE for v in d.Margin]); axs[0].set_title("Avg Profit Margin % by Discount")
axs[1].bar((d.index * 100).astype(int).astype(str) + "%", d.Profit, color=[RED if v < 0 else BLUE for v in d.Profit]); axs[1].yaxis.set_major_formatter(money); axs[1].set_title("Total Profit by Discount")
for a in axs: a.axhline(0, color="black", lw=.8); clean(a)
fig.suptitle("Chart 8: Discount Impact on Profit", fontweight="bold"); save("08_discount_vs_profit")
print("discount\n", d.round(1))

# 10. Top 10 / bottom 10 products
p = df.groupby("Product Name")["Profit"].sum().sort_values()
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
p.tail(10).plot(kind="barh", ax=axs[0], color=BLUE); axs[0].set_title("Top 10 Products by Profit")
p.head(10).plot(kind="barh", ax=axs[1], color=RED); axs[1].set_title("Bottom 10 Products by Profit")
for a in axs: a.xaxis.set_major_formatter(money); clean(a)
fig.suptitle("Chart 9: Best and Worst Products", fontweight="bold"); save("09_top_bottom_products")
print("top\n", p.tail(5).round(0), "\nbottom\n", p.head(5).round(0))

# 11. Segment analysis
sg = df.groupby("Segment").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Customers=("Customer ID", "nunique")); sg["Margin"] = sg.Profit / sg.Sales * 100
fig, axs = plt.subplots(1, 2, figsize=(10, 4.5))
sg.Sales.plot(kind="bar", ax=axs[0], color=BLUE, rot=0); axs[0].yaxis.set_major_formatter(money); axs[0].set_title("Sales by Customer Segment")
sg.Margin.plot(kind="bar", ax=axs[1], color=ORANGE, rot=0); axs[1].set_title("Margin % by Customer Segment")
for a in axs: clean(a)
fig.suptitle("Chart 10: Customer Segment Analysis", fontweight="bold"); save("10_segment")
print("segment\n", sg.round(1))

# 12. Shipping days distribution + margin
fig, ax = plt.subplots(figsize=(7, 4.5)); sns.countplot(x="Shipping Days", data=df, color=BLUE, ax=ax); clean(ax)
ax.set_title("Chart 11: Shipping Days Distribution"); save("11_shipping")
print("shipping vs margin", df.groupby("Shipping Days")["Profit Margin %"].mean().round(1).to_dict())

# 13. Correlation heatmap
fig, ax = plt.subplots(figsize=(6, 5)); sns.heatmap(df[["Sales", "Quantity", "Discount", "Profit", "Shipping Days"]].corr(), annot=True, fmt=".2f", cmap="RdBu", center=0, ax=ax)
ax.set_title("Chart 12: Correlation Matrix"); save("12_correlation")
print("corr discount-profit margin:", round(df["Discount"].corr(df["Profit Margin %"]), 2))

# 14. Share of loss-making orders by sub-category
lr = (df.groupby("Sub-Category")["Is Loss"].mean() * 100).sort_values()
fig, ax = plt.subplots(figsize=(8, 5)); ax.barh(lr.index, lr.values, color=[RED if v > 30 else GREY for v in lr.values]); clean(ax)
ax.set_xlabel("% of orders making a loss"); ax.set_title("Chart 13: Loss-Making Order Rate by Sub-Category"); save("13_loss_rate")
print("loss rate\n", lr.round(1))
