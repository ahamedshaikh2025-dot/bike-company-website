from datetime import date
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import (
    AccessoryProduct,
    Bike,
    BikeConfiguration,
    CartItem,
    Coupon,
    CustomerAddress,
    CustomerNotification,
    FAQ,
    LoyaltyMembership,
    Mechanic,
    RecentlyViewedBike,
    Referral,
    SavedSearch,
    ServiceBooking,
    ServiceCenter,
    ServiceHistory,
    SupportTicket,
    Warranty,
)
from app.services.ai_engine import answer_faq, haversine_km
from app.services.commerce import cart_totals, create_order_from_cart
from app.services.documents import generate_text_pdf
from app.utils.images import save_upload

enterprise_bp = Blueprint("enterprise", __name__)

CONFIG_PRICES = {
    "wheels": {"Alloy": 0, "Forged Alloy": 38000, "Carbon": 95000},
    "seat": {"Standard": 0, "Touring Comfort": 18000, "Track Alcantara": 32000},
    "exhaust": {"Standard": 0, "Sport Slip-on": 42000, "Titanium Full System": 115000},
    "graphics": {"Factory": 0, "Racing Stripe": 12000, "Custom Livery": 28000},
    "engine_variant": {"Standard": 0, "Performance Tune": 55000, "Track Pack": 125000},
    "accessories": {"Panniers": 28000, "Crash Guard": 14000, "Phone Mount": 4500, "Heated Grips": 12500},
}


def _configuration_price(bike, form):
    total = bike.final_price
    for key in ["wheels", "seat", "exhaust", "graphics", "engine_variant"]:
        total += CONFIG_PRICES[key].get(form.get(key), 0)
    for accessory in form.getlist("accessories"):
        total += CONFIG_PRICES["accessories"].get(accessory, 0)
    return total


@enterprise_bp.route("/configurator/<int:bike_id>", methods=["GET", "POST"])
def configurator(bike_id):
    bike = db.get_or_404(Bike, bike_id)
    total = bike.final_price
    saved_config = None
    if request.method == "POST":
        total = _configuration_price(bike, request.form)
        saved_config = BikeConfiguration(
            user=current_user if current_user.is_authenticated else None,
            bike=bike,
            color=request.form.get("color", bike.color_list[0] if bike.color_list else "Factory"),
            wheels=request.form.get("wheels", "Alloy"),
            seat=request.form.get("seat", "Standard"),
            accessories=", ".join(request.form.getlist("accessories")),
            exhaust=request.form.get("exhaust", "Standard"),
            graphics=request.form.get("graphics", "Factory"),
            engine_variant=request.form.get("engine_variant", "Standard"),
            total_price=total,
            share_token=uuid4().hex[:16],
        )
        db.session.add(saved_config)
        db.session.commit()
        flash("Configuration saved and ready to share.", "success")
    return render_template(
        "enterprise/configurator.html",
        bike=bike,
        prices=CONFIG_PRICES,
        total=total,
        saved_config=saved_config,
    )


@enterprise_bp.route("/configuration/<share_token>")
def shared_configuration(share_token):
    config = BikeConfiguration.query.filter_by(share_token=share_token).first_or_404()
    return render_template("enterprise/shared_configuration.html", config=config)


@enterprise_bp.route("/store")
def store():
    category = request.args.get("category")
    products_query = AccessoryProduct.query.filter_by(active=True)
    if category:
        products_query = products_query.filter_by(category=category)
    return render_template(
        "enterprise/store.html",
        products=products_query.order_by(AccessoryProduct.category, AccessoryProduct.name).all(),
        categories=[row[0] for row in db.session.query(AccessoryProduct.category).distinct().all()],
    )


@enterprise_bp.route("/cart")
@login_required
def cart():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    coupon = Coupon.query.filter_by(code=(request.args.get("coupon") or "").upper(), active=True).first()
    return render_template("enterprise/cart.html", items=items, totals=cart_totals(items, coupon), coupon=coupon)


@enterprise_bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def cart_add(product_id):
    db.get_or_404(AccessoryProduct, product_id)
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        item.quantity += int(request.form.get("quantity", 1))
    else:
        db.session.add(
            CartItem(user_id=current_user.id, product_id=product_id, quantity=int(request.form.get("quantity", 1)))
        )
    db.session.commit()
    flash("Accessory added to cart.", "success")
    return redirect(url_for("enterprise.cart"))


@enterprise_bp.route("/cart/checkout", methods=["POST"])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("enterprise.cart"))
    coupon = Coupon.query.filter_by(code=(request.form.get("coupon") or "").upper(), active=True).first()
    totals = cart_totals(items, coupon)
    order = create_order_from_cart(current_user, items, totals)
    db.session.add(order)
    for item in items:
        db.session.delete(item)
    db.session.commit()
    flash("Order placed. Invoice is ready in your account.", "success")
    return redirect(url_for("customer.dashboard"))


@enterprise_bp.route("/service", methods=["GET", "POST"])
@login_required
def service_center():
    centers = ServiceCenter.query.filter_by(active=True).all()
    mechanics = Mechanic.query.filter_by(active=True).all()
    if request.method == "POST":
        booking = ServiceBooking(
            user=current_user,
            name=current_user.name,
            phone=current_user.phone or request.form.get("phone", ""),
            bike_model=request.form.get("bike_model", "Velocity Bike"),
            service_type=request.form.get("service_type", "Periodic Service"),
            dealer_id=request.form.get("dealer_id", type=int),
            service_center_id=request.form.get("service_center_id", type=int),
            mechanic_id=request.form.get("mechanic_id", type=int),
            preferred_date=date.fromisoformat(request.form["preferred_date"]),
            progress=10,
        )
        db.session.add(booking)
        db.session.commit()
        flash("Service booking created. You can track progress from your dashboard.", "success")
        return redirect(url_for("customer.dashboard"))
    return render_template("enterprise/service.html", centers=centers, mechanics=mechanics)


@enterprise_bp.route("/nearby")
def nearby():
    lat = request.args.get("lat", type=float)
    lng = request.args.get("lng", type=float)
    centers = ServiceCenter.query.filter_by(active=True).all()
    if lat is not None and lng is not None:
        centers = sorted(centers, key=lambda center: haversine_km(lat, lng, center.latitude, center.longitude))
    return render_template("enterprise/nearby.html", centers=centers, lat=lat, lng=lng, distance=haversine_km)


@enterprise_bp.route("/ai-assistant", methods=["GET", "POST"])
def ai_assistant():
    response = None
    question = ""
    if request.method == "POST":
        question = request.form.get("question", "")
        response = answer_faq(question, FAQ.query.filter_by(active=True).all())
    return render_template("enterprise/ai_assistant.html", question=question, response=response)


@enterprise_bp.route("/portal")
@login_required
def portal():
    return render_template(
        "enterprise/portal.html",
        addresses=CustomerAddress.query.filter_by(user_id=current_user.id).all(),
        notifications=CustomerNotification.query.filter_by(user_id=current_user.id)
        .order_by(CustomerNotification.created_at.desc())
        .all(),
        loyalty=LoyaltyMembership.query.filter_by(user_id=current_user.id).first(),
        referrals=Referral.query.filter_by(referrer_id=current_user.id).all(),
        saved_searches=SavedSearch.query.filter_by(user_id=current_user.id).all(),
        recent_views=RecentlyViewedBike.query.filter_by(user_id=current_user.id)
        .order_by(RecentlyViewedBike.viewed_at.desc())
        .limit(8)
        .all(),
        service_history=ServiceHistory.query.filter_by(user_id=current_user.id)
        .order_by(ServiceHistory.serviced_at.desc())
        .all(),
        warranties=Warranty.query.filter_by(user_id=current_user.id).all(),
    )


@enterprise_bp.route("/profile-photo", methods=["POST"])
@login_required
def profile_photo():
    photo = request.files.get("profile_photo")
    if photo:
        current_user.profile_photo = save_upload(photo, current_app.config["UPLOAD_FOLDER"], "profiles")
        db.session.commit()
        flash("Profile photo updated.", "success")
    return redirect(url_for("enterprise.portal"))


@enterprise_bp.route("/address", methods=["POST"])
@login_required
def address_add():
    db.session.add(
        CustomerAddress(
            user_id=current_user.id,
            label=request.form.get("label", "Home"),
            line1=request.form["line1"],
            line2=request.form.get("line2"),
            city=request.form["city"],
            state=request.form["state"],
            postal_code=request.form["postal_code"],
            is_default=bool(request.form.get("is_default")),
        )
    )
    db.session.commit()
    flash("Address saved.", "success")
    return redirect(url_for("enterprise.portal"))


@enterprise_bp.route("/referral", methods=["POST"])
@login_required
def referral_add():
    db.session.add(Referral(referrer_id=current_user.id, referred_email=request.form["email"]))
    db.session.commit()
    flash("Referral invite recorded.", "success")
    return redirect(url_for("enterprise.portal"))


@enterprise_bp.route("/support", methods=["GET", "POST"])
@login_required
def support():
    if request.method == "POST":
        db.session.add(
            SupportTicket(
                user=current_user,
                subject=request.form["subject"],
                message=request.form["message"],
                priority=request.form.get("priority", "Normal"),
            )
        )
        db.session.commit()
        flash("Support ticket opened.", "success")
        return redirect(url_for("enterprise.support"))
    return render_template(
        "enterprise/support.html",
        tickets=SupportTicket.query.filter_by(user_id=current_user.id).order_by(SupportTicket.created_at.desc()).all(),
    )


@enterprise_bp.route("/invoice/bike/<int:order_id>")
@login_required
def bike_invoice(order_id):
    from app.models import Order

    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    pdf = generate_text_pdf(
        f"Velocity Bikes Invoice {order.invoice_number}",
        [f"Bike: {order.bike.name}", f"Amount: Rs {order.amount:,}", f"Status: {order.status}"],
    )
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name=f"{order.invoice_number}.pdf")


@enterprise_bp.route("/service-report/<int:booking_id>")
@login_required
def service_report(booking_id):
    booking = ServiceBooking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    pdf = generate_text_pdf(
        f"Velocity Bikes Service Report #{booking.id}",
        [
            f"Bike: {booking.bike_model}",
            f"Service: {booking.service_type}",
            f"Status: {booking.status}",
            f"Progress: {booking.progress}%",
            booking.report_notes or "Technician report will be updated after inspection.",
        ],
    )
    return send_file(
        pdf, mimetype="application/pdf", as_attachment=True, download_name=f"service-report-{booking.id}.pdf"
    )
