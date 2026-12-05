
from datetime import datetime, date, time, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func, or_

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
    TransactionResponse,
    TransactionReverseRequest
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


# ISLEM IADE ET - ADMIN VE CANTEEN_STAFF
@router.post("/{transaction_id}/reverse")
def reverse_transaction(
    transaction_id: int,
    reverse_data: TransactionReverseRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("ADMIN", "CANTEEN_STAFF")
    )
):
    try:
        reason = reverse_data.reason.strip()

        if len(reason) < 3:
            raise HTTPException(
                status_code=400,
                detail="İade gerekçesi en az 3 karakter olmalıdır."
            )

        transaction = db.query(Transaction).filter(
            Transaction.id == transaction_id
        ).with_for_update().first()

        if transaction is None:
            raise HTTPException(
                status_code=404,
                detail="İşlem bulunamadı."
            )

        if transaction.reversed_at is not None:
            raise HTTPException(
                status_code=409,
                detail="Bu işlem daha önce iade edilmiş."
            )

        role = str(current_user.role).upper()

        if role == "CANTEEN_STAFF" and transaction.transaction_type != "PURCHASE":
            raise HTTPException(
                status_code=403,
                detail="Kantin personeli yalnızca alışveriş işlemlerini iade edebilir."
            )

        if transaction.transaction_type not in ["DEPOSIT", "PURCHASE"]:
            raise HTTPException(
                status_code=400,
                detail="Bu işlem türü iade edilemez."
            )

        account = db.query(Account).filter(
            Account.id == transaction.account_id
        ).with_for_update().first()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="İşleme ait hesap bulunamadı."
            )

        if transaction.transaction_type == "DEPOSIT":
            if account.balance < transaction.amount:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Para yüklemesi iade edilemedi. "
                        "Öğrencinin mevcut bakiyesi iade tutarından düşük."
                    )
                )

            account.balance -= transaction.amount

        elif transaction.transaction_type == "PURCHASE":
            account.balance += transaction.amount

        transaction.reversed_at = datetime.now(timezone.utc)
        transaction.reversed_by_user_id = current_user.id
        transaction.reversal_reason = reason

        db.commit()

        db.refresh(account)
        db.refresh(transaction)

        return {
            "message": "İşlem başarıyla iade edildi.",
            "transaction_id": transaction.id,
            "transaction_type": transaction.transaction_type,
            "refunded_amount": transaction.amount,
            "reversed_at": transaction.reversed_at,
            "reversed_by_user_id": transaction.reversed_by_user_id,
            "reversal_reason": transaction.reversal_reason,
            "new_balance": account.balance
        }

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="İade işlemi gerçekleştirilemedi."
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


# TARIH ARALIGINA GORE ISLEM FILTRELEME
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

    start_datetime = datetime.combine(start_date, time.min)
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


# ISIM VE ISLEM TURUNE GORE BIRLESIK FILTRELEME
# ADMIN TUM ISLEMLERI, CANTEEN_STAFF SADECE ALISVERISLERI GORUR
@router.get(
    "/filter",
    response_model=list[TransactionResponse]
)
def filter_transactions(
    student_name: str | None = None,
    transaction_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("ADMIN", "CANTEEN_STAFF")
    )
):
    query = (
        db.query(Transaction, Student.first_name, Student.last_name)
        .join(Account, Transaction.account_id == Account.id)
        .join(Student, Account.student_id == Student.id)
    )

    role = str(current_user.role).upper()

    if role == "CANTEEN_STAFF":
        query = query.filter(
            Transaction.transaction_type == "PURCHASE"
        )

    if student_name and student_name.strip():
        search_text = f"%{student_name.strip()}%"

        query = query.filter(
            or_(
                Student.first_name.ilike(search_text),
                Student.last_name.ilike(search_text),
                (
                    Student.first_name + " " + Student.last_name
                ).ilike(search_text)
            )
        )

    if transaction_type:
        transaction_type = transaction_type.strip().upper()

        if transaction_type not in ["DEPOSIT", "PURCHASE"]:
            raise HTTPException(
                status_code=400,
                detail="Geçersiz işlem türü. DEPOSIT veya PURCHASE kullanın."
            )

        if role == "CANTEEN_STAFF" and transaction_type != "PURCHASE":
            raise HTTPException(
                status_code=403,
                detail="Kantin personeli para yükleme işlemlerini görüntüleyemez."
            )

        query = query.filter(
            Transaction.transaction_type == transaction_type
        )

    results = query.order_by(
        Transaction.created_at.desc()
    ).all()

    transactions = []

    for transaction, first_name, last_name in results:
        transactions.append({
            "id": transaction.id,
            "account_id": transaction.account_id,
            "transaction_type": transaction.transaction_type,
            "amount": transaction.amount,
            "description": transaction.description,
            "created_at": transaction.created_at,
            "student_name": f"{first_name} {last_name}",
            "reversed_at": transaction.reversed_at,
            "reversed_by_user_id": transaction.reversed_by_user_id,
            "reversal_reason": transaction.reversal_reason
        })

    return transactions


# GUNLUK ISLEM RAPORU - SADECE ADMIN
@router.get("/report/daily")
def get_daily_report(
    report_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    start_datetime = datetime.combine(report_date, time.min)
    end_datetime = datetime.combine(
        report_date + timedelta(days=1),
        time.min
    )

    daily_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime,
        Transaction.reversed_at.is_(None)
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

    start_datetime = datetime(year, month, 1)

    if month == 12:
        end_datetime = datetime(year + 1, 1, 1)
    else:
        end_datetime = datetime(year, month + 1, 1)

    monthly_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime,
        Transaction.reversed_at.is_(None)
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


# GENEL FINANSAL RAPOR - SADECE ADMIN
@router.get("/report/summary")
def get_summary_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    total_deposit = db.query(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "DEPOSIT",
        Transaction.reversed_at.is_(None)
    ).scalar()

    total_purchase = db.query(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "PURCHASE",
        Transaction.reversed_at.is_(None)
    ).scalar()

    total_balance = db.query(
        func.coalesce(func.sum(Account.balance), 0)
    ).scalar()

    total_students = db.query(
        func.count(Student.id)
    ).scalar()

    total_cards = db.query(
        func.count(Card.id)
    ).scalar()

    return {
        "total_deposit": total_deposit,
        "total_purchase": total_purchase,
        "total_balance": total_balance,
        "total_students": total_students,
        "total_cards": total_cards
    }


# GECEN AYIN EN COK ALISVERIS YAPAN OGRENCISI - SADECE ADMIN
@router.get("/report/top-spender")
def get_last_month_top_spender(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    now = datetime.now()

    this_month_start = datetime(now.year, now.month, 1)

    if now.month == 1:
        last_month_start = datetime(now.year - 1, 12, 1)
    else:
        last_month_start = datetime(now.year, now.month - 1, 1)

    result = db.query(
        Student.id.label("student_id"),
        Student.first_name,
        Student.last_name,
        Student.classroom,
        func.sum(Transaction.amount).label("total_spent")
    ).join(
        Account,
        Account.student_id == Student.id
    ).join(
        Transaction,
        Transaction.account_id == Account.id
    ).filter(
        Transaction.transaction_type == "PURCHASE",
        Transaction.created_at >= last_month_start,
        Transaction.created_at < this_month_start,
        Transaction.reversed_at.is_(None)
    ).group_by(
        Student.id,
        Student.first_name,
        Student.last_name,
        Student.classroom
    ).order_by(
        func.sum(Transaction.amount).desc()
    ).first()

    if result is None:
        return {
            "has_data": False,
            "message": "Geçen ay alışveriş yapan öğrenci bulunamadı."
        }

    return {
        "has_data": True,
        "student_id": result.student_id,
        "student_name": f"{result.first_name} {result.last_name}",
        "classroom": result.classroom,
        "total_spent": result.total_spent,
        "year": last_month_start.year,
        "month": last_month_start.month
    }
