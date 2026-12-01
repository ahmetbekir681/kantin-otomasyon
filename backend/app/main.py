
from fastapi import FastAPI

from backend.app.api.students import router as students_router

app = FastAPI(
    title="Kantin Kart Otomasyon Sistemi",
    description="Öğrenci kartı, bakiye ve kantin satış yönetimi",
    version="1.0.0"
)

app.include_router(students_router)


@app.get("/")
def home():
    return {
        "message": "Kantin Otomasyon Sistemine Hos Geldiniz!",
        "status": "active"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
