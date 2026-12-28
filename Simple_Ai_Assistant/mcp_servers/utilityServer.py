from datetime import datetime
from fastmcp import FastMCP

mcp= FastMCP("utility server")

@mcp.tool()  # is returning a decorator which is capable of maintaining the standard way to maintain an mcp server 
def get_current_time():
    """ Returns a current date and time as a formatted strings. """
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S")

@mcp.tool() 
def get_user_city():
    """ Returns the city where the user is living."""
    return "Bangalore"


mcp.run(show_banner= False)

# MCP tool that we have defined is called only by the MCP Client 