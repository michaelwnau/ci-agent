import requests
import re

def test_google_search():
    # Trying the 'tbm=pts' tab on google.com
    url = "https://www.google.com/search?q=assignee:Meta+Platforms,+Inc.&tbm=pts"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    print(f"Fetching {url}...")
    resp = requests.get(url, headers=headers)
    print(f"Status: {resp.status_code}")
    print(f"Length: {len(resp.text)}")
    
    # Look for patent links like /patent/US1234567/
    matches = re.findall(r'/patent/([A-Z0-9]+)/', resp.text)
    print(f"Found {len(matches)} patent ID matches.")
    if matches:
        print(f"First 10: {list(dict.fromkeys(matches))[:10]}")
    else:
        print("Raw HTML snippet (first 500 chars):")
        print(resp.text[:500])

if __name__ == "__main__":
    test_google_search()
