# Diagrams
System
```mermaid
flowchart LR
UI[Streamlit / FastAPI] --> G[Guardrails] --> T[Agno Team] --> D[Tools, CSV, Chroma]
```
Agents
```mermaid
flowchart TD
C[Coordinator] --> I[Invoice] & E[Expense] & N[Inventory] & S[Sales] & K[Knowledge] & R[Reporting]
```
RAG
```mermaid
flowchart LR
P[PDF pages] --> Em[Embeddings] --> V[Chroma] --> K[Knowledge Agent] --> A[Answer with page]
```
MCP
```mermaid
flowchart LR
CD[Claude Desktop: client] -- stdio --> S[BizPilot MCP server] --> Tools
```
Approval
```mermaid
flowchart LR
R[Request] --> C{Sensitive?} -- yes --> Q[Queue] --> H[Manager/Admin decision] --> L[Audit log]
C -- no --> T[Team]
```
Evaluation
```mermaid
flowchart LR
L[Labelled cases] --> Run --> M[Metrics] --> Rep[CSV, JSON, MD, PNG]
```
