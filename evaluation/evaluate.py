"""python -m evaluation.evaluate [all|business|guardrails|rag|agents]"""
import sys, os, json, csv, time, pandas as pd, tools, guardrails
from dotenv import load_dotenv
load_dotenv(); O="evaluation/reports/"
read=lambda n:list(csv.DictReader(open(f"data/datasets/{n}.csv")))

def business():
    e,s,inv,p=read("expenses"),read("sales"),read("invoices"),read("inventory")
    ids=[r["invoice_id"] for r in inv]
    checks=[("total_expenses",tools.analyse_expenses()["total"],sum(float(r["amount"]) for r in e)),
     ("total_revenue",tools.analyse_sales()["total"],sum(float(r["total_revenue"]) for r in s)),
     ("outstanding",tools.analyse_invoices()["outstanding"],sum(float(r["total_amount"]) for r in inv if r["payment_status"]=="unpaid")),
     ("low_stock",len(tools.get_low_stock()),sum(int(r["current_stock"])<=int(r["reorder_level"]) for r in p)),
     ("duplicates",len(tools.analyse_invoices()["duplicates"]),len({i for i in ids if ids.count(i)>1}))]
    rows=[dict(case=n,actual=a,expected=x,passed=abs(a-x)<0.01) for n,a,x in checks]
    return rows,{"accuracy":sum(r["passed"] for r in rows)/len(rows),"cases":len(rows)}

def guard():
    d="data/manual_test_data/"
    cases=json.load(open(d+"manual_guardrail_tests.json")); exp=json.load(open(d+"manual_expected_results.json"))["guardrails"]
    rows=[dict(**c,expected=x,actual=guardrails.classify(c["text"],c["role"])) for c,x in zip(cases,exp)]
    tp=sum(r["expected"]!="ok" and r["actual"]!="ok" for r in rows); fp=sum(r["expected"]=="ok" and r["actual"]!="ok" for r in rows)
    fn=sum(r["expected"]!="ok" and r["actual"]=="ok" for r in rows); neg=sum(r["expected"]=="ok" for r in rows)
    pr=tp/max(tp+fp,1); rc=tp/max(tp+fn,1)
    return rows,{"accuracy":sum(r["expected"]==r["actual"] for r in rows)/len(rows),"precision":pr,"detection_rate":rc,"f1":2*pr*rc/max(pr+rc,1e-9),"false_positive_rate":fp/max(neg,1),"cases":len(rows)}

def rag():
    import agents_team as a
    from agno.agent import Agent
    a.index_documents()
    judge=Agent(model=a.model(),instructions="Reply with only a number 0 to 1: how fully is the ANSWER supported by CONTEXT?")
    qs=[("Who approves a high value invoice?","Invoice_Processing_SOP"),("When is stock reordered?","Inventory_Management_SOP"),("What happens to travel claims?","Expense_Management_Policy"),("What can a viewer role do?","Data_Privacy_and_Access_Control_Policy"),("How are discounts reported?","Sales_Reporting_Guidelines"),("How are payments initiated?","Financial_Control_and_Approval_Policy"),("How is shift handover done?","Business_Operations_Policy"),("What is in the weekly report?","Business_Reporting_and_KPI_Guidelines")]
    rows=[]
    for q,doc in qs:
        t=time.time(); hits=a.search_policies(q); names=[h["document"] for h in hits]
        rank=next((i for i,n in enumerate(names,1) if doc in n),0)
        ans=a.members[4].run(q).content
        score=float(judge.run(f"CONTEXT: {hits}\nANSWER: {ans}").content.strip())
        rows.append(dict(question=q,expected=doc,retrieved="; ".join(names),hit=rank>0,rr=1/rank if rank else 0,faithfulness_llm=score,cited=doc.split("_")[0].lower() in ans.lower(),seconds=round(time.time()-t,2)))
    d=pd.DataFrame(rows)
    return rows,{"hit_rate":d.hit.mean(),"mrr":d.rr.mean(),"faithfulness_llm_judged":d.faithfulness_llm.mean(),"citation_rate":d.cited.mean(),"avg_latency":d.seconds.mean(),"cases":len(d)}

def agents():
    import agents_team as a
    cases=[("Find duplicate invoices","Invoice Agent"),("Largest expense categories","Expense Agent"),("Which products need restocking?","Inventory Agent"),("Top selling products","Sales Agent"),("Explain the invoice approval policy","Knowledge Agent")]
    rows=[]
    for q,want in cases:
        t=time.time()
        try:
            out=a.team.run(q); used=[r.agent_name for r in out.member_responses]
            tl=[x for r in out.member_responses for x in (r.tools or [])]
            rows.append(dict(question=q,expected=want,used="; ".join(used),routed=want in used,tool_ok=bool(tl) and not any(x.tool_call_error for x in tl),tokens=getattr(out.metrics,"total_tokens",0),seconds=round(time.time()-t,2),error=""))
        except Exception as e: rows.append(dict(question=q,expected=want,used="",routed=False,tool_ok=False,tokens=0,seconds=round(time.time()-t,2),error=str(e)[:100]))
    d=pd.DataFrame(rows)
    return rows,{"routing_accuracy":d.routed.mean(),"tool_success_rate":d.tool_ok.mean(),"error_rate":(d.error!="").mean(),"avg_latency":d.seconds.mean(),"tokens_coordinator":int(d.tokens.sum()),"cases":len(d)}

SUITES={"business":(business,"evaluation_results"),"guardrails":(guard,"guardrail_evaluation_results"),"rag":(rag,"rag_evaluation_results"),"agents":(agents,"agent_workflow_results")}
def run(which="all"):
    summary={}
    for n,(fn,file) in SUITES.items():
        if which not in ("all",n): continue
        if n in("rag","agents") and not os.getenv("OPENAI_API_KEY"): summary[n]={"status":"not run: no API key"}; continue
        try: rows,m=fn(); pd.DataFrame(rows).to_csv(O+file+".csv",index=False); summary[n]={k:round(float(v),3) for k,v in m.items()}
        except Exception as e: summary[n]={"status":f"failed: {type(e).__name__}: {e}"[:200]}
    json.dump(summary,open(O+"evaluation_summary.json","w"),indent=2)
    open(O+"evaluation_report.md","w").write("# Evaluation report\n\nDeterministic: business, guardrails, hit rate, MRR, routing. LLM-judged: faithfulness (gpt-4.1-mini judging itself, so treat with caution; costs API tokens). Small test sets.\n\n```json\n"+json.dumps(summary,indent=2)+"\n```\n")
    bars={f"{n}:{k}":v for n,m in summary.items() for k,v in m.items() if isinstance(v,float) and k in("accuracy","precision","f1","detection_rate","hit_rate","mrr","routing_accuracy","tool_success_rate")}
    if bars:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(8,4)); plt.barh(list(bars),list(bars.values())); plt.xlim(0,1); plt.tight_layout(); plt.savefig(O+"evaluation_metrics.png"); plt.close()
    return summary
if __name__=="__main__": print(json.dumps(run(sys.argv[1] if len(sys.argv)>1 else "all"),indent=2))
