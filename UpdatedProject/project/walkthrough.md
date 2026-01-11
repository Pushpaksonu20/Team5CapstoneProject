# Backend Implementation Walkthrough

I have successfully added a Django backend to your project. Below is a summary of the capabilities and how to use them.

## 🚀 How to Run the Backend
1. Open a terminal in the `backend` folder.
2. Activate the virtual environment: `.\venv\Scripts\activate`
3. Run the server: `python manage.py runserver`

The API will be available at `http://127.0.0.1:8000/api/`.

## 🔐 Credentials for Testing
I have seeded the database with the following accounts for your testing:

| Role | Username | Password |
| :--- | :--- | :--- |
| **Super Admin** | `superadmin` | `admin123` |
| **Bank Admin** | `bankadmin` | `admin123` |

| **Donor** | `donor1` | `donor123` |
| **Hospital** | `hospital1` | `hosp123` |

## 📡 API Endpoints Summary

### Authentication
- `POST /api/auth/login/`: Login for all roles. Returns `access` and `refresh` tokens + `role`.
- `POST /api/auth/register/`: Create a new user account.
- `GET /api/auth/profile/`: Get current user info (requires JWT header).

### FHIR Blood Donation Resources
- `GET/POST /api/patient/`: Donor profiles.
- `GET/POST /api/appointment/`: Donation bookings.
- `GET /api/appointment/my-appointments/`: Specific for Logged-in donor.
- `GET/POST /api/observation/`: Medical screenings.
- `GET/POST /api/biologically-derived-product/`: Blood units inventory.
- `GET /api/biologically-derived-product/stats/`: Dashboard statistics.

## 🛠 Features Implemented
- **Persistent Storage**: All registered Donors and Hospitals are saved in the database with their respective profiles (`Patient` for donors, `Hospital` for hospitals).
- **Role-Based Access Control (RBAC)**: Custom User model support.
- **JWT Authentication**: Secure stateless authentication using `simplejwt`.
- **FHIR Architecture**: Data models mapped to HL7 FHIR standards (Patient, Observation, Specimen, etc.).
- **CORS Enabled**: Frontend can connect to this backend.

## 🔗 Integration Tip
In your frontend dashboard, when a user logs in, store the `access` token in `localStorage` or `cookies` and include it in the `Authorization: Bearer <token>` header for subsequent requests.

## 🟢 Currently Running
- **Frontend**: [http://localhost:5173/](http://localhost:5173/)
- **Backend**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

