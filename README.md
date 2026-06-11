# Notes Management System — REST API

A secure, role-based Notes Management REST API built with **Python**, **Flask**, and **MySQL**. Supports JWT authentication, full CRUD for notes, tag management, admin controls, and reporting analytics.

---

## Features

- **JWT Authentication** — register, login, token refresh, password change
- **Notes CRUD** — create, read, update, delete with pagination and full-text search
- **Categories & Tags** — organize notes with categories and many-to-many tags
- **Pin & Archive** — pin important notes, archive old ones
- **Role-Based Access Control** — `user` and `admin` roles with protected routes
- **Admin Panel APIs** — manage users, toggle status, change roles, view platform stats
- **Reporting APIs** — notes by category, monthly breakdown, recent activity
- **Input Validation** — structured error responses with field-level messages
- **Normalized MySQL Schema** — indexed, relational design with cascading deletes

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Framework | Flask 3.0 |
| Database | MySQL (via SQLAlchemy ORM) |
| Auth | JWT (Flask-JWT-Extended) |
| Passwords | Bcrypt hashing |
| ORM | Flask-SQLAlchemy |

---

## Project Structure

```
notes-api/
├── app/
│   ├── __init__.py          # App factory
│   ├── config.py            # Environment configs
│   ├── models/
│   │   ├── user.py          # User model
│   │   └── note.py          # Note, Tag, note_tags models
│   ├── routes/
│   │   ├── auth.py          # /api/auth/*
│   │   ├── notes.py         # /api/notes/*
│   │   ├── admin.py         # /api/admin/*
│   │   └── reports.py       # /api/reports/*
│   └── utils/
│       └── validators.py    # Input validation + decorators
├── migrations/
│   └── schema.sql           # Raw SQL schema reference
├── run.py                   # Entry point + CLI commands
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Getting Started

### 1. Clone & set up environment

```bash
git clone https://github.com/YOUR_USERNAME/notes-management-api.git
cd notes-management-api

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and secret keys
```

### 3. Set up MySQL database

```bash
# Option A — using Flask CLI
flask init-db

# Option B — run SQL directly
mysql -u root -p < migrations/schema.sql
```

### 4. Seed admin user (optional)

```bash
flask seed-admin
# Creates: admin@notes.com / Admin@1234
```

### 5. Run the server

```bash
flask run
# Server starts at http://127.0.0.1:5000
```

---

## API Reference

### Auth — `/api/auth`

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/register` | Register new user | No |
| POST | `/login` | Login and get tokens | No |
| POST | `/refresh` | Get new access token | Refresh token |
| GET | `/me` | Get current user | Yes |
| PUT | `/change-password` | Update password | Yes |

### Notes — `/api/notes`

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| GET | `/` | List notes (paginated, filterable) | Yes |
| POST | `/` | Create a note | Yes |
| GET | `/<id>` | Get a single note | Yes |
| PUT | `/<id>` | Update a note | Yes |
| DELETE | `/<id>` | Delete a note | Yes |
| PATCH | `/<id>/pin` | Toggle pin | Yes |
| PATCH | `/<id>/archive` | Toggle archive | Yes |

**Query params for GET /api/notes:**
- `category` — filter by category
- `search` — full-text search in title/content
- `archived` — `true` to show archived notes
- `page`, `per_page` — pagination

### Admin — `/api/admin` *(admin role required)*

| Method | Endpoint | Description |
|---|---|---|
| GET | `/users` | List all users |
| GET | `/users/<id>` | Get a user |
| PATCH | `/users/<id>/toggle-status` | Activate/deactivate user |
| PATCH | `/users/<id>/role` | Change user role |
| DELETE | `/users/<id>` | Delete user |
| GET | `/stats` | Platform-wide stats |

### Reports — `/api/reports`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/summary` | User's note summary |
| GET | `/by-category` | Notes count per category |
| GET | `/monthly?year=2024` | Monthly breakdown by year |
| GET | `/activity` | Recently updated notes |

---

## Sample Requests

**Register**
```json
POST /api/auth/register
{
  "username": "amiti",
  "email": "amiti@example.com",
  "password": "secret123"
}
```

**Create Note**
```json
POST /api/notes
Authorization: Bearer <access_token>
{
  "title": "Flask JWT Notes",
  "content": "JWT authentication implementation details...",
  "category": "study",
  "tags": ["flask", "jwt", "python"],
  "is_pinned": true
}
```

**Monthly Report**
```
GET /api/reports/monthly?year=2024
Authorization: Bearer <access_token>
```

---

## Note Categories

`general` · `work` · `personal` · `study` · `ideas` · `todo`

---

## License

MIT
