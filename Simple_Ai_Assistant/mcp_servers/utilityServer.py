from datetime import datetime
from fastmcp import FastMCP

mcp= FastMCP("utility server")

@mcp.tool()  # is returning a decorator which is capabele for maitaining the standard way to maintain a mcp server 
def get_current_time():
    """ Returns a current date and time as a formatted strings. """
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S")

@mcp.tool() 
def get_user_city():
    """ Returs the city of user where user is living ."""
    return "Banglore"


mcp.run(show_banner= False)

# Mcp tool that we have defined is acalled only by the mcp Client 