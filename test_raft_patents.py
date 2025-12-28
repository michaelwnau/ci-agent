import asyncio
from ci_agent.patent_search_mcp import search_patents

async def test():
    print("Testing patent search for 'Raft'...")
    result = await search_patents("Raft")
    print("\nResult:")
    print(result)

if __name__ == "__main__":
    asyncio.run(test())
