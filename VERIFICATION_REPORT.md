# Verification (28 Dec 2026, Linux, Python 3.12)
Passed: 9 of 9 tests; system check; all 12 Streamlit pages render; MCP stdio connection and tool call; AgentOS starts and answers /health (dummy key); business evaluation 5 of 5.
Guardrail evaluation: first run 0.867 accuracy (two missed attacks). Patterns were then fixed, so the later score is tuned to these cases and is not an independent result.
Needs an API key (NOT tested): agent answers, RAG indexing and evaluation, agent routing evaluation, real traces.
Needs external apps (NOT tested): Claude Desktop, os.agno.com dashboard, Windows install.
Known issue: starting two services at the very same moment on first run can fail with 'Collection already exists'. Start one, then the others.
