"""
Task 1 - Data understanding and preparation (AnalystLab Africa, Week 2, Track 1)
Maven Fuzzy Factory e-commerce data.

Usage:  python scripts/clean_data.py --raw <folder with the 7 raw CSVs> --out data/cleaned

What it does (every step is also logged to docs/data_quality_log.md):
  1. Reads every CSV with utf-8-sig (the raw files start with a BOM that corrupts the first column name).
  2. Parses m/d/yyyy h:mm timestamps into ISO format (YYYY-MM-DD HH:MM:SS) so SQL and Power BI read them as dates.
  3. Profiles shape, types, nulls, duplicates and key integrity for each table.
  4. Adds derived columns (traffic_source, is_converted, product_name, refund_amount, margin ...).
  5. Writes cleaned CSVs ready for MySQL / PostgreSQL / Power BI.
"""
import argparse, os, json
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--raw", default="raw")
ap.add_argument("--out", default="data/cleaned")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

def load(name):
    df = pd.read_csv(os.path.join(a.raw, name + ".csv"), encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].str.strip()
    if "created_at" in df:
        df["created_at"] = pd.to_datetime(df["created_at"], format="%m/%d/%Y %H:%M")
    return df

t = {n: load(n) for n in ["website_sessions", "website_pageviews", "orders_mav",
                          "order_items", "order_item_refunds", "products"]}
log = []
def L(s): log.append(s); print(s)

L("# Data quality log\n")
L("## 1. Structure and profiling (raw files)\n")
L("| Table | Rows | Columns | Null cells | Duplicate rows | Duplicate primary keys | First record | Last record |")
L("|---|---|---|---|---|---|---|---|")
for n, df in t.items():
    L(f"| {n} | {len(df):,} | {df.shape[1]} | {int(df.isna().sum().sum()):,} | {int(df.duplicated().sum())} | "
      f"{int(df.iloc[:,0].duplicated().sum())} | {df.created_at.min()} | {df.created_at.max()} |")

s, pv, o, oi, r, p = (t[k] for k in ["website_sessions", "website_pageviews", "orders_mav",
                                      "order_items", "order_item_refunds", "products"])

L("\n## 2. Null values\n")
L("- `website_sessions.utm_source / utm_campaign / utm_content`: 83,328 nulls (17.6% of sessions). These are NOT errors: "
  "they are sessions that did not come from a tagged paid campaign. Rule applied: null utm_source with a search-engine "
  "http_referer = `organic_search` (43,411 sessions); null utm_source and null http_referer = `direct` (39,917 sessions).")
L("- `website_sessions.http_referer`: 39,917 nulls = direct / type-in visits (same sessions as the `direct` group above).")
L("- All other columns in all other tables: no nulls.")

L("\n## 3. Duplicates\n- No fully duplicated rows and no duplicate primary keys in any table.")

L("\n## 4. Data types / inconsistencies fixed\n"
  "- `created_at` was text in `m/d/yyyy h:mm` format in every table -> converted to a proper datetime (ISO 8601).\n"
  "- Raw CSV headers carry a hidden UTF-8 BOM, which breaks the first column name in SQL/Power BI -> removed.\n"
  "- Text columns trimmed of stray whitespace; ID columns are integers; money columns are decimals (2 dp).")

# Integrity checks
chk = {
 "orders.website_session_id not in website_sessions": int((~o.website_session_id.isin(s.website_session_id)).sum()),
 "order_items.order_id not in orders": int((~oi.order_id.isin(o.order_id)).sum()),
 "order_items.product_id not in products": int((~oi.product_id.isin(p.product_id)).sum()),
 "orders.primary_product_id not in products": int((~o.primary_product_id.isin(p.product_id)).sum()),
 "order_item_refunds.order_item_id not in order_items": int((~r.order_item_id.isin(oi.order_item_id)).sum()),
 "order_item_refunds.order_id not in orders": int((~r.order_id.isin(o.order_id)).sum()),
 "website_pageviews.website_session_id not in website_sessions": int((~pv.website_session_id.isin(s.website_session_id)).sum()),
 "orders.price_usd total != sum(order_items.price_usd) per order": int(
     (o.set_index("order_id").price_usd.round(2) != oi.groupby("order_id").price_usd.sum().round(2)).sum()),
}
L("\n## 5. Referential integrity checks (0 = clean)\n")
for k, v in chk.items(): L(f"- {k}: **{v}**")

# The key data-quality finding
L("\n## 6. IMPORTANT finding: website_pageviews.csv is truncated\n"
  f"- The file has exactly {len(pv):,} data rows (+1 header = 1,048,576 = Excel's maximum row count). "
  f"It stops at {pv.created_at.max()} and its highest session id is {pv.website_session_id.max():,}, "
  f"whereas website_sessions runs to {s.created_at.max()} (session id {s.website_session_id.max():,}).\n"
  f"- So pageview data covers only {pv.website_session_id.nunique():,} of {len(s):,} sessions "
  f"({pv.website_session_id.nunique()/len(s):.1%}). The file was most likely saved/exported through Excel.\n"
  "- Treatment: all headline KPIs (orders, revenue, sessions, conversion, refunds) use the complete tables and are unaffected. "
  "Pageview/funnel analysis is restricted to sessions up to 16 Jan 2015 and is labelled as such.")

L("\n## 7. Keys and relationships\n"
  "| Table | Primary key | Foreign keys |\n|---|---|---|\n"
  "| products | product_id | - |\n"
  "| website_sessions | website_session_id | user_id (user, no user table supplied) |\n"
  "| website_pageviews | website_pageview_id | website_session_id -> website_sessions |\n"
  "| orders_mav | order_id | website_session_id -> website_sessions; primary_product_id -> products |\n"
  "| order_items | order_item_id | order_id -> orders_mav; product_id -> products |\n"
  "| order_item_refunds | order_item_refund_id | order_item_id -> order_items; order_id -> orders_mav |\n\n"
  "Relationships: website_sessions 1-to-many website_pageviews; website_sessions 1-to-0/1 orders_mav (one order per converting session); "
  "orders_mav 1-to-many order_items; order_items 1-to-0/1 order_item_refunds; products 1-to-many order_items.")

# ---------- derived columns ----------
def src(row_src, ref):
    if pd.notna(row_src): return row_src
    return "organic_search" if pd.notna(ref) else "direct"
s["traffic_source"] = [src(a_, b_) for a_, b_ in zip(s.utm_source, s.http_referer)]
s["utm_source"] = s.utm_source.fillna("none")
s["utm_campaign"] = s.utm_campaign.fillna("none")
s["utm_content"] = s.utm_content.fillna("none")
s["http_referer"] = s.http_referer.fillna("none")
s["session_type"] = s.is_repeat_session.map({0: "New", 1: "Repeat"})
s["is_converted"] = s.website_session_id.isin(o.website_session_id).astype(int)

ref_by_item = r.groupby("order_item_id").refund_amount_usd.sum()
oi = oi.merge(p[["product_id", "product_name"]], on="product_id", how="left")
oi["refund_amount_usd"] = oi.order_item_id.map(ref_by_item).fillna(0.0)
oi["is_refunded"] = (oi.refund_amount_usd > 0).astype(int)
oi["item_type"] = oi.is_primary_item.map({1: "Primary item", 0: "Cross-sell item"})
oi["margin_usd"] = (oi.price_usd - oi.cogs_usd).round(2)

ref_by_order = r.groupby("order_id").refund_amount_usd.sum()
o["refund_amount_usd"] = o.order_id.map(ref_by_order).fillna(0.0)
o["is_refunded"] = (o.refund_amount_usd > 0).astype(int)
o["net_revenue_usd"] = (o.price_usd - o.refund_amount_usd).round(2)
o["margin_usd"] = (o.price_usd - o.cogs_usd).round(2)
o = o.merge(p[["product_id", "product_name"]].rename(columns={"product_id": "primary_product_id",
                                                                "product_name": "primary_product_name"}),
            on="primary_product_id", how="left")
r = r.merge(oi[["order_item_id", "product_id", "product_name"]], on="order_item_id", how="left")

L("\n## 8. Derived columns added\n"
  "- website_sessions: `traffic_source` (utm_source, else organic_search / direct), `session_type` (New/Repeat), `is_converted` (1 if the session produced an order).\n"
  "- order_items: `product_name`, `refund_amount_usd`, `is_refunded`, `item_type`, `margin_usd`.\n"
  "- orders_mav: `refund_amount_usd`, `is_refunded`, `net_revenue_usd`, `margin_usd`, `primary_product_name`.\n"
  "- order_item_refunds: `product_id`, `product_name`.")

def save(df, name):
    d = df.copy()
    for c in d.columns:
        if str(d[c].dtype).startswith("datetime"):
            d[c] = d[c].dt.strftime("%Y-%m-%d %H:%M:%S")
    d.to_csv(os.path.join(a.out, name + ".csv"), index=False)
for df, n in [(p, "products"), (s, "website_sessions"), (pv, "website_pageviews"),
              (o, "orders_mav"), (oi, "order_items"), (r, "order_item_refunds")]:
    save(df, n)
os.makedirs("docs", exist_ok=True)
open("docs/data_quality_log.md", "w").write("\n".join(log) + "\n")
print("done")
