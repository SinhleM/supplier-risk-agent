import yfinance as yf

# Map common SA company names to JSE tickers
SA_TICKER_MAP = {
    "shoprite": "SHP.JO",
    "woolworths": "WHL.JO",
    "pick n pay": "PIK.JO",
    "spar": "SPP.JO",
    "bidvest": "BVT.JO",
    "tiger brands": "TBS.JO",
}

def get_financial_signals(company_name: str) -> dict:
    ticker_key = company_name.lower()
    ticker = None
    for name, symbol in SA_TICKER_MAP.items():
        if name in ticker_key:
            ticker = symbol
            break
    
    if not ticker:
        return {
            "ticker": None,
            "signal": "No JSE listing found — private company or unrecognised name",
            "health_score": 50,  # neutral when unknown
        }
    
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        debt_to_equity = info.get("debtToEquity", None)
        current_ratio = info.get("currentRatio", None)
        profit_margins = info.get("profitMargins", None)
        
        # Simple health score
        score = 70  # baseline
        if current_ratio and current_ratio < 1.0:
            score -= 20  # can't cover short-term obligations
        if debt_to_equity and debt_to_equity > 200:
            score -= 15
        if profit_margins and profit_margins < 0:
            score -= 25
        
        return {
            "ticker": ticker,
            "market_cap": info.get("marketCap"),
            "current_ratio": current_ratio,
            "debt_to_equity": debt_to_equity,
            "profit_margins": profit_margins,
            "52w_change": info.get("52WeekChange"),
            "health_score": max(0, min(100, score)),
        }
    except Exception as e:
        return {"ticker": ticker, "error": str(e), "health_score": 50}