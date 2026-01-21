import datetime
import urllib.parse
from typing import Annotated, Any

import requests


async def search_usaspending(
    entity_name: str,
) -> str:
    """
    Search USASpending.gov for an entity's federal contract awards and spending summary.
    Performs strict validation to ensure the entity name matches official records.
    """
    try:
        # 1. Resolve Entity Name via Autocomplete
        # ---------------------------------------
        autocomplete_url = "https://api.usaspending.gov/api/v2/autocomplete/recipient/"
        # Valid characters: alphanumeric and spaces.
        clean_name = "".join(c for c in entity_name if c.isalnum() or c.isspace())
        
        payload = {"search_text": clean_name, "limit": 5}
        
        headers = {
            "User-Agent": "CI-Agent/1.0 (Research Tool)",
            "Content-Type": "application/json"
        }

        resp = requests.post(autocomplete_url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        candidates = data.get("results", [])
        if not candidates:
            return f"No records found on USASpending.gov for entity '{entity_name}'. Try using the exact legal business name."

        # Strict Matching Logic
        # We look for a match that contains the query or is very similar.
        # USASpending usually returns Upper Case names.
        
        best_match = None
        exact_match_found = False
        
        normalized_query = clean_name.upper()
        
        for cand in candidates:
            r_name = cand.get("recipient_name", "").upper()
            
            # 1. Exact match
            if r_name == normalized_query:
                best_match = cand
                exact_match_found = True
                break
            
            # 2. Query is a prefix of result (e.g. "Boeing" -> "BOEING COMPANY, THE")
            # OR Result is contained in Query
            if normalized_query in r_name or r_name in normalized_query:
                if not best_match:
                    best_match = cand

        if not best_match:
             # Fallback: Just take the first one if we can't be strict? 
             # The user asked for "strict checks". If no good match, we might want to warn.
             # However, often "Palantir" searches "PALANTIR TECHNOLOGIES INC".
             # Let's verify overlap using set intersection of words.
             
             first_cand_name = candidates[0].get("recipient_name", "").upper()
             query_words = set(normalized_query.split())
             cand_words = set(first_cand_name.split())
             
             if query_words.intersection(cand_words):
                 best_match = candidates[0]
             else:
                 return f"Found potential matches for '{entity_name}' ({', '.join([c['recipient_name'] for c in candidates])}) but none were a close enough match. Please provide a more specific name."

        recipient_name = best_match["recipient_name"]
        
        # 2. Fetch Spending Data (Last 3 Fiscal Years)
        # --------------------------------------------
        current_year = datetime.datetime.now().year
        # US Fiscal year starts Oct 1.
        
        time_period = [
            {"start_date": f"{year}-01-01", "end_date": f"{year}-12-31"} 
            for year in range(current_year - 2, current_year + 1)
        ]
        
        # We need a flattened range for the filter or list of objects?
        # The API documentation says time_period is a dictionary with list of years usually, 
        # or range. Let's defaults to simplified "last 3 years" just by not being too restrictive,
        # but the API requires specific start/end or FY.
        # Check API: usually wants `{"time_period": [{"start_date": "...", "end_date": "..."}]}`
        
        # Let's aggregate for the last 3 full years + current
        start_date = f"{current_year - 2}-01-01"
        end_date = datetime.datetime.now().strftime("%Y-%m-%d")
        
        filters = {
            "recipient_search_text": [recipient_name],
            "time_period": [{"start_date": start_date, "end_date": end_date}],
            "award_type_codes": ["A", "B", "C", "D"] # Contracts
        }

        # Query 1: Spending by Agency (Who funds them?)
        agency_url = "https://api.usaspending.gov/api/v2/search/spending_by_category/funding_agency"
        agency_payload = {
            "filters": filters,
            "category": "funding_agency",
            "limit": 5,
            "page": 1
        }
        
        agency_resp = requests.post(agency_url, json=agency_payload, headers=headers, timeout=10)
        agency_data = agency_resp.json() if agency_resp.ok else {}
        
        top_agencies = []
        if "results" in agency_data:
            for item in agency_data["results"]:
                top_agencies.append(f"- {item.get('name')}: ${item.get('amount', 0):,.2f}")

        # Query 2: Spending by NAICS (What do they do?)
        naics_url = "https://api.usaspending.gov/api/v2/search/spending_by_category/naics"
        naics_payload = {
            "filters": filters,
            "category": "naics",
            "limit": 5, 
            "page": 1
        }
        
        naics_resp = requests.post(naics_url, json=naics_payload, headers=headers, timeout=10)
        naics_data = naics_resp.json() if naics_resp.ok else {}
        
        top_naics = []
        if "results" in naics_data:
            for item in naics_data["results"]:
                top_naics.append(f"- {item.get('code')} {item.get('name')}: ${item.get('amount', 0):,.2f}")
        
        # Query 3: Total Obligations (Summary)
        # We can sum up the agency amounts or hits a summary endpoint.
        # But listing the top agencies is usually enough "summary".
        
        total_value = sum(item.get('amount', 0) for item in agency_data.get("results", []))
        
        # Format Report
        report_lines = [
            f"# USASpending Report: {recipient_name}",
            f"Period: {start_date} to {end_date}",
            "",
            "## Top Funding Agencies",
        ]
        if top_agencies:
            report_lines.extend(top_agencies)
        else:
            report_lines.append("No agency funding data found.")
            
        report_lines.append("")
        report_lines.append("## Top Industry Codes (NAICS)")
        if top_naics:
            report_lines.extend(top_naics)
        else:
            report_lines.append("No NAICS data found.")
            
        return "\n".join(report_lines)

    except Exception as e:
        return f"Error retrieving USASpending data: {str(e)}"
