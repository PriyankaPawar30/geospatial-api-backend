## Geospatial API - Getting Started (Windows PowerShell)

These steps will run the project locally using Python venv and SQLite (no PostGIS required). Commands assume your shell is at the backend directory:

```powershell
cd "C:\source code\geospatial-api-backend\backend"
```

### 1) Create virtual environment
```powershell
python --version
python -m venv .venv
```

If PowerShell script execution is restricted, don’t activate; use the venv’s python directly in all commands below:

```powershell
.\.venv\Scripts\python -m pip install --upgrade pip setuptools wheel
```

### 2) Install dependencies
```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt --no-input
```

### 3) Configure environment (optional)
By default, the app uses SQLite. To force SQLite explicitly, you can create `.env` with:

```
USE_SQLITE=True
DEBUG=True
SECRET_KEY=dev-secret
```

### 4) Make and apply migrations
```powershell
.\.venv\Scripts\python manage.py makemigrations
.\.venv\Scripts\python manage.py migrate
```

### 5) Create a superuser (optional, for admin UI)
```powershell
.\.venv\Scripts\python manage.py createsuperuser
```

### 6) Run the development server
```powershell
.\.venv\Scripts\python manage.py runserver 0.0.0.0:8000
```

Open:
- Admin: `http://localhost:8000/admin/`
- API base: `http://localhost:8000/api/v1/`

### 7) Example API usage

Create a location (POST-only):
```powershell
curl -X POST http://localhost:8000/api/v1/locations/create/ ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Example\",\"latitude\":40.7128,\"longitude\":-74.0060,\"description\":\"Optional\"}"
```

List locations:
```powershell
curl "http://localhost:8000/api/v1/locations/"
```

Filter and search:
```powershell
curl "http://localhost:8000/api/v1/locations/?search=City"
curl "http://localhost:8000/api/v1/locations/?min_latitude=30&max_latitude=50"
curl "http://localhost:8000/api/v1/locations/?latitude=40.7&longitude=-74.0&radius_km=50"
```

Advanced CRUD endpoints:
```powershell
:: List / Create
curl "http://localhost:8000/api/v1/locations/advanced/"

:: Retrieve by ID
curl "http://localhost:8000/api/v1/locations/advanced/1/"

:: Update (example PATCH)
curl -X PATCH http://localhost:8000/api/v1/locations/advanced/1/ ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Updated\"}"

:: Delete
curl -X DELETE "http://localhost:8000/api/v1/locations/advanced/1/"
```

### 8) Switching to PostGIS (optional, later)
If you want to run with PostgreSQL + PostGIS locally:
- Install PostgreSQL and PostGIS
- Install GDAL/GEOS compatible with your Python
- In `geospatial_api/settings.py`, set `USE_SQLITE=False` and re-enable `django.contrib.gis`
- Restore the `PointField` in `locations/models.py` and adjust admin/views accordingly
- Update connection env vars (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`)
- Reinstall driver (already using `psycopg[binary]`), then run migrations


