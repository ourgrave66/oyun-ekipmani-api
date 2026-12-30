# Test Notları

Otomatik testler `tests/test_api.py` içinde tanımlanmıştır. Her test, pytest `tmp_path` fixture'ı ile oluşturulan ayrı bir SQLite dosyası kullanır.

| No | Test Girdisi | Beklenen Sonuç | Gerçekleşen Sonuç | Durum |
|---|---|---|---|---|
| T1 — `test_t1_bos_liste` | Boş test veritabanında `GET /api/ekipmanlar` | 200 ve boş JSON dizisi (`[]`) | 200 ve `[]` döndü. | Geçti |
| T2 — `test_t2_ekipman_ekle` | Geçerli `model`, `tur`, `fiyat` ve `stok` ile POST | 201; yanıtta yeni `id` ve gönderilen bilgiler | 201; kimlik ve alanlar yanıt içinde döndü. | Geçti |
| T3 — `test_t3_eksik_model` | `model` alanı olmayan POST JSON'u | 400 ve `"hata"` anahtarlı JSON | 400 ve JSON hata yanıtı döndü. | Geçti |
| T4 — `test_t4_olmayan_id_get` | `GET /api/ekipmanlar/9999` | 404 ve JSON hata yanıtı | 404 ve `"hata"` anahtarlı yanıt döndü. | Geçti |
| T5 — `test_t5_ekipman_guncelle` | Kayıt ekleyip PUT ile fiyatı değiştirme | 200; sonraki GET'te yeni fiyat ve değişmeyen stok | Güncel fiyat GET yanıtında görüldü; stok korundu. | Geçti |
| T6 — `test_t6_ekipman_sil` | Kayıt ekleme, DELETE, ardından aynı kimlikle GET | DELETE 204 ve gövdesiz; sonraki GET 404 | DELETE 204 ve boş gövde; GET 404 döndü. | Geçti |
| T7 — `test_t7_arama_buyuk_kucuk_harf` | Birden fazla kayıt; `?q=aStRa` araması | Yalnızca eşleşen model döner | Yalnızca `Astra M1` döndü. | Geçti |
| T8 — `test_t8_kalicilik` | Aynı geçici DB yoluyla yeni uygulama/client oluşturup kayıt okuma | Önceden eklenen kayıt korunur | Yeni client kaydı okuyabildi. | Geçti |
| T9 — `test_t9_bozuk_json` | `data="{bozuk"` ve `Content-Type: application/json` ile POST | 400 ve JSON hata yanıtı | 400 ve `"hata"` anahtarlı yanıt döndü. | Geçti |
| T10 — `test_t10_ana_endpoint` | `GET /` | 200; API adı ve endpoint listesi JSON'da bulunur | 200; API adı ve endpoint listesi döndü. | Geçti |

## Çalıştırma özeti

`PYTHONPATH=. pytest -v` çalıştırıldığında **10 test geçti** (`10 passed`). `python -m pytest -v` komutu da başarılı oldu. Bu çalışma ortamında yalın `pytest -v` çağrısı, pytest başlatıcısının proje kökünü import yoluna eklememesi nedeniyle `app` modülünü bulamayarak test toplamayı durdurdu; bu durumda module invocation veya `PYTHONPATH` seçeneğini kullanın. Testlerde `tmp_path` ile her test için ayrı geçici SQLite veritabanı oluşturulur; gerçek `ekipmanlar.db` kullanılmaz veya değiştirilmez.
