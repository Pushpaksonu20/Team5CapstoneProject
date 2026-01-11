from django.shortcuts import render
from rest_framework import viewsets, status, permissions, decorators
from rest_framework.response import Response
from .models import (
    Patient, Hospital, Observation, Appointment, Procedure, 
    BiologicallyDerivedProduct, StorageLocation, Specimen, 
    BloodRequest, Notification
)
from .serializers import (
    PatientSerializer, HospitalSerializer, ObservationSerializer, 
    AppointmentSerializer, ProcedureSerializer, 
    BiologicallyDerivedProductSerializer, StorageLocationSerializer, 
    SpecimenSerializer, BloodRequestSerializer, NotificationSerializer
)
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.utils import timezone
import uuid
import datetime

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    @decorators.action(detail=False, methods=['get'], url_path='export-fhir')
    def export_fhir(self, request):
        if not hasattr(request.user, 'donor_profile'):
            return Response({"error": "Only donors can export their records."}, status=status.HTTP_403_FORBIDDEN)
        
        patient = request.user.donor_profile
        user = request.user
        
        entries = []
        base_url = "http://hospital-system.org/fhir"
        
        # Helper for IDs
        pat_id = f"donor-{patient.id}"

        # 1. Patient Resource (Always first)
        entries.append({
            "fullUrl": f"{base_url}/Patient/{pat_id}",
            "resource": {
                "resourceType": "Patient",
                "id": pat_id,
                "identifier": [
                    {
                        "system": "http://hospital-system.org/identifiers/donor-id",
                        "value": patient.donor_id
                    }
                ],
                "name": [
                    {
                        "use": "official",
                        "family": user.last_name if user.last_name else ".",
                        "given": [user.first_name or patient.full_name]
                    }
                ],
                "telecom": [
                    {
                        "system": "phone",
                        "value": patient.contact_info,
                        "use": "mobile"
                    },
                    {
                        "system": "email",
                        "value": user.email,
                        "use": "home"
                    }
                ],
                "gender": patient.gender.lower() if patient.gender else "unknown",
                "birthDate": patient.dob.strftime('%Y-%m-%d') if patient.dob else None,
                "active": True
            }
        })
        
        # 2. Fetch History
        appointments = Appointment.objects.filter(patient=patient).select_related('procedure')
        
        for appt in appointments:
            appt_fhir_id = f"appt-{appt.id}"
            
            # --- Appointment Resource ---
            entries.append({
                "fullUrl": f"{base_url}/Appointment/{appt_fhir_id}",
                "resource": {
                    "resourceType": "Appointment",
                    "id": appt_fhir_id,
                    "status": "fulfilled" if appt.status == 'COMPLETED' else "booked",
                    "description": "Blood Donation Appointment",
                    "start": appt.start_time.isoformat(),
                    "end": appt.end_time.isoformat(),
                    "participant": [
                        {
                            "actor": {
                                "reference": f"Patient/{pat_id}"
                            },
                            "status": "accepted"
                        }
                    ]
                }
            })
            
            # --- Related Observations (Vitals) ---
            related_obs = Observation.objects.filter(
                patient=patient,
                issued_date__date=appt.start_time.date()
            )

            for obs in related_obs:
                # Blood Pressure
                entries.append({
                    "fullUrl": f"{base_url}/Observation/bp-{obs.id}",
                    "resource": {
                        "resourceType": "Observation",
                        "id": f"bp-{obs.id}",
                        "status": "final",
                        "code": { "text": "Blood Pressure" },
                        "subject": { "reference": f"Patient/{pat_id}" },
                        "effectiveDateTime": obs.issued_date.strftime('%Y-%m-%d'),
                        "component": [
                            {
                                "code": { "text": "Systolic" },
                                "valueQuantity": { "value": obs.systolic_bp, "unit": "mmHg" }
                            },
                            {
                                "code": { "text": "Diastolic" },
                                "valueQuantity": { "value": obs.diastolic_bp, "unit": "mmHg" }
                            }
                        ]
                    }
                })
                
                # Hemoglobin
                entries.append({
                    "fullUrl": f"{base_url}/Observation/hb-{obs.id}",
                    "resource": {
                        "resourceType": "Observation",
                        "id": f"hb-{obs.id}",
                        "status": "final",
                        "code": { "text": "Hemoglobin Level" },
                        "subject": { "reference": f"Patient/{pat_id}" },
                        "valueQuantity": {
                            "value": float(obs.hemoglobin) if obs.hemoglobin else 0,
                            "unit": "g/dL"
                        },
                        "effectiveDateTime": obs.issued_date.strftime('%Y-%m-%d')
                    }
                })

            # --- Related Procedure ---
            try:
                proc = appt.procedure
            except Procedure.DoesNotExist:
                proc = None

            if proc:
                entries.append({
                    "fullUrl": f"{base_url}/Procedure/procedure-{proc.id}",
                    "resource": {
                        "resourceType": "Procedure",
                        "id": f"procedure-{proc.id}",
                        "status": "completed",
                        "code": {
                            "text": "Whole Blood Donation"
                        },
                        "subject": {
                            "reference": f"Patient/{pat_id}"
                        },
                        "performedDateTime": proc.collection_date.strftime('%Y-%m-%d')
                    }
                })

                # --- Related BiologicallyDerivedProduct (Child of Procedure) ---
                try:
                    prod = proc.blood_unit
                except BiologicallyDerivedProduct.DoesNotExist:
                    prod = None
                
                if prod:
                    entries.append({
                        "fullUrl": f"{base_url}/BiologicallyDerivedProduct/blood-unit-{prod.id}",
                        "resource": {
                            "resourceType": "BiologicallyDerivedProduct",
                            "id": f"blood-unit-{prod.id}",
                            "identifier": [
                                {
                                    "value": prod.product_code
                                }
                            ],
                            "productCode": {
                                "text": f"Whole Blood ({prod.blood_group})"
                            },
                            "status": "available",
                            "collection": {
                                "source": {
                                    "reference": f"Patient/{pat_id}"
                                },
                                "collectedDateTime": proc.collection_date.strftime('%Y-%m-%d')
                            }
                        }
                    })

        bundle = {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": entries
        }
        
        return Response(bundle)


class HospitalViewSet(viewsets.ModelViewSet):
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    permission_classes = [permissions.AllowAny]

    @decorators.action(detail=False, methods=['get'])
    def availability(self, request):
        hospitals = Hospital.objects.all()
        availability_data = []

        for hospital in hospitals:
            blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
            for group in blood_groups:
                count = BiologicallyDerivedProduct.objects.filter(
                    blood_group=group, 
                    status='AVAILABLE',
                    procedure__appointment__location=hospital.name
                ).count()

                status_label = 'Not Available'
                if count > 10:
                    status_label = 'Available'
                elif count > 0:
                    status_label = 'Low'

                availability_data.append({
                    "bloodBank": hospital.name,
                    "bloodGroup": group,
                    "quantity": count,
                    "status": status_label
                })

        return Response(availability_data)
        



class ObservationViewSet(viewsets.ModelViewSet):
    queryset = Observation.objects.all()
    serializer_class = ObservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Observation.objects.all()
        patient_id = self.request.query_params.get('patient')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        return queryset

    @decorators.action(detail=False, methods=['post'], url_path='evaluate-donor')
    def evaluate_donor(self, request):
        donor_id = request.data.get('donationId')
        gender = request.data.get('gender')
        hb = request.data.get('haemoglobin')
        systolic = request.data.get('systolicBP')
        diastolic = request.data.get('diastolicBP')
        blood_group = request.data.get('bloodGroup')

        if not all([donor_id, gender, hb, systolic, diastolic, blood_group]):
            return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            patient = Patient.objects.get(donor_id=donor_id)
        except Patient.DoesNotExist:
            return Response({"error": f"Patient with Donation ID '{donor_id}' not found. Please ensure the Donor ID is correct."}, status=status.HTTP_404_NOT_FOUND)

        try:
            hb_val = float(hb)
            sys_val = int(systolic)
            dia_val = int(diastolic)
        except ValueError:
            return Response({"error": "Invalid numerical values"}, status=status.HTTP_400_BAD_REQUEST)
        
        hb_eligible = (gender == 'male' and hb_val >= 13.0) or (gender == 'female' and hb_val >= 12.5)
        bp_eligible = sys_val >= 90 and sys_val <= 180 and dia_val >= 50 and dia_val <= 100
        
        is_eligible = hb_eligible and bp_eligible
        
        Observation.objects.create(
            patient=patient,
            hemoglobin=hb,
            systolic_bp=sys_val,
            diastolic_bp=dia_val,
            blood_group=blood_group,
            eligibility_status="Eligible" if is_eligible else "Not Eligible",
            performer=request.user
        )
        
        return Response({
            "message": "Donor eligibility evaluated and observation recorded successfully",
            "isEligible": is_eligible
        }, status=status.HTTP_201_CREATED)

class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Appointment.objects.all().order_by('-start_time')
        user = self.request.user
        
        if user.role == 'SUPER_ADMIN':
            return qs
        
        if hasattr(user, 'hospital_profile'):
            return qs.filter(location=user.hospital_profile.name)
            
        if hasattr(user, 'donor_profile'):
            return qs.filter(patient=user.donor_profile)
            
        return qs.none()

    def perform_create(self, serializer):
        user = self.request.user
        
        if hasattr(user, 'donor_profile'):
            serializer.save(patient=user.donor_profile)
        else:
            if 'patient' not in serializer.validated_data:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"patient": "You must have a donor profile to book an appointment, or provide a patient ID."})
            serializer.save()
        
        Notification.objects.create(
            user=user,
            title="Appointment Confirmed",
            message=f"Your appointment has been successfully booked for {serializer.instance.start_time.strftime('%Y-%m-%d %H:%M')}.",
            type='success'
        )
        
        # Notify Hospital
        hospital_name = serializer.instance.location
        try:
            hospital_user = Hospital.objects.get(name=hospital_name).user
            if hospital_user:
                Notification.objects.create(
                    user=hospital_user,
                    title="New Appointment Booked",
                    message=f"A new appointment has been booked by {user.get_full_name() or user.username} for {serializer.instance.start_time.strftime('%Y-%m-%d %H:%M')}.",
                    type='info'
                )
        except Hospital.DoesNotExist:
            pass

    @decorators.action(detail=False, methods=['get'], url_path='my-appointments')
    def my_appointments(self, request):
        try:
            patient = request.user.donor_profile
            appointments = Appointment.objects.filter(patient=patient)
            serializer = self.get_serializer(appointments, many=True)
            return Response(serializer.data)
        except AttributeError:
            return Response({"error": "User does not have a donor profile"}, status=400)

    @decorators.action(detail=False, methods=['get'], url_path='system-analytics')
    def system_analytics(self, request):
        if request.user.role != 'SUPER_ADMIN':
            return Response({"error": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)

        total_donors = BiologicallyDerivedProduct.objects.count()
        total_hospitals = Hospital.objects.count()
        emergency_requests = Appointment.objects.filter(status='BOOKED').count()

        monthly_donations_qs = BiologicallyDerivedProduct.objects.annotate(
            month=TruncMonth('procedure__collection_date')
        ).values('month').annotate(donations=Count('id')).order_by('month')

        monthly_donations = []
        for item in monthly_donations_qs:
            if item['month']:
                monthly_donations.append({
                    "month": item['month'].strftime('%b'),
                    "donations": item['donations']
                })

        expired_qs = BiologicallyDerivedProduct.objects.filter(status='EXPIRED').annotate(
            month=TruncMonth('expiry_date')
        ).values('month').annotate(expired=Count('id')).order_by('month')

        expired_blood = []
        for item in expired_qs:
            if item['month']:
                expired_blood.append({
                    "month": item['month'].strftime('%b'),
                    "expired": item['expired']
                })

        breakdown_qs = BiologicallyDerivedProduct.objects.annotate(
            month=TruncMonth('procedure__collection_date')
        ).values('month', 'blood_group').annotate(count=Count('id')).order_by('month', 'blood_group')

        monthly_breakdown = {}
        for item in breakdown_qs:
            if item['month']:
                m_str = item['month'].strftime('%b')
                if m_str not in monthly_breakdown:
                    monthly_breakdown[m_str] = []
                monthly_breakdown[m_str].append({
                    "group": item['blood_group'],
                    "donations": item['count']
                })

        return Response({
            "totalDonors": total_donors,
            "totalHospitals": total_hospitals,
            "emergencyRequests": emergency_requests,
            "monthlyDonations": monthly_donations or [{"month": "Jan", "donations": 0}],
            "expiredBlood": expired_blood or [{"month": "Jan", "expired": 0}],
            "monthlyBreakdown": monthly_breakdown
        })

    @decorators.action(detail=False, methods=['get'], url_path='bank-analytics')
    def bank_analytics(self, request):
        hospital_name = None
        if hasattr(request.user, 'hospital_profile'):
            hospital_name = request.user.hospital_profile.name

        base_qs = BiologicallyDerivedProduct.objects.all()
        if hospital_name:
            base_qs = base_qs.filter(procedure__appointment__location=hospital_name)

        donations_qs = base_qs.annotate(
            month=TruncMonth('procedure__collection_date')
        ).values('month').annotate(donations=Count('id')).order_by('month')

        group_usage_qs = base_qs.filter(status='AVAILABLE').values('blood_group').annotate(usage=Count('id'))

        breakdown_qs = base_qs.annotate(
            month=TruncMonth('procedure__collection_date')
        ).values('month', 'blood_group').annotate(count=Count('id')).order_by('month', 'blood_group')

        monthly_breakdown = {}
        for item in breakdown_qs:
            if item['month']:
                m_str = item['month'].strftime('%b')
                if m_str not in monthly_breakdown:
                    monthly_breakdown[m_str] = []
                monthly_breakdown[m_str].append({
                    "group": item['blood_group'],
                    "donations": item['count']
                })

        return Response({
            "avgResponseTime": "2.1 hours",
            "donationsPerMonth": [{"month": x['month'].strftime('%b'), "donations": x['donations']} for x in donations_qs if x['month']] or [{"month": "Jan", "donations": 0}],
            "bloodGroupUsage": [{"group": x['blood_group'], "usage": x['usage']} for x in group_usage_qs],
            "monthlyBreakdown": monthly_breakdown
        })


    @decorators.action(detail=False, methods=['get'], url_path='inventory')
    def inventory(self, request):
        hospital_name = None
        if hasattr(request.user, 'hospital_profile'):
            hospital_name = request.user.hospital_profile.name

        inventory_data = []
        blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
        
        for group in blood_groups:
            units = BiologicallyDerivedProduct.objects.filter(blood_group=group, status='AVAILABLE')
            if hospital_name:
                units = units.filter(procedure__appointment__location=hospital_name)
            
            count = units.count()
            
            if count > 0:
                earliest_expiry = units.order_by('expiry_date').first().expiry_date
                specimen_qs = Specimen.objects.filter(product__blood_group=group, product__status='AVAILABLE')
                if hospital_name:
                    specimen_qs = specimen_qs.filter(product__procedure__appointment__location=hospital_name)
                
                specimen = specimen_qs.first()
                location_name = specimen.location.name if specimen and specimen.location else "Main Lab"
                
                now = timezone.now()
                status_label = "Normal"
                
                if earliest_expiry < now:
                    status_label = "Expired"
                else:
                    days_to_expiry = (earliest_expiry - now).days
                    if days_to_expiry < 7:
                        status_label = "Expiring Soon"
                    elif count < 10:
                        status_label = "Low Stock"
                
                inventory_data.append({
                    "id": group,
                    "bloodGroup": group,
                    "quantity": count,
                    "expiryDate": earliest_expiry.strftime('%Y-%m-%d'),
                    "location": location_name,
                    "status": status_label
                })
        
        return Response(inventory_data)

    @decorators.action(detail=False, methods=['post'], url_path='add-inventory')
    def add_inventory(self, request):
        hospital_name = None
        if hasattr(request.user, 'hospital_profile'):
            hospital_name = request.user.hospital_profile.name
        else:
            return Response({"error": "Only hospital admins can add inventory"}, status=status.HTTP_403_FORBIDDEN)

        blood_group = request.data.get('bloodGroup')
        quantity_raw = request.data.get('quantity', '0')
        try:
            quantity = int(quantity_raw if quantity_raw else '0')
        except ValueError:
            return Response({"error": "Quantity must be a number"}, status=status.HTTP_400_BAD_REQUEST)
            
        expiry_date = request.data.get('expiryDate')
        storage_location_name = request.data.get('location', 'Main Lab')

        if not blood_group or quantity <= 0 or not expiry_date:
            return Response({"error": "Missing required fields (Blood Group, Quantity > 0, Expiry Date)"}, status=status.HTTP_400_BAD_REQUEST)

        dummy_patient = Patient.objects.filter(user__role='DONOR').first()
        if not dummy_patient:
            dummy_patient = Patient.objects.first()

        loc, _ = StorageLocation.objects.get_or_create(name=storage_location_name)
        products_created_ids = []

        for _ in range(quantity):
            appointment = Appointment.objects.create(
                patient=dummy_patient,
                start_time=timezone.now(),
                end_time=timezone.now(),
                status='COMPLETED',
                location=hospital_name
            )

            procedure = Procedure.objects.create(
                appointment=appointment,
                notes=f"Manual inventory addition by {request.user.username}",
                collection_date=timezone.now()
            )

            product = BiologicallyDerivedProduct.objects.create(
                procedure=procedure,
                product_code=f"UNIT-{uuid.uuid4().hex[:8].upper()}",
                blood_group=blood_group,
                status='AVAILABLE',
                expiry_date=expiry_date
            )
            
            Specimen.objects.create(
                product=product,
                location=loc
            )
            products_created_ids.append(product.id)

        return Response({
            "message": f"Successfully added {quantity} units of {blood_group}",
            "products_created": len(products_created_ids)
        }, status=status.HTTP_201_CREATED)

    @decorators.action(detail=False, methods=['post'], url_path='update-inventory')
    def update_inventory(self, request):
        hospital_name = None
        if hasattr(request.user, 'hospital_profile'):
            hospital_name = request.user.hospital_profile.name
        else:
            return Response({"error": "Only hospital admins can update inventory"}, status=status.HTTP_403_FORBIDDEN)

        blood_group = request.data.get('bloodGroup')
        quantity_raw = request.data.get('quantity', '0')
        try:
            new_quantity = int(quantity_raw if quantity_raw else '0')
        except ValueError:
            return Response({"error": "Quantity must be a number"}, status=status.HTTP_400_BAD_REQUEST)
            
        expiry_date = request.data.get('expiryDate')
        storage_location_name = request.data.get('location', 'Main Lab')

        if not blood_group:
            return Response({"error": "Blood group is required"}, status=status.HTTP_400_BAD_REQUEST)

        units = BiologicallyDerivedProduct.objects.filter(
            blood_group=blood_group, 
            status='AVAILABLE',
            procedure__appointment__location=hospital_name
        )
        current_count = units.count()

        loc, _ = StorageLocation.objects.get_or_create(name=storage_location_name)
        
        for unit in units:
            if expiry_date:
                unit.expiry_date = expiry_date
                unit.save()
            
            Specimen.objects.update_or_create(
                product=unit,
                defaults={'location': loc}
            )

        if new_quantity > current_count:
            diff = new_quantity - current_count
            dummy_patient = Patient.objects.filter(user__role='DONOR').first() or Patient.objects.first()
            
            for _ in range(diff):
                appointment = Appointment.objects.create(
                    patient=dummy_patient,
                    start_time=timezone.now(),
                    end_time=timezone.now(),
                    status='COMPLETED',
                    location=hospital_name
                )
                procedure = Procedure.objects.create(
                    appointment=appointment,
                    notes=f"Inventory correction (add) by {request.user.username}",
                    collection_date=timezone.now()
                )
                product = BiologicallyDerivedProduct.objects.create(
                    procedure=procedure,
                    product_code=f"UNIT-{uuid.uuid4().hex[:8].upper()}",
                    blood_group=blood_group,
                    status='AVAILABLE',
                    expiry_date=expiry_date if expiry_date else (timezone.now() + timezone.timedelta(days=35))
                )
                Specimen.objects.create(product=product, location=loc)
                
        elif new_quantity < current_count and new_quantity >= 0:
            diff = current_count - new_quantity
            units_to_remove = list(units[:diff])
            for unit in units_to_remove:
                try:
                    if hasattr(unit, 'procedure') and hasattr(unit.procedure, 'appointment'):
                        unit.procedure.appointment.delete()
                    else:
                        unit.delete()
                except Exception as e:
                    print(f"Error deleting unit during inventory update: {e}")
                    unit.delete()

        return Response({
            "message": f"Successfully updated {blood_group} inventory",
            "new_count": new_quantity
        })


class ProcedureViewSet(viewsets.ModelViewSet):
    queryset = Procedure.objects.all()
    serializer_class = ProcedureSerializer
    permission_classes = [permissions.IsAuthenticated]

class BiologicallyDerivedProductViewSet(viewsets.ModelViewSet):
    queryset = BiologicallyDerivedProduct.objects.all()
    serializer_class = BiologicallyDerivedProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    @decorators.action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        total_units = BiologicallyDerivedProduct.objects.count()
        available_units = BiologicallyDerivedProduct.objects.filter(status='AVAILABLE').count()
        return Response({
            "total_units": total_units,
            "available_units": available_units,
        })

class StorageLocationViewSet(viewsets.ModelViewSet):
    queryset = StorageLocation.objects.all()
    serializer_class = StorageLocationSerializer
    permission_classes = [permissions.IsAuthenticated]

class SpecimenViewSet(viewsets.ModelViewSet):
    queryset = Specimen.objects.all()
    serializer_class = SpecimenSerializer
    permission_classes = [permissions.IsAuthenticated]

class BloodRequestViewSet(viewsets.ModelViewSet):
    serializer_class = BloodRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        instance = serializer.save()
        if hasattr(self.request.user, 'hospital_profile'):
            Notification.objects.create(
                user=self.request.user,
                title="Blood Request Submitted",
                message=f"Your request for {instance.quantity} units of {instance.blood_group} has been submitted.",
                type='info'
            )

    def perform_update(self, serializer):
        instance = serializer.save()
        if 'status' in serializer.validated_data:
            # Notify the hospital about the status change
            try:
                # Assuming hospital_name matches the Hospital model name
                hospital = Hospital.objects.get(name=instance.hospital_name)
                if hospital.user:
                    status_msg = serializer.validated_data['status']
                    Notification.objects.create(
                        user=hospital.user,
                        title=f"Blood Request {status_msg}",
                        message=f"Your request for {instance.quantity} units of {instance.blood_group} has been {status_msg.lower()}.",
                        type='success' if status_msg == 'Approved' else 'warning'
                    )
            except Hospital.DoesNotExist:
                pass

    def get_queryset(self):
        qs = BloodRequest.objects.all().order_by('-created_at')
        if hasattr(self.request.user, 'hospital_profile'):
            return qs.filter(hospital_name=self.request.user.hospital_profile.name)
        return qs

    @decorators.action(detail=False, methods=['get'], url_path='emergency-requests')
    def emergency_requests(self, request):
        pending_emergencies = self.get_queryset().filter(is_emergency=True, status='Pending')
        serializer = self.get_serializer(pending_emergencies, many=True)
        return Response(serializer.data)

    @decorators.action(detail=True, methods=['get'], url_path='eligible_donors')
    def eligible_donors(self, request, pk=None):
        blood_request = self.get_object()
        # Simple exact match for now. Could be expanded to compatible blood types.
        donors = Patient.objects.filter(blood_group=blood_request.blood_group)
        
        results = []
        for donor in donors:
            # Find last donation date
            last_donation = Procedure.objects.filter(
                appointment__patient=donor
            ).order_by('-collection_date').first()
            
            last_donation_date = "Never"
            if last_donation:
                last_donation_date = last_donation.collection_date.strftime('%Y-%m-%d')
                
            results.append({
                "id": donor.id,
                "name": donor.full_name,
                "bloodGroup": donor.blood_group,
                "phone": donor.contact_info,
                "lastDonation": last_donation_date
            })
            
        return Response(results)

    @decorators.action(detail=False, methods=['get'], url_path='dashboard-stats')
    def dashboard_stats(self, request):
        hospital_name = None
        if hasattr(request.user, 'hospital_profile'):
            hospital_name = request.user.hospital_profile.name

        units_qs = BiologicallyDerivedProduct.objects.filter(status='AVAILABLE')
        if hospital_name:
            units_qs = units_qs.filter(procedure__appointment__location=hospital_name)
        
        available_groups_count = units_qs.values('blood_group').distinct().count()
        
        blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
        low_stock_count = 0
        for group in blood_groups:
            group_units = BiologicallyDerivedProduct.objects.filter(blood_group=group, status='AVAILABLE')
            if hospital_name:
                group_units = group_units.filter(procedure__appointment__location=hospital_name)
            
            count = group_units.count()
            if 0 < count < 10:
                low_stock_count += 1
        
        from django.utils import timezone
        next_week = timezone.now() + timezone.timedelta(days=7)
        expiry_qs = BiologicallyDerivedProduct.objects.filter(
            status='AVAILABLE', 
            expiry_date__lte=next_week,
            expiry_date__gte=timezone.now()
        )
        if hospital_name:
            expiry_qs = expiry_qs.filter(procedure__appointment__location=hospital_name)
            
        expiring_soon_count = expiry_qs.count()
        
        request_qs = BloodRequest.objects.filter(is_emergency=True, status='Pending')
        if hospital_name:
            request_qs = request_qs.filter(hospital_name=hospital_name)
            
        emergency_count = request_qs.count()
        
        return Response({
            "availableGroups": available_groups_count,
            "lowStockAlerts": low_stock_count,
            "expiryAlerts": expiring_soon_count,
            "emergencyRequests": emergency_count
        })

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

    @decorators.action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'status': 'success'})
