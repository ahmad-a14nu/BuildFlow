# PROJECT MEMORY: BuildFlow DSL (Theory of Programming Languages, Fall 2026)

> **For any AI agent reading this:** This file is the single source of truth for the project.
> Read it fully before doing anything. Do NOT re-decide anything marked DECIDED.
> Items marked PENDING need user confirmation. Update the Decision Log and Change Log
> whenever a decision is made. Keep this file short, factual, and current.

Last updated: 26 Nov 2026 (v0.2)

---

## 1. Project at a glance

- **Course:** Theory of Programming Languages, FAST National University, Lahore. Instructor: Dr. Farooq Ahmed.
- **Task:** Review, propose and evaluate a Domain Specific Language (DSL) for ONE domain, then implement a **parser** for it.
- **Chosen domain:** Software Build Management Systems.
- **Reference tools:** Make and CMake (primary). Meson, Bazel, Gradle, Ninja (literature review only).
- **Working name:** BuildFlow, file extension `.bflow`.
- **Team (VERIFIED by user, use on title page):** Ahmad Ali (25L-7809), Sultan Faizan (26L-7813), Muhammad Umar (26L-7816).
- **User works with an AI doing the work of all three members.**

## 2. Deadlines

| Item | Date |
|---|---|
| Report (PDF) | **27 Nov 2026** (very soon) |
| Presentation and demo | 1 Dec or 8 Dec 2026 |

## 3. Hard requirements (from the course documents)

**Submission = report + parser.**

Report (PDF) must have exactly these sections:
1. Introduction
2. Domain Overview (concepts, stakeholders, roles, tasks)
3. Literature Review (other DSLs for a similar purpose, detailed)
4. Proposed Language, with subsections: (a) language features (syntax and semantics issues), (b) BNF, (c) usage examples / code snippets
5. Conclusion
6. References

Also: evaluation of **readability and writability** with code samples. Title page lists team members (name and roll no).

Parser: must recognise the proposed syntax, built from the BNF using Bison / ANTLR / "etc."

**Professor's clarification (email):** Translation/transpiling is NOT required. Only **parse** the proposed syntax. The BNF must be in the report and the parser must be built from that BNF.

## 4. Source documents (in the project folder)

- `TPL_Project_Description_-_F26__2_.pdf`: official project description
- `Clarification_Email_to_Proffesor`: email exchange above
- `Project_Report_Requirements`: report sections
- `TPL_Project.pdf`: an EARLY QUICK DRAFT of BuildFlow (7 constructs: project, profile, target, task, workflow, guard, explain; BNF in appendix). Known flaws: sections do not match required structure, no References section (broken `[?]` citations), no parser, thin feature set, keyword/identifier conflicts, project takes STRING while others take IDENT. **The user explicitly allows changing it entirely.** Treat it as inspiration, not a spec.

---

## 5. Decision Log

### DECIDED

| ID | Decision | Reason |
|---|---|---|
| D-01 | Domain = Software Build Management Systems | Chosen by team |
| D-02 | Parse-only; no translation to Make/CMake | Confirmed by professor's email |
| D-03 | Report written in **LaTeX**, exported to PDF | User requirement |
| D-04 | Work order is **documentation first**, then design, then grammar/parser, then report | User wants a thorough process before writing the report or grammar |
| D-05 | The BNF must be **portable**: written in **strict BNF** (plain productions only, no `*`, `+`, `?` shortcuts), so the same BNF can be used in Bison/ANTLR/Lark | User wants the same BNF to work everywhere and appear in the report |
| D-06 | Tool must be easy to install and modern (team has no parser-generator experience) | User requirement |
| D-07 | Project must be set up and tested locally (step in plan, see Section 7) | User requirement |
| D-08 | This memory file is maintained and updated after every decision | User requirement |
| D-09 | Parser tool = **Lark (Python, LALR mode)**, `pip install lark`. The report's strict BNF is the master; `buildflow.lark` is a mechanical production-by-production translation (only punctuation differs: `::=` becomes `:`, `<x>` becomes `x`). User delegated the choice to the AI. | Easiest install, modern, line/column errors, LALR = same algorithm as Bison |
| D-10 | Spelling is **Ahmad Ali**; roll numbers 25L-7809, 26L-7813, 26L-7816 are correct | Confirmed by user |
| D-11 | Parser must be written before the report so the report can include real parser output as evidence | Stronger evidence for evaluation |
| D-12 | **Scope APPROVED (27 Nov):** solve only S-class issues (Section 6). Constructs: `project`, `profile`, `target` (type executable/library; sources, depends, includes, defines, flags, description), `task` (action, never a file: run, after, description), `workflow` (steps, profile, on_failure stop/continue). One block form; typed values; whitespace-insensitive. Full rationale: `docs/01_problem_analysis_and_scope.md` | Only claim what the grammar enforces; defensible with parser evidence |
| D-14 | Python venv lives at the **project root**: `Project\.venv` (Python 3.14.6, lark 1.3.1). Code, grammar, LaTeX etc. go in **nested subfolders** of the project root (e.g. `parser\`, `report\`), never at the root next to `.venv`. Run with `.venv\Scripts\python.exe` or activate via `.venv\Scripts\Activate.ps1`. | User requirement (corrected 27 Nov); hello-grammar LALR test passed |
| D-15 | **BNF FROZEN v1.0 (27 Nov):** `parser/grammar/buildflow.bnf`, 31 rules, 0 LALR(1) conflicts. Target type is in the header: `target app : executable { ... }` (gap G3 fixed; `type` is no longer a keyword). Project name is IDENT; empty blocks allowed; `run` takes one STRING. `buildflow.lark` is GENERATED by `parser/bnf_to_lark.py` (never hand-edit); Lark `lexer="basic"` so reserved words cannot be names. G1 (platform blocks) and G2 (external libs `uses`) = limitations/future work in the report. Explained in `docs/02_grammar_explained.md`. | User chose G3 only |
| D-13 | `explain` DROPPED (runtime diagnostic, already exists); replaced by `description` field. `guard` KEPT SMALL: `require [..]; on_failure block\|warn;`, modest claim ("declares intent", does not enforce) | Approved by user 27 Nov |

### PENDING (need user confirmation)

| ID | Proposal | Status |
|---|---|---|
| P-01 | Send professor a one-line email asking whether Lark is acceptable ("etc." in the project description). Fallback: translate the BNF to Bison. | Optional, user to decide whether to send |
| P-04 | (resolved, see D-15) | Closed |
| P-02 | (resolved, see D-12) | Closed |
| P-03 | (resolved, see D-13) | Closed |

---

## 6. Problem analysis: what is wrong with Make and CMake (DRAFT, to be reviewed with the user)

Purpose: these issues justify the DSL and drive the scope. Each issue should later be verified against official docs and cited in the report.

Classification: **S** = syntax issue, a grammar can fix it and the parser can prove it (IN SCOPE). **M** = model/semantic issue, the language design can express it but checking needs a semantic pass (design only, or bonus step 11). **R** = runtime/tool issue, a parser cannot touch it (mention only, OUT OF SCOPE).

**GNU Make**
| # | Issue | Class | Honest counter-point to acknowledge |
|---|---|---|---|
| MK1 | Recipe lines must start with a TAB; a space gives "missing separator" and is invisible | S | GNU Make 3.82+ has `.RECIPEPREFIX`, rarely used |
| MK2 | Cryptic automatic variables `$@ $< $^ $?` | S | Short once learned |
| MK3 | Files vs actions not distinguished: `test`/`clean` need `.PHONY` or a file named `test` breaks them | S | `.PHONY` exists but is opt-in and easy to forget |
| MK4 | Everything is an untyped string; no notion of executable vs library, list vs scalar | S | |
| MK5 | No first-class build profiles (debug/release); ad-hoc variables | S/M | |
| MK6 | Header dependencies not tracked automatically (`gcc -MMD -MP` workaround) | R | |
| MK7 | Recipes are raw shell, so Makefiles are platform dependent | M/R | |
| MK8 | Recursive make gives incomplete dependency graph (Miller, 1998, "Recursive Make Considered Harmful") | R | |
| MK9 | Timestamp-based rebuilds; no content hashing | R | |

**CMake**
| # | Issue | Class | Honest counter-point |
|---|---|---|---|
| CM1 | Many ways to do one thing: old directory-wide commands (`include_directories`) beside modern target ones (`target_include_directories`) | S | "Modern CMake" style guides recommend target-only |
| CM2 | Everything is a string; lists are `;`-separated strings; quoting surprises | S | |
| CM3 | `if()` auto-dereferences variables; behaviour depends on policies (e.g. CMP0054) | S/M | Policies fix it per project |
| CM4 | Commands case-insensitive, variables case-sensitive | S | |
| CM5 | Imperative command sequence for something conceptually declarative | S | |
| CM6 | Generator expressions `$<...>` are cryptic | S | Powerful, needed for multi-config |
| CM7 | Build types: `CMAKE_BUILD_TYPE` (single-config) vs `--config` (multi-config) confusion | S/M | `CMakePresets.json` (3.19+) partly addresses profiles |
| CM8 | Three-step mental model: configure, generate, build; errors surface at configure time | R | |
| CM9 | Scoping rules (function, directory, cache variables) | M | |

**Cross-cutting (both tools)**
- X1: Tasks/workflows (test, package, deploy order) are not first-class; done with phony targets, `add_custom_target`, or CI YAML. (S)
- X2: No declared release preconditions; lives in CI scripts. (M, weak claim: arguably CI's job)
- X3: "Why does this target exist / why was it rebuilt" is a runtime diagnostic (`make --trace`, `ninja -d explain`), not a source construct. (R, so `explain` as runtime feature is NOT defensible for a parser)

STATUS: APPROVED by user 27 Nov 2026. Team-facing write-up: `docs/01_problem_analysis_and_scope.md`.

---

## 7. Roadmap (step by step; report due 27 Nov)

Owner: AI = the assistant does it; USER = needs the user (approval, running commands, submitting).

| Step | What | Owner | Output | Target |
|---|---|---|---|---|
| 1 | Review problem analysis (Section 6) | USER | Agreed issue list | 26 Nov |
| 2 | Scope proposal derived from the issues; resolves P-02, P-03 | AI proposes, USER approves | Scope section in this file | 26 Nov |
| 3 | Local setup: Python, `pip install lark`, hello-grammar test, LaTeX via Overleaf (or local TeX) | AI gives commands, USER runs | Working toolchain | 26 Nov |
| 4 | Documentation notes: domain, literature (Make, CMake, Meson, Bazel, Gradle, Ninja, with real sources), requirements, evaluation plan | AI | `docs/` files | 26 Nov |
| 5 | Sample programs: one C++ project in Make, CMake and BuildFlow | AI | `docs/samples/` | 26 Nov |
| 6 | Strict BNF; check LALR conflicts; FREEZE | AI, USER approves | `grammar/buildflow.bnf` | 26 Nov |
| 7 | Lark grammar, `parser.py`, 3+ valid and 6-8 invalid tests, README | AI writes, USER runs | Working parser | 26-27 Nov |
| 8 | Report in LaTeX (six required sections, real references, parser output as evidence), compile to PDF | AI writes, USER compiles and reviews | `report/main.pdf` | 27 Nov (deadline) |
| 9 | Submit report and parser | USER | Submission | 27 Nov |
| 10 | Slides and demo script (valid file accepted, break it, show error) | AI | `slides/` | by 1 Dec |
| 11 | Optional: tiny semantic checker (e.g. `depends` on an undefined target) | AI | Bonus feature | only if time |

Evaluation plan (used in Step 4 and 8): Sebesta criteria (simplicity, orthogonality, expressivity, error-proneness) plus line/token counts of the same sample project in Make, CMake and BuildFlow.

## 8. Planned project layout

```
Project/                 (project root)
  .venv/                 (Python venv, see D-14)
  Resources/             (PROJECT_MEMORY.md, course docs, early draft)
  docs/                  (team notes: 01_problem_analysis_and_scope.md, ...)
  parser/                (all parser code lives here, nested)
    grammar/             (buildflow.bnf, buildflow.lark)
    parser.py
    tests/valid/
    tests/invalid/
    README.md
  report/                (main.tex, references.bib, PDF)
  slides/
```

---

## 9. Open questions for the user

1. (Done 27 Nov) Problem analysis and scope approved; steps 1 and 2 complete. Next: Step 3 setup.
2. Send the professor the Lark email (P-01)? Optional.

## 10. Change log

| Version | Date | Change |
|---|---|---|
| v0.1 | 26 Nov 2026 | File created. Recorded decisions D-01 to D-08, pending P-01 to P-03, draft problem analysis, revised roadmap. |
| v0.2 | 26 Nov 2026 | Added D-09 (Lark), D-10 (name and roll numbers verified), D-11 (parser before report). Replaced roadmap with an 11-step table with owners. Team line updated. |
| v0.3 | 27 Nov 2026 | Section 6 rewritten as classified issue tables (S/M/R) with counter-points. Scope and guard/explain proposals written into P-02/P-03 (still pending). |
| v0.4 | 27 Nov 2026 | User approved scope: added D-12, D-13; closed P-02, P-03. Created `docs/01_problem_analysis_and_scope.md` for group members. |
| v0.17 | 27 Nov 2026 | User reviewed compiled PDF (14 pages). USER RULE: never write unverified claims. Verified online every Make/CMake claim in Table 6 + lit review; rewrote to match docs; removed unverifiable ones (trailing ';' empty element; "silently accepted" build type -> "custom build types allowed"; CMake variable case-sensitivity dropped). Added bib: cmaketutorial, cmakeaddlibrary, cmaketll, cmakecmp0037, cmakebuildtype. Table 3 caption now says "our assessment". Layout: output listings float=H (no page split), Meson straight quotes, 3.3 renamed "Other Build Languages", sentence pointing to docs/samples/. docs/03 corrected to match. Zip rebuilt. |
| v0.16 | 27 Nov 2026 | Added concise GN + Qbs paragraph to report Section 3 ("Closest syntactic relatives") + bib entries `gn`, `qbs`; Gap paragraph mentions block syntax in GN/Qbs. New team doc `docs/04_similar_languages.md` (GN, Qbs, Nix, Cargo, CMakePresets; comparison; viva answers incl. "why not JSON?"). README links it. Zip rebuilt. |
| v0.15 | 27 Nov 2026 | User disliked one-line-per-rule BNF; restored the vertical layout (one alternative per line, comments removed, 74 lines; verified identical 31 productions). Researched JSON-/block-like build languages (verified): GN (Chromium) and Qbs (Qt, deprecated by Qt Company 29 Oct 2018) are closest syntactic relatives of BuildFlow; also Nix attribute sets, Cargo.toml (TOML), CMakePresets.json. Not yet added to report (asked user). |
| v0.14 | 27 Nov 2026 | Report shortened (user: PDF was 26 pages, target <= 15). USER RULE: reduce CONTENT, never squeeze line spacing/margins/font sizes. Font now Times (newtxtext) for body, Latin Modern Mono for code; margins 2.5cm; normal spacing. Removed: table of contents, concepts table (now a list), mapping table, summary table, test-table listing, 5 of 6 error listings, layout listing, lit-review code listings, full Make/CMake listings (now excerpts via linerange). BNF shown via generated `code/buildflow_rules.bnf` (one line per rule, comments removed; proven identical: same 31 productions). References: \needspace keeps heading with entries. Page count NOT yet confirmed (no local TeX). |
| v0.13 | 27 Nov 2026 | Added `parser/repl.py` interactive mode (instructor demoed live typing in class): checks each declaration when braces close, invisible project header with line-number offset, immediate error on unterminated string, commands :help :example :tree :file :quit. `format_error`/`summarize` gained `line_offset`. First Overleaf compile: fixed TikZ style `out` (clashes with TikZ key) -> `product`, `data` -> `artifact`; \BF no longer small caps (no bold sc in lmodern); masteringcmake (no year) replaced by verified `cmakehistory`; overfull boxes reduced (\emergencystretch, table column, shorter text). Report mentions repl. 19/19 tests pass; zip rebuilt. |
| v0.12 | 27 Nov 2026 | User challenged references (they were written from AI memory, not checked). Verified online: all works real. Fixed: Feldman TAB quote -> paraphrase (exact wording unconfirmed); ALGOL 60 authors = Backus et al., ed. Naur, DOI removed; Mokhov "dirty bit" wording softened; CMP0054 sentence updated (old behaviour removed in CMake 4.0). Verification status recorded at top of references.bib. Added root README.md, requirements.txt (lark==1.3.1), .gitignore. Zip rebuilt. |
| v0.11 | 27 Nov 2026 | Step 8 written (NOT yet compiled; no TeX installed locally): modular LaTeX in `report/` (main.tex wiring only; preamble.tex; titlepage.tex; sections/01..05 with section 4 split into `sections/04_proposed/a_features..e_evaluation`; references.bib with 25 real sources, IEEEtran). `report/sync_code.py` copies BNF + samples into `report/code/`, regenerates REAL parser output + test table (19/19), and builds `report_overleaf.zip` (forward-slash paths). Static check passed (braces, envs, refs/labels, cites, includes). USER: upload zip to Overleaf (pdfLaTeX, main.tex), compile, review. |
| v0.10 | 27 Nov 2026 | Rewrote `docs/02_grammar_explained.md` per user request: Part 1 = grammars from zero (what/where used, lexer vs parser, BNF, 5 baby steps with a tested toy "Greet" grammar, derivation + parse tree, ambiguity demo (tested), LR/LALR(1) shift-reduce trace, syntax vs semantics, glossary); Part 2 = design recipe; Part 3 = per construct in order Make -> CMake -> BuildFlow -> grammar -> meaning -> fixes. |
| v0.9 | 27 Nov 2026 | Added `docs/03_test_cases_explained.md`: every test with real parser output, verified fix (all 15 fixes parse), Make/CMake comparison, summary table for report/slides. |
| v0.8 | 27 Nov 2026 | Step 7 DONE: `parser/parser.py` (builds grammar from the .bnf at start-up; file:line:col errors with caret + expected tokens; summary of declarations on accept; `--tree`), `parser/run_tests.py` (writes `tests/results.txt`), 4 valid + 15 invalid tests: 19/19 pass. `parser/README.md` written. Next: step 8 report (LaTeX). |
| v0.7 | 27 Nov 2026 | G3 applied, BNF frozen (D-15). Added `docs/02_grammar_explained.md` and `docs/samples/` (Makefile, CMakeLists.txt, ci.sh, demo.bflow). Measured (code lines/tokens): Make 23/172 (20 cryptic symbols), CMake 12/95 + ci.sh 4/29, BuildFlow 37/121. make/cmake/g++ NOT installed, so Make/CMake samples are unexecuted. 1 valid + 9 invalid parse checks pass. Next: step 7 (`parser.py`, tests, README). |
| v0.6 | 27 Nov 2026 | Step 6 draft: `parser/grammar/buildflow.bnf` (strict BNF, 31 rules) + `parser/bnf_to_lark.py` converter/conflict checker. 0 conflicts; detector verified on an ambiguous grammar; 1 valid + 7 invalid smoke tests behave correctly. Freeze pending (P-04). |
| v0.5 | 27 Nov 2026 | Step 3 done: venv at `Project\.venv` (D-14; an earlier venv in the parent folder was removed at user's request), lark installed, hello-grammar test passed. LaTeX via Overleaf (user to create project). |

## 11. Instructions for agents

- Never invent references. Every citation must be a real, checkable source (official docs, published papers).
- Keep the BNF the single source for grammar: the report BNF, the `.lark` file and the parser must match.
- The report is due 27 Nov 2026: flag any plan that would miss it.
- After any decision, update Sections 5, 9 and 10 and bump the version.
