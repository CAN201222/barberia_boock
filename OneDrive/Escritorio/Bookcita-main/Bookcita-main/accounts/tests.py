from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class AuthApiTests(APITestCase):
	def test_register_and_login_returns_token(self):
		register_payload = {
			'username': 'cliente1',
			'email': 'cliente1@example.com',
			'first_name': 'Cliente',
			'last_name': 'Uno',
			'phone': '3000000000',
			'password': 'ClaveSegura123',
		}

		register_response = self.client.post('/api/auth/register/', register_payload, format='json')

		self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
		self.assertIn('token', register_response.data)
		self.assertEqual(register_response.data['user']['role'], User.ROLE_CUSTOMER)

		login_response = self.client.post(
			'/api/auth/login/',
			{'username': register_payload['username'], 'password': register_payload['password']},
			format='json',
		)

		self.assertEqual(login_response.status_code, status.HTTP_200_OK)
		self.assertIn('token', login_response.data)
