from django.db.models import Count, Q, Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole
from appointments.models import Appointment


class BasicReportView(APIView):
	permission_classes = [IsAdminRole]

	def get(self, request):
		start_date = request.query_params.get('start_date')
		end_date = request.query_params.get('end_date')

		queryset = Appointment.objects.select_related('service', 'barber')
		if start_date:
			queryset = queryset.filter(appointment_date__gte=start_date)
		if end_date:
			queryset = queryset.filter(appointment_date__lte=end_date)

		summary = queryset.aggregate(
			total_appointments=Count('id'),
			scheduled=Count(
				'id',
				filter=~Q(status=Appointment.STATUS_CANCELLED) & ~Q(status=Appointment.STATUS_COMPLETED),
			),
			completed=Count('id', filter=Q(status=Appointment.STATUS_COMPLETED)),
			cancelled=Count('id', filter=Q(status=Appointment.STATUS_CANCELLED)),
			total_revenue=Sum('total_price', filter=Q(status=Appointment.STATUS_COMPLETED)),
		)

		by_service = list(
			queryset.values('service__id', 'service__name').annotate(
				total=Count('id'),
				revenue=Sum('total_price'),
			).order_by('-total')
		)
		by_barber = list(
			queryset.values('barber__id', 'barber__username', 'barber__first_name', 'barber__last_name').annotate(
				total=Count('id'),
				revenue=Sum('total_price'),
			).order_by('-total')
		)

		return Response(
			{
				'filters': {
					'start_date': start_date,
					'end_date': end_date,
				},
				'summary': summary,
				'appointments_by_service': by_service,
				'appointments_by_barber': by_barber,
			}
		)
