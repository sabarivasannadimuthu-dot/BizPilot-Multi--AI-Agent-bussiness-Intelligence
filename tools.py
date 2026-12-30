"""Deterministic calculations. Agents never do the maths themselves."""
import pandas as pd
load=lambda n: pd.read_csv(f"data/datasets/{n}.csv")

def analyse_invoices() -> dict:
    """Duplicates, missing values, wrong totals and outstanding amount."""
    d=load("invoices")
    return {"duplicates":sorted(d[d.invoice_id.duplicated(keep=False)].invoice_id.unique().tolist()),
      "missing":d[d.isna().any(axis=1)].invoice_id.tolist(),
      "wrong_totals":d[(d.invoice_amount+d.tax_amount-d.total_amount).abs()>0.01].invoice_id.tolist(),
      "outstanding":round(float(d[d.payment_status=="unpaid"].total_amount.sum()),2)}

def analyse_expenses() -> dict:
    """Category totals, monthly totals and unusual expenses."""
    d=load("expenses")
    return {"total":float(d.amount.sum()),"by_category":d.groupby("category").amount.sum().to_dict(),
      "by_month":d.groupby(d.transaction_date.str[:7]).amount.sum().to_dict(),
      "unusual":d[d.amount>d.amount.mean()+3*d.amount.std()].expense_id.tolist()}

def get_low_stock() -> list:
    """Low-stock products with reorder quantity."""
    d=load("inventory"); d=d[d.current_stock<=d.reorder_level]
    return d.assign(reorder_qty=2*d.reorder_level-d.current_stock)[["product_id","product_name","current_stock","reorder_qty"]].to_dict("records")

def analyse_sales() -> dict:
    """Revenue by month, category, region and top products."""
    d=load("sales"); g=lambda k:d.groupby(k).total_revenue.sum().round(2)
    return {"total":round(float(d.total_revenue.sum()),2),"by_month":g(d.order_date.str[:7]).to_dict(),
      "by_category":g("category").to_dict(),"by_region":g("region").to_dict(),"top_products":g("product_name").nlargest(5).to_dict()}

def get_invoice_details(invoice_id:str)->list:
    """Records for one invoice ID, e.g. INV0001."""
    d=load("invoices"); return d[d.invoice_id==invoice_id.strip().upper()].fillna("").to_dict("records")

def get_business_summary()->dict:
    """Headline figures."""
    s,e,i=analyse_sales(),analyse_expenses(),analyse_invoices()
    return {"revenue":s["total"],"expenses":e["total"],"outstanding":i["outstanding"],"low_stock":len(get_low_stock())}

def generate_business_report(period:str="monthly")->str:
    """Markdown report, weekly or monthly, from the latest data date."""
    if period not in ("weekly","monthly"): raise ValueError("period must be weekly or monthly")
    out=[f"# {period.title()} business report (fictional data)"]
    for label,name,date,col in [("Revenue","sales","order_date","total_revenue"),("Expenses","expenses","transaction_date","amount")]:
        d=load(name); t=pd.to_datetime(d[date]); days=7 if period=="weekly" else 30; end=t.max()
        cur=d[t>end-pd.Timedelta(days=days)][col].sum(); prev=d[(t<=end-pd.Timedelta(days=days))&(t>end-pd.Timedelta(days=2*days))][col].sum()
        out.append(f"- {label}, {days} days to {end.date()}: {cur:,.2f} (previous {days} days: {prev:,.2f})")
    return "\n".join(out+[f"- Low-stock products now: {len(get_low_stock())}"])
