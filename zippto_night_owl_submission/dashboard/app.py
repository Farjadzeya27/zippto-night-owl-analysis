
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Zippto Night Owl",page_icon="🦉",layout="wide")
st.title("🦉 Zippto Night Owl | Late-night unit economics")
st.caption("Interactive analysis of the supplied 16-week order dataset. Refund rows remain as negative revenue reversals.")
data_path=Path(__file__).resolve().parents[1]/"data"/"cleaned_orders.csv.gz"
@st.cache_data
def load_data():
    d=pd.read_csv(data_path,parse_dates=["created_ist"])
    return d
df=load_data()
cities=sorted(df.city_clean.dropna().unique())
city=st.sidebar.multiselect("City",cities,default=cities)
bands=sorted(df.hour_band.dropna().unique())
band=st.sidebar.multiselect("Hour band",bands,default=bands)
weeks=sorted(df.week_start.dropna().unique())
week=st.sidebar.select_slider("Week range",options=weeks,value=(weeks[0],weeks[-1]))
f=df[df.city_clean.isin(city)&df.hour_band.isin(band)&df.week_start.between(week[0],week[1])]
deliv=f[f.status=="DELIVERED"]
night=f[f.is_night==True]
c1,c2,c3,c4=st.columns(4)
c1.metric("Delivered orders",f"{len(deliv):,}")
c2.metric("GMV",f"₹{deliv.gmv.sum()/1e6:,.2f}M")
c3.metric("Contribution margin",f"₹{f.contribution_margin.sum()/1e6:,.2f}M")
c4.metric("Night contribution margin",f"₹{night.contribution_margin.sum()/1e3:,.1f}K")
st.subheader("Demand and contribution by hour band")
h=f.groupby("hour_band",observed=False).agg(
    delivered_orders=("status",lambda s:(s=="DELIVERED").sum()),
    contribution_margin=("contribution_margin","sum")).reset_index()
left,right=st.columns(2)
left.plotly_chart(px.bar(h,x="hour_band",y="delivered_orders",title="Delivered orders by hour band"),use_container_width=True)
right.plotly_chart(px.bar(h,x="hour_band",y="contribution_margin",title="Contribution margin incl. refund reversals"),use_container_width=True)
st.subheader("City × hour economics")
ch=f.groupby(["city_clean","hour_band"],observed=False).agg(
    contribution_margin=("contribution_margin","sum"),
    delivered_orders=("status",lambda s:(s=="DELIVERED").sum())).reset_index()
st.plotly_chart(px.density_heatmap(ch,x="hour_band",y="city_clean",z="contribution_margin",
    title="Contribution margin by city and hour band",text_auto=".2s"),use_container_width=True)
st.subheader("Weekly late-night demand")
w=night[night.status=="DELIVERED"].groupby("week_start").size().rename("night_orders").reset_index()
st.plotly_chart(px.line(w,x="week_start",y="night_orders",markers=True),use_container_width=True)
st.subheader("Filtered order data")
st.dataframe(f[["order_id","city_clean","created_ist","hour_band","status","gmv","discount",
                "delivery_fee","net_revenue","contribution_margin"]].head(500),use_container_width=True)
st.caption("Method: local timestamps are interpreted as IST; Z-suffixed timestamps are UTC and converted to IST. Fixed night-store cost is allocated across delivered orders per store-night.")
