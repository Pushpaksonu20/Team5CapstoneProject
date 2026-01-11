import os
import django
import random
from datetime import datetime, timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from blood_donation.models import Patient, Hospital, Appointment, Procedure, BiologicallyDerivedProduct, StorageLocation, Specimen, BloodRequest

def populate():
    # 1. Get or Create some Patients
    patients = []
    for i in range(10):
        p, created = Patient.objects.get_or_create(
            donor_id=f'D{100+i}',
            defaults={
                'full_name': f'Sample Donor {i}',
                'dob': '1990-01-01',
                'gender': random.choice(['M', 'F']),
                'contact_info': f'555-010{i}'
            }
        )
        patients.append(p)
    
    # 2. Get or Create some Hospitals
    hospitals = []
    hospital_data = [
        ('City Central Blood Bank', 'Downtown', '1234567890'),
        ('Community Health Blood Bank', 'Uptown', '0987654321'),
        ('Regional Medical Blood Bank', 'Suburban Area', '555-5555')
    ]
    for name, location, contact in hospital_data:
        h, _ = Hospital.objects.get_or_create(
            name=name,
            defaults={'location': location, 'contact_number': contact}
        )
        hospitals.append(h)

    blood_groups = ['O+', 'A+', 'B+', 'AB+', 'O-', 'A-', 'B-', 'AB-']
    statuses = ['AVAILABLE', 'AVAILABLE', 'AVAILABLE', 'USED', 'EXPIRED']

    # 3. Create Storage Locations
    locations = []
    for loc_name in ['Refrigerator 1', 'Refrigerator 2', 'Refrigerator 3', 'Freezer 1', 'Freezer 2']:
        loc, _ = StorageLocation.objects.get_or_create(name=loc_name)
        locations.append(loc)

    # 4. Create historical data for the last 6 months
    now = timezone.now()
    
    # First, let's clear existing sample data to avoid confusion
    BiologicallyDerivedProduct.objects.all().delete()
    Procedure.objects.all().delete()
    Appointment.objects.all().delete()

    for month_offset in range(7): # 0 to 6 months ago
        # Target month
        target_date = now - timedelta(days=30 * month_offset)
        
        # Create 8-15 donations for this month
        num_donations = random.randint(8, 15)
        for d in range(num_donations):
            patient = random.choice(patients)
            hospital = random.choice(hospitals)
            
            # Create Appointment
            start_time = target_date - timedelta(days=random.randint(0, 25))
            appointment = Appointment.objects.create(
                patient=patient,
                start_time=start_time,
                end_time=start_time + timedelta(hours=1),
                status='COMPLETED',
                location=hospital.name
            )
            
            # Create Procedure
            procedure = Procedure.objects.create(
                appointment=appointment,
                collection_date=start_time,
                notes='Sample automated entry'
            )
            
            # Logic for status and expiry:
            # If the donation is very recent (last 20 days), it's highly likely to be AVAILABLE.
            is_very_recent = (now - start_time).days < 20
            is_recent_enough = (now - start_time).days < 35 # Blood lasts ~35-42 days
            
            if is_very_recent:
                # 80% chance of being AVAILABLE
                status = 'AVAILABLE' if random.random() < 0.8 else 'USED'
            elif is_recent_enough:
                # 40% chance of being AVAILABLE
                status = 'AVAILABLE' if random.random() < 0.4 else 'USED'
            else:
                # Older than 35 days, MUST be USED or EXPIRED
                status = random.choice(['USED', 'EXPIRED'])

            # Create Product
            product = BiologicallyDerivedProduct.objects.create(
                procedure=procedure,
                product_code=f'UNIT-{appointment.id}-{random.randint(1000, 9999)}',
                blood_group=random.choice(blood_groups),
                expiry_date=start_time + timedelta(days=35),
                status=status
            )

            # Create Specimen (Location)
            Specimen.objects.create(
                product=product,
                location=random.choice(locations)
            )

    # 5. Create Blood Requests
    BloodRequest.objects.all().delete()
    hnames = ['City Hospital', 'General Medical Center', 'Emergency Care Hospital', 'St. Marys Hospital']
    for i in range(8):
        BloodRequest.objects.get_or_create(
            hospital_name=random.choice(hnames),
            blood_group=random.choice(blood_groups),
            quantity=random.randint(1, 10),
            priority=random.choice(['Low', 'Medium', 'High']),
            status=random.choice(['Pending', 'Pending', 'Approved']),
            is_emergency=random.choice([True, False]),
        )

    print(f"Successfully populated sample data for analytics!")

if __name__ == '__main__':
    populate()
