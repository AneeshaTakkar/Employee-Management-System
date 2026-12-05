import bcrypt
import random
import secrets
import numpy as np
from datetime import datetime, timedelta
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.environ.get("MONGO_URI")
if not MONGO_URI:
    raise RuntimeError("MONGO_URI environment variable is required")

try:
    import face_recognition
    FR_AVAILABLE = True
except ImportError:
    FR_AVAILABLE = False

client = MongoClient(MONGO_URI)
db = client.get_database()

try:
    db.command('ping')
    print("Connected to MongoDB successfully!")
except Exception:
    raise RuntimeError("Could not connect to MongoDB")

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# Demo seeding is destructive. It requires an explicit opt-in and generated credentials.
if os.environ.get('ALLOW_DEMO_SEED') != 'true':
    raise RuntimeError("Set ALLOW_DEMO_SEED=true to run destructive demo seeding")

admin_password = os.environ.get('SEED_ADMIN_PASSWORD') or secrets.token_urlsafe(24)
employee_password = os.environ.get('SEED_EMPLOYEE_PASSWORD') or secrets.token_urlsafe(24)

print("[INFO] Clearing existing demo data...")
db.users.delete_many({'role': 'employee'})
db.attendance.delete_many({})
db.leaves.delete_many({})
db.face_encodings.delete_many({})

admin_email = os.environ.get('SEED_ADMIN_EMAIL', 'admin@example.com').strip().lower()
admin_data = {
    'name': 'Admin User',
    'email': admin_email,
    'password': hash_password(admin_password),
    'role': 'admin',
    'created_at': datetime.now(),
    'active': True,
    'department': 'Administration'
}
if not db.users.find_one({'email': admin_email}):
    db.users.insert_one(admin_data)

EMPLOYEE_IMAGES_DIR = os.path.join(os.path.dirname(__file__), 'static', 'images', 'employees')
sample_image_files = []
if os.path.exists(EMPLOYEE_IMAGES_DIR):
    sample_image_files = [f for f in os.listdir(EMPLOYEE_IMAGES_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

departments = ['Engineering', 'Marketing', 'Sales', 'HR', 'Finance']
sample_employees = []
employee_ids = []

for i in range(1, 21):
    image_file = sample_image_files[(i - 1) % len(sample_image_files)] if sample_image_files else None
    sample_employees.append({
        'name': f'Employee {i}',
        'email': f'employee{i}@example.com',
        'department': departments[(i - 1) % 5],
        'image_file': image_file
    })

for emp in sample_employees:
    existing_emp = db.users.find_one({'email': emp['email']})
    if not existing_emp:
        result = db.users.insert_one({
            'name': emp['name'],
            'email': emp['email'],
            'password': hash_password(employee_password),
            'role': 'employee',
            'created_at': datetime.now(),
            'active': True,
            'department': emp['department']
        })
        employee_ids.append(result.inserted_id)
    else:
        employee_ids.append(existing_emp['_id'])

print("[OK] Demo users seeded with environment-supplied or newly generated credentials")
print("[INFO] Do not print credentials or password values to logs")
