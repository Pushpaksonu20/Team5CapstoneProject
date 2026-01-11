
import os
import django
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from blood_donation.models import Patient, Appointment, Observation

def fix_dates():
    patients = Patient.objects.filter(full_name='Krishna K').order_by('-id')
    if not patients.exists():
        print("Patient not found")
        return
    
    patient = patients.first()
    
    appts = Appointment.objects.filter(patient=patient).order_by('start_time')
    observations = Observation.objects.filter(patient=patient).order_by('id') # Assuming created in same order
    
    print(f"Found {appts.count()} appointments and {observations.count()} observations.")
    
    # We populated them 1-to-1 in the previous script loop, so valid to assume pairing by index/order
    # for this specific recovery action.
    
    count = min(appts.count(), observations.count())
    
    for i in range(count):
        appt = appts[i]
        obs = observations[i]
        
        print(f"Aligning Obs {obs.id} (was {obs.issued_date}) to Appt {appt.id} ({appt.start_time})")
        
        # Update timestamp
        # Using .update() on filtered queryset to potentially bypass some auto_* logic if strictly needed,
        # but usually setting field and .save() works for auto_now_add unless force_insert used.
        # Actually auto_now_add is only on creation. save() might not update it if not careful
        # or if editable=False. Check model... usually editable.
        
        # Direct update to be sure
        Observation.objects.filter(id=obs.id).update(issued_date=appt.start_time)

    print("Dates aligned.")

if __name__ == "__main__":
    fix_dates()
