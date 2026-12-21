
"""Rebuild the clean analytical dataset from the challenge ZIP.
Run: python notebooks/clean_and_analyse.py --zip zippto_night_owl_v1.zip
"""
import argparse, zipfile, json
import pandas as pd, numpy as np

def build(zip_path, output_path):
    with zipfile.ZipFile(zip_path) as z:
        orders=pd.read_csv(z.open("orders.csv"))
        stores=pd.read_csv(z.open("stores.csv"))
        rider_cost=pd.read_csv(z.open("cost_rider_by_hour.csv"))
        costs=json.loads(z.read("cost_sheet.json").decode())
    ts=orders.created_at.astype(str); zmask=ts.str.endswith("Z")
    utc=pd.Series(pd.NaT,index=orders.index,dtype="datetime64[ns, UTC]")
    utc.loc[zmask]=pd.to_datetime(ts[zmask],utc=True,errors="coerce")
    utc.loc[~zmask]=pd.to_datetime(ts[~zmask],errors="coerce").dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC")
    orders["created_ist"]=utc.dt.tz_convert("Asia/Kolkata")
    city_map={"bengaluru":"Bengaluru","bangalore":"Bengaluru","blr":"Bengaluru",
              "mumbai":"Mumbai","bombay":"Mumbai","gurugram":"Gurugram","gurgaon":"Gurugram",
              "hyderabad":"Hyderabad","hyd":"Hyderabad"}
    orders["city_clean"]=orders.city.astype(str).str.strip().str.lower().map(city_map)
    orders=orders.sort_values(["order_id","source_system"]).drop_duplicates("order_id",keep="first")
    orders["hour_ist"]=orders.created_ist.dt.hour
    orders["date_ist"]=orders.created_ist.dt.strftime("%Y-%m-%d")
    orders["week_start"]=orders.created_ist.dt.to_period("W").dt.start_time.dt.strftime("%Y-%m-%d")
    orders["hour_band"]=pd.cut(orders.hour_ist,[-1,3,6,10,16,20,23],
        labels=["00-03","04-06","07-10","11-16","17-20","21-23"]).astype(str)
    x=orders[(~orders.is_test)&(orders.status!="CANCELLED")].copy()
    x=x.merge(rider_cost,left_on="hour_ist",right_on="hour",how="left")
    x=x.merge(stores[["store_id","night_enabled"]],on="store_id",how="left")
    x["net_revenue"]=(x.gmv-x.discount)*costs["gross_margin_on_goods"]+x.delivery_fee
    x["rider_cost_alloc"]=np.where(x.status=="DELIVERED",x.rider_cost_per_order,0)
    x["packaging_cost_alloc"]=np.where(x.status=="DELIVERED",costs["packaging_cost_per_order"],0)
    x["night_key"]=x.store_id.astype(str)+"_"+x.date_ist
    n=x[(x.status=="DELIVERED")&(x.hour_ist<=3)&(x.night_enabled)]
    nct=n.groupby("night_key").order_id.transform("count")
    alloc=dict(zip(n.night_key,costs["night_store_cost_per_store_per_night_inr"]/nct))
    x["store_cost_alloc"]=np.where((x.status=="DELIVERED")&(x.hour_ist<=3)&(x.night_enabled),x.night_key.map(alloc),0)
    x["contribution_margin"]=x.net_revenue-x.rider_cost_alloc-x.packaging_cost_alloc-x.store_cost_alloc
    x["is_night"]=x.hour_ist.between(0,3)
    cols=["order_id","customer_id","store_id","rider_id","city_clean","created_ist","date_ist","week_start",
          "hour_ist","hour_band","status","gmv","discount","delivery_fee","promo_code","promised_minutes",
          "delivered_minutes","net_revenue","rider_cost_alloc","packaging_cost_alloc","store_cost_alloc",
          "contribution_margin","is_night","night_enabled"]
    x[cols].to_csv(output_path,index=False,compression="gzip")
    print({"raw_rows":len(orders),"clean_rows":len(x),"duplicates_removed":int(orders.order_id.duplicated().sum())})
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--zip",required=True); ap.add_argument("--out",default="data/cleaned_orders.csv.gz")
    args=ap.parse_args(); build(args.zip,args.out)
