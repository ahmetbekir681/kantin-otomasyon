
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.app.core.database import get_db
from backend.app.core.dependencies import require_roles
from backend.app.models.user import User
from backend.app.models.account import Account
from backend.app.models.card import Card
from backend.app.models.student import Student
from backend.app.models.card_assignment import CardAssignment
from backend.app.schemas.card import CardCreate, CardResponse
from backend.app.schemas.card_assignment import CardTransferRequest

router = APIRouter(
    prefix="/cards",
    tags=["Cards"]
)


# KART OLUSTUR - SADECE ADMIN
@router.post("/", response_model=CardResponse, status_code=201)
def create_card(
    card_data: CardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    try:
        student = db.query(Student).filter(
            Student.id == card_data.student_id
        ).first()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        existing_card = db.query(Card).filter(
            Card.student_id == card_data.student_id
        ).first()

        if existing_card:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenciye zaten bir kart tanımlanmış."
            )

        new_card = Card(
            card_uid=card_data.card_uid.strip().upper(),
            student_id=card_data.student_id
        )

        db.add(new_card)
        db.flush()

        # İlk kart atamasını geçmişe kaydet
        assignment = CardAssignment(
            card_id=new_card.id,
            student_id=student.id
        )

        db.add(assignment)
        db.commit()
        db.refresh(new_card)

        return new_card

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Bu kart başka bir öğrenciye tanımlanmış."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Kart oluşturulamadı."
        )


# BUTUN KARTLARI LISTELE - ADMIN VE CANTEEN_STAFF
@router.get("/", response_model=list[CardResponse])
def get_cards(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("ADMIN", "CANTEEN_STAFF")
    )
):
    return db.query(Card).order_by(Card.id).all()


# KART UID ILE OGRENCI BILGISI GETIR
# ADMIN VE CANTEEN_STAFF
@router.get("/{card_uid}")
def get_student_by_card(
    card_uid: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("ADMIN", "CANTEEN_STAFF")
    )
):
    card = db.query(Card).filter(
        Card.card_uid == card_uid.strip().upper()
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
    ).first()

    return {
        "student_id": student.id,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "classroom": student.classroom,
        "balance": account.balance if account else 0
    }


# KARTI BASKA OGRENCIYE DEVRET - SADECE ADMIN
@router.put("/transfer/{card_id}")
def transfer_card(
    card_id: int,
    transfer_data: CardTransferRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    try:
        card = db.query(Card).filter(
            Card.id == card_id
        ).with_for_update().first()

        if card is None:
            raise HTTPException(
                status_code=404,
                detail="Kart bulunamadı."
            )

        new_student = db.query(Student).filter(
            Student.id == transfer_data.new_student_id
        ).first()

        if new_student is None:
            raise HTTPException(
                status_code=404,
                detail="Yeni öğrenci bulunamadı."
            )

        old_student_id = card.student_id

        if old_student_id == new_student.id:
            raise HTTPException(
                status_code=400,
                detail="Kart zaten bu öğrenciye atanmış."
            )

        existing_card = db.query(Card).filter(
            Card.student_id == new_student.id
        ).first()

        if existing_card is not None:
            raise HTTPException(
                status_code=400,
                detail="Yeni öğrencinin zaten kayıtlı bir kartı var."
            )

        active_assignment = db.query(CardAssignment).filter(
            CardAssignment.card_id == card.id,
            CardAssignment.unassigned_at.is_(None)
        ).first()

        if active_assignment is not None:
            active_assignment.unassigned_at = func.now()

        card.student_id = new_student.id

        new_assignment = CardAssignment(
            card_id=card.id,
            student_id=new_student.id
        )

        db.add(new_assignment)
        db.commit()
        db.refresh(card)

        return {
            "message": "Kart devri başarıyla gerçekleştirildi.",
            "card_id": card.id,
            "card_uid": card.card_uid,
            "old_student_id": old_student_id,
            "new_student_id": new_student.id,
            "new_student_name": (
                f"{new_student.first_name} {new_student.last_name}"
            )
        }

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Kart devri sırasında kayıt çakışması oluştu."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Kart devri gerçekleştirilemedi."
        )


# KART ATAMA GECMISI - SADECE ADMIN
@router.get("/{card_id}/history")
def get_card_assignment_history(
    card_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Kart bulunamadı."
        )

    history = db.query(
        CardAssignment,
        Student
    ).join(
        Student,
        CardAssignment.student_id == Student.id
    ).filter(
        CardAssignment.card_id == card_id
    ).order_by(
        CardAssignment.assigned_at.desc()
    ).all()

    return [
        {
            "card_id": assignment.card_id,
            "student_id": student.id,
            "student_name": (
                f"{student.first_name} {student.last_name}"
            ),
            "assigned_at": assignment.assigned_at,
            "unassigned_at": assignment.unassigned_at
        }
        for assignment, student in history
    ]


# KART SIL - SADECE ADMIN
@router.delete("/{card_id}", status_code=200)
def delete_card(
    card_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ADMIN"))
):
    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Kart bulunamadı."
        )

    history_exists = db.query(CardAssignment).filter(
        CardAssignment.card_id == card_id
    ).first()

    if history_exists is not None:
        raise HTTPException(
            status_code=400,
            detail="Atama geçmişi bulunan kart silinemez."
        )

    db.delete(card)
    db.commit()

    return {
        "message": "Kart başarıyla silindi."
    }
