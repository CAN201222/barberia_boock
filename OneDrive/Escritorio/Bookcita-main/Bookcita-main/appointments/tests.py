from datetime import date, timedelta

from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from services.models import Service

from .models import Appointment


class AppointmentApiTests(APITestCase):
	def setUp(self):
		self.customer = User.objects.create_user(
			username='cliente',
			password='ClaveSegura123',
			role=User.ROLE_CUSTOMER,
		)
		self.barber = User.objects.create_user(
			username='barbero',
			password='ClaveSegura123',
			role=User.ROLE_BARBER,
		)
		self.service = Service.objects.create(
			name='Corte clásico',
			price='25.00',
			duration_minutes=45,
		)
		token = Token.objects.create(user=self.customer)
		self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')

	def test_prevents_overlapping_appointments(self):
		appointment_date = date.today() + timedelta(days=1)
		Appointment.objects.create(
			customer=self.customer,
			barber=self.barber,
			service=self.service,
			appointment_date=appointment_date,
			start_time='10:00',
		)

		response = self.client.post(
			'/api/appointments/',
			{
				'barber': self.barber.id,
				'service': self.service.id,
				'appointment_date': appointment_date.isoformat(),
				'start_time': '10:15',
				'notes': 'Intento solapado',
			},
			format='json',
		)

		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		self.assertIn('start_time', response.data)

	def test_availability_endpoint_reports_unavailable_slot(self):
		appointment_date = date.today() + timedelta(days=1)
		Appointment.objects.create(
			customer=self.customer,
			barber=self.barber,
			service=self.service,
			appointment_date=appointment_date,
			start_time='09:00',
		)

		response = self.client.get(
			'/api/appointments/availability/',
			{
				'barber_id': self.barber.id,
				'service_id': self.service.id,
				'date': appointment_date.isoformat(),
				'start_time': '09:15',
			},
		)

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertFalse(response.data['available'])
