import os
import sys

# Add the backend directory to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base
from app.models.user import *
from app.models.employee import *
from app.models.attendance import *
from app.models.tracking_log import *
from app.models.video import *

from create_admin import create_admin
from seed_employees import seed_employees

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    print("Seeding database with default admin and employees...")
    try:
        create_admin()
    except Exception as e:
        print(f"Error creating admin: {e}")
    try:
        seed_employees()
    except Exception as e:
        print(f"Error seeding employees: {e}")
    print("Database initialization complete.")

if __name__ == "__main__":
    init_db()
