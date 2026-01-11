from django.contrib import admin
from .models import (
    Patient, Hospital, Observation, Appointment, 
    Procedure, BiologicallyDerivedProduct, 
    StorageLocation, Specimen
)

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'donor_id', 'blood_group', 'assigned_bank', 'gender', 'dob')
    list_filter = ('blood_group', 'assigned_bank', 'gender')
    search_fields = ('full_name', 'donor_id')

@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'contact_number')
    search_fields = ('name', 'location')

@admin.register(Observation)
class ObservationAdmin(admin.ModelAdmin):
    list_display = ('patient', 'hemoglobin', 'systolic_bp', 'diastolic_bp', 'blood_group', 'eligibility_status', 'issued_date')
    list_filter = ('blood_group', 'eligibility_status', 'issued_date')
    search_fields = ('patient__full_name', 'patient__donor_id')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'start_time', 'status', 'location')
    list_filter = ('status',)
    search_fields = ('patient__full_name',)

@admin.register(Procedure)
class ProcedureAdmin(admin.ModelAdmin):
    list_display = ('appointment', 'performer', 'collection_date')
    search_fields = ('appointment__patient__full_name',)

@admin.register(BiologicallyDerivedProduct)
class BloodUnitAdmin(admin.ModelAdmin):
    list_display = ('product_code', 'blood_group', 'status', 'expiry_date')
    list_filter = ('blood_group', 'status')
    search_fields = ('product_code',)

@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')

@admin.register(Specimen)
class SpecimenAdmin(admin.ModelAdmin):
    list_display = ('product', 'location', 'stored_at')
