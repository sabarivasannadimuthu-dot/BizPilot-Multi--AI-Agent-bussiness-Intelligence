"""Run: python agentos_app.py  (tracing stored in agno.db)"""
from agno.os import AgentOS
from agents_team import members, team, db
agent_os=AgentOS(agents=members,teams=[team],db=db,tracing=True)
app=agent_os.get_app()
if __name__=="__main__": agent_os.serve(app="agentos_app:app",port=7777)
