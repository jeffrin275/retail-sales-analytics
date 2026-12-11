"""Step 5: RFM segmentation, cohort retention, 3-month sales forecast."""
import os
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import seaborn as sns
os.makedirs("charts", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid")
money = mt.FuncFormatter(lambda x, p: f"${x/1000:,.0f}K")
df = pd.read_csv("data/superstore_features.csv", parse_dates=["Order Date", "Ship Date"])

# ---------------- A. RFM ----------------
rfm = pd.read_csv("data/rfm_table.csv")
seg = rfm.groupby("Customer Segment").agg(Customers=("Customer ID", "count"), AvgRecency=("Recency", "mean"),
        AvgFreq=("Frequency", "mean"), Revenue=("Monetary", "sum")).round(1)
seg["Revenue %"] = (seg.Revenue / seg.Revenue.sum() * 100).round(1)
print(seg.sort_values("Revenue", ascending=False))
seg.to_csv("data/rfm_summary.csv")
order = seg.sort_values("Revenue").index
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
seg.loc[order, "Customers"].plot(kind="barh", ax=axs[0], color="#4C72B0"); axs[0].set_title("Customers per RFM Segment")
seg.loc[order, "Revenue"].plot(kind="barh", ax=axs[1], color="#DD8452"); axs[1].xaxis.set_major_formatter(money); axs[1].set_title("Revenue per RFM Segment")
for a in axs: a.spines[["top", "right"]].set_visible(False); a.set_ylabel("")
fig.suptitle("Chart 14: RFM Customer Segments", fontweight="bold"); plt.tight_layout(); plt.savefig("charts/14_rfm.png", bbox_inches="tight"); plt.close()

# ---------------- B. Cohort retention ----------------
df["OrderMonth"] = df["Order Date"].dt.to_period("M")
df["Cohort"] = df.groupby("Customer ID")["OrderMonth"].transform("min")
df["Index"] = (df["OrderMonth"] - df["Cohort"]).apply(lambda x: x.n)
df["CohortQ"] = df["Cohort"].dt.asfreq("Q").astype(str)       # group cohorts by quarter-of-first-purchase
df["IndexQ"] = df["Index"] // 3                                 # quarters since first purchase
cp = df.groupby(["CohortQ", "IndexQ"])["Customer ID"].nunique().unstack()
ret = cp.div(cp[0], axis=0) * 100
ret = ret.iloc[:, :8]
print(ret.round(1))
ret.round(1).to_csv("data/cohort_retention.csv")
fig, ax = plt.subplots(figsize=(10, 5.5))
sns.heatmap(ret, annot=True, fmt=".0f", cmap="Blues", ax=ax, cbar_kws={"label": "% of cohort active"})
ax.set_xlabel("Quarters since first purchase"); ax.set_ylabel("Cohort (first purchase quarter)")
ax.set_title("Chart 15: Customer Retention by Cohort (%)"); plt.tight_layout(); plt.savefig("charts/15_cohort.png", bbox_inches="tight"); plt.close()

# repeat purchase rate
orders_per_cust = df.groupby("Customer ID")["Order ID"].nunique()
print("Repeat customer rate: %.1f%%" % ((orders_per_cust >= 2).mean() * 100))

# ---------------- C. Forecast (trend + seasonality, numpy only) ----------------
m = df.groupby("YearMonth")["Sales"].sum()
m.index = pd.PeriodIndex(m.index, freq="M")
y = m.values; t = np.arange(len(y))
# 1. linear trend
slope, intercept = np.polyfit(t, y, 1)
trend = intercept + slope * t
# 2. seasonal index = average ratio of actual to trend for each calendar month
ratio = pd.Series(y / trend, index=m.index)
seas = ratio.groupby(ratio.index.month).mean()
# 3. forecast next 3 months
future_idx = pd.period_range(m.index[-1] + 1, periods=3, freq="M")
tf = np.arange(len(y), len(y) + 3)
fc = np.array([(intercept + slope * k) * seas[p.month] for k, p in zip(tf, future_idx)])
# accuracy: back-test on last 6 months using data before them
train, test = y[:-6], y[-6:]
s2, i2 = np.polyfit(np.arange(len(train)), train, 1)
tr_tr = i2 + s2 * np.arange(len(train))
sea2 = pd.Series(train / tr_tr, index=m.index[:-6]).groupby(m.index[:-6].month).mean()
pred = np.array([(i2 + s2 * k) * sea2[p.month] for k, p in zip(range(len(train), len(y)), m.index[-6:])])
mape = np.mean(np.abs((test - pred) / test)) * 100
print("Backtest MAPE: %.1f%%" % mape)
print(pd.Series(fc, index=future_idx).round(0))
pd.DataFrame({"Month": future_idx.astype(str), "Forecast Sales": fc.round(0)}).to_csv("data/forecast_next_3_months.csv", index=False)
labels = list(m.index.astype(str)) + list(future_idx.astype(str))
n = len(y)
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(range(n), y, color="#4C72B0", lw=2, label="Actual")
ax.plot(range(n - 1, n + 3), [y[-1]] + list(fc), color="#DD8452", lw=2, ls="--", marker="o", label="Forecast")
ticks = list(range(0, n + 3, 3))
ax.set_xticks(ticks); ax.set_xticklabels([labels[i] for i in ticks], rotation=45)
ax.yaxis.set_major_formatter(money); ax.legend(); ax.spines[["top", "right"]].set_visible(False)
ax.set_title(f"Chart 16: 3-Month Sales Forecast (back-test MAPE {mape:.1f}%)", fontweight="bold")
plt.tight_layout(); plt.savefig("charts/16_forecast.png", bbox_inches="tight"); plt.close()
