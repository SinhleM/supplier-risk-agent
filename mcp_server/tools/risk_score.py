def calculate_risk_score(signals: dict) -> dict:
    sentiment = signals.get("sentiment_score", 70)
    financial = signals.get("health_score", 70)
    reg_status = signals.get("registration_status", "")
    neg_flags = signals.get("negative_flag_count", 0)

    composite = (sentiment * 0.35) + (financial * 0.45) + (
        100 if "In Business" in reg_status else 30
    ) * 0.20

    if neg_flags > 3:
        composite *= 0.75

    score = round(composite)

    if score >= 75:
        rating = "LOW RISK"
        recommendation = "Proceed — standard contract terms apply."
    elif score >= 50:
        rating = "MEDIUM RISK"
        recommendation = "Proceed with caution — request financial statements and 3 trade references."
    else:
        rating = "HIGH RISK"
        recommendation = "Do not proceed — escalate for manual due diligence before any commitment."

    return {
        "composite_score": score,
        "composite_score_out_of": 100,
        "risk_rating": rating,
        "recommendation": recommendation,
        "breakdown": {
            "news_sentiment_score": sentiment,
            "financial_health_score": financial,
            "registration_active": "In Business" in reg_status,
            "negative_news_flags": neg_flags,
        },
        "interpretation": f"A score of {score}/100 indicates {rating.lower()}. Scores above 75 are low risk, 50-74 medium risk, below 50 high risk."
    }