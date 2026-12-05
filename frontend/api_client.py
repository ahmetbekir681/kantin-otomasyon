
import requests
import json
import base64


class APIClient:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.token = None
        self.role = None

    def get_headers(self):
        return {
            "Authorization": f"Bearer {self.token}"
        }

    def login(self, username, password):
        url = f"{self.base_url}/auth/login"

        data = {
            "username": username,
            "password": password
        }

        try:
            response = requests.post(url, json=data, timeout=10)

            if response.status_code == 200:
                result = response.json()
                self.token = result["access_token"]

                payload = self.token.split(".")[1]
                payload += "=" * (-len(payload) % 4)

                decoded = base64.urlsafe_b64decode(payload)
                token_data = json.loads(decoded)

                self.role = token_data.get("role")

                return {
                    "success": True,
                    "token": self.token,
                    "role": self.role
                }

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Giriş başarısız."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

        except (ValueError, KeyError, IndexError):
            return {
                "success": False,
                "message": "Giriş bilgileri okunamadı."
            }

    def get_card(self, card_uid):
        url = f"{self.base_url}/cards/{card_uid.strip().upper()}"

        try:
            response = requests.get(
                url,
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json()
                }

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Kart sorgulanamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    def purchase(self, card_uid, amount, idempotency_key):
        url = f"{self.base_url}/transactions/purchase"

        data = {
            "card_uid": card_uid.strip().upper(),
            "amount": str(amount),
            "description": "Kantin alışverişi",
            "idempotency_key": idempotency_key
        }

        try:
            response = requests.post(
                url,
                json=data,
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 201:
                return {
                    "success": True,
                    "data": response.json()
                }

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Alışveriş işlemi başarısız."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # PARA YUKLEME - SADECE ADMIN
    def deposit(self, student_id, amount, description=None):
        try:
            response = requests.post(
                f"{self.base_url}/transactions/deposit",
                json={
                    "student_id": student_id,
                    "amount": str(amount),
                    "description": description or "Veli nakit para yüklemesi"
                },
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 201:
                return {
                    "success": True,
                    "data": response.json()
                }

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Para yükleme işlemi başarısız."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # ÖĞRENCİLERİ GETİR
    def get_students(self):
        try:
            response = requests.get(
                f"{self.base_url}/students/",
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json()
                }

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Öğrenciler alınamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # YENİ ÖĞRENCİ EKLE
    def create_student(self, first_name, last_name, classroom):
        try:
            response = requests.post(
                f"{self.base_url}/students/",
                json={
                    "first_name": first_name,
                    "last_name": last_name,
                    "classroom": classroom
                },
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code in (200, 201):
                return {"success": True}

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Öğrenci eklenemedi."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }
