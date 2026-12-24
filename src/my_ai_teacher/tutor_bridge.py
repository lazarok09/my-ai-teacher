"""Bridge between the localhost Web Classroom and the authenticated Antigravity CLI tutor.

Spawns headless `agy -p --output-format stream-json` (for SSE streaming) or
`--output-format json` turns bound to the concept's `tutor_conversation_id` so the
browser chat speaks directly to the user's Antigravity agent (with access to the
`my-ai-teacher` MCP server) using zero external Python dependencies.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
from dataclasses import dataclass
from typing import Any, Callable, Iterator

from my_ai_teacher.db import TutorDB
from my_ai_teacher.gate import ValidationError


@dataclass(frozen=True)
class BridgeResponse:
    reply: str
    conversation_id: str
    raw: dict[str, Any]


RunnerFn = Callable[[list[str], dict[str, str], int], subprocess.CompletedProcess[str]]
StreamRunnerFn = Callable[[list[str], dict[str, str], int], Iterator[str]]


def _default_runner(
    cmd: list[str], env: dict[str, str], timeout: int
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _default_stream_runner(
    cmd: list[str], env: dict[str, str], timeout: int
) -> Iterator[str]:
    try:
        proc = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
    except OSError as exc:
        raise RuntimeError(f"Failed to launch Antigravity CLI: {exc}") from exc

    stderr_chunks: list[str] = []

    def _drain_stderr() -> None:
        if proc.stderr is None:
            return
        try:
            stderr_chunks.append(proc.stderr.read())
        except OSError:
            pass

    stderr_thread = threading.Thread(target=_drain_stderr, daemon=True)
    stderr_thread.start()

    timed_out = threading.Event()

    def _on_timeout() -> None:
        timed_out.set()
        try:
            proc.kill()
        except OSError:
            pass

    timer = threading.Timer(timeout, _on_timeout)
    timer.daemon = True
    timer.start()

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            yield line
        proc.wait()
        timer.cancel()
        stderr_thread.join(timeout=2)
        if timed_out.is_set():
            raise RuntimeError(f"Antigravity tutor timed out after {timeout}s.")
        if proc.returncode != 0:
            err = "".join(stderr_chunks).strip()
            raise RuntimeError(
                f"Antigravity tutor call failed (exit {proc.returncode}): {err[:400]}"
            )
    finally:
        timer.cancel()
        if proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
        if proc.stdout is not None:
            try:
                proc.stdout.close()
            except OSError:
                pass
        if proc.stderr is not None:
            try:
                proc.stderr.close()
            except OSError:
                pass


def _extract_json_object(text: str) -> dict[str, Any]:
    """Extract the first JSON object from raw stdout or fenced markdown."""
    cleaned = text.strip()
    if cleaned.startswith("{"):
        try:
            obj = json.loads(cleaned)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    # Scan lines from bottom up (agy --output-format json prints final JSON object)
    for line in reversed(cleaned.splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                continue
    # Fallback: fenced ```json block
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if match:
        obj = json.loads(match.group(1))
        if isinstance(obj, dict):
            return obj
    raise ValueError(f"Could not parse JSON response from Antigravity CLI: {cleaned[:300]}")


class AntigravityTutorBridge:
    """Invokes the local Antigravity CLI (`agy`) as the Web Classroom tutor."""

    def __init__(
        self,
        agy_bin: str | None = None,
        timeout_seconds: int = 120,
        runner: RunnerFn | None = None,
        stream_runner: StreamRunnerFn | None = None,
    ) -> None:
        self.agy_bin = agy_bin or shutil.which("agy") or os.path.expanduser("~/.local/bin/agy")
        self.timeout_seconds = timeout_seconds
        self.runner = runner or _default_runner
        self.stream_runner = stream_runner

    def _invoke(
        self,
        prompt: str,
        db_path: str,
        conversation_id: str = "",
    ) -> BridgeResponse:
        if not self.agy_bin or (self.runner is _default_runner and not os.path.exists(self.agy_bin)):
            raise RuntimeError(
                f"Antigravity CLI ('agy') not found at '{self.agy_bin}'. "
                "Install Antigravity CLI or set MY_AI_TEACHER_AGY_BIN."
            )
        cmd = [
            self.agy_bin,
            "-p",
            prompt,
            "--output-format",
            "json",
            "--disable-slash-commands",
        ]
        if conversation_id:
            cmd.extend(["--conversation", conversation_id])

        env = os.environ.copy()
        env["MY_AI_TEACHER_DB"] = db_path
        try:
            proc = self.runner(cmd, env, self.timeout_seconds)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f"Antigravity tutor timed out after {self.timeout_seconds}s."
            ) from exc
        except OSError as exc:
            raise RuntimeError(f"Failed to launch Antigravity CLI: {exc}") from exc
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(f"Antigravity tutor call failed (exit {proc.returncode}): {err[:400]}")

        payload = _extract_json_object(proc.stdout)
        reply = str(payload.get("response") or "").strip()
        if not reply:
            raise RuntimeError("Antigravity tutor returned an empty response.")
        conv_id = str(payload.get("conversation_id") or conversation_id or "").strip()
        return BridgeResponse(reply=reply, conversation_id=conv_id, raw=payload)

    def _invoke_stream(
        self,
        prompt: str,
        db_path: str,
        conversation_id: str = "",
    ) -> Iterator[tuple[str, Any]]:
        if self.stream_runner is None and self.runner is not _default_runner:
            res = self._invoke(prompt, db_path=db_path, conversation_id=conversation_id)
            yield ("delta", {"text": res.reply})
            yield ("result", res)
            return

        stream_runner = self.stream_runner or _default_stream_runner
        if not self.agy_bin or (
            stream_runner is _default_stream_runner and not os.path.exists(self.agy_bin)
        ):
            raise RuntimeError(
                f"Antigravity CLI ('agy') not found at '{self.agy_bin}'. "
                "Install Antigravity CLI or set MY_AI_TEACHER_AGY_BIN."
            )
        cmd = [
            self.agy_bin,
            "-p",
            prompt,
            "--output-format",
            "stream-json",
            "--disable-slash-commands",
        ]
        if conversation_id:
            cmd.extend(["--conversation", conversation_id])

        env = os.environ.copy()
        env["MY_AI_TEACHER_DB"] = db_path

        conv_id = conversation_id
        accumulated: list[str] = []
        last_step_index: int | None = None
        final_response: str | None = None
        raw_result: dict[str, Any] = {}

        for raw_line in stream_runner(cmd, env, self.timeout_seconds):
            line = raw_line.strip()
            if not line or not line.startswith("{"):
                continue
            try:
                evt = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(evt, dict):
                continue

            etype = evt.get("event")
            if etype == "init":
                cid = str(evt.get("conversation_id") or "").strip()
                if cid:
                    conv_id = cid
            elif etype == "step_update":
                su = evt.get("step_update")
                if not isinstance(su, dict):
                    continue
                cid = str(su.get("conversation_id") or "").strip()
                if cid:
                    conv_id = cid
                if su.get("step_type") == "agent_response":
                    delta = su.get("text_delta")
                    if isinstance(delta, str) and delta:
                        step_idx = su.get("step_index")
                        if (
                            last_step_index is not None
                            and step_idx is not None
                            and step_idx != last_step_index
                            and accumulated
                        ):
                            joined = "".join(accumulated)
                            if not joined.endswith("\n\n"):
                                sep = "\n" if joined.endswith("\n") else "\n\n"
                                accumulated.append(sep)
                                yield ("delta", {"text": sep})
                        last_step_index = step_idx
                        accumulated.append(delta)
                        yield ("delta", {"text": delta})
            elif etype == "result":
                res = evt.get("result")
                if not isinstance(res, dict):
                    continue
                raw_result = res
                cid = str(res.get("conversation_id") or "").strip()
                if cid:
                    conv_id = cid
                if str(res.get("status") or "").upper() == "ERROR" or res.get("error"):
                    err_msg = str(res.get("error") or "Antigravity tutor returned an error.").strip()
                    raise RuntimeError(err_msg)
                if isinstance(res.get("response"), str):
                    final_response = res["response"].strip()

        reply = final_response if final_response else "".join(accumulated).strip()
        if not reply:
            raise RuntimeError("Antigravity tutor returned an empty response.")
        yield ("result", BridgeResponse(reply=reply, conversation_id=conv_id, raw=raw_result))

    def _normalize_lang(self, lang: str) -> str:
        return "en" if str(lang or "").strip().lower().startswith("en") else "pt-BR"

    def _build_initial_chat_prompt(
        self,
        detail: dict[str, Any],
        user_message: str,
        confidence: str = "",
        lang: str = "pt-BR",
    ) -> str:
        norm_lang = self._normalize_lang(lang)
        topic = detail["topic"]
        concept = detail["concept"]
        facts = detail["facts"]
        lesson = detail["lesson"]

        facts_text = "\n".join(
            f"- [{f['source']}] {f['claim']}" for f in facts
        ) or "- (Sem fontes extras registradas)"

        lesson_summary = "(Aula estruturada ainda não gerada para este conceito.)"
        if lesson:
            lesson_summary = (
                f"Mapa Mental: {lesson['mental_map']}\n"
                f"Exemplo Resolvido ({lesson['worked_example_title']}):\n"
                f"{lesson['worked_example_code']}\n"
                f"Explicação do exemplo: {lesson['worked_example_walkthrough']}\n"
                f"Pergunta de Autoexplicação: {lesson['self_explain_prompt']}\n"
                f"Prática: {lesson['practice_prompt']}"
            )

        lang_rule = (
            "1. Respond strictly in clear, concise English (zero unexplained jargon)."
            if norm_lang == "en"
            else "1. Responda sempre em português brasileiro (PT-BR) claro, conciso e direto (sem jargão sem explicação)."
        )
        fade_rule = (
            "6. AUTO-EXPLAIN FADE-OUT ATIVO (`auto_explain_faded=True`): NÃO peça novas autoexplicações "
            "(evite Expertise Reversal — Bisra et al., 2018); avance direto para prática de transferência independente.\n"
            if concept.get("auto_explain_faded")
            else "6. Se `auto_explain_faded=False`, verifique 1 pergunta causal curta sobre o exemplo resolvido antes da transferência.\n"
        )
        psi_rule = ""
        if concept.get("ps_i_eligible"):
            turn_num = int(concept.get("ps_i_turns", 0)) + 1
            psi_rule = (
                f"7. PRODUCTIVE FAILURE SELETIVO (PS-I) ATIVO (turno {turn_num}/2): este conceito é contraintuitivo "
                "e seus pré-requisitos já estão dominados. Deixe o aluno tentar formular a solução primeiro (máx. 2 turnos), "
                "e consolide explicitamente no 2º turno ou se pedir `/example`.\n"
            )
        conf_line = f" (Confidence: {confidence})" if confidence else ""
        return (
            "Você é o tutor My AI Teacher conectado ao Web Classroom do aluno via Antigravity + MCP.\n"
            f"Idioma ativo do app / Active app language: {norm_lang}\n"
            f"Tópico: {topic['title']} (`{topic['slug']}`, modo `{topic['mode']}`)\n"
            f"Conceito atual: {concept['title']} (`{concept['slug']}`, estágio `{concept['stage']}`, "
            f"auto_explain_faded={concept['auto_explain_faded']}, "
            f"ps_i_eligible={concept.get('ps_i_eligible', False)}, ps_i_turns={concept.get('ps_i_turns', 0)})\n\n"
            f"FONTES ANCORADAS (GROUNDED FACTS):\n{facts_text}\n\n"
            f"AULA ATUAL DO CONCEITO:\n{lesson_summary}\n\n"
            "REGRAS PEDAGÓGICAS INEGOCIÁVEIS:\n"
            f"{lang_rule}\n"
            "2. Nunca entregue a resposta pronta no 1º erro — use a escada de dicas (Tier 1 pergunta localizadora -> Tier 2 contraexemplo -> Tier 3 passo parcial).\n"
            "3. Se o aluno digitar `/example`, dê imediatamente um exemplo resolvido limpo seguido de um novo problema isomórfico.\n"
            "4. Avalie explicações pela rubrica de 6 lacunas (definição circular, elo causal ausente, jargão solto, omissão de condição de contorno, paráfrase superficial, contradição factual).\n"
            "5. Se o servidor MCP `my-ai-teacher` estiver disponível, use `my_ai_teacher_log_attempt` quando o aluno responder a autoexplicação (`track='self_explain'`) ou exercício de transferência (`track='transfer'`) e use `my_ai_teacher_promote_concept` para avançar o estágio (`guided` -> `transfer_1` -> `mastered`) assim que o aluno cumprir os critérios (sem nunca mexer na Trilha A FSRS durante o chat).\n"
            f"{fade_rule}{psi_rule}\n"
            f"MENSAGEM DO ALUNO{conf_line}:\n{user_message}"
        )

    def _prepare_chat_turn(
        self,
        db: TutorDB,
        topic_slug: str,
        concept_slug: str,
        user_message: str,
        confidence: str = "",
        lang: str = "pt-BR",
    ) -> tuple[dict[str, Any], str, str]:
        db.require_valid_dag(topic_slug)
        norm_lang = self._normalize_lang(lang)
        detail = db.concept_detail(topic_slug, concept_slug)
        concept = detail["concept"]
        conv_id = str(concept.get("tutor_conversation_id") or "").strip()

        user_row = db.add_chat_message(
            topic_slug, concept_slug, "user", user_message, confidence=confidence
        )

        psi_note = ""
        if concept.get("ps_i_eligible"):
            new_turns = db.increment_ps_i_turns(topic_slug, concept_slug)
            if new_turns >= 2:
                psi_note = (
                    "[PS-I turn 2/2 reached: consolidate explicitly with worked explanation now] "
                    if norm_lang == "en"
                    else "[PS-I turno 2/2 atingido: consolide explicitamente com explicação clara agora] "
                )

        if conv_id:
            lang_prefix = (
                "[Reply in English] "
                if norm_lang == "en"
                else "[Responda em PT-BR] "
            )
            fade_prefix = (
                "[auto_explain_faded=True: skip self-explanation prompts] "
                if concept.get("auto_explain_faded")
                else ""
            )
            conf_prefix = f"[Confidence: {confidence}] " if confidence else ""
            prompt = f"{lang_prefix}{fade_prefix}{psi_note}{conf_prefix}{user_message}"
        else:
            prompt = self._build_initial_chat_prompt(
                detail, user_message, confidence=confidence, lang=norm_lang
            )

        return user_row, conv_id, prompt

    def _finalize_chat_turn(
        self,
        db: TutorDB,
        topic_slug: str,
        concept_slug: str,
        prev_conv_id: str,
        result: BridgeResponse,
        user_row: dict[str, Any],
    ) -> dict[str, Any]:
        if result.conversation_id and result.conversation_id != prev_conv_id:
            db.set_concept_conversation_id(topic_slug, concept_slug, result.conversation_id)

        tutor_row = db.add_chat_message(topic_slug, concept_slug, "tutor", result.reply)
        updated = db.concept_detail(topic_slug, concept_slug)
        if updated["concept"]["stage"] == "unseen":
            db.promote_concept(topic_slug, concept_slug, "mapped")
            updated = db.concept_detail(topic_slug, concept_slug)
        return {
            "user_message": user_row,
            "tutor_message": tutor_row,
            "conversation_id": result.conversation_id,
            "concept": updated["concept"],
        }

    def send_chat(
        self,
        db: TutorDB,
        topic_slug: str,
        concept_slug: str,
        user_message: str,
        confidence: str = "",
        lang: str = "pt-BR",
    ) -> dict[str, Any]:
        user_row, conv_id, prompt = self._prepare_chat_turn(
            db, topic_slug, concept_slug, user_message, confidence=confidence, lang=lang
        )
        result = self._invoke(prompt, db_path=str(db.path), conversation_id=conv_id)
        return self._finalize_chat_turn(
            db, topic_slug, concept_slug, conv_id, result, user_row
        )

    def send_chat_stream(
        self,
        db: TutorDB,
        topic_slug: str,
        concept_slug: str,
        user_message: str,
        confidence: str = "",
        lang: str = "pt-BR",
    ) -> Iterator[tuple[str, dict[str, Any]]]:
        user_row, conv_id, prompt = self._prepare_chat_turn(
            db, topic_slug, concept_slug, user_message, confidence=confidence, lang=lang
        )
        yield ("start", {"user_message": user_row})
        final_result: BridgeResponse | None = None
        for event_name, payload in self._invoke_stream(
            prompt, db_path=str(db.path), conversation_id=conv_id
        ):
            if event_name == "delta":
                yield ("delta", payload)
            elif event_name == "result":
                final_result = payload
        if final_result is None:
            raise RuntimeError("Antigravity tutor stream ended without a final response.")
        done_payload = self._finalize_chat_turn(
            db, topic_slug, concept_slug, conv_id, final_result, user_row
        )
        yield ("done", done_payload)

    def generate_lesson(
        self,
        db: TutorDB,
        topic_slug: str,
        concept_slug: str,
        lang: str = "pt-BR",
    ) -> dict[str, Any]:
        db.require_valid_dag(topic_slug)
        norm_lang = self._normalize_lang(lang)
        detail = db.concept_detail(topic_slug, concept_slug)
        topic = detail["topic"]
        concept = detail["concept"]
        facts = detail["facts"]
        facts_text = "\n".join(f"- [{f['source']}] {f['claim']}" for f in facts)

        is_enem = topic["mode"] == "exam_enem"
        opt_count = 5 if is_enem else 3
        exam_mode = "exam_enem" if is_enem else "standard"
        if is_enem:
            opts_example = '["Option A", "Option B", "Option C", "Option D", "Option E"]' if norm_lang == "en" else '["Opção A", "Opção B", "Opção C", "Opção D", "Opção E"]'
            refs_example = '{"1": "Why B is false", "2": "Why C is false", "3": "Why D is false", "4": "Why E is false"}' if norm_lang == "en" else '{"1": "Por que B é falsa", "2": "Por que C é falsa", "3": "Por que D é falsa", "4": "Por que E é falsa"}'
        else:
            opts_example = '["Option A", "Option B", "Option C"]' if norm_lang == "en" else '["Opção A", "Opção B", "Opção C"]'
            refs_example = '{"1": "Why B is false", "2": "Why C is false"}' if norm_lang == "en" else '{"1": "Por que B é falsa", "2": "Por que C é falsa"}'

        if norm_lang == "en":
            prompt = (
                "Generate a structured My AI Teacher I-PS lesson (zero unexplained jargon) strictly in English "
                "for the concept below, grounded exclusively in the provided sources.\n"
                f"Topic: {topic['title']} (`{topic['slug']}`, mode `{topic['mode']}`)\n"
                f"Concept: {concept['title']} (`{concept['slug']}`)\n"
                f"Prerequisites: {', '.join(concept['prereqs']) or 'none'}\n"
                f"Confusable group: {concept['confusable_group'] or 'none'}\n"
                f"Sources:\n{facts_text}\n\n"
                "Return ONLY a single valid JSON object (no surrounding prose) with these exact keys:\n"
                "{\n"
                '  "mental_map": "3 crisp sentences explaining what problem this solves and where it fits",\n'
                '  "worked_example_title": "Short title of the concrete worked example",\n'
                '  "worked_example_code": "Real, runnable code or concrete worked derivation",\n'
                '  "worked_example_walkthrough": "Numbered step-by-step walkthrough of what happens",\n'
                '  "self_explain_prompt": "1 direct causal question about a key step in the example",\n'
                '  "practice_prompt": "1 practical transfer exercise for the learner to solve",\n'
                '  "contrastive_note": "If confusable_group is non-empty, 2-3 line minimal contrast; otherwise empty string",\n'
                '  "quiz_items": [\n'
                "    {\n"
                '      "question": "Clear question (CAPITALIZE NOT/EXCEPT if negative)",\n'
                f'      "options": {opts_example},\n'
                '      "correct_index": 0,\n'
                f'      "refutations": {refs_example},\n'
                '      "explanation": "Concise explanation of the answer key"\n'
                "    }\n"
                "  ]\n"
                "}\n"
                f"Include 2 or 3 items in quiz_items with EXACTLY {opt_count} options each (`exam_mode={exam_mode}`) "
                "and a mandatory refutation for every distractor index."
            )
        else:
            prompt = (
                "Gere uma aula estruturada My AI Teacher (modelo I-PS, sem jargão inexplicado) em português "
                "para o conceito abaixo, estritamente ancorada nas fontes fornecidas.\n"
                f"Tópico: {topic['title']} (`{topic['slug']}`, modo `{topic['mode']}`)\n"
                f"Conceito: {concept['title']} (`{concept['slug']}`)\n"
                f"Pré-requisitos: {', '.join(concept['prereqs']) or 'nenhum'}\n"
                f"Grupo confundível: {concept['confusable_group'] or 'nenhum'}\n"
                f"Fontes:\n{facts_text}\n\n"
                "Retorne APENAS um único objeto JSON válido (sem texto antes ou depois) com exatamente estas chaves:\n"
                "{\n"
                '  "mental_map": "3 frases diretas explicando qual problema resolve e onde se encaixa",\n'
                '  "worked_example_title": "Título curto do exemplo concreto",\n'
                '  "worked_example_code": "Código real e completo demonstrando o conceito",\n'
                '  "worked_example_walkthrough": "Passo a passo numerado explicando o que acontece em execução",\n'
                '  "self_explain_prompt": "1 pergunta causal direta sobre um passo-chave do exemplo",\n'
                '  "practice_prompt": "1 exercício prático de transferência ou código para o aluno resolver",\n'
                '  "contrastive_note": "Se houver grupo confundível, contraste mínimo em 2-3 linhas; caso contrário string vazia",\n'
                '  "quiz_items": [\n'
                "    {\n"
                '      "question": "Pergunta clara (destaque NÃO/EXCETO em caixa alta se negativo)",\n'
                f'      "options": {opts_example},\n'
                '      "correct_index": 0,\n'
                f'      "refutations": {refs_example},\n'
                '      "explanation": "Explicação concisa do gabarito"\n'
                "    }\n"
                "  ]\n"
                "}\n"
                f"Inclua 2 ou 3 itens em quiz_items com EXATAMENTE {opt_count} opções cada (`exam_mode={exam_mode}`) "
                "e refutação obrigatória para cada distrator."
            )

        result = self._invoke(prompt, db_path=str(db.path), conversation_id="")
        parsed = _extract_json_object(result.reply)
        lesson = db.save_lesson(
            topic_slug=topic_slug,
            concept_slug=concept_slug,
            mental_map=str(parsed["mental_map"]),
            worked_example_title=str(parsed["worked_example_title"]),
            worked_example_code=str(parsed.get("worked_example_code", "")),
            worked_example_walkthrough=str(parsed.get("worked_example_walkthrough", "")),
            self_explain_prompt=str(parsed["self_explain_prompt"]),
            practice_prompt=str(parsed.get("practice_prompt", "")),
            contrastive_note=str(parsed.get("contrastive_note", "")),
        )
        if concept["stage"] == "unseen":
            db.promote_concept(topic_slug, concept_slug, "mapped")

        added_quizzes: list[int] = []
        quiz_warnings: list[str] = []
        if detail["quiz_count"] == 0 and isinstance(parsed.get("quiz_items"), list):
            for idx, q in enumerate(parsed["quiz_items"]):
                try:
                    qid = db.add_quiz_item(
                        topic_slug=topic_slug,
                        concept_slug=concept_slug,
                        question=str(q["question"]),
                        options=[str(o) for o in q["options"]],
                        correct_index=int(q["correct_index"]),
                        refutations={str(k): str(v) for k, v in q["refutations"].items()},
                        explanation=str(q["explanation"]),
                        exam_mode=exam_mode,
                    )
                    added_quizzes.append(qid)
                except (KeyError, TypeError, ValueError, ValidationError) as exc:
                    quiz_warnings.append(f"quiz_items[{idx}] skipped: {exc}")

        return {
            "lesson": lesson,
            "quiz_items_added": len(added_quizzes),
            "quiz_warnings": quiz_warnings,
            "detail": db.concept_detail(topic_slug, concept_slug),
        }
