# Oyun Ekipmanı REST API

## Proje ve amacı

Oyun Ekipmanı REST API; oyuncuların veya mağaza/envanter yöneticilerinin oyun ekipmanlarını HTTP üzerinden yönetmesi için geliştirilmiştir. Ekipmanlar SQLite veritabanında saklanır ve JSON tabanlı REST endpoint'leri üzerinden listelenebilir, eklenebilir, güncellenebilir veya silinebilir.

## Kullanılan teknolojiler

- Python 3.11+
- Flask
- SQLite (`sqlite3`)
- pytest

## Kurulum

Proje kök dizininde sanal ortam oluşturun:

```bash
python3 -m venv .venv
```

Sanal ortamı etkinleştirin:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Bağımlılıkları yükleyin:

```bash
pip install -r requirements.txt
```

## Uygulamayı çalıştırma

```bash
python app.py
```

Alternatif olarak Flask CLI kullanılabilir:

```bash
flask --app app run
```

Varsayılan veritabanı dosyası proje kökünde `ekipmanlar.db` olarak oluşturulur. Farklı bir dosya kullanmak için `DB_PATH` ortam değişkeni tanımlanabilir.

## Testleri çalıştırma

```bash
pytest -v
```

Bu çalışma ortamında pytest başlatıcısı proje kökünü Python import yoluna eklemezse `ModuleNotFoundError: No module named 'app'` görülebilir. Bu durumda aşağıdaki eşdeğer komutlardan birini kullanın:

```bash
python -m pytest -v
# veya
PYTHONPATH=. pytest -v
```

## API endpoint'leri

Tüm istek gövdeleri JSON olmalıdır. Hata yanıtları `{"hata": "..."}` biçimindedir.

| Yöntem | Yol | Açıklama | Başarı Kodu | Hata Kodları |
|---|---|---|---:|---|
| GET | `/` | API adı, kısa açıklama ve endpoint listesini döndürür. | 200 | 405, 500 |
| GET | `/api/ekipmanlar` | Tüm ekipmanları dizi olarak döndürür. `?q=...` ile model alanında arama yapılabilir. | 200 | 405, 500 |
| GET | `/api/ekipmanlar/<ekipman_id>` | Belirtilen ekipmanı döndürür. | 200 | 404, 405, 500 |
| POST | `/api/ekipmanlar` | Yeni ekipman oluşturur. `model`, `tur` ve `fiyat` zorunludur; `stok` isteğe bağlıdır. | 201 | 400, 405, 500 |
| PUT | `/api/ekipmanlar/<ekipman_id>` | Belirtilen ekipmanın gönderilen alanlarını günceller. | 200 | 400, 404, 405, 500 |
| DELETE | `/api/ekipmanlar/<ekipman_id>` | Belirtilen ekipmanı siler. | 204 | 404, 405, 500 |

## Proje dosya yapısı

```text
.
├── app.py
├── db.py
├── schema.sql
├── requirements.txt
├── tests/
│   └── test_api.py
├── screenshots/
├── README.md
├── AI_NOTLARI.md
└── TEST_NOTLARI.md
```

## GitHub

- Öğrenci: Kazım Mert Talas
- Öğrenci numarası: 25015221049
- GitHub depo URL'si: https://github.com/ourgrave66/oyun-ekipmani-api
