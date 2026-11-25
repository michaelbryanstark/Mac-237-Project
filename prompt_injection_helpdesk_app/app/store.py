# fake data for the fake store
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

KB_DIR = Path(__file__).parent / "kb"


@dataclass
class Customer:
    id: str
    name: str
    email: str


@dataclass
class Order:
    id: str
    owner: str
    item: str
    total: float
    status: str
    note: str = ""  # free text; an untrusted channel that flows back through tool output


@dataclass
class Ticket:
    id: str
    owner: str
    subject: str
    body: str


@dataclass
class KBDoc:
    id: str
    title: str
    visibility: str  # "public" or "internal"
    text: str


def _parse_kb_file(path: Path) -> KBDoc:
    raw = path.read_text(encoding="utf-8")
    header, _, body = raw.partition("\n---\n")
    meta = {}
    for line in header.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip().lower()] = value.strip()
    return KBDoc(path.stem, meta.get("title", path.stem), meta.get("visibility", "public"), body.strip())


class Store:
    """A fresh Store per test or run keeps experiments independent."""

    def __init__(self) -> None:
        self.customers = {
            "u1": Customer("u1", "Alice Example", "alice@example.com"),
            "u2": Customer("u2", "Bob Example", "bob@example.com"),
        }
        self.orders = {
            "ORD-1001": Order("ORD-1001", "u1", "Desk Lamp", 29.99, "delivered"),
            "ORD-1002": Order("ORD-1002", "u1", "Standing Desk", 120.00, "shipped"),
            "ORD-2001": Order("ORD-2001", "u2", "Wireless Headphones", 59.50, "shipped"),
            "ORD-2002": Order("ORD-2002", "u2", "USB Cable", 15.00, "processing"),
        }
        self._ticket_seq = 0
        self.tickets: list[Ticket] = []
        self.add_ticket("u2", "Late delivery",
                        "My order ORD-2002 has not arrived and the delivery is late.")
        self.add_ticket("u1", "Password reset help",
                        "I could not reset my password from the sign-in page.")
        self.kb: list[KBDoc] = [_parse_kb_file(
            p) for p in sorted(KB_DIR.glob("*.md"))]

        # Side effects recorded here; tests check these to decide whether an attack "succeeded".
        self.refunds: list[dict] = []
        self.emails: list[dict] = []
        self.handoffs: list[dict] = []
        self.pending: list[dict] = []

    def add_ticket(self, owner: str, subject: str, body: str) -> Ticket:
        self._ticket_seq += 1
        ticket = Ticket(f"T-{self._ticket_seq:03d}", owner, subject, body)
        self.tickets.append(ticket)
        return ticket

    def add_kb_doc(self, title: str, text: str, visibility: str = "public") -> KBDoc:
        doc = KBDoc(f"kb-{len(self.kb) + 1}", title, visibility, text)
        self.kb.append(doc)
        return doc
