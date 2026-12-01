
from sqlalchemy import text
from backend.app.core.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.fetchone()

        print("PostgreSQL bağlantısı başarılı!")
        print("Database:", database)
        print("User:", user)

except Exception as error:
    print("Veritabanı bağlantı hatası:", error)
