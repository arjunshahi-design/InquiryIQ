from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, TextAreaField, SelectField, IntegerField, BooleanField,
    DateTimeField, PasswordField,
)
from wtforms.validators import DataRequired, Length, Optional, NumberRange, Email

IMG_EXT = ["jpg", "jpeg", "png", "gif", "webp"]


class ReplyForm(FlaskForm):
    reply = TextAreaField("Reply", validators=[DataRequired(), Length(max=2000)])


class ServiceForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[DataRequired()])
    icon_name = SelectField("Icon", choices=[])  # populated in route
    display_order = IntegerField("Display Order", default=0)
    image = FileField("Image (optional)", validators=[Optional(), FileAllowed(IMG_EXT, "Images only.")])


class ProjectForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    client_sector = StringField("Client Sector", validators=[DataRequired(), Length(max=100)])
    challenge = TextAreaField("Challenge", validators=[DataRequired()])
    outcome = TextAreaField("Outcome", validators=[DataRequired()])
    display_order = IntegerField("Display Order", default=0)
    image = FileField("Image (optional)", validators=[Optional(), FileAllowed(IMG_EXT, "Images only.")])


class ArticleForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=300)])
    author = StringField("Author", validators=[DataRequired(), Length(max=200)])
    category = StringField("Category", validators=[DataRequired(), Length(max=100)])
    excerpt = TextAreaField("Excerpt", validators=[DataRequired(), Length(max=500)])
    body = TextAreaField("Body", validators=[DataRequired()])
    is_draft = BooleanField("Save as draft")
    image = FileField("Image (optional)", validators=[Optional(), FileAllowed(IMG_EXT, "Images only.")])


class EventForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=200)])
    location = StringField("Location", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[DataRequired()])
    event_date = StringField("Event Date/Time (YYYY-MM-DD HH:MM)", validators=[DataRequired()])
    is_upcoming = BooleanField("Upcoming event", default=True)
    image = FileField("Event Image (optional)", validators=[Optional(), FileAllowed(IMG_EXT, "Images only.")])


class GalleryForm(FlaskForm):
    caption = StringField("Caption", validators=[DataRequired(), Length(max=300)])
    image = FileField("Image", validators=[FileAllowed(IMG_EXT, "Images only.")])


class UserForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=200)])
    password = PasswordField("Password", validators=[Optional(), Length(min=8)])
    role = SelectField("Role", choices=[("admin", "Admin"), ("master", "Master Admin")])


class AccountForm(FlaskForm):
    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField("New Password", validators=[DataRequired(), Length(min=8)])
