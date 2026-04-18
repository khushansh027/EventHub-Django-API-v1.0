from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    # ModelViewSet gives us list, create, retrieve, update, destroy for free
    serializer_class = EventSerializer

    def get_queryset(self):
        # Start with all events
        queryset = Event.objects.all()

        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Filter by venue
        venue_filter = self.request.query_params.get('venue')
        if venue_filter:
            queryset = queryset.filter(venue__icontains=venue_filter)

        return queryset


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer

    def get_queryset(self):
        # Start with all reservations
        queryset = Reservation.objects.all()

        # Filter by event_id
        event_id = self.request.query_params.get('event_id')
        if event_id:
            queryset = queryset.filter(event_id=event_id)

        return queryset

    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        # Get the reservation object based on the pk from the URL
        reservation = self.get_object()

        # check if already cancelled or not
        if reservation.status == 'cancelled':
            return Response(
                {"error": "This reservation is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Restore the seats back to the event
        event = reservation.event
        event.available_seats += reservation.seats_reserved
        event.save()

        # Mark reservation as cancelled
        reservation.status = 'cancelled'
        reservation.save()

        # Serialize the updated reservation data
        serializer = self.get_serializer(reservation)
        
        # Return the updated reservation data in the response
        return Response(serializer.data, status=status.HTTP_200_OK)
