
from datetime import datetime, date, time, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func

from backend.app.core.database import get_db
from backend.app.core.dependencies import require_roles
from backend.app.models.user import User
from backend.app.models.account import Account
from backend.app.models.student import Student
from backend.app.models.card import Card
from backend.app.models.transaction import Transaction
from backend.app.schemas.transaction import (
    DepositRequest,
    PurchaseRequest,
    TransactionResponse
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


# PARA YUKLEME - SADECE ADMIN
@router.post("/deposit", status_code=201)
def deposit_money(
    deposit_data: DepositRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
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


# KANTIN ALISVERISI - ADMIN VE CANTEEN_STAFF
@router.post("/purchase", status_code=201)
def purchase(
    purchase_data: PurchaseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("ADMIN", "CANTEEN_STAFF")
    )
):
    try:
        existing_transaction = db.query(Transaction).filter(
            Transaction.idempotency_key == purchase_data.idempotency_key
        ).first()

        if existing_transaction:
            raise HTTPException(
                status_code=409,
                detail="Bu alışveriş işlemi daha önce gerçekleştirilmiş."
            )

        card = db.query(Card).filter(
            Card.card_uid == purchase_data.card_uid.strip().upper()
        ).first()

        if card is None:
            raise HTTPException(
                status_code=404,
                detail="Kart sistemde kayıtlı değil."
            )

        student = db.query(Student).filter(
            Student.id == card.student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        account = db.query(Account).filter(
            Account.student_id == student.id
        ).with_for_update().first()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci hesabı bulunamadı."
            )

        existing_transaction = db.query(Transaction).filter(
            Transaction.idempotency_key == purchase_data.idempotency_key
        ).first()

        if existing_transaction:
            raise HTTPException(
                status_code=409,
                detail="Bu alışveriş işlemi daha önce gerçekleştirilmiş."
            )

        if account.balance < purchase_data.amount:
            raise HTTPException(
                status_code=400,
                detail="Yetersiz bakiye."
            )

        account.balance -= purchase_data.amount

        new_transaction = Transaction(
            account_id=account.id,
            transaction_type="PURCHASE",
            amount=purchase_data.amount,
            description=purchase_data.description,
            idempotency_key=purchase_data.idempotency_key
        )

        db.add(new_transaction)
        db.commit()

        db.refresh(account)
        db.refresh(new_transaction)

        return {
            "message": "Alışveriş işlemi başarılı.",
            "student_id": student.id,
            "student_name": f"{student.first_name} {student.last_name}",
            "purchased_amount": new_transaction.amount,
            "remaining_balance": account.balance,
            "transaction_id": new_transaction.id
        }

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Bu işlem anahtarı daha önce kullanılmış."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Alışveriş işlemi gerçekleştirilemedi."
        )


# BUTUN ISLEMLERI LISTELE - SADECE ADMIN
@router.get("/", response_model=list[TransactionResponse])
def get_all_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    transactions = db.query(Transaction).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# OGRENCIYE GORE ISLEM GECMISI - SADECE ADMIN
@router.get(
    "/student/{student_id}",
    response_model=list[TransactionResponse]
)
def get_student_transactions(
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

    account = db.query(Account).filter(
        Account.student_id == student_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Öğrenci hesabı bulunamadı."
        )

    transactions = db.query(Transaction).filter(
        Transaction.account_id == account.id
    ).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# ISLEM TURUNE GORE FILTRELEME - SADECE ADMIN
@router.get(
    "/type/{transaction_type}",
    response_model=list[TransactionResponse]
)
def get_transactions_by_type(
    transaction_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    transaction_type = transaction_type.strip().upper()

    if transaction_type not in ["DEPOSIT", "PURCHASE"]:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz işlem türü. DEPOSIT veya PURCHASE kullanın."
        )

    transactions = db.query(Transaction).filter(
        Transaction.transaction_type == transaction_type
    ).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# TARIH ARALIGINA GORE ISLEM FILTRELEME - SADECE ADMIN
@router.get(
    "/date-range",
    response_model=list[TransactionResponse]
)
def get_transactions_by_date(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    start_datetime = datetime.combine(
        start_date,
        time.min
    )

    end_datetime = datetime.combine(
        end_date + timedelta(days=1),
        time.min
    )

    transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    ).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# BIRLESIK ISLEM FILTRELEME - SADECE ADMIN
@router.get(
    "/filter",
    response_model=list[TransactionResponse]
)
def filter_transactions(
    student_id: int | None = None,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    query = db.query(Transaction)

    if student_id is not None:
        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        account = db.query(Account).filter(
            Account.student_id == student_id
        ).first()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci hesabı bulunamadı."
            )

        query = query.filter(
            Transaction.account_id == account.id
        )

    if transaction_type is not None:
        transaction_type = transaction_type.strip().upper()

        if transaction_type not in ["DEPOSIT", "PURCHASE"]:
            raise HTTPException(
                status_code=400,
                detail="Geçersiz işlem türü. DEPOSIT veya PURCHASE kullanın."
            )

        query = query.filter(
            Transaction.transaction_type == transaction_type
        )

    if start_date is not None:
        start_datetime = datetime.combine(
            start_date,
            time.min
        )

        query = query.filter(
            Transaction.created_at >= start_datetime
        )

    if end_date is not None:
        end_datetime = datetime.combine(
            end_date + timedelta(days=1),
            time.min
        )

        query = query.filter(
            Transaction.created_at < end_datetime
        )

    transactions = query.order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# GUNLUK ISLEM RAPORU - SADECE ADMIN
@router.get("/report/daily")
def get_daily_report(
    report_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    start_datetime = datetime.combine(
        report_date,
        time.min
    )

    end_datetime = datetime.combine(
        report_date + timedelta(days=1),
        time.min
    )

    daily_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    )

    deposit_count, deposit_total = daily_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).first()

    purchase_count, purchase_total = daily_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "PURCHASE"
    ).first()

    total_transactions = daily_transactions.count()

    net_amount = deposit_total - purchase_total

    return {
        "report_date": report_date,
        "total_transactions": total_transactions,
        "deposit_count": deposit_count,
        "deposit_total": deposit_total,
        "purchase_count": purchase_count,
        "purchase_total": purchase_total,
        "net_amount": net_amount
    }


# AYLIK ISLEM RAPORU - SADECE ADMIN
@router.get("/report/monthly")
def get_monthly_report(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    if month < 1 or month > 12:
        raise HTTPException(
            status_code=400,
            detail="Ay değeri 1 ile 12 arasında olmalıdır."
        )

    if year < 2000 or year > 2100:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz yıl."
        )

    start_datetime = datetime(
        year,
        month,
        1
    )

    if month == 12:
        end_datetime = datetime(
            year + 1,
            1,
            1
        )
    else:
        end_datetime = datetime(
            year,
            month + 1,
            1
        )

    monthly_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    )

    deposit_count, deposit_total = monthly_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).first()

    purchase_count, purchase_total = monthly_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "PURCHASE"
    ).first()

    total_transactions = monthly_transactions.count()

    net_amount = deposit_total - purchase_total

    return {
        "report_year": year,
        "report_month": month,
        "total_transactions": total_transactions,
        "deposit_count": deposit_count,
        "deposit_total": deposit_total,
        "purchase_count": purchase_count,
        "purchase_total": purchase_total,
        "net_amount": net_amount
    }
