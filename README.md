# 🗳 OVS — Online Voting System
**BSC.CSIT 5th Semester | SAD Academic Project | March 2026**

A secure, accessible, and transparent e-voting platform built with Django 5.

---

## 🚀 Quick Setup

### 1. Clone & Create Virtual Environment
```bash
git clone <your-repo>
cd ovs
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed Demo Data (Optional but Recommended)
```bash
python manage.py seed_demo
```
This creates:
- Admin account: `admin` / `admin123`
- 5 voter accounts: e.g. `ram_shrestha` / `voter123`
- 2 elections (1 active, 1 closed) with candidates and votes
- 1 draft election

### 5. Run Development Server
```bash
python manage.py runserver
```
Open: **http://127.0.0.1:8000**

---

## 📁 Project Structure

```
ovs/
├── ovs/                        # Project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── voting/                     # Main app
│   ├── models.py               # Election, Candidate, Vote, VoterProfile, AuditLog
│   ├── views.py                # All views (public, voter, admin)
│   ├── forms.py                # RegisterForm, LoginForm, ElectionForm, etc.
│   ├── urls.py                 # URL routing
│   ├── admin.py                # Django admin registrations
│   ├── templates/voting/       # All HTML templates
│   │   ├── home.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── election_list.html
│   │   ├── election_detail.html
│   │   ├── cast_vote.html
│   │   ├── vote_confirmation.html
│   │   ├── results.html
│   │   ├── profile.html
│   │   ├── admin_dashboard.html
│   │   ├── manage_election.html
│   │   ├── election_form.html
│   │   ├── candidate_form.html
│   │   └── audit_logs.html
│   └── management/commands/
│       └── seed_demo.py        # Demo data seeder
├── templates/
│   └── base.html               # Base layout
├── static/
│   ├── style.css               # Main stylesheet
│   └── main.js                 # JavaScript
├── requirements.txt
└── manage.py
```

---

## 🔐 Security Features

| Feature | Implementation |
|---|---|
| Authentication | Django auth + session management |
| CSRF Protection | Django built-in CSRF middleware |
| Vote Anonymization | SHA-256 hashed voter tokens |
| One-vote enforcement | Unique constraint on (election, voter_token) |
| Audit Trail | Append-only AuditLog with row checksums |
| Role-based Access | Django Groups/Permissions + `@user_passes_test` |
| Input Validation | Django Forms + server-side validation |
| Password Hashing | PBKDF2 SHA-256 (Django default) |

---

## 🌐 URL Reference

| URL | Description |
|---|---|
| `/` | Home page |
| `/elections/` | Browse elections |
| `/elections/<id>/` | Election detail |
| `/elections/<id>/vote/` | Cast vote |
| `/elections/<id>/results/` | View results |
| `/register/` | Voter registration |
| `/login/` | Sign in |
| `/dashboard/` | Voter dashboard |
| `/profile/` | Voter profile |
| `/admin-panel/` | Admin panel (staff only) |
| `/admin-panel/elections/create/` | Create election |
| `/admin-panel/elections/<id>/manage/` | Manage election |
| `/admin-panel/audit-logs/` | Audit logs |
| `/api/elections/<id>/results/` | JSON results API |

---

## ⚙ Technology Stack

- **Backend**: Django 5.x (Python)
- **Database**: SQLite (dev) / MySQL (production)
- **Frontend**: Custom CSS (dark civic theme) + Vanilla JS
- **Fonts**: Playfair Display + DM Sans (Google Fonts)
- **Security**: CSRF, session auth, SHA-256 hashing, role-based access

---

## 👨‍💻 Production Deployment

```bash
# Set production settings
DEBUG=False
ALLOWED_HOSTS=['yourdomain.com']

# Collect static files
python manage.py collectstatic

# Use Gunicorn + Nginx
gunicorn ovs.wsgi:application --bind 0.0.0.0:8000
```

---

*Submitted to: Indra Chaudhary | Course: BSC.CSIT 5th Semester | March 2026*
