from datetime import datetime, timedelta, timezone

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.extensions import db, limiter
from app.forms import ForgotPasswordForm, LoginForm, RegisterForm
from app.models import AuditLog, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.locked_until and user.locked_until > datetime.now(timezone.utc):
            flash("Account temporarily locked after repeated failed login attempts.", "danger")
            return render_template("auth/login.html", form=form)
        if user and user.check_password(form.password.data):
            user.failed_login_attempts = 0
            user.locked_until = None
            user.last_login_at = datetime.now(timezone.utc)
            db.session.add(
                AuditLog(
                    user=user,
                    action="login_success",
                    entity="User",
                    ip_address=request.remote_addr,
                    details="Password authentication completed.",
                )
            )
            db.session.commit()
            login_user(user, remember=form.remember.data)
            return redirect(request.args.get("next") or url_for("customer.dashboard"))
        if user:
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=15)
            db.session.add(
                AuditLog(
                    user=user,
                    action="login_failed",
                    entity="User",
                    ip_address=request.remote_addr,
                    details="Invalid password.",
                )
            )
            db.session.commit()
        flash("Invalid email or password.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("6 per minute", methods=["POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower()).first()
        if existing:
            flash("An account with this email already exists.", "warning")
            return render_template("auth/register.html", form=form)
        user = User(name=form.name.data, email=form.email.data.lower(), phone=form.phone.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Welcome to proinfinum Bikes.", "success")
        return redirect(url_for("customer.dashboard"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        flash("If the email exists, a secure reset link will be sent.", "info")
        return redirect(url_for("auth.login"))
    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/logout")
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("public.home"))
