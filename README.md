# ClearValue Consulting LLC — Website

A modern, professional website for ClearValue Consulting LLC built with **FastAPI**, **Jinja2 templating**, and **Docker**.

---

## 📋 Overview

**ClearValue** is a financial consulting firm website showcasing:
- Multi-page site (Home, About, Services, Contact)
- Contact form with email notifications
- Responsive design with custom branding
- Production-ready logging and error handling

---

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ (or use Docker)
- Docker & Docker Compose (for containerized deployment)

### Local Development (Without Docker)

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd ClearValue
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your SMTP credentials and business info
   ```

5. **Run the development server**
   ```bash
   uvicorn main:app --reload
   ```
   Visit: `http://localhost:8000`

### Docker (Recommended)

1. **Build and run with Docker Compose**
   ```bash
   docker compose up --build
   ```
   Visit: `http://localhost:8000`

2. **Stop the container**
   ```bash
   docker compose down
   ```

---

## 📁 Project Structure

```
ClearValue/
├── main.py                      # FastAPI app entry point
├── requirements.txt             # Locked dependencies (auto-generated)
├── requirements.in              # Source dependencies (edit this)
├── Dockerfile                   # Docker image definition
├── docker-compose.yml           # Docker Compose config
├── .env.example                 # Environment template (commit this)
├── .env                         # Real secrets (gitignored)
├── .gitignore                   # Git ignore rules
│
├── app/
│   ├── __init__.py
│   ├── core/
│   │   ├── config.py            # Settings from environment variables
│   │   ├── templates.py         # Jinja2 setup
│   │   ├── logging_config.py    # Structured logging
│   │   └── email_service.py     # SMTP contact notifications
│   └── routers/
│       ├── pages.py             # Page routes (Home, About, Services, Contact)
│       └── contact.py           # Contact form API endpoint
│
├── templates/
│   ├── base.html                # Base template (nav, footer, layout)
│   ├── home.html                # Home page
│   ├── about.html               # About page
│   ├── services.html            # Services page
│   ├── contact.html             # Contact form page
│   └── errors/
│       ├── 404.html             # Not found error page
│       └── 500.html             # Server error page
│
└── static/
    ├── css/
    │   └── main.css             # Main stylesheet
    ├── js/
    │   └── main.js              # Frontend logic
    └── images/
        └── favicon.svg          # Site logo
```

---

## ⚙️ Configuration

All configuration is managed via **environment variables** in `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | ClearValue Consulting LLC | App display name |
| `APP_VERSION` | 1.0.0 | Version number |
| `ENVIRONMENT` | development | `development` or `production` |
| `DEBUG` | True | Enable debug mode (disable in production) |
| `PORT` | 8000 | Server port |
| `LOG_LEVEL` | INFO | Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL) |
| `SMTP_USER` | *(required)* | Gmail address for sending contact emails |
| `SMTP_PASSWORD` | *(required)* | Gmail App Password (16 characters) |
| `ADMIN_EMAIL` | clearvalue.info@gmail.com | Where contact forms are sent |
| `BUSINESS_PHONE` | (732) 895.4688 | Phone number shown on site |
| `BUSINESS_EMAIL` | clearvalue.info@gmail.com | Email shown on site |

**To get Gmail App Password:**
1. Enable 2-factor authentication on your Gmail account
2. Go to: https://myaccount.google.com/apppasswords
3. Generate a 16-character app password
4. Paste into `SMTP_PASSWORD` in `.env`

---

## 📚 Features

### Pages
- **Home** — Landing page with call-to-action
- **About** — Team and company information
- **Services** — Offerings (Estate Planning, Retirement Planning, Tax Diversification, etc.)
- **Contact** — Form that emails admin with submission details

### Contact Form
- Collects: Name, Email, Phone, Service Category, Message
- Sends styled HTML email to admin
- Logs submission for debugging
- Graceful fallback if SMTP is unconfigured

### Error Handling
- Custom error pages for 404 (Not Found) and 500 (Server Error)
- Structured logging with request/response timing
- Exception handlers for validation errors

### Logging
- Rotating file logs (10 MB max, 5 backups)
- Request/response timing on all endpoints
- Color-coded console output in development

---

## 🛠️ Dependency Management

This project uses **pip-tools** for reproducible builds:

### Adding a New Package
```bash
# 1. Add to requirements.in
echo "requests" >> requirements.in

# 2. Compile
pip-compile requirements.in

# 3. Install locally
pip-sync requirements.txt
```

### Upgrading a Single Package
```bash
pip-compile --upgrade-package fastapi requirements.in
pip-sync requirements.txt
```

### Upgrading Everything
```bash
pip-compile --upgrade requirements.in
pip-sync requirements.txt
```

**Why two files?**
- `requirements.in` — your direct dependencies (human-readable)
- `requirements.txt` — full lockfile with transitive deps (reproducible, auto-generated)

---

## 🐳 Docker Deployment

### Build
```bash
docker build -t clearvalue-web .
```

### Run
```bash
docker run -p 8000:8000 --env-file .env clearvalue-web
```

### Docker Compose
```bash
docker compose up --build
docker compose down
```

**Volumes:**
- `./logs:/app/logs` — Persist logs on host machine

**Restart Policy:**
- `unless-stopped` — Automatically restart on failure

---

## 🔧 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Home page |
| GET | `/about` | About page |
| GET | `/services` | Services page |
| GET | `/contact` | Contact form page |
| POST | `/api/contact` | Submit contact form |
| GET | `/health` | Health check (Docker/load balancers) |
| GET | `/api/docs` | Swagger API docs (dev only) |

---

## 📝 Logging

Logs are written to `logs/` directory with rotation:
- **Max file size:** 10 MB
- **Backups kept:** 5 files
- **Log level:** Configurable via `LOG_LEVEL`

View logs:
```bash
tail -f logs/app.log
```

---

## 🔒 Security Notes

- **.env is gitignored** — Never commit secrets
- **SMTP credentials** — Use App Passwords, not regular passwords
- **Debug mode** — Disable (`DEBUG=False`) in production
- **HTTPS** — Use a reverse proxy (nginx, CloudFlare) in production
- **CORS** — Currently wide-open; restrict if needed

---

## 📦 Requirements Updates

**When to use `pip-compile`:**
- Adding a new dependency → add to `requirements.in`, then `pip-compile`
- Upgrading one package → `pip-compile --upgrade-package <name> requirements.in`
- Checking for vulnerabilities → `pip-audit` after syncing

**Never manually edit `requirements.txt`** — let pip-compile manage it.

---

## 📄 License

*(Add your license here if needed)*

---

## 👥 Support

For questions or issues, contact:
- **Phone:** (732) 895.4688
- **Email:** clearvalue.info@gmail.com
