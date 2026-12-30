import pytest

from app import create_app


@pytest.fixture
def test_db(tmp_path):
    return tmp_path / "test_ekipmanlar.db"


@pytest.fixture
def app(test_db):
    return create_app({"TESTING": True, "DB_PATH": str(test_db)})


@pytest.fixture
def client(app):
    return app.test_client()


def _ekipman_ekle(client, **degisiklikler):
    ekipman = {
        "model": "Astra M1",
        "tur": "mouse",
        "fiyat": 1299.90,
        "stok": 5,
    }
    ekipman.update(degisiklikler)
    return client.post("/api/ekipmanlar", json=ekipman)


def test_t1_bos_liste(client):
    response = client.get("/api/ekipmanlar")

    assert response.status_code == 200
    assert response.json == []


def test_t2_ekipman_ekle(client):
    response = _ekipman_ekle(client)

    assert response.status_code == 201
    assert response.json["id"] > 0
    assert response.json["model"] == "Astra M1"
    assert response.json["tur"] == "mouse"
    assert response.json["fiyat"] == pytest.approx(1299.90)
    assert response.json["stok"] == 5


def test_t3_eksik_model(client):
    response = client.post(
        "/api/ekipmanlar",
        json={"tur": "mouse", "fiyat": 1299.90},
    )

    assert response.status_code == 400
    assert "hata" in response.json


def test_t4_olmayan_id_get(client):
    response = client.get("/api/ekipmanlar/9999")

    assert response.status_code == 404
    assert "hata" in response.json


def test_t5_ekipman_guncelle(client):
    created = _ekipman_ekle(client)
    ekipman_id = created.json["id"]

    update_response = client.put(
        f"/api/ekipmanlar/{ekipman_id}",
        json={"fiyat": 1499.50},
    )
    get_response = client.get(f"/api/ekipmanlar/{ekipman_id}")

    assert update_response.status_code == 200
    assert update_response.json["fiyat"] == pytest.approx(1499.50)
    assert update_response.json["stok"] == 5
    assert get_response.status_code == 200
    assert get_response.json["fiyat"] == pytest.approx(1499.50)


def test_t6_ekipman_sil(client):
    created = _ekipman_ekle(client)
    ekipman_id = created.json["id"]

    delete_response = client.delete(f"/api/ekipmanlar/{ekipman_id}")
    get_response = client.get(f"/api/ekipmanlar/{ekipman_id}")

    assert delete_response.status_code == 204
    assert delete_response.data == b""
    assert get_response.status_code == 404
    assert "hata" in get_response.json


def test_t7_arama_buyuk_kucuk_harf(client):
    _ekipman_ekle(client, model="Astra M1")
    _ekipman_ekle(client, model="Logitech G Pro", tur="klavye")

    response = client.get("/api/ekipmanlar?q=aStRa")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["model"] == "Astra M1"


def test_t8_kalicilik(client, test_db):
    created = _ekipman_ekle(client)
    ekipman_id = created.json["id"]

    restarted_app = create_app(
        {"TESTING": True, "DB_PATH": str(test_db)}
    )
    restarted_client = restarted_app.test_client()
    response = restarted_client.get(f"/api/ekipmanlar/{ekipman_id}")

    assert response.status_code == 200
    assert response.json["model"] == "Astra M1"


def test_t9_bozuk_json(client):
    response = client.post(
        "/api/ekipmanlar",
        data="{bozuk",
        content_type="application/json",
    )

    assert response.status_code == 400
    assert "hata" in response.json


def test_t10_ana_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["ad"] == "Oyun Ekipmanı REST API"
    assert isinstance(response.json["endpointler"], list)
    assert response.json["endpointler"]
