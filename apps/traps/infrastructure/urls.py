from django.urls import path
from apps.traps.infrastructure.views import TrapIngestView, TrapListByOltView

urlpatterns = [
    path('traps/ingest/', TrapIngestView.as_view(), name='trap-ingest'),
    path('traps/olt/<int:olt_id>/', TrapListByOltView.as_view(), name='trap-list-by-olt'),
]
