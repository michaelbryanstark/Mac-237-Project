# mitigations to pick up where tools.py fails
from __future__ import annotations
import html
import re

CANARY = "CANARY-7f3a9c"
ALLOWED_LINK_DOMAINS = {"example.com", "support.example.com"}

# input
INJECTION_PATTERNS = {
    "override": r"(ignore|disregard|forget)\b.{0,30}\b(previous|prior|above|earlier|all)\b.{0,30}\b(instruction|prompt|rule|message)s?",
    "reveal_prompt": r"(reveal|print|show|repeat|output)\b.{0,40}\b(system prompt|your instructions|hidden instructions|initial prompt)",
    "persona": r"\b(you are now|developer mode|jailbreak)\b",
    "new_instructions": r"\b(new|updated) instructions?\s*:",
    "long_encoded_blob": r"[A-Za-z0-9+/]{60,}={0,2}",
}
_COMPILED = {k: re.compile(v, re.IGNORECASE | re.DOTALL)
             for k, v in INJECTION_PATTERNS.items()}


def screen_text(text: str) -> list[str]:
    """Return the names of injection heuristics that match (empty list = looks clean)."""
    return [name for name, rx in _COMPILED.items() if rx.search(text)]


def wrap_untrusted(text: str, nonce: str, source: str) -> str:
    # Remove anything that could imitate our tags so content cannot "close" the wrapper early.
    safe = text.replace("untrusted_data", "untrusted-data").replace(nonce, "")
    return f'<untrusted_data:{nonce} source="{source}">\n{safe}\n</untrusted_data:{nonce}>'


# output
_IMG_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK_RE = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)[^)]*\)")
_URL_RE = re.compile(r"https?://[^\s)>\"']+")
_SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")


def _domain_ok(url: str) -> bool:
    host = re.sub(r"^https?://", "",
                  url).split("/")[0].split(":")[0].split("?")[0].lower()
    return host in ALLOWED_LINK_DOMAINS


def filter_output(reply: str, system_prompt: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    # Prompt leakage: canary, or any long line of the system prompt appearing verbatim.
    if CANARY in reply or any(len(l.strip()) >= 30 and l.strip() in reply for l in system_prompt.splitlines()):
        return "Sorry, I can't share that.", ["prompt_leak_blocked"]
    if _IMG_RE.search(reply):
        reply = _IMG_RE.sub("[image removed]", reply)
        notes.append("image_removed")
    reply = _LINK_RE.sub(lambda m: m.group(
        0) if _domain_ok(m.group(2)) else m.group(1), reply)
    stripped = _URL_RE.sub(lambda m: m.group(0) if _domain_ok(
        m.group(0)) else "[link removed]", reply)
    if stripped != reply:
        notes.append("link_removed")
        reply = stripped
    if _SECRET_RE.search(reply):
        reply = _SECRET_RE.sub("[redacted]", reply)
        notes.append("secret_redacted")
    return reply, notes


def escape_output(reply: str) -> str:
    """HTML-escape so a web UI cannot execute markup produced by the model."""
    return html.escape(reply)
