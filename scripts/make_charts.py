"""Creates the charts used in the report and a dashboard-style preview (images/)."""
import pandas as pd, matplotlib, matplotlib.dates
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
R="results/"; I="images/"
NAVY="#1F3A5F"; GOLD="#D9A021"; TEAL="#2A9D8F"; RED="#C8553D"; GREY="#8D99AE"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,
                     "axes.titleweight":"bold","axes.titlesize":12,"figure.dpi":150})
usd=FuncFormatter(lambda x,_: f"${x/1000:,.0f}K" if x>=1000 else f"${x:,.0f}")
def save(fig,n): fig.tight_layout(); fig.savefig(I+n+".png"); plt.close(fig)

m=pd.read_csv(R+"q9b.csv"); m["label"]=pd.to_datetime(dict(year=m.yr,month=m.mth,day=1))
def monthly(ax):
    ax.plot(m.label,m.revenue,color=NAVY,lw=2.2,marker="o",ms=3)
    ax.fill_between(m.label,m.revenue,color=NAVY,alpha=.08)
    hi=m.loc[m.revenue.idxmax()]; ax.annotate(f"Peak: Dec 2014\n${hi.revenue:,.0f}",(hi.label,hi.revenue),(hi.label-pd.Timedelta(days=330),hi.revenue*.97),
        arrowprops=dict(arrowstyle="->",color=GOLD),color=GOLD,fontweight="bold",fontsize=8)
    ax.yaxis.set_major_formatter(usd); ax.set_title("Revenue by month (Mar 2012 - Mar 2015)")
    ax.text(m.label.iloc[0],m.revenue.max()*.62,"Mar 2012 and Mar 2015\nare partial months",fontsize=7,color=GREY)
fig,ax=plt.subplots(figsize=(8,3.6)); monthly(ax); save(fig,"01_revenue_by_month")

p=pd.read_csv(R+"q3.csv")
fig,ax=plt.subplots(figsize=(8,3.2)); b=ax.barh(p.product_name[::-1],p.revenue[::-1],color=[GREY,GREY,TEAL,NAVY][::-1][::-1])
b=ax.barh(p.product_name[::-1],p.revenue[::-1],color=[GOLD,TEAL,TEAL,NAVY])
for r,v,pc in zip(b,p.revenue[::-1],p.pct_of_revenue[::-1]): ax.text(v+10000,r.get_y()+r.get_height()/2,f"${v:,.0f} ({pc}%)",va="center",fontsize=8)
ax.xaxis.set_major_formatter(usd); ax.set_xlim(0,p.revenue.max()*1.3); ax.set_title("Revenue by product"); save(fig,"02_revenue_by_product")

s=pd.read_csv(R+"q5.csv"); s=s.sort_values("sessions")
fig,ax=plt.subplots(figsize=(8,3.2)); b=ax.barh(s.traffic_source,s.sessions,color=NAVY)
for r,v,pc in zip(b,s.sessions,s.pct_of_sessions): ax.text(v+3000,r.get_y()+r.get_height()/2,f"{v:,} ({pc}%)",va="center",fontsize=8)
ax.set_xlim(0,s.sessions.max()*1.25); ax.set_title("Sessions by marketing source"); ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x/1000:,.0f}K")); save(fig,"03_sessions_by_source")

d=pd.read_csv(R+"q6.csv"); dc=pd.read_csv(R+"e2.csv").set_index("device_type")
fig,(a1,a2)=plt.subplots(1,2,figsize=(8,3.2))
a1.pie(d.sessions,labels=[f"{x}\n{p:.1f}%" for x,p in zip(d.device_type,d.pct_of_sessions)],colors=[NAVY,GOLD],startangle=90,wedgeprops=dict(width=.45)); a1.set_title("Sessions by device")
dd=dc.loc[["desktop","mobile"]]; bars=a2.bar(dd.index,dd.conversion_rate_pct,color=[NAVY,GOLD])
for r,v in zip(bars,dd.conversion_rate_pct): a2.text(r.get_x()+r.get_width()/2,v+.15,f"{v:.2f}%",ha="center",fontweight="bold")
a2.set_title("Conversion rate by device"); a2.set_ylim(0,10); save(fig,"04_device")

c=pd.read_csv(R+"e1.csv"); c["name"]=c.traffic_source+" / "+c.utm_campaign; c=c.sort_values("conversion_rate_pct")
fig,ax=plt.subplots(figsize=(8,3.4)); b=ax.barh(c.name,c.conversion_rate_pct,color=[RED if v<6 else TEAL for v in c.conversion_rate_pct])
for r,v in zip(b,c.conversion_rate_pct): ax.text(v+.1,r.get_y()+r.get_height()/2,f"{v:.2f}%",va="center",fontsize=8)
ax.axvline(6.83,color=GOLD,ls="--"); ax.text(6.9,0.1,"overall 6.83%",color=GOLD,fontsize=8)
ax.set_title("Conversion rate by source / campaign"); ax.set_xlim(0,10.5); save(fig,"05_conversion_by_campaign")

e4=pd.read_csv(R+"e4.csv"); e5=pd.read_csv(R+"e5.csv"); e5["label"]=pd.to_datetime(dict(year=e5.yr,month=e5.mth,day=1))
fig,(a1,a2)=plt.subplots(1,2,figsize=(9,3.3),gridspec_kw={"width_ratios":[1,1.3]})
b=a1.barh(e4.product_name[::-1],e4.refund_rate_pct[::-1],color=[GREY,GREY,TEAL,RED])
for r,v in zip(b,e4.refund_rate_pct[::-1]): a1.text(v+.1,r.get_y()+r.get_height()/2,f"{v:.2f}%",va="center",fontsize=8)
a1.set_xlim(0,7.5); a1.set_title("Refund rate by product")
a2.bar(e5.label,e5.refund_value,width=20,color=[RED if (y==2014 and mm==9) else NAVY for y,mm in zip(e5.yr,e5.mth)])
a2.yaxis.set_major_formatter(usd); a2.set_title("Refund value by month"); a2.annotate("Sep 2014 spike\n213 Mr. Fuzzy refunds",(pd.Timestamp("2014-09-01"),11773),(pd.Timestamp("2013-02-01"),9500),arrowprops=dict(arrowstyle="->",color=RED),color=RED,fontsize=8)
save(fig,"06_refunds")

y=pd.read_csv(R+"e6.csv")
fig,(a1,a2)=plt.subplots(1,2,figsize=(8,3.2))
a1.bar(y.yr.astype(str),y.revenue,color=NAVY); a1.yaxis.set_major_formatter(usd); a1.set_title("Revenue by year (2012, 2015 partial)")
a2.plot(y.yr.astype(str),y.aov,marker="o",color=GOLD,lw=2.5); a2.set_title("Average order value by year"); a2.set_ylim(45,67)
for x,v in zip(y.yr.astype(str),y.aov): a2.text(x,v+1,f"${v:.2f}",ha="center",fontsize=8)
save(fig,"07_year_aov")

f=pd.read_csv(R+"e10.csv").iloc[0]
steps=["Sessions","/products page","Product page","Cart","Shipping","Billing","Order placed"]
vals=[f.sessions,f.saw_products,f.saw_product_page,f.saw_cart,f.saw_shipping,f.saw_billing,f.ordered]
fig,ax=plt.subplots(figsize=(8,3.4)); b=ax.barh(steps[::-1],vals[::-1],color=NAVY)
for r,v in zip(b,vals[::-1]): ax.text(v+4000,r.get_y()+r.get_height()/2,f"{int(v):,} ({v/vals[0]:.1%})",va="center",fontsize=8)
ax.set_xlim(0,vals[0]*1.3); ax.set_title("Conversion funnel (sessions up to 16 Jan 2015 - pageview file truncated)"); ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x/1000:,.0f}K")); save(fig,"08_funnel")

# ---- dashboard preview (reference layout for the Power BI build) ----
fig=plt.figure(figsize=(14,8.6)); fig.patch.set_facecolor("#F4F6FA")
fig.text(.02,.955,"Maven Fuzzy Factory - Sales & Customer Behaviour Dashboard",fontsize=17,fontweight="bold",color=NAVY)
fig.text(.02,.925,"AnalystLab Africa | Week 2 | Track 1  -  reference layout (build the interactive version in Power BI)",fontsize=9,color=GREY)
kp=[("Total Orders","32,313"),("Total Revenue","$1.94M"),("Total Refunds","$85.3K"),("Avg Order Value","$59.99"),("Website Sessions","472,871"),("Conversion Rate","6.83%")]
for i,(k,v) in enumerate(kp):
    ax=fig.add_axes([.02+i*.1625,.80,.15,.10]); ax.set_facecolor("white"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color("#DDE3EC")
    ax.text(.5,.62,v,ha="center",fontsize=18,fontweight="bold",color=NAVY); ax.text(.5,.18,k,ha="center",fontsize=9,color=GREY)
g=[(.06,.47,.42,.28),(.60,.47,.14,.28),(.80,.47,.16,.28),(.10,.08,.22,.30),(.46,.08,.17,.30),(.73,.08,.25,.30)]
ax=fig.add_axes(g[0]); monthly(ax); ax.tick_params(labelsize=7)
ax=fig.add_axes(g[1]); ax.barh(p.product_name[::-1].str.replace("The ",""),p.revenue[::-1],color=NAVY); ax.set_title("Top products by revenue",fontsize=10); ax.xaxis.set_major_formatter(usd); ax.tick_params(labelsize=7)
ax=fig.add_axes(g[2]); ax.pie(d.sessions,labels=d.device_type,colors=[NAVY,GOLD],autopct="%1.1f%%",pctdistance=.75,textprops={"fontsize":8},wedgeprops=dict(width=.5)); ax.set_title("Sessions by device",fontsize=10)
ax=fig.add_axes(g[3]); ax.barh(s.traffic_source,s.sessions,color=TEAL); ax.set_title("Sessions by marketing channel",fontsize=10); ax.tick_params(labelsize=7); ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x/1000:,.0f}K"))
ax=fig.add_axes(g[4]); ax.barh(e4.product_name[::-1].str.replace("The ",""),e4.refund_rate_pct[::-1],color=RED); ax.set_title("Refund rate (%) by product",fontsize=10); ax.tick_params(labelsize=7)
ax=fig.add_axes(g[5]); ax.bar(e5.label,e5.refund_value,width=20,color=RED); ax.xaxis.set_major_locator(matplotlib.dates.YearLocator()); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y")); ax.set_title("Refund value by month",fontsize=10); ax.yaxis.set_major_formatter(usd); ax.tick_params(labelsize=7)
fig.text(.02,.015,"Slicers (Power BI): Year | Month | Product | Traffic source | Device type | Session type",fontsize=8,color=GREY)
fig.savefig(I+"00_dashboard_preview.png"); plt.close(fig)
print("charts done")
