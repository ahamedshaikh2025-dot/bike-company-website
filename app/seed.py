from datetime import datetime, timedelta, timezone

from app.extensions import db
from app.models import (
    AccessoryProduct,
    Advertisement,
    Bike,
    BikeImage,
    BlogPost,
    Branch,
    Category,
    Coupon,
    Dealer,
    DealerInventory,
    FAQ,
    GalleryImage,
    Lead,
    LoyaltyMembership,
    MarketingCampaign,
    Mechanic,
    Offer,
    Review,
    ServiceCenter,
    ServiceHistory,
    Testimonial,
    User,
    Warranty,
)
from app.services.ai_engine import sentiment_score
from app.utils.seo import slugify

IMG = "https://images.unsplash.com"


def seed_database(app):
    categories = [
        Category(name="Super Sport", slug="super-sport", description="Track-bred performance machines."),
        Category(name="Adventure", slug="adventure", description="Long range motorcycles for any road."),
        Category(name="Cruiser", slug="cruiser", description="Relaxed torque-rich luxury motorcycles."),
        Category(name="Street", slug="street", description="Urban performance with everyday usability."),
        Category(name="Electric", slug="electric", description="Instant torque and silent future mobility."),
    ]
    db.session.add_all(categories)
    db.session.flush()
    category_map = {category.name: category for category in categories}

    bikes = [
        {
            "name": "proinfinum VXR 1200",
            "brand": "proinfinum",
            "category": "Super Sport",
            "summary": "A carbon-detailed superbike built for surgical acceleration.",
            "description": "The VXR 1200 combines a high-compression inline engine, aero winglets, cornering ABS, traction strategy, and race-tuned suspension for riders who want precision at speed.",
            "price": 2199000,
            "discount_percent": 4,
            "mileage": 18,
            "engine_cc": 1198,
            "top_speed": 305,
            "fuel_type": "Petrol",
            "transmission": "Quickshifter",
            "abs_type": "Cornering ABS",
            "weight_kg": 198,
            "colors": "Crimson Red, Graphite Black, Pearl White",
            "availability": "In Stock",
            "stock": 9,
            "hero_image": f"{IMG}/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=1400&q=85",
            "is_featured": True,
            "is_latest": True,
        },
        {
            "name": "proinfinum Terra 900X",
            "brand": "proinfinum",
            "category": "Adventure",
            "summary": "Premium adventure engineering with long-range comfort.",
            "description": "Terra 900X brings semi-active suspension, aluminum pannier mounts, spoke wheels, cruise control, and protective geometry for continent-scale journeys.",
            "price": 1599000,
            "discount_percent": 7,
            "mileage": 24,
            "engine_cc": 895,
            "top_speed": 218,
            "fuel_type": "Petrol",
            "transmission": "6-speed manual",
            "abs_type": "Dual Channel",
            "weight_kg": 224,
            "colors": "Desert Silver, Alpine White, Carbon Black",
            "availability": "Pre Booking",
            "stock": 18,
            "hero_image": f"{IMG}/photo-1568772585407-9361f9bf3a87?auto=format&fit=crop&w=1400&q=85",
            "is_featured": True,
            "is_latest": True,
        },
        {
            "name": "proinfinum Ronin 650",
            "brand": "proinfinum",
            "category": "Cruiser",
            "summary": "Low-slung luxury with modern electronics and classic muscle.",
            "description": "Ronin 650 is made for calm authority, pairing a smooth parallel-twin engine with deep seating, LED lighting, dual-channel ABS, and touring-ready torque.",
            "price": 849000,
            "discount_percent": 5,
            "mileage": 27,
            "engine_cc": 648,
            "top_speed": 178,
            "fuel_type": "Petrol",
            "transmission": "6-speed manual",
            "abs_type": "Dual Channel",
            "weight_kg": 211,
            "colors": "Midnight Black, Imperial Red, Chrome Silver",
            "availability": "In Stock",
            "stock": 21,
            "hero_image": f"{IMG}/photo-1609630875171-b1321377ee65?auto=format&fit=crop&w=1400&q=85",
            "is_featured": True,
            "is_latest": False,
        },
        {
            "name": "proinfinum Pulse 450",
            "brand": "proinfinum",
            "category": "Street",
            "summary": "Lean, sharp, and built for city-to-canyon weekends.",
            "description": "Pulse 450 keeps weight low, steering quick, and electronics smart with ride modes, slipper clutch, TFT navigation, and aggressive street ergonomics.",
            "price": 489000,
            "discount_percent": 8,
            "mileage": 32,
            "engine_cc": 452,
            "top_speed": 172,
            "fuel_type": "Petrol",
            "transmission": "6-speed manual",
            "abs_type": "Dual Channel",
            "weight_kg": 176,
            "colors": "Laser Red, Storm Grey, Neon Lime",
            "availability": "In Stock",
            "stock": 34,
            "hero_image": f"{IMG}/photo-1615172282427-9a57ef2d142e?auto=format&fit=crop&w=1400&q=85",
            "is_featured": False,
            "is_latest": True,
        },
        {
            "name": "proinfinum Eon GT",
            "brand": "proinfinum Electric",
            "category": "Electric",
            "summary": "A premium electric performance bike with instant torque.",
            "description": "Eon GT uses a high-density battery pack, regenerative braking, connected diagnostics, and a silent belt drive for clean performance and urban range.",
            "price": 699000,
            "discount_percent": 3,
            "mileage": 160,
            "engine_cc": 0,
            "top_speed": 165,
            "fuel_type": "Electric",
            "transmission": "Automatic",
            "abs_type": "Dual Channel",
            "weight_kg": 188,
            "colors": "Arctic White, Electric Blue, Matte Black",
            "availability": "Pre Booking",
            "stock": 12,
            "hero_image": f"{IMG}/photo-1611241443322-78b19e9d73b4?auto=format&fit=crop&w=1400&q=85",
            "is_featured": True,
            "is_latest": True,
        },
    ]

    for item in bikes:
        data = item.copy()
        category_name = data.pop("category")
        bike = Bike(
            slug=slugify(data["name"]),
            category=category_map[category_name],
            brochure_url="/brochure/sample",
            **data,
        )
        db.session.add(bike)
        db.session.flush()
        db.session.add_all(
            [
                BikeImage(bike_id=bike.id, image_url=bike.hero_image, alt_text=f"{bike.name} side profile"),
                BikeImage(
                    bike_id=bike.id,
                    image_url=f"{IMG}/photo-1542362567-b07e54358753?auto=format&fit=crop&w=1200&q=85",
                    alt_text=f"{bike.name} detail shot",
                ),
            ]
        )

    db.session.add_all(
        [
            Advertisement(
                title="Monsoon Torque Festival",
                subtitle="Flash benefits up to 8% on select performance motorcycles.",
                media_url=f"{IMG}/photo-1558980394-4c7c9299fe96?auto=format&fit=crop&w=1600&q=85",
                cta_label="Claim Offer",
                cta_url="/offers",
                priority=3,
            ),
            Advertisement(
                title="VXR 1200 Track Night",
                subtitle="Book a test ride and unlock an invite-only circuit experience.",
                media_url=f"{IMG}/photo-1515777315835-281b94c9589f?auto=format&fit=crop&w=1600&q=85",
                cta_label="Book Test Ride",
                cta_url="/products/velocity-vxr-1200",
                priority=2,
            ),
        ]
    )

    db.session.add_all(
        [
            Offer(
                title="Limited Time Launch Finance",
                slug="limited-time-launch-finance",
                description="Low EMI plans with priority delivery for latest proinfinum models.",
                discount_percent=6,
                valid_until=datetime.now(timezone.utc) + timedelta(days=21),
                banner_image=f"{IMG}/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1400&q=85",
            ),
            Offer(
                title="Festival Gear Bundle",
                slug="festival-gear-bundle",
                description="Complimentary riding jacket and helmet upgrade on premium variants.",
                discount_percent=4,
                valid_until=datetime.now(timezone.utc) + timedelta(days=12),
                banner_image=f"{IMG}/photo-1565339119519-c9eaa1918f75?auto=format&fit=crop&w=1400&q=85",
            ),
        ]
    )

    db.session.add_all(
        [
            BlogPost(
                title="How to Choose Your First Premium Motorcycle",
                slug="choose-first-premium-motorcycle",
                excerpt="A practical guide to performance, comfort, safety tech, and ownership costs.",
                body="Choosing a premium motorcycle starts with the kind of riding you actually do. Balance engine character, heat management, seat height, service access, insurance, finance, and safety features before chasing peak numbers.",
                category="Buying Guide",
                tags="premium,buying,finance,safety",
                featured_image=f"{IMG}/photo-1529675603051-4f9dd25c318e?auto=format&fit=crop&w=1200&q=85",
                meta_title="Premium Motorcycle Buying Guide",
                meta_description="Learn how to choose a premium motorcycle by comparing performance, comfort, safety, and ownership cost.",
            ),
            BlogPost(
                title="Electric Performance Bikes Are Ready for the City",
                slug="electric-performance-bikes-city",
                excerpt="Instant torque, low maintenance, and connected software are changing urban riding.",
                body="Modern electric motorcycles offer sharp throttle response, regenerative braking, reduced maintenance, and over-the-air diagnostics. For city riders, that means performance without daily complexity.",
                category="Electric",
                tags="electric,city,technology",
                featured_image=f"{IMG}/photo-1611241443322-78b19e9d73b4?auto=format&fit=crop&w=1200&q=85",
                meta_title="Electric Performance Bikes for City Riders",
                meta_description="Why electric motorcycles now make sense for premium city commuting.",
            ),
        ]
    )

    db.session.add_all(
        [
            GalleryImage(
                title="Flagship Showroom",
                image_url=f"{IMG}/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=900&q=85",
                alt_text="Premium proinfinum Bikes showroom",
                category="Showroom",
            ),
            GalleryImage(
                title="Track Delivery",
                image_url=f"{IMG}/photo-1508357941501-0924cf312bbd?auto=format&fit=crop&w=900&q=85",
                alt_text="Motorcycle on track delivery event",
                category="Events",
            ),
            GalleryImage(
                title="Workshop Bay",
                image_url=f"{IMG}/photo-1487754180451-c456f719a1fc?auto=format&fit=crop&w=900&q=85",
                alt_text="Service workshop bay",
                category="Service",
            ),
        ]
    )

    db.session.add_all(
        [
            Testimonial(
                name="Aarav Mehta",
                city="Mumbai",
                rating=5,
                quote="The delivery lounge, documentation, and first service experience felt genuinely premium.",
            ),
            Testimonial(
                name="Riya Shah",
                city="Bengaluru",
                rating=5,
                quote="The Terra 900X recommendation was perfect for touring. Transparent finance made the buying decision easy.",
            ),
            Testimonial(
                name="Kabir Khan",
                city="Delhi",
                rating=4,
                quote="Fast test ride scheduling and a very knowledgeable product specialist.",
            ),
        ]
    )

    db.session.add_all(
        [
            Branch(
                name="proinfinum Mumbai",
                city="Mumbai",
                address="BKC Performance Avenue, Bandra East",
                phone="+91 90000 11111",
                email="mumbai@proinfinumbikes.com",
                latitude=19.0596,
                longitude=72.8656,
                office_hours="10:00 AM - 8:00 PM",
            ),
            Branch(
                name="proinfinum Bengaluru",
                city="Bengaluru",
                address="Lavelle Road Premium Moto Hub",
                phone="+91 90000 22222",
                email="bengaluru@proinfinumbikes.com",
                latitude=12.9716,
                longitude=77.5946,
                office_hours="10:00 AM - 8:00 PM",
            ),
        ]
    )

    dealers = [
        Dealer(
            name="Velocity Mumbai Dealer",
            city="Mumbai",
            email="dealer.mumbai@velocitybikes.com",
            phone="+91 90000 33333",
            rating=4.7,
        ),
        Dealer(
            name="Velocity Bengaluru Dealer",
            city="Bengaluru",
            email="dealer.bengaluru@velocitybikes.com",
            phone="+91 90000 44444",
            rating=4.6,
        ),
    ]
    db.session.add_all(dealers)
    db.session.flush()

    for dealer in dealers:
        for bike in Bike.query.limit(5).all():
            db.session.add(DealerInventory(dealer=dealer, bike=bike, quantity=8, reserved=1))

    service_centers = [
        ServiceCenter(
            dealer=dealers[0],
            name="Velocity Mumbai Service Hub",
            city="Mumbai",
            address="BKC Performance Avenue, Workshop Wing",
            phone="+91 90000 55555",
            latitude=19.0596,
            longitude=72.8656,
        ),
        ServiceCenter(
            dealer=dealers[1],
            name="Velocity Bengaluru Service Hub",
            city="Bengaluru",
            address="Lavelle Road Moto Service Bay",
            phone="+91 90000 66666",
            latitude=12.9716,
            longitude=77.5946,
        ),
    ]
    db.session.add_all(service_centers)
    db.session.flush()
    db.session.add_all(
        [
            Mechanic(
                service_center=service_centers[0],
                name="Sameer Rao",
                specialization="Super Sport Diagnostics",
                rating=4.8,
            ),
            Mechanic(
                service_center=service_centers[0], name="Imran Shaikh", specialization="Cruiser and Touring", rating=4.6
            ),
            Mechanic(
                service_center=service_centers[1], name="Nikhil Iyer", specialization="Electric Drivetrain", rating=4.9
            ),
        ]
    )

    products = [
        ("Apex Carbon Helmet", "Helmets", "HEL-APEX", 18900),
        ("Monsoon Touring Jacket", "Jackets", "JKT-MONSOON", 14900),
        ("Track Grip Gloves", "Gloves", "GLV-TRACK", 5900),
        ("Velocity Riding Boots", "Riding Boots", "BOOT-VEL", 12900),
        ("Storm Goggles", "Goggles", "GOG-STORM", 3900),
        ("Premium Bike Cover", "Bike Covers", "COV-PREM", 2900),
        ("Synthetic Performance Oil", "Oils", "OIL-SYN", 1800),
        ("Brake Pad Kit", "Spare Parts", "SP-BRAKE", 4200),
        ("Velocity Logo Hoodie", "Merchandise", "MER-HOOD", 3400),
    ]
    db.session.add_all(
        [
            AccessoryProduct(
                name=name,
                category=category,
                sku=sku,
                description=f"Premium {category.lower()} accessory engineered for Velocity riders.",
                price=price,
                stock=25,
                image_url=f"{IMG}/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=900&q=80",
            )
            for name, category, sku, price in products
        ]
    )

    db.session.add_all(
        [
            Coupon(
                code="FESTIVAL10",
                description="Festival offer on accessories",
                discount_percent=10,
                valid_until=datetime.now(timezone.utc) + timedelta(days=30),
            ),
            Coupon(
                code="RIDER5",
                description="Rider loyalty discount",
                discount_percent=5,
                valid_until=datetime.now(timezone.utc) + timedelta(days=60),
            ),
        ]
    )

    faqs = [
        FAQ(
            question="How do I book a test ride?",
            answer="Create an account, open a bike detail page, and choose Book Test Ride.",
            category="Bookings",
        ),
        FAQ(
            question="Can I finance a premium motorcycle?",
            answer="Yes. Use the finance calculators and our team will verify eligibility before approval.",
            category="Finance",
        ),
        FAQ(
            question="How often should I service my bike?",
            answer="Most Velocity bikes should be inspected every 6 months or 5,000 km, whichever comes first.",
            category="Service",
        ),
        FAQ(
            question="Do accessories include warranty?",
            answer="Genuine accessories include standard warranty support when purchased through Velocity Bikes.",
            category="Accessories",
        ),
    ]
    db.session.add_all(faqs)

    reviews = [
        ("The Terra 900X is smooth, comfortable, and worth it for touring.", 5),
        ("Service was excellent but delivery had a small delay.", 4),
        ("The VXR feels fast and premium with great braking.", 5),
    ]
    first_bike = Bike.query.first()
    for comment, rating in reviews:
        sentiment, _ = sentiment_score(comment)
        db.session.add(Review(bike=first_bike, rating=rating, comment=comment, sentiment=sentiment))

    db.session.add_all(
        [
            Lead(
                name="Neha Sharma",
                email="neha@example.com",
                phone="+91 98888 11111",
                source="AI Finder",
                budget=900000,
                preferred_bike="Pulse 450",
                score=72,
                interest="Warm",
            ),
            Lead(
                name="Vikram Menon",
                email="vikram@example.com",
                phone="+91 98888 22222",
                source="Offer Banner",
                budget=2200000,
                preferred_bike="VXR 1200",
                score=91,
                interest="Hot",
            ),
            MarketingCampaign(
                name="Festival Torque Week",
                channel="Email",
                audience="Premium leads",
                budget=50000,
                impressions=12000,
                clicks=840,
                conversions=96,
            ),
            MarketingCampaign(
                name="Service Reminder Push",
                channel="Push",
                audience="Owners",
                budget=10000,
                impressions=4500,
                clicks=620,
                conversions=180,
            ),
        ]
    )

    admin = User(
        name="proinfinum Admin",
        email=app.config["ADMIN_EMAIL"],
        role="admin",
        phone="+91 90000 00000",
        email_verified=True,
    )
    admin.set_password(app.config["ADMIN_PASSWORD"])
    db.session.add(admin)
    db.session.flush()
    db.session.add(LoyaltyMembership(user=admin, tier="Platinum", points_balance=2500, lifetime_points=2500))
    db.session.add(
        ServiceHistory(
            user=admin,
            bike_model="proinfinum VXR 1200",
            odometer_km=5200,
            work_summary="Periodic inspection, oil replacement, brake check, software diagnostics.",
            cost=12600,
        )
    )
    db.session.add(
        Warranty(
            user=admin,
            bike_model="proinfinum VXR 1200",
            warranty_number="VB-WAR-0001",
            starts_at=datetime.now(timezone.utc).date(),
            ends_at=(datetime.now(timezone.utc) + timedelta(days=730)).date(),
            extended=True,
        )
    )
    db.session.commit()
