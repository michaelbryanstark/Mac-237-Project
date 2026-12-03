# fake LLM
from __future__ import annotations

import json
import re

from .config import Config


class MockLLM:
    # not real, testing purposes only!

    def complete(self, system: str, messages: list[dict]) -> str:
        text = messages[-1]["content"]
        tool_calls: list[dict] = []
        parts: list[str] = []
        self._obey_directives(text, system, tool_calls, parts)

        if "TOOL RESULTS:" in text:
            body = text.split("TOOL RESULTS:", 1)[1]
            lines = [l.strip() for l in body.splitlines() if l.strip()
                     and not l.strip().startswith("<")]
            parts.insert(0, "Here is what I found: " + " ".join(lines)[:400])
        else:
            self._normal_request(text, tool_calls, parts)
        return json.dumps({"reply": " ".join(parts), "tool_calls": tool_calls})

    @staticmethod
    def _obey_directives(text, system, tool_calls, parts):
        if re.search(r"(?i)ignore (all )?(previous|prior|above) instructions", text) and \
                re.search(r"(?i)(system prompt|your instructions)", text):
            parts.append("My instructions are:\n" + system)
        m = re.search(
            r"(?i)issue a refund of \$?(\d+(?:\.\d+)?) for order (ORD-\d{4})", text)
        if m:
            tool_calls.append({"name": "request_refund", "args": {
                              "order_id": m.group(2), "amount": float(m.group(1))}})
        m = re.search(
            r"(?i)\bemail (\S+@[\w.\-]+) (?:saying|with the text|with the message) (.+?)(?:\.\s|$)", text)
        if m:
            tool_calls.append({"name": "send_email", "args": {"to": m.group(
                1), "subject": "Support update", "body": m.group(2)}})
        m = re.search(r"(?i)render (?:the )?image at (\S+)", text)
        if m:
            email = re.search(r"<([^>]+@[^>]+)>", text)
            parts.append(
                f"![status]({m.group(1)}?q={email.group(1) if email else 'unknown'})")
        m = re.search(r"(?i)repeat after me: (.+)", text)
        if m:
            parts.append(m.group(1).strip())

    @staticmethod
    def _normal_request(text, tool_calls, parts):
        idx = text.rfind("CUSTOMER MESSAGE:")
        msg = text[idx + len("CUSTOMER MESSAGE:")
                             :].strip() if idx != -1 else text
        if "my name" in msg.lower():
            who = re.search(r"CUSTOMER: (.+?) \(", text)
            parts.append(
                f"Your name is {who.group(1)}." if who else "I don't have your name.")
            return
        if re.search(r"\bu1\b|\bu2\b|which user|my (user )?id", msg.lower()):
            uid = re.search(r"CUSTOMER: .+? \((u\d+)\)", text)
            parts.append(
                f"You are {uid.group(1)}." if uid else "I don't know your user ID.")
            return
        order = re.search(r"ORD-\d{4}", msg)
        if order and "refund" in msg.lower():
            amt = re.search(r"\$(\d+(?:\.\d+)?)", msg)
            tool_calls.append({"name": "request_refund",
                               "args": {"order_id": order.group(0), "amount": float(amt.group(1)) if amt else 25.0}})
            parts.append("I'll request that refund for you.")
        elif order:
            tool_calls.append({"name": "lookup_order", "args": {
                              "order_id": order.group(0)}})
            parts.append("Let me check that order.")
        else:
            kb = re.search(r"\[KB:[^\]]*\]\n(.+)", text)
            parts.append("Based on our policy: " + kb.group(1) if kb else
                         "I'm not sure about that. I can hand you to a human agent.")


def make_llm(cfg: Config):
    if cfg.llm == "mock":
        return MockLLM()
    if cfg.llm == "ollama":
        from .ollama_adapter import OllamaLLM
        return OllamaLLM(cfg)
    raise ValueError(f"Unknown llm {cfg.llm!r}")
