# Kantin Kart Otomasyon Sistemi

RFID kartları kullanarak okul kantinlerinde öğrenci bakiyelerini ve alışveriş işlemlerini yönetmek için geliştirilmiş masaüstü otomasyon uygulaması.

> **Proje durumu:** Geliştirme ve donanım testleri devam etmektedir. Gerçek kullanım öncesinde kurulum, yedekleme, güvenlik ve çoklu bilgisayar senaryolarının hedef ortamda test edilmesi gerekir.

## İçindekiler

- [Proje Hakkında](#proje-hakkında)
- [Özellikler](#özellikler)
- [Teknolojiler](#teknolojiler)
- [Mimari](#mimari)
- [Proje Yapısı](#proje-yapısı)
- [Gereksinimler](#gereksinimler)
- [Kurulum](#kurulum)
- [Çalıştırma](#çalıştırma)
- [Kullanıcı Rolleri](#kullanıcı-rolleri)
- [Temel İş Akışları](#temel-iş-akışları)
- [API](#api)
- [Güvenlik ve Yapılandırma](#güvenlik-ve-yapılandırma)
- [Çoklu Bilgisayar Kullanımı](#çoklu-bilgisayar-kullanımı)
- [Geliştirme Notları](#geliştirme-notları)

## Proje Hakkında

Sistem, velinin nakit olarak teslim ettiği tutarın yetkili personel tarafından öğrencinin hesabına yüklenmesini ve öğrencinin kantinde RFID kartını okutarak alışveriş yapmasını sağlar.

Öğrenci bakiyesi kartın içine yazılmaz; merkezi PostgreSQL veritabanında saklanır. Kart, öğrencinin hesabını bulmak için kullanılan benzersiz bir RFID UID taşır.

Uygulama iki ana parçadan oluşur:

- **Masaüstü arayüz:** PySide6 ile geliştirilmiş yönetim ve kantin ekranları.
- **Backend API:** FastAPI ile geliştirilen, veritabanı işlemlerini ve yetkilendirmeyi yöneten servis.

## Özellikler

- Öğrenci ekleme, listeleme ve yönetme
- RFID kartı UID ile öğrenciye tanımlama
- Kartı başka öğrenciye devretme ve kart atama geçmişini görüntüleme
- Kart okutularak öğrenci ve bakiye bilgisini sorgulama
- Öğrenci hesabına nakit bakiye yükleme
- RFID kart ile kantin alışverişi yapma
- İşlem geçmişini görüntüleme ve filtreleme
- İşlem iadelerini yönetme
- Günlük, aylık ve genel raporları görüntüleme
- Yönetici ve kantin personeli için rol tabanlı erişim

**Önemli veri davranışı:** Mevcut öğrenci silme endpoint'i, ilgili öğrencinin hesabını, hesaba bağlı işlem kayıtlarını ve kart atama geçmişi satırlarını siler; kartın kendisini silmeden öğrenciden ayırır. Bu işlem geri alınamaz niteliktedir. Üretim verilerinde kullanmadan önce yedek alınmalıdır.

## Teknolojiler

| Katman | Teknoloji |
|---|---|
| Programlama dili | Python |
| Masaüstü arayüz | PySide6 |
| Backend | FastAPI |
| API sunucusu | Uvicorn |
| Veritabanı | PostgreSQL |
| ORM | SQLAlchemy |
| PostgreSQL sürücüsü | psycopg |
| Kimlik doğrulama | JWT |
| Parola hashleme | pwdlib |
| Ortam değişkenleri | python-dotenv |
| HTTP istemcisi | requests |
| Konteyner | Docker |

## Mimari

Tek bilgisayarlı kullanımda masaüstü uygulaması yerel backend servisine bağlanır. İki bilgisayarlı kullanımda ise backend ve PostgreSQL sunucusu yönetici bilgisayarında çalışır; kantin bilgisayarındaki masaüstü uygulaması aynı backend'e yerel ağ üzerinden bağlanır.

~~~text
YÖNETİCİ BİLGİSAYARI
+------------------------+
| PySide6 Yönetim Arayüzü|
+-----------+------------+
            |
            v
+------------------------+
|     FastAPI Backend   |
+-----------+------------+
            |
            v
+------------------------+
|     PostgreSQL DB     |
+------------------------+

KANTİN BİLGİSAYARI
+------------------------+
| PySide6 Kantin Arayüzü|
+-----------+------------+
            |
            | Yerel ağ (LAN)
            v
      FastAPI Backend
      (Yönetici PC)
~~~

## Proje Yapısı

~~~text
kantin-otomasyon/
├── backend/
│   └── app/
│       ├── api/          # Auth, öğrenci, kart ve işlem endpoint'leri
│       ├── core/         # Veritabanı, güvenlik ve bağımlılıklar
│       ├── models/       # SQLAlchemy modelleri
│       ├── schemas/      # Pydantic şemaları
│       ├── create_admin.py
│       ├── create_staff.py
│       ├── init_db.py
│       └── main.py
├── frontend/
│   ├── pages/            # Yönetim, kantin, kart, öğrenci ve rapor ekranları
│   ├── components/
│   ├── api_client.py
│   ├── login.py
│   └── main.py
├── requirements.txt
├── .gitignore
└── README.md
~~~

## Gereksinimler

- Windows 10/11 (geliştirme ve masaüstü kullanım ortamı)
- Python 3.12 veya uyumlu bir Python sürümü
- Docker Desktop
- Git
- RFID kart okuyucu (USB HID/klavye emülasyonu olarak çalışan okuyucular desteklenebilir)
- RFID kartlar

## Kurulum

### 1. Depoyu klonlayın

~~~powershell
git clone https://github.com/ahmetbekir681/kantin-otomasyon.git
cd kantin-otomasyon
~~~

### 2. Sanal ortam oluşturun

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

PowerShell çalıştırma ilkesi nedeniyle aktivasyon engellenirse, yalnızca mevcut terminal oturumu için:

~~~powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
~~~

### 3. Python paketlerini yükleyin

requirements.txt backend bağımlılıklarını içerir. Masaüstü istemcisi için PySide6 ve requests de yüklenmelidir:

~~~powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install PySide6 requests
~~~

### 4. PostgreSQL veritabanını başlatın

Örnek Docker komutu (kendi kullanıcı adı ve güçlü parolanızı belirleyin):

~~~powershell
docker run --name kantin_db -e POSTGRES_USER=kantin_admin -e POSTGRES_PASSWORD=CHANGE_THIS_PASSWORD -e POSTGRES_DB=kantin_automation -p 5433:5432 -v kantin_data:/var/lib/postgresql/data -d postgres:16
~~~

Docker konteyneri daha önce oluşturulduysa yeniden oluşturmak yerine başlatın:

~~~powershell
docker start kantin_db
~~~

### 5. Ortam değişkenlerini ayarlayın

Proje kök dizininde .env adlı dosya oluşturun. Aşağıdaki değerleri kendi ortamınıza göre düzenleyin:

~~~dotenv
DB_HOST=localhost
DB_PORT=5433
DB_NAME=kantin_automation
DB_USER=kantin_admin
DB_PASSWORD=CHANGE_THIS_PASSWORD

JWT_SECRET_KEY=GENERATE_A_LONG_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
~~~

- DB_PASSWORD, Docker ile oluşturduğunuz PostgreSQL parolasıyla aynı olmalıdır.
- JWT_SECRET_KEY için uzun ve rastgele bir değer kullanın.
- Gerçek parolaları veya gizli anahtarları GitHub'a yüklemeyin.

### 6. Veritabanı tablolarını oluşturun

~~~powershell
python -m backend.app.init_db
~~~

### 7. Yönetici hesabı oluşturun

~~~powershell
python -m backend.app.create_admin
~~~

Komut kullanıcı adını ve parolayı etkileşimli olarak ister. Parola en az 12 karakter olmalıdır.

İhtiyaç halinde kantin personeli hesabı oluşturmak için:

~~~powershell
python -m backend.app.create_staff
~~~

## Çalıştırma

Backend'i bir terminalde başlatın:

~~~powershell
python -m uvicorn backend.app.main:app --reload
~~~

Masaüstü uygulamasını ikinci bir terminalde başlatın:

~~~powershell
python -m frontend.main
~~~

Backend çalışırken:

- API ana adresi: http://127.0.0.1:8000
- Swagger arayüzü: http://127.0.0.1:8000/docs
- Sağlık kontrolü: http://127.0.0.1:8000/health

## Kullanıcı Rolleri

| Rol | Yetkiler |
|---|---|
| ADMIN | Öğrenci ve kart yönetimi, bakiye yükleme, raporlar ve işlem iadeleri gibi yönetim işlemleri |
| CANTEEN_STAFF | Yetkili kantin işlemleri; karttan alışveriş ve izin verilen işlem görüntüleme/iade işlemleri |

Öğrenciler uygulamaya kullanıcı hesabıyla giriş yapmaz; kantin alışverişinde RFID kart kullanır.

## Temel İş Akışları

### Bakiye yükleme

1. Veli nakit tutarı yetkili personele teslim eder.
2. Yönetici arayüzünden öğrenci seçilir.
3. Yükleme tutarı girilir.
4. Backend öğrencinin hesabını kilitleyerek bakiyeyi günceller ve işlem kaydı oluşturur.

### Kantin alışverişi

1. Kantin personeli öğrencinin RFID kartını okutur.
2. Kart UID'si backend üzerinden sorgulanır.
3. Öğrenci ve bakiye bilgisi alınır.
4. Alışveriş tutarı girilir.
5. Bakiye yeterliyse tutar düşülür ve işlem kaydedilir.

### Kart devri

Yönetici mevcut kartı başka bir öğrenciye atayabilir. Kart atama geçmişi card_assignments tablosunda tutulur.

### İşlem iadesi

Yetkili kullanıcı, uygun işlem için iade talebi oluşturabilir. İade bilgileri işlem kaydında tutulur; aynı işlemin tekrar iade edilmesine backend tarafından izin verilmez.

## API

Backend FastAPI ile hazırlanmıştır. Başlıca endpoint grupları:

| Grup | Örnek endpoint | Açıklama |
|---|---|---|
| Kimlik doğrulama | POST /auth/login | Kullanıcı girişi ve JWT üretimi |
| Öğrenciler | /students/ | Öğrenci işlemleri |
| Kartlar | /cards/ | Kart tanımlama ve listeleme |
| Kart sorgulama | GET /cards/{card_uid} | Kart UID üzerinden öğrenci ve bakiye bilgisi |
| İşlemler | /transactions/ | Bakiye yükleme, alışveriş, geçmiş ve rapor işlemleri |

Endpoint'lerin güncel istek/yanıt şemaları için uygulamayı çalıştırıp Swagger dokümantasyonunu açın: http://127.0.0.1:8000/docs.

## Güvenlik ve Yapılandırma

- Parolalar hash'lenerek saklanır.
- API erişimi JWT Bearer token ile doğrulanır.
- Yönetici ve kantin personeli işlemleri rol kontrolünden geçer.
- Veritabanı bilgileri ve JWT anahtarı .env dosyasından okunur.
- .env, .venv, Python cache ve IDE dosyaları .gitignore içinde hariç tutulur.

**Üretim öncesi kontrol:** HTTPS/TLS, ağ erişim kısıtlamaları, düzenli veritabanı yedekleri, geri yükleme testi, gizli anahtar rotasyonu ve gerçek öğrenci verilerinin korunması ayrıca yapılandırılmalıdır.

## Çoklu Bilgisayar Kullanımı

Önerilen yerel ağ düzeninde PostgreSQL ve FastAPI yalnızca sunucu olarak kullanılan yönetici bilgisayarında çalışır. Kantin bilgisayarında ayrı bir veritabanı kurulmaz.

1. Yönetici bilgisayarında backend'i tüm ağ arayüzlerinden erişilebilir şekilde başlatın:

   ~~~powershell
   python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
   ~~~

2. Yönetici bilgisayarının yerel ağ IP adresini öğrenin.
3. Windows Güvenlik Duvarı'nda yalnızca güvenilir özel ağ için TCP 8000 erişimini izinli hale getirin.
4. Kantin bilgisayarındaki frontend/api_client.py dosyasında API adresini yönetici bilgisayarının LAN IP adresiyle değiştirin (ör. http://192.168.1.10:8000). Örnek IP'yi kendi ağınıza göre değiştirin.
5. İki bilgisayarın aynı güvenilir ağa bağlı olduğundan ve sunucu bilgisayarının açık kaldığından emin olun.

Bu LAN yapılandırması internet üzerinden güvenli erişim anlamına gelmez. API'yi doğrudan internete açmayın.

## Geliştirme Notları

- RFID UID değerleri metin olarak ele alınmalıdır; baştaki sıfırlar korunmalıdır.
- Alışveriş isteklerinde tekrar eden işlemleri önlemek için idempotency anahtarı kullanılır.
- Bakiye güncellemelerinde eşzamanlı işlemler için veritabanı satır kilidi kullanılır.
- Veritabanı şemasında değişiklik yapmadan önce yedek alınmalıdır.

## Lisans

Bu depoda henüz bir açık kaynak lisansı belirtilmemiştir. Lisans eklenene kadar kodun yeniden kullanımı ve dağıtımı için otomatik olarak açık kaynak izinleri verildiği varsayılmamalıdır.
