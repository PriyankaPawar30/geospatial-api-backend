"""
Admin configuration for the Location model.
"""
from django.contrib import admin
from django.contrib.gis.admin import OSMGeoAdmin
from .models import Location


@admin.register(Location)
class LocationAdmin(OSMGeoAdmin):
    """
    Admin interface for Location model with OpenStreetMap integration.
    """
    
    list_display = [
        'name', 
        'latitude', 
        'longitude', 
        'created_at', 
        'updated_at'
    ]
    
    list_filter = [
        'created_at',
        'updated_at',
    ]
    
    search_fields = [
        'name',
        'description',
    ]
    
    readonly_fields = [
        'created_at',
        'updated_at',
        'point',  # Auto-generated from lat/lng
    ]
    
    fieldsets = (
        ('Location Information', {
            'fields': ('name', 'description')
        }),
        ('Coordinates', {
            'fields': ('latitude', 'longitude', 'point')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # OpenStreetMap settings for the map widget
    default_lat = 0
    default_lon = 0
    default_zoom = 2
