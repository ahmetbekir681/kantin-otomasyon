
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from backend.app.core.database import get_db
from backend.app.models.account import Account
from backend.app.models.student import Student
from backend.app.models.transaction import Transaction
from backend.app.schemas.transaction import DepositRequest

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post("/deposit", status_code=201)
def deposit_money(
    deposit_data: DepositRequest,
    db: Session = Depends(get_db)
):
    try:
        student = db.query(Student).filter(
            Student.id == deposit_data.student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        account = db.query(Account).filter(
            Account.student_id == deposit_data.student_id
        ).with_for_update().first()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci hesabı bulunamadı."
            )

        account.balance += deposit_data.amount

        new_transaction = Transaction(
            account_id=account.id,
            transaction_type="DEPOSIT",
            amount=deposit_data.amount,
            description=deposit_data.description
        )

        db.add(new_transaction)
        db.commit()

        db.refresh(account)
        db.refresh(new_transaction)

        return {
            "message": "Para yükleme işlemi başarılı.",
            "student_id": student.id,
            "student_name": f"{student.first_name} {student.last_name}",
            "loaded_amount": new_transaction.amount,
            "new_balance": account.balance,
            "transaction_id": new_transaction.id
        }

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Para yükleme işlemi gerçekleştirilemedi."
        )
