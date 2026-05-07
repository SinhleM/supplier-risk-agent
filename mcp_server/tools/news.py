import os
from newsapi import NewsApiClient

def search_company_news(company_name: str) -> dict:
    api = NewsApiClient(api_key=os.getenv("NEWS_API_KEY"))
    result = api.get_everything(
        q=company_name,
        language="en",
        sort_by="relevancy",
        page_size=10,
    )
    articles = result.get("articles", [])
    
    # Simple sentiment: count negative keywords
    negative_keywords = ["fraud", "lawsuit", "liquidation", "defaulted", "scandal", 
                         "investigation", "bankrupt", "suspended", "fined"]
    
    negative_hits = []
    for article in articles:
        text = (article.get("title", "") + " " + article.get("description", "")).lower()
        found = [kw for kw in negative_keywords if kw in text]
        if found:
            negative_hits.append({"headline": article["title"], "flags": found})
    
    return {
        "total_articles": len(articles),
        "negative_flags": negative_hits,
        "sentiment_score": max(0, 100 - len(negative_hits) * 20),  # 0-100
        "recent_headlines": [a["title"] for a in articles[:5]],
    }