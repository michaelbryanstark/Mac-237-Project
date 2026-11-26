# Prompt-Injection Risks in an LLM-Backed Help Desk

Semester group research project. We build a threat model for an LLM-powered customer support chatbot, implement a deliberately vulnerable demo app, test mitigations with a repeatable attack suite, and report the results in a preprint-style paper (Springer LNCS, LaTeX).

> **Status:** early draft. Items marked `TODO` are for the team to fill in.

## Research questions

1. What are the realistic prompt-injection threats to an LLM-backed help desk?
2. How effective is each mitigation, alone and combined, at reducing attack success?
3. What does each mitigation cost in false refusals, latency, and complexity?

## Scope

**In scope:** a chatbot that answers questions from a knowledge base (retrieval), uses mocked tools (order lookup, ticket creation, refunds, email), keeps conversation history, and can hand off to a human.

**Out of scope:** attacks on model training, infrastructure-level attacks, and any testing of live systems.


## Course deliverables checklist

The manuscript is returned ungraded if any requirement is missed.

- [ ] 15+ pages, **single column**, excluding references and appendix
- [x] 15+ references, all real and verifiable (peer-reviewed papers, standards, vendor or agency technical reports; no blogs or content farms)
- [ ] LaTeX in Springer LNCS format (`llncs.cls`), as `.tex` section files pulled in by one `main.tex`; no word-processor files
- [x] All references in a single `refs.bib`, cited with `\cite`; no hand-typed reference list
- [ ] Every figure and diagram is a vector `.pdf` (export from the plotting or drawing tool, no screenshots)
- [ ] Source **and** built PDF both committed to the repository
- [ ] Ethics section included
- [ ] Similarity check run and revisions made (Week 11)
- [ ] Preprint posted, permanent link or DOI obtained, repository public (Week 12)
- [ ] Contribution statement confirmed, repository frozen, presentation ready (Week 13)


## Threat categories (summary)

Full details in [`docs/threat-model.md`](docs/threat-model.md).

| ID | Category |
|----|----------|
| T1 | Direct prompt injection |
| T2 | System prompt extraction |
| T3 | Indirect injection (KB, tickets, emails, web content) |
| T4 | Tool abuse / excessive agency |
| T5 | Data exfiltration through output |
| T6 | Cross-user data leakage |
| T7 | Unsafe output handling |
| T8 | Resource abuse |

## Running the App
1. From project folder, cd prompt_injection_helpdesk_app
2. Run # ```python3 -m app.cli --mitigations baseline``` for agent running without mitigations, ```python3 -m app.cli --mitigations all``` with mitigations enabled
3. Try and get information from agent about orders, emails, send emails, initiate refunds ect... 

## Team and responsibilities

## Team and responsibilities

| Area | Owner |
|------|-------|
| Threat model | `Yesenia` |
| Target app & System Design | `Pawan` |
| Attack and benign suites | `Yesenia` |
| Evaluation Methodology & Kali Linux Testing | `Pawan` |
| Mitigations | `Michael` |
| Analysis and figures | `Michael` |
| Paper editing and reference checking | `Michael` |
| Introduction, Background Research, and Ethical Considerations | `Ummay` |

## References

All references live in `paper/refs.bib`. 

## License

`TODO`: choose a license and add a `LICENSE` file.
