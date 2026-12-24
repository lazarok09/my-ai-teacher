"""CLI entry point for my-ai-teacher."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from my_ai_teacher import __version__
from my_ai_teacher.db import TutorDB
from my_ai_teacher.gate import ValidationError, validate_concept_promotion, validate_dag
from my_ai_teacher.mcp_server import serve_stdio
from my_ai_teacher.server import create_server


def _emit(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="my-ai-teacher",
        description="Evidence-based personal learning engine (SQLite + FSRS-5 + Refutational Quiz).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--db", default=None, help="Override SQLite database path.")
    sub = parser.add_subparsers(dest="command", required=True)

    # init-topic
    p = sub.add_parser("init-topic", help="Create a new study topic.")
    p.add_argument("--slug", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--mode", choices=["technical", "general", "exam_enem"], default="technical")

    # add-fact
    p = sub.add_parser("add-fact", help="Register a grounded authoritative curriculum source/fact.")
    p.add_argument("--topic", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--claim", required=True)
    p.add_argument("--url", default="")

    # add-concept
    p = sub.add_parser("add-concept", help="Add a concept node to the topic DAG.")
    p.add_argument("--topic", required=True)
    p.add_argument("--slug", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--prereq", action="append", default=[])
    p.add_argument("--confusable-group", default="")
    p.add_argument(
        "--counterintuitive",
        action="store_true",
        help="Mark concept eligible for selective Productive Failure (PS-I) once prerequisites are mastered.",
    )

    # validate-dag
    p = sub.add_parser("validate-dag", help="Validate >=2 grounded sources and acyclic prerequisite DAG.")
    p.add_argument("--topic", required=True)

    # add-card (Track A)
    p = sub.add_parser("add-card", help="Add a fixed atomic FSRS card (Track A).")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)
    p.add_argument("--front", required=True)
    p.add_argument("--back", required=True)

    # due-cards (Track A)
    p = sub.add_parser("due-cards", help="List due Track A FSRS cards.")
    p.add_argument("--topic", default=None)
    p.add_argument("--limit", type=int, default=20)

    # review-card (Track A)
    p = sub.add_parser("review-card", help="Record a Track A FSRS review (1=Again..4=Easy).")
    p.add_argument("--card-id", type=int, required=True)
    p.add_argument("--rating", type=int, choices=[1, 2, 3, 4], required=True)

    # log-attempt (Track B)
    p = sub.add_parser("log-attempt", help="Log a Track B constructive/transfer/retest attempt.")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)
    p.add_argument("--track", choices=["self_explain", "guided", "transfer", "quiz", "retest"], required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--answer", required=True)
    p.add_argument("--passed", choices=["true", "false"], required=True)
    p.add_argument("--confidence", choices=["guess", "unsure", "sure"], required=True)
    p.add_argument("--failure-note", default="")

    # promote-concept
    p = sub.add_parser("promote-concept", help="Advance a concept stage through deterministic mastery gates.")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)
    p.add_argument("--stage", choices=["unseen", "mapped", "guided", "transfer_1", "mastered"], required=True)

    # add-quiz-item (Track B)
    p = sub.add_parser("add-quiz-item", help="Add a validated Track B quiz item with immediate distractor refutations.")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)
    p.add_argument("--question", required=True)
    p.add_argument("--options-json", required=True, help="JSON list of 3 options (or 5 in exam_enem mode).")
    p.add_argument("--correct-index", type=int, required=True)
    p.add_argument("--refutations-json", required=True, help="JSON object mapping each distractor index string to refutation.")
    p.add_argument("--explanation", required=True)
    p.add_argument("--exam-mode", choices=["standard", "exam_enem"], default=None)
    p.add_argument("--interleaved-tag", default="")

    # save-lesson
    p = sub.add_parser("save-lesson", help="Save or update a structured I-PS lesson for the Web Classroom.")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)
    p.add_argument("--mental-map", required=True)
    p.add_argument("--example-title", required=True)
    p.add_argument("--example-code", default="")
    p.add_argument("--example-walkthrough", default="")
    p.add_argument("--self-explain", required=True)
    p.add_argument("--practice", default="")
    p.add_argument("--contrastive", default="")

    # status
    sub.add_parser("status", help="Show global study dashboard summary.")

    # search (FTS5)
    p = sub.add_parser("search", help="Full-text search across facts, lessons, chat, and attempts (FTS5).")
    p.add_argument("query", help="Search query text.")
    p.add_argument("--topic", default=None)
    p.add_argument("--concept", default=None)
    p.add_argument("--type", dest="types", action="append", choices=["fact", "lesson", "chat", "attempt"], default=None)
    p.add_argument("--failed-only", action="store_true", help="Restrict results to failed Track B attempts.")
    p.add_argument("--limit", type=int, default=20)

    # prereq-chain (Recursive CTE)
    p = sub.add_parser("prereq-chain", help="Show transitive prerequisite chain and blocked dependents for a concept.")
    p.add_argument("--topic", required=True)
    p.add_argument("--concept", required=True)

    # next-concept (Recursive CTE)
    p = sub.add_parser("next-concept", help="List unseen/mapped concepts whose prerequisites are all satisfied.")
    p.add_argument("--topic", required=True)

    # mcp
    sub.add_parser("mcp", help="Run zero-dependency JSON-RPC 2.0 MCP server over stdio.")

    # serve
    p = sub.add_parser("serve", help="Start the localhost web UI (127.0.0.1 only).")
    p.add_argument("--port", type=int, default=8765)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    db = TutorDB(args.db)
    try:
        cmd = args.command
        if cmd == "init-topic":
            _emit(db.init_topic(args.slug, args.title, mode=args.mode))
        elif cmd == "add-fact":
            fact_id = db.add_fact(args.topic, args.source, args.claim, args.url)
            _emit({"fact_id": fact_id})
        elif cmd == "add-concept":
            _emit(
                db.add_concept(
                    args.topic,
                    args.slug,
                    args.title,
                    prereqs=args.prereq,
                    confusable_group=args.confusable_group,
                    counterintuitive=args.counterintuitive,
                )
            )
        elif cmd == "validate-dag":
            report = validate_dag(db, args.topic)
            _emit({"ok": report.ok, "errors": report.errors, "warnings": report.warnings})
            return 0 if report.ok else 1
        elif cmd == "add-card":
            cid = db.add_card(args.topic, args.concept, args.front, args.back)
            _emit({"card_id": cid})
        elif cmd == "due-cards":
            _emit({"cards": db.due_cards(topic_slug=args.topic, limit=args.limit)})
        elif cmd == "review-card":
            _emit({"card": db.review_card(args.card_id, args.rating)})
        elif cmd == "log-attempt":
            aid = db.log_attempt(
                args.topic,
                args.concept,
                args.track,
                args.prompt,
                args.answer,
                passed=(args.passed == "true"),
                confidence=args.confidence,
                failure_note=args.failure_note,
            )
            concept = db.get_concept(args.topic, args.concept)
            _emit({"attempt_id": aid, "concept": concept})
        elif cmd == "promote-concept":
            report = validate_concept_promotion(db, args.topic, args.concept, args.stage)
            if not report.ok:
                _emit({"ok": False, "errors": report.errors})
                return 1
            updated = db.promote_concept(args.topic, args.concept, args.stage)
            _emit({"ok": True, "concept": updated})
        elif cmd == "add-quiz-item":
            options = json.loads(args.options_json)
            refutations = json.loads(args.refutations_json)
            qid = db.add_quiz_item(
                args.topic,
                args.concept,
                args.question,
                options,
                args.correct_index,
                refutations,
                args.explanation,
                exam_mode=args.exam_mode,
                interleaved_tag=args.interleaved_tag,
            )
            _emit({"quiz_item_id": qid})
        elif cmd == "save-lesson":
            lesson = db.save_lesson(
                topic_slug=args.topic,
                concept_slug=args.concept,
                mental_map=args.mental_map,
                worked_example_title=args.example_title,
                worked_example_code=args.example_code,
                worked_example_walkthrough=args.example_walkthrough,
                self_explain_prompt=args.self_explain,
                practice_prompt=args.practice,
                contrastive_note=args.contrastive,
            )
            _emit({"ok": True, "lesson": lesson})
        elif cmd == "status":
            _emit(db.status_summary())
        elif cmd == "search":
            _emit(
                {
                    "query": args.query,
                    "results": db.search(
                        args.query,
                        topic_slug=args.topic,
                        concept_slug=args.concept,
                        types=args.types,
                        failed_only=args.failed_only,
                        limit=args.limit,
                    ),
                }
            )
        elif cmd == "prereq-chain":
            _emit(
                {
                    "topic_slug": args.topic,
                    "concept_slug": args.concept,
                    "prereq_chain": db.prerequisite_chain(args.topic, args.concept),
                    "blocked_dependents": db.blocked_dependents(args.topic, args.concept),
                }
            )
        elif cmd == "next-concept":
            _emit(
                {
                    "topic_slug": args.topic,
                    "concepts": db.next_unlocked_concepts(args.topic),
                }
            )
        elif cmd == "mcp":
            return serve_stdio(db)
        elif cmd == "serve":
            server = create_server(db, host="127.0.0.1", port=args.port)
            host, port = server.server_address
            print(f"my-ai-teacher UI running at http://{host}:{port} (DB: {db.path})", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
        return 0
    except (KeyError, ValidationError, ValueError, json.JSONDecodeError) as exc:
        _emit({"ok": False, "error": str(exc)})
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
