# Velocity Bikes

Velocity Bikes is a premium motorcycle dealership website built with Flask. It includes a public product catalog, bike detail pages, offers, finance calculators, recommendations, customer login, admin management screens, seeded demo content, and production-ready deployment assets.

## Features

- Responsive marketing and catalog pages for premium motorcycles
- Product search, filters, comparisons, gallery, offers, blog, and dealer locator
- EMI, insurance, and trade-in calculators
- Customer registration, login, dashboard, profile, and booking flows
- Admin dashboard for bikes, bookings, enquiries, users, ads, content, and blog posts
- Seeded demo database with an administrator account
- Health check endpoint at `/health`
- AI smart search, FAQ chatbot, recommendation, popularity, lead scoring, review sentiment, and review summarization
- Customer portal with profile photo, addresses, notifications, saved searches, recently viewed bikes, loyalty, referrals, service history, warranty, invoices, and support tickets
- Bike configurator with color, wheels, seat, exhaust, graphics, accessories, engine variant, live pricing, save, and share
- Accessories ecommerce store with cart, coupons, checkout, order records, and invoices
- Service center booking with dealer/service center/mechanic selection, progress tracking, reports, maintenance history, and digital warranty records
- Multi-dealer inventory, dealer summaries, GPS distance calculation, and nearby service center locator
- Admin analytics with revenue, orders, bookings, service bookings, leads, dealer counts, conversion metrics, campaign performance, and report downloads
- REST API with JWT authentication and OpenAPI metadata
- Docker, Docker Compose, Gunicorn, and Render deployment configuration
- GitHub Actions workflow for formatting, tests, Docker build, and Render deploy hook

## Technologies

- Python 3.12
- Flask 3
- Jinja2
- SQLAlchemy and Flask-SQLAlchemy
- Flask-Login, Flask-WTF, Flask-Mail, Flask-Limiter
- SQLite for local development
- PostgreSQL for production
- Gunicorn
- Docker and Docker Compose
- Pytest
- Black
- PyJWT
- GitHub Actions

## Installation

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
flask --app run.py init-db
flask --app run.py run
```

Open:

```text
http://127.0.0.1:5000
```

Default seeded admin:

```text
Login URL: http://127.0.0.1:5000/auth/login
Email: ahamedbikesgmail.com
Password: ahmed@123
```

## Environment Variables

Local development uses `.env`. Production should use managed environment variables from the hosting platform.

Important variables:

```text
FLASK_CONFIG=production
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=postgresql://user:password@host:5432/database
TRUST_PROXY_HEADERS=true
PREFERRED_URL_SCHEME=https
RATELIMIT_STORAGE_URI=memory://
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=replace-with-a-strong-password
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=hello@example.com
MAIL_PASSWORD=replace-with-mail-password
MAIL_DEFAULT_SENDER=Velocity Bikes <hello@example.com>
```

Use `.env.production.example` as the production template.

## Folder Structure

```text
.
├── app/
│   ├── models/              # SQLAlchemy models
│   ├── routes/              # Flask blueprints
│   ├── services/            # Business logic and calculators
│   ├── static/              # CSS, JavaScript, uploads
│   ├── templates/           # Jinja2 templates
│   ├── utils/               # SEO and image helpers
│   ├── __init__.py          # App factory and CLI commands
│   └── seed.py              # Demo data seeding
├── config/
│   └── settings.py          # Development, testing, production config
├── migrations/              # Placeholder for future migrations
├── tests/                   # Pytest suite
├── Dockerfile
├── docker-compose.yml
├── gunicorn.conf.py
├── render.yaml
├── Procfile
├── requirements.txt
├── run.py
└── wsgi.py
```

## Testing and Formatting

```powershell
.\.venv\Scripts\Activate.ps1
black --check .
pytest
```

## Enterprise Modules

Key routes:

```text
/ai-assistant
/configurator/<bike_id>
/store
/cart
/service
/nearby
/portal
/support
/admin/reports/sales.csv
/admin/reports/bookings.pdf
```

Key API endpoints:

```text
POST /api/v1/auth/token
GET  /api/v1/openapi.json
GET  /api/v1/search?q=...
POST /api/v1/recommendations
GET  /api/v1/popular-bikes
POST /api/v1/chatbot
POST /api/v1/lead-score
GET  /api/v1/reviews/summary
POST /api/v1/reviews/sentiment
GET  /api/v1/finance
GET  /api/v1/inventory
GET  /api/v1/dealer/summary
GET  /api/v1/customer/me
GET  /api/v1/analytics
```

External integrations such as payment gateways, SMS, WhatsApp, push notifications, live chat vendors, production maps, email delivery, Redis, monitoring, and backup storage require real provider credentials before they can send messages, charge cards, or run managed production jobs.

To format the code:

```powershell
black .
```

## Docker

Run the app with PostgreSQL:

```powershell
Copy-Item .env.production.example .env
docker compose up --build
```

Open:

```text
http://127.0.0.1:8000
```

The web service runs:

```text
flask --app run.py bootstrap-db && gunicorn --config gunicorn.conf.py wsgi:app
```

`bootstrap-db` creates tables and seeds demo data only when the database is empty.

## Deployment

This repository is configured for Render as the first-choice deployment target.

1. Push this repository to GitHub.
2. In Render, create a new Blueprint from the repository.
3. Render reads `render.yaml`, creates a web service and PostgreSQL database, and injects `DATABASE_URL`.
4. Add the required sync-disabled environment variables in Render:
   - `ADMIN_EMAIL`
   - `ADMIN_PASSWORD`
   - `MAIL_SERVER`
   - `MAIL_PORT`
   - `MAIL_USE_TLS`
   - `MAIL_USERNAME`
   - `MAIL_PASSWORD`
   - `MAIL_DEFAULT_SENDER`

For higher traffic production deployments, set `RATELIMIT_STORAGE_URI` to a shared backend such as Redis.
5. Confirm the service health check passes at `/health`.

HTTPS is handled by Render automatically. Static files are served by Flask from `app/static`.

## CI/CD

GitHub Actions workflow: `.github/workflows/ci-cd.yml`

It runs on pushes and pull requests to `main`:

- Installs dependencies
- Checks formatting with Black
- Runs Pytest
- Builds the Docker image
- Triggers a Render deployment after pushes to `main`

To enable automatic deployment, create a Render deploy hook and save it as this GitHub repository secret:

```text
RENDER_DEPLOY_HOOK_URL
```
