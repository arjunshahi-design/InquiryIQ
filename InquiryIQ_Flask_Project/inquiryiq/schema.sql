-- InquiryIQ reference schema.
-- NOTE: You do not need to run this by hand -- `python seed.py` calls
-- db.create_all() and builds every table from models.py automatically.
-- This file is provided purely for documentation / marking purposes.

CREATE TABLE admin_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(10) NOT NULL DEFAULT 'admin',
    is_active_flag BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE enquiries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    email VARCHAR(200) NOT NULL,
    phone VARCHAR(30) DEFAULT '',
    company VARCHAR(200) NOT NULL,
    country VARCHAR(100) NOT NULL,
    job_title VARCHAR(200) NOT NULL,
    job_detail TEXT NOT NULL,
    category VARCHAR(50) DEFAULT 'General',
    priority VARCHAR(10) DEFAULT 'medium',
    sentiment VARCHAR(10) DEFAULT 'neutral',
    ai_confidence INTEGER DEFAULT 0,
    status VARCHAR(10) DEFAULT 'new',
    admin_reply TEXT DEFAULT '',
    replied_at TIMESTAMP,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE chat_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    visitor_name VARCHAR(100) DEFAULT 'Anonymous',
    messages JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE feedback (
    id SERIAL PRIMARY KEY,
    customer_name VARCHAR(200) NOT NULL,
    company VARCHAR(200) DEFAULT '',
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL,
    sentiment VARCHAR(10) DEFAULT 'neutral',
    status VARCHAR(10) DEFAULT 'new',
    admin_reply TEXT DEFAULT '',
    replied_at TIMESTAMP,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    icon_name VARCHAR(50) DEFAULT 'cpu',
    image_path VARCHAR(300),
    display_order INTEGER DEFAULT 0
);

CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    client_sector VARCHAR(100) NOT NULL,
    challenge TEXT NOT NULL,
    outcome TEXT NOT NULL,
    image_path VARCHAR(300),
    display_order INTEGER DEFAULT 0
);

CREATE TABLE articles (
    id SERIAL PRIMARY KEY,
    title VARCHAR(300) NOT NULL,
    author VARCHAR(200) NOT NULL,
    category VARCHAR(100) DEFAULT 'Insights',
    excerpt VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    image_path VARCHAR(300),
    published_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_draft BOOLEAN DEFAULT FALSE
);

CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    location VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    event_date TIMESTAMP NOT NULL,
    is_upcoming BOOLEAN DEFAULT TRUE
);

CREATE TABLE gallery_items (
    id SERIAL PRIMARY KEY,
    image_path VARCHAR(300) NOT NULL,
    caption VARCHAR(300) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
