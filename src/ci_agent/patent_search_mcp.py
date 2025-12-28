from typing import Annotated

import requests
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("Google Patents Search")


@mcp.tool()
async def search_patents(
    company: Annotated[str, "The name of the company or assignee to search for patents"],
) -> str:
    """
    Search for patents assigned to a specific company on Google Patents.
    Returns a formatted string listing the top patents found.
    """
    try:
        # Try a few different search strategies
        strategies = [
            f"assignee={company}",
            f"q=assignee:{company}",
        ]
        
        # If the name is very short or ambiguous like 'Meta', try a more specific one first
        if company.lower() == "meta":
            strategies.insert(0, 'assignee="Meta Platforms, Inc."')
        
        last_error = None
        for query_str in strategies:
            try:
                import urllib.parse
                encoded_query = urllib.parse.quote(query_str)
                # Try XHR first
                xhr_url = f"https://patents.google.com/xhr/query?url={encoded_query}&sort=new"
                
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                    "Accept": "application/json, text/plain, */*",
                }
                
                response = requests.get(xhr_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    clusters = data.get("results", {}).get("cluster", [])
                    if clusters:
                        results = [f"Found patents for {company}:"]
                        patent_count = 0
                        for cluster in clusters:
                            for item in cluster.get("result", []):
                                pub_num = item.get("metadata", {}).get("publication_number")
                                title = item.get("metadata", {}).get("title")
                                if pub_num:
                                    link = f"https://patents.google.com/patent/{pub_num}/en"
                                    val = f"- {pub_num}"
                                    if title:
                                        val += f": {title}"
                                    val += f" ({link})"
                                    results.append(val)
                                    patent_count += 1
                                if patent_count >= 10:
                                    break
                            if patent_count >= 10:
                                break
                        if patent_count > 0:
                            return "\n".join(results)

                # If XHR fails or is empty, try the HTML version
                html_url = f"https://patents.google.com/?{query_str}&sort=new"
                response = requests.get(html_url, headers=headers, timeout=10)
                if response.status_code == 200:
                    import re
                    # Look for data-result attributes which are often in the HTML source
                    patent_ids = re.findall(r'data-result="patent/([^/"]+)/', response.text)
                    if not patent_ids:
                        # Fallback regex for general patent links
                        patent_ids = re.findall(r'patent/([A-Z0-9]+)/', response.text)
                    
                    if patent_ids:
                        unique_ids = list(dict.fromkeys(patent_ids))[:10]
                        results = [f"Found {len(unique_ids)} patents for {company}:"]
                        for pid in unique_ids:
                            results.append(f"- {pid}: https://patents.google.com/patent/{pid}/en")
                        return "\n".join(results)
                
                if response.status_code == 503:
                    last_error = "503 Service Unavailable"
                
            except Exception as e:
                last_error = str(e)
                continue

        if last_error == "503 Service Unavailable":
             return f"Google Patents is currently rate-limiting or blocking requests for '{company}'. Please try again later or use the browser to search directly."

        return f"No results found for {company}. The company may not have registered patents, or the search was too ambiguous."

    except Exception as e:
        return f"Error searching for patents: {e}"


def main():
    mcp.run()


if __name__ == "__main__":
    main()
