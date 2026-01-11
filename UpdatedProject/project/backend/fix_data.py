import os
import django
import random
from datetime import datetime, timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from blood_donation.models import Patient, Hospital, Appointment, Procedure, BiologicallyDerivedProduct, StorageLocation, Specimen
from django.contrib.auth import get_user_model

User = get_user_model()

def fix():
    # 1. Keep only specified hospitals
    keep_names = [
        'City Central Blood Bank',
        'Community Health Blood Bank',
        'Regional Medical Blood Bank'
    ]
    
    print(f"Current hospitals: {[h.name for h in Hospital.objects.all()]}")
    
    # Delete others
    deleted_count, _ = Hospital.objects.exclude(name__in=keep_names).delete()
    print(f"Deleted {deleted_count} hospitals.")
    
    # Ensure they exist (if they were deleted or never existed)
    hospitals = {}
    for name in keep_names:
        h, created = Hospital.objects.get_or_create(
            name=name,
            defaults={'location': 'Main City', 'contact_number': '555-1111'}
        )
        if created:
            print(f"Created missing hospital: {name}")
        hospitals[name] = h

    # 2. Match total donors
    # Total donors = Total BiologicallyDerivedProduct records
    counts = {
        'City Central Blood Bank': 64,
        'Community Health Blood Bank': 77,
        'Regional Medical Blood Bank': 28
    }
    
    # First, clear existing donation data for these hospitals
    # We delete all existing data to start fresh and match counts exactly
    BiologicallyDerivedProduct.objects.all().delete()
    Procedure.objects.all().delete()
    Appointment.objects.all().delete()
    print("Cleared existing donation data.")
    
    # Ensure we have a patient
    patient = Patient.objects.first()
    if not patient:
        # Create a dummy patient
        user, _ = User.objects.get_or_create(username='dummy_donor', defaults={'role': User.Role.DONOR})
        patient = Patient.objects.create(
            user=user,
            full_name='Dummy Donor',
            dob='1990-01-01',
            gender='M',
            donor_id='DNR-DUMMY',
            contact_info='555-0000'
        )

    # Ensure we have storage locations
    loc, _ = StorageLocation.objects.get_or_create(name='Main Refrigerator')

    blood_groups = ['O+', 'A+', 'B+', 'AB+', 'O-', 'A-', 'B-', 'AB-']
    now = timezone.now()

    for h_name, count in counts.items():
        print(f"Creating {count} donations for {h_name}...")
        for i in range(count):
            # Status and availability logic to match the image's status
            # City Central & Community Health: Low Stock (20-49 available)
            # Regional Medical: Critical (1-19 available)
            
            if h_name == 'Regional Medical Blood Bank':
                # Target: Critical status (1-19 available). Let's do 10 available.
                status = 'AVAILABLE' if i < 10 else 'USED'
            else:
                # Target: Low Stock status (20-49 available). Let's do 35 available.
                status = 'AVAILABLE' if i < 35 else 'USED'

            # Random collection date within last 60 days
            start_time = now - timedelta(days=random.randint(1, 60))
            
            appointment = Appointment.objects.create(
                patient=patient,
                start_time=start_time,
                end_time=start_time + timedelta(hours=1),
                status='COMPLETED',
                location=h_name
            )
            
            procedure = Procedure.objects.create(
                appointment=appointment,
                collection_date=start_time,
                notes='Automated fix entry'
            )
            
            product = BiologicallyDerivedProduct.objects.create(
                procedure=procedure,
                product_code=f'UNIT-{h_name[:3].upper().replace(" ", "")}-{appointment.id}-{i}',
                blood_group=random.choice(blood_groups),
                expiry_date=start_time + timedelta(days=35),
                status=status
            )
            
            Specimen.objects.create(
                product=product,
                location=loc
            )

    print("Data update complete!")

if __name__ == '__main__':
    fix()
