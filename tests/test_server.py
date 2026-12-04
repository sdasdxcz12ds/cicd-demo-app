"""Тесты HTTP-логики без запуска сервера."""

import unittest

from src.server import handle_request


class TestServer(unittest.TestCase):
    """Проверка маршрутов."""

    def test_health(self):
        self.assertEqual(handle_request("/health"), (200, {"status": "ok"}))

    def test_add(self):
        self.assertEqual(handle_request("/add?a=2&b=3"), (200, {"result": 5}))

    def test_add_invalid_number(self):
        status, _ = handle_request("/add?a=two&b=3")
        self.assertEqual(status, 400)

    def test_add_missing_number(self):
        status, _ = handle_request("/add?a=2")
        self.assertEqual(status, 400)

    def test_unknown_path(self):
        status, _ = handle_request("/nope")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
