"""
Database models for InquiryIQ.

Design notes
------------
- Enquiry is the centre of the system: every public Contact Us
  submission becomes an Enquiry row, which the lightweight AI engine
  (ai/inquiry_ai.py) enriches with category, priority and sentiment
  before the admin ever sees it.
- ChatSession stores full chatbot transcripts as JSONB so admins can
  audit what the AI told a visitor.
- Content models (Service, Project, Article, Event, GalleryItem) back
  the six mandatory public-site sections from the client scenario.
"""
from datetime import datetime
from flask_login import UserMixin
from extensions import db, bcrypt


class AdminUser(db.Model, UserMixin):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="admin")  # 'master' | 'admin'
    is_active_flag = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password_hash = bcrypt.generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password):
        return bcrypt.check_password_hash(self.password_hash, raw_password)

    # Flask-Login integration
    @property
    def is_active(self):
        return self.is_active_flag

    def is_master(self):
        return self.role == "master"


class Enquiry(db.Model):
    """A submission from the public Contact Us form, enriched by the AI engine."""
    __tablename__ = "enquiries"

    STATUS_CHOICES = ["new", "read", "replied", "closed"]
    PRIORITY_CHOICES = ["low", "medium", "high"]
    SENTIMENT_CHOICES = ["positive", "neutral", "negative"]

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(30), default="")
    company = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    job_title = db.Column(db.String(200), nullable=False)
    job_detail = db.Column(db.Text, nullable=False)

    # AI-assigned fields
    category = db.Column(db.String(50), default="General")
    priority = db.Column(db.String(10), default="medium")
    sentiment = db.Column(db.String(10), default="neutral")
    ai_confidence = db.Column(db.Integer, default=0)  # 0-100 heuristic score

    status = db.Column(db.String(10), default="new")
    admin_reply = db.Column(db.Text, default="")
    replied_at = db.Column(db.DateTime, nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Enquiry {self.id} {self.name} {self.status}>"


class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    visitor_name = db.Column(db.String(100), default="Anonymous")
    messages = db.Column(db.JSON, default=list)  # [{role, content, source, ts}]
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Feedback(db.Model):
    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), default="")
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.String(10), default="neutral")
    status = db.Column(db.String(10), default="new")  # new | read | replied
    admin_reply = db.Column(db.Text, default="")
    replied_at = db.Column(db.DateTime, nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)


class Service(db.Model):
    __tablename__ = "services"

    ICON_CHOICES = [
        ("cpu", "Processor (AI Engine)"),
        ("radar-2", "Radar (Detection)"),
        ("brain", "Brain (Intelligence)"),
        ("chart-bar", "Chart (Analytics)"),
        ("search", "Search (Discovery)"),
        ("file-text", "Document (Processing)"),
        ("cloud", "Cloud (Infrastructure)"),
        ("shield-check", "Shield (Security)"),
        ("users", "Users (People)"),
        ("settings-automation", "Automation (Workflow)"),
    ]

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon_name = db.Column(db.String(50), default="signal-cpu")
    image_path = db.Column(db.String(300), nullable=True)
    display_order = db.Column(db.Integer, default=0)


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    client_sector = db.Column(db.String(100), nullable=False)
    challenge = db.Column(db.Text, nullable=False)
    outcome = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(300), nullable=True)
    display_order = db.Column(db.Integer, default=0)


class Article(db.Model):
    __tablename__ = "articles"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    author = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), default="Insights")
    excerpt = db.Column(db.String(500), nullable=False)
    body = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(300), nullable=True)
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_draft = db.Column(db.Boolean, default=False)


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    location = db.Column(db.String(200), nullable=False)

    description = db.Column(db.Text, nullable=False)

    event_date = db.Column(db.DateTime, nullable=False)

    is_upcoming = db.Column(db.Boolean, default=True)

    image = db.Column(db.String(300), nullable=True)

    def __repr__(self):
        return f"<Event {self.title}>"

class GalleryItem(db.Model):
    __tablename__ = "gallery_items"

    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(300), nullable=False)
    caption = db.Column(db.String(300), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
