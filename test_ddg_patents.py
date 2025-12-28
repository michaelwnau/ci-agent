import requests
import re

def test_ddg_search():
    # Site search on DuckDuckGo
    url = "https://duckduckgo.com/html/?q=site:patents.google.com+assignee:Meta"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    print(f"Fetching {url}...")
    resp = requests.get(url, headers=headers)
    print(f"Status: {resp.status_code}")
    print(f"Length: {len(resp.text)}")
    
    # Look for patent links
    matches = re.findall(r'US[0-9]{7,8}', resp.text)
    print(f"Found {len(matches)} patent ID matches.")
    if matches:
        print(f"First 10: {list(dict.fromkeys(matches))[:10]}")
    else:
        print("Raw HTML snippet (first 500 chars):")
        print(resp.text[:500])

if __name__ == "__main__":
    test_ddg_search()
