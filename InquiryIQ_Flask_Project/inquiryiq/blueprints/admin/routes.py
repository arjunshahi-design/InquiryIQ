"""
Admin panel routes. Everything here requires @login_required.
User-management routes additionally require @master_required.

CSRF is enforced globally (extensions.csrf); every POST form in the
templates includes {{ form.hidden_tag() }} or a manual {{ csrf_token() }}.
"""
import os
import csv
import io
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Blueprint, render_template, request, redirect, url_for, flash,
    jsonify, current_app, send_file, abort,
)
from flask_login import login_required, current_user
from sqlalchemy import func
from werkzeug.utils import secure_filename
import uuid

from extensions import db
from models import (
    Enquiry, Feedback, ChatSession, Service, Project, Article, Event,
    GalleryItem, AdminUser,
)
from .forms import (
    ReplyForm, ServiceForm, ProjectForm, ArticleForm, EventForm,
    GalleryForm, UserForm, AccountForm,
)

admin_bp = Blueprint("admin", __name__, template_folder="../../templates/admin")


def master_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_master():
            abort(403)
        return view_func(*args, **kwargs)
    return wrapper


def save_image(file_storage, subfolder):
    """Validate + save an uploaded image, return the web-relative path or None."""
    if not file_storage or not file_storage.filename:
        return None
    ext = file_storage.filename.rsplit(".", 1)[-1].lower()
    if ext not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        return None
    filename = f"{uuid.uuid4().hex}_{secure_filename(file_storage.filename)}"
    folder = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(folder, exist_ok=True)
    file_storage.save(os.path.join(folder, filename))
    return f"uploads/{subfolder}/{filename}"


def delete_image(rel_path):
    # Only remove administrator-uploaded files. Bundled static demo assets
    # such as img/events/webinar.jpg must stay in the project even if the
    # matching database record is deleted.
    if not rel_path or not rel_path.startswith("uploads/"):
        return
    abs_path = os.path.join(current_app.static_folder, rel_path)
    if os.path.exists(abs_path):
        try:
            os.remove(abs_path)
        except OSError:
            pass


# --------------------------------------------------------------------
# DASHBOARD
# --------------------------------------------------------------------
@admin_bp.route("/")
@login_required
def dashboard():
    total_enquiries = Enquiry.query.count()
    new_enquiries = Enquiry.query.filter_by(status="new").count()
    high_priority = Enquiry.query.filter_by(priority="high").count()
    total_feedback = Feedback.query.count()
    avg_rating = db.session.query(func.avg(Feedback.rating)).scalar()
    avg_rating = round(avg_rating, 1) if avg_rating else 0

    # Response rate: replied+closed / total
    handled = Enquiry.query.filter(Enquiry.status.in_(["replied", "closed"])).count()
    response_rate = round((handled / total_enquiries) * 100) if total_enquiries else 0

    recent_enquiries = Enquiry.query.order_by(Enquiry.submitted_at.desc()).limit(6).all()

    return render_template(
        "admin/dashboard.html",
        total_enquiries=total_enquiries, new_enquiries=new_enquiries,
        high_priority=high_priority, total_feedback=total_feedback,
        avg_rating=avg_rating, response_rate=response_rate,
        recent_enquiries=recent_enquiries,
    )


@admin_bp.route("/api/chart/enquiries-trend")
@login_required
def chart_enquiries_trend():
    """Last 14 days of enquiry volume, grouped by day."""
    since = datetime.utcnow() - timedelta(days=14)
    rows = (
        db.session.query(func.date(Enquiry.submitted_at), func.count(Enquiry.id))
        .filter(Enquiry.submitted_at >= since)
        .group_by(func.date(Enquiry.submitted_at))
        .order_by(func.date(Enquiry.submitted_at))
        .all()
    )
    labels = [str(r[0]) for r in rows]
    values = [r[1] for r in rows]
    return jsonify({"labels": labels, "values": values})


@admin_bp.route("/api/chart/enquiries-category")
@login_required
def chart_enquiries_category():
    rows = (
        db.session.query(Enquiry.category, func.count(Enquiry.id))
        .group_by(Enquiry.category)
        .all()
    )
    return jsonify({"labels": [r[0] for r in rows], "values": [r[1] for r in rows]})


@admin_bp.route("/api/chart/enquiries-priority")
@login_required
def chart_enquiries_priority():
    rows = (
        db.session.query(Enquiry.priority, func.count(Enquiry.id))
        .group_by(Enquiry.priority)
        .all()
    )
    order = {"high": 0, "medium": 1, "low": 2}
    rows = sorted(rows, key=lambda r: order.get(r[0], 3))
    return jsonify({"labels": [r[0] for r in rows], "values": [r[1] for r in rows]})


@admin_bp.route("/api/chart/sentiment")
@login_required
def chart_sentiment():
    rows = (
        db.session.query(Enquiry.sentiment, func.count(Enquiry.id))
        .group_by(Enquiry.sentiment)
        .all()
    )
    return jsonify({"labels": [r[0] for r in rows], "values": [r[1] for r in rows]})


# --------------------------------------------------------------------
# ENQUIRIES
# --------------------------------------------------------------------
@admin_bp.route("/enquiries")
@login_required
def enquiries():
    query = Enquiry.query

    status = request.args.get("status", "")
    category = request.args.get("category", "")
    priority = request.args.get("priority", "")
    search = request.args.get("q", "").strip()

    if status:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)
    if priority:
        query = query.filter_by(priority=priority)
    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(Enquiry.name.ilike(like), Enquiry.email.ilike(like), Enquiry.company.ilike(like))
        )

    all_enquiries = query.order_by(Enquiry.submitted_at.desc()).all()
    categories = [c[0] for c in db.session.query(Enquiry.category).distinct().all()]

    return render_template(
        "admin/enquiries.html", enquiries=all_enquiries, categories=categories,
        current_status=status, current_category=category, current_priority=priority,
        current_search=search,
    )


@admin_bp.route("/enquiries/<int:enquiry_id>", methods=["GET", "POST"])
@login_required
def enquiry_detail(enquiry_id):
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    form = ReplyForm()

    if enquiry.status == "new":
        enquiry.status = "read"
        db.session.commit()

    if form.validate_on_submit():
        enquiry.admin_reply = form.reply.data.strip()
        enquiry.status = "replied"
        enquiry.replied_at = datetime.utcnow()
        db.session.commit()
        flash("Reply saved and enquiry marked as replied.", "success")
        return redirect(url_for("admin.enquiry_detail", enquiry_id=enquiry.id))

    return render_template("admin/enquiry_detail.html", enquiry=enquiry, form=form)


@admin_bp.route("/enquiries/<int:enquiry_id>/status", methods=["POST"])
@login_required
def enquiry_set_status(enquiry_id):
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    new_status = request.form.get("status")
    if new_status in Enquiry.STATUS_CHOICES:
        enquiry.status = new_status
        db.session.commit()
        flash(f"Enquiry marked as {new_status}.", "success")
    return redirect(url_for("admin.enquiry_detail", enquiry_id=enquiry.id))


@admin_bp.route("/enquiries/<int:enquiry_id>/delete", methods=["POST"])
@login_required
def enquiry_delete(enquiry_id):
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    db.session.delete(enquiry)
    db.session.commit()
    flash("Enquiry deleted.", "info")
    return redirect(url_for("admin.enquiries"))


@admin_bp.route("/enquiries/export.csv")
@login_required
def enquiries_export_csv():
    rows = Enquiry.query.order_by(Enquiry.submitted_at.desc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Name", "Email", "Company", "Country", "Category",
                      "Priority", "Sentiment", "Status", "Submitted"])
    for e in rows:
        writer.writerow([e.id, e.name, e.email, e.company, e.country, e.category,
                          e.priority, e.sentiment, e.status, e.submitted_at])
    buf.seek(0)
    mem = io.BytesIO(buf.getvalue().encode("utf-8"))
    return send_file(mem, mimetype="text/csv", as_attachment=True,
                      download_name="enquiries_export.csv")


# --------------------------------------------------------------------
# FEEDBACK
# --------------------------------------------------------------------
@admin_bp.route("/feedback")
@login_required
def feedback_admin():
    all_feedback = Feedback.query.order_by(Feedback.submitted_at.desc()).all()
    return render_template("admin/feedback.html", feedback_items=all_feedback)


@admin_bp.route("/feedback/<int:feedback_id>/reply", methods=["POST"])
@login_required
def feedback_reply(feedback_id):
    item = Feedback.query.get_or_404(feedback_id)
    reply = request.form.get("reply", "").strip()
    if reply:
        item.admin_reply = reply
        item.status = "replied"
        item.replied_at = datetime.utcnow()
        db.session.commit()
        flash("Reply posted.", "success")
    return redirect(url_for("admin.feedback_admin"))


@admin_bp.route("/feedback/<int:feedback_id>/toggle-read", methods=["POST"])
@login_required
def feedback_toggle_read(feedback_id):
    item = Feedback.query.get_or_404(feedback_id)
    item.status = "read" if item.status == "new" else "new"
    db.session.commit()
    return redirect(url_for("admin.feedback_admin"))


@admin_bp.route("/feedback/<int:feedback_id>/delete", methods=["POST"])
@login_required
def feedback_delete(feedback_id):
    item = Feedback.query.get_or_404(feedback_id)
    db.session.delete(item)
    db.session.commit()
    flash("Feedback deleted.", "info")
    return redirect(url_for("admin.feedback_admin"))


# --------------------------------------------------------------------
# CHAT SESSIONS
# --------------------------------------------------------------------
@admin_bp.route("/chat-sessions")
@login_required
def chat_sessions():
    sessions = ChatSession.query.order_by(ChatSession.updated_at.desc()).all()
    return render_template("admin/chat_sessions.html", sessions=sessions)


@admin_bp.route("/chat-sessions/<int:session_pk>")
@login_required
def chat_session_detail(session_pk):
    chat = ChatSession.query.get_or_404(session_pk)
    return render_template("admin/chat_session_detail.html", chat=chat)


# --------------------------------------------------------------------
# CONTENT: SERVICES
# --------------------------------------------------------------------
@admin_bp.route("/content/services", methods=["GET", "POST"])
@login_required
def content_services():
    form = ServiceForm()
    form.icon_name.choices = Service.ICON_CHOICES

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            image_path = save_image(form.image.data, "services")
            svc = Service(
                title=form.title.data.strip(), description=form.description.data.strip(),
                icon_name=form.icon_name.data, display_order=form.display_order.data or 0,
                image_path=image_path,
            )
            db.session.add(svc)
            db.session.commit()
            flash("Service added.", "success")
            return redirect(url_for("admin.content_services"))
        elif action == "edit":
            svc = Service.query.get_or_404(request.form.get("pk"))
            if form.validate_on_submit():
                svc.title = form.title.data.strip()
                svc.description = form.description.data.strip()
                svc.icon_name = form.icon_name.data
                svc.display_order = form.display_order.data or 0
                new_image = save_image(form.image.data, "services")
                if new_image:
                    delete_image(svc.image_path)
                    svc.image_path = new_image
                db.session.commit()
                flash("Service updated.", "success")
                return redirect(url_for("admin.content_services"))
        elif action == "delete":
            svc = Service.query.get_or_404(request.form.get("pk"))
            delete_image(svc.image_path)
            db.session.delete(svc)
            db.session.commit()
            flash("Service deleted.", "info")
            return redirect(url_for("admin.content_services"))

    services = Service.query.order_by(Service.display_order).all()
    return render_template("admin/content/services.html", services=services, form=form,
                            icon_choices=Service.ICON_CHOICES)


# --------------------------------------------------------------------
# CONTENT: PROJECTS
# --------------------------------------------------------------------
@admin_bp.route("/content/projects", methods=["GET", "POST"])
@login_required
def content_projects():
    form = ProjectForm()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            image_path = save_image(form.image.data, "projects")
            proj = Project(
                title=form.title.data.strip(), client_sector=form.client_sector.data.strip(),
                challenge=form.challenge.data.strip(), outcome=form.outcome.data.strip(),
                display_order=form.display_order.data or 0, image_path=image_path,
            )
            db.session.add(proj)
            db.session.commit()
            flash("Project added.", "success")
            return redirect(url_for("admin.content_projects"))
        elif action == "edit":
            proj = Project.query.get_or_404(request.form.get("pk"))
            if form.validate_on_submit():
                proj.title = form.title.data.strip()
                proj.client_sector = form.client_sector.data.strip()
                proj.challenge = form.challenge.data.strip()
                proj.outcome = form.outcome.data.strip()
                proj.display_order = form.display_order.data or 0
                new_image = save_image(form.image.data, "projects")
                if new_image:
                    delete_image(proj.image_path)
                    proj.image_path = new_image
                db.session.commit()
                flash("Project updated.", "success")
                return redirect(url_for("admin.content_projects"))
        elif action == "delete":
            proj = Project.query.get_or_404(request.form.get("pk"))
            delete_image(proj.image_path)
            db.session.delete(proj)
            db.session.commit()
            flash("Project deleted.", "info")
            return redirect(url_for("admin.content_projects"))

    projects = Project.query.order_by(Project.display_order).all()
    return render_template("admin/content/projects.html", projects=projects, form=form)


# --------------------------------------------------------------------
# CONTENT: ARTICLES
# --------------------------------------------------------------------
@admin_bp.route("/content/articles", methods=["GET", "POST"])
@login_required
def content_articles():
    form = ArticleForm()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            image_path = save_image(form.image.data, "articles")
            art = Article(
                title=form.title.data.strip(), author=form.author.data.strip(),
                category=form.category.data.strip(), excerpt=form.excerpt.data.strip(),
                body=form.body.data.strip(), is_draft=form.is_draft.data,
                image_path=image_path, published_at=datetime.utcnow(),
            )
            db.session.add(art)
            db.session.commit()
            flash("Article added.", "success")
            return redirect(url_for("admin.content_articles"))
        elif action == "edit":
            art = Article.query.get_or_404(request.form.get("pk"))
            if form.validate_on_submit():
                art.title = form.title.data.strip()
                art.author = form.author.data.strip()
                art.category = form.category.data.strip()
                art.excerpt = form.excerpt.data.strip()
                art.body = form.body.data.strip()
                art.is_draft = form.is_draft.data
                new_image = save_image(form.image.data, "articles")
                if new_image:
                    delete_image(art.image_path)
                    art.image_path = new_image
                db.session.commit()
                flash("Article updated.", "success")
                return redirect(url_for("admin.content_articles"))
        elif action == "delete":
            art = Article.query.get_or_404(request.form.get("pk"))
            delete_image(art.image_path)
            db.session.delete(art)
            db.session.commit()
            flash("Article deleted.", "info")
            return redirect(url_for("admin.content_articles"))
        elif action == "toggle-draft":
            art = Article.query.get_or_404(request.form.get("pk"))
            art.is_draft = not art.is_draft
            db.session.commit()
            return redirect(url_for("admin.content_articles"))

    articles = Article.query.order_by(Article.published_at.desc()).all()
    return render_template("admin/content/articles.html", articles=articles, form=form)


# --------------------------------------------------------------------
# CONTENT: EVENTS
# --------------------------------------------------------------------
@admin_bp.route("/content/events", methods=["GET", "POST"])
@login_required
def content_events():
    form = EventForm()

    def parse_dt(raw):
        return datetime.strptime(raw, "%Y-%m-%d %H:%M")

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            try:
                event_dt = parse_dt(form.event_date.data)
            except ValueError:
                flash("Event date must be in YYYY-MM-DD HH:MM format.", "danger")
                event_dt = None
            if event_dt:
                image_path = save_image(form.image.data, "events")
                ev = Event(
                    title=form.title.data.strip(), location=form.location.data.strip(),
                    description=form.description.data.strip(), event_date=event_dt,
                    is_upcoming=form.is_upcoming.data, image=image_path,
                )
                db.session.add(ev)
                db.session.commit()
                flash("Event added.", "success")
                return redirect(url_for("admin.content_events"))
        elif action == "edit":
            ev = Event.query.get_or_404(request.form.get("pk"))
            if form.validate_on_submit():
                try:
                    ev.event_date = parse_dt(form.event_date.data)
                except ValueError:
                    flash("Event date must be in YYYY-MM-DD HH:MM format.", "danger")
                    return redirect(url_for("admin.content_events"))
                ev.title = form.title.data.strip()
                ev.location = form.location.data.strip()
                ev.description = form.description.data.strip()
                ev.is_upcoming = form.is_upcoming.data
                new_image = save_image(form.image.data, "events")
                if new_image:
                    delete_image(ev.image)
                    ev.image = new_image
                db.session.commit()
                flash("Event updated.", "success")
                return redirect(url_for("admin.content_events"))
        elif action == "delete":
            ev = Event.query.get_or_404(request.form.get("pk"))
            delete_image(ev.image)
            db.session.delete(ev)
            db.session.commit()
            flash("Event deleted.", "info")
            return redirect(url_for("admin.content_events"))

    events = Event.query.order_by(Event.event_date).all()
    return render_template("admin/content/events.html", events=events, form=form)


# --------------------------------------------------------------------
# CONTENT: GALLERY
# --------------------------------------------------------------------
@admin_bp.route("/content/gallery", methods=["GET", "POST"])
@login_required
def content_gallery():
    form = GalleryForm()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            image_path = save_image(form.image.data, "gallery")
            if not image_path:
                flash("A valid image is required.", "danger")
            else:
                item = GalleryItem(image_path=image_path, caption=form.caption.data.strip())
                db.session.add(item)
                db.session.commit()
                flash("Gallery item added.", "success")
                return redirect(url_for("admin.content_gallery"))
        elif action == "edit":
            item = GalleryItem.query.get_or_404(request.form.get("pk"))
            new_caption = request.form.get("caption", "").strip()
            if new_caption:
                item.caption = new_caption
            new_image = save_image(form.image.data, "gallery")
            if new_image:
                delete_image(item.image_path)
                item.image_path = new_image
            db.session.commit()
            flash("Gallery item updated.", "success")
            return redirect(url_for("admin.content_gallery"))
        elif action == "delete":
            item = GalleryItem.query.get_or_404(request.form.get("pk"))
            delete_image(item.image_path)
            db.session.delete(item)
            db.session.commit()
            flash("Gallery item deleted.", "info")
            return redirect(url_for("admin.content_gallery"))

    items = GalleryItem.query.order_by(GalleryItem.uploaded_at.desc()).all()
    return render_template("admin/content/gallery.html", items=items, form=form)


# --------------------------------------------------------------------
# USERS (master admin only)
# --------------------------------------------------------------------
@admin_bp.route("/users", methods=["GET", "POST"])
@login_required
@master_required
def users():
    form = UserForm()

    if request.method == "POST":
        action = request.form.get("action")
        if action == "create" and form.validate_on_submit():
            if not form.password.data:
                flash("Password is required for new users.", "danger")
            elif AdminUser.query.filter_by(username=form.username.data.strip()).first():
                flash("That username is already taken.", "danger")
            else:
                new_user = AdminUser(
                    username=form.username.data.strip(), email=form.email.data.strip(),
                    role=form.role.data,
                )
                new_user.set_password(form.password.data)
                db.session.add(new_user)
                db.session.commit()
                flash("Admin user created.", "success")
                return redirect(url_for("admin.users"))
        elif action == "toggle":
            user = AdminUser.query.get_or_404(request.form.get("pk"))
            if user.id == current_user.id:
                flash("You cannot deactivate your own account.", "danger")
            else:
                user.is_active_flag = not user.is_active_flag
                db.session.commit()
            return redirect(url_for("admin.users"))
        elif action == "delete":
            user = AdminUser.query.get_or_404(request.form.get("pk"))
            if user.id == current_user.id:
                flash("You cannot delete your own account.", "danger")
            else:
                db.session.delete(user)
                db.session.commit()
                flash("User deleted.", "info")
            return redirect(url_for("admin.users"))

    all_users = AdminUser.query.order_by(AdminUser.created_at).all()
    return render_template("admin/users.html", users=all_users, form=form)


# --------------------------------------------------------------------
# ACCOUNT (self-service password change)
# --------------------------------------------------------------------
@admin_bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    form = AccountForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Password updated successfully.", "success")
            return redirect(url_for("admin.account"))
    return render_template("admin/account.html", form=form)
