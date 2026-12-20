"""Runs sql/02 and sql/03 against the cleaned CSVs using DuckDB (same ANSI SQL as MySQL/PostgreSQL)
and saves every result set to results/. Use it to double-check the numbers you get in MySQL."""
import duckdb, re, os, pandas as pd
con = duckdb.connect()
for t in ["products","website_sessions","website_pageviews","orders_mav","order_items","order_item_refunds"]:
    con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('data/cleaned/{t}.csv')")
os.makedirs("results", exist_ok=True)
for f in ["sql/02_business_analysis.sql","sql/03_extended_analysis.sql"]:
    name, buf, seen = "x", [], {}
    for line in open(f):
        m = re.match(r"--\s*((?:Q|E)\d+b?)\.", line)
        if m: name = m.group(1).lower()
        line = re.sub(r"--.*", "", line)
        buf.append(line)
        if line.rstrip().endswith(";"):
            stmt = "".join(buf).strip().rstrip(";"); buf = []
            if not re.search(r"\bSELECT\b|\bWITH\b", stmt): continue
            seen[name] = seen.get(name, 0) + 1
            fname = name if seen[name] == 1 else f"{name}_{seen[name]}"
            df = con.execute(stmt).df()
            df.to_csv(f"results/{fname}.csv", index=False)
            print(f"\n### {fname}\n{df.to_string(index=False, max_rows=60)}")
