from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import func

from app.models import (
    AccessoryProduct,
    Bike,
    Booking,
    Dealer,
    DealerInventory,
    FAQ,
    Lead,
    Order,
    RecentlyViewedBike,
    Review,
    ServiceBooking,
    User,
    Wishlist,
)
from app.extensions import db
from app.services.ai_engine import (
    answer_faq,
    lead_score,
    predict_buying_interest,
    predict_popular_bikes,
    sentiment_score,
    smart_search_bikes,
    summarize_reviews,
)
from app.services.calculators import (
    calculate_emi,
    down_payment,
    exchange_value,
    fuel_cost,
    insurance_estimate,
    loan_eligibility,
    total_ownership_cost,
)
from app.services.recommendation import recommend_bikes

api_bp = Blueprint("api", __name__)


def bike_payload(bike):
    return {
        "id": bike.id,
        "name": bike.name,
        "slug": bike.slug,
        "brand": bike.brand,
        "price": bike.price,
        "final_price": bike.final_price,
        "mileage": bike.mileage,
        "engine_cc": bike.engine_cc,
        "top_speed": bike.top_speed,
        "fuel_type": bike.fuel_type,
        "transmission": bike.transmission,
        "abs": bike.abs_type,
        "availability": bike.availability,
        "colors": bike.color_list,
        "image": bike.hero_image,
    }


def token_payload(user):
    return {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        "iat": datetime.now(timezone.utc),
    }


def require_bearer_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        payload = jwt.decode(header.removeprefix("Bearer "), current_app.config["JWT_SECRET_KEY"], algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    return db.session.get(User, int(payload["sub"]))


@api_bp.route("/auth/token", methods=["POST"])
def token():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=(data.get("email") or "").lower()).first()
    if not user or not user.check_password(data.get("password") or ""):
        return jsonify(error="Invalid credentials"), 401
    encoded = jwt.encode(token_payload(user), current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify(access_token=encoded, token_type="Bearer", expires_in=28800)


@api_bp.route("/bikes")
def bikes():
    q = Bike.query
    if request.args.get("q"):
        q = q.filter(Bike.name.ilike(f"%{request.args['q']}%"))
    return jsonify([bike_payload(bike) for bike in q.limit(50).all()])


@api_bp.route("/search")
def search():
    corrected, results = smart_search_bikes(Bike.query.all(), request.args.get("q", ""))
    return jsonify(corrected_query=corrected, results=[bike_payload(bike) for bike in results[:20]])


@api_bp.route("/bikes/<slug>")
def bike_detail(slug):
    return jsonify(bike_payload(Bike.query.filter_by(slug=slug).first_or_404()))


@api_bp.route("/recommendations", methods=["POST"])
def recommendations():
    data = request.get_json(silent=True) or {}
    bikes = recommend_bikes(Bike.query.all(), data)
    return jsonify([bike_payload(bike) for bike in bikes])


@api_bp.route("/popular-bikes")
def popular_bikes():
    bikes = predict_popular_bikes(
        Bike.query.all(),
        Booking.query.all(),
        Wishlist.query.all(),
        RecentlyViewedBike.query.all(),
    )
    return jsonify([bike_payload(bike) for bike in bikes])


@api_bp.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json(silent=True) or {}
    response = answer_faq(data.get("question", ""), FAQ.query.filter_by(active=True).all())
    return jsonify(answer=response.answer, confidence=response.confidence, matched_question=response.matched_question)


@api_bp.route("/lead-score", methods=["POST"])
def lead_score_api():
    data = request.get_json(silent=True) or {}
    score = lead_score(data)
    return jsonify(score=score, interest=predict_buying_interest(data))


@api_bp.route("/reviews/summary")
def review_summary():
    bike_id = request.args.get("bike_id", type=int)
    query = Review.query
    if bike_id:
        query = query.filter_by(bike_id=bike_id)
    reviews = query.all()
    return jsonify(summary=summarize_reviews(reviews), count=len(reviews))


@api_bp.route("/reviews/sentiment", methods=["POST"])
def review_sentiment():
    data = request.get_json(silent=True) or {}
    sentiment, score = sentiment_score(data.get("comment", ""))
    return jsonify(sentiment=sentiment, score=score)


@api_bp.route("/emi")
def emi():
    return jsonify(
        emi=calculate_emi(
            request.args.get("principal", 500000, type=int),
            request.args.get("rate", 9.5, type=float),
            request.args.get("months", 36, type=int),
        )
    )


@api_bp.route("/finance")
def finance():
    price = request.args.get("price", 500000, type=int)
    annual_rate = request.args.get("rate", 9.5, type=float)
    months = request.args.get("months", 36, type=int)
    monthly_km = request.args.get("monthly_km", 800, type=int)
    mileage = request.args.get("mileage", 30, type=float)
    fuel_price = request.args.get("fuel_price", 105, type=float)
    emi_value = calculate_emi(price, annual_rate, months)
    return jsonify(
        emi=emi_value,
        down_payment=down_payment(price, request.args.get("down_payment_percent", 20, type=float)),
        insurance=insurance_estimate(price, request.args.get("engine_cc", 500, type=int)),
        loan=loan_eligibility(
            request.args.get("monthly_income", 100000, type=int),
            request.args.get("existing_emi", 0, type=int),
            emi_value,
        ),
        exchange_value=exchange_value(
            request.args.get("original_price", price, type=int),
            request.args.get("age_years", 2, type=int),
            request.args.get("condition_score", 8, type=int),
        ),
        monthly_fuel_cost=fuel_cost(monthly_km, mileage, fuel_price),
        ownership_cost=total_ownership_cost(
            price, request.args.get("years", 3, type=int), 12000, 18000, fuel_cost(monthly_km, mileage, fuel_price) * 12
        ),
    )


@api_bp.route("/inventory")
def inventory():
    return jsonify(
        [
            {
                "dealer": item.dealer.name,
                "city": item.dealer.city,
                "bike": item.bike.name,
                "quantity": item.quantity,
                "reserved": item.reserved,
                "available": item.quantity - item.reserved,
            }
            for item in DealerInventory.query.all()
        ]
    )


@api_bp.route("/customer/me")
def customer_me():
    user = require_bearer_user()
    if not user:
        return jsonify(error="Bearer token required"), 401
    return jsonify(id=user.id, name=user.name, email=user.email, role=user.role, city=user.city)


@api_bp.route("/dealer/summary")
def dealer_summary():
    return jsonify(
        [
            {
                "id": dealer.id,
                "name": dealer.name,
                "city": dealer.city,
                "rating": dealer.rating,
                "inventory_units": sum(item.quantity for item in DealerInventory.query.filter_by(dealer_id=dealer.id)),
            }
            for dealer in Dealer.query.filter_by(active=True).all()
        ]
    )


@api_bp.route("/analytics")
def analytics():
    return jsonify(
        revenue=db.session.query(func.coalesce(func.sum(Order.amount), 0)).scalar(),
        orders=Order.query.count(),
        bookings=Booking.query.count(),
        service_bookings=ServiceBooking.query.count(),
        leads=Lead.query.count(),
        visitors=18420,
        conversion_rate=7.8,
        bounce_rate=31.0,
        top_bikes=[bike_payload(bike) for bike in Bike.query.filter_by(is_featured=True).limit(5).all()],
    )


@api_bp.route("/openapi.json")
def openapi():
    return jsonify(
        openapi="3.0.3",
        info={"title": "Velocity Bikes API", "version": "1.0.0"},
        paths={
            "/api/v1/auth/token": {"post": {"summary": "Create JWT access token"}},
            "/api/v1/bikes": {"get": {"summary": "List bikes"}},
            "/api/v1/search": {"get": {"summary": "Smart search with typo correction"}},
            "/api/v1/recommendations": {"post": {"summary": "AI bike recommendations"}},
            "/api/v1/chatbot": {"post": {"summary": "FAQ chatbot"}},
            "/api/v1/finance": {"get": {"summary": "Finance calculators"}},
            "/api/v1/analytics": {"get": {"summary": "Admin analytics summary"}},
            "/api/v1/inventory": {"get": {"summary": "Dealer inventory"}},
        },
    )
