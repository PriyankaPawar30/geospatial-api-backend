"""
Tests for the Location model and API endpoints.
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.gis.geos import Point
from .models import Location


class LocationModelTest(TestCase):
    """Test cases for the Location model."""
    
    def setUp(self):
        """Set up test data."""
        self.location = Location.objects.create(
            name="Test Location",
            latitude=40.7128,
            longitude=-74.0060,
            description="Test description"
        )
    
    def test_location_creation(self):
        """Test that a location can be created."""
        self.assertEqual(self.location.name, "Test Location")
        self.assertEqual(self.location.latitude, 40.7128)
        self.assertEqual(self.location.longitude, -74.0060)
        self.assertEqual(self.location.description, "Test description")
    
    def test_point_field_auto_population(self):
        """Test that the point field is automatically populated."""
        expected_point = Point(-74.0060, 40.7128, srid=4326)
        self.assertEqual(self.location.point, expected_point)
    
    def test_string_representation(self):
        """Test the string representation of the location."""
        expected = "Test Location (40.7128, -74.0060)"
        self.assertEqual(str(self.location), expected)
    
    def test_coordinates_property(self):
        """Test the coordinates property."""
        expected = (40.7128, -74.0060)
        self.assertEqual(self.location.coordinates, expected)
    
    def test_distance_calculation(self):
        """Test distance calculation between locations."""
        location2 = Location.objects.create(
            name="Second Location",
            latitude=34.0522,
            longitude=-118.2437
        )
        
        distance = self.location.distance_to(location2)
        self.assertIsInstance(distance, float)
        self.assertGreater(distance, 0)


class LocationAPITest(APITestCase):
    """Test cases for the Location API endpoints."""
    
    def setUp(self):
        """Set up test data."""
        self.location_data = {
            'name': 'Test Location',
            'latitude': 40.7128,
            'longitude': -74.0060,
            'description': 'Test description'
        }
    
    def test_create_location_success(self):
        """Test successful location creation."""
        url = reverse('locations:create_location')
        response = self.client.post(url, self.location_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Location.objects.count(), 1)
        
        location = Location.objects.get()
        self.assertEqual(location.name, self.location_data['name'])
        self.assertEqual(location.latitude, self.location_data['latitude'])
        self.assertEqual(location.longitude, self.location_data['longitude'])
    
    def test_create_location_minimal_data(self):
        """Test location creation with minimal required data."""
        minimal_data = {
            'latitude': 40.7128,
            'longitude': -74.0060
        }
        
        url = reverse('locations:create_location')
        response = self.client.post(url, minimal_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Location.objects.count(), 1)
    
    def test_create_location_invalid_latitude(self):
        """Test location creation with invalid latitude."""
        invalid_data = self.location_data.copy()
        invalid_data['latitude'] = 91.0  # Invalid latitude
        
        url = reverse('locations:create_location')
        response = self.client.post(url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Location.objects.count(), 0)
    
    def test_create_location_invalid_longitude(self):
        """Test location creation with invalid longitude."""
        invalid_data = self.location_data.copy()
        invalid_data['longitude'] = 181.0  # Invalid longitude
        
        url = reverse('locations:create_location')
        response = self.client.post(url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Location.objects.count(), 0)
    
    def test_get_locations_empty(self):
        """Test getting locations when none exist."""
        url = reverse('locations:get_locations')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(len(response.data['results']), 0)
    
    def test_get_locations_with_data(self):
        """Test getting locations when data exists."""
        # Create test locations
        Location.objects.create(
            name="Location 1",
            latitude=40.7128,
            longitude=-74.0060
        )
        Location.objects.create(
            name="Location 2",
            latitude=34.0522,
            longitude=-118.2437
        )
        
        url = reverse('locations:get_locations')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_get_locations_with_search(self):
        """Test getting locations with search filter."""
        Location.objects.create(
            name="New York City",
            latitude=40.7128,
            longitude=-74.0060
        )
        Location.objects.create(
            name="Los Angeles",
            latitude=34.0522,
            longitude=-118.2437
        )
        
        url = reverse('locations:get_locations')
        response = self.client.get(url, {'search': 'New York'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['name'], 'New York City')
    
    def test_get_locations_with_coordinate_filter(self):
        """Test getting locations with coordinate range filter."""
        Location.objects.create(
            name="New York City",
            latitude=40.7128,
            longitude=-74.0060
        )
        Location.objects.create(
            name="Los Angeles",
            latitude=34.0522,
            longitude=-118.2437
        )
        
        url = reverse('locations:get_locations')
        response = self.client.get(url, {
            'min_latitude': 35.0,
            'max_latitude': 45.0
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['name'], 'New York City')
