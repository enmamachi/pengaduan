# Implementation Plan: Internal Complaint Web App

## Overview
FastAPI + SQLite + Vanilla HTML/JS — No auth, internal only, progressive email detection.

---

## Phase 1: Backend Foundation (FastAPI + SQLite)

### Step 1.1: Create `database.py`
- SQLite connection with `sqlite3` (stdlib, no deps)
- `init_db()` — create `pengaduan` table with indexes
- CRUD: `create_pengaduan()`, `get_all_pengaduan()`
- Context manager for connections
- **Security**: Parameterized queries only (no SQL injection)
- **Performance**: Single file, WAL mode, connection pooling not needed (low concurrency)

### Step 1.2: Create `main.py`
- FastAPI app with CORS middleware (allow all origins — internal only)
- Pydantic v2 models: `PengaduanCreate`, `PengaduanResponse`
- Routes:
  - `POST /api/pengaduan` — validate, insert, return `{id, ticket_number}`
  - `GET /api/pengaduan` — list all (admin/internal)
- **Security**: Input validation via Pydantic, max length limits, sanitize HTML
- **Performance**: Async endpoints, but SQLite is sync — use `run_in_threadpool` or keep sync

### Step 1.3: Init DB & Test
```bash
python -c "from database import init_db; init_db()"
uvicorn main:app --reload
# Test with curl or browser
```

---

## Phase 2: Frontend — Attractive, Responsive, Lightweight

### Step 2.1: Create `static/style.css`
- **Lightweight**: < 3KB gzipped, no framework, CSS custom properties
- **Attractive**: Clean hierarchy, subtle shadows, smooth transitions
- **Responsive**: Mobile-first, fluid typography (`clamp()`), flex/grid
- **Accessible**: Focus visible, contrast AA, reduced motion
- **States**: Loading, success, error, empty

### Step 2.2: Create `static/index.html`
- Semantic HTML5: `<form>`, `<label>`, `<textarea>`, `<input type="email">`
- Email field: `autocomplete="email"` + placeholder "Akan terdeteksi otomatis..."
- Hidden ticket ID display area (show on success)
- **Security**: CSP meta tag, no inline scripts
- **Performance**: Preconnect to self, defer JS, inline critical CSS (optional)

### Step 2.3: Create `static/app.js`
- **Progressive Email Detection** (priority order):
  1. `navigator.credentials.get({password: true})` — Credential Management API
  2. `navigator.contacts.select(['email'])` — Contact Picker API (Android Chrome)
  3. iOS WKWebView bridge check (`window.webkit?.messageHandlers`)
  4. Fallback: manual input (field stays editable)
- Form submit: `fetch('/api/pengaduan', {method: 'POST', body: JSON})`
- Loading state: disable button, show spinner
- Success: show ticket number, reset form (keep email)
- Error: inline message, focus first invalid field
- **Lightweight**: < 5KB, no deps, vanilla ES6+, IIFE module pattern

---

## Phase 3: Security Hardening

### Step 3.1: Input Validation & Sanitization
- Backend: Pydantic `max_length`, regex for cabang, strip HTML from `isi_pengaduan`
- Frontend: `maxlength` attributes, client-side validation mirror
- Rate limiting: Simple in-memory (or skip — internal only)

### Step 3.2: Headers & CSP
- FastAPI: `SecurityMiddleware` (starlette) for HSTS, X-Frame-Options, CSP
- CSP: `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'`

### Step 3.3: SQLite Safety
- WAL mode (`PRAGMA journal_mode=WAL`)
- `PRAGMA busy_timeout=5000`
- Parameterized queries only

---

## Phase 4: Performance & Polish

### Step 4.1: Lightweight Optimizations
- Enable gzip via `uvicorn --proxy-headers` (or nginx in prod)
- SQLite: `PRAGMA synchronous=NORMAL`, `PRAGMA cache_size=-32768`
- Static files: `StaticFiles` with cache headers

### Step 4.2: UX Polish
- Toast notification for success/error
- Auto-focus first field on load
- Keyboard: Enter submits, Escape closes toast
- Success: show ticket ID with copy button

### Step 4.3: Accessibility Audit
- Labels linked to inputs
- ARIA live region for toast
- Focus trap not needed (single page)
- Color contrast check

---

## Phase 5: Verification Checklist

| Criteria | Verify |
|----------|--------|
| **Menarik** | Clean visual hierarchy, smooth transitions, consistent spacing |
| **Aman** | No SQLi, XSS, CSRF (internal), input validation, CSP headers |
| **Responsif** | Works 320px–1920px, touch targets 44px, fluid type |
| **Ringan** | < 50KB total (HTML+CSS+JS), < 100ms TTI on 3G, no deps |
| **Email Detect** | Works on Android Chrome (Contact Picker), fallback manual |

---

## File Structure (Final)
```
F:\00\test1\
├── main.py              # FastAPI app
├── database.py          # SQLite CRUD
├── static/
│   ├── index.html       # Form page
│   ├── app.js           # Email detection + submit
│   └── style.css        # Styling
├── pengaduan.db         # SQLite (auto-created)
├── PRD.txt
├── AGENTS.md
└── IMPLEMENTATION_PLAN.md
```

---

## Next Steps (Execute in Order)
1. `database.py` → `main.py` → test API
2. `static/style.css` → `static/index.html` → `static/app.js`
3. Integration test end-to-end
4. Security/performance audit
5. Polish & ship