# CareerCompass — Student Resume & Career Management

A Django app for student profiles, resume drafts, template selection, PDF export, ATS-style checks and career guidance.

## Features
- Student registration, login and private student workspace.
- Student profile, education, skills, projects, certifications and experience.
- Create, edit and delete resumes; profile records can be added, edited and deleted.
- Resume drafts with target role, summary, objective and selectable template.
- Template gallery and preview layout styles (modern, classic, creative).
- A4 PDF resume download.
- ATS-style PDF/DOCX/TXT extraction, heuristic score, missing-section list and suggestions.
- Gemini career helper when configured; offline fallback guidance without an API key.
- Admin dashboard and Django admin.

## Important limitations
- ATS score is a heuristic checklist, not a proprietary ATS simulator or selection guarantee.
- Gemini is optional; without a key, fallback guidance is used.
- Template preview has layout variants; PDF export currently uses a clean single-column layout for all templates. Full template-specific PDF rendering, drag-and-drop ordering, scanned-PDF OCR, semantic job-description matching and email verification are not included.
- Scanned/image-only PDFs cannot be text-extracted.
- This is a local development project. Harden settings, HTTPS, rate limits, backups and privacy controls before public deployment.

## Requirements
Python 3.11 or 3.12 recommended; Windows 10/11; PowerShell. PostgreSQL is NOT required locally; SQLite is the default.

## Windows setup
Open PowerShell in the folder containing `manage.py` and `requirements.txt`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If activation is blocked:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Edit `.env` and replace `SECRET_KEY` with a long random secret. Keep `DB_ENGINE=sqlite`. No PostgreSQL installation or database creation is required.

Create tables and starter templates:
```powershell
python manage.py migrate --run-syncdb
python manage.py seed_templates
python manage.py createsuperuser
```

Run:
```powershell
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Optional Gemini AI
Create a key in Google AI Studio and add it to `.env` as `GEMINI_API_KEY=...`. Keep it private. If a key was included in a shared ZIP or public repository, revoke it and create a new one. Leave blank to use offline fallback guidance.

## Optional PostgreSQL
Install PostgreSQL and the `psycopg` driver, set `DB_ENGINE=postgresql`, and configure `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT`.

## Routes
`/register/`, `/login/`, `/dashboard/`, `/profile/`, `/resumes/`, `/templates/`, `/ats/`, `/career/`, `/admin-dashboard/`, `/admin/`.

## Checks
```powershell
python manage.py check
python manage.py test
```
