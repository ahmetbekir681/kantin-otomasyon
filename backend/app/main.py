
from fastapi import FastAPI

app = FastAPI(
    title="Kantin Kart Otomasyon Sistemi",
    description="Öğrenci kartı, bakiye ve kantin satış yönetimi",
    version="1.0.0"
)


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
