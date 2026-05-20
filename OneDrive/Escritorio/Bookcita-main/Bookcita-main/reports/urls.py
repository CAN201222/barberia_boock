from django.urls import path

from .views import BasicReportView

urlpatterns = [
    path('basic/', BasicReportView.as_view(), name='basic-report'),
]