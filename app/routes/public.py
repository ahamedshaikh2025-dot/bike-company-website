from datetime import datetime, timezone

from flask import Blueprint, Response, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user
from sqlalchemy import text

from app.extensions import db, limiter
from app.forms import BookingForm, ContactForm, RecommendationForm, SearchForm
from app.models import (
    Advertisement,
    Bike,
    BlogPost,
    Booking,
    Branch,
    Category,
    Enquiry,
    GalleryImage,
    NewsletterSubscriber,
    Offer,
    RecentlyViewedBike,
    SavedSearch,
    Testimonial,
)
from app.services.ai_engine import personalized_homepage_sections, smart_search_bikes
from app.services.calculators import calculate_emi, insurance_estimate, trade_in_estimate
from app.services.documents import generate_text_pdf
from app.services.recommendation import recommend_bikes

public_bp = Blueprint("public", __name__)


@public_bp.route("/health")
def health():
    db.session.execute(text("SELECT 1"))
    return jsonify(status="ok", database="connected")


@public_bp.route("/")
def home():
    all_bikes = Bike.query.all()
    recent_views = []
    wishlist = []
    if current_user.is_authenticated:
        recent_views = (
            RecentlyViewedBike.query.filter_by(user_id=current_user.id)
            .order_by(RecentlyViewedBike.viewed_at.desc())
            .limit(8)
            .all()
        )
        wishlist = current_user.wishlist_items.all()
    return render_template(
        "home.html",
        featured_bikes=Bike.query.filter_by(is_featured=True).limit(4).all(),
        latest_bikes=Bike.query.filter_by(is_latest=True).limit(4).all(),
        personalized_bikes=personalized_homepage_sections(all_bikes, recent_views, wishlist),
        categories=Category.query.all(),
        ads=Advertisement.query.filter_by(active=True).order_by(Advertisement.priority.desc()).all(),
        offers=Offer.query.filter_by(active=True).all(),
        testimonials=Testimonial.query.filter_by(approved=True).all(),
        gallery=GalleryImage.query.limit(6).all(),
        posts=BlogPost.query.filter_by(published=True).order_by(BlogPost.created_at.desc()).limit(3).all(),
        stats={"models": Bike.query.count(), "cities": Branch.query.count(), "rides": 12000, "awards": 18},
    )


@public_bp.route("/products", methods=["GET", "POST"])
def products():
    form = SearchForm(request.args)
    query = Bike.query
    corrected_query = None

    if request.args.get("q"):
        corrected_query, smart_matches = smart_search_bikes(Bike.query.all(), request.args["q"])
        match_ids = [bike.id for bike in smart_matches] or [0]
        query = query.filter(Bike.id.in_(match_ids))
    if request.args.get("brand"):
        query = query.filter(Bike.brand.ilike(f"%{request.args['brand']}%"))
    min_price = request.args.get("min_price", type=int)
    max_price = request.args.get("max_price", type=int)
    mileage = request.args.get("mileage", type=float)
    engine = request.args.get("engine", type=int)
    if min_price is not None:
        query = query.filter(Bike.price >= min_price)
    if max_price is not None:
        query = query.filter(Bike.price <= max_price)
    if mileage is not None:
        query = query.filter(Bike.mileage >= mileage)
    if engine is not None:
        query = query.filter(Bike.engine_cc >= engine)
    if request.args.get("fuel_type"):
        query = query.filter_by(fuel_type=request.args["fuel_type"])
    if request.args.get("color"):
        query = query.filter(Bike.colors.ilike(f"%{request.args['color']}%"))
    if request.args.get("transmission"):
        query = query.filter(Bike.transmission.ilike(f"%{request.args['transmission']}%"))
    if request.args.get("availability"):
        query = query.filter_by(availability=request.args["availability"])

    page = request.args.get("page", 1, type=int)
    bikes = query.order_by(Bike.is_featured.desc(), Bike.price.desc()).paginate(page=page, per_page=9)
    if request.args.get("save") and current_user.is_authenticated and request.query_string:
        db.session.add(
            SavedSearch(
                user_id=current_user.id,
                name=request.args.get("q") or "Saved bike search",
                query_string=request.query_string.decode(),
            )
        )
        db.session.commit()
        flash("Search saved to your portal.", "success")
    return render_template("products.html", bikes=bikes, form=form, corrected_query=corrected_query)


@public_bp.route("/products/<slug>", methods=["GET", "POST"])
def product_detail(slug):
    bike = Bike.query.filter_by(slug=slug).first_or_404()
    if current_user.is_authenticated:
        view = RecentlyViewedBike.query.filter_by(user_id=current_user.id, bike_id=bike.id).first()
        if view:
            view.viewed_at = datetime.now(timezone.utc)
        else:
            db.session.add(RecentlyViewedBike(user_id=current_user.id, bike_id=bike.id))
        db.session.commit()
    form = BookingForm()
    if form.validate_on_submit():
        booking = Booking(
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
        flash("Your test ride request has been received.", "success")
        return redirect(url_for("public.product_detail", slug=bike.slug))
    related = Bike.query.filter(Bike.category_id == bike.category_id, Bike.id != bike.id).limit(3).all()
    return render_template("product_detail.html", bike=bike, form=form, related=related)


@public_bp.route("/offers")
def offers():
    return render_template(
        "offers.html",
        ads=Advertisement.query.filter_by(active=True).order_by(Advertisement.priority.desc()).all(),
        offers=Offer.query.filter_by(active=True).order_by(Offer.valid_until.asc()).all(),
        now=datetime.now(timezone.utc),
    )


@public_bp.route("/compare")
def compare():
    ids = [int(value) for value in request.args.getlist("bike") if value.isdigit()]
    bikes = Bike.query.filter(Bike.id.in_(ids[:3])).all() if ids else []
    return render_template("compare.html", bikes=bikes, all_bikes=Bike.query.order_by(Bike.name).all())


@public_bp.route("/recommend", methods=["GET", "POST"])
def recommend():
    form = RecommendationForm()
    results = []
    if form.validate_on_submit():
        results = recommend_bikes(
            Bike.query.all(),
            {"budget": form.budget.data, "riding_style": form.riding_style.data, "city_use": form.city_use.data},
        )
    return render_template("recommend.html", form=form, results=results)


@public_bp.route("/blog")
def blog_index():
    page = request.args.get("page", 1, type=int)
    posts = (
        BlogPost.query.filter_by(published=True).order_by(BlogPost.created_at.desc()).paginate(page=page, per_page=6)
    )
    return render_template("blog/index.html", posts=posts)


@public_bp.route("/blog/<slug>")
def blog_detail(slug):
    post = BlogPost.query.filter_by(slug=slug, published=True).first_or_404()
    return render_template("blog/detail.html", post=post)


@public_bp.route("/contact", methods=["GET", "POST"])
@limiter.limit("8 per minute", methods=["POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        enquiry = Enquiry(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            subject=form.subject.data,
            message=form.message.data,
        )
        db.session.add(enquiry)
        db.session.commit()
        flash("Thanks. Our specialist team will contact you shortly.", "success")
        return redirect(url_for("public.contact"))
    return render_template("contact.html", form=form, branches=Branch.query.all())


@public_bp.route("/newsletter", methods=["POST"])
@limiter.limit("8 per minute")
def newsletter():
    email = (request.form.get("email") or "").strip().lower()
    if not email or "@" not in email:
        flash("Enter a valid email for launch alerts.", "warning")
        return redirect(url_for("public.home"))
    if not NewsletterSubscriber.query.filter_by(email=email).first():
        db.session.add(NewsletterSubscriber(email=email))
        db.session.commit()
    flash("You are subscribed to proinfinum launch alerts.", "success")
    return redirect(url_for("public.home"))


@public_bp.route("/gallery")
def gallery():
    return render_template("gallery.html", gallery=GalleryImage.query.all())


@public_bp.route("/virtual-showroom")
def virtual_showroom():
    return render_template("virtual_showroom.html", bikes=Bike.query.filter_by(is_featured=True).all())


@public_bp.route("/dealer-locator")
def dealer_locator():
    return render_template("dealer_locator.html", branches=Branch.query.all())


@public_bp.route("/finance")
def finance():
    return render_template("finance.html", bikes=Bike.query.order_by(Bike.name).all())


@public_bp.route("/brochure/<slug>")
def brochure(slug):
    bike = Bike.query.filter_by(slug=slug).first_or_404()
    pdf = generate_text_pdf(
        f"proinfinum Bikes Brochure - {bike.name}",
        [
            f"Price: Rs {bike.final_price:,}",
            f"Engine: {bike.engine_cc} cc",
            f"Mileage: {bike.mileage} km/l or range",
            f"Top speed: {bike.top_speed} km/h",
            f"ABS: {bike.abs_type}",
        ],
    )
    return send_file(pdf, mimetype="application/pdf", as_attachment=True, download_name=f"{bike.slug}-brochure.pdf")


@public_bp.route("/robots.txt")
def robots():
    return Response("User-agent: *\nAllow: /\nSitemap: /sitemap.xml\n", mimetype="text/plain")


@public_bp.route("/sitemap.xml")
def sitemap():
    pages = [
        url_for("public.home", _external=True),
        url_for("public.products", _external=True),
        url_for("public.contact", _external=True),
    ]
    pages.extend(url_for("public.product_detail", slug=bike.slug, _external=True) for bike in Bike.query.all())
    pages.extend(
        url_for("public.blog_detail", slug=post.slug, _external=True)
        for post in BlogPost.query.filter_by(published=True).all()
    )
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml.extend(f"<url><loc>{page}</loc></url>" for page in pages)
    xml.append("</urlset>")
    return Response("\n".join(xml), mimetype="application/xml")


@public_bp.route("/manifest.json")
def manifest():
    return jsonify(
        name="proinfinum Bikes",
        short_name="proinfinum",
        start_url="/",
        display="standalone",
        background_color="#050505",
        theme_color="#c40018",
        icons=[],
    )


@public_bp.route("/api/calculator/emi")
def emi_calculator():
    principal = request.args.get("principal", 500000, type=int)
    rate = request.args.get("rate", 9.5, type=float)
    months = request.args.get("months", 36, type=int)
    return jsonify(emi=calculate_emi(principal, rate, months))


@public_bp.route("/api/calculator/insurance")
def insurance_calculator():
    price = request.args.get("price", 500000, type=int)
    engine_cc = request.args.get("engine_cc", 400, type=int)
    return jsonify(estimate=insurance_estimate(price, engine_cc))


@public_bp.route("/api/calculator/trade-in")
def trade_in_calculator():
    price = request.args.get("price", 500000, type=int)
    age = request.args.get("age", 2, type=int)
    condition = request.args.get("condition", 8, type=int)
    return jsonify(estimate=trade_in_estimate(price, age, condition))
