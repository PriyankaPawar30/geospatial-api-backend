#!/usr/bin/env python
"""
Test runner script for the Geospatial API project.
"""

import os
import sys
import subprocess
from pathlib import Path

def run_tests():
    """Run Django tests."""
    print("=" * 60)
    print("Geospatial API - Running Tests")
    print("=" * 60)
    
    # Change to backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'geospatial_api.settings')
    
    try:
        # Run Django tests
        result = subprocess.run([
            sys.executable, 'manage.py', 'test', 'locations', '--verbosity=2'
        ], check=True)
        
        print("\n" + "=" * 60)
        print("✅ All tests passed successfully!")
        print("=" * 60)
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code: {e.returncode}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
