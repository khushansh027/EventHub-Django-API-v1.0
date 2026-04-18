from rest_framework.routers import DefaultRouter
from .views import EventViewSet, ReservationViewSet

# Router automatically generates all URLs for the ViewSets
# No need to manually write path() for list, create, retrieve, update, destroy
router = DefaultRouter()
router.register(r'events', EventViewSet, basename='event')
router.register(r'reservations', ReservationViewSet, basename='reservation')

urlpatterns = router.urls
