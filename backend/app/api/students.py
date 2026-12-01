
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.core.database import get_db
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


@router.post("/", response_model=StudentResponse, status_code=201)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    new_student = Student(
        student_number=student_data.student_number,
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

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Bu okul numarası zaten kayıtlı."
        )

    except Exception:
        db.rollback()
        raise


@router.get("/", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).order_by(Student.id).all()


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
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
