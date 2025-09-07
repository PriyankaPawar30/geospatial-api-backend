"""
Admin configuration for the Location model.
"""
from django.contrib import admin
try:
    from django.contrib.gis.admin import OSMGeoAdmin
except Exception:
    from django.contrib import admin as _admin
    class OSMGeoAdmin(_admin.ModelAdmin):
        pass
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
    ]
    
    fieldsets = (
        ('Location Information', {
            'fields': ('name', 'description')
        }),
        ('Coordinates', {
            'fields': ('latitude', 'longitude')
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
