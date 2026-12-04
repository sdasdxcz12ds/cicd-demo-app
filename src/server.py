"""Простой HTTP-сервер поверх функций src/calculator.py."""

import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from src.calculator import add

HOST = "0.0.0.0"
PORT = 8080


def parse_number(text):
    """Превратить строку в int или float, иначе ValueError."""
    try:
        return int(text)
    except ValueError:
        value = float(text)
    if not math.isfinite(value):
        raise ValueError("number must be finite")
    return value


def handle_request(path):
    """Вернуть (HTTP-код, словарь ответа) для пути запроса."""
    url = urlsplit(path)
    if url.path == "/health":
        return 200, {"status": "ok"}
    if url.path == "/add":
        query = parse_qs(url.query)
        try:
            a = parse_number(query["a"][0])
            b = parse_number(query["b"][0])
            result = add(a, b)
            if isinstance(result, float) and not math.isfinite(result):
                raise ValueError("result is too large")
        except (KeyError, ValueError, OverflowError):
            return 400, {"error": "a and b must be valid numbers"}
        return 200, {"result": result}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    """Обработчик GET-запросов."""

    def do_GET(self):
        status, body = handle_request(self.path)
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    """Запустить сервер."""
    print(f"Listening on {HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
