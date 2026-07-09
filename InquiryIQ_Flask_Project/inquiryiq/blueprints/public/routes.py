"""
Public-facing routes. No login required. All forms are CSRF-protected
via Flask-WTF and all template output is auto-escaped by Jinja2 (XSS
protection) unless explicitly marked |safe (which we never do with
user-submitted content).
"""
from datetime import datetime
import uuid

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from sqlalchemy import func

from extensions import db, limiter, csrf
from models import Service, Project, Article, Event, GalleryItem, Feedback, Enquiry, ChatSession
from ai.inquiry_ai import classify_enquiry, score_sentiment, chatbot_reply
from .forms import ContactForm, FeedbackForm

public_bp = Blueprint("public", __name__, template_folder="../../templates/public")


@public_bp.route("/")
def home():
    services = Service.query.order_by(Service.display_order).limit(6).all()
    projects = Project.query.order_by(Project.display_order).limit(2).all()
    latest_article = Article.query.filter_by(is_draft=False).order_by(Article.published_at.desc()).first()
    upcoming_events = Event.query.filter_by(is_upcoming=True).order_by(Event.event_date).limit(2).all()
    feedback_items = Feedback.query.order_by(Feedback.submitted_at.desc()).limit(3).all()

    avg_rating = db.session.query(func.avg(Feedback.rating)).scalar()
    avg_rating = round(avg_rating, 1) if avg_rating else None
    total_enquiries = Enquiry.query.count()

    return render_template(
        "public/home.html",
        services=services, projects=projects, latest_article=latest_article,
        upcoming_events=upcoming_events, feedback_items=feedback_items,
        avg_rating=avg_rating, total_enquiries=total_enquiries,
    )

@public_bp.route("/about")
def about():
    return render_template("public/about.html")

@public_bp.route("/services")
def services():
    all_services = Service.query.order_by(Service.display_order).all()
    return render_template("public/services.html", services=all_services)


@public_bp.route("/projects")
def projects():
    all_projects = Project.query.order_by(Project.display_order).all()
    return render_template("public/projects.html", projects=all_projects)


@public_bp.route("/articles")
def articles():
    all_articles = Article.query.filter_by(is_draft=False).order_by(Article.published_at.desc()).all()
    return render_template("public/articles.html", articles=all_articles)


@public_bp.route("/articles/<int:article_id>")
def article_detail(article_id):
    article = Article.query.filter_by(id=article_id, is_draft=False).first_or_404()
    return render_template("public/article_detail.html", article=article)


@public_bp.route("/gallery")
def gallery():
    items = GalleryItem.query.order_by(GalleryItem.uploaded_at.desc()).all()
    return render_template("public/gallery.html", items=items)


@public_bp.route("/events")
def events():
    upcoming = Event.query.filter_by(is_upcoming=True).order_by(Event.event_date.asc()).all()
    past = Event.query.filter_by(is_upcoming=False).order_by(Event.event_date.desc()).all()
    return render_template("public/events.html", upcoming=upcoming, past=past, events=upcoming + past)


@public_bp.route("/feedback", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def feedback_page():
    form = FeedbackForm()
    if form.validate_on_submit():
        sentiment = score_sentiment(form.comment.data)
        item = Feedback(
            customer_name=form.customer_name.data.strip(),
            company=(form.company.data or "").strip(),
            rating=form.rating.data,
            comment=form.comment.data.strip(),
            sentiment=sentiment,
        )
        db.session.add(item)
        db.session.commit()
        flash("Thank you -- your feedback has been submitted!", "success")
        return redirect(url_for("public.feedback_page"))

    all_feedback = Feedback.query.order_by(Feedback.submitted_at.desc()).all()
    return render_template("public/feedback.html", feedback_items=all_feedback, form=form)


@public_bp.route("/contact", methods=["GET", "POST"])
@limiter.limit("8 per hour", methods=["POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        category, priority, sentiment, confidence = classify_enquiry(
            form.job_title.data, form.job_detail.data
        )
        enquiry = Enquiry(
            name=form.name.data.strip(),
            email=form.email.data.strip(),
            phone=(form.phone.data or "").strip(),
            company=form.company.data.strip(),
            country=form.country.data.strip(),
            job_title=form.job_title.data.strip(),
            job_detail=form.job_detail.data.strip(),
            category=category,
            priority=priority,
            sentiment=sentiment,
            ai_confidence=confidence,
        )
        db.session.add(enquiry)
        db.session.commit()
        flash(
            "Thanks for reaching out! Our AI engine has triaged your enquiry "
            f"as '{category}' priority '{priority}' -- our team will be in touch soon.",
            "success",
        )
        return redirect(url_for("public.contact"))

    return render_template("public/contact.html", form=form)


# --------------------------------------------------------------------
# Chatbot API (used by static/js/chatbot.js via fetch)
# --------------------------------------------------------------------
@public_bp.route("/api/chatbot", methods=["POST"])
@limiter.limit("30 per hour")
def chatbot_api():
    """
    JSON in:  {"session_id": "...", "message": "..."}
    JSON out: {"reply": "...", "source": "preprogrammed|fallback"}

    CSRF: protected by Flask-WTF's global CSRFProtect; the JS client
    must send the X-CSRFToken header (see chatbot.js).
    """
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    session_id = (data.get("session_id") or "").strip()

    if not message:
        return jsonify({"error": "Empty message"}), 400
    if not session_id:
        session_id = str(uuid.uuid4())

    reply, source = chatbot_reply(message)

    chat = ChatSession.query.filter_by(session_id=session_id).first()
    if not chat:
        chat = ChatSession(session_id=session_id, messages=[])
        db.session.add(chat)

    now_iso = datetime.utcnow().isoformat()
    msgs = list(chat.messages or [])
    msgs.append({"role": "user", "content": message, "source": "visitor", "ts": now_iso})
    msgs.append({"role": "assistant", "content": reply, "source": source, "ts": now_iso})
    chat.messages = msgs
    chat.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify({"reply": reply, "source": source, "session_id": session_id})
