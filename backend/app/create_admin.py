
from getpass import getpass

from backend.app.core.database import SessionLocal
from backend.app.core.security import hash_password
from backend.app.models.user import User


def create_admin():
    db = SessionLocal()

    try:
        username = input("Admin kullanıcı adı: ").strip()

        if len(username) < 3:
            print("Kullanıcı adı en az 3 karakter olmalıdır.")
            return

        existing_user = db.query(User).filter(
            User.username == username
        ).first()

        if existing_user:
            print("Bu kullanıcı adı zaten kullanılıyor.")
            return

        password = getpass("Admin şifresi: ")
        password_again = getpass("Şifreyi tekrar girin: ")

        if password != password_again:
            print("Şifreler eşleşmiyor.")
            return

        if len(password) < 12:
            print("Şifre en az 12 karakter olmalıdır.")
            return

        admin = User(
            username=username,
            password_hash=hash_password(password),
            role="ADMIN"
        )

        db.add(admin)
        db.commit()

        print("Admin kullanıcısı başarıyla oluşturuldu.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
