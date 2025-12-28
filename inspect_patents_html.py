import requests
import re

def test_html():
    url = "https://patents.google.com/?assignee=Meta Platforms, Inc.&sort=new"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    print(f"Fetching {url}...")
    resp = requests.get(url, headers=headers)
    print(f"Status: {resp.status_code}")
    print(f"Length: {len(resp.text)}")
    
    # Look for 'data-result'
    matches = re.findall(r'data-result="patent/([^/"]+)/', resp.text)
    print(f"Found {len(matches)} data-result matches.")
    if matches:
        print(f"First 5: {matches[:5]}")
    
    # Look for any 'patent/...' pattern
    matches_all = re.findall(r'patent/([A-Z0-9]+)/', resp.text)
    print(f"Found {len(matches_all)} general patent pattern matches.")
    if matches_all:
        print(f"First 5: {matches_all[:5]}")
        
    if not matches and not matches_all:
        print("Raw HTML snippet (last 1000 chars - often contains data blobs):")
        print(resp.text[-1000:])

if __name__ == "__main__":
    test_html()
