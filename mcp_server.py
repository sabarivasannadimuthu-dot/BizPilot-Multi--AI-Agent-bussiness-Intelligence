"""MCP stdio server for Claude Desktop."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from mcp.server.mcpserver import MCPServer
import tools
mcp=MCPServer("bizpilot")
for fn in (tools.analyse_invoices,tools.analyse_expenses,tools.get_low_stock,tools.analyse_sales,tools.get_invoice_details,tools.get_business_summary,tools.generate_business_report): mcp.tool()(fn)

@mcp.tool()
def search_business_policies(query:str)->list:
    """Search fictional policy PDFs (needs OPENAI_API_KEY and indexing)."""
    if not query.strip() or len(query)>500: raise ValueError("Query must be 1-500 characters")
    from agents_team import search_policies
    return search_policies(query)

if __name__=="__main__":
    import sys
    mcp.run(transport="streamable-http" if "--http" in sys.argv else "stdio")
