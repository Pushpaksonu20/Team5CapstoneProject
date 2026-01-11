from rest_framework import serializers
from .models import Patient, Hospital, Observation, Appointment, Procedure, BiologicallyDerivedProduct, StorageLocation, Specimen, BloodRequest, Notification

from accounts.serializers import UserSerializer

class PatientSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source='user', read_only=True)
    assigned_bank_name = serializers.CharField(source='assigned_bank.name', read_only=True)
    
    class Meta:
        model = Patient
        fields = ('id', 'user', 'user_details', 'full_name', 'dob', 'gender', 'donor_id', 'contact_info', 'blood_group', 'assigned_bank', 'assigned_bank_name')

class HospitalSerializer(serializers.ModelSerializer):
    contact_number = serializers.CharField(required=False, allow_blank=True, default='N/A')
    totalDonors = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Hospital
        fields = '__all__'
    
    def get_totalDonors(self, obj):
        """Count total donations (BiologicallyDerivedProduct) for this hospital"""
        from .models import BiologicallyDerivedProduct
        return BiologicallyDerivedProduct.objects.filter(
            procedure__appointment__location=obj.name
        ).count()
    
    def get_status(self, obj):
        """Determine status based on inventory levels"""
        from .models import BiologicallyDerivedProduct
        
        # Count available units
        available_units = BiologicallyDerivedProduct.objects.filter(
            procedure__appointment__location=obj.name,
            status='AVAILABLE'
        ).count()
        
        # Determine status based on inventory
        if available_units >= 50:
            return 'Active'
        elif available_units >= 20:
            return 'Low Stock'
        elif available_units > 0:
            return 'Critical'
        else:
            return 'Inactive'


class ObservationSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = Observation
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    patient = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.all(), required=False)
    
    class Meta:
        model = Appointment
        fields = '__all__'

class ProcedureSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='appointment.patient.full_name', read_only=True)
    
    class Meta:
        model = Procedure
        fields = '__all__'

class BiologicallyDerivedProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = BiologicallyDerivedProduct
        fields = '__all__'

class StorageLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageLocation
        fields = '__all__'

class SpecimenSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    location_name = serializers.CharField(source='location.name', read_only=True)
    
    class Meta:
        model = Specimen
        fields = '__all__'

class BloodRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = BloodRequest
        fields = '__all__'
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
