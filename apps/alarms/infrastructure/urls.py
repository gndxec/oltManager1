from django.urls import path
from apps.alarms.infrastructure.views import (
    AlarmListView, AlarmDetailView,
    AlarmAcknowledgeView, AlarmResolveView, AlarmSummaryView
)

urlpatterns = [
    path('alarms/', AlarmListView.as_view(), name='alarm-list'),
    path('alarms/summary/', AlarmSummaryView.as_view(), name='alarm-summary'),
    path('alarms/<int:pk>/', AlarmDetailView.as_view(), name='alarm-detail'),
    path('alarms/<int:pk>/acknowledge/', AlarmAcknowledgeView.as_view(), name='alarm-acknowledge'),
    path('alarms/<int:pk>/resolve/', AlarmResolveView.as_view(), name='alarm-resolve'),
]
