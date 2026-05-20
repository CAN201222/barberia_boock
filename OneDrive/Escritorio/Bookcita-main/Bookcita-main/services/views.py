from rest_framework import permissions, viewsets

from accounts.permissions import IsAdminRole

from .models import Service
from .serializers import ServiceSerializer


class ServiceViewSet(viewsets.ModelViewSet):
	serializer_class = ServiceSerializer
	queryset = Service.objects.all().order_by('name')

	def get_permissions(self):
		if self.action in ['list', 'retrieve']:
			return [permissions.AllowAny()]
		return [IsAdminRole()]

	def get_queryset(self):
		queryset = super().get_queryset()
		user = self.request.user
		if self.action in ['list', 'retrieve'] and not (
			user.is_authenticated and (user.is_staff or getattr(user, 'role', None) == 'admin')
		):
			return queryset.filter(is_active=True)
		return queryset
