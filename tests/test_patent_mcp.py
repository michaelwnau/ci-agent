import pytest
from ci_agent.patent_search_mcp import mcp

@pytest.mark.asyncio
async def test_patent_tool_registered():
    """Verify that the search_patents tool is registered."""
    tools = await mcp.list_tools()
    tool_names = [t.name for t in tools]
    assert "search_patents" in tool_names

@pytest.mark.asyncio
async def test_search_patents_no_results():
    """Test the patent search tool with a fictional company (mocking or relying on actual response)."""
    # Since we use requests directly in the tool, this might hit the real site.
    # We can mock it for a faster/reliable test.
    from unittest.mock import patch
    
    with patch("requests.get") as mock_get:
        mock_get.return_value.text = "<html>No patents here</html>"
        mock_get.return_value.status_code = 200
        
        from ci_agent.patent_search_mcp import search_patents
        result = await search_patents("NonExistentCompanyXYZ")
        assert "does not currently have registered patents" in result
