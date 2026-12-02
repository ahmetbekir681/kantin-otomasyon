from datetime import datetime, date, time, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from backend.app.core.database import get_db
from sqlalchemy import func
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


# PARA YUKLEME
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


# KANTIN ALISVERISI
@router.post("/purchase", status_code=201)
def purchase(
    purchase_data: PurchaseRequest,
    db: Session = Depends(get_db)
):
    try:
        # 1. İşlem anahtarının daha önce kullanılıp
        # kullanılmadığını kontrol et
        existing_transaction = db.query(Transaction).filter(
            Transaction.idempotency_key == purchase_data.idempotency_key
        ).first()

        if existing_transaction:
            raise HTTPException(
                status_code=409,
                detail="Bu alışveriş işlemi daha önce gerçekleştirilmiş."
            )

        # 2. Kartı bul
        card = db.query(Card).filter(
            Card.card_uid == purchase_data.card_uid.strip().upper()
        ).first()

        if card is None:
            raise HTTPException(
                status_code=404,
                detail="Kart sistemde kayıtlı değil."
            )

        # 3. Öğrenciyi bul
        student = db.query(Student).filter(
            Student.id == card.student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        # 4. Hesabı kilitleyerek bul
        account = db.query(Account).filter(
            Account.student_id == student.id
        ).with_for_update().first()

        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci hesabı bulunamadı."
            )

        # 5. Hesap kilitlendikten sonra işlem anahtarını
        # tekrar kontrol et
        existing_transaction = db.query(Transaction).filter(
            Transaction.idempotency_key == purchase_data.idempotency_key
        ).first()

        if existing_transaction:
            raise HTTPException(
                status_code=409,
                detail="Bu alışveriş işlemi daha önce gerçekleştirilmiş."
            )

        # 6. Yeterli bakiye kontrolü
        if account.balance < purchase_data.amount:
            raise HTTPException(
                status_code=400,
                detail="Yetersiz bakiye."
            )

        # 7. Bakiyeden para düş
        account.balance -= purchase_data.amount

        # 8. İşlemi kaydet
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

        # 9. İşlem sonucunu döndür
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



# BUTUN ISLEMLERI LISTELE
@router.get("/", response_model=list[TransactionResponse])
def get_all_transactions(
    db: Session = Depends(get_db)
):
    transactions = db.query(Transaction).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions


# OGRENCIYE GORE ISLEM GECMISI
@router.get(
    "/student/{student_id}",
    response_model=list[TransactionResponse]
)
def get_student_transactions(
    student_id: int,
    db: Session = Depends(get_db)
):
    # 1. Öğrenciyi bul
    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Öğrenci bulunamadı."
        )

    # 2. Öğrencinin hesabını bul
    account = db.query(Account).filter(
        Account.student_id == student_id
    ).first()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Öğrenci hesabı bulunamadı."
        )

    # 3. Öğrencinin işlemlerini getir
    transactions = db.query(Transaction).filter(
        Transaction.account_id == account.id
    ).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions

# ISLEM TURUNE GORE FILTRELEME
@router.get(
    "/type/{transaction_type}",
    response_model=list[TransactionResponse]
)
def get_transactions_by_type(
    transaction_type: str,
    db: Session = Depends(get_db)
):
    # İşlem türünü standartlaştır
    transaction_type = transaction_type.strip().upper()

    # Geçerli işlem türlerini kontrol et
    if transaction_type not in ["DEPOSIT", "PURCHASE"]:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz işlem türü. DEPOSIT veya PURCHASE kullanın."
        )

    # İşlemleri getir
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
    db: Session = Depends(get_db)
):
    # Tarih kontrolü
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    # Bitiş gününün tamamını kapsa
    start_datetime = datetime.combine(
        start_date,
        time.min
    )

    end_datetime = datetime.combine(
        end_date + timedelta(days=1),
        time.min
    )

    # İşlemleri getir
    transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    ).order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions

# BIRLESIK ISLEM FILTRELEME
@router.get(
    "/filter",
    response_model=list[TransactionResponse]
)
def filter_transactions(
    student_id: int | None = None,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db)
):
    # 1. Başlangıç ve bitiş tarihi kontrolü
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Başlangıç tarihi bitiş tarihinden sonra olamaz."
        )

    # 2. Temel sorguyu oluştur
    query = db.query(Transaction)

    # 3. Öğrenci filtresi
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

    # 4. İşlem türü filtresi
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

    # 5. Başlangıç tarihi filtresi
    if start_date is not None:
        start_datetime = datetime.combine(
            start_date,
            time.min
        )

        query = query.filter(
            Transaction.created_at >= start_datetime
        )

    # 6. Bitiş tarihi filtresi
    if end_date is not None:
        end_datetime = datetime.combine(
            end_date + timedelta(days=1),
            time.min
        )

        query = query.filter(
            Transaction.created_at < end_datetime
        )

    # 7. Sonuçları getir
    transactions = query.order_by(
        Transaction.created_at.desc()
    ).all()

    return transactions

# GUNLUK ISLEM RAPORU
@router.get("/report/daily")
def get_daily_report(
    report_date: date,
    db: Session = Depends(get_db)
):
    # Seçilen günün başlangıcı ve bitişi
    start_datetime = datetime.combine(
        report_date,
        time.min
    )

    end_datetime = datetime.combine(
        report_date + timedelta(days=1),
        time.min
    )

    # Seçilen güne ait işlemler
    daily_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    )

    # Para yükleme toplamı ve sayısı
    deposit_count, deposit_total = daily_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).first()

    # Alışveriş toplamı ve sayısı
    purchase_count, purchase_total = daily_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "PURCHASE"
    ).first()

    # Günlük toplam işlem sayısı
    total_transactions = daily_transactions.count()

    # Net para hareketi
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

# AYLIK ISLEM RAPORU
@router.get("/report/monthly")
def get_monthly_report(
    year: int,
    month: int,
    db: Session = Depends(get_db)
):
    # Ay ve yıl kontrolü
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

    # Seçilen ayın başlangıcı
    start_datetime = datetime(
        year,
        month,
        1
    )

    # Sonraki ayın başlangıcı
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

    # Seçilen aya ait işlemler
    monthly_transactions = db.query(Transaction).filter(
        Transaction.created_at >= start_datetime,
        Transaction.created_at < end_datetime
    )

    # Para yükleme toplamı ve sayısı
    deposit_count, deposit_total = monthly_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).first()

    # Alışveriş toplamı ve sayısı
    purchase_count, purchase_total = monthly_transactions.with_entities(
        func.count(Transaction.id),
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.transaction_type == "PURCHASE"
    ).first()

    # Toplam işlem sayısı
    total_transactions = monthly_transactions.count()

    # Net para hareketi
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
