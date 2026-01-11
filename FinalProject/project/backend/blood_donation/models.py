from django.db import models
from django.conf import settings

class Patient(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='donor_profile', null=True, blank=True)
    full_name = models.CharField(max_length=255)
    dob = models.DateField()
    gender = models.CharField(max_length=20, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    donor_id = models.CharField(max_length=50, unique=True)
    contact_info = models.CharField(max_length=255)
    blood_group = models.CharField(max_length=10, blank=True, null=True)
    assigned_bank = models.ForeignKey('Hospital', on_delete=models.SET_NULL, null=True, blank=True, related_name='patients')

    def __str__(self):
        return f"{self.full_name} ({self.donor_id})"

class Hospital(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='hospital_profile', null=True, blank=True)
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Observation(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='observations')
    hemoglobin = models.CharField(max_length=50, verbose_name="Hemoglobin (g/dL)")
    systolic_bp = models.IntegerField(verbose_name="Systolic BP")
    diastolic_bp = models.IntegerField(verbose_name="Diastolic BP")
    blood_group = models.CharField(max_length=10)
    eligibility_status = models.CharField(max_length=50)
    issued_date = models.DateTimeField(auto_now_add=True)
    performer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Evaluation for {self.patient.full_name} on {self.issued_date.strftime('%Y-%m-%d')}"

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('BOOKED', 'Booked'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='BOOKED')
    location = models.CharField(max_length=255)

    def __str__(self):
        return f"Appointment for {self.patient.full_name} at {self.start_time}"

from django.utils import timezone

class Procedure(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='procedure')
    performer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    collection_date = models.DateTimeField(default=timezone.now)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Donation Procedure for {self.appointment.patient.full_name}"

class BiologicallyDerivedProduct(models.Model):
    procedure = models.OneToOneField(Procedure, on_delete=models.CASCADE, related_name='blood_unit')
    product_code = models.CharField(max_length=50, unique=True) # Blood Unit ID
    blood_group = models.CharField(max_length=10)
    expiry_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[('AVAILABLE', 'Available'), ('USED', 'Used'), ('EXPIRED', 'Expired')], default='AVAILABLE')

    def __str__(self):
        return f"Blood Unit {self.product_code} ({self.blood_group})"

class StorageLocation(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Specimen(models.Model):
    product = models.OneToOneField(BiologicallyDerivedProduct, on_delete=models.CASCADE, related_name='specimen')
    location = models.ForeignKey(StorageLocation, on_delete=models.SET_NULL, null=True)
    stored_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Specimen {self.product.product_code} at {self.location.name if self.location else 'Unknown'}"

class BloodRequest(models.Model):
    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    hospital_name = models.CharField(max_length=255)
    blood_group = models.CharField(max_length=10)
    quantity = models.PositiveIntegerField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='Medium')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    is_emergency = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request for {self.blood_group} by {self.hospital_name}"
class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    type = models.CharField(max_length=20, choices=[
        ('info', 'Info'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error')
    ], default='info')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"
