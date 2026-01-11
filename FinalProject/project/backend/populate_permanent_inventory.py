import os
import django
import random
from datetime import timedelta
from django.utils import timezone
import uuid

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from blood_donation.models import (
    Hospital, Patient, Appointment, Procedure, 
    BiologicallyDerivedProduct, StorageLocation, Specimen
)

User = get_user_model()

def run():
    print("Starting permanent data population...")

    # Data config
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    
    # 1. Identify Target Hospitals
    # We want to ensure we have:
    # 1. City Central Blood Bank (city_admin)
    # 2. Community Health Blood Bank (community_admin)
    # 3. Regional Medical Blood Bank (regional_admin) - assuming this is the third based on screenshot
    
    target_banks = [
        {'username': 'city_admin', 'name': 'City Central Blood Bank', 'location': 'Downtown'},
        {'username': 'community_admin', 'name': 'Community Health Blood Bank', 'location': 'Westside'},
        {'username': 'regional_admin', 'name': 'Regional Medical Blood Bank', 'location': 'North County'}
    ]

    # Dummy patient for records
    dummy_patient = Patient.objects.filter(user__role='DONOR').first()
    if not dummy_patient:
        # Create a dummy user/patient if strictly needed, but we likely have one.
        # Fallback to creating one if missing would block us, but let's assume one exists or use first patient.
        dummy_patient = Patient.objects.first()
    
    if not dummy_patient:
        print("CRITICAL: No patient profile found to link donations to. Aborting.")
        return

    # 2. Loop through targets, create User/Hospital if missing, then populate
    for target in target_banks:
        username = target['username']
        bank_name = target['name']
        
        # Get or Create User
        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password('password123')
            user.role = 'BLOOD_BANK_ADMIN'
            user.save()
            print(f"Created new admin user: {username}")
        
        # Get or Create Hospital Profile
        if hasattr(user, 'hospital_profile'):
            hospital = user.hospital_profile
            # Update name if needed
            if hospital.name != bank_name:
                hospital.name = bank_name
                hospital.save()
        else:
            hospital = Hospital.objects.create(
                user=user,
                name=bank_name,
                location=target['location'],
                contact_number='555-0100'
            )
            print(f"Created/Linked hospital profile: {bank_name}")

        print(f"Populating inventory for {bank_name}...")
        
        # Storage Location for this bank
        loc_name = f"{bank_name} - Main Cold Storage"
        loc, _ = StorageLocation.objects.get_or_create(name=loc_name)

        # Add Inventory
        # We'll add a random amount (between 15 and 30) for EACH blood group to ensure data is populated
        for group in blood_groups:
            # Check existing count to avoid over-populating if run multiple times
            current_count = BiologicallyDerivedProduct.objects.filter(
                blood_group=group,
                status='AVAILABLE',
                procedure__appointment__location=bank_name
            ).count()
            
            target_count = random.randint(5, 15) # Add 5-15 new units per group
            
            for _ in range(target_count):
                # 15% chance of expiring soon (within 7 days)
                # 85% chance of good expiry (30-40 days)
                is_expiring_soon = random.random() < 0.15
                
                if is_expiring_soon:
                    expiry = timezone.now() + timedelta(days=random.randint(2, 6))
                else:
                    expiry = timezone.now() + timedelta(days=random.randint(30, 45))

                # Create the chain
                appt = Appointment.objects.create(
                    patient=dummy_patient,
                    start_time=timezone.now(),
                    end_time=timezone.now(),
                    status='COMPLETED',
                    location=bank_name
                )
                
                proc = Procedure.objects.create(
                    appointment=appt,
                    notes=f"Initial seed data for {group}",
                    collection_date=timezone.now()
                )
                
                prod = BiologicallyDerivedProduct.objects.create(
                    procedure=proc,
                    product_code=f"GEN-{uuid.uuid4().hex[:8].upper()}",
                    blood_group=group,
                    status='AVAILABLE',
                    expiry_date=expiry
                )
                
                Specimen.objects.create(product=prod, location=loc)
        
        print(f"Finished {bank_name}")

    print("Permanent data population complete!")

if __name__ == '__main__':
    run()
