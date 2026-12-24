"""Zero-dependency JSON-RPC 2.0 Stdio MCP server for my-ai-teacher.

Exposes My AI Teacher classroom, lesson, quiz, FSRS, and chat tools to Antigravity
and any MCP-compatible host using Python 3.12 standard library only.
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any, TextIO

from my_ai_teacher import __version__
from my_ai_teacher.db import TutorDB
from my_ai_teacher.gate import ValidationError, validate_dag

MCP_PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "my-ai-teacher", "version": __version__}


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "my_ai_teacher_status",
        "description": "Return global My AI Teacher study dashboard: topics, concepts, stages, due Track A FSRS cards, and pending Track B retests.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "my_ai_teacher_open",
        "description": "Ensure the localhost My AI Teacher Web Classroom (127.0.0.1) is running and return its URL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "port": {"type": "integer", "default": 8765, "description": "Localhost port (default 8765)."},
                "topic_slug": {"type": "string", "description": "Optional topic slug to focus."},
                "concept_slug": {"type": "string", "description": "Optional concept slug to focus."},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_concept_detail",
        "description": "Read a concept's grounded facts, structured lesson, attempts, quiz count, and Web Classroom chat history.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
            },
            "required": ["topic_slug", "concept_slug"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_save_lesson",
        "description": "Save or update a structured I-PS lesson (Mental Map, Worked Example, Walkthrough, Self-Explanation & Practice) rendered directly in the Web Classroom.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "mental_map": {"type": "string"},
                "worked_example_title": {"type": "string"},
                "worked_example_code": {"type": "string", "default": ""},
                "worked_example_walkthrough": {"type": "string", "default": ""},
                "self_explain_prompt": {"type": "string"},
                "practice_prompt": {"type": "string", "default": ""},
                "contrastive_note": {"type": "string", "default": ""},
            },
            "required": ["topic_slug", "concept_slug", "mental_map", "worked_example_title", "self_explain_prompt"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_save_quiz_item",
        "description": "Add a validated Track B refutational quiz item (3 options default; 5 in exam_enem) with mandatory immediate distractor refutations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "question": {"type": "string"},
                "options": {"type": "array", "items": {"type": "string"}},
                "correct_index": {"type": "integer"},
                "refutations": {"type": "object", "additionalProperties": {"type": "string"}},
                "explanation": {"type": "string"},
                "exam_mode": {"type": "string", "enum": ["standard", "exam_enem"]},
                "interleaved_tag": {"type": "string", "default": ""},
            },
            "required": ["topic_slug", "concept_slug", "question", "options", "correct_index", "refutations", "explanation"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_add_card",
        "description": "Add a fixed atomic Track A FSRS-5 recall card for a concept.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "front": {"type": "string"},
                "back": {"type": "string"},
            },
            "required": ["topic_slug", "concept_slug", "front", "back"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_log_attempt",
        "description": "Log a Track B constructive/self-explanation/transfer/retest attempt with verbatim learner answer and confidence without touching Track A FSRS.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "track": {"type": "string", "enum": ["self_explain", "guided", "transfer", "quiz", "retest"]},
                "prompt": {"type": "string"},
                "user_answer": {"type": "string"},
                "passed": {"type": "boolean"},
                "confidence": {"type": "string", "enum": ["guess", "unsure", "sure"]},
                "failure_note": {"type": "string", "default": ""},
            },
            "required": ["topic_slug", "concept_slug", "track", "prompt", "user_answer", "passed", "confidence"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_promote_concept",
        "description": "Advance a concept stage through deterministic mastery gates (unseen -> mapped -> guided -> transfer_1 -> mastered).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "stage": {"type": "string", "enum": ["unseen", "mapped", "guided", "transfer_1", "mastered"]},
            },
            "required": ["topic_slug", "concept_slug", "stage"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_chat_history",
        "description": "Read Web Classroom tutor chat history for a concept.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "limit": {"type": "integer", "default": 50},
            },
            "required": ["topic_slug", "concept_slug"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_reply_chat",
        "description": "Append a tutor reply into a concept's Web Classroom chat history.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["topic_slug", "concept_slug", "content"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_validate_dag",
        "description": "Validate >=2 grounded authoritative sources and acyclic prerequisite DAG for a topic.",
        "inputSchema": {
            "type": "object",
            "properties": {"topic_slug": {"type": "string"}},
            "required": ["topic_slug"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_init_topic",
        "description": "Create a new Phase 0 study topic with explicit pedagogical mode (technical, general, or exam_enem).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string"},
                "title": {"type": "string"},
                "mode": {"type": "string", "enum": ["technical", "general", "exam_enem"], "default": "technical"},
            },
            "required": ["slug", "title"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_add_fact",
        "description": "Register a grounded authoritative curriculum source/claim for Phase 0 validation (>=2 distinct sources required).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "source": {"type": "string"},
                "claim": {"type": "string"},
                "url_or_ref": {"type": "string", "default": ""},
            },
            "required": ["topic_slug", "source", "claim"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_add_concept",
        "description": "Add a concept node to a topic's prerequisite DAG with optional prerequisites, confusable_group, and counterintuitive flag.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "slug": {"type": "string"},
                "title": {"type": "string"},
                "prereqs": {"type": "array", "items": {"type": "string"}, "default": []},
                "confusable_group": {"type": "string", "default": ""},
                "counterintuitive": {"type": "boolean", "default": False},
            },
            "required": ["topic_slug", "slug", "title"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_due_cards",
        "description": "List due Track A FSRS-5 recall cards (optionally filtered by topic).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic_slug": {"type": "string"},
                "limit": {"type": "integer", "default": 20},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_review_card",
        "description": "Record a Track A FSRS-5 atomic recall rating (1=Again, 2=Hard, 3=Good, 4=Easy).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "card_id": {"type": "integer"},
                "rating": {"type": "integer", "enum": [1, 2, 3, 4]},
            },
            "required": ["card_id", "rating"],
            "additionalProperties": False,
        },
    },
    {
        "name": "my_ai_teacher_search",
        "description": "Read-only FTS5 full-text search across grounded facts, lessons, chat messages, and Track B attempts (optionally filtered to recurring failures).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "topic_slug": {"type": "string"},
                "concept_slug": {"type": "string"},
                "types": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["fact", "lesson", "chat", "attempt"]},
                },
                "failed_only": {"type": "boolean", "default": False},
                "limit": {"type": "integer", "default": 20},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
]


def _port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.3)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def _is_my_ai_teacher_server(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/status", timeout=0.4) as resp:
            if resp.status != 200:
                return False
            data = json.loads(resp.read().decode("utf-8"))
            return isinstance(data, dict) and "db_path" in data and "topics" in data
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return False


def _ensure_server_running(db_path: str, port: int = 8765) -> dict[str, Any]:
    started = False
    ready = False
    if _port_open(port):
        if not _is_my_ai_teacher_server(port):
            raise ValidationError(
                f"Port {port} on 127.0.0.1 is already in use by a non-my-ai-teacher process. Choose another port."
            )
        ready = True
    else:
        env = os.environ.copy()
        env["MY_AI_TEACHER_DB"] = db_path
        subprocess.Popen(
            [sys.executable, "-m", "my_ai_teacher", "serve", "--port", str(port)],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        started = True
        deadline = time.monotonic() + 2.5
        while time.monotonic() < deadline:
            if _is_my_ai_teacher_server(port):
                ready = True
                break
            time.sleep(0.1)
    return {
        "url": f"http://127.0.0.1:{port}",
        "port": port,
        "started": started,
        "ready": ready,
        "db_path": db_path,
    }


def dispatch_tool(
    db: TutorDB,
    name: str,
    arguments: dict[str, Any] | None = None,
    server_starter: Any | None = None,
) -> dict[str, Any]:
    args = arguments or {}
    if name == "my_ai_teacher_status":
        return db.status_summary()

    if name == "my_ai_teacher_open":
        port = int(args.get("port", 8765))
        starter = server_starter or _ensure_server_running
        info = starter(str(db.path), port)
        topic = args.get("topic_slug")
        concept = args.get("concept_slug")
        if topic and concept:
            info["url"] = f"{info['url']}#topic={topic}&concept={concept}"
        return info

    if name == "my_ai_teacher_concept_detail":
        return db.concept_detail(str(args["topic_slug"]), str(args["concept_slug"]))

    if name == "my_ai_teacher_save_lesson":
        return db.save_lesson(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            mental_map=str(args["mental_map"]),
            worked_example_title=str(args["worked_example_title"]),
            worked_example_code=str(args.get("worked_example_code", "")),
            worked_example_walkthrough=str(args.get("worked_example_walkthrough", "")),
            self_explain_prompt=str(args["self_explain_prompt"]),
            practice_prompt=str(args.get("practice_prompt", "")),
            contrastive_note=str(args.get("contrastive_note", "")),
        )

    if name == "my_ai_teacher_save_quiz_item":
        qid = db.add_quiz_item(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            question=str(args["question"]),
            options=[str(o) for o in args["options"]],
            correct_index=int(args["correct_index"]),
            refutations={str(k): str(v) for k, v in args["refutations"].items()},
            explanation=str(args["explanation"]),
            exam_mode=args.get("exam_mode"),
            interleaved_tag=str(args.get("interleaved_tag", "")),
        )
        return {"quiz_item_id": qid}

    if name == "my_ai_teacher_add_card":
        cid = db.add_card(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            front=str(args["front"]),
            back=str(args["back"]),
        )
        return {"card_id": cid}

    if name == "my_ai_teacher_log_attempt":
        aid = db.log_attempt(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            track=str(args["track"]),
            prompt=str(args["prompt"]),
            user_answer=str(args["user_answer"]),
            passed=bool(args["passed"]),
            confidence=str(args["confidence"]),
            failure_note=str(args.get("failure_note", "")),
        )
        return {"attempt_id": aid, "concept": db.get_concept(str(args["topic_slug"]), str(args["concept_slug"]))}

    if name == "my_ai_teacher_promote_concept":
        concept = db.promote_concept(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            target_stage=str(args["stage"]),
        )
        return {"ok": True, "concept": concept}

    if name == "my_ai_teacher_chat_history":
        msgs = db.list_chat_messages(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            limit=int(args.get("limit", 50)),
        )
        return {"messages": msgs}

    if name == "my_ai_teacher_reply_chat":
        msg = db.add_chat_message(
            topic_slug=str(args["topic_slug"]),
            concept_slug=str(args["concept_slug"]),
            role="tutor",
            content=str(args["content"]),
        )
        return {"message": msg}

    if name == "my_ai_teacher_validate_dag":
        report = validate_dag(db, str(args["topic_slug"]))
        return {"ok": report.ok, "errors": report.errors, "warnings": report.warnings}

    if name == "my_ai_teacher_init_topic":
        return db.init_topic(
            slug=str(args["slug"]),
            title=str(args["title"]),
            mode=str(args.get("mode", "technical")),
        )

    if name == "my_ai_teacher_add_fact":
        fid = db.add_fact(
            topic_slug=str(args["topic_slug"]),
            source=str(args["source"]),
            claim=str(args["claim"]),
            url_or_ref=str(args.get("url_or_ref", "")),
        )
        return {"fact_id": fid}

    if name == "my_ai_teacher_add_concept":
        return db.add_concept(
            topic_slug=str(args["topic_slug"]),
            slug=str(args["slug"]),
            title=str(args["title"]),
            prereqs=[str(p) for p in args.get("prereqs", [])],
            confusable_group=str(args.get("confusable_group", "")),
            counterintuitive=bool(args.get("counterintuitive", False)),
        )

    if name == "my_ai_teacher_due_cards":
        topic = args.get("topic_slug")
        cards = db.due_cards(
            topic_slug=str(topic) if topic else None,
            limit=int(args.get("limit", 20)),
        )
        return {"cards": cards}

    if name == "my_ai_teacher_review_card":
        card = db.review_card(int(args["card_id"]), int(args["rating"]))
        return {"card": card}

    if name == "my_ai_teacher_search":
        topic = args.get("topic_slug")
        concept = args.get("concept_slug")
        raw_types = args.get("types")
        types = [str(t) for t in raw_types] if raw_types is not None else None
        results = db.search(
            str(args["query"]),
            topic_slug=str(topic) if topic else None,
            concept_slug=str(concept) if concept else None,
            types=types,
            failed_only=bool(args.get("failed_only", False)),
            limit=int(args.get("limit", 20)),
        )
        return {"query": str(args["query"]), "results": results}

    raise KeyError(f"Unknown MCP tool '{name}'.")


def handle_rpc_request(
    db: TutorDB,
    req: dict[str, Any],
    server_starter: Any | None = None,
) -> dict[str, Any] | None:
    """Process one JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    # Notifications have no id and expect no reply
    if req_id is None and method in ("notifications/initialized", "notifications/cancelled"):
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOL_DEFINITIONS},
        }

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = params.get("arguments") or {}
        try:
            payload = dispatch_tool(db, tool_name, tool_args, server_starter=server_starter)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(payload, ensure_ascii=False, indent=2),
                        }
                    ],
                    "isError": False,
                },
            }
        except (KeyError, ValidationError, ValueError, TypeError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio(
    db: TutorDB,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    server_starter: Any | None = None,
) -> int:
    """Run line-delimited JSON-RPC 2.0 MCP loop over stdio."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for raw_line in in_stream:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            out_stream.write(json.dumps(err, ensure_ascii=False) + "\n")
            out_stream.flush()
            continue

        resp = handle_rpc_request(db, req, server_starter=server_starter)
        if resp is not None:
            out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
            out_stream.flush()
    return 0
