# Backend Implementation Plan

## Goal
Add a secure, scalable Django backend to the existing frontend application, implementing JWT authentication and a FHIR-based blood donation management system as per the provided architecture.

## Proposed Changes

### 1. Project Structure
- Create a new directory `backend` within the project root.
- Initialize a Django project named `config`.
- Create a `requirements.txt` file.

### 2. Authentication (App: `accounts`)
- **JWT Integration**: Use `djangorestframework-simplejwt`.
- **User Model**: Custom User model extending `AbstractUser`.
    - **Roles**: `SuperAdmin`, `BankAdmin`, `Donor`, `Hospital`.
- **APIs**:
    - `POST /api/auth/login/` (Unified Login - returns token and user role)
    - `POST /api/auth/register/donor/` (Public registration for Donors)
    - `POST /api/auth/register/hospital/` (Admin created or specific verification flow)
    - `POST /api/auth/register/bank-admin/` (SuperAdmin created)
    - `POST /api/auth/token/refresh/`

### 3. Core Business Logic (App: `blood_services`)
Implement FHIR resources as Django Models:
- **Patient**: Donor profile (Name, DOB, Gender, Contact, Donor ID).
- **Observation**: Medical screening results (Blood Group, Hemoglobin, BP) and Eligibility Status.
- **DiagnosticReport**: Grouping of lab tests.
- **Appointment**: Donation booking.
- **Procedure**: The actual blood donation event.
- **BiologicallyDerivedProduct**: The blood unit record.
- **Specimen/Location**: Storage and inventory tracking.

### 4. API Endpoints
#### Authentication & Profile
- `POST /api/auth/login/`
- `GET /api/auth/profile/` (Get current logged-in user details)

#### Domain Resources (FHIR-like)
*Standard CRUD operations (GET/POST/PUT/PATCH/DELETE) will be supported for authorized roles.*

- **Patient (Donors)**
    - `GET /api/patient/` (List all donors - Admin/Hospital)
    - `GET /api/patient/{id}/` (Get specific donor details)
- **Appointments**
    - `GET /api/appointment/` (List appointments)
    - `GET /api/appointment/my-appointments/` (For logged-in donor)
- **Observations (Screenings)**
    - `GET /api/observation/?patient={id}` (Get screenings for a donor)
- **Blood Inventory**
    - `GET /api/biologically-derived-product/` (Current inventory)
    - `GET /api/biologically-derived-product/stats/` (Dashboard aggregate data)


### 5. Frontend Integration
- Update frontend to proxy requests to backend (during dev) or configure CORS.
- Implement `LoginService` in frontend to handle token acquisition and storage.

## Verification Plan
### Automated Tests
- Django Unit Tests for Models and Serializers.
- API Tests for Endpoints (using `APITestCase`).

### Manual Verification
- Use Postman/curl to test Login and Token generation.
- Test full flow: Register Donor -> Book Appointment -> Record Donation -> Check Inventory.
