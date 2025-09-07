"""
API views for Location model with geospatial data handling.
"""
from rest_framework import status, generics, filters
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
try:
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import Distance
    GIS_AVAILABLE = True
except Exception:
    GIS_AVAILABLE = False
from django.db.models import Q
from django.core.exceptions import ValidationError

from .models import Location
from .serializers import (
    LocationSerializer, 
    LocationCreateSerializer, 
    LocationListSerializer
)


class LocationPagination(PageNumberPagination):
    """
    Custom pagination for location listings.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class LocationListCreateView(generics.ListCreateAPIView):
    """
    API endpoint for listing and creating locations.
    
    GET: Retrieve all locations with optional filtering and pagination
    POST: Create a new location with latitude, longitude, and optional name
    """
    
    queryset = Location.objects.all()
    pagination_class = LocationPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'updated_at', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on request method.
        """
        if self.request.method == 'POST':
            return LocationCreateSerializer
        return LocationListSerializer
    
    def get_queryset(self):
        """
        Filter queryset based on query parameters.
        """
        queryset = super().get_queryset()
        
        # Filter by latitude range
        min_lat = self.request.query_params.get('min_latitude')
        max_lat = self.request.query_params.get('max_latitude')
        if min_lat is not None:
            try:
                queryset = queryset.filter(latitude__gte=float(min_lat))
            except ValueError:
                pass
        if max_lat is not None:
            try:
                queryset = queryset.filter(latitude__lte=float(max_lat))
            except ValueError:
                pass
        
        # Filter by longitude range
        min_lng = self.request.query_params.get('min_longitude')
        max_lng = self.request.query_params.get('max_longitude')
        if min_lng is not None:
            try:
                queryset = queryset.filter(longitude__gte=float(min_lng))
            except ValueError:
                pass
        if max_lng is not None:
            try:
                queryset = queryset.filter(longitude__lte=float(max_lng))
            except ValueError:
                pass
        
        # Filter by proximity to a point
        lat = self.request.query_params.get('latitude')
        lng = self.request.query_params.get('longitude')
        radius = self.request.query_params.get('radius_km')
        
        if lat and lng and radius:
            try:
                center_lat = float(lat)
                center_lng = float(lng)
                radius_km = float(radius)
                if GIS_AVAILABLE:
                    point = Point(center_lng, center_lat, srid=4326)
                    distance = Distance(km=radius_km)
                    queryset = queryset.filter(point__distance_lte=(point, distance))
                else:
                    # Fallback naive haversine filter in SQLite dev
                    from math import radians, sin, cos, asin, sqrt
                    def haversine(lat1, lon1, lat2, lon2):
                        R = 6371.0
                        dlat = radians(lat2 - lat1)
                        dlon = radians(lon2 - lon1)
                        a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
                        c = 2 * asin(sqrt(a))
                        return R * c
                    ids_in_radius = [
                        loc.id for loc in queryset.only('id', 'latitude', 'longitude')
                        if haversine(center_lat, center_lng, loc.latitude, loc.longitude) <= radius_km
                    ]
                    queryset = queryset.filter(id__in=ids_in_radius)
            except (ValueError, TypeError):
                pass
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """
        Create a new location with proper error handling.
        """
        serializer = self.get_serializer(data=request.data)
        
        if serializer.is_valid():
            try:
                location = serializer.save()
                response_serializer = LocationSerializer(location)
                return Response(
                    response_serializer.data,
                    status=status.HTTP_201_CREATED
                )
            except ValidationError as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response(
                    {'error': 'Failed to create location'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LocationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for retrieving, updating, or deleting a specific location.
    """
    
    queryset = Location.objects.all()
    serializer_class = LocationSerializer


@api_view(['POST'])
def create_location(request):
    """
    Simple POST endpoint to create a new location.
    
    Expected JSON payload:
    {
        "latitude": 40.7128,
        "longitude": -74.0060,
        "name": "New York City" (optional),
        "description": "Description" (optional)
    }
    """
    serializer = LocationCreateSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            location = serializer.save()
            response_serializer = LocationSerializer(location)
            return Response(
                {
                    'message': 'Location created successfully',
                    'data': response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': 'Failed to create location'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    return Response(
        {
            'error': 'Invalid data provided',
            'details': serializer.errors
        },
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['GET'])
def get_locations(request):
    """
    Simple GET endpoint to retrieve all locations.
    
    Query parameters:
    - search: Search in name and description
    - min_latitude, max_latitude: Filter by latitude range
    - min_longitude, max_longitude: Filter by longitude range
    - latitude, longitude, radius_km: Filter by proximity to a point
    - page: Page number for pagination
    - page_size: Number of items per page
    """
    queryset = Location.objects.all()
    
    # Apply search filter
    search = request.query_params.get('search')
    if search:
        queryset = queryset.filter(
            Q(name__icontains=search) | 
            Q(description__icontains=search)
        )
    
    # Apply coordinate range filters
    min_lat = request.query_params.get('min_latitude')
    max_lat = request.query_params.get('max_latitude')
    if min_lat is not None:
        try:
            queryset = queryset.filter(latitude__gte=float(min_lat))
        except ValueError:
            pass
    if max_lat is not None:
        try:
            queryset = queryset.filter(latitude__lte=float(max_lat))
        except ValueError:
            pass
    
    min_lng = request.query_params.get('min_longitude')
    max_lng = request.query_params.get('max_longitude')
    if min_lng is not None:
        try:
            queryset = queryset.filter(longitude__gte=float(min_lng))
        except ValueError:
            pass
    if max_lng is not None:
        try:
            queryset = queryset.filter(longitude__lte=float(max_lng))
        except ValueError:
            pass
    
    # Apply proximity filter
    lat = request.query_params.get('latitude')
    lng = request.query_params.get('longitude')
    radius = request.query_params.get('radius_km')
    
    if lat and lng and radius:
        try:
            center_lat = float(lat)
            center_lng = float(lng)
            radius_km = float(radius)
            if GIS_AVAILABLE:
                point = Point(center_lng, center_lat, srid=4326)
                distance = Distance(km=radius_km)
                queryset = queryset.filter(point__distance_lte=(point, distance))
            else:
                from math import radians, sin, cos, asin, sqrt
                def haversine(lat1, lon1, lat2, lon2):
                    R = 6371.0
                    dlat = radians(lat2 - lat1)
                    dlon = radians(lon2 - lon1)
                    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
                    c = 2 * asin(sqrt(a))
                    return R * c
                ids_in_radius = [
                    loc.id for loc in queryset.only('id', 'latitude', 'longitude')
                    if haversine(center_lat, center_lng, loc.latitude, loc.longitude) <= radius_km
                ]
                queryset = queryset.filter(id__in=ids_in_radius)
        except (ValueError, TypeError):
            pass
    
    # Apply pagination
    paginator = LocationPagination()
    page = paginator.paginate_queryset(queryset, request)
    
    if page is not None:
        serializer = LocationListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    # If no pagination, return all results
    serializer = LocationListSerializer(queryset, many=True)
    return Response(
        {
            'count': queryset.count(),
            'results': serializer.data
        },
        status=status.HTTP_200_OK
    )
