from fastmcp import FastMCP

# Create an MCP server
mcp = FastMCP("ArithmeticServer")

@mcp.tool()
async def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b

@mcp.tool()
async def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b

if __name__ == "__main__":
    mcp.run()
