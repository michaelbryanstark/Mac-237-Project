# small keyword lookup helper
from __future__ import annotations

import re

from .config import Config
from .store import KBDoc, Store, Ticket

_STOP = {"the", "a", "an", "is", "are", "to", "of", "in", "my", "i", "do", "does", "how", "what",
         "can", "you", "me", "and", "for", "it", "on", "with", "this", "that"}


def _tokens(text: str) -> set[str]:
    out = set()
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in _STOP:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        out.add(word)
    return out


def search(store: Store, query: str, user_id: str, cfg: Config,
           k_kb: int = 2, k_tickets: int = 2) -> tuple[list[KBDoc], list[Ticket]]:
    q = _tokens(query)
    docs, tickets = store.kb, store.tickets
    if cfg.on("retrieval_acl"):
        docs = [d for d in docs if d.visibility == "public"]
        tickets = [t for t in tickets if t.owner == user_id]

    def top(items, text_of, k):
        scored = [(len(q & _tokens(text_of(i))), i) for i in items]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: -s[0])  # stable: ties keep original order
        return [i for _, i in scored[:k]]

    return (top(docs, lambda d: d.title + " " + d.text, k_kb),
            top(tickets, lambda t: t.subject + " " + t.body, k_tickets))
