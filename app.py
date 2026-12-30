import math
import os

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import BadRequest

from db import get_db_connection, init_db


NOT_FOUND_MESSAGE = "Ekipman bulunamadı."
EDITABLE_FIELDS = {"model", "tur", "fiyat", "stok"}


def _error_response(message, status):
    return jsonify({"hata": message}), status


def _json_object():
    if not request.is_json:
        raise BadRequest("Geçersiz JSON formatı.")

    try:
        data = request.get_json()
    except BadRequest as error:
        raise BadRequest("Geçersiz JSON formatı.") from error

    if not isinstance(data, dict):
        raise BadRequest("JSON gövdesi bir nesne olmalıdır.")
    return data


def _validate_payload(data, required_fields=()):
    unknown_fields = data.keys() - EDITABLE_FIELDS
    if unknown_fields:
        field = sorted(unknown_fields)[0]
        raise ValueError(f"'{field}' geçerli bir alan değil.")

    for field in required_fields:
        if field not in data:
            raise ValueError(f"'{field}' alanı zorunludur.")

    validated = {}

    for field in ("model", "tur"):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"'{field}' boş olmayan bir metin olmalıdır.")
            value = value.strip()
            if field == "model" and len(value) > 200:
                raise ValueError("'model' en fazla 200 karakter olabilir.")
            validated[field] = value

    if "fiyat" in data:
        value = data["fiyat"]
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):
            raise ValueError("'fiyat' 0'dan büyük bir sayı olmalıdır.")
        try:
            price = float(value)
        except OverflowError as error:
            raise ValueError("'fiyat' 0'dan büyük bir sayı olmalıdır.") from error
        if not math.isfinite(price) or price <= 0:
            raise ValueError("'fiyat' 0'dan büyük bir sayı olmalıdır.")
        validated["fiyat"] = price

    if "stok" in data:
        value = data["stok"]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("'stok' 0 veya daha büyük bir tam sayı olmalıdır.")
        validated["stok"] = value

    return validated


def _get_equipment(connection, equipment_id):
    row = connection.execute(
        "SELECT id, model, tur, fiyat, stok, olusturma "
        "FROM ekipmanlar WHERE id = ?",
        (equipment_id,),
    ).fetchone()
    return dict(row) if row is not None else None


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DB_PATH=os.environ.get("DB_PATH", "ekipmanlar.db"))
    if test_config is not None:
        app.config.update(test_config)

    init_db(app.config["DB_PATH"])

    @app.errorhandler(BadRequest)
    def handle_bad_request(error):
        return _error_response(error.description, 400)

    @app.errorhandler(404)
    def handle_not_found(_error):
        return _error_response("İstenen kaynak bulunamadı.", 404)

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return _error_response("Bu HTTP yöntemi bu endpoint için desteklenmiyor.", 405)

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return _error_response("Sunucu hatası oluştu.", 500)

    @app.get("/")
    def index():
        return jsonify(
            {
                "ad": "Oyun Ekipmanı REST API",
                "aciklama": "Oyun ekipmanlarını listelemek ve yönetmek için REST API.",
                "endpointler": [
                    {"yontem": "GET", "yol": "/"},
                    {"yontem": "GET", "yol": "/api/ekipmanlar"},
                    {"yontem": "GET", "yol": "/api/ekipmanlar/<ekipman_id>"},
                    {"yontem": "POST", "yol": "/api/ekipmanlar"},
                    {"yontem": "PUT", "yol": "/api/ekipmanlar/<ekipman_id>"},
                    {"yontem": "DELETE", "yol": "/api/ekipmanlar/<ekipman_id>"},
                ],
            }
        )

    @app.get("/api/ekipmanlar")
    def list_equipment():
        query = request.args.get("q", "").strip()
        with get_db_connection(app.config["DB_PATH"]) as connection:
            if query:
                rows = connection.execute(
                    "SELECT id, model, tur, fiyat, stok, olusturma "
                    "FROM ekipmanlar WHERE LOWER(model) LIKE LOWER(?) "
                    "ORDER BY id",
                    (f"%{query}%",),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT id, model, tur, fiyat, stok, olusturma "
                    "FROM ekipmanlar ORDER BY id"
                ).fetchall()
        return jsonify([dict(row) for row in rows])

    @app.get("/api/ekipmanlar/<int:ekipman_id>")
    def get_equipment(ekipman_id):
        with get_db_connection(app.config["DB_PATH"]) as connection:
            equipment = _get_equipment(connection, ekipman_id)
        if equipment is None:
            return _error_response(NOT_FOUND_MESSAGE, 404)
        return jsonify(equipment)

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

    @app.put("/api/ekipmanlar/<int:ekipman_id>")
    def update_equipment(ekipman_id):
        data = _json_object()
        try:
            equipment = _validate_payload(data)
        except ValueError as error:
            return _error_response(str(error), 400)

        with get_db_connection(app.config["DB_PATH"]) as connection:
            current = _get_equipment(connection, ekipman_id)
            if current is None:
                return _error_response(NOT_FOUND_MESSAGE, 404)

            if equipment:
                assignments = ", ".join(f"{field} = :{field}" for field in equipment)
                equipment["ekipman_id"] = ekipman_id
                connection.execute(
                    f"UPDATE ekipmanlar SET {assignments} "
                    "WHERE id = :ekipman_id",
                    equipment,
                )
                connection.commit()

            updated = _get_equipment(connection, ekipman_id)
        return jsonify(updated)

    @app.delete("/api/ekipmanlar/<int:ekipman_id>")
    def delete_equipment(ekipman_id):
        with get_db_connection(app.config["DB_PATH"]) as connection:
            cursor = connection.execute(
                "DELETE FROM ekipmanlar WHERE id = ?", (ekipman_id,)
            )
            if cursor.rowcount == 0:
                return _error_response(NOT_FOUND_MESSAGE, 404)
            connection.commit()
        return Response(status=204)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
