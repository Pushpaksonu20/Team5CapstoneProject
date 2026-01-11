import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from blood_donation.models import BiologicallyDerivedProduct

products = BiologicallyDerivedProduct.objects.filter(status='AVAILABLE')
count = 0
for p in products:
    if p.expiry_date.year == 2025:
        p.expiry_date = p.expiry_date.replace(year=2026)
        p.save()
        count += 1

print(f"Updated {count} products from 2025 to 2026.")
