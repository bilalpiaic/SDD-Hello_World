# Quickstart Guide: OAuth Authentication & Credentials Management

**Feature**: 001-oauth-authentication  
**Last Updated**: 2025-01-10  
**Estimated Setup Time**: 30-45 minutes

---

## Overview

This guide will help you set up the OAuth authentication system locally for development and testing. By the end, you'll have:
- ✅ PostgreSQL database running
- ✅ Backend API (FastAPI) serving auth endpoints
- ✅ Frontend (Next.js) with OAuth login
- ✅ Google OAuth configured
- ✅ Xero OAuth configured (optional for testing)
- ✅ All tests passing

---

## Prerequisites

### Required Software
- **Node.js** 20+ (for Next.js frontend)
- **Python** 3.12+ (for FastAPI backend)
- **PostgreSQL** 16+ (database)
- **Git** (version control)
- **UV** (Python package manager) - Install: `pip install uv`

### Optional Tools
- **Docker** (alternative for PostgreSQL)
- **Postman** or **Thunder Client** (API testing)
- **pgAdmin** or **TablePlus** (database GUI)

---

## Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/your-org/xero-chatbot.git
cd xero-chatbot

# Checkout feature branch
git checkout 001-oauth-authentication
```

---

## Step 2: Database Setup

### Option A: Install PostgreSQL Locally

**macOS (Homebrew)**:
```bash
brew install postgresql@16
brew services start postgresql@16
```

**Ubuntu/Debian**:
```bash
sudo apt update
sudo apt install postgresql-16 postgresql-contrib
sudo systemctl start postgresql
```

**Windows**:
Download and install from [PostgreSQL Downloads](https://www.postgresql.org/download/windows/)

### Option B: Use Docker

```bash
docker run --name xero-chatbot-db \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=xero_chatbot \
  -p 5432:5432 \
  -d postgres:16
```

### Create Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE xero_chatbot;

# Create user (optional)
CREATE USER xero_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE xero_chatbot TO xero_user;

# Exit
\q
```

---

## Step 3: OAuth Provider Setup

### Google OAuth Setup (15 minutes)

1. **Go to Google Cloud Console**: https://console.cloud.google.com

2. **Create New Project**:
   - Click "Select a project" → "New Project"
   - Name: "Xero Chatbot Dev"
   - Click "Create"

3. **Enable Google+ API**:
   - Navigate to "APIs & Services" → "Library"
   - Search for "Google+ API"
   - Click "Enable"

4. **Configure OAuth Consent Screen**:
   - Go to "APIs & Services" → "OAuth consent screen"
   - Choose "External" (for testing)
   - Fill in:
     - App name: "Xero Chatbot Dev"
     - User support email: your-email@example.com
     - Developer contact: your-email@example.com
   - Add scopes: `openid`, `profile`, `email`
   - Add test users: Add your Gmail address

5. **Create OAuth Credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Application type: "Web application"
   - Name: "Xero Chatbot Dev"
   - Authorized JavaScript origins:
     - `http://localhost:3000`
   - Authorized redirect URIs:
     - `http://localhost:3000/api/auth/callback/google`
     - `http://localhost:8000/api/auth/google/callback`
   - Click "Create"
   - **Save Client ID and Client Secret** (you'll need these)

### Xero OAuth Setup (Optional - 10 minutes)

1. **Go to Xero Developer Portal**: https://developer.xero.com/

2. **Create Account** (if needed):
   - Sign up with your email
   - Create a demo company (for testing)

3. **Create New App**:
   - Go to "My Apps" → "New app"
   - Name: "Xero Chatbot Dev"
   - Integration type: "Web app"
   - Company or application URL: `http://localhost:3000`
   - Redirect URI: `http://localhost:8000/api/auth/xero/callback`
   - Click "Create app"

4. **Get Credentials**:
   - Click your app name
   - **Save Client ID and Client Secret**

5. **Generate Scopes**:
   - In app settings, select scopes:
     - `offline_access`
     - `accounting.transactions`
     - `accounting.contacts`
     - `accounting.settings`
     - `accounting.reports.read`

---

## Step 4: Backend Setup

### Install Dependencies

```bash
cd backend

# Create virtual environment with UV
uv venv

# Activate virtual environment
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt
```

### Configure Environment Variables

```bash
# Create .env file
cp .env.example .env

# Edit .env
nano .env
```

**backend/.env**:
```bash
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/xero_chatbot

# Security
ENCRYPTION_MASTER_KEY=<generate-32-byte-hex-key>  # See below
JWT_SECRET=<generate-random-secret>  # See below

# Google OAuth
GOOGLE_CLIENT_ID=<your-google-client-id>
GOOGLE_CLIENT_SECRET=<your-google-client-secret>
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/google/callback

# Xero OAuth
XERO_CLIENT_ID=<your-xero-client-id>
XERO_CLIENT_SECRET=<your-xero-client-secret>
XERO_REDIRECT_URI=http://localhost:8000/api/auth/xero/callback

# CORS
CORS_ORIGINS=http://localhost:3000

# Environment
ENVIRONMENT=development
```

### Generate Secrets

```bash
# Generate ENCRYPTION_MASTER_KEY (32-byte hex)
python -c "import secrets; print(secrets.token_hex(32))"

# Generate JWT_SECRET
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Run Database Migrations

```bash
# Initialize Alembic (first time only)
alembic init database/migrations

# Create initial migration
alembic revision --autogenerate -m "Initial OAuth schema"

# Apply migrations
alembic upgrade head
```

### Start Backend Server

```bash
# Run development server
uvicorn app.main:app --reload --port 8000

# Server should start at: http://localhost:8000
# API docs available at: http://localhost:8000/docs
```

---

## Step 5: Frontend Setup

### Install Dependencies

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install
```

### Configure Environment Variables

```bash
# Create .env.local file
cp .env.local.example .env.local

# Edit .env.local
nano .env.local
```

**frontend/.env.local**:
```bash
# NextAuth.js
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=<generate-random-secret>  # Use: openssl rand -base64 32

# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000

# Google OAuth (same as backend)
GOOGLE_CLIENT_ID=<your-google-client-id>
GOOGLE_CLIENT_SECRET=<your-google-client-secret>
```

### Start Frontend Server

```bash
# Run development server
npm run dev

# Server should start at: http://localhost:3000
```

---

## Step 6: Verify Setup

### Backend Health Check

```bash
# Test backend is running
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy"}
```

### Frontend Health Check

Open browser: http://localhost:3000

You should see the login page with "Sign in with Google" button.

### Database Verification

```bash
# Connect to database
psql -U postgres -d xero_chatbot

# List tables
\dt

# Expected tables:
# users
# oauth_tokens
# sessions
# encryption_keys
# alembic_version

# Exit
\q
```

---

## Step 7: Run Tests

### Backend Tests

```bash
cd backend

# Run all tests
pytest -v

# Run specific test categories
pytest tests/contract/ -v           # Contract tests
pytest tests/integration/ -v        # Integration tests
pytest tests/unit/ -v               # Unit tests

# Run with coverage
pytest --cov=app --cov-report=html
```

### Frontend Tests

```bash
cd frontend

# Run unit tests
npm run test

# Run E2E tests (requires backend running)
npm run test:e2e
```

---

## Step 8: Manual Testing

### Test Google OAuth Flow

1. **Open Frontend**: http://localhost:3000
2. **Click "Sign in with Google"**
3. **Authorize with Google** (use test account)
4. **Should redirect to dashboard** with session cookie

### Test Session Management

```bash
# Get session (should have session cookie from login)
curl -b cookies.txt http://localhost:8000/api/auth/session

# Expected response:
# {
#   "user": {
#     "id": "uuid",
#     "email": "test@example.com",
#     "displayName": "Test User"
#   },
#   "xeroConnected": false,
#   "expiresAt": "2025-01-10T12:30:00Z"
# }
```

### Test Xero OAuth Flow

1. **Click "Connect Xero"** button in dashboard
2. **Authorize with Xero** (use demo company)
3. **Should return to dashboard** with Xero connected

### Test Logout

```bash
# Logout
curl -X POST -b cookies.txt http://localhost:8000/api/auth/logout

# Expected response:
# {"message": "Logged out successfully"}
```

---

## Troubleshooting

### Database Connection Error

**Problem**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
```bash
# Check PostgreSQL is running
# macOS:
brew services list

# Linux:
sudo systemctl status postgresql

# Check DATABASE_URL in .env
echo $DATABASE_URL
```

### OAuth Redirect URI Mismatch

**Problem**: `redirect_uri_mismatch` error from Google

**Solution**:
- Verify redirect URIs in Google Cloud Console match exactly
- Backend: `http://localhost:8000/api/auth/google/callback`
- Frontend: `http://localhost:3000/api/auth/callback/google`
- No trailing slashes!

### Token Encryption Error

**Problem**: `cryptography.fernet.InvalidToken`

**Solution**:
```bash
# Regenerate ENCRYPTION_MASTER_KEY
python -c "import secrets; print(secrets.token_hex(32))"

# Update .env
# Clear database and restart:
psql -U postgres -d xero_chatbot -c "TRUNCATE users, oauth_tokens, sessions, encryption_keys CASCADE;"
```

### CORS Error in Browser

**Problem**: `Access to fetch blocked by CORS policy`

**Solution**:
```python
# In backend/app/main.py, verify CORS config:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Migration Error

**Problem**: `alembic.util.exc.CommandError: Target database is not up to date`

**Solution**:
```bash
# Reset database
alembic downgrade base
alembic upgrade head

# Or recreate database
dropdb xero_chatbot
createdb xero_chatbot
alembic upgrade head
```

---

## Development Workflow

### Daily Startup

```bash
# Terminal 1: Database (if using Docker)
docker start xero-chatbot-db

# Terminal 2: Backend
cd backend
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
uvicorn app.main:app --reload

# Terminal 3: Frontend
cd frontend
npm run dev
```

### Running Tests During Development

```bash
# Backend (in backend/ directory)
pytest tests/ -v --cov

# Frontend (in frontend/ directory)
npm run test -- --watch
```

### Database Management

```bash
# Create new migration
alembic revision --autogenerate -m "Add new field"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View current version
alembic current
```

---

## API Endpoints Reference

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/auth/google/login` | Initiate Google OAuth | No |
| GET | `/api/auth/google/callback` | Google OAuth callback | No |
| POST | `/api/auth/xero/authorize` | Initiate Xero OAuth | Yes |
| GET | `/api/auth/xero/callback` | Xero OAuth callback | Yes |
| GET | `/api/auth/session` | Get current session | Yes |
| POST | `/api/auth/logout` | Logout user | Yes |

### Testing with curl

```bash
# Initiate Google OAuth (returns redirect URL)
curl http://localhost:8000/api/auth/google/login

# Get session (requires session cookie)
curl -H "Cookie: session_token=<token>" \
     http://localhost:8000/api/auth/session

# Logout
curl -X POST \
     -H "Cookie: session_token=<token>" \
     http://localhost:8000/api/auth/logout
```

---

## Performance Benchmarks

### Expected Performance Targets

| Operation | Target | How to Test |
|-----------|--------|-------------|
| Session validation | < 100ms | `curl -w "%{time_total}\n"` |
| OAuth flow (complete) | < 3s | Browser DevTools Network tab |
| Token encryption | < 10ms | `pytest tests/performance/` |
| Token refresh | < 500ms | Backend integration test |

### Running Performance Tests

```bash
cd backend

# Run performance test suite
pytest tests/performance/ -v

# Run specific performance test
pytest tests/performance/test_session_perf.py -v
```

---

## Security Checklist

Before moving to production, verify:

- [ ] HTTPS enabled (TLS 1.2+)
- [ ] OAuth credentials not in version control
- [ ] ENCRYPTION_MASTER_KEY stored in secrets manager (AWS Secrets Manager)
- [ ] JWT_SECRET is cryptographically random (32+ bytes)
- [ ] CORS origins restricted to production domains
- [ ] Session cookies use Secure and SameSite flags
- [ ] Rate limiting enabled on auth endpoints
- [ ] SQL injection protection (parameterized queries)
- [ ] XSS protection (input sanitization)
- [ ] CSRF protection enabled
- [ ] Security headers configured (CSP, X-Frame-Options, etc.)
- [ ] Dependency vulnerabilities checked (`safety check`, `npm audit`)

---

## Next Steps

After completing this quickstart:

1. **Run Full Test Suite**: Ensure all tests pass
   ```bash
   # Backend
   cd backend && pytest -v --cov
   
   # Frontend
   cd frontend && npm run test
   ```

2. **Review Documentation**:
   - Read `specs/oauth-authentication/plan.md` for architecture
   - Review `specs/oauth-authentication/data-model.md` for database schema
   - Check API contracts in `specs/oauth-authentication/contracts/`

3. **Start Implementation**: Follow `specs/oauth-authentication/tasks.md`

4. **Join Development**:
   - Review open tasks in project board
   - Pick a task from the backlog
   - Create feature branch
   - Follow TDD approach (test → implement → refactor)

---

## Useful Commands

### Database

```bash
# Backup database
pg_dump -U postgres xero_chatbot > backup.sql

# Restore database
psql -U postgres xero_chatbot < backup.sql

# Reset database
dropdb xero_chatbot && createdb xero_chatbot
alembic upgrade head
```

### Logs

```bash
# Backend logs (with uvicorn)
uvicorn app.main:app --reload --log-level debug

# Frontend logs
npm run dev -- --debug

# Database logs (PostgreSQL)
tail -f /usr/local/var/log/postgresql@16.log  # macOS
tail -f /var/log/postgresql/postgresql-16-main.log  # Linux
```

### Code Quality

```bash
# Backend linting
ruff check backend/

# Backend formatting
ruff format backend/

# Frontend linting
npm run lint

# Frontend formatting
npm run format

# Type checking
npm run type-check
```

---

## Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [NextAuth.js Docs](https://next-auth.js.org/)
- [Authlib Docs](https://docs.authlib.org/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)

### OAuth References
- [Google OAuth 2.0](https://developers.google.com/identity/protocols/oauth2)
- [Xero OAuth 2.0](https://developer.xero.com/documentation/guides/oauth2/overview)
- [OAuth 2.0 RFC](https://tools.ietf.org/html/rfc6749)

### Security
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [JWT Best Practices](https://tools.ietf.org/html/rfc8725)
- [GDPR.eu](https://gdpr.eu/)

---

## Support

### Getting Help

1. **Check Troubleshooting Section** (above)
2. **Review GitHub Issues**: Search existing issues
3. **Ask Team**: Post in Slack #dev channel
4. **Create Issue**: Provide error logs and steps to reproduce

### Reporting Bugs

Include in bug report:
- Operating system and version
- Python version (`python --version`)
- Node.js version (`node --version`)
- Error message and stack trace
- Steps to reproduce
- Expected vs actual behavior

---

**Quickstart Complete!** 🎉

You now have a fully functional OAuth authentication system running locally. Happy coding!
