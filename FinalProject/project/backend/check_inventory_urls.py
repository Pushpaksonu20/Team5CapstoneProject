
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.urls import reverse

try:
    print(f"Inventory: {reverse('hospital-inventory')}")
except Exception as e:
    print(f"Inventory Error: {e}")

try:
    print(f"Add Inventory: {reverse('hospital-add-inventory')}")
except Exception as e:
    print(f"Add Inventory Error: {e}")
