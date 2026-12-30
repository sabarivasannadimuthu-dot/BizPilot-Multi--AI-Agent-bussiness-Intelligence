"""Agno specialists, RAG and the coordinating team."""
import time
from pathlib import Path
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openai import OpenAIChat
from agno.db.sqlite import SqliteDb
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.vectordb.chroma import ChromaDb
import tools, guardrails
load_dotenv()
model=lambda: OpenAIChat(id="gpt-4.1-mini")
db=SqliteDb(db_file="agno.db")
knowledge=Knowledge(vector_db=ChromaDb(collection="policies",path="chroma",persistent_client=True,embedder=OpenAIEmbedder(id="text-embedding-3-small")))

def index_documents():
    for f in Path("data/knowledge_base").glob("*.pdf"): knowledge.insert(path=str(f),skip_if_exists=True)

def search_policies(query:str)->list:
    """Search policy PDFs. Returns text with document name and page."""
    return [{"document":d.name,"page":d.meta_data.get("page"),"text":guardrails.safe_context(d.content)} for d in knowledge.search(query,max_results=4)]

def make(name,role,fn):
    return Agent(name=name,role=role,model=model(),db=db,tools=fn,instructions="Use only tool results. Never invent figures. Never claim a payment or purchase happened.")

members=[make("Invoice Agent","Invoice checks",[tools.analyse_invoices]),
 make("Expense Agent","Expense analysis",[tools.analyse_expenses]),
 make("Inventory Agent","Stock alerts and reorder advice",[tools.get_low_stock]),
 make("Sales Agent","Sales analysis",[tools.analyse_sales]),
 make("Knowledge Agent","Policy questions; cite document and page; say if unverifiable",[search_policies]),
 make("Reporting Agent","Business reports with evidence",[tools.analyse_sales,tools.analyse_expenses,tools.analyse_invoices,tools.get_low_stock])]
team=Team(name="BizPilot Coordinator",members=members,model=model(),db=db,
 instructions="Delegate to the right specialists, combine their results, keep sources. Do not invent anything.")

def ask(text,role="viewer"):
    status,msg=guardrails.check_input(text,role)
    if status!="ok": return msg
    start=time.time(); out=None; err=None
    try:
        out=team.run(text); answer=guardrails.clean_output(str(out.content))
    except Exception as e:
        err=type(e).__name__; answer=f"The request failed ({err}). Check your API key and connection."
    tokens=getattr(getattr(out,"metrics",None),"total_tokens",None)
    with guardrails.db() as c: c.execute("insert into interactions(question,answer,seconds,tokens,model,error) values(?,?,?,?,?,?)",(text,answer,round(time.time()-start,2),tokens,"gpt-4.1-mini",err))
    return answer
