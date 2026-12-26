from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from django.db.models import Q, F, Count
from .models import Event, Category
from .serializers import EventSerializer, CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
	queryset = Event.objects.all()
	serializer_class = EventSerializer
	permission_classes = [AllowAny]


class CategoryViewSet(viewsets.ModelViewSet):
	queryset = Category.objects.all()
	serializer_class = CategorySerializer
	permission_classes = [AllowAny]
