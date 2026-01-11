import requests

login_url = "http://127.0.0.1:8000/api/auth/login/"
eval_url = "http://127.0.0.1:8000/api/observation/evaluate-donor/"

# Login as bankadmin
login_res = requests.post(login_url, json={"username": "bankadmin", "password": "admin123"})
if login_res.status_code != 200:
    print(f"Login failed: {login_res.text}")
    exit()

token = login_res.json().get("access")
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

payload = {
    "donationId": "DNR-0BFCC229",
    "gender": "male",
    "haemoglobin": "13.4",
    "systolicBP": "120",
    "diastolicBP": "80",
    "bloodGroup": "A+"
}

res = requests.post(eval_url, json=payload, headers=headers)
print(f"Status: {res.status_code}")
print(f"Response: {res.text}")
