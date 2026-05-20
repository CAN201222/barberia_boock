from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
	ROLE_ADMIN = 'admin'
	ROLE_BARBER = 'barber'
	ROLE_CUSTOMER = 'customer'

	ROLE_CHOICES = [
		(ROLE_BARBER, 'Barbero'),
		(ROLE_CUSTOMER, 'Cliente'),
	]

	role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_CUSTOMER)
	phone = models.CharField(max_length=20, blank=True)
	email = models.EmailField(unique=True, blank=True)  # Sobreescribir para hacer único

	def __str__(self):
		return f'{self.get_full_name() or self.username} ({self.role})'
