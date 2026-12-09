from fastmcp import FastMCP
from datetime import datetime

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time in the format YYYY-MM-DD HH:MM:SS."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the user's city."""
    return "Bangalore"

mcp.run(show_banner=False)