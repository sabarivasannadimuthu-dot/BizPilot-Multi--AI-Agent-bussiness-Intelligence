# BizPilot AI (multi-agent business intelligence)
All data and documents are **fictional**.

## Setup (Windows PowerShell, Python 3.12)
    python -m venv .venv
    Set-ExecutionPolicy -Scope Process RemoteSigned
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env      # add your OPENAI_API_KEY
Linux/macOS: `source .venv/bin/activate`, `cp .env.example .env`

## Run (from the project folder)
    python scripts/generate_data.py
    python scripts/generate_pdfs.py
    python scripts/generate_tests.py
    python scripts/system_check.py
    python index_documents.py
    python -m pytest -v
    streamlit run app.py
    python agentos_app.py       # second terminal, port 7777

AgentOS: sign in at https://os.agno.com and add the local endpoint http://localhost:7777.

## Claude Desktop
Settings > Developer > Edit Config, then restart Claude Desktop:

    {"mcpServers":{"bizpilot":{"command":"C:\\path\\BizPilot_AI\\.venv\\Scripts\\python.exe","args":["C:\\path\\BizPilot_AI\\mcp_server.py"]}}}

Claude Desktop is the MCP client and starts this server itself. MCP tools are read-only; the demo roles apply only to the app, not MCP.

## Architecture
```mermaid
flowchart LR
U[User] --> G[Input guardrails] --> T[Agno Team] --> A[6 specialist agents] --> D[Pandas tools / Chroma]
G --> Q[Approval queue]
T --> O[Output redaction]
T --> OS[AgentOS traces]
```
## More commands
    uvicorn backend.main:app --reload     # API docs at /docs, demo login viewer / viewer-demo
    python -m evaluation.evaluate all     # or business, guardrails, rag, agents
    python mcp_server.py --http           # optional Streamable HTTP

## Agents
Coordinator delegates to Invoice, Expense, Inventory, Sales, Knowledge (RAG) and Reporting agents.
Roles: viewer reads; analyst requests sensitive actions; manager and admin approve.

## Troubleshooting
MCP not listed: use absolute paths, fully quit Claude Desktop, check its MCP logs. RAG empty: run index_documents.py. To rebuild the index, delete the chroma folder and run it again.
Diagrams: docs/architecture.md

## Limitations
Demo logins are not real security; AgentOS and MCP are unauthenticated, so keep them local. Regex guardrails can be bypassed. Output checks do not verify figures. Approvals are simulated. PDFs are templated. Evaluation sets are small.

## Dashboard access and uploads
The dashboard opens without a login (it runs with the admin role, so keep it local). The FastAPI backend still uses demo logins.
Open **Upload & Analyse** and upload files from `data/upload_test_data` (PDF or CSV). Calculations work without an API key; the AI answer needs one.
Table analysis needs column names like those in the test files; scanned image PDFs are not read.
