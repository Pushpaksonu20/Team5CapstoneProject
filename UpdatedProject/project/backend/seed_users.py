import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

def create_users():
    users = [
        ('superadmin', 'admin123', User.Role.SUPER_ADMIN),
        ('city_admin', 'admin123', User.Role.BLOOD_BANK_ADMIN),
        ('community_admin', 'admin123', User.Role.BLOOD_BANK_ADMIN),
        ('regional_admin', 'admin123', User.Role.BLOOD_BANK_ADMIN),
        ('donor1', 'donor123', User.Role.DONOR),
        ('hospital1', 'hosp123', User.Role.HOSPITAL),
    ]

    for username, password, role in users:
        user = User.objects.filter(username=username).first()
        if not user:
            user = User.objects.create_user(
                username=username, 
                password=password, 
                role=role, 
                email=f"{username}@example.com"
            )
            print(f"Created {role} user: {username}")
        else:
            user.set_password(password)
            user.role = role
            user.save()
            print(f"Updated/Reset password for user: {username}")

        # Create/Fix profiles
        from blood_donation.models import Patient, Hospital
        if role == User.Role.DONOR:
            p, created = Patient.objects.get_or_create(
                user=user,
                defaults={
                    'full_name': username.capitalize(),
                    'dob': '1990-01-01',
                    'gender': 'M',
                    'donor_id': f'DNR-{username.upper()}',
                    'contact_info': '555-0000'
                }
            )
            if created:
                print(f"Created Patient profile for {username}")
            else:
                print(f"Patient profile for {username} already exists.")
        elif role == User.Role.HOSPITAL or role == User.Role.BLOOD_BANK_ADMIN:
            hospital_name_map = {
                'city_admin': 'City Central Blood Bank',
                'community_admin': 'Community Health Blood Bank',
                'regional_admin': 'Regional Medical Blood Bank',
                'hospital1': 'Hospital 1 Center'
            }
            target_name = hospital_name_map.get(username, f"{username.capitalize()} Center")
            
            h, created = Hospital.objects.get_or_create(
                user=user,
                defaults={
                    'name': target_name,
                    'location': 'Main City',
                    'contact_number': '555-1111'
                }
            )
            if created:
                print(f"Created Hospital profile '{target_name}' for {username}")
            else:
                # Update name if it's already there but linked to this user
                h.name = target_name
                h.save()
                print(f"Hospital profile for {username} updated to '{target_name}'.")

if __name__ == '__main__':
    create_users()
