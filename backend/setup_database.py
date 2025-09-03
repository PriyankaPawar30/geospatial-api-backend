#!/usr/bin/env python
"""
Database setup script for the Geospatial API project.
This script helps set up the PostgreSQL database with PostGIS extension.
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def check_postgresql():
    """Check if PostgreSQL is installed and running."""
    print("Checking PostgreSQL installation...")
    
    # Check if psql command exists
    try:
        subprocess.run(['psql', '--version'], check=True, capture_output=True)
        print("✓ PostgreSQL is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("✗ PostgreSQL is not installed or not in PATH")
        print("Please install PostgreSQL from: https://www.postgresql.org/download/")
        return False

def create_database():
    """Create the database and PostGIS extension."""
    print("\nSetting up database...")
    
    # Database configuration
    db_name = "geospatial_db"
    db_user = "postgres"
    
    # Create database
    create_db_command = f'psql -U {db_user} -c "CREATE DATABASE {db_name};"'
    if not run_command(create_db_command, "Creating database"):
        print("Database might already exist, continuing...")
    
    # Create PostGIS extension
    create_extension_command = f'psql -U {db_user} -d {db_name} -c "CREATE EXTENSION IF NOT EXISTS postgis;"'
    if not run_command(create_extension_command, "Creating PostGIS extension"):
        return False
    
    print("✓ Database setup completed successfully")
    return True

def setup_django():
    """Set up Django project."""
    print("\nSetting up Django project...")
    
    # Change to backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    # Install requirements
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        return False
    
    # Create environment file if it doesn't exist
    env_file = backend_dir / ".env"
    if not env_file.exists():
        env_example = backend_dir / "env.example"
        if env_example.exists():
            import shutil
            shutil.copy(env_example, env_file)
            print("✓ Created .env file from template")
        else:
            print("⚠ Please create a .env file with your database configuration")
    
    # Run Django migrations
    if not run_command("python manage.py makemigrations", "Creating Django migrations"):
        return False
    
    if not run_command("python manage.py migrate", "Applying Django migrations"):
        return False
    
    print("✓ Django setup completed successfully")
    return True

def create_sample_data():
    """Create sample location data."""
    print("\nCreating sample data...")
    
    sample_locations = [
        {"name": "New York City", "latitude": 40.7128, "longitude": -74.0060, "description": "The Big Apple"},
        {"name": "Los Angeles", "latitude": 34.0522, "longitude": -118.2437, "description": "City of Angels"},
        {"name": "Chicago", "latitude": 41.8781, "longitude": -87.6298, "description": "Windy City"},
        {"name": "Houston", "latitude": 29.7604, "longitude": -95.3698, "description": "Space City"},
        {"name": "Phoenix", "latitude": 33.4484, "longitude": -112.0740, "description": "Valley of the Sun"},
        {"name": "Philadelphia", "latitude": 39.9526, "longitude": -75.1652, "description": "City of Brotherly Love"},
        {"name": "San Antonio", "latitude": 29.4241, "longitude": -98.4936, "description": "Alamo City"},
        {"name": "San Diego", "latitude": 32.7157, "longitude": -117.1611, "description": "America's Finest City"},
        {"name": "Dallas", "latitude": 32.7767, "longitude": -96.7970, "description": "Big D"},
        {"name": "San Jose", "latitude": 37.3382, "longitude": -121.8863, "description": "Capital of Silicon Valley"},
    ]
    
    # Create a Python script to add sample data
    script_content = f"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'geospatial_api.settings')
django.setup()

from locations.models import Location

# Clear existing data
Location.objects.all().delete()

# Create sample locations
locations = {sample_locations}

for loc_data in locations:
    Location.objects.create(**loc_data)
    print(f"Created location: {{loc_data['name']}}")

print(f"\\n✓ Created {{len(locations)}} sample locations")
"""
    
    script_file = Path("create_sample_data.py")
    with open(script_file, "w") as f:
        f.write(script_content)
    
    if run_command("python create_sample_data.py", "Creating sample location data"):
        script_file.unlink()  # Clean up the script file
        return True
    
    return False

def main():
    """Main setup function."""
    print("=" * 60)
    print("Geospatial API - Database Setup Script")
    print("=" * 60)
    
    # Check prerequisites
    if not check_postgresql():
        print("\n❌ Setup failed: PostgreSQL is required")
        sys.exit(1)
    
    # Setup database
    if not create_database():
        print("\n❌ Setup failed: Database creation failed")
        sys.exit(1)
    
    # Setup Django
    if not setup_django():
        print("\n❌ Setup failed: Django setup failed")
        sys.exit(1)
    
    # Create sample data
    create_sample_data()
    
    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Update your .env file with correct database credentials")
    print("2. Run: python manage.py runserver")
    print("3. Visit: http://localhost:8000/api/v1/locations/")
    print("4. Admin interface: http://localhost:8000/admin/")
    print("\nAPI Endpoints:")
    print("- POST /api/v1/locations/create/ (create location)")
    print("- GET /api/v1/locations/ (get all locations)")
    print("- GET /api/v1/locations/advanced/ (advanced CRUD)")

if __name__ == "__main__":
    main()
