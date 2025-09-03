"""
Location model for storing geospatial data with latitude and longitude coordinates.
"""
from django.contrib.gis.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Location(models.Model):
    """
    Model to store location data with geospatial coordinates.
    
    This model uses PostGIS PointField to efficiently store and query
    latitude and longitude coordinates with optional name and description.
    """
    
    name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Optional name for the location"
    )
    
    latitude = models.FloatField(
        validators=[
            MinValueValidator(-90.0, message="Latitude must be between -90 and 90 degrees"),
            MaxValueValidator(90.0, message="Latitude must be between -90 and 90 degrees")
        ],
        help_text="Latitude coordinate (-90 to 90 degrees)"
    )
    
    longitude = models.FloatField(
        validators=[
            MinValueValidator(-180.0, message="Longitude must be between -180 and 180 degrees"),
            MaxValueValidator(180.0, message="Longitude must be between -180 and 180 degrees")
        ],
        help_text="Longitude coordinate (-180 to 180 degrees)"
    )
    
    # PostGIS PointField for efficient geospatial queries
    point = models.PointField(
        srid=4326,  # WGS84 coordinate system
        help_text="PostGIS Point geometry for spatial queries"
    )
    
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Optional description of the location"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the location was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the location was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['created_at']),
        ]
    
    def save(self, *args, **kwargs):
        """
        Override save method to automatically populate the PostGIS point field
        from latitude and longitude coordinates.
        """
        from django.contrib.gis.geos import Point
        
        # Create Point geometry from lat/lng coordinates
        self.point = Point(self.longitude, self.latitude, srid=4326)
        super().save(*args, **kwargs)
    
    def __str__(self):
        """String representation of the location."""
        if self.name:
            return f"{self.name} ({self.latitude}, {self.longitude})"
        return f"Location ({self.latitude}, {self.longitude})"
    
    @property
    def coordinates(self):
        """Return coordinates as a tuple (latitude, longitude)."""
        return (self.latitude, self.longitude)
    
    def distance_to(self, other_location):
        """
        Calculate distance to another location in kilometers.
        
        Args:
            other_location (Location): Another Location instance
            
        Returns:
            float: Distance in kilometers
        """
        from django.contrib.gis.measure import Distance
        
        if not isinstance(other_location, Location):
            raise ValueError("other_location must be a Location instance")
        
        # Calculate distance using PostGIS
        distance = self.point.distance(other_location.point)
        return Distance(km=distance).km
