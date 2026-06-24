from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Tuple
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
import math

class EmployeeService:
    @staticmethod
    def get_employees(
        db: Session, page: int = 1, limit: int = 20, search: str = None, department: str = None, video_id: str = None
    ) -> Tuple[List[Employee], int, int]:
        query = db.query(Employee)
        
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Employee.name.ilike(search_term),
                    Employee.employee_code.ilike(search_term)
                )
            )
            
        if department:
            query = query.filter(Employee.department == department)
            
        if video_id:
            from app.models.attendance import AttendanceRecord
            query = query.join(AttendanceRecord).filter(AttendanceRecord.video_id == video_id)
            
        total = query.count()
        pages = math.ceil(total / limit) if total > 0 else 0
        offset = (page - 1) * limit
        
        items = query.order_by(Employee.created_at.desc()).offset(offset).limit(limit).all()
        return items, total, pages

    @staticmethod
    def get_employee(db: Session, employee_id: str) -> Employee:
        return db.query(Employee).filter(Employee.id == employee_id).first()
        
    @staticmethod
    def get_employee_by_code(db: Session, code: str) -> Employee:
        return db.query(Employee).filter(Employee.employee_code == code).first()

    @staticmethod
    def create_employee(db: Session, employee_in: EmployeeCreate) -> Employee:
        db_employee = Employee(**employee_in.model_dump())
        db.add(db_employee)
        db.commit()
        db.refresh(db_employee)
        return db_employee

    @staticmethod
    def update_employee(db: Session, employee_id: str, employee_in: EmployeeUpdate) -> Employee:
        db_employee = EmployeeService.get_employee(db, employee_id)
        if not db_employee:
            return None
            
        update_data = employee_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_employee, key, value)
            
        db.commit()
        db.refresh(db_employee)
        return db_employee

    @staticmethod
    def delete_employee(db: Session, employee_id: str) -> bool:
        db_employee = EmployeeService.get_employee(db, employee_id)
        if not db_employee:
            return False
            
        db_employee.is_active = False  # Soft delete
        db.commit()
        return True
