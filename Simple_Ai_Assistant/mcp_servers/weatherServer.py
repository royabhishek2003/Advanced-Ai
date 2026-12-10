from datetime import datetime
from fastmcp import FastMCP
import requests
mcp= FastMCP("Weather Server")

@mcp.tool()  # is returning a decorator which is capabele for maitaining the standard way to maintain a mcp server 

def get_city_weather(city):
    """Returns the current weather of a given city """
    url= f"https://wttr.in/{city}?format=3"
    result = requests.get(url, timeout=10)
    result.raise_for_status()
    return result.text


mcp.run(show_banner= False)

# Mcp tool that we have defined is acalled only by the mcp Client 