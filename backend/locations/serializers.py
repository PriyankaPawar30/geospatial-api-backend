"""
Serializers for the Location model API endpoints.
"""
from rest_framework import serializers
from .models import Location


class LocationSerializer(serializers.ModelSerializer):
    """
    Serializer for Location model with validation for geospatial data.
    """
    
    class Meta:
        model = Location
        fields = [
            'id',
            'name',
            'latitude',
            'longitude',
            'description',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_latitude(self, value):
        """
        Validate latitude is within valid range.
        """
        if not -90 <= value <= 90:
            raise serializers.ValidationError(
                "Latitude must be between -90 and 90 degrees."
            )
        return value
    
    def validate_longitude(self, value):
        """
        Validate longitude is within valid range.
        """
        if not -180 <= value <= 180:
            raise serializers.ValidationError(
                "Longitude must be between -180 and 180 degrees."
            )
        return value
    
    def validate(self, data):
        """
        Cross-field validation for location data.
        """
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        # Check if both coordinates are provided
        if latitude is None or longitude is None:
            raise serializers.ValidationError(
                "Both latitude and longitude are required."
            )
        
        return data


class LocationCreateSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for creating new locations.
    """
    
    class Meta:
        model = Location
        fields = ['name', 'latitude', 'longitude', 'description']
    
    def validate_latitude(self, value):
        """Validate latitude range."""
        if not -90 <= value <= 90:
            raise serializers.ValidationError(
                "Latitude must be between -90 and 90 degrees."
            )
        return value
    
    def validate_longitude(self, value):
        """Validate longitude range."""
        if not -180 <= value <= 180:
            raise serializers.ValidationError(
                "Longitude must be between -180 and 180 degrees."
            )
        return value


class LocationListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for listing locations.
    """
    
    class Meta:
        model = Location
        fields = [
            'id',
            'name',
            'latitude',
            'longitude',
            'created_at'
        ]
