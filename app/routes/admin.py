from flask import Blueprint, current_app, flash, redirect, render_template, request, send_file, url_for
from flask_login import login_required
from sqlalchemy import func

from app.extensions import db
from app.forms import AdvertisementForm, BikeForm, BlogPostForm
from app.models import (
    Advertisement,
    Bike,
    BlogPost,
    Booking,
    Category,
    Dealer,
    Enquiry,
    GalleryImage,
    Lead,
    MarketingCampaign,
    NewsletterSubscriber,
    Offer,
    Order,
    ServiceBooking,
    Testimonial,
    User,
)
from app.routes.decorators import admin_required
from app.services.reports import rows_to_excel_compatible_csv, rows_to_pdf
from app.utils.images import save_upload
from app.utils.seo import slugify

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    analytics = {
        "bikes": Bike.query.count(),
        "users": User.query.count(),
        "bookings": Booking.query.count(),
        "enquiries": Enquiry.query.count(),
        "revenue": db.session.query(func.coalesce(func.sum(Order.amount), 0)).scalar(),
        "orders": Order.query.count(),
        "service bookings": ServiceBooking.query.count(),
        "hot leads": Lead.query.filter_by(interest="Hot").count(),
        "dealers": Dealer.query.count(),
    }
    commerce = {
        "profit": round((analytics["revenue"] or 0) * 0.18),
        "expenses": round((analytics["revenue"] or 0) * 0.08),
        "conversion rate": "7.8%",
        "bounce rate": "31%",
        "customer growth": f"{User.query.count()} users",
        "downloads": 128,
        "visitors": 18420,
    }
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
    top_bikes = (
        db.session.query(Bike.name, func.count(Booking.id).label("booking_count"))
        .join(Booking, Booking.bike_id == Bike.id, isouter=True)
        .group_by(Bike.id)
        .order_by(func.count(Booking.id).desc(), Bike.is_featured.desc())
        .limit(5)
        .all()
    )
    campaigns = MarketingCampaign.query.order_by(MarketingCampaign.conversions.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        analytics=analytics,
        commerce=commerce,
        recent_bookings=recent_bookings,
        top_bikes=top_bikes,
        campaigns=campaigns,
    )


@admin_bp.route("/reports/<report_name>.<fmt>")
@login_required
@admin_required
def reports(report_name, fmt):
    builders = {
        "sales": lambda: [
            {
                "invoice": order.invoice_number,
                "customer": order.user.name if order.user else "Guest",
                "amount": order.amount,
                "status": order.status,
            }
            for order in Order.query.order_by(Order.created_at.desc()).all()
        ],
        "bookings": lambda: [
            {"name": booking.name, "bike": booking.bike.name, "date": booking.preferred_date, "status": booking.status}
            for booking in Booking.query.order_by(Booking.created_at.desc()).all()
        ],
        "customers": lambda: [
            {"name": user.name, "email": user.email, "role": user.role, "city": user.city or ""}
            for user in User.query.order_by(User.created_at.desc()).all()
        ],
        "dealers": lambda: [
            {"name": dealer.name, "city": dealer.city, "rating": dealer.rating, "active": dealer.active}
            for dealer in Dealer.query.order_by(Dealer.city).all()
        ],
        "leads": lambda: [
            {
                "name": lead.name,
                "email": lead.email,
                "source": lead.source,
                "score": lead.score,
                "interest": lead.interest,
            }
            for lead in Lead.query.order_by(Lead.score.desc()).all()
        ],
    }
    rows = builders.get(report_name, builders["sales"])()
    headers = list(rows[0].keys()) if rows else ["status"]
    if fmt == "pdf":
        pdf = rows_to_pdf(f"Velocity Bikes {report_name.title()} Report", rows, headers)
        return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name=f"{report_name}.pdf")
    csv_file = rows_to_excel_compatible_csv(rows, headers)
    return send_file(csv_file, mimetype="text/csv", as_attachment=True, download_name=f"{report_name}.csv")


@admin_bp.route("/bikes")
@login_required
@admin_required
def bikes():
    return render_template("admin/bikes.html", bikes=Bike.query.order_by(Bike.created_at.desc()).all())


@admin_bp.route("/bikes/new", methods=["GET", "POST"])
@admin_bp.route("/bikes/<int:bike_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def bike_form(bike_id=None):
    bike = Bike.query.get(bike_id) if bike_id else Bike()
    form = BikeForm(obj=bike)
    if request.method == "GET" and bike.category:
        form.category.data = bike.category.name
    if form.validate_on_submit():
        category = Category.query.filter_by(slug=slugify(form.category.data)).first()
        if not category:
            category = Category(
                name=form.category.data,
                slug=slugify(form.category.data),
                description=f"{form.category.data} motorcycles",
            )
            db.session.add(category)
            db.session.flush()

        upload_url = (
            save_upload(form.image_file.data, current_app.config["UPLOAD_FOLDER"], "bikes")
            if form.image_file.data
            else None
        )
        bike.name = form.name.data
        bike.slug = slugify(form.name.data)
        bike.brand = form.brand.data
        bike.category = category
        bike.summary = form.summary.data
        bike.description = form.description.data
        bike.price = form.price.data
        bike.discount_percent = form.discount_percent.data or 0
        bike.mileage = form.mileage.data
        bike.engine_cc = form.engine_cc.data
        bike.top_speed = form.top_speed.data
        bike.fuel_type = form.fuel_type.data
        bike.transmission = form.transmission.data
        bike.abs_type = form.abs_type.data
        bike.weight_kg = form.weight_kg.data
        bike.colors = form.colors.data
        bike.availability = form.availability.data
        bike.stock = form.stock.data or 0
        bike.hero_image = (
            upload_url
            or form.hero_image.data
            or bike.hero_image
            or "https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=1400&q=85"
        )
        bike.brochure_url = form.brochure_url.data
        bike.is_featured = form.is_featured.data
        bike.is_latest = form.is_latest.data
        db.session.add(bike)
        db.session.commit()
        flash("Bike saved.", "success")
        return redirect(url_for("admin.bikes"))
    return render_template("admin/bike_form.html", form=form, bike=bike)


@admin_bp.route("/bikes/<int:bike_id>/delete", methods=["POST"])
@login_required
@admin_required
def bike_delete(bike_id):
    bike = Bike.query.get_or_404(bike_id)
    db.session.delete(bike)
    db.session.commit()
    flash("Bike deleted.", "info")
    return redirect(url_for("admin.bikes"))


@admin_bp.route("/bookings")
@login_required
@admin_required
def bookings():
    return render_template("admin/bookings.html", bookings=Booking.query.order_by(Booking.created_at.desc()).all())


@admin_bp.route("/bookings/<int:booking_id>/status", methods=["POST"])
@login_required
@admin_required
def booking_status(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.status = request.form.get("status", booking.status)
    db.session.commit()
    flash("Booking updated.", "success")
    return redirect(url_for("admin.bookings"))


@admin_bp.route("/enquiries")
@login_required
@admin_required
def enquiries():
    return render_template("admin/enquiries.html", enquiries=Enquiry.query.order_by(Enquiry.created_at.desc()).all())


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    return render_template("admin/users.html", users=User.query.order_by(User.created_at.desc()).all())


@admin_bp.route("/ads", methods=["GET", "POST"])
@login_required
@admin_required
def ads():
    form = AdvertisementForm()
    if form.validate_on_submit():
        ad = Advertisement(
            title=form.title.data,
            subtitle=form.subtitle.data,
            media_url=form.media_url.data,
            media_type=form.media_type.data,
            cta_label=form.cta_label.data,
            cta_url=form.cta_url.data,
            priority=form.priority.data or 0,
            active=form.active.data,
        )
        db.session.add(ad)
        db.session.commit()
        flash("Advertisement saved.", "success")
        return redirect(url_for("admin.ads"))
    return render_template(
        "admin/ads.html", form=form, ads=Advertisement.query.order_by(Advertisement.priority.desc()).all()
    )


@admin_bp.route("/blog", methods=["GET", "POST"])
@login_required
@admin_required
def blog():
    form = BlogPostForm()
    if form.validate_on_submit():
        post = BlogPost(
            title=form.title.data,
            slug=slugify(form.title.data),
            excerpt=form.excerpt.data,
            body=form.body.data,
            category=form.category.data,
            tags=form.tags.data,
            featured_image=form.featured_image.data,
            meta_title=form.meta_title.data,
            meta_description=form.meta_description.data,
            published=form.published.data,
        )
        db.session.add(post)
        db.session.commit()
        flash("Blog article published.", "success")
        return redirect(url_for("admin.blog"))
    return render_template(
        "admin/blog.html", form=form, posts=BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    )


@admin_bp.route("/content")
@login_required
@admin_required
def content():
    return render_template(
        "admin/content.html",
        offers=Offer.query.all(),
        gallery=GalleryImage.query.all(),
        subscribers=NewsletterSubscriber.query.order_by(NewsletterSubscriber.created_at.desc()).all(),
        testimonials=Testimonial.query.all(),
    )
