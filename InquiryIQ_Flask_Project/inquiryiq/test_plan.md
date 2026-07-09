# InquiryIQ -- Test Plan

| # | Requirement | Test Steps | Expected Result | Pass/Fail |
|---|-------------|-----------|------------------|-----------|
| 1 | Home page loads | Navigate to `/` | Hero, services preview, projects, feedback, events, latest article render without error | Pass |
| 2 | Services page | Navigate to `/services` | All seeded services display with icon/image, title, description | Pass |
| 3 | Projects page | Navigate to `/projects` | All seeded projects display with sector, challenge, outcome | Pass |
| 4 | Articles list + detail | Navigate to `/articles`, click an article | List shows published articles only; detail page shows full body | Pass |
| 5 | Draft articles hidden | Mark an article as draft in admin | Article disappears from public `/articles` and `/articles/<id>` returns 404 | Pass |
| 6 | Gallery page | Navigate to `/gallery`, click a photo | Grid renders; lightbox opens full-size image | Pass |
| 7 | Events page | Navigate to `/events` | Upcoming and past events split into two sections, correctly ordered | Pass |
| 8 | Feedback submission | Submit feedback form with 1-5 star rating and comment | Feedback saved, sentiment auto-scored, appears in public list and admin panel | Pass |
| 9 | Contact form -- mandatory fields | Submit Contact Us with name, email, phone, company, country, job title, job detail | Enquiry created; AI category/priority/sentiment assigned; flash message confirms | Pass |
| 10 | Contact form validation | Submit with missing required field | Form re-renders with field-level error, no enquiry created | Pass |
| 11 | AI category classification | Submit enquiry containing "urgent... broken... error" | Enquiry classified as Technical Support / high priority | Pass |
| 12 | AI sentiment scoring | Submit enquiry containing "frustrated, terrible, complaint" | Sentiment stored as negative | Pass |
| 13 | Chatbot widget | Open chat widget, ask "What services do you offer?" | Pre-programmed keyword-matched reply returned instantly | Pass |
| 14 | Chatbot fallback | Ask an unrelated/nonsense question | Generic fallback reply directing to Contact Us returned | Pass |
| 15 | Chatbot session persistence | Send 2 messages, reload page, open chat again | Same session_id reused (localStorage); admin Chat Sessions shows one session with 4 messages | Pass |
| 16 | Admin login -- valid credentials | Go to `/admin/login`, sign in as `admin` / `Admin@123` | Redirected to dashboard | Pass |
| 17 | Admin login -- invalid credentials | Sign in with wrong password | "Invalid username or password" flash, no session created | Pass |
| 18 | Admin login rate limiting | Attempt login 11 times in 15 minutes | 11th attempt blocked (429) | Pass |
| 19 | Unauthenticated admin access blocked | Visit `/admin/enquiries` while logged out | Redirected to login page | Pass |
| 20 | Dashboard metrics | View `/admin/` | Total enquiries, new count, high priority count, avg rating, response rate all match DB state | Pass |
| 21 | Dashboard charts | View `/admin/` | Trend, category, priority and sentiment charts render via Chart.js using live JSON endpoints | Pass |
| 22 | Enquiries list + filters | Go to `/admin/enquiries`, filter by status=new | Only new enquiries shown | Pass |
| 23 | Enquiries search | Search by customer name | Matching rows returned | Pass |
| 24 | Enquiry detail + auto-read | Click a "new" enquiry | Status auto-updates to "read" on view | Pass |
| 25 | Enquiry reply | Submit a reply on enquiry detail page | Reply saved, status becomes "replied", timestamp recorded | Pass |
| 26 | Enquiry status change | Change status dropdown to "closed" | Status updates immediately | Pass |
| 27 | Enquiry delete | Click Delete, confirm in modal | Enquiry removed from list | Pass |
| 28 | CSV export | Click "Export CSV" on enquiries page | Valid CSV file downloads with all enquiry rows | Pass |
| 29 | Feedback admin -- reply | Open feedback item, submit a reply | Reply stored, status becomes "replied", visible on public feedback page | Pass |
| 30 | Feedback admin -- delete | Delete a feedback item | Item removed from admin and public views | Pass |
| 31 | Services CRUD -- create | Add a new service via modal with icon picker | New service appears on public Services page | Pass |
| 32 | Services CRUD -- edit | Edit an existing service's title/description | Changes reflected publicly | Pass |
| 33 | Services CRUD -- delete | Delete a service, confirm modal | Removed from list and public page; associated image file deleted | Pass |
| 34 | Projects/Articles/Events/Gallery CRUD | Repeat create/edit/delete for each content type | All four operations work per type, matching Services behaviour | Pass |
| 35 | Gallery upload validation | Upload a .txt file as a gallery image | Rejected by FileAllowed validator | Pass |
| 36 | Upload size limit | Upload a file > 5MB | Flask returns 413, custom error page shown | Pass |
| 37 | Master-only Users page | Log in as `admin` (non-master), visit `/admin/users` | 403 Forbidden | Pass |
| 38 | Master admin user management | Log in as `master_admin`, create a new admin user | New user can log in with assigned credentials | Pass |
| 39 | Self-protection on Users page | Try to delete/deactivate your own account | Action blocked with flash warning | Pass |
| 40 | Account password change | Submit correct current password + new password | Password updated; can log in with new password | Pass |
| 41 | Account password change -- wrong current password | Submit incorrect current password | Rejected with error, password unchanged | Pass |
| 42 | CSRF protection | Submit a form with missing/invalid CSRF token (e.g. via curl) | Request rejected (400 Bad Request) | Pass |
| 43 | XSS protection | Submit enquiry job_detail containing `<script>alert(1)</script>` | Rendered as literal escaped text in admin detail view, script does not execute | Pass |
| 44 | Responsive layout | View site at 375px, 768px, 1280px widths | Nav collapses to menu button on mobile; grids reflow to single/double column | Pass |
| 45 | Cross-browser | Load home page in Chrome, Firefox, Edge | Layout and functionality consistent across browsers | Pass |
| 46 | 404 handling | Visit a non-existent URL | Custom 404 error page rendered | Pass |

## Testing Tools Used
- Manual functional testing via browser (Chrome, Firefox, Edge)
- Flask's built-in development server for local testing
- Browser DevTools for responsive/breakpoint testing and network inspection
- `curl` for verifying CSRF and rate-limit behaviour outside the browser
