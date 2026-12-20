"""Builds the analytical report PDF (docs/Maven_Fuzzy_Factory_Analytical_Report.pdf)."""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
NAVY=colors.HexColor("#1F3A5F"); GOLD=colors.HexColor("#D9A021"); LIGHT=colors.HexColor("#F1F4F9"); GREY=colors.HexColor("#5C6B80")
ss=getSampleStyleSheet()
H1=ParagraphStyle("H1",parent=ss["Heading1"],textColor=NAVY,fontSize=16,spaceBefore=6,spaceAfter=8)
H2=ParagraphStyle("H2",parent=ss["Heading2"],textColor=NAVY,fontSize=12,spaceBefore=8,spaceAfter=4)
B=ParagraphStyle("B",parent=ss["BodyText"],fontSize=9.5,leading=13.5,spaceAfter=5)
S=ParagraphStyle("S",parent=B,fontSize=8,leading=10.5,textColor=GREY)
C=ParagraphStyle("C",parent=B,fontSize=8.5,leading=11,spaceAfter=0)
CB=ParagraphStyle("CB",parent=C,fontName="Helvetica-Bold",textColor=colors.white)
def P(t,st=B): return Paragraph(t,st)
def img(n,w=16.5): 
    from PIL import Image as PI
    iw,ih=PI.open(f"images/{n}.png").size; return Image(f"images/{n}.png",width=w*cm,height=w*cm*ih/iw)
def table(rows,widths,head=True):
    data=[[P(str(c),CB if (head and i==0) else C) for c in r] for i,r in enumerate(rows)]
    t=Table(data,colWidths=[w*cm for w in widths],repeatRows=1 if head else 0)
    st=[("VALIGN",(0,0),(-1,-1),"TOP"),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#CBD3DF")),
        ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3)]
    if head: st+=[("BACKGROUND",(0,0),(-1,0),NAVY)]
    for i in range(1,len(rows)):
        if i%2==0: st.append(("BACKGROUND",(0,i),(-1,i),LIGHT))
    t.setStyle(TableStyle(st)); return t
def foot(c,d):
    c.saveState(); c.setFont("Helvetica",7.5); c.setFillColor(GREY)
    c.drawString(2*cm,1.2*cm,"AnalystLab Africa | Week 2 | Track 1 - Data Analytics | Maven Fuzzy Factory"); c.drawRightString(A4[0]-2*cm,1.2*cm,f"Page {d.page}")
    c.setStrokeColor(GOLD); c.setLineWidth(1.2); c.line(2*cm,1.7*cm,A4[0]-2*cm,1.7*cm); c.restoreState()
doc=SimpleDocTemplate("docs/Maven_Fuzzy_Factory_Analytical_Report.pdf",pagesize=A4,leftMargin=2*cm,rightMargin=2*cm,topMargin=1.8*cm,bottomMargin=2.2*cm,
    title="E-commerce Sales Performance and Customer Behaviour Analysis",author="Abdirahim Shueb")
s=[]
# ---------- cover ----------
s+=[Spacer(1,3*cm),P("ANALYSTLAB AFRICA | EXPERIENCE LAB INTERNSHIP",ParagraphStyle("t",parent=B,textColor=GOLD,fontName="Helvetica-Bold",fontSize=10)),
    P("E-commerce Sales Performance and Customer Behaviour Analysis",ParagraphStyle("T",parent=H1,fontSize=26,leading=30,spaceAfter=10)),
    P("Maven Fuzzy Factory | Week 2 | Track 1: Data Analytics",ParagraphStyle("st",parent=B,fontSize=13,textColor=GREY)),Spacer(1,1.2*cm),
    table([["Prepared by","Abdirahim Shueb"],["Programme","AnalystLab Africa Experience Lab - Week 2"],["Tools","Python (data preparation), SQL (MySQL / PostgreSQL syntax), Power BI"],
           ["Data period","19 March 2012 - 19 March 2015 (refunds to 1 April 2015)"],["Source data","6 tables: sessions, pageviews, orders, order items, refunds, products"],
           ["GitHub","github.com/abdirahimshueb-data"]],[4,12.5],head=False),
    Spacer(1,1.2*cm),img("00_dashboard_preview",16.5),P("Reference layout of the Power BI dashboard.",S),PageBreak()]
# ---------- exec summary ----------
s+=[P("1. Executive summary",H1),
 P("Maven Fuzzy Factory sells plush toys online. Management asked for a view of sales, website traffic, product performance and refunds so it can decide where to invest. "
   "Over three years the business generated <b>32,313 orders</b> and <b>$1.94 million</b> in revenue from <b>472,871 website sessions</b> (6.83% conversion). Growth has been strong and is accelerating, "
   "but three gaps stand out: <b>mobile visitors convert at about a third of the desktop rate</b>, <b>two-thirds of traffic depends on one search source</b>, and "
   "<b>refund problems cluster around two products</b>."),
 table([["KPI","Value","KPI","Value"],
        ["Total unique orders","32,313","Website sessions","472,871"],
        ["Total revenue (gross)","$1,938,509.75","Session-to-order conversion","6.83%"],
        ["Revenue net of refunds","$1,853,171.06","Average order value","$59.99"],
        ["Total refunds","1,731 items / $85,338.69","Highest revenue month","Dec 2014 - $144,823.02"],
        ["Gross profit (before refunds)","$1,216,139.50 (62.7%)","Lowest revenue month (full)","Apr 2012 - $4,949.01"]],[4.3,4,4.3,3.9]),
 Spacer(1,6),P("<b>Top recommendations:</b> (1) fix the mobile experience, (2) diversify and re-balance marketing spend away from weak sources, (3) push cross-sell add-ons, "
   "(4) investigate the quality problem behind refunds on The Original Mr. Fuzzy and The Birthday Sugar Panda, (5) prepare stock and budget for the Nov-Dec peak, and (6) simplify the payment step of checkout."),
 P("2. Data understanding and preparation (Task 1)",H1),
 P("Six CSV files were supplied with a data dictionary. All were profiled in Python (script <i>scripts/clean_data.py</i>); every check is recorded in <i>docs/data_quality_log.md</i>."),
 table([["Table","Rows","Primary key","Foreign keys"],
  ["website_sessions","472,871","website_session_id","user_id"],["website_pageviews","1,048,575","website_pageview_id","website_session_id"],
  ["orders_mav","32,313","order_id","website_session_id, primary_product_id"],["order_items","40,025","order_item_id","order_id, product_id"],
  ["order_item_refunds","1,731","order_item_refund_id","order_item_id, order_id"],["products","4","product_id","-"]],[4,2.4,4.3,5.8]),
 Spacer(1,5),P("<b>Relationships:</b> sessions 1-to-many pageviews; sessions 1-to-(0 or 1) orders; orders 1-to-many order items; order items 1-to-(0 or 1) refunds; products 1-to-many order items. "
   "All foreign keys were tested and there are <b>no orphan records</b>, and order totals reconcile exactly with the sum of their items."),
 P("<b>Issues found and how they were handled</b>",H2),
 table([["Issue","Finding","Action"],
  ["Missing values","83,328 sessions (17.6%) have no UTM fields and 39,917 have no referrer. These are untagged visits, not errors.","Created <i>traffic_source</i>: no UTM + search-engine referrer = organic_search (43,411); no UTM + no referrer = direct (39,917)."],
  ["Date type","All timestamps were text in m/d/yyyy format.","Converted to ISO datetime; added date columns for Power BI."],
  ["Hidden BOM","First column header of each file carried a UTF-8 BOM.","Removed on import."],
  ["Duplicates","None (no repeated rows or primary keys).","No action."],
  ["<b>Truncated file</b>","website_pageviews.csv has exactly 1,048,575 rows (Excel's row limit) and stops on 16 Jan 2015, covering 89.2% of sessions.","Headline KPIs use the complete tables. Funnel analysis is limited to sessions up to 16 Jan 2015 and labelled as such."],
  ["Partial months","Mar 2012 starts on the 19th and Mar 2015 ends on the 19th.","Flagged. Lowest month is reported both ways."]],[3,6.9,6.6]),
 PageBreak()]
# ---------- SQL answers ----------
s+=[P("3. SQL business analysis (Task 2)",H1),P("All queries are in <i>sql/02_business_analysis.sql</i> and were executed on the cleaned data. Results are saved in <i>results/</i>."),
 table([["#","Question","Answer"],
  ["1","Total unique orders","<b>32,313</b>"],
  ["2","Total revenue","<b>$1,938,509.75</b> gross; $1,853,171.06 after refunds"],
  ["3","Top products by revenue","1. The Original Mr. Fuzzy $1,211,057.74 (62.5%)  2. The Forever Love Bear $347,702.04 (17.9%)  3. The Birthday Sugar Panda $229,260.15 (11.8%)  4. The Hudson River Mini bear $150,489.82 (7.8%). Only 4 products exist, so there is no 5th."],
  ["4","Product categories / types","The data has no category field. By item type: primary items $1,639,464.87 (32,313 items) and cross-sell items $299,044.88 (7,712 items). Best margins: Birthday Sugar Panda 68.5%, Hudson River Mini bear 68.4%."],
  ["5","Marketing sources by sessions","gsearch 316,035 (66.8%); bsearch 62,823 (13.3%); organic search 43,411 (9.2%); direct 39,917 (8.4%); socialbook 10,685 (2.3%)"],
  ["6","Device with most traffic","<b>Desktop</b>: 327,027 sessions (69.2%) vs mobile 145,844 (30.8%)"],
  ["7","Session-to-order conversion","<b>6.83%</b> (32,313 orders / 472,871 sessions)"],
  ["8","Number and value of refunds","<b>1,731 refunded items</b> across 1,723 orders, <b>$85,338.69</b> (4.32% of items, 4.40% of revenue)"],
  ["9","Highest / lowest revenue month","Highest: <b>Dec 2014 - $144,823.02</b> (2,314 orders). Lowest: Mar 2012 - $2,999.40 (partial month, 60 orders); lowest full month Apr 2012 - $4,949.01"],
  ["10","Average order value","<b>$59.99</b> (1.24 items per order)"]],[0.8,4.2,11.5]),
 Spacer(1,6),img("01_revenue_by_month",15.5),img("02_revenue_by_product",15),PageBreak()]
# ---------- dashboard ----------
s+=[P("4. Power BI dashboard (Task 3)",H1),
 P("The dashboard has six KPI cards (Total Orders, Total Revenue, Total Refunds, Average Order Value, Website Sessions, Conversion Rate), a revenue-by-month trend, top products, sales by product, "
   "sessions by marketing channel and device, and a refund analysis section. Slicers: Year, Month, Product, Traffic source, Device type and Session type. "
   "The data model uses the cleaned tables with shared date, device and traffic-source dimensions (see <i>powerbi/03_build_guide.md</i> and the DAX in <i>powerbi/02_dax_measures.dax</i>)."),
 img("00_dashboard_preview",16.5),img("03_sessions_by_source",14.5),img("04_device",14.5),PageBreak()]
# ---------- insights ----------
ins=[
("1. Growth is strong and seasonal - plan for Nov-Dec",
 "Revenue grew from $393K in 2013 to $1.08M in 2014 (+174%) because traffic, conversion (6.60% to 7.22%, then 8.44% in early 2015) and average order value ($52.81 to $63.80) all rose together. November and December produce about 25-27% of each year's revenue (Dec 2014 is the peak at $144,823).",
 "Lock in inventory, staffing and ad budget by September. Run the main promotions in Oct-Dec and use Jan-Feb to retain new customers.",None),
("2. Mobile is the biggest conversion gap",
 "Mobile is 30.8% of sessions but converts at 3.09% versus 8.50% on desktop, a 2.8x gap that has existed every year (2014: 3.31% vs 9.18%). If mobile reached just 5% conversion, it would add roughly 2,800 orders (about $167K) on the same traffic - an illustrative estimate.",
 "Audit the mobile checkout (page speed, form length, payment options), test a mobile-first landing page, and bid lower on mobile until the gap closes.","04_device"),
("3. Over-reliance on one source, and some weak spots",
 "Google search brings 66.8% of sessions (gsearch non-brand alone is 59.8%). Organic (7.51%), direct (7.15%) and brand campaigns (7.53% gsearch, 8.86% bsearch) convert best. The socialbook pilot converts at 1.08% and earns $2.08 per session versus $4.04 for gsearch. Share of gsearch non-brand fell from 73% (2012) to 55% (2014-15), showing diversification is working.",
 "Pause or redesign the socialbook pilot, grow bsearch (6.95% non-brand conversion vs 6.66% for gsearch) and protect brand and organic channels with content and email.","05_conversion_by_campaign"),
("4. One hero product, but the others earn better margins",
 "The Original Mr. Fuzzy is 62.5% of revenue and 60.5% of units, yet has the lowest margin (61.0%). Forever Love Bear (62.5%) and Birthday Sugar Panda (68.5%) are more profitable per sale. The Hudson River Mini bear is sold almost only as an add-on (88% of its sales) with a 68.4% margin and the lowest refund rate (1.28%).",
 "Keep Mr. Fuzzy as the traffic driver but feature higher-margin products on landing pages, in bundles and in email campaigns.",None),
("5. Cross-selling lifts order value by 75%",
 "Orders with more than one item are 23.9% of orders and average $89.25, versus $50.82 for single-item orders. Cross-sell items brought in $299K of revenue and about $200K of gross profit.",
 "Add a visible add-on prompt in the cart and checkout, test bundle discounts, and recommend the Mini bear and Panda alongside every primary product.",None),
("6. Refunds are concentrated, and September 2014 was abnormal",
 "4.32% of items are refunded ($85K). The Birthday Sugar Panda (6.04%) and The Original Mr. Fuzzy (5.11%) are well above the Forever Love Bear (2.23%) and Mini bear (1.28%). In September 2014 there were 237 refunds ($11,774), 213 of them for Mr. Fuzzy, against 51-65 per month in July-August - about $7.7K above baseline.",
 "Investigate the supplier/batch behind the September 2014 spike, add quality checks and clearer product descriptions for the Panda, and monitor refund rate per product monthly.","06_refunds"),
("7. Checkout: the payment step loses 38% of buyers",
 "For sessions up to 16 Jan 2015, 54.6% reach the products page and 19.6% reach the cart. Of visitors who reach the billing page, only 61.7% place an order. The largest drop is between landing and the products page (45% leave).",
 "Test shorter billing forms, trust badges, guest checkout and more payment methods. Improve landing page calls-to-action to push visitors to the product list. (Pageview data is truncated, so confirm with the full file.)","08_funnel")]
s+=[P("5. Business insights and recommendations (Task 4)",H1)]
for t,f,r,im in ins:
    blk=[P(t,H2),P("<b>Finding:</b> "+f),P("<b>How management can use it:</b> "+r)]
    if im: blk.append(img(im,13.5))
    s.append(KeepTogether(blk))
s+=[PageBreak(),P("6. Limitations and next steps",H1),
 P("- Pageview data is truncated (89.2% of sessions), so funnel results should be re-run on the full file. "
   "- There is no customer or cost-of-marketing data, so profitability per channel and customer lifetime value cannot be measured. "
   "- Refund reasons are not recorded. - The dataset has no product category field. - Two months (Mar 2012, Mar 2015) are partial."),
 P("Next steps: obtain the full pageview file, add marketing spend to compute return on ad spend, add refund reasons, and A/B test the recommendations above."),
 P("7. Deliverables and repository structure",H1),
 table([["Folder","Contents"],["data/cleaned","Cleaned CSVs used by SQL and Power BI"],["scripts","clean_data.py (data preparation), run_sql_verify.py, make_charts.py, build_report.py"],
  ["sql","01 schema and load, 02 business questions, 03 extended analysis"],["powerbi","Power Query M, DAX measures, build guide (.pbix goes here)"],
  ["results","Output of every SQL query"],["images","Charts and dashboard layout"],["docs","This report, data quality log, insights, posts and video script"]],[4,12.5])]
doc.build(s,onFirstPage=foot,onLaterPages=foot); print("report ok")
