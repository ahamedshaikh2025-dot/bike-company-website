from datetime import datetime, timezone

from app.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)

    bikes = db.relationship("Bike", back_populates="category", lazy="dynamic")


class Bike(db.Model):
    __tablename__ = "bikes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False, index=True)
    slug = db.Column(db.String(160), unique=True, nullable=False, index=True)
    brand = db.Column(db.String(100), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"))
    summary = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False, index=True)
    discount_percent = db.Column(db.Integer, default=0)
    mileage = db.Column(db.Float, nullable=False, index=True)
    engine_cc = db.Column(db.Integer, nullable=False, index=True)
    top_speed = db.Column(db.Integer, nullable=False)
    fuel_type = db.Column(db.String(40), nullable=False, index=True)
    transmission = db.Column(db.String(80), nullable=False, index=True)
    abs_type = db.Column(db.String(80), nullable=False)
    weight_kg = db.Column(db.Integer, nullable=False)
    colors = db.Column(db.String(255), nullable=False)
    availability = db.Column(db.String(40), nullable=False, index=True)
    stock = db.Column(db.Integer, default=0)
    hero_image = db.Column(db.String(255), nullable=False)
    brochure_url = db.Column(db.String(255))
    is_featured = db.Column(db.Boolean, default=False, index=True)
    is_latest = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    category = db.relationship("Category", back_populates="bikes")
    images = db.relationship("BikeImage", back_populates="bike", cascade="all, delete-orphan")
    bookings = db.relationship("Booking", back_populates="bike", lazy="dynamic")

    @property
    def final_price(self):
        return round(self.price * (100 - self.discount_percent) / 100)

    @property
    def color_list(self):
        return [color.strip() for color in self.colors.split(",") if color.strip()]


class BikeImage(db.Model):
    __tablename__ = "bike_images"

    id = db.Column(db.Integer, primary_key=True)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    alt_text = db.Column(db.String(160), nullable=False)

    bike = db.relationship("Bike", back_populates="images")


class CompareSession(db.Model):
    __tablename__ = "compare_sessions"

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(64), unique=True, nullable=False, index=True)
    bike_ids = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
