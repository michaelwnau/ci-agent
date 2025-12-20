import pytest
from ci_agent.mcp_server import mcp

@pytest.mark.asyncio
async def test_tools_registered():
    """Verify that all expected tools are registered with the FastMCP server."""
    tools = await mcp.list_tools()
    tool_names = [t.name for t in tools]
    
    expected_tools = [
        "generate_landscape",
        "compare_entities",
        "generate_matrix",
        "analyze_signals",
        "generate_playbook",
        "generate_price_band",
    ]
    
    for tool in expected_tools:
        assert tool in tool_names

@pytest.mark.asyncio
async def test_tool_definitions():
    """Verify tool descriptions and arguments."""
    tools = {t.name: t for t in await mcp.list_tools()}
    
    # Check generate_landscape
    landscape = tools["generate_landscape"]
    assert "landscape" in landscape.description.lower()
    
    # Check compare_entities
    compare = tools["compare_entities"]
    assert "comparison" in compare.description.lower()
