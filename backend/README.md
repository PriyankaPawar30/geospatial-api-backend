# Geospatial API - Django Backend

A Django REST API for storing and retrieving geospatial data (latitude and longitude coordinates) using PostgreSQL with PostGIS extension.

## Features

- **POST API**: Store latitude & longitude with optional name and description
- **GET API**: Retrieve stored locations with filtering and pagination
- **PostGIS Integration**: Efficient geospatial queries and spatial indexing
- **Data Validation**: Comprehensive validation for coordinate ranges
- **Admin Interface**: Django admin with OpenStreetMap integration
- **API Documentation**: Well-documented endpoints with examples

## Prerequisites

- Python 3.8+
- PostgreSQL 12+ with PostGIS extension
- pip (Python package manager)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL with PostGIS:**
   
   Install PostgreSQL and PostGIS extension:
   ```sql
   -- Connect to your PostgreSQL database
   CREATE DATABASE geospatial_db;
   \c geospatial_db;
   CREATE EXTENSION postgis;
   ```

5. **Configure environment variables:**
   
   Copy the example environment file:
   ```bash
   cp env.example .env
   ```
   
   Edit `.env` with your database credentials:
   ```
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DB_NAME=geospatial_db
   DB_USER=postgres
   DB_PASSWORD=your-password
   DB_HOST=localhost
   DB_PORT=5432
   ```

6. **Run database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create a superuser (optional):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/api/v1/`

## API Endpoints

### 1. Create Location (POST)

**Endpoint:** `POST /api/v1/locations/create/`

**Description:** Store a new location with latitude and longitude coordinates.

**Request Body:**
```json
{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "name": "New York City",
    "description": "The Big Apple"
}
```

**Response (201 Created):**
```json
{
    "message": "Location created successfully",
    "data": {
        "id": 1,
        "name": "New York City",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "description": "The Big Apple",
        "created_at": "2024-01-15T10:30:00Z",
        "updated_at": "2024-01-15T10:30:00Z"
    }
}
```

### 2. Get Locations (GET)

**Endpoint:** `GET /api/v1/locations/`

**Description:** Retrieve all stored locations with optional filtering and pagination.

**Query Parameters:**
- `search`: Search in name and description fields
- `min_latitude`, `max_latitude`: Filter by latitude range
- `min_longitude`, `max_longitude`: Filter by longitude range
- `latitude`, `longitude`, `radius_km`: Filter by proximity to a point
- `page`: Page number for pagination
- `page_size`: Number of items per page (max 100)

**Example Requests:**
```bash
# Get all locations
GET /api/v1/locations/

# Search for locations
GET /api/v1/locations/?search=New York

# Filter by coordinate range
GET /api/v1/locations/?min_latitude=40&max_latitude=41

# Find locations within 10km of a point
GET /api/v1/locations/?latitude=40.7128&longitude=-74.0060&radius_km=10

# Paginated results
GET /api/v1/locations/?page=1&page_size=10
```

**Response (200 OK):**
```json
{
    "count": 25,
    "next": "http://localhost:8000/api/v1/locations/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "name": "New York City",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "created_at": "2024-01-15T10:30:00Z"
        },
        {
            "id": 2,
            "name": "Los Angeles",
            "latitude": 34.0522,
            "longitude": -118.2437,
            "created_at": "2024-01-15T10:35:00Z"
        }
    ]
}
```

## Advanced API Endpoints

### 3. Advanced CRUD Operations

**List/Create:** `GET/POST /api/v1/locations/advanced/`
**Detail/Update/Delete:** `GET/PUT/PATCH/DELETE /api/v1/locations/advanced/{id}/`

These endpoints provide full CRUD operations with Django REST Framework features.

## Data Model

### Location Model

```python
class Location(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    point = models.PointField(srid=4326)  # PostGIS field
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

## Validation Rules

- **Latitude**: Must be between -90 and 90 degrees
- **Longitude**: Must be between -180 and 180 degrees
- **Name**: Optional, maximum 255 characters
- **Description**: Optional, unlimited text

## Admin Interface

Access the Django admin interface at `http://localhost:8000/admin/` to:
- View and manage locations
- See locations on an interactive map (OpenStreetMap)
- Perform bulk operations

## Testing the API

### Using curl

**Create a location:**
```bash
curl -X POST http://localhost:8000/api/v1/locations/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 40.7128,
    "longitude": -74.0060,
    "name": "New York City",
    "description": "The Big Apple"
  }'
```

**Get all locations:**
```bash
curl http://localhost:8000/api/v1/locations/
```

### Using Python requests

```python
import requests

# Create a location
response = requests.post('http://localhost:8000/api/v1/locations/create/', json={
    'latitude': 40.7128,
    'longitude': -74.0060,
    'name': 'New York City',
    'description': 'The Big Apple'
})
print(response.json())

# Get locations
response = requests.get('http://localhost:8000/api/v1/locations/')
print(response.json())
```

## Database Schema

The application uses PostgreSQL with PostGIS extension for efficient geospatial operations:

- **Spatial Indexing**: Automatic spatial indexing on the `point` field
- **Coordinate System**: WGS84 (SRID: 4326) for global compatibility
- **Performance**: Optimized for geospatial queries and proximity searches

## Error Handling

The API provides comprehensive error handling:

- **400 Bad Request**: Invalid data or validation errors
- **404 Not Found**: Location not found
- **500 Internal Server Error**: Server-side errors

Example error response:
```json
{
    "error": "Invalid data provided",
    "details": {
        "latitude": ["Latitude must be between -90 and 90 degrees."]
    }
}
```

## Development

### Running Tests
```bash
python manage.py test
```

### Database Migrations
```bash
# Create migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### Loading Sample Data
```bash
python manage.py shell
```

```python
from locations.models import Location

# Create sample locations
locations = [
    {'name': 'New York City', 'latitude': 40.7128, 'longitude': -74.0060},
    {'name': 'Los Angeles', 'latitude': 34.0522, 'longitude': -118.2437},
    {'name': 'Chicago', 'latitude': 41.8781, 'longitude': -87.6298},
    {'name': 'Houston', 'latitude': 29.7604, 'longitude': -95.3698},
    {'name': 'Phoenix', 'latitude': 33.4484, 'longitude': -112.0740},
]

for loc_data in locations:
    Location.objects.create(**loc_data)
```

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in environment variables
2. Use a production-ready database configuration
3. Configure proper CORS settings
4. Use a production WSGI server (e.g., Gunicorn)
5. Set up proper logging and monitoring

## License

This project is created for technical assignment purposes.

## Contact

For questions or support, please contact the development team.
