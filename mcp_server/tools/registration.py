# CIPC doesn't have a public API — mock realistic data for now,
# or scrape https://eservices.cipc.co.za manually with BeautifulSoup

def get_company_registration(company_name: str) -> dict:
    """
    Production: scrape CIPC eservices or use a data broker like CompanyData.co.za.
    For demo: return structured mock that mirrors real CIPC output format.
    """
    mock_db = {
        "shoprite": {
            "registered_name": "Shoprite Holdings Ltd",
            "registration_number": "1936/007721/06",
            "status": "In Business",
            "type": "Public Company",
            "registration_date": "1936-01-01",
            "directors": ["Pieter Engelbrecht", "Christo Wiese"],
        }
    }
    
    key = company_name.lower().split()[0]
    record = mock_db.get(key, {
        "registered_name": company_name,
        "registration_number": "UNKNOWN",
        "status": "NOT FOUND — manual verification required",
        "type": "Unknown",
        "registration_date": None,
        "directors": [],
    })
    
    return record