from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, HiddenField, IntegerField
from wtforms.validators import DataRequired, Email, Length, NumberRange


class ContactForm(FlaskForm):
    """Mandatory scenario fields, exactly: name, email, phone, company,
    country, job title, job details."""
    name = StringField("Full Name", validators=[DataRequired(), Length(max=200)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=200)])
    phone = StringField("Phone Number", validators=[Length(max=30)])
    company = StringField("Company Name", validators=[DataRequired(), Length(max=200)])
    country = StringField("Country", validators=[DataRequired(), Length(max=100)])
    job_title = StringField("Job Title", validators=[DataRequired(), Length(max=200)])
    job_detail = TextAreaField("Job Details", validators=[DataRequired(), Length(max=4000)])


class FeedbackForm(FlaskForm):
    customer_name = StringField("Your Name", validators=[DataRequired(), Length(max=200)])
    company = StringField("Company (optional)", validators=[Length(max=200)])
    rating = IntegerField("Rating", validators=[DataRequired(), NumberRange(min=1, max=5)])
    comment = TextAreaField("Your Feedback", validators=[DataRequired(), Length(max=1000)])


class ChatMessageForm(FlaskForm):
    """Used only to validate the CSRF token sent with the fetch() call
    from the chatbot widget; the message text itself is read from JSON."""
    pass
