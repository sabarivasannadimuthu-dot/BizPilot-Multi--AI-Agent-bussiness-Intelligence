"""Create fictional CSVs (fixed seed)."""
import random, datetime as dt, pandas as pd
from pathlib import Path
random.seed(42); D=Path("data/datasets"); R=random.randint
day=lambda: str(dt.date(2026,1,1)+dt.timedelta(R(0,360)))
def save(name,rows): pd.DataFrame(rows).to_csv(D/f"{name}.csv",index=False)
save("vendors",[dict(vendor_id=f"V{i:03}",vendor_name=f"Demo Vendor {i}",vendor_category=random.choice(["Supplies","Logistics","Services"]),contact_email=f"vendor{i}@example.com",status="active",payment_terms="Net 30") for i in range(1,51)])
inv=[]
for i in range(1,301):
    a=R(500,50000);t=round(a*.18,2);v=R(1,50);d=day()
    inv.append(dict(invoice_id=f"INV{i:04}",vendor_id=f"V{v:03}",vendor_name=f"Demo Vendor {v}",invoice_date=d,due_date=str(dt.date.fromisoformat(d)+dt.timedelta(30)),invoice_amount=a,tax_amount=t,total_amount=round(a+t,2),payment_status=random.choice(["paid","unpaid"]),category="Supplies",description="Fictional purchase"))
inv[10]["invoice_id"]="INV0001"; inv[20]["total_amount"]+=999; inv[30]["vendor_name"]=None  # planted errors
save("invoices",inv)
cats=["Rent","Travel","Marketing","Utilities","Supplies"]
save("expenses",[dict(expense_id=f"E{i:05}",transaction_date=day(),category=random.choice(cats),description="Fictional expense",amount=R(100,5000) if i%250 else 90000,department=random.choice(["Ops","Sales","HR"]),payment_method="card",approval_status="approved") for i in range(1,1001)])
prod=[dict(product_id=f"P{i:03}",product_name=f"Item {i}",category=random.choice(["Grocery","Stationery","Electronics"]),current_stock=R(0,150),reorder_level=30,unit_cost=R(20,500),supplier_id=f"V{R(1,50):03}",last_updated="2026-12-27") for i in range(1,201)]
for p in prod: p["selling_price"]=round(p["unit_cost"]*1.3,2)
save("inventory",prod)
sales=[]
for i in range(1,2001):
    p=random.choice(prod);q=R(1,10);disc=random.choice([0,.05,.1])
    sales.append(dict(transaction_id=f"T{i:05}",order_date=day(),product_id=p["product_id"],product_name=p["product_name"],category=p["category"],quantity=q,unit_price=p["selling_price"],discount=disc,total_revenue=round(q*p["selling_price"]*(1-disc),2),region=random.choice(["North","South","East","West"])))
save("sales",sales)
m=lambda df,c,col:df.groupby(df[c].str[:7])[col]
s,e,iv=pd.DataFrame(sales),pd.read_csv(D/"expenses.csv"),pd.DataFrame(inv)
k=pd.DataFrame({"total_revenue":m(s,"order_date","total_revenue").sum(),"total_expenses":m(e,"transaction_date","amount").sum(),"order_count":m(s,"order_date","total_revenue").count(),"outstanding_invoice_amount":iv[iv.payment_status=="unpaid"].groupby(iv.invoice_date.str[:7]).total_amount.sum()})
k["inventory_value"]=sum(p["current_stock"]*p["unit_cost"] for p in prod)
k.rename_axis("date").to_csv(D/"business_kpis.csv")
print("Data ready")
