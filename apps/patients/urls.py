from django.urls import path
from .views import PatientListCreateView, PatientDetailView, ConsultationListCreateView

urlpatterns = [
    path('',                                 PatientListCreateView.as_view(),      name='patient-list'),
    path('<int:pk>/',                        PatientDetailView.as_view(),          name='patient-detail'),
    path('<int:patient_id>/consultations/',  ConsultationListCreateView.as_view(), name='consultation-list'),
]
