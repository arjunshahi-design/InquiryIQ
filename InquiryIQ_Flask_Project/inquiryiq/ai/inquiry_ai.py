"""
InquiryIQ's local "AI engine".

This is the core differentiator of the coursework project: every
inquiry and feedback submission is run through a transparent,
explainable, keyword-weighted classifier before an admin ever sees it.
No external API key is required, so the demo works fully offline --
but the module is written so that a real LLM call (OpenAI/Gemini/etc.)
could be dropped into `classify_enquiry()` and `chatbot_reply()`
without changing any caller code. That extension point is documented
inline below.

Three jobs:
  1. classify_enquiry(job_title, job_detail) -> category, priority, sentiment, confidence
  2. score_sentiment(text) -> 'positive' | 'neutral' | 'negative'
  3. chatbot_reply(message, history) -> (reply_text, source)
"""
import re

# --------------------------------------------------------------------
# 1. CATEGORY CLASSIFICATION
# --------------------------------------------------------------------
# Each category is defined by a bag of weighted keywords. The category
# with the highest cumulative score wins. This is a simple but fully
# explainable "AI" approach appropriate for a local coursework demo,
# and mirrors how a first-pass intent classifier is often built before
# being handed off to a full LLM.
CATEGORY_KEYWORDS = {
    "Sales": {
        "price": 3, "pricing": 3, "quote": 3, "cost": 2, "budget": 2,
        "purchase": 3, "buy": 2, "demo": 2, "trial": 2, "subscription": 2,
        "plan": 1, "package": 1,
    },
    "Technical Support": {
        "bug": 3, "error": 3, "issue": 2, "broken": 3, "not working": 3,
        "crash": 3, "fix": 2, "problem": 2, "integration": 2, "api": 2,
        "login": 2, "password": 1, "support": 1,
    },
    "Partnership": {
        "partner": 3, "partnership": 3, "collaborate": 3, "collaboration": 3,
        "reseller": 3, "alliance": 2, "joint venture": 3, "sponsor": 2,
    },
    "Recruitment": {
        "job": 3, "career": 3, "hiring": 3, "vacancy": 3, "cv": 2,
        "resume": 2, "internship": 2, "apply": 1,
    },
    "General": {
        "information": 1, "enquiry": 1, "question": 1, "help": 1,
    },
}

# --------------------------------------------------------------------
# 2. PRIORITY SCORING
# --------------------------------------------------------------------
URGENCY_KEYWORDS = {
    "urgent": 4, "asap": 4, "immediately": 4, "critical": 4, "emergency": 4,
    "down": 3, "outage": 3, "deadline": 3, "today": 2, "this week": 2,
    "important": 2, "high priority": 3, "escalate": 3,
}

NEGATIVE_WORDS = {
    "angry": 3, "frustrated": 3, "disappointed": 3, "unacceptable": 3,
    "terrible": 3, "worst": 3, "complaint": 3, "refund": 2, "cancel": 2,
    "poor": 2, "bad": 2, "issue": 1, "problem": 1, "delay": 1, "delayed": 1,
    "broken": 2, "fail": 2, "failed": 2, "not happy": 3, "waste": 2,
}
POSITIVE_WORDS = {
    "great": 3, "excellent": 3, "amazing": 3, "love": 3, "fantastic": 3,
    "happy": 2, "pleased": 2, "impressed": 3, "thank": 2, "thanks": 2,
    "good": 1, "helpful": 2, "smooth": 2, "easy": 1, "recommend": 3,
    "wonderful": 3, "outstanding": 3,
}


def _score_keywords(text, keyword_weights):
    text_lower = text.lower()
    score = 0
    hits = []
    for phrase, weight in keyword_weights.items():
        # word-boundary match for single words; substring match for phrases
        if " " in phrase:
            if phrase in text_lower:
                score += weight
                hits.append(phrase)
        else:
            if re.search(r"\b" + re.escape(phrase) + r"\b", text_lower):
                score += weight
                hits.append(phrase)
    return score, hits


def classify_category(job_title, job_detail):
    """Return (category, confidence_0_100) using weighted keyword scoring."""
    combined = f"{job_title} {job_detail}"
    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score, _ = _score_keywords(combined, keywords)
        scores[category] = score

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    if best_score == 0:
        return "General", 40

    # Confidence: how dominant the winning category is vs the runner-up
    sorted_scores = sorted(scores.values(), reverse=True)
    runner_up = sorted_scores[1] if len(sorted_scores) > 1 else 0
    margin = best_score - runner_up
    confidence = min(95, 55 + margin * 8)
    return best_category, confidence


def score_priority(job_detail):
    """Return 'low' | 'medium' | 'high' based on urgency + negative-sentiment signals."""
    urgency_score, _ = _score_keywords(job_detail, URGENCY_KEYWORDS)
    negative_score, _ = _score_keywords(job_detail, NEGATIVE_WORDS)
    total = urgency_score + negative_score

    if total >= 5:
        return "high"
    if total >= 2:
        return "medium"
    return "low"


def score_sentiment(text):
    """Return 'positive' | 'neutral' | 'negative' via lexicon scoring."""
    pos_score, _ = _score_keywords(text, POSITIVE_WORDS)
    neg_score, _ = _score_keywords(text, NEGATIVE_WORDS)

    if pos_score == 0 and neg_score == 0:
        return "neutral"
    if pos_score > neg_score:
        return "positive"
    if neg_score > pos_score:
        return "negative"
    return "neutral"


def classify_enquiry(job_title, job_detail):
    """
    Main entry point called from the Contact Us handler.

    Extension point: to swap in a real LLM, replace the body of this
    function with an API call that returns the same four values, e.g.:

        response = openai_client.chat.completions.create(...)
        category, priority, sentiment, confidence = parse(response)

    Every caller (public/routes.py) is unaware of the implementation
    and would not need to change.
    """
    category, confidence = classify_category(job_title, job_detail)
    priority = score_priority(job_detail)
    sentiment = score_sentiment(job_detail)
    return category, priority, sentiment, confidence


# --------------------------------------------------------------------
# 3. CHATBOT
# --------------------------------------------------------------------
# 15 pre-programmed Q&A pairs covering the site's mandatory scenario
# content (services, projects, feedback, events, gallery, contact) plus
# common pre-sales questions. Keyword matched, then a generic fallback
# that gently routes the visitor to the Contact Us form -- which is
# exactly where the AI classification above takes over.
PREPROGRAMMED_QA = [
    {"keywords": ["service", "offer", "do you do", "what can"],
     "answer": "AI-Solutions builds AI-powered workflow automation, smart document processing, predictive analytics and virtual assistants. Visit the Services page for full details."},
    {"keywords": ["project", "case study", "portfolio", "past work"],
     "answer": "We've delivered AI solutions across agriculture, inventory management, fintech and smart-home sectors. Check out the Projects page for real client outcomes."},
    {"keywords": ["price", "pricing", "cost", "how much"],
     "answer": "Pricing depends on project scope, so I can't quote a figure here -- please use the Contact Us form and our team will follow up with a tailored quote within 2 business days."},
    {"keywords": ["contact", "reach", "email", "phone number", "call"],
     "answer": "You can reach us via the Contact Us page, or call +44 191 123 4567 during UK business hours."},
    {"keywords": ["location", "address", "based", "where are you"],
     "answer": "We're based in Sunderland, Tyne and Wear, United Kingdom, with clients supported globally."},
    {"keywords": ["event", "webinar", "conference", "workshop"],
     "answer": "We regularly host and attend AI events -- see the Events page for upcoming webinars and workshops you can join."},
    {"keywords": ["feedback", "review", "rating", "testimonial"],
     "answer": "You can read verified client feedback and ratings on our Feedback page, and leave your own after working with us."},
    {"keywords": ["gallery", "photo", "picture"],
     "answer": "Our Photo Gallery showcases moments from product launches, conferences and client events -- take a look!"},
    {"keywords": ["article", "blog", "read", "insight"],
     "answer": "Our Articles page has insights on AI trends, workflow automation and digital transformation -- worth a browse."},
    {"keywords": ["chatbot", "ai assistant", "how do you work", "are you real"],
     "answer": "I'm InquiryIQ's assistant -- a lightweight, locally-run classifier that helps answer common questions and route your enquiry to the right team instantly."},
    {"keywords": ["demo", "trial", "try it"],
     "answer": "We'd love to show you a live demo. Submit the Contact Us form with 'demo request' in the job details and we'll set one up."},
    {"keywords": ["hiring", "career", "job vacancy", "recruit"],
     "answer": "We're always interested in talented people. Send your CV and role of interest through the Contact Us form."},
    {"keywords": ["security", "gdpr", "data protection", "privacy"],
     "answer": "We take data protection seriously -- we only collect the minimum information required and never share it with third parties. See our contact form's privacy note for details."},
    {"keywords": ["response time", "how long", "when will you reply", "turnaround"],
     "answer": "Our AI engine triages every enquiry the moment it's submitted, and our team typically responds within 2 business days -- sooner for high-priority items."},
    {"keywords": ["hello", "hi", "hey", "good morning", "good afternoon"],
     "answer": "Hello! Welcome to AI-Solutions. I can answer quick questions about our services, projects, events or pricing -- what would you like to know?"},
]

FALLBACK_REPLY = (
    "I don't have a specific answer for that yet. For a detailed response, "
    "please use the Contact Us form -- our AI engine will prioritise your "
    "enquiry automatically and a team member will follow up shortly."
)


def chatbot_reply(message):
    """Return (reply_text, source) where source is 'preprogrammed' or 'fallback'."""
    msg_lower = message.lower()
    for qa in PREPROGRAMMED_QA:
        if any(kw in msg_lower for kw in qa["keywords"]):
            return qa["answer"], "preprogrammed"
    return FALLBACK_REPLY, "fallback"
