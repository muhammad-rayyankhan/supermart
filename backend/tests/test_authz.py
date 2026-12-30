"""
Focused authorization, schema, and regression tests for Phase 4.1.
Uses Python's built-in unittest and direct ASGI invocation so no extra
test dependencies are required.
"""

import asyncio
import json
import unittest
from decimal import Decimal
from unittest.mock import MagicMock

from app.api.deps import get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.product import Product
from app.models.stock_balance import StockBalance
from app.models.stock_location import StockLocation
from app.models.user import User


def call_asgi(method: str, path: str, headers: dict[str, str] | None = None, body: dict | None = None):
    """Invokes the FastAPI ASGI app directly and returns (status_code, json_or_text)."""
    raw_headers = [(b"host", b"testserver")]
    payload = b""
    if body is not None:
        payload = json.dumps(body).encode("utf-8")
        raw_headers.append((b"content-type", b"application/json"))
    for k, v in (headers or {}).items():
        raw_headers.append((k.lower().encode("latin-1"), v.encode("latin-1")))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method.upper(),
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("latin-1"),
        "query_string": b"",
        "headers": raw_headers,
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }

    sent = False
    status_code = 0
    response_chunks: list[bytes] = []

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": payload, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message):
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = message["status"]
        elif message["type"] == "http.response.body":
            response_chunks.append(message.get("body", b""))

    asyncio.run(app(scope, receive, send))
    raw_body = b"".join(response_chunks).decode("utf-8")
    try:
        return status_code, json.loads(raw_body)
    except json.JSONDecodeError:
        return status_code, raw_body


class FakeQuery:
    def __init__(self, result):
        self._result = result

    def filter(self, *args, **kwargs):
        return self

    def order_by(self, *args, **kwargs):
        return self

    def first(self):
        return self._result

    def all(self):
        return self._result if isinstance(self._result, list) else []


class Phase41AuthzTests(unittest.TestCase):
    def setUp(self):
        self.users = {
            1: User(id=1, full_name="Shelf", email="shelf@example.com", password_hash=hash_password("secret123"), role="shelf_staff", is_active=True),
            2: User(id=2, full_name="Store", email="store@example.com", password_hash=hash_password("secret123"), role="store_staff", is_active=True),
            3: User(id=3, full_name="Super", email="super@example.com", password_hash=hash_password("secret123"), role="supervisor", is_active=True),
            4: User(id=4, full_name="Inactive", email="inactive@example.com", password_hash=hash_password("secret123"), role="supervisor", is_active=False),
        }
        self.current_query_user: User | None = None

    def tearDown(self):
        app.dependency_overrides.clear()

    def _override_db_for_user(self, user: User | None, existing_records: dict | None = None):
        self.current_query_user = user
        records = existing_records or {}

        def fake_refresh(obj):
            if getattr(obj, "id", None) is None:
                obj.id = 1
            if isinstance(obj, Product) and getattr(obj, "is_active", None) is None:
                obj.is_active = True
            if isinstance(obj, StockLocation) and getattr(obj, "is_active", None) is None:
                obj.is_active = True

        def fake_get_db():
            db = MagicMock()
            db.query.side_effect = lambda model: FakeQuery(
                self.current_query_user if model is User else []
            )
            db.scalars.return_value.all.return_value = []
            db.get.side_effect = lambda model, pk: records.get((model, pk))
            db.refresh.side_effect = fake_refresh
            yield db

        app.dependency_overrides[get_db] = fake_get_db

    def _auth_header(self, user_id: int) -> dict[str, str]:
        token = create_access_token(user_id)
        return {"Authorization": f"Bearer {token}"}

    def test_unauthenticated_requests_return_401(self):
        self._override_db_for_user(None)
        for method, path in [
            ("GET", "/api/v1/products/"),
            ("POST", "/api/v1/products/"),
            ("GET", "/api/v1/stock-locations/"),
            ("POST", "/api/v1/stock-locations/"),
            ("GET", "/api/v1/stock-balances/"),
            ("POST", "/api/v1/stock-balances/"),
            ("PUT", "/api/v1/stock-balances/1"),
        ]:
            status_code, _ = call_asgi(method, path)
            self.assertEqual(status_code, 401, f"Expected 401 for {method} {path}")

    def test_invalid_token_returns_401(self):
        self._override_db_for_user(None)
        status_code, _ = call_asgi(
            "GET",
            "/api/v1/products/",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        self.assertEqual(status_code, 401)

    def test_any_authenticated_user_can_read_endpoints(self):
        for uid in (1, 2, 3):
            self._override_db_for_user(self.users[uid])
            for path in (
                "/api/v1/products/",
                "/api/v1/stock-locations/",
                "/api/v1/stock-balances/",
                "/api/v1/replenishment-requests/",
            ):
                status_code, _ = call_asgi("GET", path, headers=self._auth_header(uid))
                self.assertEqual(status_code, 200, f"Expected 200 for user {uid} on {path}")

    def test_non_supervisor_cannot_write_products_or_locations_or_update_balance(self):
        for uid in (1, 2):  # shelf_staff and store_staff
            self._override_db_for_user(self.users[uid])
            headers = self._auth_header(uid)

            sc1, _ = call_asgi("POST", "/api/v1/products/", headers=headers, body={"sku": "SKU1", "name": "Milk"})
            sc2, _ = call_asgi("PUT", "/api/v1/products/1", headers=headers, body={"name": "Milk 2"})
            sc3, _ = call_asgi("DELETE", "/api/v1/products/1", headers=headers)
            sc4, _ = call_asgi("POST", "/api/v1/stock-locations/", headers=headers, body={"name": "Aisle 1", "location_type": "shelf"})
            sc5, _ = call_asgi("PUT", "/api/v1/stock-balances/1", headers=headers, body={"quantity": "5.000"})

            for sc in (sc1, sc2, sc3, sc4, sc5):
                self.assertEqual(sc, 403)

    def test_shelf_staff_cannot_create_stock_balance(self):
        self._override_db_for_user(self.users[1])  # shelf_staff
        sc, _ = call_asgi(
            "POST",
            "/api/v1/stock-balances/",
            headers=self._auth_header(1),
            body={"product_id": 1, "location_id": 1, "quantity": "2.500"},
        )
        self.assertEqual(sc, 403)

    def test_decimal_validation_rejects_negative_quantity(self):
        self._override_db_for_user(self.users[3])  # supervisor
        sc, _ = call_asgi(
            "PUT",
            "/api/v1/stock-balances/1",
            headers=self._auth_header(3),
            body={"quantity": "-1.000"},
        )
        self.assertEqual(sc, 422)

    def test_login_endpoint_returns_token_and_user_role(self):
        self._override_db_for_user(self.users[3])
        sc, data = call_asgi(
            "POST",
            "/api/v1/auth/login",
            body={"email": "super@example.com", "password": "secret123"},
        )
        self.assertEqual(sc, 200)
        self.assertIn("access_token", data)
        self.assertEqual(data["user"]["role"], "supervisor")

    def test_inactive_user_returns_401(self):
        self._override_db_for_user(self.users[4])
        sc, _ = call_asgi("GET", "/api/v1/products/", headers=self._auth_header(4))
        self.assertEqual(sc, 401)

    def test_store_staff_and_supervisor_can_create_stock_balance(self):
        for uid in (2, 3):  # store_staff and supervisor
            self._override_db_for_user(self.users[uid])
            sc, data = call_asgi(
                "POST",
                "/api/v1/stock-balances/",
                headers=self._auth_header(uid),
                body={"product_id": 1, "location_id": 1, "quantity": "2.500"},
            )
            self.assertEqual(sc, 201)
            self.assertEqual(data["quantity"], "2.500")

    def test_supervisor_can_create_update_and_deactivate_product_and_location(self):
        product = Product(id=1, sku="SKU1", name="Milk", description=None, is_active=True)
        location = StockLocation(id=1, name="Storage", location_type="storage", is_active=True)
        self._override_db_for_user(
            self.users[3],
            existing_records={(Product, 1): product, (StockLocation, 1): location},
        )
        headers = self._auth_header(3)

        sc_p_create, _ = call_asgi("POST", "/api/v1/products/", headers=headers, body={"sku": "SKU2", "name": "Bread"})
        sc_p_update, _ = call_asgi("PUT", "/api/v1/products/1", headers=headers, body={"name": "Whole Milk"})
        sc_p_empty, _ = call_asgi("PUT", "/api/v1/products/1", headers=headers, body={})
        sc_p_del, p_del_data = call_asgi("DELETE", "/api/v1/products/1", headers=headers)

        self.assertEqual(sc_p_create, 201)
        self.assertEqual(sc_p_update, 200)
        self.assertEqual(sc_p_empty, 400)
        self.assertEqual(sc_p_del, 200)
        self.assertFalse(p_del_data["is_active"])

        sc_l_create, _ = call_asgi("POST", "/api/v1/stock-locations/", headers=headers, body={"name": "Aisle 2", "location_type": "shelf"})
        sc_l_update, _ = call_asgi("PUT", "/api/v1/stock-locations/1", headers=headers, body={"name": "Main Storage"})
        sc_l_del, _ = call_asgi("DELETE", "/api/v1/stock-locations/1", headers=headers)

        self.assertEqual(sc_l_create, 201)
        self.assertEqual(sc_l_update, 200)
        self.assertEqual(sc_l_del, 200)
        self.assertFalse(location.is_active)


if __name__ == "__main__":
    unittest.main()
