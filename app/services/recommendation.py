def recommend_bikes(bikes, preferences):
    scored = []
    budget = preferences.get("budget") or 999999999
    riding_style = (preferences.get("riding_style") or "").lower()
    city_use = preferences.get("city_use")

    for bike in bikes:
        score = 0
        if bike.final_price <= budget:
            score += 40
        if city_use and bike.mileage >= 28:
            score += 20
        if "tour" in riding_style and bike.engine_cc >= 500:
            score += 20
        if "sport" in riding_style and bike.top_speed >= 180:
            score += 20
        if "commute" in riding_style and bike.weight_kg <= 190:
            score += 20
        if bike.is_featured:
            score += 8
        scored.append((score, bike))

    return [bike for score, bike in sorted(scored, key=lambda item: item[0], reverse=True)[:3]]
