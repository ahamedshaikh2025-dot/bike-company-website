from datetime import date

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    DateField,
    EmailField,
    FloatField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional


class LoginForm(FlaskForm):
    email = StringField("Login ID", validators=[DataRequired(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    remember = BooleanField("Remember me")
    submit = SubmitField("Sign in")


class RegisterForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    email = EmailField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[Optional(), Length(max=32)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create account")


class ForgotPasswordForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired(), Email()])
    submit = SubmitField("Send reset link")


class BikeForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=140)])
    brand = StringField("Brand", validators=[DataRequired(), Length(max=100)])
    category = StringField("Category", validators=[DataRequired(), Length(max=80)])
    summary = StringField("Summary", validators=[DataRequired(), Length(max=255)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=20)])
    price = IntegerField("Price", validators=[DataRequired(), NumberRange(min=1)])
    discount_percent = IntegerField("Discount %", validators=[Optional(), NumberRange(min=0, max=90)])
    mileage = FloatField("Mileage", validators=[DataRequired(), NumberRange(min=1)])
    engine_cc = IntegerField("Engine CC", validators=[DataRequired(), NumberRange(min=50)])
    top_speed = IntegerField("Top Speed", validators=[DataRequired(), NumberRange(min=40)])
    fuel_type = SelectField(
        "Fuel Type",
        choices=[("Petrol", "Petrol"), ("Electric", "Electric"), ("Hybrid", "Hybrid")],
    )
    transmission = SelectField(
        "Transmission",
        choices=[("6-speed manual", "6-speed manual"), ("Automatic", "Automatic"), ("Quickshifter", "Quickshifter")],
    )
    abs_type = SelectField(
        "ABS",
        choices=[
            ("Dual Channel", "Dual Channel"),
            ("Cornering ABS", "Cornering ABS"),
            ("Single Channel", "Single Channel"),
        ],
    )
    weight_kg = IntegerField("Weight KG", validators=[DataRequired(), NumberRange(min=50)])
    colors = StringField("Colors", validators=[DataRequired(), Length(max=255)])
    availability = SelectField(
        "Availability", choices=[("In Stock", "In Stock"), ("Pre Booking", "Pre Booking"), ("Sold Out", "Sold Out")]
    )
    stock = IntegerField("Stock", validators=[Optional(), NumberRange(min=0)])
    hero_image = StringField("Hero Image URL", validators=[Optional(), Length(max=255)])
    image_file = FileField("Upload Image", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"])])
    brochure_url = StringField("Brochure URL", validators=[Optional(), Length(max=255)])
    is_featured = BooleanField("Featured")
    is_latest = BooleanField("Latest")
    submit = SubmitField("Save bike")


class SearchForm(FlaskForm):
    q = StringField("Bike name")
    brand = StringField("Brand")
    min_price = IntegerField("Min price", validators=[Optional(), NumberRange(min=0)])
    max_price = IntegerField("Max price", validators=[Optional(), NumberRange(min=0)])
    mileage = FloatField("Minimum mileage", validators=[Optional(), NumberRange(min=0)])
    engine = IntegerField("Minimum engine", validators=[Optional(), NumberRange(min=0)])
    fuel_type = SelectField(
        "Fuel", choices=[("", "Any"), ("Petrol", "Petrol"), ("Electric", "Electric"), ("Hybrid", "Hybrid")]
    )
    color = StringField("Color")
    transmission = StringField("Transmission")
    availability = SelectField(
        "Availability",
        choices=[("", "Any"), ("In Stock", "In Stock"), ("Pre Booking", "Pre Booking"), ("Sold Out", "Sold Out")],
    )
    submit = SubmitField("Search")


class BookingForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    email = EmailField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[DataRequired(), Length(max=32)])
    preferred_date = DateField("Preferred Date", validators=[DataRequired()], default=date.today)
    city = StringField("City", validators=[DataRequired(), Length(max=80)])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Book test ride")


class ContactForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    email = EmailField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[Optional(), Length(max=32)])
    subject = StringField("Subject", validators=[DataRequired(), Length(max=180)])
    message = TextAreaField("Message", validators=[DataRequired(), Length(min=10, max=1500)])
    submit = SubmitField("Send message")


class BlogPostForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=180)])
    excerpt = StringField("Excerpt", validators=[DataRequired(), Length(max=255)])
    body = TextAreaField("Body", validators=[DataRequired(), Length(min=50)])
    category = StringField("Category", validators=[DataRequired(), Length(max=80)])
    tags = StringField("Tags", validators=[Optional(), Length(max=255)])
    featured_image = StringField("Featured Image URL", validators=[DataRequired(), Length(max=255)])
    meta_title = StringField("Meta Title", validators=[Optional(), Length(max=180)])
    meta_description = StringField("Meta Description", validators=[Optional(), Length(max=255)])
    published = BooleanField("Published", default=True)
    submit = SubmitField("Publish")


class AdvertisementForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=140)])
    subtitle = StringField("Subtitle", validators=[DataRequired(), Length(max=220)])
    media_url = StringField("Media URL", validators=[DataRequired(), Length(max=255)])
    media_type = SelectField("Media Type", choices=[("image", "Image"), ("video", "Video")])
    cta_label = StringField("CTA Label", validators=[DataRequired(), Length(max=60)])
    cta_url = StringField("CTA URL", validators=[DataRequired(), Length(max=255)])
    priority = IntegerField("Priority", validators=[Optional()])
    active = BooleanField("Active", default=True)
    submit = SubmitField("Save advertisement")


class ProfileForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Phone", validators=[Optional(), Length(max=32)])
    address = StringField("Address", validators=[Optional(), Length(max=255)])
    city = StringField("City", validators=[Optional(), Length(max=80)])
    preferred_language = SelectField("Language", choices=[("en", "English"), ("hi", "Hindi"), ("es", "Spanish")])
    submit = SubmitField("Update profile")


class RecommendationForm(FlaskForm):
    budget = IntegerField("Budget", validators=[Optional(), NumberRange(min=0)])
    riding_style = SelectField(
        "Riding Style", choices=[("sport", "Sport"), ("touring", "Touring"), ("commute", "Commute")]
    )
    city_use = BooleanField("Mostly city riding")
    submit = SubmitField("Recommend bikes")
