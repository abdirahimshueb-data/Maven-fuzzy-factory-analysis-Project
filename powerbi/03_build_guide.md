# Power BI build guide (about 30-40 minutes)

The reference layout is `images/00_dashboard_preview.png`. Every number the dashboard shows must match the "Expected value" column at the bottom.

## 1. Load the data
1. Open Power BI Desktop > **Get data > Text/CSV** and load the six files in `data/cleaned/` (skip `website_pageviews.csv`, it is optional and truncated). Or paste the queries in `01_power_query_M.txt`.
2. In Power Query check that every `*_id` column is Whole number, `created_at` is Date/Time and money columns are Decimal. Close & Apply.

## 2. Create dimensions and columns
Paste from `02_dax_measures.dax`: the calculated tables `dim_date`, `dim_device`, `dim_traffic_source`, the two calculated columns on `orders_mav`, then all measures (put them in a `_Measures` table).

## 3. Model view - relationships (all Many-to-One, single direction, filter flows from the "1" side)
| From (1 side) | To (many side) | Active |
|---|---|---|
| orders_mav[order_id] | order_items[order_id] | Yes |
| products[product_id] | order_items[product_id] | Yes |
| order_items[order_item_id] | order_item_refunds[order_item_id] | Yes |
| dim_date[Date] | orders_mav[order_date] | Yes |
| dim_date[Date] | website_sessions[session_date] | Yes |
| dim_date[Date] | order_item_refunds[refund_date] | **No** (inactive; used by `Refund Value by Refund Month`) |
| dim_device[device_type] | website_sessions[device_type] | Yes |
| dim_device[device_type] | orders_mav[device_type] | Yes |
| dim_traffic_source[traffic_source] | website_sessions[traffic_source] | Yes |
| dim_traffic_source[traffic_source] | orders_mav[traffic_source] | Yes |

Do **not** create a direct `website_sessions -> orders_mav` relationship. Sessions and orders are tied together through the shared date, device and traffic-source dimensions, which avoids ambiguous filter paths (conversion rate uses `website_sessions[is_converted]`, so it does not need the link).
To create an inactive relationship: Modeling > Manage relationships > New, then untick "Make this relationship active".

## 4. Report page (16:9, dark navy title bar, white cards)
| Visual | Type | Fields |
|---|---|---|
| Total Orders, Total Revenue, Total Refunds, Average Order Value, Website Sessions, Conversion Rate | 6 x **Card** | the measures with the same names |
| Revenue by Month | **Line chart** (or area) | X = dim_date[Year-Month], Y = [Total Revenue] |
| Top Performing Products | **Bar chart** | Axis = products[product_name], Value = [Total Revenue] (Top N filter = 5) |
| Sales by Product | **Table or Treemap** | product_name, [Units Sold], [Total Revenue], [Revenue % of Total], [Gross Margin %] |
| Sessions by Marketing Channel | **Bar chart** | Axis = website_sessions[traffic_source], Value = [Website Sessions] |
| Sessions by Device Type | **Donut** | Legend = website_sessions[device_type], Value = [Website Sessions] |
| Refund Analysis (3 visuals) | **Bar** product_name vs [Refund Rate %]; **Column** dim_date[Year-Month] vs [Refund Value by Refund Month]; **Card** [Refund Count] |
| Optional | Conversion by device: matrix device_type x [Conversion Rate] |

## 5. Slicers (Insert > Slicer)
Year (dim_date[Year], tile style), Month (dim_date[Month]), Product (products[product_name]), Traffic source, Device type, Session type (website_sessions[session_type]). Sync them across pages if you add a second page for refunds.

## 6. Finish
Page title "Maven Fuzzy Factory - Sales & Customer Behaviour", add the AnalystLab Africa name in the footer, File > Save as `MavenFuzzyFactory_Dashboard.pbix`, copy to the `powerbi/` folder.

## Expected values (no slicer selected)
Total Orders 32,313 | Total Revenue $1,938,509.75 | Total Refunds $85,338.69 | AOV $59.99 | Sessions 472,871 | Conversion 6.83% | Best month Dec 2014 ($144,823) | Lowest full month Apr 2012 ($4,949).
