"""
URL configuration for the locations app.
"""
from django.urls import path
from . import views

app_name = 'locations'

urlpatterns = [
    # Simple API endpoints as requested
    path('locations/', views.get_locations, name='get_locations'),
    path('locations/create/', views.create_location, name='create_location'),
    
    # Advanced API endpoints with full CRUD operations
    path('locations/advanced/', views.LocationListCreateView.as_view(), name='location_list_create'),
    path('locations/advanced/<int:pk>/', views.LocationDetailView.as_view(), name='location_detail'),
]
