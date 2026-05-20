from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
	list_display = ('appointment_date', 'start_time', 'end_time', 'customer', 'barber', 'service', 'status')
	list_filter = ('status', 'appointment_date', 'barber')
	search_fields = ('customer__username', 'barber__username', 'service__name')
