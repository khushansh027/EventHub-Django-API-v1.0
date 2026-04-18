from rest_framework import serializers
from .models import Event, Reservation


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = '__all__'

    def validate(self, data):
        # When creating a new event, available_seats must equal total_seats
        if self.instance is None:
            if data.get('available_seats') != data.get('total_seats'):
                raise serializers.ValidationError(
                    "available_seats must equal total_seats when creating an event."
                )
        return data


class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation
        fields = '__all__'
        read_only_fields = ['status', 'created_at']

    def validate(self, data):
        event = data.get('event')
        seats_requested = data.get('seats_reserved')

        # Check 1: Event must be upcoming to accept reservations
        if event.status != 'upcoming':
            raise serializers.ValidationError(
                f"Cannot reserve seats for an event with status '{event.status}'. Only 'upcoming' events accept reservations."
            )

        # Check 2: Requested seats must be at least 1
        if seats_requested < 1:
            raise serializers.ValidationError("You must reserve at least 1 seat.")

        # Check 3: Enough seats must be available (overbooking check)
        if seats_requested > event.available_seats:
            raise serializers.ValidationError(
                f"Not enough seats available. Requested: {seats_requested}, Available: {event.available_seats}."
            )

        return data

    def create(self, validated_data):
        event = validated_data['event']
        seats_requested = validated_data['seats_reserved']

        # Deduct seats from event and save — both writes happen here together
        event.available_seats -= seats_requested
        event.save()

        # Now create and return the reservation
        return Reservation.objects.create(**validated_data)
