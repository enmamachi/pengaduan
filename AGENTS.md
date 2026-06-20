# AGENTS.md — Internal Complaint Web App

## Project Context
Greenfield: FastAPI + SQLite + vanilla HTML/JS. No auth, internal/intranet only. Single-page complaint form with Cabang, Isi Pengaduan, Email (auto-detect + manual fallback).

## Commands
- **Run dev**: `uvicorn main:app --reload` (from project root)
- **Init DB**: `python -c "from database import init_db; init_db()"` (run once)
- **Test**: `pytest` (when tests exist)

## Key Files (to create)
- `main.py` — FastAPI app, routes: `POST /api/pengaduan`, `GET /api/pengaduan`
- `database.py` — SQLite init + CRUD (single `pengaduan` table)
- `static/index.html` — Form UI, email detection via Credential Management API / Contact Picker API
- `static/app.js` — Form submit, progressive email detection
- `static/style.css` — Minimal responsive styling

## Architecture Notes
- **Zero config DB**: SQLite file (`pengaduan.db`) in project root
- **Email detection priority**: 1) `navigator.credentials.get()` 2) `navigator.contacts.select()` (Android Chrome) 3) iOS WKWebView bridge 4) manual input
- **No migrations** — schema in `database.py` init
- **CORS**: allow all (internal only)

## Constraints from PRD
- No login page, no auth
- Internal network only
- Required fields: Cabang (string), Isi pengaduan (string)
- Email: optional, auto-detect from device account
- Response: show ticket ID on success

## Out of Scope (YAGNI)
- User management, roles, notifications, attachments, dashboard, exports, i18n