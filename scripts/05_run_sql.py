"""Step 6: Load clean data into SQLite and run all 8 SQL queries."""
import sqlite3, re, pandas as pd
df = pd.read_csv("data/superstore_features.csv")
df.columns = [c.lower().replace(" %", "_pct").replace(" ", "_").replace("-", "_") for c in df.columns]
con = sqlite3.connect("data/superstore.db")
df.to_sql("sales", con, if_exists="replace", index=False)
sql = open("sql/queries.sql").read()
blocks = [b for b in re.split(r"\n(?=-- Q\d)", sql) if b.startswith("-- Q")]
for b in blocks:
    print("\n" + b.splitlines()[0]); print(pd.read_sql(b, con).head(12).to_string(index=False))
