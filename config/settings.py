from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def sqlite_database_path():
    explicit_path = os.getenv("SQLITE_DATABASE_PATH")
    storage_dir = os.getenv("SQLITE_DATABASE_DIR") or os.getenv("RENDER_DISK_PATH")
    filename = os.getenv("SQLITE_DATABASE_NAME", "velocity_bikes.db")

    if explicit_path:
        path = Path(explicit_path)
    elif storage_dir:
        path = Path(storage_dir) / filename
    else:
        path = BASE_DIR / "instance" / filename

    if not path.is_absolute():
        path = BASE_DIR / path

    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def sqlite_uri(path):
    return f"sqlite:///{path.as_posix()}"


def normalize_sqlite_url(url):
    if url == "sqlite:///:memory:":
        return url
    if not url.startswith("sqlite:///"):
        return url

    raw_path = url.replace("sqlite:///", "", 1)
    path = Path(raw_path)
    if not path.is_absolute():
        path = BASE_DIR / path

    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite_uri(path)


def database_url():
    url = os.getenv("DATABASE_URL")
    if url and url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    if url:
        return normalize_sqlite_url(url)
    return sqlite_uri(sqlite_database_path())


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    AUTO_BOOTSTRAP_DATABASE = os.getenv("AUTO_BOOTSTRAP_DATABASE", "true").lower() == "true"
    WTF_CSRF_TIME_LIMIT = None
    REMEMBER_COOKIE_HTTPONLY = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PREFERRED_URL_SCHEME = os.getenv("PREFERRED_URL_SCHEME", "http")
    TRUST_PROXY_HEADERS = os.getenv("TRUST_PROXY_HEADERS", "false").lower() == "true"
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    UPLOAD_FOLDER = BASE_DIR / "app" / "static" / "uploads"
    MAIL_SERVER = os.getenv("MAIL_SERVER", "localhost")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "25"))
    MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "false").lower() == "true"
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "proinfinum Bikes <no-reply@proinfinumbikes.com>")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "ahamedbikesgmail.com")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "ahmed@123")
    LANGUAGES = {"en": "English", "hi": "Hindi", "es": "Spanish"}


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"
    TRUST_PROXY_HEADERS = True


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
