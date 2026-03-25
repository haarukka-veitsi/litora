# Litora 🌊📚

Book club management app.

## Stack

| | |
|---|---|
| Backend | Django 5, DRF, django-allauth, Celery |
| Database | PostgreSQL 16 |
| Queue | Redis |
| Frontend | Vue 3, Pinia, TailwindCSS, Vite |

---

## Local development

### 1. Configure

```bash
cp .env.example .env
# Edit DJANGO_SECRET_KEY — everything else works as-is
```

### 2. Start infrastructure

```bash
docker compose up
# PostgreSQL → localhost:5432
# Redis      → localhost:6379
```

### 3. Backend

```bash
cd backend

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver     # → http://localhost:8000
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev                    # → http://localhost:5173
```

### 5. Celery (optional — for invitation emails)

```bash
cd backend
source .venv/bin/activate
celery -A config worker -l info
```

---

## Useful commands

```bash
docker compose down          # stop infra
docker compose down -v       # stop + wipe DB data

python manage.py makemigrations
python manage.py migrate
python manage.py shell

# API docs (Swagger)
open http://localhost:8000/api/docs/

# Django admin
open http://localhost:8000/admin/
```

---

## Google OAuth (optional)

1. [Google Cloud Console](https://console.cloud.google.com/) → create OAuth 2.0 credentials
2. Add redirect URI: `http://localhost:8000/api/auth/social/google/callback/`
3. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `.env`
4. Django Admin → Sites → domain: `localhost`
5. Django Admin → Social Applications → add Google app

---

## Book status flow

```
archived ──┐
           ↓
        suggested   ← any member
           ↓  admin opens voting
          voting
           ↓  admin closes session
   winner→ current   losers→ archived
           ↓  admin marks done
        finished    → members rate 1–5 ★
```
