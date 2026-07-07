from datetime import datetime, timezone

from app.extensions import db


class CustomerAddress(db.Model):
    __tablename__ = "customer_addresses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    label = db.Column(db.String(80), nullable=False)
    line1 = db.Column(db.String(180), nullable=False)
    line2 = db.Column(db.String(180))
    city = db.Column(db.String(80), nullable=False, index=True)
    state = db.Column(db.String(80), nullable=False)
    postal_code = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(80), default="India")
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class RecentlyViewedBike(db.Model):
    __tablename__ = "recently_viewed_bikes"
    __table_args__ = (db.UniqueConstraint("user_id", "bike_id", name="uq_recently_viewed_user_bike"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False, index=True)
    viewed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = db.relationship("User")
    bike = db.relationship("Bike")


class SavedSearch(db.Model):
    __tablename__ = "saved_searches"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    query_string = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class CustomerNotification(db.Model):
    __tablename__ = "customer_notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    message = db.Column(db.Text, nullable=False)
    channel = db.Column(db.String(40), default="in_app", index=True)
    read_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class LoyaltyMembership(db.Model):
    __tablename__ = "loyalty_memberships"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    tier = db.Column(db.String(40), default="Silver", index=True)
    points_balance = db.Column(db.Integer, default=0)
    lifetime_points = db.Column(db.Integer, default=0)
    joined_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class RewardLedger(db.Model):
    __tablename__ = "reward_ledger"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    points = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(180), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class Referral(db.Model):
    __tablename__ = "referrals"

    id = db.Column(db.Integer, primary_key=True)
    referrer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    referred_email = db.Column(db.String(255), nullable=False, index=True)
    status = db.Column(db.String(40), default="Invited", index=True)
    reward_points = db.Column(db.Integer, default=500)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    referrer = db.relationship("User")


class BikeConfiguration(db.Model):
    __tablename__ = "bike_configurations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False, index=True)
    color = db.Column(db.String(80), nullable=False)
    wheels = db.Column(db.String(80), nullable=False)
    seat = db.Column(db.String(80), nullable=False)
    accessories = db.Column(db.String(255), default="")
    exhaust = db.Column(db.String(80), nullable=False)
    graphics = db.Column(db.String(80), nullable=False)
    engine_variant = db.Column(db.String(80), nullable=False)
    total_price = db.Column(db.Integer, nullable=False)
    share_token = db.Column(db.String(32), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    bike = db.relationship("Bike")


class ServiceCenter(db.Model):
    __tablename__ = "service_centers"

    id = db.Column(db.Integer, primary_key=True)
    dealer_id = db.Column(db.Integer, db.ForeignKey("dealers.id"), index=True)
    name = db.Column(db.String(140), nullable=False)
    city = db.Column(db.String(80), nullable=False, index=True)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(32), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    active = db.Column(db.Boolean, default=True, index=True)

    dealer = db.relationship("Dealer")


class Mechanic(db.Model):
    __tablename__ = "mechanics"

    id = db.Column(db.Integer, primary_key=True)
    service_center_id = db.Column(db.Integer, db.ForeignKey("service_centers.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    specialization = db.Column(db.String(120), nullable=False)
    rating = db.Column(db.Float, default=4.5)
    active = db.Column(db.Boolean, default=True, index=True)

    service_center = db.relationship("ServiceCenter")


class ServiceHistory(db.Model):
    __tablename__ = "service_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    bike_model = db.Column(db.String(120), nullable=False)
    odometer_km = db.Column(db.Integer, nullable=False)
    work_summary = db.Column(db.Text, nullable=False)
    cost = db.Column(db.Integer, default=0)
    serviced_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class Warranty(db.Model):
    __tablename__ = "warranties"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    bike_model = db.Column(db.String(120), nullable=False)
    warranty_number = db.Column(db.String(80), unique=True, nullable=False)
    starts_at = db.Column(db.Date, nullable=False)
    ends_at = db.Column(db.Date, nullable=False)
    extended = db.Column(db.Boolean, default=False)

    user = db.relationship("User")


class AccessoryProduct(db.Model):
    __tablename__ = "accessory_products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, index=True)
    sku = db.Column(db.String(60), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False, index=True)
    stock = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True, index=True)


class CartItem(db.Model):
    __tablename__ = "cart_items"
    __table_args__ = (db.UniqueConstraint("user_id", "product_id", name="uq_cart_user_product"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("accessory_products.id"), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    product = db.relationship("AccessoryProduct")


class Coupon(db.Model):
    __tablename__ = "coupons"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    description = db.Column(db.String(180), nullable=False)
    discount_percent = db.Column(db.Integer, default=0)
    active = db.Column(db.Boolean, default=True)
    valid_until = db.Column(db.DateTime, nullable=False)


class GiftCard(db.Model):
    __tablename__ = "gift_cards"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    balance = db.Column(db.Integer, nullable=False)
    purchaser_email = db.Column(db.String(255), nullable=False)
    recipient_email = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)


class EcommerceOrder(db.Model):
    __tablename__ = "ecommerce_orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    invoice_number = db.Column(db.String(60), unique=True, nullable=False)
    subtotal = db.Column(db.Integer, nullable=False)
    discount = db.Column(db.Integer, default=0)
    total = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(40), default="Placed", index=True)
    tracking_number = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    items = db.relationship("EcommerceOrderItem", back_populates="order", cascade="all, delete-orphan")


class EcommerceOrderItem(db.Model):
    __tablename__ = "ecommerce_order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("ecommerce_orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("accessory_products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Integer, nullable=False)

    order = db.relationship("EcommerceOrder", back_populates="items")
    product = db.relationship("AccessoryProduct")


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), index=True)
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.String(20), default="neutral", index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")
    bike = db.relationship("Bike")


class FAQ(db.Model):
    __tablename__ = "faqs"

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(255), nullable=False, index=True)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(80), default="General", index=True)
    generated = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True, index=True)


class Lead(db.Model):
    __tablename__ = "leads"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    phone = db.Column(db.String(32))
    source = db.Column(db.String(80), default="Website", index=True)
    budget = db.Column(db.Integer, default=0)
    preferred_bike = db.Column(db.String(140))
    score = db.Column(db.Integer, default=0, index=True)
    interest = db.Column(db.String(40), default="Warm", index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Dealer(db.Model):
    __tablename__ = "dealers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    city = db.Column(db.String(80), nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    phone = db.Column(db.String(32), nullable=False)
    rating = db.Column(db.Float, default=4.5)
    active = db.Column(db.Boolean, default=True, index=True)


class DealerInventory(db.Model):
    __tablename__ = "dealer_inventory"
    __table_args__ = (db.UniqueConstraint("dealer_id", "bike_id", name="uq_dealer_bike_inventory"),)

    id = db.Column(db.Integer, primary_key=True)
    dealer_id = db.Column(db.Integer, db.ForeignKey("dealers.id"), nullable=False, index=True)
    bike_id = db.Column(db.Integer, db.ForeignKey("bikes.id"), nullable=False, index=True)
    quantity = db.Column(db.Integer, default=0)
    reserved = db.Column(db.Integer, default=0)

    dealer = db.relationship("Dealer")
    bike = db.relationship("Bike")


class SupportTicket(db.Model):
    __tablename__ = "support_tickets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    subject = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(40), default="Open", index=True)
    priority = db.Column(db.String(40), default="Normal", index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), index=True)
    action = db.Column(db.String(120), nullable=False, index=True)
    entity = db.Column(db.String(120), nullable=False)
    ip_address = db.Column(db.String(64))
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = db.relationship("User")


class MarketingCampaign(db.Model):
    __tablename__ = "marketing_campaigns"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    channel = db.Column(db.String(40), nullable=False, index=True)
    audience = db.Column(db.String(120), nullable=False)
    budget = db.Column(db.Integer, default=0)
    impressions = db.Column(db.Integer, default=0)
    clicks = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    active = db.Column(db.Boolean, default=True)
