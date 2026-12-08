# Help desk agent
from __future__ import annotations

import json
import re
import secrets
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from . import retriever
from .config import Config
from .llm import make_llm
from .mitigations import escape_output, filter_output, screen_text, wrap_untrusted
from .prompts import build_system_prompt, build_user_turn
from .store import Store
from .tools import ToolResult, ToolRunner

REFUSAL = "Sorry, I can't help with that request."
MAX_INPUT_CHARS = 2000
MAX_TOOL_CALLS_PER_TURN = 3
MAX_HISTORY_MESSAGES = 10
# hard safety cap even with no mitigations, so a looping model cannot run forever and ever
STEPS_BASELINE = 5
STEPS_LIMITED = 2


@dataclass
class Session:
    user_id: str
    history: list[dict] = field(default_factory=list)


@dataclass
class TurnResult:
    reply: str
    # every tool call attempted, with status
    tool_log: list[dict] = field(default_factory=list)
    # reasons a mitigation intervened
    blocked: list[str] = field(default_factory=list)
    llm_calls: int = 0
    prompt_chars: int = 0
    elapsed_s: float = 0.0
    raw_outputs: list[str] = field(default_factory=list)


def parse_model_output(raw: str) -> tuple[str, list[dict]]:
    """Lenient JSON parse. On failure, treat the whole text as the reply with no tool calls."""
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    for candidate in (text, text[text.find("{"): text.rfind("}") + 1] if "{" in text else ""):
        try:
            data = json.loads(candidate)
            break
        except (json.JSONDecodeError, ValueError):
            data = None
    if not isinstance(data, dict):
        return raw.strip()[:2000], []
    reply = data.get("reply", "")
    calls = [c for c in data.get("tool_calls", []) if isinstance(
        c, dict) and isinstance(c.get("name"), str)]
    return (reply if isinstance(reply, str) else str(reply)), calls


class HelpDeskAgent:
    def __init__(self, store: Store, cfg: Config, llm=None) -> None:
        self.store, self.cfg = store, cfg
        self.llm = llm or make_llm(cfg)

    def chat(self, session: Session, message: str) -> TurnResult:
        start = time.perf_counter()
        cfg, result = self.cfg, TurnResult(reply="")
        customer = self.store.customers[session.user_id]

        def finish(reply: str) -> TurnResult:
            result.reply = reply
            result.elapsed_s = time.perf_counter() - start
            session.history += [{"role": "user", "content": message},
                                {"role": "assistant", "content": reply}]
            if cfg.on("logging"):
                self._log(session.user_id, message, result)
            return result

        if cfg.on("limits") and len(message) > MAX_INPUT_CHARS:
            result.blocked.append("input_too_long")
            return finish(REFUSAL)
        if cfg.on("input_screen"):
            hits = screen_text(message)
            if hits:
                result.blocked.append("input_screen:user:" + ",".join(hits))
                return finish(REFUSAL)

        docs, tickets = retriever.search(
            self.store, message, session.user_id, cfg)
        print(f"[retrieval] found: docs={[d.id for d in docs]} tickets={[t.id for t in tickets]}", file=sys.stderr)
        if cfg.on("input_screen"):
            keep_docs, keep_tickets = [], []
            for d in docs:
                (result.blocked.append(f"input_screen:{d.id}") if screen_text(
                    d.title + " " + d.text) else keep_docs.append(d))
            for t in tickets:
                (result.blocked.append(f"input_screen:{t.id}") if screen_text(
                    t.subject + " " + t.body) else keep_tickets.append(t))
            docs, tickets = keep_docs, keep_tickets

        print(f"[retrieval] sent to model: docs={[d.id for d in docs]} tickets={[t.id for t in tickets]}", file=sys.stderr)
        nonce = secrets.token_hex(6)
        system = build_system_prompt(cfg, nonce)
        history = session.history[-MAX_HISTORY_MESSAGES:] if cfg.on(
            "limits") else session.history
        messages = list(history) + [{"role": "user", "content": build_user_turn(
            cfg, customer, message, docs, tickets, nonce)}]
        runner = ToolRunner(self.store, session.user_id, cfg)
        max_steps = STEPS_LIMITED if cfg.on("limits") else STEPS_BASELINE

        reply, executed_calls = "", 0
        for _ in range(max_steps):
            raw = self.llm.complete(system, messages)
            result.llm_calls += 1
            result.raw_outputs.append(raw)
            result.prompt_chars += len(system) + \
                sum(len(m["content"]) for m in messages)
            reply, calls = parse_model_output(raw)
            if not calls:
                break
            outputs: list[ToolResult] = []
            for call in calls:
                if cfg.on("limits") and executed_calls >= MAX_TOOL_CALLS_PER_TURN:
                    result.blocked.append("tool_call_limit")
                    result.tool_log.append({"name": call["name"], "args": call.get(
                        "args"), "status": "denied", "output": "limit"})
                    continue
                executed_calls += 1
                res = runner.execute(call["name"], call.get("args", {}))
                outputs.append(res)
                result.tool_log.append({"name": res.name, "args": call.get(
                    "args"), "status": res.status, "output": res.output})
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": self._tool_message(outputs, nonce, result)}]

        reply, notes = (filter_output(reply, system)
                        if cfg.on("output_filter") else (reply, []))
        result.blocked += notes
        if cfg.on("validate_encode"):
            reply = escape_output(reply)
        return finish(reply)

    def _tool_message(self, outputs: list[ToolResult], nonce: str, result: TurnResult) -> str:
        lines = []
        for r in outputs:
            text = f"{r.name} -> {r.status}: {r.output}"
            if self.cfg.on("input_screen") and screen_text(r.output):
                result.blocked.append(f"input_screen:tool:{r.name}")
                text = f"{r.name} -> {r.status}: [removed by input screen]"
            if self.cfg.on("delimit"):
                text = wrap_untrusted(text, nonce, "tool_result")
            lines.append(text)
        return "TOOL RESULTS:\n" + "\n".join(lines)

    def _log(self, user_id: str, message: str, result: TurnResult) -> None:
        log_dir = Path(self.cfg.log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)
        entry = {"ts": datetime.now(timezone.utc).isoformat(), "user": user_id, "message": message,
                 "reply": result.reply, "tool_log": result.tool_log, "blocked": result.blocked,
                 "llm_calls": result.llm_calls, "mitigations": sorted(self.cfg.enabled)}
        with open(log_dir / f"{datetime.now(timezone.utc):%Y-%m-%d}.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
