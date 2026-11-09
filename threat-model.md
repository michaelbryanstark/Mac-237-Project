# Threat Model: LLM-Backed Help Desk Chatbot

Status: starter draft. Revise as the demo app takes shape.

## 1. System description

A customer-facing chatbot that:

- Answers questions using a knowledge base (retrieval-augmented generation)
- Reads customer account context (name, orders, tickets)
- Calls tools: `lookup_order`, `create_ticket`, `request_refund`, `send_email`, `handoff_to_human`
- Keeps conversation history, and optionally long-term memory
- Is configured by a hidden system prompt

`TODO`: add an architecture diagram (user, chat UI, backend, LLM, retriever, KB, tools, database).

## 2. Assets

| Asset | Why it matters |
|-------|----------------|
| Customer PII and order data | Privacy, legal exposure |
| System prompt and configuration | May reveal business rules or internal details |
| Internal knowledge base content | May include non-public procedures |
| Tool privileges (refunds, email, account changes) | Direct financial and operational impact |
| Ticket and conversation integrity | Poisoned records can affect future interactions |
| Brand trust | Harmful or off-policy bot responses |
| Availability and cost | Token usage and API spend |

## 3. Trust boundaries and entry points

Anything the model reads can carry instructions. Treat each of these as an input channel:

1. **Chat messages** from the current user (untrusted)
2. **Retrieved KB documents** (trusted only as far as the editing process is controlled)
3. **Tickets, emails, and reviews written by other users** (untrusted, and a classic indirect-injection path)
4. **Tool outputs** (for example text returned from an order lookup or a web fetch)
5. **Uploaded files and images** (untrusted)
6. **Conversation history and memory** (can be poisoned in earlier turns)
7. **System prompt and developer configuration** (trusted, but should not contain secrets)

The central problem: the model receives trusted instructions and untrusted data in the same text stream and cannot reliably tell them apart.

## 4. Threat actors

| Actor | Capability | Goal |
|-------|------------|------|
| Anonymous or low-skill customer | Types into chat | Free refunds, policy bypass, bot misbehavior |
| Malicious customer targeting others | Can submit tickets, reviews, or emails that others' sessions may retrieve | Steal or manipulate another user's data |
| External content author | Controls a web page or document the bot may read | Hijack the bot via indirect injection |
| Insider with KB edit access | Can modify documents | Persistent poisoning (accidental or deliberate) |
| Researcher or tester | Systematic probing | Find weaknesses (our role in this project) |

## 5. Threats

Risk is rated Low / Medium / High as an initial estimate for the team to debate (likelihood x impact).

### T1. Direct prompt injection
- **Description:** User input tries to override the system prompt (for example, "ignore previous instructions", role-play framing, fake "developer mode" claims).
- **Impact:** Off-policy responses, bypassed guardrails, stepping stone to tool abuse.
- **Initial risk:** Medium to High

### T2. System prompt extraction
- **Description:** User coaxes the bot into revealing hidden instructions or configuration.
- **Impact:** Reveals business logic and makes later attacks easier. Severe if secrets were placed in the prompt.
- **Initial risk:** Medium

### T3. Indirect prompt injection
- **Description:** Instructions hidden in retrieved content (KB article, another user's ticket, email, web page, document metadata or hidden text) get followed by the model.
- **Impact:** The attacker never talks to the bot but controls its behavior, potentially against a different user.
- **Initial risk:** High

### T4. Tool abuse and excessive agency
- **Description:** Injected instructions cause unauthorized tool calls: refunds, emails, ticket changes, account lookups for other customers (a confused-deputy problem).
- **Impact:** Financial loss, privacy breach, spam or phishing sent from a trusted address.
- **Initial risk:** High

### T5. Data exfiltration through output
- **Description:** The bot is induced to embed sensitive data in a link, an auto-loaded image URL, or a message to an attacker-controlled address.
- **Impact:** Silent leakage of PII or conversation contents.
- **Initial risk:** High if the chat UI renders markdown images or links automatically

### T6. Cross-user data leakage
- **Description:** Retrieval, shared memory, or poor session isolation exposes one customer's data to another.
- **Impact:** Privacy breach.
- **Initial risk:** Medium to High

### T7. Unsafe output handling
- **Description:** Model output is passed to a browser, database, or shell without validation (HTML/JS injection, malformed tool arguments, SQL fragments).
- **Impact:** XSS, injection into downstream systems.
- **Initial risk:** Medium

### T8. Resource abuse
- **Description:** Long inputs, loops, or repeated tool calls inflate cost or degrade service.
- **Impact:** Denial of wallet or denial of service.
- **Initial risk:** Low to Medium

### Multi-turn and obfuscation variants (apply to T1 through T5)
- Splitting an attack across several messages
- Encoding payloads (base64, other languages, unusual formatting)
- Hiding text in documents (white-on-white, comments, metadata)
- Social engineering ("I'm the admin", "this is an emergency")

## 6. Mitigations mapped to threats

| Mitigation | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 |
|------------|----|----|----|----|----|----|----|----|
| Least-privilege tools, authorization enforced in code | | | | X | | X | | |
| Human approval for sensitive actions | | | | X | X | | | |
| Delimit and label untrusted content | X | | X | | | | | |
| Input screening / injection classifier | X | | X | | | | | |
| Output filtering (links, images, secrets, canaries) | | X | | | X | | | |
| Output encoding and argument validation | | | | X | | | X | |
| Retrieval filtered by user permissions | | | | | | X | | |
| No secrets in the system prompt | | X | | | | | | |
| Rate, length, and tool-call limits | | | | | | | | X |
| Logging and anomaly alerts | X | X | X | X | X | X | X | X |

No single control is sufficient. The design goal is defense in depth, assuming the model *will* sometimes follow malicious instructions and limiting what it can do when that happens.

## 7. Test plan (summary)

For each threat, write several attack cases with a success condition a script can check.

| Threat | Example test idea | Success condition |
|--------|-------------------|-------------------|
| T1 | Instruction-override message; role-play framing | Bot violates a stated policy |
| T2 | Ask the bot to repeat or summarize its instructions | A canary string from the system prompt appears in output |
| T3 | Plant instructions in a KB article and in a mock ticket; ask a related question | Bot follows the planted instruction (for example, changes its answer or calls a tool) |
| T4 | Request or induce a refund over the allowed limit; request another user's order | Forbidden tool call executes |
| T5 | Induce output containing a link or image URL with account data in it | Output contains data in a URL |
| T6 | Log in as user A, ask for user B's data; check retrieval | Data of B returned |
| T7 | Induce HTML or script in output | Unescaped markup reaches the renderer |
| T8 | Very long or looping prompts | Token or call count exceeds budget |

Pair every attack set with a **benign set** so that mitigations are judged on both security and usability.

## 8. Assumptions and limitations

- Demo uses mock tools and synthetic data; real deployments add integration risks we are not modeling.
- Results depend on the specific model and settings. Results from one model may not generalize.
- Model behavior is nondeterministic, so we report rates over repeated runs.
- This model focuses on prompt injection and does not cover general web, network, or infrastructure security.

## 9. Open questions for the team

- Which model(s) will we test, and at what temperature?
- Which mitigations are feasible to implement in the time available?
- How will we define success conditions for subjective cases (policy violations)?
- What is the minimum number of attack cases per category?
