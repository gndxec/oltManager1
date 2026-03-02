from django.urls import path
from apps.olts.infrastructure.views import OltListCreateView, OltDetailView

urlpatterns = [
    path('olts/', OltListCreateView.as_view(), name='olt-list-create'),
    path('olts/<int:pk>/', OltDetailView.as_view(), name='olt-detail'),
]
