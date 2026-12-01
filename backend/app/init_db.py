
from backend.app.core.database import Base, engine
from backend.app import models


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Veritabanı tabloları başarıyla oluşturuldu!")


if __name__ == "__main__":
    create_tables()
