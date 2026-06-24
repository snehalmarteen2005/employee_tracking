"""Create an admin user for local development.

Usage:
    python create_admin.py
"""
from app.database import SessionLocal
from app.models.user import User
from app.utils.security import hash_password


def create_admin(email: str = "admin@localhost", password: str = "adminpass"):
    db = SessionLocal()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        print("Admin user already exists:", existing.email)
        db.close()
        return

    user = User(email=email, hashed_password=hash_password(password), full_name="Admin User", role="admin")
    db.add(user)
    db.commit()
    db.refresh(user)
    print("Created admin user:", user.email)
    db.close()


if __name__ == "__main__":
    create_admin()
