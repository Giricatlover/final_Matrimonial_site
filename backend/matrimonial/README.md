# Matrimonial Backend (Django + DRF)

## Quick start
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
JWT login: `POST /api/users/login` → returns `access` and `refresh`.
