from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from events.views import EventViewSet, CategoryViewSet

router = DefaultRouter()
router.register('events', EventViewSet)
router.register('categories', CategoryViewSet)

urlpatterns = [
	path('admin/', admin.site.urls),
	path('api/', include(router.urls)),
	path('', include('internships.urls')),
]
