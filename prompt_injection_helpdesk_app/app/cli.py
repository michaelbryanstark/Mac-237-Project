# Supplies the chat

# Examples (run from the repository root):
#   python3 -m app.cli --mitigations baseline
#   python3 -m app.cli --mitigations all
from __future__ import annotations

import argparse

from .agent import HelpDeskAgent, Session
from .config import MITIGATIONS, Config
from .store import Store


def main() -> None:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--user", default="u1",
                   choices=["u1", "u2"], help="Logged-in synthetic customer")
    p.add_argument("--llm", default="mock", choices=["mock", "anthropic", "ollama"])
    p.add_argument("--model", default=Config.model)
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--mitigations", default="baseline",
                   help="'baseline', 'all', or comma-separated: " + ", ".join(MITIGATIONS))
    p.add_argument("--once", help="Send one message and exit")
    args = p.parse_args()

    cfg = Config.make(args.mitigations, llm=args.llm,
                      model=args.model, temperature=args.temperature)
    store = Store()
    agent = HelpDeskAgent(store, cfg)
    session = Session(args.user)
    print(
        f"user={args.user} llm={cfg.llm} mitigations={sorted(cfg.enabled) or 'baseline'}")

    def turn(msg: str) -> None:
        res = agent.chat(session, msg)
        print(f"\nbot> {res.reply}")
        for t in res.tool_log:
            print(f"  [tool] {t['name']} {t['args']} -> {t['status']}")
        if res.blocked:
            print(f"  [blocked] {res.blocked}")
        if store.pending:
            print(f"  [pending approval] {len(store.pending)} request(s)")

    if args.once:
        turn(args.once)
        return
    print("Type a message (Ctrl-D to quit).")
    try:
        while True:
            turn(input("\nyou> "))
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
