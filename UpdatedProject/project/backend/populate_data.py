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
    BiologicallyDerivedProduct, StorageLocation, Specimen, 
    BloodRequest, Notification
)

User = get_user_model()

def run():
    print("Starting data population...")

    # 1. Setup Users and Profiles
    try:
        comm_admin = User.objects.get(username='community_admin')
        comm_bank = comm_admin.hospital_profile # Community Health Blood Bank
        print(f"Targeting Bank: {comm_bank.name}")
    except User.DoesNotExist:
        print("User 'community_admin' not found. Please create it or adjust script.")
        return

    try:
        hospital_user = User.objects.filter(role='HOSPITAL').first()
        if not hospital_user:
            print("No HOSPITAL user found.")
            return
        hospital_profile = hospital_user.hospital_profile if hasattr(hospital_user, 'hospital_profile') else None
        hospital_name = hospital_profile.name if hospital_profile else "General Hospital"
        print(f"Using Hospital: {hospital_name}")
    except Exception as e:
        print(f"Error finding hospital: {e}")
        return

    donor_user = User.objects.filter(role='DONOR').first()
    
    # 2. Add Inventory (Blood Units)
    # We need a location
    loc, _ = StorageLocation.objects.get_or_create(name="Main Storage")
    
    # Blood groups to distribute
    groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
    
    # Create some dummy patient for the procedure
    dummy_patient = Patient.objects.first()
    if not dummy_patient:
        print("No patient found, skipping inventory creation requiring patient.")
    else:
        # Create 20 units for Community Health Blood Bank
        for i in range(20):
            bg = random.choice(groups)
            
            # 80% chance of being valid, 10% expiring soon, 10% expired (if we want to test that)
            # For dashboard "Expiring Soon", we need expiry within 7 days.
            rand_val = random.random()
            if rand_val < 0.1:
                # Expiring soon (3 days from now)
                expiry = timezone.now() + timedelta(days=3)
            elif rand_val < 0.2:
                # Already expired (just to have variety, though usually filtered out)
                expiry = timezone.now() - timedelta(days=5)
            else:
                # Healthy expiry (35 days)
                expiry = timezone.now() + timedelta(days=35)
                
            # Create Appointment -> Procedure -> Product chain
            appt = Appointment.objects.create(
                patient=dummy_patient,
                start_time=timezone.now(),
                end_time=timezone.now(),
                status='COMPLETED',
                location=comm_bank.name
            )
            
            proc = Procedure.objects.create(
                appointment=appt,
                notes="Automated population",
                collection_date=timezone.now()
            )
            
            prod = BiologicallyDerivedProduct.objects.create(
                procedure=proc,
                product_code=f"AUTO-{uuid.uuid4().hex[:6].upper()}",
                blood_group=bg,
                status='AVAILABLE',
                expiry_date=expiry
            )
            
            Specimen.objects.create(product=prod, location=loc)
        
        print(f"Added 20 blood units to {comm_bank.name}")

    # 3. Add Blood Requests (Emergencies)
    # Emergency Request
    BloodRequest.objects.create(
        hospital_name=hospital_name,
        blood_group='O-',
        quantity=5,
        priority='High',
        status='Pending',
        is_emergency=True
    )
    # Normal Request
    BloodRequest.objects.create(
        hospital_name=hospital_name,
        blood_group='A+',
        quantity=10,
        priority='Medium',
        status='Pending',
        is_emergency=False
    )
    print("Added Blood Requests")

    # 4. Add Notifications
    if donor_user:
        Notification.objects.create(
            user=donor_user,
            title="Urgent Need for O- Blood",
            message="There is a critical shortage of O- blood in your area. Please consider donating.",
            type='warning'
        )
    
    if comm_admin:
        Notification.objects.create(
            user=comm_admin,
            title="Stock Alert",
            message="O- Blood stock is running low.",
            type='warning'
        )
        Notification.objects.create(
            user=comm_admin,
            title="New Emergency Request",
            message=f"{hospital_name} has requested 5 units of O- (Emergency).",
            type='error'
        )

    print("Data population complete!")

if __name__ == '__main__':
    run()
