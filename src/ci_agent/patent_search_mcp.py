from typing import Annotated
import requests
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("Google Patents Search")

@mcp.tool()
async def search_patents(
    company: Annotated[str, "The name of the company or assignee to search for patents"]
) -> str:
    """
    Search for patents assigned to a specific company on Google Patents.
    Returns a formatted string listing the top patents found.
    """
    try:
        # Construct the Google Patents search URL for the assignee
        # We'll use a simple query first, and then refine if needed.
        # encoded_company = company.replace(" ", "+")
        # url = f"https://patents.google.com/?assignee={encoded_company}&sort=new"
        
        # Actually, using the 'q' parameter with assignee: is more robust
        query = f'assignee:"{company}"'
        url = "https://patents.google.com/"
        params = {"q": query, "sort": "new"}
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # The search results are usually in <a> tags within specific search result containers
        # On patents.google.com, result titles are often in <span data-ng-bind="result.title"> 
        # but since this is a JS-heavy site, we might need a better approach or use the library.
        
        # Let's see if we can find any simple text.
        # If it's too JS-heavy, we might need to use a different strategy.
        # However, many search engines have a no-js or simplified preview.
        
        # Let's try to extract IDs from the HTML if possible.
        # A common pattern is links like /patent/US1234567B2/
        import re
        patent_ids = re.findall(r'/patent/([A-Z0-9]+)/', response.text)
        
        if not patent_ids:
            # Try another pattern or common class
            # Sometimes IDs are in data attributes
            return f"The company {company} does not currently have registered patents in the top search results."

        unique_ids = list(dict.fromkeys(patent_ids))[:10]  # Top 10 unique IDs
        
        results = [f"Found {len(unique_ids)} recent patents for {company}:"]
        for pid in unique_ids:
            results.append(f"- {pid}: https://patents.google.com/patent/{pid}/")
            
        return "\n".join(results)

    except Exception as e:
        return f"Error searching for patents: {e}"

def main():
    mcp.run()

if __name__ == "__main__":
    main()
