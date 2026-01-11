import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import CustomUser
from blood_donation.models import Patient, Hospital

print(f'Total CustomUser count: {CustomUser.objects.count()}')
print(f'Donors (role=DONOR): {CustomUser.objects.filter(role="DONOR").count()}')
print(f'Patient count: {Patient.objects.count()}')
print(f'Hospital count: {Hospital.objects.count()}')
