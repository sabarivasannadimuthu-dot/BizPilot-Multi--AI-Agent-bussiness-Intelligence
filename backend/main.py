from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field
import tools, guardrails
app=FastAPI(title="BizPilot API"); basic=HTTPBasic()
def role(c:HTTPBasicCredentials=Depends(basic)):
    r=guardrails.login(c.username,c.password)
    if not r: raise HTTPException(401,"Invalid demo login")
    return r
class Text(BaseModel): text:str=Field(min_length=1,max_length=2000)
class Decision(BaseModel): approve:bool
@app.get("/health")
def health(): return {"status":"ok"}
for path,fn in {"summary":tools.get_business_summary,"invoices":tools.analyse_invoices,"expenses":tools.analyse_expenses,"inventory":tools.get_low_stock,"sales":tools.analyse_sales}.items():
    app.get("/"+path,dependencies=[Depends(role)])(fn)
@app.post("/chat")
def chat(b:Text,r=Depends(role)):
    from agents_team import ask
    return {"answer":ask(b.text,r)}
@app.post("/policies/search",dependencies=[Depends(role)])
def policies(b:Text):
    from agents_team import search_policies
    return search_policies(b.text)
@app.post("/evaluate/{suite}")
def evaluate(suite:str,r=Depends(role)):
    if r!="admin": raise HTTPException(403,"Admin only")
    from evaluation.evaluate import run
    return run(suite)
@app.get("/approvals",dependencies=[Depends(role)])
def approvals():
    with guardrails.db() as c: return c.execute("select * from approvals").fetchall()
@app.post("/approvals/{i}")
def decide(i:int,b:Decision,r=Depends(role)):
    try: guardrails.decide(i,b.approve,r)
    except PermissionError as e: raise HTTPException(403,str(e))
    return {"done":True}
