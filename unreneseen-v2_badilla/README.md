# Unreneseen (final project)

A social network prototype that does not track people. The **midterm** was a front end only (HTML, CSS, JavaScript, localStorage).
The **final** keeps the same pages and adds a **FastAPI** back end with **authentication (JWT)**, **authorization** and **documentation**.

## How to run
```
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Then open:

| URL | What |
| --- | --- |
| http://127.0.0.1:8000/ | the website |
| http://127.0.0.1:8000/docs | interactive API docs (Swagger UI) |
| http://127.0.0.1:8000/redoc | API docs (ReDoc) |

The **first account you sign up becomes the admin**. Optional environment variables: `SECRET_KEY` (signs the tokens, set your own) and `TOKEN_MINUTES` (default 60).

## Folder structure
```
.
├── index.html
├── pages/            login, signup, feed, profile, privacy, about
├── src/css/style.css
├── src/js/main.js    front end logic, now calls the API with fetch()
├── assets/img/
└── backend/
    ├── requirements.txt
    └── app/
        ├── main.py       app, docs text, serves the website
        ├── database.py   SQLite + SQLModel engine
        ├── models.py     User, Post, Like tables
        ├── schemas.py    request/response shapes + validation
        ├── security.py   password hashing + JWT create/decode
        ├── deps.py       get_current_user, require_admin
        └── routers/      auth.py, users.py, posts.py
```

## Authentication (who are you?)
1. `POST /api/auth/signup` creates the account. The password is hashed with PBKDF2-SHA256 and a random salt. The real password is never stored.
2. `POST /api/auth/login` checks the password and returns a **JWT** (`access_token`). It contains the username, the role and an expiry time, and is signed with `SECRET_KEY`.
3. The front end keeps the token in `sessionStorage` and sends `Authorization: Bearer <token>` on every request (`api()` in `main.js`).
4. `get_current_user` in `deps.py` checks the signature and expiry on every protected route. A bad or expired token gives **401**, and the front end sends you to the login page.

## Authorization (what can you do?)
| Rule | Status if broken |
| --- | --- |
| Feed, posting, liking, profile need a valid token | 401 |
| You can only delete **your own** post | 403 |
| Admins can delete **any** post | (allowed) |
| `/api/admin/*` is for admins only | 403 |
| One like per person per post (like again = unlike) | (toggle) |

The role is read from the database on every request, not trusted from the token.

## API endpoints
| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/api/auth/signup` | none | create account |
| POST | `/api/auth/login` | none | form data `username`, `password`, returns JWT |
| GET | `/api/users/me` | user | my profile and post count |
| PUT | `/api/users/me` | user | edit display name and bio |
| DELETE | `/api/users/me` | user | delete my account, posts and likes |
| GET | `/api/posts` | user | feed, newest first |
| POST | `/api/posts` | user | new post (1 to 280 characters) |
| DELETE | `/api/posts/{id}` | owner or admin | delete a post |
| POST | `/api/posts/{id}/like` | user | like or unlike |
| GET | `/api/admin/users` | admin | list users |
| DELETE | `/api/admin/users/{id}` | admin | delete a user |

Errors come back as `{"detail": "message"}` with the status codes 400, 401, 403, 404, 409 or 422.
To try protected routes in `/docs`: sign up, click **Authorize**, enter username and password.

## Security notes
- Post text is escaped in `safe()` on the page, so people cannot inject HTML.
- Only `pages/`, `src/` and `assets/` are served as static files, not `backend/` or the database.
- Not production ready: no HTTPS, no rate limiting on login, no refresh tokens, and the default `SECRET_KEY` is only for demos.

## Known limitations / ideas for later
Images in posts, comments, messages, follow system, refresh tokens, password reset, a page for the admin.

## Topics from the course (midterm, still used)
HTML structure, headings, lists, images, `<div>`, anchors with `id`, inline / internal / external CSS, text styling, box model and flexbox. See the comments in each page and in `style.css`.
