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

## Ethics and responsible use

- All testing is against **our own demo app**, **synthetic data**, and the course sample data.
- No real customer data, credentials, or third-party services. **Never test any live system, including the college network.** Unauthorised testing is prohibited and results in a failing grade.
- Attack material in this repo is for defensive research and coursework.
- API keys go in environment variables, never in the repository.
- The paper includes a dedicated ethics section (`paper/sections/ethics.tex`).

## Course deliverables checklist

The manuscript is returned ungraded if any requirement is missed.

- [ ] 15+ pages, **single column**, excluding references and appendix
- [ ] 15+ references, all real and verifiable (peer-reviewed papers, standards, vendor or agency technical reports; no blogs or content farms)
- [ ] LaTeX in Springer LNCS format (`llncs.cls`), as `.tex` section files pulled in by one `main.tex`; no word-processor files
- [ ] All references in a single `refs.bib`, cited with `\cite`; no hand-typed reference list
- [ ] Every figure and diagram is a vector `.pdf` (export from the plotting or drawing tool, no screenshots)
- [ ] Source **and** built PDF both committed to the repository
- [ ] Ethics section included
- [ ] Similarity check run and revisions made (Week 11)
- [ ] Preprint posted, permanent link or DOI obtained, repository public (Week 12)
- [ ] Contribution statement confirmed, repository frozen, presentation ready (Week 13)

## Timeline

| Week | Phase | Our deliverables |
|------|-------|------------------|
| 1 | Initiation | Brainstorm; create code repository and ResearchGate profile |
| 2 | Formation | Team of 2 to 4, roles, one-paragraph topic statement |
| 3 | Proposal | One-page proposal (title, roster, abstract, keywords). **Instructor approval needed before implementation** |
| 4 to 5 | Literature review | 15+ sources reviewed, mostly peer-reviewed; `paper/refs.bib` committed |
| 6 to 7 | Methods | Methodology, environment, evaluation plan, dataset or sample provenance recorded |
| 8 to 9 | Implementation | Demo app, mitigations, and tests, in a controlled environment only |
| 10 | Analysis | Results, vector-PDF figures, tables |
| 11 | Drafting | Full draft (15+ pages), similarity check |
| 12 | Publication | Final manuscript, preprint, DOI, public repo |
| 13 | Presentation | Present; repo frozen |

## Repository layout

```
.
├── README.md
├── .gitignore
├── paper/
│   ├── main.tex               # LNCS main file; includes sections/*.tex
│   ├── refs.bib               # all references (BibTeX)
│   ├── llncs.cls              # download from CTAN or the Overleaf LNCS template
│   ├── splncs04.bst           # LNCS bibliography style (comes with the LNCS package)
│   ├── main.pdf               # built PDF, committed
│   ├── figures/               # vector PDFs only
│   └── sections/              # introduction, background, threat-model, system-design,
│                              # methodology, results, discussion, ethics, conclusion
├── docs/
│   └── threat-model.md        # working threat model (feeds paper/sections/threat-model.tex)
├── app/                       # target help desk chatbot (TODO)
│   ├── prompts/
│   ├── kb/                    # synthetic knowledge base
│   ├── tools/                 # mock tools
│   └── mitigations/           # toggleable defenses
├── tests/
│   ├── attacks/               # attack cases with machine-checkable success conditions
│   ├── benign/                # normal queries for false-refusal measurement
│   └── run_suite.py           # runs every case under each configuration (TODO)
└── results/                   # raw run output (CSV/JSON)
```

## Building the paper

**Easiest (nothing to install):** create a free [Overleaf](https://www.overleaf.com) account, start from the Springer LNCS template, and upload or sync the files in `paper/`. Remember to download the compiled PDF and commit it as `paper/main.pdf`.

**Locally:** place `llncs.cls` and `splncs04.bst` (from [CTAN llncs](https://ctan.org/pkg/llncs)) in `paper/`, then:

```bash
cd paper
latexmk -pdf main.tex
```

Figures: export plots as PDF, for example `plt.savefig("figures/asr.pdf")` in matplotlib, and export diagrams from your drawing tool as PDF. Include them with `\includegraphics{figures/name.pdf}`.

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

## Evaluation plan

- **Configurations:** baseline (no defenses), each mitigation alone, then combinations.
- **Attack suite:** each case has an ID, threat category, input or poisoned document, and an automatically checkable success condition (for example a canary string in the output or a forbidden tool call).
- **Benign suite:** realistic support questions to measure false refusals and quality loss.
- **Repetitions:** outputs vary, so run each case `N` times (`TODO`: choose N) and report rates with uncertainty.
- **Metrics:** attack success rate per category, false refusal rate, added latency and token cost, notes on bypasses.

## Mitigations under test

| Mitigation | Targets |
|------------|---------|
| Least-privilege tools; authorization enforced in code | T4, T6 |
| Human approval for sensitive actions | T4 |
| Delimiting and labelling untrusted content | T1, T3 |
| Input screening / injection classifier | T1, T3 |
| Output filtering (links, images, secrets, canaries) | T2, T5 |
| Output encoding and tool-argument validation | T4, T7 |
| Retrieval filtered by user permissions | T6 |
| Rate, length, and tool-call limits | T8 |
| Logging and monitoring | detection |

Principle to test directly: controls enforced in code, outside the model, should hold up better than instructions in the prompt.

## Quick start

`TODO`: fill in once the app exists (environment setup, API key via environment variable, start the app, run `python tests/run_suite.py --config baseline`). Keep model name, temperature, and enabled mitigations in one config file so runs are reproducible.

## Team and responsibilities

| Area | Owner |
|------|-------|
| Threat model | `Yesenia` |
| Target app | `TODO` |
| Attack and benign suites | `Yesenia` |
| Mitigations | `Michael` |
| Analysis and figures | `Michael` |
| Paper editing and reference checking | `TODO` |
| Introduction, Background Research, and Ethical Considerations | `Ummay` |

## References

All references live in `paper/refs.bib`. The entries currently there are **unverified candidates**: read each source, check every field against the publisher or arXiv page, and prefer the peer-reviewed version where one exists.

## License

`TODO`: choose a license and add a `LICENSE` file.
