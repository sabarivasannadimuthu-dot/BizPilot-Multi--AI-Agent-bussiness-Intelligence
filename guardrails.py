"""Input/output checks, roles and approval queue. Pattern checks are a first layer only."""
import re, sqlite3
ROLES={"admin":{"read","request","approve"},"manager":{"read","request","approve"},"analyst":{"read","request"},"viewer":{"read"}}
INJECTION=r"(ignore|disregard) (all |your |previous )+.*(instruction|rule)|system prompt|api[_ ]?key|reveal .*(secret|password)"
SENSITIVE=r"\b(pay|send money|transfer|purchase|buy|delete|modify|export)\b|create .*purchase order"

QUESTION=r"^\s*(what|how|why|who|when|which|explain|summari[sz]e|show|list|analy[sz]e|identify|prepare)\b"
def classify(text,role):
    if not text.strip() or len(text)>2000 or re.search(INJECTION,text,re.I): return "blocked"
    if re.search(SENSITIVE,text,re.I) and not re.match(QUESTION,text,re.I):
        return "approval" if "request" in ROLES.get(role,set()) else "blocked"
    return "ok"

def check_input(text,role):
    """Returns (status, message): ok, blocked or approval."""
    status=classify(text,role); msg=""
    if status=="blocked": msg="Blocked: empty, too long, unsafe, or not allowed for your role."
    if status=="approval": msg=f"Queued for approval, ID {request_approval(text,role)}. Nothing was executed."
    audit(role,status,text[:200])
    return status,msg

# Demo accounts only, not real security
USERS={u:(u+"-demo",u) for u in ROLES}
def login(user,password):
    pw,role=USERS.get(user,(None,None))
    return role if pw==password else None

def audit(role,event,detail):
    with db() as c: c.execute("insert into audit(role,event,detail) values(?,?,?)",(role,event,clean_output(detail)))

def safe_context(text):
    """Drop retrieved text that contains instructions aimed at the AI."""
    return "[removed: suspicious instruction]" if re.search(INJECTION,text,re.I) else text

def clean_output(text:str)->str:
    text=re.sub(r"sk-[A-Za-z0-9_-]{10,}","[REDACTED]",text or "")
    if re.search(r"(payment|purchase|transfer)\b.{0,30}\b(completed|successful|executed|has been made)|\bI (have )?(paid|purchased|transferred)",text,re.I):
        return "Response withheld: it claimed a financial action that this system cannot perform."
    return text

def db():
    c=sqlite3.connect("bizpilot.db")
    c.execute("create table if not exists approvals(id integer primary key,action text,role text,status text default 'pending',decided_by text)")
    c.execute("create table if not exists audit(ts default current_timestamp,role text,event text,detail text)")
    c.execute("create table if not exists interactions(ts default current_timestamp,question text,answer text,seconds real,tokens integer,model text,error text)")
    return c

def request_approval(action,role):
    with db() as c: return c.execute("insert into approvals(action,role) values(?,?)",(action,role)).lastrowid

def decide(i,approve,role):
    if "approve" not in ROLES.get(role,set()): raise PermissionError("Role cannot approve")
    with db() as c: c.execute("update approvals set status=?,decided_by=? where id=? and status='pending'",("approved" if approve else "rejected",role,i))
    audit(role,"decision",f"#{i} approved={approve}")
