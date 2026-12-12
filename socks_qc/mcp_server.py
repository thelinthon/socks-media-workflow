"""Optional local stdio MCP adapter. Host compatibility not yet verified."""
from mcp.server.fastmcp import FastMCP
from .portable import invoke,TASKS
mcp=FastMCP("Socks Media Intelligence")
@mcp.tool()
def list_media_tasks() -> list[str]:
    """List supported normalized JSON analysis tasks."""
    return list(TASKS)
@mcp.tool()
def analyze_media(task:str, arguments:dict) -> dict:
    """Run a bounded media analysis task. No file paths or external actions."""
    return invoke(task,arguments)
def main():
    mcp.run(transport="stdio")
if __name__=="__main__":
    main()
