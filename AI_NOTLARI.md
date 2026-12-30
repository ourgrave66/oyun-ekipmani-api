# AI Kullanım Notları

Bu notlar BPR281 proje çalışması sırasında kullanılan GitHub Copilot promptlarını, alınan yanıtların özetlerini ve uygulama kararlarını kaydeder. Tüm prompt tarihleri 30 Aralık 2026'dır.

## Prompt 1 — Plan ve endpoint tasarımı

- **Tarih:** 30 Aralık 2026
- **Kullanılan araç:** GitHub Copilot
- **Amaç:** Proje kodlamasına başlamadan önce mimariyi ve dosyaların sorumluluklarını belirlemek.
- **Promptun tam metni:**

```text
BPR281 Python Programlama final projesi için Python 3.11+ ve Flask + SQLite (sqlite3) kullanarak "Oyun Ekipmanı REST API" geliştirmek istiyorum.

Proje gereksinimleri:
- Kaynak tablosu: ekipmanlar
  - id: INTEGER PRIMARY KEY AUTOINCREMENT
  - model: TEXT NOT NULL (en fazla 200 karakter)
  - tur: TEXT NOT NULL (ör. mouse, klavye, kulaklık, mousepad)
  - fiyat: REAL NOT NULL (0'dan büyük olmalı)
  - stok: INTEGER (isteğe bağlı, varsayılan 0; 0 veya daha büyük olmalı)
  - olusturma: TEXT DEFAULT CURRENT_TIMESTAMP
- Endpoint'ler:
  - GET / -> API adı, kısa açıklama ve endpoint listesi (JSON, 200)
  - GET /api/ekipmanlar -> Tüm kayıtları dizi (array) olarak döndürür; ?q= ile model alanında büyük/küçük harf duyarsız arama yapar (200)
  - GET /api/ekipmanlar/<id> -> Tek kayıt (200) veya {"hata": "..."} (404)
  - POST /api/ekipmanlar -> Yeni kayıt oluşturur (201) veya geçersiz JSON/eksik/hatalı alanda {"hata": "..."} (400)
  - PUT /api/ekipmanlar/<id> -> Kayıt günceller (200), hatalı veride 400, kayıt yoksa 404
  - DELETE /api/ekipmanlar/<id> -> Kayıt siler (204), kayıt yoksa 404
- İstek ve yanıt gövdeleri JSON (Content-Type: application/json) olacak. Tüm hatalar {"hata": "açıklama"} formatında dönecek.
- Testler pytest ile yazılacak ve gerçek veritabanından ayrı bir test veritabanı kullanılacak.

Önerilen dosya yapısını (app.py, db.py, schema.sql, requirements.txt, tests/, screenshots/, README.md, AI_NOTLARI.md, TEST_NOTLARI.md) oluşturmadan önce bana mimari planı ve her dosyanın sorumluluğunu kısaca listele. Henüz kod yazma.
```

- **Alınan yanıtın özeti:** Flask uygulaması, `sqlite3` veritabanı katmanı ve bağımsız geçici test veritabanı önerildi. İstenen dosyaların sorumlulukları açıklandı; bu aşamada kod oluşturulmadı.
- **Kabul/değiştirme kararı ve gerekçesi:** Mimari plan kabul edildi. Dosyalar arasındaki sorumluluk ayrımı, sonraki aşamalardaki kod yapısına temel oldu.

## Prompt 2 — Veritabanı şeması ve bağlantısı

- **Tarih:** 30 Aralık 2026
- **Kullanılan araç:** GitHub Copilot
- **Amaç:** SQLite şemasını, ayarlanabilir veritabanı yolunu, güvenli bağlantı yaşam döngüsünü ve bağımlılıkları oluşturmak.
- **Promptun tam metni:**

```text
Şimdi projenin veritabanı katmanını ve bağımlılık dosyasını oluşturmanı istiyorum:

1. schema.sql:
   - "ekipmanlar" tablosunu oluştur (CREATE TABLE IF NOT EXISTS).
   - Alanlar:
     - id: INTEGER PRIMARY KEY AUTOINCREMENT
     - model: TEXT NOT NULL
     - tur: TEXT NOT NULL
     - fiyat: REAL NOT NULL
     - stok: INTEGER DEFAULT 0
     - olusturma: TEXT DEFAULT CURRENT_TIMESTAMP

2. db.py:
   - sqlite3 kullanarak veritabanı bağlantı ve şema başlatma fonksiyonlarını yaz.
   - Veritabanı dosya yolu ortam değişkeninden veya parametre olarak (örneğin DB_PATH / db_path) alınabilsin; varsayılan olarak "ekipmanlar.db" kullanılsın. Böylece testlerde gerçek veriden ayrı bir test veritabanı kolayca kullanılabilsin.
   - Satırları sözlük (dict) gibi okuyabilmek için sqlite3.Row kullan.
   - Bağlantıların her işlem sonrası güvenli şekilde kapatılmasını sağlayan bir yapı kur (get_db_connection / init_db).
   - init_db(db_path=None) fonksiyonu schema.sql dosyasını okuyup çalıştırsın.

3. requirements.txt:
   - Flask ve pytest paketlerini ekle.

Sadece bu üç dosyayı oluştur ve kısa bir açıklama ver.
```

- **Alınan yanıtın özeti:** `schema.sql` tablosu, `db.py` içindeki bağlantı/şema başlatma işlevleri ve Flask/pytest bağımlılık listesi oluşturuldu. Şema başlatma, test veritabanı yolu ve satır türü kontrol edildi.
- **Kabul/değiştirme kararı ve gerekçesi:** Şema ve bağımlılıklar kabul edildi. Bağlantının her işlem sonunda gerçekten kapanması için `get_db_connection` bağlam yöneticisi olarak düzenlendi; `init_db` bu yapıyı kullanıyor.

## Prompt 3 — Flask API, doğrulama ve hata yönetimi

- **Tarih:** 30 Aralık 2026
- **Kullanılan araç:** GitHub Copilot
- **Amaç:** Veritabanı katmanını kullanan Flask uygulama factory'sini, REST endpoint'lerini, doğrulamaları ve JSON hata yanıtlarını geliştirmek.
- **Promptun tam metni:**

```text
Şimdi projenin ana dosyası olan app.py dosyasını oluşturmanı istiyorum. db.py modülünü kullanarak Flask ile bir REST API geliştir.

Gereksinimler:
1. Uygulama yapısı:
   - create_app(test_config=None) factory fonksiyonu veya DB_PATH destekli temiz bir yapı kur ki pytest testlerinde ayrı bir test veritabanı kullanılabilsin.
   - Uygulama başlarken init_db() çağrılarak veritabanı ve tablo hazır olsun.

2. Endpoint'ler:
   - GET /: API adı ("Oyun Ekipmanı REST API"), kısa açıklama ve tüm endpoint'lerin listesini JSON olarak döndür (200).
   - GET /api/ekipmanlar: Tüm kayıtları JSON dizi (array) olarak döndür (200). ?q= parametresi gelirse model alanında büyük/küçük harf duyarsız (LOWER(...) LIKE) arama yap; q boşsa tüm kayıtları döndür.
   - GET /api/ekipmanlar/<int:ekipman_id>: Tek kaydı döndür (200). Kayıt yoksa {"hata": "Ekipman bulunamadı."} ve 404 döndür.
   - POST /api/ekipmanlar: Yeni kayıt oluştur (201) ve oluşturulan kaydı id dahil JSON olarak döndür.
   - PUT /api/ekipmanlar/<int:ekipman_id>: Var olan kaydı güncelle (200) ve güncel kaydı döndür. Kayıt yoksa 404 döndür. Kısmi veya tam güncellemeye uygun olsun; eksik bırakılan isteğe bağlı/mevcut alanlar bozulmasın.
   - DELETE /api/ekipmanlar/<int:ekipman_id>: Kaydı sil ve 204 (gövdesiz) döndür. Kayıt yoksa 404 döndür.

3. Veri doğrulama ve hata yönetimi:
   - Bozuk/geçersiz JSON gövdesi gelirse veya Content-Type JSON değilse 400 ve {"hata": "Geçersiz JSON formatı."} döndür.
   - POST için zorunlu alanlar: model (boş olmayan metin, en fazla 200 karakter), tur (boş olmayan metin), fiyat (0'dan büyük sayı).
   - stok isteğe bağlı (varsayılan 0); gönderilirse 0 veya daha büyük tam sayı (int) olmalı (boolean kabul etme).
   - Hatalı/eksik alanlarda açıklayıcı Türkçe mesajla {"hata": "..."} ve 400 döndür.
   - Global 404, 405 ve 500 hata yakalayıcılarını (errorhandler) ekle; tüm hatalar JSON formatında dönsün.
   - Tüm JSON yanıtları Content-Type: application/json başlığıyla dönsün.

Kodu temiz, okunabilir ve yorum satırlı yaz. Sadece app.py dosyasını oluştur.
```

- **Alınan yanıtın özeti:** `create_app` factory'si, kök bilgi endpoint'i ve ekipmanlar için listeleme/arama, okuma, ekleme, güncelleme ve silme endpoint'leri oluşturuldu. JSON gövdesi, alanlar ve genel HTTP hataları için Türkçe JSON yanıtları eklendi.
- **Kabul/değiştirme kararı ve gerekçesi:** API davranışı kabul edildi. Fiyat kontrolünde sonlu sayılar da doğrulanacak şekilde düzenleme yapıldı; bilinmeyen yolların genel 404 mesajı ile ekipman bulunamadı yanıtı birbirinden ayrıldı. Geçici veritabanıyla CRUD ve doğrulama kontrolleri çalıştırıldı.

## Prompt 4 — pytest testleri

- **Tarih:** 30 Aralık 2026
- **Kullanılan araç:** GitHub Copilot
- **Amaç:** Her testte gerçek veritabanından ayrı bir SQLite dosyası kullanan en az on otomatik API testi hazırlamak.
- **Promptun tam metni:**

```text
Şimdi projenin otomatik testlerini yazmanı istiyorum. tests/test_api.py dosyasını pytest kullanarak oluştur.

Gereksinimler:
1. Test veritabanı izolasyonu:
   - pytest'in tmp_path fixture'ını kullanarak her test için gerçek veritabanından (ekipmanlar.db) tamamen ayrı, geçici bir SQLite test veritabanı oluştur.
   - app.py içindeki create_app({"TESTING": True, "DB_PATH": test_db}) yapısını kullan.

2. En az 10 test yaz (T1–T10 senaryolarının tamamını karşılasın):
   - test_t1_bos_liste: Veri yokken GET /api/ekipmanlar -> 200 ve boş dizi ([])
   - test_t2_ekipman_ekle: Geçerli ekipman ile POST /api/ekipmanlar -> 201; yanıtta id ve gönderilen bilgiler var
   - test_t3_eksik_model: POST'ta model alanını çıkar -> 400 ve JSON hata mesajı ("hata" anahtarı)
   - test_t4_olmayan_id_get: GET /api/ekipmanlar/9999 -> 404 ve JSON hata mesajı
   - test_t5_ekipman_guncelle: Kayıt ekle, PUT ile fiyat veya stok alanını değiştir -> 200; sonraki GET yanıtında değişiklik görünür
   - test_t6_ekipman_sil: Kayıt ekle, DELETE yap -> 204; aynı id ile tekrar GET -> 404
   - test_t7_arama_buyuk_kucuk_harf: Birden fazla kayıt ekle, ?q= ile model adının bir parçasını büyük/küçük harf karıştırarak ara -> yalnızca eşleşen kayıtlar döner
   - test_t8_kalicilik: Aynı test DB yolunu kullanarak yeni bir Flask uygulaması/client örneği oluştur (yeniden başlatma simülasyonu) ve GET yap -> önceki kayıtlar korunur
   - test_t9_bozuk_json: Bozuk JSON gövdesiyle POST isteği gönder (data="{bozuk", content_type="application/json") -> 400 ve JSON hata mesajı
   - test_t10_ana_endpoint: GET / -> 200; JSON yanıtında API adı ve endpoint listesi bulunur

Dosyayı oluşturduktan sonra testleri çalıştırmak için hangi komutu kullanmam gerektiğini kısaca yaz.
```

- **Alınan yanıtın özeti:** `tmp_path` ile geçici DB kullanan T1–T10 testleri yazıldı; listeleme, CRUD, arama, kalıcılık, bozuk JSON ve kök endpoint senaryoları kapsandı.
- **Kabul/değiştirme kararı ve gerekçesi:** Testler kabul edildi. `python -m pytest -q tests/test_api.py` ile 10 testin tamamı geçti.

## Prompt 5 — Dokümantasyon

- **Tarih:** 30 Aralık 2026
- **Kullanılan araç:** GitHub Copilot
- **Amaç:** README, AI kullanım notları ve test sonuçlarını proje gereksinimleriyle uyumlu biçimde belgelemek.
- **Promptun tam metni:**

```text
Şimdi projenin kök dizininde README.md, AI_NOTLARI.md ve TEST_NOTLARI.md dosyalarını oluşturmanı istiyorum.

1. README.md:
   - Proje adı ve amacı (Oyun Ekipmanı REST API; oyuncuların veya mağaza/envanter yöneticilerinin oyun ekipmanlarını HTTP üzerinden yönetmesi için geliştirilmiştir).
   - Kullanılan teknolojiler: Python 3.11+, Flask, SQLite (sqlite3), pytest.
   - Kurulum adımları: sanal ortam oluşturma/aktif etme ve `pip install -r requirements.txt`.
   - Çalıştırma adımı: `python app.py` (veya `flask run`).
   - Test çalıştırma adımı: `pytest -v`.
   - Tüm endpoint'leri gösteren tablo (Yöntem, Yol, Açıklama, Başarı Kodu, Hata Kodları).
   - Proje dosya yapısı ağacı (app.py, db.py, schema.sql, requirements.txt, tests/, screenshots/, README.md, AI_NOTLARI.md, TEST_NOTLARI.md).
   - GitHub bağlantısı bölümü (Kazım Mert Talas - 25015221049 için GitHub repo URL alanı).

2. AI_NOTLARI.md:
   - BPR281 şartnamesine uygun olarak en az 5 promptluk tablo/bölüm oluştur (Tarih: 30 Aralık 2026, Kullanılan araç: GitHub Copilot).
   - Şu 5 aşamayı ekle: (1) Plan ve endpoint tasarımı, (2) Veritabanı şeması ve bağlantısı, (3) Flask API, doğrulama ve hata yönetimi, (4) pytest testleri, (5) Dokümantasyon.
   - Her prompt için: Tarih, Araç, Amaç, Promptun tam metni (özet olmadan, bu sohbette verdiğim promptların kendisi), Alınan yanıtın özeti, Kabul/değiştirme kararı ve gerekçesi.
   - "Kod Açıklamaları" başlığı altında 2 adet kendi sözlerinle yazılmış sade açıklama ekle (ilgili dosya adı ve kod parçasıyla birlikte):
     1) POST /api/ekipmanlar route fonksiyonunun isteği nasıl işlediği (app.py).
     2) Veri doğrulama koşulu veya SQL sorgusunun (ör. ?q= büyük/küçük harf duyarsız arama veya fiyat/stok kontrolü) ne yaptığı (app.py / db.py).

3. TEST_NOTLARI.md:
   - T1'den T10'a kadar tüm senaryoları içeren Markdown tablosu (No, Test Girdisi, Beklenen Sonuç, Gerçekleşen Sonuç, Durum: Geçti).
   - Tablonun altına `pytest -v` çıktısının özetini ve testlerin geçici test veritabanıyla gerçek veriden ayrı çalıştırıldığını belirten kısa bir not ekle.
```

- **Alınan yanıtın özeti:** README'de kurulum, çalıştırma, endpoint tablosu ve proje yapısı; bu dosyada prompt ve karar kayıtları ile iki kod açıklaması; test notlarında T1–T10 sonuç tablosu hazırlanıyor.
- **Kabul/değiştirme kararı ve gerekçesi:** Dokümantasyon, uygulamadaki gerçek endpoint ve test davranışlarına göre oluşturuldu. Test özeti başarılı pytest çalıştırmasına dayandırılacak; dokümantasyon değişikliği için kaynak kod değiştirilmedi.

## Kod Açıklamaları

### 1. `app.py` — `POST /api/ekipmanlar`

```python
@app.post("/api/ekipmanlar")
def create_equipment():
    data = _json_object()
    try:
        equipment = _validate_payload(
            data, required_fields=("model", "tur", "fiyat")
        )
    except ValueError as error:
        return _error_response(str(error), 400)

    equipment.setdefault("stok", 0)
    with get_db_connection(app.config["DB_PATH"]) as connection:
        cursor = connection.execute(
            "INSERT INTO ekipmanlar (model, tur, fiyat, stok) "
            "VALUES (:model, :tur, :fiyat, :stok)",
            equipment,
        )
        connection.commit()
        created = _get_equipment(connection, cursor.lastrowid)
    return jsonify(created), 201
```

Bu endpoint önce JSON gövdesini okur ve zorunlu alanları doğrular. Bir alan hatalıysa 400 durum koduyla hata döner. `stok` verilmemişse 0 kullanılır. Kayıt veritabanına eklenip kaydedildikten sonra yeni kayıt kimliğiyle birlikte JSON olarak ve 201 durum koduyla istemciye gönderilir.

### 2. `app.py` — model adına göre arama

```python
rows = connection.execute(
    "SELECT id, model, tur, fiyat, stok, olusturma "
    "FROM ekipmanlar WHERE LOWER(model) LIKE LOWER(?) "
    "ORDER BY id",
    (f"%{query}%",),
).fetchall()
```

Bu sorgu model içinde aranan metni bulur. Her iki tarafı `LOWER` ile küçük harfe çevirerek büyük/küçük harf farkını göz ardı eder; `%` karakterleri de aranan parçanın modelin herhangi bir konumunda bulunmasına izin verir. Arama değeri SQL metnine eklenmek yerine parametre olarak verilir. `q` boş olduğunda uygulama aramasız liste sorgusunu kullanır.
