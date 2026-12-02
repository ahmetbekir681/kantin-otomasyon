
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.dependencies import require_roles
from backend.app.models.user import User
from backend.app.models.student import Student
from backend.app.models.account import Account
from backend.app.schemas.student import (
    StudentCreate,
    StudentResponse
)

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


# OGRENCI OLUSTUR - SADECE ADMIN
@router.post("/", response_model=StudentResponse, status_code=201)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    new_student = Student(
        first_name=student_data.first_name,
        last_name=student_data.last_name,
        classroom=student_data.classroom
    )

    try:
        db.add(new_student)
        db.flush()

        new_account = Account(
            student_id=new_student.id,
            balance=0
        )

        db.add(new_account)
        db.commit()
        db.refresh(new_student)

        return new_student

    except Exception:
        db.rollback()
        raise


# OGRENCILERI LISTELE - SADECE ADMIN
@router.get("/", response_model=list[StudentResponse])
def get_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    return db.query(Student).order_by(Student.id).all()


# OGRENCI DETAYI - SADECE ADMIN
@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Öğrenci bulunamadı."
        )

    return student
