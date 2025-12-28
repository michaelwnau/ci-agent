import asyncio
import json
from ci_agent.patent_search_mcp import search_patents

async def test():
    print("Testing patent search for 'Meta'...")
    try:
        result = await search_patents("Meta")
        print("\nResult:")
        print(result)
    except Exception as e:
        print(f"\nCaught Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test())
