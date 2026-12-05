import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from io import BytesIO
import hashlib
import os
import tempfile
import time
from intelligence_views import product_map, digital_twin, anomaly_radar
from simple_explorer import simple_explorer
from visual_theme import apply_theme, hero
import zipfile

st.set_page_config(page_title="Smart E-Commerce Intelligence & Customer Analytics Platform", layout="wide")
apply_theme()
st.markdown('<div class="project-heading" role="heading" aria-level="1">Smart E-Commerce Intelligence &amp; Customer Analytics Platform</div>', unsafe_allow_html=True)

def load(raw, name):
    if name.lower().endswith(".csv"):
        try:
            d=pd.read_csv(BytesIO(raw),encoding="utf-8")
        except UnicodeDecodeError:
            d=pd.read_csv(BytesIO(raw),encoding="latin1")
    else:
        try:
            sheets=pd.read_excel(BytesIO(raw),sheet_name=None,engine="calamine")
        except (ImportError, ValueError):
            sheets=pd.read_excel(BytesIO(raw),sheet_name=None,engine="openpyxl")
        d=pd.concat(sheets.values(),ignore_index=True)
    d=d.rename(columns={"Invoice":"InvoiceNo","Price":"UnitPrice","Customer ID":"CustomerID"})
    required=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]
    missing=set(required)-set(d.columns)
    if missing: raise ValueError("Missing columns: "+", ".join(sorted(missing)))
    original=len(d)
    d=d.drop_duplicates().copy()
    d["InvoiceDate"]=pd.to_datetime(d.InvoiceDate,errors="coerce")
    for c in ["Quantity","UnitPrice"]: d[c]=pd.to_numeric(d[c],errors="coerce")
    d=d.dropna(subset=["InvoiceDate","InvoiceNo","StockCode","Quantity","UnitPrice"])
    d=d[(d.Quantity>0)&(d.UnitPrice>0)&~d.InvoiceNo.astype(str).str.upper().str.startswith("C")].copy()
    d["InvoiceNo"]=d.InvoiceNo.astype(str)
    d["StockCode"]=d.StockCode.astype(str)
    d["Description"]=d.Description.fillna("Unknown product").astype(str)
    d["Country"]=d.Country.fillna("Unknown").astype(str)
    d["Revenue"]=d.Quantity*d.UnitPrice
    return d,original

def load_persistent(raw, name):
    if name.lower().endswith(".zip"):
        with zipfile.ZipFile(BytesIO(raw)) as archive:
            members=[i for i in archive.infolist() if not i.is_dir() and not i.filename.startswith("__MACOSX/") and i.filename.lower().endswith((".csv",".xlsx"))]
            if len(members)!=1:
                raise ValueError("ZIP must contain exactly one CSV or Excel dataset.")
            member=members[0]
            if member.file_size>200*1024*1024:
                raise ValueError("Dataset inside ZIP exceeds the 200 MB limit.")
            raw=archive.read(member)
            name=member.filename
    key=hashlib.sha256(raw).hexdigest()
    folder=Path(__file__).resolve().parents[1]/"data"/"processed"
    target=folder/("retail-v2-"+name.rsplit(".",1)[-1].lower()+"-"+key+".parquet")
    try:
        import pyarrow.parquet as pq
        table=pq.read_table(target)
        original=int(table.schema.metadata[b"original_rows"])
        return table.to_pandas(),original,"Local Parquet cache"
    except Exception:
        pass
    d,original=load(raw,name)
    tmp=None
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
        folder.mkdir(parents=True,exist_ok=True)
        table=pa.Table.from_pandas(d,preserve_index=False)
        metadata=dict(table.schema.metadata or {})
        metadata[b"original_rows"]=str(original).encode()
        with tempfile.NamedTemporaryFile(dir=folder,suffix=".tmp",delete=False) as handle:
            tmp=handle.name
        pq.write_table(table.replace_schema_metadata(metadata),tmp,compression="snappy")
        os.replace(tmp,target)
    except Exception:
        if tmp and os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass
    return d,original,"Fresh import"

def customers(d):
    x=d.dropna(subset=["CustomerID"])
    r=x.groupby("CustomerID").agg(Last=("InvoiceDate","max"),Frequency=("InvoiceNo","nunique"),Monetary=("Revenue","sum"))
    r["Recency"]=(d.InvoiceDate.max().normalize()-r.Last.dt.normalize()).dt.days
    if len(r):
        recent=r.Recency<=r.Recency.median()
        valuable=r.Monetary>=r.Monetary.median()
        r["Segment"]="Hibernating"
        r.loc[recent,"Segment"]="Active"
        r.loc[valuable & ~recent,"Segment"]="At risk"
        r.loc[valuable & recent,"Segment"]="Champions"
    return r.reset_index()

st.sidebar.markdown('<div class="sidebar-brand">Smart E-Commerce Intelligence &amp; Customer Analytics Platform</div>', unsafe_allow_html=True)
st.sidebar.caption("Commerce intelligence workspace")
page=st.sidebar.radio("Workspace",["Simple Data Explorer","Executive Overview","Sales Analytics","Customer Intelligence","Product Intelligence","Customer Details","Sales Forecasting","Churn Prediction","Product Relationship Map","Customer Digital Twin","Business Anomaly Radar","Data Quality"])
upload=st.sidebar.file_uploader("Import retail data",type=["csv","xlsx","zip"])
files=sorted(p for p in (Path(__file__).resolve().parents[1]/"data"/"raw").glob("*") if p.suffix.lower() in [".csv",".xlsx",".zip"])
if page=="Simple Data Explorer" or (upload is None and not files):
    hero()
st.title(page)
st.caption("BUSINESS ANALYTICS")
if upload is None and not files:
    st.subheader("Turn transactions into decisions")
    st.write("Import a real retail dataset to unlock revenue trends, customer segments and product insights.")
    st.link_button("Get UCI Online Retail II dataset","https://archive.ics.uci.edu/dataset/502/online+retail+ii")
    st.info("Upload a CSV, Excel workbook or ZIP containing one dataset using the sidebar, or place it in data/raw.")
    st.stop()
try:
    if upload is not None:
        identity=("upload",upload.name,upload.size,getattr(upload,"file_id",None) or hashlib.sha256(upload.getbuffer()).hexdigest())
    else:
        stat=files[0].stat()
        identity=("local",str(files[0]),stat.st_mtime_ns,stat.st_size)
    if st.session_state.get("retail_source")!=identity:
        with st.spinner("Loading retail dataset..."):
            start=time.perf_counter()
            raw=upload.getvalue() if upload is not None else files[0].read_bytes()
            name=upload.name if upload is not None else files[0].name
            d,original,method=load_persistent(raw,name)
            st.session_state["retail_data"]=(d,original,method,time.perf_counter()-start)
            st.session_state["retail_source"]=identity
            st.session_state.pop("retail_filters",None)
    d,original,method,elapsed=st.session_state["retail_data"]
except Exception as e:
    st.error(str(e)); st.stop()
if d.empty: st.warning("No valid transactions found."); st.stop()
st.sidebar.success(f"{len(d):,} valid transaction lines")
st.sidebar.caption(f"{method} · {elapsed:.2f}s initial load · retained in session")
dates=st.sidebar.date_input("Date range",(d.InvoiceDate.min().date(),d.InvoiceDate.max().date()))
countries=st.sidebar.multiselect("Markets",sorted(d.Country.unique()))
filter_key=(identity,tuple(dates),tuple(sorted(countries)))
state=st.session_state.get("retail_filters")
if state is None or state["key"]!=filter_key:
    x=d
    if len(dates)==2:
        lo=pd.Timestamp(dates[0]); hi=pd.Timestamp(dates[1])+pd.Timedelta(days=1)
        if lo>d.InvoiceDate.min() or hi<=d.InvoiceDate.max():
            x=x.loc[(x.InvoiceDate>=lo)&(x.InvoiceDate<hi)]
    if countries: x=x.loc[x.Country.isin(countries)]
    state={"key":filter_key,"data":x,"aggregates":{}}
    st.session_state["retail_filters"]=state
x=state["data"]
if x.empty: st.warning("No matching transactions."); st.stop()

def aggregate(key,fn):
    cache=state["aggregates"]
    if key not in cache: cache[key]=fn()
    return cache[key]

if page in ("Customer Intelligence","Customer Details","Customer Digital Twin","Churn Prediction"):
    r=aggregate("customers",lambda:customers(x))
if page in ("Executive Overview","Sales Analytics","Sales Forecasting"):
    sales=aggregate("daily",lambda:x.set_index("InvoiceDate").Revenue.resample("D").sum())
if page in ("Executive Overview","Product Intelligence","Customer Details"):
    products=aggregate("products",lambda:x.groupby("Description").agg(Revenue=("Revenue","sum"),Units=("Quantity","sum")).sort_values("Revenue",ascending=False))
def chart(fig):
    fig.update_layout(template="plotly_white",margin=dict(l=10,r=10,t=35,b=10),colorway=["#087f8c","#e6a23c","#54748c","#a56c93"])
    st.plotly_chart(fig,use_container_width=True)
if page=="Simple Data Explorer":
    simple_explorer(x,original,len(d),aggregate,chart)
elif page=="Executive Overview":
    a,b,c,e=st.columns(4)
    orders=aggregate("order_count",lambda:x.InvoiceNo.nunique())
    revenue=aggregate("revenue",lambda:x.Revenue.sum())
    a.metric("Revenue",f"{revenue:,.2f}")
    b.metric("Orders",f"{orders:,}")
    c.metric("Customers",f"{aggregate('customer_count',lambda:x.CustomerID.nunique()):,}")
    e.metric("Average order",f"{revenue/orders:,.2f}")
    chart(px.area(sales.resample("MS").sum(),title="Monthly revenue"))
    a,b=st.columns(2)
    with a: chart(px.bar(products.head(10).reset_index(),x="Revenue",y="Description",orientation="h",title="Top products"))
    with b: chart(px.bar(aggregate("market_revenue",lambda:x.groupby("Country").Revenue.sum().nlargest(10)),title="Leading markets"))
elif page=="Sales Analytics":
    period=st.selectbox("Granularity",["Daily","Monthly","Yearly"])
    s=sales.resample({"Daily":"D","Monthly":"MS","Yearly":"YS"}[period]).sum()
    chart(px.line(s,title="Revenue over time"))
    st.dataframe(pd.DataFrame({"Revenue":s,"Growth %":s.pct_change()*100}))
    chart(px.bar(aggregate("hour_revenue",lambda:x.groupby(x.InvoiceDate.dt.hour).Revenue.sum()),title="Revenue by hour"))
elif page=="Customer Intelligence":
    if r.empty: st.warning("Customer IDs required."); st.stop()
    chart(px.scatter(r,x="Recency",y="Monetary",color="Segment",size="Frequency",title="Customer value map"))
    st.caption("Segments use median recency and spending thresholds; these are not K-means clusters.")
    st.dataframe(r.sort_values("Monetary",ascending=False),use_container_width=True)
elif page=="Product Intelligence":
    chart(px.bar(products.head(15).reset_index(),x="Revenue",y="Description",orientation="h"))
    st.dataframe(products,use_container_width=True)
    product=st.selectbox("Explore frequently co-purchased items",products.index)
    invoices=x.loc[x.Description==product,"InvoiceNo"].unique()
    related=x[x.InvoiceNo.isin(invoices)&(x.Description!=product)].groupby("Description").InvoiceNo.nunique().nlargest(10)
    st.dataframe(related.rename("Shared orders"))
elif page=="Customer Details":
    if r.empty: st.warning("Customer IDs required."); st.stop()
    customer=st.selectbox("Customer ID",r.CustomerID)
    st.dataframe(r[r.CustomerID==customer])
    history=x[x.CustomerID==customer]
    chart(px.bar(history.groupby("Description").Revenue.sum().nlargest(10),title="Customer purchases"))
    st.dataframe(history,use_container_width=True)
    st.subheader("Popular products not previously purchased")
    st.dataframe(products[~products.index.isin(history.Description)].head(10))
elif page=="Product Relationship Map":
    product_map(x,chart)
elif page=="Customer Digital Twin":
    digital_twin(x,r,chart)
elif page=="Business Anomaly Radar":
    anomaly_radar(x,chart)
elif page=="Sales Forecasting":
    st.caption("Baseline: mean daily revenue over the previous 7 days.")
    if len(sales)<15: st.warning("At least 15 days required."); st.stop()
    test=sales.iloc[-7:]; prediction=sales.shift(1).rolling(7).mean().loc[test.index]
    st.metric("Backtest MAE",f"{(test-prediction).abs().mean():,.2f}")
    horizon=st.slider("Forecast days",7,60,30)
    future=pd.Series(sales.tail(7).mean(),index=pd.date_range(sales.index[-1]+pd.Timedelta(days=1),periods=horizon))
    chart(px.line(pd.concat([sales.rename("Actual"),future.rename("Forecast")],axis=1),title="Daily revenue forecast"))
elif page=="Churn Prediction":
    st.caption("Inactivity screening only — not a trained churn probability model.")
    days=st.slider("Inactivity threshold (days)",30,180,90)
    if r.empty: st.warning("Customer IDs required."); st.stop()
    risk=r[r.Recency>=days].sort_values("Monetary",ascending=False)
    st.metric("Inactive customers",len(risk))
    st.dataframe(risk,use_container_width=True)
    st.write("Retention action: prioritize high historical spenders for targeted reactivation campaigns.")
else:
    st.metric("Original rows",f"{original:,}")
    st.metric("Valid rows",f"{len(d):,}")
    st.metric("Excluded rows",f"{original-len(d):,}")
    st.metric("Missing customer IDs",f"{d.CustomerID.isna().sum():,}")
    st.dataframe(d.head(100))
    st.download_button("Export filtered transactions",x.to_csv(index=False),"transactions.csv","text/csv")
