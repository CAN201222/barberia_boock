from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from accounts.models import User
from accounts.serializers import UserSerializer
from services.models import Service
from services.serializers import ServiceSerializer

from .models import Appointment


class AppointmentReadSerializer(serializers.ModelSerializer):
    customer = UserSerializer(read_only=True)
    barber = UserSerializer(read_only=True)
    service = ServiceSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id',
            'customer',
            'barber',
            'service',
            'appointment_date',
            'start_time',
            'end_time',
            'status',
            'notes',
            'total_price',
            'created_at',
            'updated_at',
        ]


class AppointmentWriteSerializer(serializers.ModelSerializer):
    customer = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.ROLE_CUSTOMER),
        required=False,
    )
    barber = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(role=User.ROLE_BARBER))
    service = serializers.PrimaryKeyRelatedField(queryset=Service.objects.filter(is_active=True))

    class Meta:
        model = Appointment
        fields = ['id', 'customer', 'barber', 'service', 'appointment_date', 'start_time', 'status', 'notes']
        read_only_fields = ['id']

    def validate(self, attrs):
        request = self.context['request']
        user = request.user
        instance = self.instance
        is_admin = user.is_staff or user.role == User.ROLE_ADMIN

        customer = attrs.get('customer', getattr(instance, 'customer', None))
        barber = attrs.get('barber', getattr(instance, 'barber', None))
        service = attrs.get('service', getattr(instance, 'service', None))
        appointment_date = attrs.get('appointment_date', getattr(instance, 'appointment_date', None))
        start_time = attrs.get('start_time', getattr(instance, 'start_time', None))
        status_value = attrs.get('status', getattr(instance, 'status', Appointment.STATUS_SCHEDULED))

        if not is_admin:
            if user.role != User.ROLE_CUSTOMER:
                raise serializers.ValidationError('Solo los clientes o administradores pueden agendar o modificar citas.')
            if customer and customer != user:
                raise serializers.ValidationError({'customer': 'No puedes crear o modificar citas para otro cliente.'})
            attrs['customer'] = user
            customer = user
        elif customer is None:
            raise serializers.ValidationError({'customer': 'Debes indicar el cliente de la cita.'})

        if instance and instance.status == Appointment.STATUS_CANCELLED:
            raise serializers.ValidationError('No es posible modificar una cita cancelada.')

        candidate = Appointment(
            pk=instance.pk if instance else None,
            customer=customer,
            barber=barber,
            service=service,
            appointment_date=appointment_date,
            start_time=start_time,
            status=status_value,
            notes=attrs.get('notes', getattr(instance, 'notes', '')),
        )

        try:
            candidate.full_clean(exclude=['end_time', 'total_price'])
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.message_dict if hasattr(exc, 'message_dict') else exc.messages)

        return attrs