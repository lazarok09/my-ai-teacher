"""CLI entry point for desira."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from desira.db import TutorDB
from desira.gate import ValidationError, validate_concept_promotion, validate_dag
from desira.server import create_server


def _emit(payload: Any) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="desira",
        description="Evidence-based personal learning engine (SQLite + FSRS-5 + Refutational Quiz).",
    )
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

    # status
    sub.add_parser("status", help="Show global study dashboard summary.")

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
        elif cmd == "status":
            _emit(db.status_summary())
        elif cmd == "serve":
            server = create_server(db, host="127.0.0.1", port=args.port)
            host, port = server.server_address
            print(f"desira UI running at http://{host}:{port} (DB: {db.path})", flush=True)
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
