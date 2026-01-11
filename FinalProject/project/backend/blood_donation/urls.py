from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PatientViewSet, HospitalViewSet, ObservationViewSet, AppointmentViewSet, 
    ProcedureViewSet, BiologicallyDerivedProductViewSet, 
    StorageLocationViewSet, SpecimenViewSet, BloodRequestViewSet, NotificationViewSet
)

router = DefaultRouter()
router.register(r'patient', PatientViewSet)
router.register(r'hospital', HospitalViewSet)
router.register(r'observation', ObservationViewSet)
router.register(r'appointment', AppointmentViewSet, basename='appointment')
router.register(r'procedure', ProcedureViewSet)
router.register(r'biologically-derived-product', BiologicallyDerivedProductViewSet)
router.register(r'location', StorageLocationViewSet)
router.register(r'specimen', SpecimenViewSet)
router.register(r'blood-request', BloodRequestViewSet, basename='blood-request')
router.register(r'notification', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]
