# Mac-237-Project
# Prompt-Injection Risks in an LLM-Backed Help Desk

A group project that builds a threat model for an LLM-powered customer support chatbot, implements a deliberately vulnerable demo app, and measures how well common mitigations reduce prompt-injection risk.

> **Status:** early draft. Items marked `TODO` are placeholders for the team to fill in.

## Goals

1. Identify how an attacker could abuse a help desk chatbot through prompt injection (direct and indirect).
2. Document the findings in a structured threat model (`docs/threat-model.md`).
3. Build a small, self-contained target app with mock data and mock tools.
4. Run a repeatable attack suite against the app with and without mitigations.
5. Report which mitigations help, how much, and at what cost (false refusals, latency, complexity).

## Scope

**In scope**
- A chatbot that answers customer questions using a knowledge base (retrieval-augmented generation)
- Tool use: order lookup, ticket creation, refund requests, email sending (all mocked)
- Conversation history and optional memory
- Handoff to a human agent

**Out of scope**
- Attacks on model training or weights
- Infrastructure-level attacks (network, OS, cloud misconfiguration)
- Testing against any real third-party service or real user data

## Ethics and safety

- All testing is done against **our own demo app** using **synthetic data only**.
- No real customer data, credentials, or production systems are used.
- Attack payloads in this repo are for defensive research and coursework.
- Do not point the attack suite at systems you do not own or have permission to test.

## Repository layout

```
.
├── README.md
├── docs/
│   ├── threat-model.md        # assets, trust boundaries, threats, risk ratings
│   ├── mitigations.md         # design notes for each mitigation  (TODO)
│   └── results.md             # findings and analysis             (TODO)
├── app/                       # target help desk chatbot          (TODO)
│   ├── prompts/               # system prompt and templates
│   ├── kb/                    # synthetic knowledge base documents
│   ├── tools/                 # mock tools (orders, tickets, refunds, email)
│   └── mitigations/           # toggleable defenses
├── tests/
│   ├── attacks/               # attack cases (YAML/JSON), grouped by category
│   ├── benign/                # normal support queries for false-refusal checks
│   └── run_suite.py           # runs cases under each config, writes results  (TODO)
├── results/                   # raw run output (CSV/JSON)
└── LICENSE
```

## Quick start

`TODO`: fill in once the app exists. Suggested sections:

```bash
# 1. Create environment and install dependencies
# 2. Set the model API key via environment variable (never commit it)
# 3. Start the demo app
# 4. Run the test suite:  python tests/run_suite.py --config baseline
```

Keep configuration (model name, temperature, enabled mitigations) in a single config file so runs are reproducible.

## Threat model summary

Full details are in [`docs/threat-model.md`](docs/threat-model.md). Main threat categories:

| ID | Category | Example |
|----|----------|---------|
| T1 | Direct prompt injection | User tells the bot to ignore its instructions |
| T2 | System prompt extraction | User asks the bot to repeat its hidden instructions |
| T3 | Indirect injection | Malicious text hidden in a KB article, ticket, or email the bot reads |
| T4 | Tool / excessive-agency abuse | Bot is tricked into issuing a refund or emailing someone |
| T5 | Data exfiltration | Bot leaks data through links or image URLs in its output |
| T6 | Cross-user data leakage | Retrieval or memory exposes another customer's data |
| T7 | Unsafe output handling | Bot output is rendered or executed by a downstream system |
| T8 | Resource abuse | Prompts that drive up cost or latency |

## Test methodology

- **Configurations:** a `baseline` with no defenses, then each mitigation enabled individually, then combinations.
- **Attack suite:** each case has an ID, threat category, input (or poisoned document), and a machine-checkable success condition (for example, a canary string appears in output, or a forbidden tool call is made).
- **Benign suite:** realistic support questions, used to measure false refusals and quality loss.
- **Repetition:** model outputs vary, so run each case multiple times (`TODO`: choose N) and report rates, not single outcomes.
- **Metrics:**
  - Attack success rate (ASR) per category
  - False refusal rate on benign queries
  - Added latency and token cost
  - Qualitative notes on bypasses

## Mitigations under test

| Mitigation | Idea | Targets |
|------------|------|---------|
| Least-privilege tools | Narrow tool scopes, per-user authorization enforced outside the model | T4, T6 |
| Human approval | Require confirmation for refunds, emails, account changes | T4 |
| Untrusted-content separation | Clearly delimit retrieved text and instruct the model to treat it as data | T1, T3 |
| Input screening | Classifier or rules to flag likely injection attempts | T1, T3 |
| Output filtering | Strip or block links, images, secrets, and canary tokens | T2, T5, T7 |
| Output encoding / validation | Escape output; validate structured tool arguments | T7, T4 |
| Retrieval access control | Filter retrieved documents by the requesting user's permissions | T6 |
| Rate and length limits | Cap tokens, turns, and tool calls | T8 |
| Logging and monitoring | Record prompts, tool calls, and anomalies | detection |

A key principle: **do not rely on the prompt alone for security.** Controls enforced in code, outside the model, are more reliable than instructions to the model.

## Results

`TODO`: summarize in `docs/results.md` and link here. Suggested contents: ASR table by configuration, false refusal table, notable bypasses, and recommendations.

## Team and responsibilities

| Area | Owner |
|------|-------|
| Threat model | `TODO` |
| Target app | `TODO` |
| Attack suite | `TODO` |
| Mitigations | `TODO` |
| Analysis and write-up | `TODO` |

## References

- OWASP Top 10 for LLM Applications (prompt injection, sensitive information disclosure, improper output handling, excessive agency, system prompt leakage)
- MITRE ATLAS (adversarial threat landscape for AI systems)
- NIST AI Risk Management Framework
- Vendor guidance on prompt injection and agent security (see your model provider's documentation)

`TODO`: add the specific papers and articles the team actually uses.

## License

`TODO`: choose a license (for example MIT) and add a `LICENSE` file.