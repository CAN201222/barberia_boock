from datetime import datetime, timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Appointment(models.Model):
	STATUS_SCHEDULED = 'scheduled'
	STATUS_COMPLETED = 'completed'
	STATUS_CANCELLED = 'cancelled'

	STATUS_CHOICES = [
		(STATUS_SCHEDULED, 'Programada'),
		(STATUS_COMPLETED, 'Completada'),
		(STATUS_CANCELLED, 'Cancelada'),
	]

	customer = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name='customer_appointments',
	)
	barber = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.CASCADE,
		related_name='barber_appointments',
	)
	service = models.ForeignKey('services.Service', on_delete=models.PROTECT, related_name='appointments')
	appointment_date = models.DateField()
	start_time = models.TimeField()
	end_time = models.TimeField(blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_SCHEDULED)
	notes = models.TextField(blank=True)
	total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['appointment_date', 'start_time']

	def __str__(self):
		return (
			f'{self.customer} con {self.barber} '
			f'el {self.appointment_date} a las {self.start_time}'
		)

	def clean(self):
		if self.customer_id and self.customer.role != 'customer':
			raise ValidationError({'customer': 'La cita debe pertenecer a un cliente.'})

		if self.barber_id and self.barber.role != 'barber':
			raise ValidationError({'barber': 'La cita debe asignarse a un barbero.'})

		if self.service_id and not self.service.is_active:
			raise ValidationError({'service': 'El servicio no se encuentra disponible.'})

		if self.service_id and self.appointment_date and self.start_time and self.barber_id:
			start_dt = datetime.combine(self.appointment_date, self.start_time)
			end_dt = start_dt + timedelta(minutes=self.service.duration_minutes)
			self.end_time = end_dt.time()

			overlapping = Appointment.objects.filter(
				barber=self.barber,
				appointment_date=self.appointment_date,
			).exclude(status=self.STATUS_CANCELLED)

			if self.pk:
				overlapping = overlapping.exclude(pk=self.pk)

			for existing in overlapping:
				existing_start = datetime.combine(existing.appointment_date, existing.start_time)
				existing_end = datetime.combine(existing.appointment_date, existing.end_time)
				if start_dt < existing_end and end_dt > existing_start:
					raise ValidationError({'start_time': 'El horario no está disponible para este barbero.'})

	def save(self, *args, **kwargs):
		self.full_clean()
		self.total_price = self.service.price
		super().save(*args, **kwargs)
