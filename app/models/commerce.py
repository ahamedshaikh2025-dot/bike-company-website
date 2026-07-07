from datetime import datetime, timezone

from app.extensions import db


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(32), nullable=False)
    preferred_date = db.Column(db.Date, nullable=False)
    city = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(40), default="Pending", index=True)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="bookings")
    bike = db.relationship("Bike", back_populates="bookings")


class Enquiry(db.Model):
    __tablename__ = "enquiries"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(32))
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(40), default="New", index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Wishlist(db.Model):
    __tablename__ = "wishlist"
    __table_args__ = (db.UniqueConstraint("user_id", "bike_id", name="uq_user_bike_wishlist"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="wishlist_items")
    bike = db.relationship("Bike")


class Offer(db.Model):
    __tablename__ = "offers"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    slug = db.Column(db.String(160), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    discount_percent = db.Column(db.Integer, default=0)
    valid_until = db.Column(db.DateTime, nullable=False)
    banner_image = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(40), default="Reservation Received")
    invoice_number = db.Column(db.String(40), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    bike = db.relationship("Bike")
    user = db.relationship("User")


class ServiceBooking(db.Model):
    __tablename__ = "service_bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(32), nullable=False)
    bike_model = db.Column(db.String(120), nullable=False)
    service_type = db.Column(db.String(80), nullable=False)
    dealer_id = db.Column(db.Integer, db.ForeignKey("dealers.id"))
    service_center_id = db.Column(db.Integer, db.ForeignKey("service_centers.id"))
    mechanic_id = db.Column(db.Integer, db.ForeignKey("mechanics.id"))
    preferred_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(40), default="Pending")
    progress = db.Column(db.Integer, default=0)
    reminder_sent = db.Column(db.Boolean, default=False)
    report_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    dealer = db.relationship("Dealer")
    service_center = db.relationship("ServiceCenter")
    mechanic = db.relationship("Mechanic")
