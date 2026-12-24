"""Localhost-only HTTP server for the My AI Teacher Web Classroom, FSRS reviews & quizzes."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from my_ai_teacher.db import TutorDB
from my_ai_teacher.gate import ValidationError
from my_ai_teacher.tutor_bridge import AntigravityTutorBridge
from my_ai_teacher.web_ui import HTML_APP

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
MAX_BODY_BYTES = 1_048_576  # 1 MiB


class _SecurityError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def _host_hostname(host_header: str) -> str:
    raw = host_header.strip()
    if not raw:
        return ""
    parsed = urlparse(f"http://{raw}")
    return (parsed.hostname or "").lower()


def create_server(
    db: TutorDB,
    host: str = "127.0.0.1",
    port: int = 8765,
    tutor_bridge: AntigravityTutorBridge | None = None,
) -> ThreadingHTTPServer:
    if host not in ALLOWED_HOSTS:
        raise ValueError(
            f"Refusing to bind non-localhost address '{host}'. "
            "Use '127.0.0.1' or 'localhost'."
        )

    db_lock = threading.Lock()
    bridge = tutor_bridge or AntigravityTutorBridge()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return  # Keep terminal output quiet unless debugging

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def _start_sse(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True

        def _send_sse_event(self, event_name: str, payload: dict[str, Any]) -> None:
            data = json.dumps(payload, ensure_ascii=False)
            frame = f"event: {event_name}\ndata: {data}\n\n".encode("utf-8")
            self.wfile.write(frame)
            self.wfile.flush()

        def _validate_host(self) -> None:
            host_hdr = self.headers.get("Host", "")
            if host_hdr and _host_hostname(host_hdr) not in ALLOWED_HOSTS:
                raise _SecurityError(403, f"Forbidden Host header: '{host_hdr}'.")

        def _validate_post_csrf(self) -> None:
            self._validate_host()
            ctype = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
            if ctype != "application/json":
                raise _SecurityError(
                    415, "Content-Type must be 'application/json'."
                )
            sec_fetch = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
            if sec_fetch and sec_fetch not in ("same-origin", "none"):
                raise _SecurityError(
                    403, f"Cross-site request blocked (Sec-Fetch-Site: {sec_fetch})."
                )
            origin = (self.headers.get("Origin") or "").strip()
            if origin:
                parsed_origin = urlparse(origin)
                if (
                    parsed_origin.scheme != "http"
                    or (parsed_origin.hostname or "").lower() not in ALLOWED_HOSTS
                ):
                    raise _SecurityError(403, f"Forbidden Origin header: '{origin}'.")
                host_hdr = self.headers.get("Host", "").strip()
                if host_hdr:
                    parsed_host = urlparse(f"http://{host_hdr}")
                    if parsed_host.port and parsed_origin.port and parsed_host.port != parsed_origin.port:
                        raise _SecurityError(
                            403, f"Origin port mismatch: '{origin}' vs Host '{host_hdr}'."
                        )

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
                self._validate_host()
                if parsed.path == "/":
                    raw = HTML_APP.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(raw)))
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("X-Content-Type-Options", "nosniff")
                    self.end_headers()
                    self.wfile.write(raw)
                    return

                if parsed.path == "/api/status":
                    with db_lock:
                        data = db.status_summary()
                    self._send_json(200, data)
                    return

                if parsed.path == "/api/concept":
                    topic = qs.get("topic", [""])[0]
                    concept = qs.get("concept", [""])[0]
                    if not topic or not concept:
                        raise ValidationError("Query params 'topic' and 'concept' are required.")
                    with db_lock:
                        detail = db.concept_detail(topic, concept)
                    self._send_json(200, detail)
                    return

                if parsed.path == "/api/due":
                    topic = qs.get("topic", [None])[0]
                    raw_limit = qs.get("limit", ["50"])[0]
                    limit = max(1, min(500, int(raw_limit)))
                    with db_lock:
                        cards = db.due_cards(topic_slug=topic, limit=limit)
                        total_due = db.status_summary()["due_cards_count"]
                    self._send_json(200, {"cards": cards, "total_due": total_due})
                    return

                if parsed.path == "/api/quiz":
                    topic = qs.get("topic", [None])[0]
                    concept = qs.get("concept", [None])[0]
                    inter = qs.get("interleaved", ["0"])[0] in ("1", "true", "yes")
                    with db_lock:
                        raw_items = db.list_quiz_items(
                            topic_slug=topic,
                            concept_slug=concept,
                            interleaved_only=inter,
                        )
                    # Never leak answer keys or refutations before user answers
                    safe_items = [
                        {
                            "id": it["id"],
                            "topic_slug": it["topic_slug"],
                            "concept_slug": it["concept_slug"],
                            "concept_title": it["concept_title"],
                            "question": it["question"],
                            "options": it["options"],
                            "exam_mode": it["exam_mode"],
                        }
                        for it in raw_items
                    ]
                    self._send_json(200, {"items": safe_items})
                    return

                if parsed.path == "/api/search":
                    q = qs.get("q", [""])[0]
                    topic = qs.get("topic", [None])[0]
                    concept = qs.get("concept", [None])[0]
                    raw_types = qs.get("type", [])
                    types = [t for item in raw_types for t in item.split(",") if t.strip()] or None
                    failed_only = qs.get("failed_only", ["0"])[0] in ("1", "true", "yes")
                    raw_limit = qs.get("limit", ["20"])[0]
                    limit = max(1, min(200, int(raw_limit)))
                    with db_lock:
                        results = db.search(
                            q,
                            topic_slug=topic,
                            concept_slug=concept,
                            types=types,
                            failed_only=failed_only,
                            limit=limit,
                        )
                    self._send_json(200, {"query": q, "results": results})
                    return

                if parsed.path == "/api/next-concept":
                    topic = qs.get("topic", [""])[0]
                    if not topic:
                        raise ValidationError("Query param 'topic' is required.")
                    with db_lock:
                        concepts = db.next_unlocked_concepts(topic)
                    self._send_json(200, {"topic_slug": topic, "concepts": concepts})
                    return

                self._send_json(404, {"error": "Not found"})
            except _SecurityError as exc:
                self._send_json(exc.status, {"error": exc.message})
            except (KeyError, ValidationError, ValueError) as exc:
                self._send_json(400, {"error": str(exc)})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                self._validate_post_csrf()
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

                if parsed.path == "/api/lesson":
                    with db_lock:
                        lesson = db.save_lesson(
                            topic_slug=str(body["topic_slug"]),
                            concept_slug=str(body["concept_slug"]),
                            mental_map=str(body["mental_map"]),
                            worked_example_title=str(body["worked_example_title"]),
                            worked_example_code=str(body.get("worked_example_code", "")),
                            worked_example_walkthrough=str(body.get("worked_example_walkthrough", "")),
                            self_explain_prompt=str(body["self_explain_prompt"]),
                            practice_prompt=str(body.get("practice_prompt", "")),
                            contrastive_note=str(body.get("contrastive_note", "")),
                        )
                    self._send_json(200, {"ok": True, "lesson": lesson})
                    return

                if parsed.path == "/api/lesson/generate":
                    topic_slug = str(body["topic_slug"])
                    concept_slug = str(body["concept_slug"])
                    lang = str(body.get("lang", "pt-BR")).strip()
                    # Validate topic/concept existence and Phase 0 DAG before invoking subprocess
                    with db_lock:
                        db.require_valid_dag(topic_slug)
                        db.get_concept(topic_slug, concept_slug)
                    local_db = TutorDB(db.path)
                    try:
                        generated = bridge.generate_lesson(
                            local_db, topic_slug, concept_slug, lang=lang
                        )
                    finally:
                        local_db.close()
                    self._send_json(200, generated)
                    return

                if parsed.path == "/api/chat":
                    topic_slug = str(body["topic_slug"])
                    concept_slug = str(body["concept_slug"])
                    message = str(body.get("message", "")).strip()
                    confidence = str(body.get("confidence", "")).strip()
                    lang = str(body.get("lang", "pt-BR")).strip()
                    if not message:
                        raise ValidationError("Chat message cannot be empty.")
                    with db_lock:
                        db.require_valid_dag(topic_slug)
                        db.get_concept(topic_slug, concept_slug)
                    # Use a thread-local SQLite connection so subprocess wait never blocks other requests
                    local_db = TutorDB(db.path)
                    try:
                        reply = bridge.send_chat(
                            local_db,
                            topic_slug,
                            concept_slug,
                            message,
                            confidence=confidence,
                            lang=lang,
                        )
                    finally:
                        local_db.close()
                    self._send_json(200, reply)
                    return

                if parsed.path == "/api/chat/stream":
                    topic_slug = str(body["topic_slug"])
                    concept_slug = str(body["concept_slug"])
                    message = str(body.get("message", "")).strip()
                    confidence = str(body.get("confidence", "")).strip()
                    lang = str(body.get("lang", "pt-BR")).strip()
                    if not message:
                        raise ValidationError("Chat message cannot be empty.")
                    with db_lock:
                        db.require_valid_dag(topic_slug)
                        db.get_concept(topic_slug, concept_slug)

                    self._start_sse()
                    local_db = TutorDB(db.path)
                    stream = bridge.send_chat_stream(
                        local_db,
                        topic_slug,
                        concept_slug,
                        message,
                        confidence=confidence,
                        lang=lang,
                    )
                    try:
                        for event_name, payload in stream:
                            self._send_sse_event(event_name, payload)
                    except (BrokenPipeError, ConnectionResetError):
                        pass
                    except Exception as exc:
                        try:
                            self._send_sse_event("error", {"error": str(exc)})
                        except (BrokenPipeError, ConnectionResetError, OSError):
                            pass
                    finally:
                        stream.close()
                        local_db.close()
                    return

                self._send_json(404, {"error": "Not found"})
            except _SecurityError as exc:
                self._send_json(exc.status, {"error": exc.message})
            except (KeyError, TypeError, ValidationError, ValueError, json.JSONDecodeError) as exc:
                self._send_json(400, {"error": str(exc)})
            except RuntimeError as exc:
                self._send_json(502, {"error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"error": f"{type(exc).__name__}: {exc}"})

    return ThreadingHTTPServer((host, port), Handler)
