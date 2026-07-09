# InquiryIQ
### AI-Based Customer Inquiry Tracking & Admin Dashboard System
Built for **AI-Solutions** (Sunderland, UK) — CET333 Product Development

InquiryIQ is a full-stack web application that lets visitors submit enquiries and
feedback through a public marketing site, while a lightweight, fully local AI engine
automatically categorises, prioritises and sentiment-scores every submission the
instant it arrives. Admins manage everything from a secure, analytics-driven dashboard.

---

## 1. Tech Stack

| Layer        | Technology                                              |
|--------------|-----------------------------------------------------------|
| Frontend     | HTML5, CSS3 (hand-written design system), Vanilla JavaScript |
| Templating   | Jinja2 (Flask)                                           |
| Backend      | Python 3.11+, Flask 3                                    |
| Database     | PostgreSQL, via Flask-SQLAlchemy (SQLAlchemy ORM)         |
| Auth         | Flask-Login + Flask-Bcrypt (bcrypt password hashing)      |
| Forms/CSRF   | Flask-WTF (CSRF tokens on every form + WTForms validation) |
| Rate limiting| Flask-Limiter                                             |
| Charts       | Chart.js (CDN)                                            |
| Icons        | Tabler Icons (CDN)                                        |
| AI engine    | Local, explainable keyword/lexicon classifier (`ai/inquiry_ai.py`) — no external API key required |

## 2. Why a local AI engine, not a hosted LLM?

The coursework needs a **fully working, reproducible prototype** without depending on
a paid API key that markers may not have. `ai/inquiry_ai.py` implements a transparent,
weighted-keyword classifier for:

- **Category** — Sales / Technical Support / Partnership / Recruitment / General
- **Priority** — Low / Medium / High, from urgency + negative-sentiment language
- **Sentiment** — Positive / Neutral / Negative, from a lexicon scorer
- **Chatbot replies** — 15 pre-programmed Q&A pairs with keyword matching + graceful fallback

Every function returns plain values with no external calls, so the whole system runs
offline. The module is written with a documented extension point so a real LLM call
(OpenAI, Gemini, etc.) could replace the internals of `classify_enquiry()` and
`chatbot_reply()` without changing any calling code elsewhere in the app.

## 3. Project Structure

```
inquiryiq/
├── app.py                     # Flask app factory + entry point
├── config.py                  # Environment-driven configuration
├── extensions.py              # Shared Flask extension instances
├── models.py                  # SQLAlchemy models (PostgreSQL)
├── seed.py                    # Demo data seed script
├── requirements.txt
├── .env.example
├── ai/
│   └── inquiry_ai.py           # Local AI classification + chatbot engine
├── blueprints/
│   ├── public/                 # Public site routes + forms
│   ├── auth/                   # Login/logout
│   └── admin/                  # Admin dashboard, CRUD, routes + forms
├── templates/
│   ├── public/                 # Public-facing pages
│   └── admin/                  # Admin console pages (incl. content/ CRUD)
└── static/
    ├── css/                    # style.css (site) + admin.css (console)
    ├── js/                     # chatbot.js, admin.js, site.js
    └── img/ , uploads/         # logo + user-uploaded images
```

## 4. Setup Instructions

### 4.1 Prerequisites
- Python 3.11+
- PostgreSQL 14+ running locally (or a connection string to a remote instance)

### 4.2 Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4.3 Create the PostgreSQL database
```sql
CREATE DATABASE inquiryiq;
CREATE USER inquiryiq_user WITH PASSWORD 'change-me';
GRANT ALL PRIVILEGES ON DATABASE inquiryiq TO inquiryiq_user;
```

### 4.4 Configure environment variables
```bash
cp .env.example .env
# then edit .env: SECRET_KEY, DATABASE_URL
```

### 4.5 Create tables and seed demo data
```bash
python seed.py
```
This drops and recreates all tables, then populates:
- 2 admin accounts (see below)
- 4 services, 3 projects, 3 articles, 4 events, 6 gallery photos
- 6 feedback entries, 8 enquiries (run through the real AI classifier)
- 2 sample chatbot transcripts

### 4.6 Run the app
```bash
python app.py
```
Visit **http://127.0.0.1:5000**

### 4.7 Login credentials (seeded)
| Role         | Username       | Password     |
|--------------|----------------|--------------|
| Master Admin | `master_admin` | `Master@123` |
| Admin        | `admin`        | `Admin@123`  |

Admin console: **http://127.0.0.1:5000/admin/login**

## 5. Mandatory Client Scenario Coverage

| Requirement                                     | Where it lives                             |
|--------------------------------------------------|---------------------------------------------|
| Services offered                                 | `/services`, admin CRUD at `/admin/content/services` |
| Highlights of past solutions (Projects)          | `/projects`, `/admin/content/projects`     |
| Customer feedback with star ratings              | `/feedback`, `/admin/feedback`             |
| Articles promoting the company                   | `/articles`, `/admin/content/articles`     |
| Photo galleries of promotional events            | `/gallery`, `/admin/content/gallery`       |
| Upcoming events                                  | `/events`, `/admin/content/events`         |
| Contact Us form (name, email, phone, company, country, job title, job details) — no login required | `/contact` |
| Password-protected admin area with inquiry metrics + list | `/admin/login`, `/admin/` dashboard, `/admin/enquiries` |

## 6. Security Notes (OWASP-aligned)
- **Passwords:** bcrypt hashing via Flask-Bcrypt (`AdminUser.set_password`/`check_password`)
- **CSRF:** Flask-WTF `CSRFProtect` enforced globally; every form includes a token
- **XSS:** Jinja2 auto-escaping everywhere; the codebase never uses `|safe` on user input
- **SQL/NoSQL injection:** SQLAlchemy ORM with parameterised queries throughout; no raw SQL string interpolation
- **Rate limiting:** login (10/15min), contact (8/hour), feedback (5/hour), chatbot (30/hour)
- **File uploads:** extension allow-list + 5MB max size (`MAX_CONTENT_LENGTH`)
- **Security headers:** `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`
- **Session cookies:** `HttpOnly`, `SameSite=Lax`

## 7. Design System

The UI uses a custom **"Signal Console"** dark theme (deliberately distinct from generic
corporate-blue admin templates): near-black graphite surfaces, an amber/teal "signal"
accent pair, glassmorphism cards, a live radar-sweep hero visual, and a `priority-ring`
component that mirrors an enquiry's AI-assigned urgency across both the public site and
admin tables. Typography pairs **Space Grotesk** (display), **IBM Plex Sans** (body) and
**JetBrains Mono** (data/timestamps/IDs) to reinforce the "tracking system" feel.

## 8. Known Limitations / Future Work
- The AI engine is a transparent local classifier rather than a hosted LLM (documented
  extension point in `ai/inquiry_ai.py` for swapping in a real API).
- No outbound email is sent on enquiry submission (out of scope per assignment brief —
  can be added with Flask-Mail without touching the AI or CRUD logic).
- Pagination is not implemented on admin list views; acceptable at demo data volumes.
