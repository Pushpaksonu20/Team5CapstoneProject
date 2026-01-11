from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, MyTokenObtainPairSerializer

User = get_user_model()

class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserSerializer

    def create(self, request, *args, **kwargs):
        role = request.data.get('role', 'DONOR')
        
        # Create a mutable copy of data to handle mapping
        data = request.data.copy()
        
        # Map frontend keys to backend model fields
        if 'phoneNumber' in data:
            data['phone_number'] = data.pop('phoneNumber')
        if 'location' in data:
            data['address'] = data.pop('location') # Map location to address for User model
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # If donor, create Patient profile
        if role == 'DONOR':
            from blood_donation.models import Patient
            import uuid
            
            # Map frontend gender to backend choices
            gender_raw = request.data.get('gender', 'OTHER').upper()
            gender_map = {'MALE': 'M', 'FEMALE': 'F', 'OTHER': 'O'}
            gender = gender_map.get(gender_raw, 'O')

            Patient.objects.create(
                user=user,
                full_name=request.data.get('fullName', user.username),
                dob=request.data.get('dob', '2000-01-01'),
                gender=gender,
                donor_id=f"DNR-{uuid.uuid4().hex[:8].upper()}",
                contact_info=request.data.get('phoneNumber', ''),
                blood_group=request.data.get('bloodGroup', ''),
                assigned_bank_id=request.data.get('bloodBankId')
            )
        
        # If hospital, create Hospital profile
        elif role == 'HOSPITAL':
            from blood_donation.models import Hospital
            Hospital.objects.create(
                user=user,
                name=request.data.get('hospitalName', user.username),
                location=request.data.get('location', ''),
                contact_number=request.data.get('contactNumber', '')
            )
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user
