from app.database import SessionLocal
from app.models.employee import Employee
from app.models.attendance import AttendanceRecord
from app.models.tracking_log import TrackingLog
from app.models.video import Video, VideoJob
from app.models.user import User

def seed_employees():
    db = SessionLocal()
    
    mock_data = [
        {"employee_code": "EMP-001", "name": "Alice Johnson", "department": "Engineering", "designation": "Senior Developer"},
        {"employee_code": "EMP-002", "name": "Bob Martinez", "department": "Engineering", "designation": "Backend Developer"},
        {"employee_code": "EMP-003", "name": "Clara Davis", "department": "Design", "designation": "UI/UX Designer"},
        {"employee_code": "EMP-004", "name": "David Kim", "department": "Marketing", "designation": "Marketing Manager"},
        {"employee_code": "EMP-005", "name": "Emma Wilson", "department": "Human Resources", "designation": "HR Lead"},
        {"employee_code": "EMP-006", "name": "Frank Thompson", "department": "Finance", "designation": "Financial Analyst"},
        {"employee_code": "EMP-007", "name": "Grace Lee", "department": "Engineering", "designation": "Frontend Developer"},
        {"employee_code": "EMP-008", "name": "Henry Nguyen", "department": "Operations", "designation": "Ops Manager"},
        {"employee_code": "EMP-009", "name": "Isabella Garcia", "department": "Sales", "designation": "Sales Executive"},
        {"employee_code": "EMP-010", "name": "James Brown", "department": "Product", "designation": "Product Manager"},
        {"employee_code": "EMP-011", "name": "Karen White", "department": "Engineering", "designation": "DevOps Engineer"},
        {"employee_code": "EMP-012", "name": "Leo Singh", "department": "Design", "designation": "Graphic Designer"},
        {"employee_code": "EMP-013", "name": "Maya Patel", "department": "Finance", "designation": "Accountant"},
        {"employee_code": "EMP-014", "name": "Nathan Scott", "department": "Marketing", "designation": "Content Writer"},
        {"employee_code": "EMP-015", "name": "Olivia Chen", "department": "Engineering", "designation": "QA Engineer"},
        {"employee_code": "EMP-016", "name": "Peter Wang", "department": "Sales", "designation": "Sales Manager"},
        {"employee_code": "EMP-017", "name": "Quinn Adams", "department": "Human Resources", "designation": "Recruiter"},
        {"employee_code": "EMP-018", "name": "Rachel Green", "department": "Operations", "designation": "Logistics Lead"},
        {"employee_code": "EMP-019", "name": "Sam Turner", "department": "Product", "designation": "Business Analyst"},
        {"employee_code": "EMP-020", "name": "Tina Roberts", "department": "Engineering", "designation": "ML Engineer"},
    ]
    
    added = 0
    for data in mock_data:
        # Check if exists
        existing = db.query(Employee).filter(Employee.employee_code == data["employee_code"]).first()
        if not existing:
            emp = Employee(**data)
            db.add(emp)
            added += 1
            
    db.commit()
    db.close()
    print(f"Seeded {added} employees ({len(mock_data)} total defined, {len(mock_data) - added} already existed)")

if __name__ == "__main__":
    seed_employees()
