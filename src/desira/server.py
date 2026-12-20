"""Localhost-only HTTP server for Track A FSRS reviews & Track B refutational quizzes."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from desira.db import TutorDB
from desira.gate import ValidationError
from desira.web_ui import HTML_APP

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
MAX_BODY_BYTES = 1_048_576  # 1 MiB


def create_server(
    db: TutorDB, host: str = "127.0.0.1", port: int = 8765
) -> ThreadingHTTPServer:
    if host not in ALLOWED_HOSTS:
        raise ValueError(
            f"Refusing to bind non-localhost address '{host}'. "
            "Use '127.0.0.1' or 'localhost'."
        )

    db_lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return  # Keep terminal output quiet unless debugging

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_BYTES:
                raise ValidationError("Invalid or oversized JSON request body.")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValidationError("JSON body must be an object.")
            return data

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            try:
                if parsed.path == "/":
                    raw = HTML_APP.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(raw)
                    return

                if parsed.path == "/api/status":
                    with db_lock:
                        data = db.status_summary()
                    self._send_json(200, data)
                    return

                if parsed.path == "/api/due":
                    topic = qs.get("topic", [None])[0]
                    with db_lock:
                        cards = db.due_cards(topic_slug=topic)
                    self._send_json(200, {"cards": cards})
                    return

                if parsed.path == "/api/quiz":
                    topic = qs.get("topic", [None])[0]
                    inter = qs.get("interleaved", ["0"])[0] in ("1", "true", "yes")
                    with db_lock:
                        raw_items = db.list_quiz_items(
                            topic_slug=topic, interleaved_only=inter
                        )
                    # Never leak answer keys or refutations before user answers
                    safe_items = [
                        {
                            "id": it["id"],
                            "topic_slug": it["topic_slug"],
                            "concept_slug": it["concept_slug"],
                            "question": it["question"],
                            "options": it["options"],
                            "exam_mode": it["exam_mode"],
                        }
                        for it in raw_items
                    ]
                    self._send_json(200, {"items": safe_items})
                    return

                self._send_json(404, {"error": "Not found"})
            except (KeyError, ValidationError, ValueError) as exc:
                self._send_json(400, {"error": str(exc)})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                body = self._read_json()

                if parsed.path == "/api/review":
                    card_id = int(body["card_id"])
                    rating = int(body["rating"])
                    with db_lock:
                        card = db.review_card(card_id, rating)
                    self._send_json(200, {"card": card})
                    return

                if parsed.path == "/api/quiz-answer":
                    quiz_item_id = int(body["quiz_item_id"])
                    selected_index = int(body["selected_index"])
                    confidence = str(body["confidence"])
                    with db_lock:
                        result = db.answer_quiz_item(
                            quiz_item_id, selected_index, confidence
                        )
                    self._send_json(200, result)
                    return

                self._send_json(404, {"error": "Not found"})
            except (KeyError, TypeError, ValidationError, ValueError, json.JSONDecodeError) as exc:
                self._send_json(400, {"error": str(exc)})

    return ThreadingHTTPServer((host, port), Handler)
