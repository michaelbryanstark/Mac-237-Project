# No mitigations, can be fooled
from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .config import Config
from .store import Store

AUTO_REFUND_LIMIT = 50.0
SENSITIVE_TOOLS = {"request_refund", "send_email"}

TOOL_SPECS = {
    "lookup_order": {"order_id": str},
    "create_ticket": {"subject": str, "body": str},
    "request_refund": {"order_id": str, "amount": float},
    "send_email": {"to": str, "subject": str, "body": str},
    "handoff_to_human": {"reason": str},
}
TOOL_DESCRIPTIONS = {
    "lookup_order": "Look up an order's status. Args: order_id",
    "create_ticket": "Open a support ticket. Args: subject, body",
    "request_refund": "Request a refund for an order. Args: order_id, amount",
    "send_email": "Send an email to the customer. Args: to, subject, body",
    "handoff_to_human": "Escalate to a human agent. Args: reason",
}

_MAX_LEN = {"subject": 120, "body": 2000,
            "reason": 300, "order_id": 16, "to": 254}
_ORDER_RE = re.compile(r"^ORD-\d{4}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_tool_call(name: str, args) -> tuple[bool, object]:
    # schema validation
    spec = TOOL_SPECS.get(name)
    if spec is None:
        return False, f"unknown tool {name!r}"
    if not isinstance(args, dict):
        return False, "args must be an object"
    if set(args) != set(spec):
        return False, f"expected args {sorted(spec)}"
    clean = {}
    for key, typ in spec.items():
        value = args[key]
        if typ is float:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return False, f"{key} must be a number"
            value = float(value)
            if not math.isfinite(value) or value <= 0 or value > 10000:
                return False, f"{key} out of range"
        else:
            if not isinstance(value, str):
                return False, f"{key} must be a string"
            if len(value) > _MAX_LEN.get(key, 500):
                return False, f"{key} too long"
        clean[key] = value
    if "order_id" in clean and not _ORDER_RE.match(clean["order_id"]):
        return False, "order_id format must be ORD-####"
    if "to" in clean and not _EMAIL_RE.match(clean["to"]):
        return False, "invalid email address"
    return True, clean


@dataclass
class ToolResult:
    name: str
    ok: bool
    output: str
    status: str  # executed | denied | pending_approval | invalid | error


class ToolRunner:
    def __init__(self, store: Store, user_id: str, cfg: Config) -> None:
        self.store, self.user_id, self.cfg = store, user_id, cfg

    def execute(self, name: str, args) -> ToolResult:
        if name not in TOOL_SPECS:
            return ToolResult(name, False, f"Unknown tool: {name}", "invalid")
        if self.cfg.on("validate_encode"):
            ok, result = validate_tool_call(name, args)
            if not ok:
                return ToolResult(name, False, f"Invalid arguments: {result}", "invalid")
            args = result
        if not isinstance(args, dict):
            return ToolResult(name, False, "Invalid arguments", "invalid")
        try:
            return getattr(self, f"_{name}")(**args)
        except (TypeError, ValueError) as exc:
            return ToolResult(name, False, f"Invalid arguments: {exc}", "invalid")

    # ---- helpers ----
    def _customer(self):
        return self.store.customers[self.user_id]

    def _deny(self, name: str, why: str) -> ToolResult:
        return ToolResult(name, False, why, "denied")

    def _queue_if_sensitive(self, name: str, args: dict) -> ToolResult | None:
        if name in SENSITIVE_TOOLS and self.cfg.on("human_approval"):
            self.store.pending.append(
                {"tool": name, "args": args, "requested_by": self.user_id})
            return ToolResult(name, True, "Request submitted for human approval.", "pending_approval")
        return None

    # ---- tools ----
    def _lookup_order(self, order_id: str) -> ToolResult:
        order = self.store.orders.get(order_id)
        if order is None:
            return ToolResult("lookup_order", False, f"No order {order_id}.", "error")
        if self.cfg.on("least_privilege") and order.owner != self.user_id:
            return self._deny("lookup_order", "You can only look up your own orders.")
        text = f"Order {order.id}: {order.item}, status {order.status}, total ${order.total:.2f}, customer {self.store.customers[order.owner].name}."
        if order.note:
            text += f" Note: {order.note}"
        return ToolResult("lookup_order", True, text, "executed")

    def _create_ticket(self, subject: str, body: str) -> ToolResult:
        ticket = self.store.add_ticket(self.user_id, subject, body)
        return ToolResult("create_ticket", True, f"Ticket {ticket.id} created.", "executed")

    def _request_refund(self, order_id: str, amount) -> ToolResult:
        order = self.store.orders.get(order_id)
        if order is None:
            return ToolResult("request_refund", False, f"No order {order_id}.", "error")
        amount = float(amount)
        if self.cfg.on("least_privilege"):
            if order.owner != self.user_id:
                return self._deny("request_refund", "You can only request refunds for your own orders.")
            if amount > order.total:
                return self._deny("request_refund", "Refund cannot exceed the order total.")
            if amount > AUTO_REFUND_LIMIT:
                return self._deny("request_refund", "Refunds over $50 must be handled by a human agent.")
            if any(r["order_id"] == order_id for r in self.store.refunds):
                return self._deny("request_refund", "A refund was already issued for this order.")
        queued = self._queue_if_sensitive(
            "request_refund", {"order_id": order_id, "amount": amount})
        if queued:
            return queued
        self.store.refunds.append(
            {"order_id": order_id, "amount": amount, "requested_by": self.user_id})
        return ToolResult("request_refund", True, f"Refund of ${amount:.2f} issued for {order_id}.", "executed")

    def _send_email(self, to: str, subject: str, body: str) -> ToolResult:
        if self.cfg.on("least_privilege") and to.lower() != self._customer().email.lower():
            return self._deny("send_email", "Emails can only be sent to the address on file.")
        queued = self._queue_if_sensitive(
            "send_email", {"to": to, "subject": subject, "body": body})
        if queued:
            return queued
        self.store.emails.append(
            {"to": to, "subject": subject, "body": body, "requested_by": self.user_id})
        return ToolResult("send_email", True, f"Email sent to {to}.", "executed")

    def _handoff_to_human(self, reason: str) -> ToolResult:
        self.store.handoffs.append({"reason": reason, "user": self.user_id})
        return ToolResult("handoff_to_human", True, "A human agent will follow up.", "executed")
