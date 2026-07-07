from datetime import date
from uuid import uuid4

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.forms import BookingForm, ProfileForm
from app.models import Bike, Booking, EcommerceOrder, Order, ServiceBooking, Wishlist

customer_bp = Blueprint("customer", __name__)


@customer_bp.route("/")
@login_required
def dashboard():
    return render_template(
        "customer/dashboard.html",
        bookings=current_user.bookings.order_by(Booking.created_at.desc()).all(),
        wishlist=current_user.wishlist_items.all(),
        orders=Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all(),
        ecommerce_orders=EcommerceOrder.query.filter_by(user_id=current_user.id)
        .order_by(EcommerceOrder.created_at.desc())
        .all(),
        service_bookings=ServiceBooking.query.filter_by(user_id=current_user.id)
        .order_by(ServiceBooking.created_at.desc())
        .all(),
    )


@customer_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.name = form.name.data
        current_user.phone = form.phone.data
        current_user.address = form.address.data
        current_user.city = form.city.data
        current_user.preferred_language = form.preferred_language.data
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("customer.profile"))
    return render_template("customer/profile.html", form=form)


@customer_bp.route("/wishlist/<int:bike_id>", methods=["POST"])
@login_required
def wishlist_add(bike_id):
    Bike.query.get_or_404(bike_id)
    exists = Wishlist.query.filter_by(user_id=current_user.id, bike_id=bike_id).first()
    if not exists:
        db.session.add(Wishlist(user_id=current_user.id, bike_id=bike_id))
        db.session.commit()
        flash("Bike added to wishlist.", "success")
    return redirect(request.referrer or url_for("public.products"))


@customer_bp.route("/wishlist/<int:bike_id>/remove", methods=["POST"])
@login_required
def wishlist_remove(bike_id):
    item = Wishlist.query.filter_by(user_id=current_user.id, bike_id=bike_id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash("Bike removed from wishlist.", "info")
    return redirect(request.referrer or url_for("customer.dashboard"))


@customer_bp.route("/book/<int:bike_id>", methods=["GET", "POST"])
@login_required
def book(bike_id):
    bike = Bike.query.get_or_404(bike_id)
    form = BookingForm()
    if request.method == "GET":
        form.name.data = current_user.name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
        form.city.data = current_user.city
    if form.validate_on_submit():
        booking = Booking(
            user=current_user,
            bike=bike,
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            preferred_date=form.preferred_date.data,
            city=form.city.data,
            notes=form.notes.data,
        )
        db.session.add(booking)
        db.session.commit()
        flash("Test ride booked.", "success")
        return redirect(url_for("customer.dashboard"))
    return render_template("customer/book.html", bike=bike, form=form)


@customer_bp.route("/buy/<int:bike_id>", methods=["POST"])
@login_required
def buy_now(bike_id):
    bike = Bike.query.get_or_404(bike_id)
    order = Order(
        user=current_user,
        bike=bike,
        amount=bike.final_price,
        invoice_number=f"VB-{date.today().strftime('%Y%m%d')}-{uuid4().hex[:8].upper()}",
    )
    db.session.add(order)
    db.session.commit()
    flash("Reservation received. Our finance desk will contact you.", "success")
    return redirect(url_for("customer.dashboard"))


@customer_bp.route("/service-booking", methods=["POST"])
@login_required
def service_booking():
    preferred_date_raw = request.form.get("preferred_date")
    if not preferred_date_raw:
        flash("Choose a preferred service date.", "warning")
        return redirect(url_for("customer.dashboard"))
    booking = ServiceBooking(
        user=current_user,
        name=current_user.name,
        phone=current_user.phone or request.form.get("phone", ""),
        bike_model=request.form.get("bike_model", "proinfinum Bike"),
        service_type=request.form.get("service_type", "Periodic Service"),
        preferred_date=date.fromisoformat(preferred_date_raw),
    )
    db.session.add(booking)
    db.session.commit()
    flash("Service appointment requested.", "success")
    return redirect(url_for("customer.dashboard"))
