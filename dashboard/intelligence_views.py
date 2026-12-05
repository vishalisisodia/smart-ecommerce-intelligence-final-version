"""Interactive product, customer and anomaly intelligence views."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from sklearn.ensemble import IsolationForest

@st.cache_data(show_spinner=False)
def basket_data(x):
    b=x[["InvoiceNo","StockCode","Description"]].copy()
    b["StockCode"]=b.StockCode.astype(str)
    names=b.drop_duplicates("StockCode").set_index("StockCode").Description.astype(str)
    b=b[["InvoiceNo","StockCode"]].drop_duplicates()
    counts=b.groupby("StockCode").InvoiceNo.nunique().sort_values(ascending=False)
    return b,names,counts,b.InvoiceNo.nunique()

@st.cache_data(show_spinner=False)
def associations(b,counts,total,anchor):
    selected=b.loc[b.StockCode==anchor,"InvoiceNo"]
    hits=b[b.InvoiceNo.isin(selected)&(b.StockCode!=anchor)].groupby("StockCode").InvoiceNo.nunique()
    out=hits.rename("Shared orders").to_frame()
    out["Support"]=out["Shared orders"]/total
    out["Confidence"]=out["Shared orders"]/counts.loc[anchor]
    out["Lift"]=out.Confidence/(counts.reindex(out.index)/total)
    return out.sort_values("Shared orders",ascending=False)

def product_map(x,chart):
    st.subheader("Discover products that sell together")
    st.caption("Each link represents distinct orders containing both products. Hover for support, confidence and lift.")
    b,names,counts,total=basket_data(x)
    if counts.empty:
        st.info("No products available."); return
    anchor=st.selectbox("Focus product",counts.index.tolist(),format_func=lambda c:f"{names[c]} · {c}")
    a,c,e=st.columns(3)
    minimum=a.slider("Minimum shared orders",1,max(2,min(100,int(counts[anchor]))),1)
    limit=c.slider("Connections",5,30,12)
    ordering=e.selectbox("Rank by",["Shared orders","Lift","Confidence"])
    rel=associations(b,counts,total,anchor)
    rel=rel[rel["Shared orders"]>=minimum].sort_values(ordering,ascending=False).head(limit)
    a,c,e=st.columns(3)
    a.metric("Focus product orders",f"{counts[anchor]:,}")
    c.metric("Visible connections",len(rel))
    e.metric("Total orders",f"{total:,}")
    if rel.empty:
        st.info("No matching co-purchases. Select another product or reduce the minimum."); return
    fig=go.Figure()
    angles=np.linspace(0,2*np.pi,len(rel),endpoint=False)
    xs=np.cos(angles); ys=np.sin(angles)
    max_hits=rel["Shared orders"].max()
    for i,(code,row) in enumerate(rel.iterrows()):
        detail=f"{names[code]}<br>Shared orders: {int(row['Shared orders'])}<br>Support: {row.Support:.2%}<br>Confidence: {row.Confidence:.2%}<br>Lift: {row.Lift:.2f}"
        fig.add_trace(go.Scatter(x=[0,xs[i]],y=[0,ys[i]],mode="lines",line=dict(color="#86b9b7",width=1+5*row["Shared orders"]/max_hits),hoverinfo="skip",showlegend=False))
        fig.add_trace(go.Scatter(x=[xs[i]],y=[ys[i]],mode="markers+text",marker=dict(size=13+22*np.sqrt(row["Shared orders"]/max_hits),color="#087f8c",line=dict(color="white",width=2)),text=[str(names[code])[:24]],textposition="top center" if ys[i]>=0 else "bottom center",hovertext=[detail],hoverinfo="text",showlegend=False))
    fig.add_trace(go.Scatter(x=[0],y=[0],mode="markers+text",marker=dict(size=42,color="#e6a23c",line=dict(color="white",width=3)),text=[str(names[anchor])[:32]],textposition="bottom center",hovertext=[f"{names[anchor]} · {counts[anchor]:,} orders"],hoverinfo="text",showlegend=False))
    fig.update_layout(height=560,xaxis=dict(visible=False,range=[-1.55,1.55]),yaxis=dict(visible=False,range=[-1.35,1.35]),dragmode="pan",title="Product relationship network")
    chart(fig)
    table=rel.copy()
    table.insert(0,"Product",names.reindex(table.index))
    st.dataframe(table,use_container_width=True,column_config={"Support":st.column_config.NumberColumn(format="percent"),"Confidence":st.column_config.NumberColumn(format="percent"),"Lift":st.column_config.NumberColumn(format="%.2f")})
    st.caption("Support = pair orders / all orders; confidence = pair orders / focus orders; lift above 1 indicates positive association, not causation.")
    st.download_button("Export product relationships",table.to_csv().encode("utf-8"),"product_relationships.csv","text/csv")

def digital_twin(x,r,chart):
    st.subheader("Customer 360 · Behavioral profile")
    st.caption("Historical purchasing behavior within the current filters. Estimates are not verified future outcomes.")
    if r.empty:
        st.warning("Customer IDs are required."); return
    customer=st.selectbox("Select customer",r.CustomerID.tolist(),key="twin_customer")
    profile=r.loc[r.CustomerID==customer].iloc[0]
    h=x.loc[x.CustomerID==customer].sort_values("InvoiceDate")
    orders=h.groupby("InvoiceNo").agg(Date=("InvoiceDate","min"),Spend=("Revenue","sum"),Units=("Quantity","sum")).sort_values("Date")
    a,b,c,e=st.columns(4)
    a.metric("Historical spend",f"{profile.Monetary:,.2f}")
    b.metric("Orders",int(profile.Frequency))
    c.metric("Average basket",f"{orders.Spend.mean():,.2f}")
    e.metric("Days inactive",int(profile.Recency))
    threshold=st.slider("Inactivity threshold (days)",30,180,90,key="twin_threshold")
    status="At risk" if profile.Recency>=threshold else "Recently active"
    st.write(f"**Segment:** {profile.Segment}  |  **Inactivity status:** {status}  |  **Market:** {h.Country.mode().iloc[0]}")
    gaps=orders.Date.dt.normalize().drop_duplicates().diff().dropna().dt.days
    if len(gaps)>=2:
        gap=float(gaps.median())
        estimate=orders.Date.max().normalize()+pd.Timedelta(days=gap)
        st.metric("Typical purchase interval",f"{gap:.0f} days")
        st.caption(f"Indicative next purchase date based on historical median interval: {estimate:%d %b %Y}. This is a heuristic, not an ML forecast.")
    else:
        st.info("At least three distinct purchase dates are needed to estimate a typical interval.")
    l,k=st.columns(2)
    with l:
        chart(px.line(orders.reset_index(),x="Date",y="Spend",markers=True,title="Purchase journey"))
    with k:
        fav=h.groupby("Description").Quantity.sum().nlargest(8).reset_index()
        chart(px.bar(fav,x="Quantity",y="Description",orientation="h",title="Favourite products"))
    st.subheader("Personalized cross-selling")
    b,names,counts,total=basket_data(x)
    owned=h.StockCode.astype(str).unique()
    anchor=h.assign(Code=h.StockCode.astype(str)).groupby("Code").Quantity.sum().idxmax()
    rel=associations(b,counts,total,anchor)
    rec=rel.loc[~rel.index.isin(owned)].head(8).copy()
    if rec.empty:
        rec=counts.loc[~counts.index.isin(owned)].head(8).rename("Orders").to_frame()
        st.caption("Fallback: popular products not purchased by this customer.")
    else:
        st.caption(f"Based on co-purchases with favourite item: {names[anchor]}.")
    rec.insert(0,"Product",names.reindex(rec.index))
    st.dataframe(rec,use_container_width=True)
    st.subheader("Suggested action")
    if status=="At risk":
        st.write("Prioritize a reactivation offer or reminder featuring relevant products.")
    elif profile.Frequency==1:
        st.write("Encourage a second purchase with a personalized product bundle.")
    else:
        st.write("Reward repeat purchases with relevant bundles or loyalty benefits.")
    st.subheader("Order timeline")
    st.dataframe(orders.reset_index(),use_container_width=True)
    st.download_button("Export customer history",h.to_csv(index=False).encode("utf-8"),"customer_history.csv","text/csv")

@st.cache_data(show_spinner=False)
def daily_anomalies(x,window,sensitivity):
    daily=x.set_index("InvoiceDate").resample("D").agg(Revenue=("Revenue","sum"),Orders=("InvoiceNo","nunique"),Units=("Quantity","sum"))
    previous=daily.Revenue.shift(1).rolling(window,min_periods=max(7,window//2))
    daily["Baseline"]=previous.median()
    mad=previous.apply(lambda z:np.median(np.abs(z-np.median(z))),raw=True)
    spread=np.maximum(mad*1.4826,np.maximum(daily.Baseline.abs()*0.05,0.01))
    daily["Upper"]=daily.Baseline+sensitivity*spread
    daily["Lower"]=(daily.Baseline-sensitivity*spread).clip(lower=0)
    daily["Signal"]=np.select([daily.Revenue>daily.Upper,daily.Revenue<daily.Lower],["Spike","Drop"],default="Normal")
    daily.loc[daily.Baseline.isna(),"Signal"]="Warm-up"
    daily["Deviation"]=daily.Revenue-daily.Baseline
    return daily

@st.cache_data(show_spinner="Scanning unusual orders...")
def unusual_orders(x,rate):
    o=x.groupby("InvoiceNo").agg(Revenue=("Revenue","sum"),Units=("Quantity","sum"),Products=("StockCode","nunique"),Date=("InvoiceDate","min"))
    if len(o)<30: return o.iloc[:0].assign(AnomalyScore=pd.Series(dtype=float)),len(o)
    features=np.log1p(o[["Revenue","Units","Products"]].clip(lower=0))
    model=IsolationForest(n_estimators=100,contamination=rate,random_state=42,n_jobs=2,max_samples=256)
    pred=model.fit_predict(features)
    o["AnomalyScore"]=-model.score_samples(features)
    return o.loc[pred==-1].sort_values("AnomalyScore",ascending=False),len(o)

def anomaly_radar(x,chart):
    st.subheader("Business anomaly radar")
    st.caption("Review unusual revenue changes and orders. A flag is not proof of fraud. Missing calendar days are treated as zero sales.")
    a,b=st.columns(2)
    window=a.select_slider("Historical baseline window (days)",options=[14,28,56],value=28)
    sensitivity=b.slider("Alert threshold (robust deviations)",2.0,6.0,3.5,0.5)
    d=daily_anomalies(x,window,sensitivity)
    flags=d[d.Signal.isin(["Spike","Drop"])]
    a,b,c=st.columns(3)
    a.metric("Revenue alerts",len(flags))
    b.metric("Spikes",int((flags.Signal=="Spike").sum()))
    c.metric("Drops",int((flags.Signal=="Drop").sum()))
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=d.index,y=d.Upper,line=dict(width=0),showlegend=False,hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=d.index,y=d.Lower,fill="tonexty",fillcolor="rgba(8,127,140,0.13)",line=dict(width=0),name="Expected range",hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=d.index,y=d.Baseline,line=dict(color="#64748b",dash="dash"),name="Trailing median"))
    fig.add_trace(go.Scatter(x=d.index,y=d.Revenue,line=dict(color="#087f8c"),name="Actual revenue"))
    for label,color in [("Spike","#d18b22"),("Drop","#c24155")]:
        subset=flags[flags.Signal==label]
        fig.add_trace(go.Scatter(x=subset.index,y=subset.Revenue,mode="markers",marker=dict(size=10,color=color),name=label))
    fig.update_layout(title="Revenue versus historical range",height=430)
    chart(fig)
    st.dataframe(flags.sort_values("Deviation",key=lambda s:s.abs(),ascending=False),use_container_width=True)
    if not flags.empty:
        day=st.selectbox("Investigate alert date",flags.index.tolist(),format_func=lambda v:f"{v:%d %b %Y} · {flags.loc[v,'Signal']}")
        subset=x[x.InvoiceDate.dt.normalize()==day]
        if subset.empty: st.info("No recorded sales on this date.")
        else:
            chart(px.bar(subset.groupby("Description").Revenue.sum().nlargest(10).reset_index(),x="Revenue",y="Description",orientation="h",title="Top products on alert date"))
    st.subheader("Unusual order scanner · Isolation Forest")
    rate=st.slider("Expected anomaly share (%)",1,10,3)/100
    st.caption("Unsupervised screening using order revenue, units and distinct products; the expected share is a model setting, not an observed fraud rate.")
    if st.button("Scan orders",key="scan_orders"):
        result,total=unusual_orders(x,rate)
        if total<30: st.info("At least 30 orders are needed.")
        else:
            st.metric("Flagged orders",len(result))
            st.dataframe(result.head(200),use_container_width=True)
            st.download_button("Export flagged orders",result.to_csv().encode("utf-8"),"unusual_orders.csv","text/csv")
    st.download_button("Export revenue alerts",flags.to_csv().encode("utf-8"),"revenue_alerts.csv","text/csv")
