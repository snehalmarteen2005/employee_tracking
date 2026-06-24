"""Employee management router — Member 2 implements this."""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User as UserModel
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse, PaginatedEmployeeResponse
from app.services.employee_service import EmployeeService
router = APIRouter()


@router.get("/", response_model=PaginatedEmployeeResponse)
def list_employees(page: int = 1, limit: int = 20, search: str | None = None, department: str | None = None, video_id: str | None = None, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """List all employees with pagination and filters."""
    items, total, pages = EmployeeService.get_employees(db, page, limit, search, department, video_id)
    return {"items": items, "total": total, "page": page, "pages": pages}


@router.post("/", response_model=EmployeeResponse)
def create_employee(employee_in: EmployeeCreate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """Create a new employee record."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    if EmployeeService.get_employee_by_code(db, employee_in.employee_code):
        raise HTTPException(status_code=400, detail="Employee code already registered")
    return EmployeeService.create_employee(db, employee_in)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """Get employee detail."""
    db_employee = EmployeeService.get_employee(db, employee_id)
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return db_employee


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: str, employee_in: EmployeeUpdate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """Update employee information."""
    db_employee = EmployeeService.update_employee(db, employee_id, employee_in)
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return db_employee


@router.delete("/{employee_id}")
def delete_employee(employee_id: str, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """Soft-delete an employee."""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    success = EmployeeService.delete_employee(db, employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"success": True}


@router.post("/{employee_id}/face")
def upload_face_image(employee_id: str, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    """Upload a face image for an employee and generate embedding."""
    # Only admins or HR can register faces
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required to register faces")

    from app.services.recognition_service import recognition_service

    success = recognition_service.register_face(db, employee_id, file)
    return {"success": bool(success)}


@router.get("/{employee_id}/timeline")
def get_employee_timeline(employee_id: str, date: str | None = None, db: Session = Depends(get_db)):
    """Get movement timeline for an employee on a given date."""
    # TODO: Member 2
    return {"entries": []}
