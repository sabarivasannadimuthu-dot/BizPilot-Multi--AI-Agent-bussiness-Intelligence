import os, json, glob, pandas as pd, streamlit as st, plotly.express as px
from dotenv import load_dotenv
import tools, guardrails
load_dotenv()
st.set_page_config(page_title="BizPilot AI",layout="wide")
st.title("BizPilot AI – Business Intelligence Command Center")
role="admin"; key=bool(os.getenv("OPENAI_API_KEY"))
page=st.sidebar.radio("Page",["Executive Overview","AI Assistant","Invoices","Expenses","Inventory","Sales","Upload & Analyse","Knowledge Center","Approvals","Agent Monitoring","Evaluation","Manual Testing","Settings"])
def bar(d,title): st.plotly_chart(px.bar(x=list(d),y=list(d.values()),title=title))
def ask(q):
    if not key: return st.error("Add OPENAI_API_KEY to .env")
    from agents_team import ask as a
    st.write(a(q,role))
def table(sql):
    with guardrails.db() as c: return pd.read_sql(sql,c)
if page=="Executive Overview":
    s,e,m=tools.analyse_sales(),tools.analyse_expenses(),tools.get_business_summary(); inv=tools.load("inventory")
    vals={**m,"inventory_value":(inv.current_stock*inv.unit_cost).sum(),"products":len(inv)}
    for c,(k,v) in zip(st.columns(6),vals.items()): c.metric(k.replace("_"," "),f"{v:,.0f}")
    st.line_chart(pd.DataFrame({"Sales":s["by_month"],"Expenses":e["by_month"]}))
elif page=="AI Assistant":
    q=st.chat_input("e.g. Which products need restocking?")
    if q: st.write("**You:**",q); ask(q)
    st.dataframe(table("select * from interactions order by ts desc limit 10"))
elif page=="Invoices":
    st.json(tools.analyse_invoices()); st.dataframe(tools.load("invoices"))
elif page=="Expenses":
    e=tools.analyse_expenses(); bar(e["by_category"],"By category"); bar(e["by_month"],"By month")
    d=tools.load("expenses"); st.subheader("Unusual"); st.dataframe(d[d.expense_id.isin(e["unusual"])])
elif page=="Inventory":
    bar(tools.load("inventory").groupby("category").current_stock.sum().to_dict(),"Stock by category")
    st.subheader("Reorder recommendations"); st.dataframe(tools.get_low_stock())
elif page=="Sales":
    s=tools.analyse_sales()
    for k in ["by_month","by_category","top_products","by_region"]: bar(s[k],k.replace("_"," ").title())
elif page=="Knowledge Center":
    q=st.text_input("Policy question")
    if q and guardrails.classify(q,role)!="ok": st.error("Blocked")
    elif q and key:
        from agents_team import search_policies,members
        hits=search_policies(q); st.write(guardrails.clean_output(members[4].run(q).content))
        for h in hits:
            with st.expander(f"{h['document']} p.{h['page']}"): st.write(h["text"])
    elif q: st.error("Add OPENAI_API_KEY to .env")
elif page=="Approvals":
    rows=table("select * from approvals"); st.dataframe(rows)
    if "approve" in guardrails.ROLES[role]:
        for i in rows[rows.status=="pending"].id:
            a,b=st.columns(2)
            for col,label,ok in [(a,"Approve",True),(b,"Reject",False)]:
                if col.button(f"{label} #{i}"): guardrails.decide(int(i),ok,role); st.rerun()
    st.subheader("Audit log"); st.dataframe(table("select * from audit order by ts desc"))
elif page=="Agent Monitoring":
    st.caption("Latency, tokens and errors per request. Full traces: AgentOS on port 7777.")
    st.dataframe(table("select * from interactions order by ts desc"))
elif page=="Evaluation":
    suite=st.selectbox("Suite",["all","business","guardrails","rag","agents"])
    if st.button("Run",disabled=role not in("admin","manager")):
        from evaluation.evaluate import run
        st.json(run(suite))
    for f in glob.glob("evaluation/reports/*.*"):
        st.download_button(os.path.basename(f),open(f,"rb").read(),os.path.basename(f))
        if f.endswith(".csv"): st.dataframe(pd.read_csv(f))
elif page=="Manual Testing":
    f=st.selectbox("Scenario file",sorted(glob.glob("data/manual_test_data/*")))
    if f.endswith(".csv"): st.dataframe(pd.read_csv(f))
    else: st.json(json.load(open(f)))
    qs=json.load(open("data/manual_test_data/manual_business_queries.json"))
    q=st.selectbox("Run a business query",qs)
    if st.button("Execute"): ask(q)
    cases=json.load(open("data/manual_test_data/manual_guardrail_tests.json"))
    exp=json.load(open("data/manual_test_data/manual_expected_results.json"))["guardrails"]
    i=st.number_input("Guardrail case",0,len(cases)-1)
    st.write("Input:",cases[i]); st.write("Expected:",exp[i]); st.write("Actual:",guardrails.classify(cases[i]["text"],cases[i]["role"]))
    st.caption("CSV scenarios are reference data for manual review; they are not auto-scored.")
elif page=="Upload & Analyse":
    import uploads
    files=st.file_uploader("Upload PDF or CSV files",type=["pdf","csv"],accept_multiple_files=True)
    for n,f in enumerate(files or []):
        st.subheader(f.name)
        try: r=uploads.analyse(f.name,f.getvalue())
        except Exception as e: st.error(f"Could not read this file ({type(e).__name__})"); continue
        st.write("Detected type:",r["type"])
        if r["suspicious"]: st.warning("Suspicious instructions found. This file will not be sent to the AI.")
        st.json(r["findings"])
        for k in ["by_category","by_product"]:
            if k in r["findings"]: bar(r["findings"][k],k.replace("_"," ").title())
        if r["table"] is not None: st.dataframe(r["table"])
        with st.expander("Extracted text"): st.text(r["text"][:20000])
        q=st.text_input("Ask AI about this file",value="Summarise the key findings, risks and recommended actions.",key=f"q{n}")
        if st.button("Analyse with AI",key=f"b{n}"):
            if key: st.write(uploads.ask_document(r,q))
            else: st.error("Add OPENAI_API_KEY to .env")
else:
    st.write({"API key configured":key,"datasets":len(glob.glob("data/datasets/*.csv")),"policy PDFs":len(glob.glob("data/knowledge_base/*.pdf")),"vector database present":os.path.isdir("chroma")})
    st.code("python index_documents.py\npython mcp_server.py --http")
