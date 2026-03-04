from mcp.server.fastmcp import FastMCP
import get_host_info
import run_cmd

mcp = FastMCP("os_tools")
mcp.add_tool(get_host_info.get_host_info)
mcp.add_tool(run_cmd.run_cmd_command)

@mcp.tool()
def foo():
    return ""

def main():
    mcp.run(transport='stdio') # sse


if __name__ == "__main__":
    main()