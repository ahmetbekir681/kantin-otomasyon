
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

    # PARA YÜKLEME - SADECE ADMIN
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

    # KARTLARI GETİR
    def get_cards(self):
        try:
            response = requests.get(
                f"{self.base_url}/cards/",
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
                "message": f"HTTP {response.status_code}: {response.text}"
            }

        except requests.RequestException as e:
            return {
                "success": False,
                "message": f"Kart bağlantı hatası: {str(e)}"
            }

    # YENİ KART TANIMLA
    def create_card(self, card_uid, student_id):
        try:
            response = requests.post(
                f"{self.base_url}/cards/",
                json={
                    "card_uid": card_uid.strip().upper(),
                    "student_id": student_id
                },
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 201:
                return {"success": True, "data": response.json()}

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Kart tanımlanamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # KART DEVRET
    def transfer_card(self, card_id, new_student_id):
        try:
            response = requests.put(
                f"{self.base_url}/cards/transfer/{card_id}",
                json={"new_student_id": new_student_id},
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {"success": True, "data": response.json()}

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Kart devredilemedi."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # KART SİL
    def delete_card(self, card_id):
        try:
            response = requests.delete(
                f"{self.base_url}/cards/{card_id}",
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {"success": True}

            return {
                "success": False,
                "message": response.json().get(
                    "detail", "Kart silinemedi."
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
                "message": f"HTTP {response.status_code}: {response.text}"
            }

        except requests.RequestException as e:
            return {
                "success": False,
                "message": f"Öğrenci bağlantı hatası: {str(e)}"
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
    # OGRENCI SIL - SADECE ADMIN
    def delete_student(self, student_id):
        try:
            response = requests.delete(
                f"{self.base_url}/students/{student_id}",
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json()
                }

            try:
                message = response.json().get(
                    "detail", "Öğrenci silinemedi."
                )
            except ValueError:
                message = "Öğrenci silinemedi."

            return {
                "success": False,
                "message": message
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # İŞLEM GEÇMİŞİNİ GETİR - SADECE ADMIN
    def get_transactions(self, student_name=None, transaction_type=None):
        try:
            params = {}

            if student_name and student_name.strip():
                params["student_name"] = student_name.strip()

            if transaction_type:
                params["transaction_type"] = transaction_type

            response = requests.get(
                f"{self.base_url}/transactions/filter",
                params=params,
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
                    "detail", "İşlemler alınamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # ISLEM IADE ET
    def reverse_transaction(self, transaction_id, reason):
        try:
            response = requests.post(
                f"{self.base_url}/transactions/{transaction_id}/reverse",
                json={
                    "reason": reason.strip()
                },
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
                    "detail", "İade işlemi başarısız."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }


    # GENEL RAPOR
    def get_summary_report(self):
        try:
            response = requests.get(
                f"{self.base_url}/transactions/report/summary",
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
                    "detail", "Genel rapor alınamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # GUNLUK RAPOR
    def get_daily_report(self, report_date):
        try:
            response = requests.get(
                f"{self.base_url}/transactions/report/daily",
                params={"report_date": report_date},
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
                    "detail", "Günlük rapor alınamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # AYLIK RAPOR
    def get_monthly_report(self, year, month):
        try:
            response = requests.get(
                f"{self.base_url}/transactions/report/monthly",
                params={
                    "year": year,
                    "month": month
                },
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
                    "detail", "Aylık rapor alınamadı."
                )
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # GECEN AYIN EN COK ALISVERIS YAPAN OGRENCISI
    def get_last_month_top_spender(self):
        try:
            response = requests.get(
                f"{self.base_url}/transactions/report/top-spender",
                headers=self.get_headers(),
                timeout=10
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json()
                }

            try:
                message = response.json().get(
                    "detail", "Alışveriş şampiyonu bilgisi alınamadı."
                )
            except ValueError:
                message = "Alışveriş şampiyonu bilgisi alınamadı."

            return {
                "success": False,
                "message": message
            }

        except requests.RequestException:
            return {
                "success": False,
                "message": "Backend sunucusuna bağlanılamadı."
            }

    # OTURUMU TEMIZLE
    def clear_session(self):
        self.token = None
        self.role = None
