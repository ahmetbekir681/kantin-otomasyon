from backend.app.models.account import Account
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.core.database import get_db
from backend.app.models.card import Card
from backend.app.models.student import Student
from backend.app.schemas.card import CardCreate, CardResponse

router = APIRouter(
    prefix="/cards",
    tags=["Cards"]
)


@router.post("/", response_model=CardResponse, status_code=201)
def create_card(
    card_data: CardCreate,
    db: Session = Depends(get_db)
):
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

    try:
        db.commit()
        db.refresh(new_card)
        return new_card

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Bu kart başka bir öğrenciye tanımlanmış."
        )


@router.get("/", response_model=list[CardResponse])
def get_cards(db: Session = Depends(get_db)):
    return db.query(Card).order_by(Card.id).all()


@router.get("/{card_uid}")
def get_student_by_card(
    card_uid: str,
    db: Session = Depends(get_db)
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


@router.delete("/{card_id}", status_code=200)
def delete_card(
    card_id: int,
    db: Session = Depends(get_db)
):
    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Kart bulunamadı."
        )

    db.delete(card)
    db.commit()

    return {"message": "Kart başarıyla silindi."}
