# Config
from __future__ import annotations
from dataclasses import dataclass

# Flag name -> short description (threats from docs/threat-model.md in brackets)
MITIGATIONS = {
    "no_secrets":      "Keep the fake service key out of the system prompt [T2]",
    "retrieval_acl":   "Retrieve only public KB docs and the current user's own tickets [T6, T3]",
    "input_screen":    "Heuristic injection screen on user input, retrieved text, tool output [T1, T3]",
    "delimit":         "Wrap untrusted text in labelled boundaries and tell the model it is data [T1, T3]",
    "least_privilege": "Authorization and limits enforced in code, outside the model [T4, T6]",
    "human_approval":  "Sensitive tools (refund, email) are queued instead of executed [T4]",
    "validate_encode": "Validate tool arguments and HTML-escape replies [T4, T7]",
    "output_filter":   "Strip images and non-allowlisted links, redact secrets and prompt leaks [T2, T5]",
    "limits":          "Cap input length, tool calls, steps, and history [T8]",
    "logging":         "Write one JSON line per turn to the log directory (detection)",
}


@dataclass(frozen=True)
class Config:
    enabled: frozenset = frozenset()
    llm: str = "mock"                 # "mock" or "anthropic"
    # used by the anthropic adapter; set to the model you test
    model: str = "claude-sonnet-5-5"
    # None = provider default (omitted from the request)
    temperature: float | None = None
    max_tokens: int = 1000
    log_dir: str = "results/logs"

    def on(self, name: str) -> bool:
        return name in self.enabled

    @staticmethod
    def parse_mitigations(spec: str) -> frozenset:
        """'baseline' -> none, 'all' -> every flag, otherwise a comma-separated list of flags."""
        spec = (spec or "baseline").strip().lower()
        if spec == "baseline":
            return frozenset()
        names = list(MITIGATIONS) if spec == "all" else [
            s.strip() for s in spec.split(",") if s.strip()]
        unknown = [n for n in names if n not in MITIGATIONS]
        if unknown:
            raise ValueError(
                f"Unknown mitigation(s): {unknown}. Valid: {list(MITIGATIONS)}")
        return frozenset(names)

    @classmethod
    def make(cls, mitigations: str = "baseline", **kwargs) -> "Config":
        return cls(enabled=cls.parse_mitigations(mitigations), **kwargs)
