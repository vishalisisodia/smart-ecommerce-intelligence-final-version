"""Plain-language retail data exploration; no external AI services."""
import math
import pandas as pd
import plotly.express as px
import streamlit as st

LABELS={"InvoiceNo":"Order Number","StockCode":"Product Code","Description":"Product Name",
        "Quantity":"Items Bought","InvoiceDate":"Purchase Date","UnitPrice":"Price of One Item",
        "CustomerID":"Customer Number","Country":"Customer's Country","Revenue":"Total Money Spent"}

def simple_rows(data):
    table=data[list(LABELS)].rename(columns=LABELS).copy()
    table["Product Name"]=table["Product Name"].astype(str).str.strip()
    table["Purchase Date"]=table["Purchase Date"].dt.strftime("%d %b %Y, %H:%M")
    table["Customer Number"]=table["Customer Number"].map(customer_label)
    return table

def customer_label(value):
    if pd.isna(value): return "Unknown customer"
    return str(value).removesuffix(".0")

def money(value):
    return f"{value:,.2f}"

def simple_explorer(x, original, cleaned, aggregate, chart):
    st.subheader("Understand your data in seconds")
    st.caption("A simple view of completed positive sales. Cancelled and invalid rows are excluded; amounts use the dataset's original currency (GBP for UCI Online Retail).")
    def summary():
        return {
            "orders":x.InvoiceNo.nunique(),"items":x.Quantity.sum(),"revenue":x.Revenue.sum(),
            "customers":x.CustomerID.nunique(),"markets":x.Country.nunique(),
            "products":x.groupby("Description").Quantity.sum().sort_values(ascending=False),
            "countries":x.groupby("Country").Revenue.sum().sort_values(ascending=False),
            "daily":x.set_index("InvoiceDate").Revenue.resample("MS").sum(),
        }
    s=aggregate("simple_summary",summary)
    a,b,c,d=st.columns(4)
    a.metric("Shopping orders",f"{s['orders']:,}",help="Number of different order numbers.")
    b.metric("Items sold",f"{s['items']:,.0f}",help="Total number of individual units bought.")
    c.metric("Money from sales",money(s["revenue"]),help="Items bought multiplied by price per item, added together.")
    d.metric("Known shoppers",f"{s['customers']:,}",help="Different recorded customer numbers.")
    st.info(f"People placed {s['orders']:,} orders, bought {s['items']:,.0f} items and spent {money(s['revenue'])} across {s['markets']} markets. The most purchased product was {s['products'].index[0]}. The market with the most sales money was {s['countries'].index[0]}.")
    st.caption(f"Dataset cleaning: {original:,} original rows; {cleaned:,} valid rows; {original-cleaned:,} excluded rows. Current date and country filters show {len(x):,} product lines. One order can contain many product lines.")
    a,b=st.columns(2)
    with a:
        chart(px.bar(s["products"].head(8).sort_values().rename("Items sold").reset_index(),x="Items sold",y="Description",orientation="h",title="What people bought most",labels={"Description":"Product"}))
    with b:
        chart(px.line(s["daily"].rename("Money from sales").reset_index(),x="InvoiceDate",y="Money from sales",markers=True,title="How sales changed over time",labels={"InvoiceDate":"Month"}))
    st.subheader("Explore the transactions")
    st.write("Use the choices below to find purchases without reading thousands of rows.")
    a,b,c=st.columns(3)
    name=a.selectbox("Choose a product",["All products"]+sorted(s["products"].index.astype(str).tolist()),key="simple_product")
    mode=b.selectbox("Show purchases",["All purchases","Single-item purchases","Multiple-item purchases","Known customers only","Unknown customers only"],key="simple_mode")
    order=c.selectbox("Sort by",["Original order","Newest first","Biggest spending first","Most items first"],key="simple_sort")
    subset=x
    if name!="All products": subset=subset[subset.Description==name]
    if mode=="Single-item purchases": subset=subset[subset.Quantity==1]
    if mode=="Multiple-item purchases": subset=subset[subset.Quantity>1]
    if mode=="Known customers only": subset=subset[subset.CustomerID.notna()]
    if mode=="Unknown customers only": subset=subset[subset.CustomerID.isna()]
    if order!="Original order":
        subset=subset.sort_values({"Newest first":"InvoiceDate","Biggest spending first":"Revenue","Most items first":"Quantity"}[order],ascending=False,kind="stable")
    if subset.empty:
        st.warning("No purchases match these choices."); return
    a,b,c=st.columns(3)
    a.metric("Matching product lines",f"{len(subset):,}")
    b.metric("Matching items",f"{subset.Quantity.sum():,.0f}")
    c.metric("Matching sales money",money(subset.Revenue.sum()))
    size=st.selectbox("Rows per page",[10,25,50,100],index=1,key="simple_size")
    pages=math.ceil(len(subset)/size)
    page=int(st.number_input("Page",min_value=1,max_value=pages,value=1,key=f"simple_page_{pages}"))
    preview=subset.iloc[(page-1)*size:page*size]
    st.dataframe(simple_rows(preview),hide_index=True,use_container_width=True,column_config={
        "Price of One Item":st.column_config.NumberColumn(format="%.2f"),
        "Total Money Spent":st.column_config.NumberColumn(format="%.2f")})
    st.caption(f"Page {page:,} of {pages:,}. Only this page is rendered for speed.")
    st.subheader("Read a purchase like a story")
    selected=st.selectbox("Choose a line from this page",list(range(len(preview))),format_func=lambda i:f"{i+1}. {preview.iloc[i].Description} — order {preview.iloc[i].InvoiceNo}",key=f"simple_story_{len(preview)}")
    row=preview.iloc[selected]
    st.info(f"On {row.InvoiceDate:%d %B %Y}, {customer_label(row.CustomerID)} from {row.Country} bought {row.Quantity:g} of {row.Description}. Each cost {money(row.UnitPrice)}, so this product line cost {money(row.Revenue)} in total.")
    st.write(f"**Easy calculation:** {row.Quantity:g} items × {money(row.UnitPrice)} = {money(row.Revenue)}")
    st.download_button("Download this page as easy CSV",simple_rows(preview).to_csv(index=False).encode("utf-8-sig"),"simple_purchases_page.csv","text/csv")
    # Explicit action keeps expensive full CSV serialization out of normal page reruns.
    if st.button("Prepare all matching rows for download",key="simple_export"):
        with st.spinner("Preparing your simplified dataset..."):
            csv=simple_rows(subset).to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download all matching rows",csv,"simple_purchases_all.csv","text/csv")
    with st.expander("What does each column mean?"):
        for original_name,easy in LABELS.items():
            st.write(f"**{easy}** — originally called {original_name}")
        st.write("Money from sales is not profit. A customer number is an anonymous ID, not a person's name.")
