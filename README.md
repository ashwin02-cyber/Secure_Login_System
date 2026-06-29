# Secure Login System

A Flask web application for secure user authentication with password hashing, input validation, session management, and optional two-factor authentication (2FA).

## Features

- **User registration** — Create accounts with validated username, email, and password
- **User login & logout** — Session-based authentication with optional "Remember me"
- **Password security** — Passwords hashed with bcrypt (never stored in plain text)
- **Input validation** — Server-side form validation via WTForms
- **SQL injection protection** — SQLAlchemy ORM with parameterized queries
- **CSRF protection** — Flask-WTF tokens on all forms
- **Session security** — HttpOnly cookies and Flask-Login session management
- **Two-factor authentication (optional)** — TOTP-based 2FA with QR code setup

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Flask |
| Database | SQLite + Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Password hashing | Flask-Bcrypt |
| Forms & CSRF | Flask-WTF, WTForms |
| 2FA | pyotp, qrcode |

## Project Structure

```
Secure_Login_System/
├── app.py                 # Application entry point
├── config.py              # Configuration settings
├── extensions.py          # Shared Flask extensions (db, bcrypt, login_manager)
├── requirements.txt       # Python dependencies
├── models/
│   └── user.py            # User database model
├── forms/
│   └── auth_forms.py      # Registration, login, and 2FA forms
├── routes/
│   ├── auth.py            # Register, login, logout
│   ├── main.py            # Home page and dashboard
│   └── two_factor.py      # 2FA setup, verify, disable
├── templates/             # HTML templates (Jinja2)
├── static/css/            # Stylesheets
└── database/              # SQLite database (created on first run)
```

## Requirements

- Python 3.10+
- pip

## Installation

1. **Clone or download the project**

   ```bash
   cd Secure_Login_System
   ```

2. **Create and activate a virtual environment**

   ```powershell
   # Windows
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

   ```bash
   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

```bash
python app.py
```

Open your browser at: **http://127.0.0.1:5000**

On first run, the app creates the SQLite database and `users` table automatically.

## Usage

### Register

1. Go to **Register** (`/register`)
2. Choose a username (letters, numbers, underscores; 3–50 characters)
3. Enter a valid email address
4. Use a password with at least 8 characters, including uppercase, lowercase, and a number

### Login

1. Go to **Login** (`/login`)
2. Enter your username and password
3. Optionally check **Remember me** for a longer session

### Dashboard

After signing in, visit **Dashboard** (`/dashboard`) to view account details and manage 2FA.

### Enable 2FA (Optional)

1. Sign in and open the dashboard
2. Click **Enable 2FA**
3. Scan the QR code with an authenticator app (Google Authenticator, Authy, etc.)
4. Enter the 6-digit code to confirm

On future logins, you will be prompted for a 2FA code after entering your password.

### Logout

Click **Logout** in the navigation bar to end your session.

## Routes

| URL | Method | Description | Auth required |
|-----|--------|-------------|---------------|
| `/` | GET | Home page | No |
| `/register` | GET, POST | Create account | No |
| `/login` | GET, POST | Sign in | No |
| `/logout` | GET | Sign out | No |
| `/dashboard` | GET | User dashboard | Yes |
| `/setup` | GET, POST | Enable 2FA | Yes |
| `/verify` | GET, POST | Verify 2FA code at login | No* |
| `/disable` | POST | Disable 2FA | Yes |

\* Used during the login flow when 2FA is enabled.

## Configuration

Settings are defined in `config.py`. For production, set a strong secret key:

```powershell
# Windows PowerShell
$env:SECRET_KEY = "your-long-random-secret-here"
```

```bash
# macOS / Linux
export SECRET_KEY="your-long-random-secret-here"
```

| Setting | Description |
|---------|-------------|
| `SECRET_KEY` | Signs sessions and CSRF tokens |
| `SQLALCHEMY_DATABASE_URI` | SQLite database path |
| `WTF_CSRF_ENABLED` | Enables CSRF protection on forms |
| `SESSION_COOKIE_HTTPONLY` | Prevents JavaScript access to session cookies |
| `REMEMBER_COOKIE_DURATION` | "Remember me" session length (14 days) |

## Database

User data is stored in:

```
database/database.db
```

The `users` table contains:

| Column | Description |
|--------|-------------|
| `id` | Primary key |
| `username` | Unique login name |
| `email` | Unique email address |
| `password` | Bcrypt password hash |
| `totp_secret` | 2FA secret (if enabled) |
| `is_2fa_enabled` | Whether 2FA is active |

> Passwords are hashed and cannot be recovered in plain text.

To reset the database during development, delete `database/database.db` and restart the app.

## Security Notes

- Passwords are hashed with **bcrypt** before storage
- All database queries use **SQLAlchemy ORM** (parameterized, not raw SQL)
- Forms include **CSRF tokens** to prevent cross-site request forgery
- Protected routes use the `@login_required` decorator
- 2FA uses **TOTP** (time-based one-time passwords)

## Development

Run with debug mode (enabled in `app.py`):

```bash
python app.py
```

> Disable `debug=True` before deploying to production.

## License

This project is for educational purposes.
