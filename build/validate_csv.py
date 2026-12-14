"""Independent validation of the dashboard metrics straight from the cleaned CSV (pandas)."""
import sys
import pandas as pd

csv = sys.argv[1]
df = pd.read_csv(csv, low_memory=False)
print("rows, cols:", df.shape)
print("shipping modes (raw):", sorted(df["Shipping Mode"].unique()))

n = len(df)
orders = df["Order Id"].nunique()
customers = df["Customer Id"].nunique()
sales = df["Sales"].sum()
risk = df["Late_delivery_risk"].mean()
order_risk = df.groupby("Order Id")["Late_delivery_risk"].max().mean()
delay = df["Days for shipping (real)"].mean() - df["Days for shipment (scheduled)"].mean()
opc = df.groupby("Customer Id")["Order Id"].nunique()
repeat = int((opc > 1).sum())
one_time = int((opc == 1).sum())

checks = {
    "Total Records": (n, 180519),
    "Unique Orders": (orders, 65752),
    "Unique Customers": (customers, 20652),
    "Delivery Risk %": (round(risk * 100, 2), 54.83),
    "Order-level Delivery Risk %": (round(order_risk * 100, 2), 54.82),
    "Average Shipping Delay": (round(delay, 4), 0.5658),
    "Repeat Customers": (repeat, 11768),
    "One-Time Customers": (one_time, 8884),
    "Repeat Customer %": (round(repeat / customers * 100, 2), 56.98),
    "Standard Class Sales ($M)": (round(df.loc[df["Shipping Mode"].str.lower() == "standard class", "Sales"].sum() / 1e6, 2), 22.02),
    "Consumer Segment Sales ($M)": (round(df.loc[df["Customer Segment"] == "Consumer", "Sales"].sum() / 1e6, 2), 19.10),
}
ok = True
for k, (got, exp) in checks.items():
    status = "PASS" if got == exp else "FAIL"
    ok &= status == "PASS"
    print(f"{status}  {k:30s} got={got}  expected={exp}")
print("Total Sales:", round(sales, 2), " Avg profit/record:", round(df['Order Profit Per Order'].mean(), 4), " Avg discount rate:", round(df['Order Item Discount Rate'].mean(), 6))

g = df.groupby(df["Shipping Mode"]).agg(records=("Sales", "size"), risk=("Late_delivery_risk", "mean"), risk_records=("Late_delivery_risk", "sum"), sales=("Sales", "sum"))
g["sales_per_record"] = g.sales / g.records
print(g.sort_values("risk", ascending=False).round(4).to_string())
r = df.groupby("Order Region").agg(records=("Sales", "size"), risk=("Late_delivery_risk", "mean"), risk_records=("Late_delivery_risk", "sum"))
print("Top risk rate:", r.risk.idxmax(), round(r.risk.max() * 100, 2), "| Top risk volume:", r.risk_records.nlargest(2).to_dict())
seg = df.groupby("Customer Segment").agg(records=("Sales", "size"), sales=("Sales", "sum"))
seg["sales_per_record"] = seg.sales / seg.records
print(seg.round(2).to_string())
cust = df.drop_duplicates("Customer Id").set_index("Customer Id")
cust["type"] = (opc > 1).map({True: "Repeat", False: "One-Time"})
print(pd.crosstab(cust["Customer Segment"], cust["type"], margins=True).to_string())
print(pd.crosstab(cust["Customer Segment"], cust["type"], normalize="index").round(4).to_string())
print("ALL CHECKS PASS" if ok else "SOME CHECKS FAILED")
