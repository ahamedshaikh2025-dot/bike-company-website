from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from difflib import get_close_matches
from math import radians, sin, cos, asin, sqrt
from typing import Iterable


POSITIVE_WORDS = {
    "amazing",
    "comfortable",
    "excellent",
    "fast",
    "great",
    "love",
    "premium",
    "reliable",
    "smooth",
    "safe",
    "worth",
}
NEGATIVE_WORDS = {
    "bad",
    "delay",
    "expensive",
    "heat",
    "issue",
    "late",
    "noisy",
    "poor",
    "problem",
    "rough",
    "slow",
}


@dataclass(frozen=True)
class ChatResponse:
    answer: str
    confidence: float
    matched_question: str | None = None


def _tokens(text: str) -> set[str]:
    return {token.strip(".,!?;:()[]{}").lower() for token in text.split() if len(token.strip(".,!?;:()[]{}")) > 2}


def typo_correct(query: str, vocabulary: Iterable[str]) -> str:
    words = query.split()
    vocab = sorted({word.lower() for phrase in vocabulary for word in phrase.split() if len(word) > 2})
    corrected = []
    for word in words:
        cleaned = word.lower().strip()
        match = get_close_matches(cleaned, vocab, n=1, cutoff=0.78)
        corrected.append(match[0] if match else word)
    return " ".join(corrected)


def smart_search_bikes(bikes, query: str):
    vocabulary = [bike.name for bike in bikes] + [bike.brand for bike in bikes] + [bike.fuel_type for bike in bikes]
    corrected = typo_correct(query, vocabulary)
    query_tokens = _tokens(corrected)
    scored = []
    for bike in bikes:
        haystack = " ".join(
            [
                bike.name,
                bike.brand,
                bike.summary,
                bike.description,
                bike.fuel_type,
                bike.transmission,
                bike.colors,
                bike.availability,
            ]
        )
        overlap = len(query_tokens & _tokens(haystack))
        if corrected.lower() in haystack.lower():
            overlap += 3
        if overlap:
            scored.append((overlap, bike))
    return corrected, [bike for _, bike in sorted(scored, key=lambda item: item[0], reverse=True)]


def recommend_bikes_ai(bikes, preferences, recent_views=None, wishlist=None):
    recent_ids = {item.bike_id for item in recent_views or []}
    wishlist_ids = {item.bike_id for item in wishlist or []}
    budget = preferences.get("budget") or 999999999
    riding_style = (preferences.get("riding_style") or "").lower()
    fuel = (preferences.get("fuel_type") or "").lower()
    scored = []

    for bike in bikes:
        score = 0
        if bike.final_price <= budget:
            score += 35
        else:
            score -= min(25, round((bike.final_price - budget) / max(budget, 1) * 20))
        if fuel and fuel == bike.fuel_type.lower():
            score += 14
        if bike.id in recent_ids:
            score += 12
        if bike.id in wishlist_ids:
            score += 18
        if "sport" in riding_style:
            score += min(25, bike.top_speed // 12)
        if "tour" in riding_style:
            score += min(25, bike.engine_cc // 45)
        if "commute" in riding_style:
            score += min(25, int(bike.mileage))
        if bike.is_featured:
            score += 6
        if bike.is_latest:
            score += 5
        scored.append((score, bike))
    return [bike for _, bike in sorted(scored, key=lambda item: item[0], reverse=True)[:5]]


def personalized_homepage_sections(bikes, recent_views, wishlist):
    viewed_categories = Counter(item.bike.category.name for item in recent_views if item.bike and item.bike.category)
    wishlist_categories = Counter(item.bike.category.name for item in wishlist if item.bike and item.bike.category)
    preferred_categories = {name for name, _ in (viewed_categories + wishlist_categories).most_common(2)}
    personalized = [bike for bike in bikes if bike.category and bike.category.name in preferred_categories]
    return personalized[:4] or [bike for bike in bikes if bike.is_featured][:4]


def predict_popular_bikes(bikes, bookings, wishlist_items, recent_views):
    counters = Counter()
    counters.update({booking.bike_id: 5 for booking in bookings})
    counters.update({item.bike_id: 3 for item in wishlist_items})
    counters.update({item.bike_id: 1 for item in recent_views})
    ranked = sorted(bikes, key=lambda bike: (counters[bike.id], bike.is_featured, bike.is_latest), reverse=True)
    return ranked[:5]


def predict_buying_interest(activity):
    score = lead_score(activity)
    if score >= 80:
        return "Hot"
    if score >= 50:
        return "Warm"
    return "Nurture"


def lead_score(activity):
    score = 0
    score += min(25, int(activity.get("page_views", 0)) * 3)
    score += min(20, int(activity.get("wishlist_count", 0)) * 8)
    score += min(25, int(activity.get("booking_count", 0)) * 20)
    score += min(15, int(activity.get("downloads", 0)) * 5)
    budget = int(activity.get("budget", 0) or 0)
    score += 15 if budget >= 500000 else 6 if budget else 0
    return min(100, score)


def answer_faq(question: str, faqs) -> ChatResponse:
    question_tokens = _tokens(question)
    best = (0.0, None)
    for faq in faqs:
        corpus_tokens = _tokens(f"{faq.question} {faq.answer} {faq.category}")
        if not corpus_tokens:
            continue
        confidence = len(question_tokens & corpus_tokens) / len(question_tokens | corpus_tokens)
        if confidence > best[0]:
            best = (confidence, faq)
    if best[1] and best[0] >= 0.08:
        return ChatResponse(best[1].answer, round(best[0], 2), best[1].question)
    return ChatResponse(
        "I can help with models, prices, finance, service, warranty, bookings, and accessories. Try asking about EMI, test rides, service intervals, or warranty coverage.",
        0.0,
    )


def generate_faqs_from_bikes(bikes):
    generated = []
    for bike in bikes:
        generated.append(
            {
                "question": f"What is the price of {bike.name}?",
                "answer": f"{bike.name} starts at Rs {bike.final_price:,} after current offers.",
                "category": "Pricing",
            }
        )
        generated.append(
            {
                "question": f"Is {bike.name} good for {bike.category.name if bike.category else 'daily riding'}?",
                "answer": f"{bike.name} is positioned as a {bike.category.name if bike.category else 'premium'} motorcycle with {bike.mileage:g} mileage/range and {bike.abs_type}.",
                "category": "Buying Guide",
            }
        )
    return generated


def sentiment_score(text: str):
    tokens = _tokens(text)
    positive = len(tokens & POSITIVE_WORDS)
    negative = len(tokens & NEGATIVE_WORDS)
    if positive > negative:
        return "positive", positive - negative
    if negative > positive:
        return "negative", negative - positive
    return "neutral", 0


def summarize_reviews(reviews):
    if not reviews:
        return "No customer reviews are available yet."
    sentiments = Counter(review.sentiment for review in reviews)
    common_terms = Counter()
    for review in reviews:
        common_terms.update(_tokens(review.comment) - POSITIVE_WORDS - NEGATIVE_WORDS)
    top_terms = ", ".join(term for term, _ in common_terms.most_common(5)) or "ownership experience"
    dominant = sentiments.most_common(1)[0][0]
    average = sum(review.rating for review in reviews) / len(reviews)
    return f"{len(reviews)} reviews average {average:.1f}/5 with mostly {dominant} sentiment. Frequent themes: {top_terms}."


def haversine_km(origin_lat, origin_lng, dest_lat, dest_lng):
    radius = 6371
    dlat = radians(dest_lat - origin_lat)
    dlng = radians(dest_lng - origin_lng)
    a = sin(dlat / 2) ** 2 + cos(radians(origin_lat)) * cos(radians(dest_lat)) * sin(dlng / 2) ** 2
    return round(2 * radius * asin(sqrt(a)), 2)
