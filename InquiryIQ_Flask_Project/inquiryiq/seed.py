"""
Seed the PostgreSQL database with demo data so the marker / client can
see a fully populated system immediately after setup.

Run with:
    python seed.py
"""
from datetime import datetime, timedelta

from app import create_app
from extensions import db
from models import (
    AdminUser, Service, Project, Article, Event, GalleryItem, Feedback,
    Enquiry, ChatSession,
)
from ai.inquiry_ai import classify_enquiry, score_sentiment

app = create_app()


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ---------------- Admin users ----------------
        master = AdminUser(username="master_admin", email="master@ai-solutions.co.uk", role="master")
        master.set_password("Master@123")
        admin = AdminUser(username="admin", email="admin@ai-solutions.co.uk", role="admin")
        admin.set_password("Admin@123")
        db.session.add_all([master, admin])

        # ---------------- Services ----------------
        services = [
            Service(
                title="AI Workflow Automation",
                icon_name="settings",
                display_order=1,
                image_path="img/services/automation.jpg",
                description="Automate repetitive operational tasks with AI-driven pipelines."
            ),
            Service(
                title="Smart Document Processing",
                icon_name="file-text",
                display_order=2,
                image_path="img/services/documents.jpg",
                description="Extract, classify and route information automatically."
            ),
            Service(
                title="Predictive Analytics",
                icon_name="chart-bar",
                display_order=3,
                image_path="img/services/analytics.jpg",
                description="Turn historical data into predictive business insight."
            ),
            Service(
                title="AI Inquiry Triage Engine",
                icon_name="radar",
                display_order=4,
                image_path="img/services/triage.jpg",
                description="Automatically categorise and prioritise enquiries."
            ),
            Service(
                title="AI Virtual Assistant",
                icon_name="robot",
                display_order=5,
                image_path="img/services/chatbot.jpg",
                description="AI chatbot that answers customer questions instantly."
            ),
            Service(
                title="Business Intelligence Dashboard",
                icon_name="layout-dashboard",
                display_order=6,
                image_path="img/services/dashboard.jpg",
                description="Interactive dashboards for enquiries and business insights."
            ),
        ]

        db.session.add_all(services)

        # ---------------- Projects ----------------
        projects = [
            Project(title="TurboFarm", client_sector="Agriculture", display_order=1,
                    image_path="img/projects/turbofarm.jpg",
                    challenge="Manual crop monitoring was slow and reactive, leading to avoidable yield loss.",
                    outcome="Real-time soil and weather sensor fusion cut water waste by 30% and lifted "
                            "yield forecasting accuracy to 92%."),
            Project(title="LogAI", client_sector="Logistics", display_order=2,
                    image_path="img/projects/logai.jpg",
                    challenge="Warehouses were over- and under-stocking due to disconnected inventory systems.",
                    outcome="Automated demand forecasting integrated with existing ERP/POS systems reduced "
                            "stockouts by 40% within the first quarter."),
            Project(title="InquiryIQ Pilot", client_sector="Professional Services", display_order=3,
                    image_path="img/projects/inquiryiq.jpg",
                    challenge="A growing consultancy was missing high-value leads buried in a shared inbox.",
                    outcome="Automated triage surfaced urgent enquiries within seconds instead of days, "
                            "cutting average first-response time from 3 days to 4 hours."),
        ]
        db.session.add_all(projects)

        # ---------------- Articles ----------------
        articles = [
            Article(title="Why Every Contact Form Needs an AI Triage Layer",
                    author="AI-Solutions Team", category="Insights",
                    excerpt="Most businesses treat every enquiry the same. Here's why that's costing you "
                            "your best leads.",
                    body="Contact forms are usually a black box: a message lands in an inbox and waits its "
                         "turn. But not all enquiries are equal -- a furious customer and a casual browser "
                         "shouldn't wait the same three days for a reply.\n\nInquiryIQ's triage engine reads "
                         "every submission the moment it arrives, scoring it for category, urgency and "
                         "sentiment using a transparent, explainable keyword model. High-priority, negative-"
                         "sentiment enquiries are flagged instantly so your team can respond before a bad "
                         "experience becomes a lost customer.",
                    image_path="img/articles/artical1.jpg",
                    published_at=datetime.utcnow() - timedelta(days=2)),
            Article(title="Explainable AI: Why We Didn't Just Bolt On a Black-Box Model",
                    author="AI-Solutions Team", category="Engineering",
                    excerpt="A look at the design decisions behind InquiryIQ's local classification engine.",
                    body="When we built the classification engine behind InquiryIQ, we deliberately chose a "
                         "weighted-keyword approach over an opaque model for the coursework prototype. Every "
                         "category and priority decision can be traced back to specific words in the "
                         "submission, which matters enormously when a human is going to act on that decision. "
                         "The architecture leaves a clean extension point to swap in a hosted LLM later "
                         "without touching any calling code.",
                    image_path="img/articles/artical2.jpg",
                    published_at=datetime.utcnow() - timedelta(days=9)),
            Article(title="Five Signs Your Business Needs Inquiry Analytics",
                    author="AI-Solutions Team", category="Strategy",
                    excerpt="If you can't answer 'how many enquiries did we get last week', start here.",
                    body="Growing businesses often discover their enquiry pipeline has become invisible: no "
                         "one can say how many leads came in, what they were about, or how long they waited "
                         "for a reply. This article walks through five warning signs and how a lightweight "
                         "dashboard -- like the one built into InquiryIQ -- turns that blind spot into an "
                         "asset.",
                    image_path="img/articles/artical3.jpg",
                    published_at=datetime.utcnow() - timedelta(days=20)),
        ]
        db.session.add_all(articles)

        # ---------------- Events ----------------
        events = [
            Event(title="AI in Customer Operations Webinar", location="Online",
                  description="A live walkthrough of how AI triage is changing customer service SLAs.",
                  event_date=datetime.utcnow() + timedelta(days=10), is_upcoming=True,
                  image="img/events/webinar.jpg"),
            Event(title="North East Tech Meetup", location="Sunderland, UK",
                  description="AI-Solutions will be demoing InquiryIQ live to the regional tech community.",
                  event_date=datetime.utcnow() + timedelta(days=25), is_upcoming=True,
                  image="img/events/meetup.jpg"),
            Event(title="AI-Solutions Launch Event", location="Tinkune, Kathmandu",
                  description="Our original product showcase and client meet-and-greet.",
                  event_date=datetime.utcnow() - timedelta(days=40), is_upcoming=False,
                  image="img/events/launch.jpg"),
            Event(title="TechExpo 2025 Showcase", location="London, UK",
                  description="Live demonstrations of predictive analytics and workflow automation tools.",
                  event_date=datetime.utcnow() - timedelta(days=70), is_upcoming=False,
                  image="img/events/tech-expo.jpg"),
        ]
        db.session.add_all(events)

        # ---------------- Gallery ----------------
        gallery_seed = [
            ("img/gallery/launch-showcase.jpg", "AI-Solutions Launch Event"),
            ("img/gallery/tech-expo.jpg", "TechExpo 2025 Showcase"),
            ("img/gallery/client-workshop.jpg", "Client Discovery Workshop"),
            ("img/gallery/demo-day.jpg", "Affordable AI Prototype Demo Day"),
            ("img/gallery/team-sunderland.jpg", "Sunderland Innovation Team Meetup"),
            ("img/gallery/global-roadmap.jpg", "Global Digital Employee Experience Roadmap"),
        ]

        gallery = [
            GalleryItem(image_path=path, caption=caption)
            for path, caption in gallery_seed
        ]
        db.session.add_all(gallery)

        # ---------------- Feedback ----------------
        feedback_seed = [
            ("Sarah Lampard", "Independent Investor", 5,
             "The AI-powered insights have completely changed how I approach decisions -- fast, accurate, "
             "and genuinely useful."),
            ("David Wisseman", "Warner Farm", 5,
             "Real-time monitoring transformed our operations. Efficient, reliable and easy to adopt."),
            ("Michael Reed", "Vaux Brewery", 4,
             "Inventory optimisation has saved us real time and money, though onboarding took a little "
             "longer than expected."),
            ("James Lee", "Samsung Electronics", 5,
             "A genuinely innovative tool that fits seamlessly into our existing systems."),
            ("Priya Sharma", "Northside Retail", 2,
             "Support response was slower than promised and the dashboard was confusing at first."),
            ("Tom Fletcher", "Fletcher & Co", 5,
             "Outstanding service from day one -- the team clearly know what they're building."),
        ]
        for name, company, rating, comment in feedback_seed:
            db.session.add(Feedback(
                customer_name=name, company=company, rating=rating, comment=comment,
                sentiment=score_sentiment(comment),
                status="replied" if rating >= 4 else "new",
                admin_reply="Thank you for the kind words -- we're glad it's working well for you!" if rating >= 4 else "",
                replied_at=datetime.utcnow() if rating >= 4 else None,
            ))

        # ---------------- Enquiries (run through the real AI classifier) ----------------
        enquiry_seed = [
            dict(name="Rachel Kim", email="rachel.kim@northwind.co", phone="+44 7700 900123",
                 company="Northwind Logistics", country="United Kingdom", job_title="Operations Director",
                 job_detail="We are getting a pricing quote for your workflow automation package -- our "
                             "warehouse operations need this ASAP as we are launching a new client next week."),
            dict(name="Daniel Osei", email="d.osei@fintrust.com", phone="+44 7700 900456",
                 company="FinTrust Advisory", country="United Kingdom", job_title="Head of IT",
                 job_detail="Our integration with your API has been throwing errors since yesterday's update "
                             "and it is now broken in production. This is urgent, please help."),
            dict(name="Emma Clarke", email="emma.clarke@brightretail.com", phone="",
                 company="Bright Retail Group", country="United Kingdom", job_title="Marketing Manager",
                 job_detail="Just some general information about your predictive analytics service, no rush."),
            dict(name="Liam O'Connor", email="liam@partnerhub.ie", phone="+353 1 234 5678",
                 company="PartnerHub", country="Ireland", job_title="Business Development Lead",
                 job_detail="We'd like to explore a reseller partnership to bring your products to the Irish "
                             "market -- keen to set up a collaboration call."),
            dict(name="Sofia Rossi", email="sofia.rossi@italiatech.it", phone="+39 02 1234567",
                 company="Italia Tech Srl", country="Italy", job_title="CTO",
                 job_detail="This is a complaint -- your smart document processing tool has been giving us "
                             "terrible results and we are extremely frustrated with the delay in support."),
            dict(name="Amit Patel", email="amit.patel@skyward.in", phone="+91 98765 43210",
                 company="Skyward Analytics", country="India", job_title="Recruitment Manager",
                 job_detail="I am interested in applying for a data scientist internship, could you share "
                             "current vacancies?"),
            dict(name="Grace Muller", email="grace.muller@novatech.de", phone="+49 30 1234567",
                 company="NovaTech GmbH", country="Germany", job_title="Procurement Lead",
                 job_detail="We love the demo you showed us last week -- excellent product! Could we get a "
                             "formal quote for a 12-month subscription?"),
            dict(name="Noah Bennett", email="noah.bennett@cloudscape.com", phone="+1 415 555 0199",
                 company="Cloudscape Inc", country="United States", job_title="VP Engineering",
                 job_detail="General enquiry about your infrastructure and cloud security certifications."),
        ]
        for e in enquiry_seed:
            category, priority, sentiment, confidence = classify_enquiry(e["job_title"], e["job_detail"])
            db.session.add(Enquiry(
                **e, category=category, priority=priority, sentiment=sentiment,
                ai_confidence=confidence,
                status="new" if priority == "high" else ("read" if priority == "medium" else "replied"),
                admin_reply="Thanks for the details -- a specialist will follow up shortly." if priority == "low" else "",
                replied_at=datetime.utcnow() if priority == "low" else None,
            ))

        # ---------------- Chat sessions ----------------
        db.session.add(ChatSession(
            session_id="demo-session-1", visitor_name="Anonymous",
            messages=[
                {"role": "user", "content": "hi there", "source": "visitor", "ts": datetime.utcnow().isoformat()},
                {"role": "assistant", "content": "Hello! Welcome to AI-Solutions...", "source": "preprogrammed",
                 "ts": datetime.utcnow().isoformat()},
                {"role": "user", "content": "what services do you offer", "source": "visitor",
                 "ts": datetime.utcnow().isoformat()},
                {"role": "assistant", "content": "AI-Solutions builds AI-powered workflow automation...",
                 "source": "preprogrammed", "ts": datetime.utcnow().isoformat()},
            ],
        ))
        db.session.add(ChatSession(
            session_id="demo-session-2", visitor_name="Anonymous",
            messages=[
                {"role": "user", "content": "how much does it cost", "source": "visitor",
                 "ts": datetime.utcnow().isoformat()},
                {"role": "assistant", "content": "Pricing depends on project scope...", "source": "preprogrammed",
                 "ts": datetime.utcnow().isoformat()},
            ],
        ))

        db.session.commit()
        print("Database seeded successfully.")
        print("Master admin login: master_admin / Master@123")
        print("Admin login:        admin / Admin@123")


if __name__ == "__main__":
    seed()
