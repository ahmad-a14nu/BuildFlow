# BuildFlow

**A domain-specific language for software build management, with a grammar and a parser.**

Course project for *Theory of Programming Languages* (Fall 2026), FAST National University, Lahore. Instructor: Dr. Farooq Ahmed.

| Team member | Roll no. |
|---|---|
| Ahmad Ali | 25L-7809 |
| Sultan Faizan | 26L-7813 |
| Muhammad Umar | 26L-7816 |

---

## What is BuildFlow?

BuildFlow (`.bflow`) is a small, declarative language for describing how software is built. It is designed to avoid well-known problems in GNU Make and CMake:
- invisible TAB rules;
- cryptic symbols like `$@` and `$<`;
- untyped strings everywhere;
- no difference between files and actions;
- workflows kept in separate scripts.

```
project demo { language "cpp"; version "1.0"; }

profile release { optimize speed; warnings error; defines ["NDEBUG"]; }

target core : library    { sources ["src/core.cpp", "src/util.cpp"]; includes ["include"]; }
target app  : executable { sources ["src/main.cpp"]; depends [core]; }

task tests       { after [app]; run "./app --test"; }
workflow ci      { profile release; steps [app, tests]; on_failure stop; }
guard release_gate { require [tests]; on_failure block; }
```

- **One form for everything:** `keyword name { field value; ... }`
- **Typed values, checked by the grammar:** `sources "x.cpp";` is a syntax error, because a list is required.
- **Files vs actions:** a `target` must have a type; a `task` never has one.
- **Whitespace is never significant:** tabs and spaces are interchangeable.

**Scope:** BuildFlow is **parse-only**, as confirmed with the instructor. The parser *recognises* valid programs and reports precise syntax errors. It does not run builds or translate them to Make or CMake.

---

## How to read this project

The project follows one line of reasoning: **problem → design → grammar → parser → evidence → report**. Read it in that order.

### The full path (about 1.5–2 hours, recommended for every team member)

| Step | Read | What you will understand | Time |
|---|---|---|---|
| 1 | This README, top to bottom | What BuildFlow is and how the folders fit together | 10 min |
| 2 | [docs/01_problem_analysis_and_scope.md](docs/01_problem_analysis_and_scope.md) | **Why** the language exists: what Make and CMake are, their problems sorted into fixable/not fixable, the scope we chose, and viva answers | 20 min |
| 3 | [docs/02_grammar_explained.md](docs/02_grammar_explained.md), **Part 1** | **What a grammar is**, from zero: building a toy grammar in 5 small steps, derivations, ambiguity, what LALR(1) means. *Skip if you already know grammars.* | 25 min |
| 4 | [docs/02_grammar_explained.md](docs/02_grammar_explained.md), **Parts 2–4** | **How BuildFlow is designed**: each construct shown as Make code → CMake code → BuildFlow code → grammar rule → meaning, then the same project in all three, measured | 25 min |
| 5 | [parser/grammar/buildflow.bnf](parser/grammar/buildflow.bnf) | The **actual grammar**, 31 rules. After step 4, every line should make sense | 5 min |
| 6 | [docs/samples/demo.bflow](docs/samples/demo.bflow) next to [docs/samples/Makefile](docs/samples/Makefile) and [docs/samples/CMakeLists.txt](docs/samples/CMakeLists.txt) | The same project in three languages, side by side | 5 min |
| 7 | Run the [Quick start](#quick-start) commands below | **See it work**: 19/19 tests pass; try breaking a file yourself | 10 min |
| 8 | [docs/03_test_cases_explained.md](docs/03_test_cases_explained.md) | **Evidence**: every test, its real error message, how to fix it, and how Make/CMake would behave | 20 min |
| 8b | [docs/04_similar_languages.md](docs/04_similar_languages.md) | **Prior art**: GN, Qbs, Nix, Cargo and CMakePresets, which look like BuildFlow, and how we differ (viva answers) | 10 min |
| 9 | [report/](report/) (the compiled PDF) | The **final write-up** that combines everything above | as needed |

### Shorter paths

| If you only have... | Read |
|---|---|
| **15 minutes** (the big picture) | This README → `docs/01` sections 1 and 3 → run `python run_tests.py` |
| **Viva / presentation prep** | `docs/01` section 4 (likely questions) → `docs/02` Part 1.9 (LALR) and Part 7 (limitations) → `docs/03` summary table |
| **To change the grammar** | `docs/02` Part 2 (recipe) → `parser/grammar/buildflow.bnf` → `parser/README.md` → edit the `.bnf` → `python bnf_to_lark.py --check` → `python run_tests.py` → `report/sync_code.py` |
| **To understand the code** | `parser/README.md` → `parser/bnf_to_lark.py` (BNF to Lark, conflict check) → `parser/parser.py` (parsing, error messages) → `parser/run_tests.py` |

### Conventions used everywhere

- **Problem codes** such as `MK1`, `CM2` and `X1` come from `docs/01` (MK = Make, CM = CMake, X = both). The docs and the report use the same codes.
- **S / M / R** marks each problem as **S**yntax (our grammar fixes it), **M**odel (needs a semantic check) or **R**untime (out of scope).
- **`G1`, `G2`, `G3`** are the gaps found during review. G3 is fixed (the target type is now in the header); G1 and G2 are future work.
- **Source of truth:** the grammar is `parser/grammar/buildflow.bnf`; decisions are in `Resources/PROJECT_MEMORY.md`. Everything else, including `buildflow.lark` and `report/code/`, is **generated** from these.

---

## Quick start

Requires **Python 3.10+** (tested with Python 3.14.6 on Windows).

```powershell
# 1. Create and activate a virtual environment in the project root
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # Linux/macOS: source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the parser
cd parser
python repl.py                                     # INTERACTIVE: type BuildFlow by hand, checked live
python run_tests.py                                # full test suite: 19 passed, 0 failed
python parser.py tests\valid\01_demo.bflow         # parse one file
python parser.py --tree tests\valid\02_minimal.bflow   # also print the parse tree
python bnf_to_lark.py --check                      # check the grammar: 0 LALR(1) conflicts
```

### Example: a rejected file

```
REJECTED  tests\invalid\05_target_without_type.bflow
tests\invalid\05_target_without_type.bflow:3:12: syntax error: unexpected '{'
    target app {
               ^
  expected: ':'
```

---

## Repository layout

```
Project/
├── README.md                  this file
├── requirements.txt           Python dependencies (lark)
├── .venv/                     local virtual environment (not committed)
│
├── parser/                    the language implementation
│   ├── grammar/
│   │   ├── buildflow.bnf      MASTER grammar, strict BNF, frozen v1.0 (printed in the report)
│   │   └── buildflow.lark     generated from the .bnf; never edit by hand
│   ├── bnf_to_lark.py         BNF -> Lark translator + LALR(1) conflict checker
│   ├── parser.py              the parser (command line + parse()/format_error())
│   ├── repl.py                interactive mode: type BuildFlow live, checked instantly
│   ├── run_tests.py           test runner; writes tests/results.txt
│   ├── tests/valid/           4 programs that must be accepted
│   ├── tests/invalid/         15 programs that must be rejected (first line says why)
│   └── README.md              parser details
│
├── docs/                      team notes (read in order)
│   ├── 01_problem_analysis_and_scope.md   Make/CMake problems, what we fix and why
│   ├── 02_grammar_explained.md            grammars from zero, then each construct in Make vs CMake vs BuildFlow
│   ├── 03_test_cases_explained.md         every test: error, fix, Make/CMake comparison
│   ├── 04_similar_languages.md            GN, Qbs, Nix, Cargo: languages that look like BuildFlow
│   └── samples/                           the same project in Make, CMake (+ ci.sh) and BuildFlow
│
├── report/                    LaTeX report (modular)
│   ├── main.tex, preamble.tex, titlepage.tex
│   ├── sections/              one file per required section; section 4 split into parts a-e
│   ├── references.bib
│   ├── code/                  generated: BNF, samples, REAL parser output
│   ├── sync_code.py           regenerates code/ and report_overleaf.zip
│   └── README.md              how to compile (Overleaf or local)
│
├── report_overleaf.zip        generated upload bundle for Overleaf
└── Resources/                 course documents, early draft, PROJECT_MEMORY.md (decision log)
```

---

## How the parser is built from the grammar

```
grammar/buildflow.bnf ──bnf_to_lark.py──► Lark grammar ──Lark (LALR(1))──► parser
   (strict BNF, in the report)   (notation only: <a-b> -> a_b, ::= -> :, ε -> empty)
```

`parser.py` regenerates the Lark grammar from the `.bnf` every time it starts, so **the grammar in the report is exactly the grammar that is tested**. LALR(1) is the same parsing algorithm used by Bison and Yacc.

---

## Documentation

| If you want to... | Read |
|---|---|
| understand why BuildFlow exists and what it fixes | [docs/01_problem_analysis_and_scope.md](docs/01_problem_analysis_and_scope.md) |
| learn what a grammar is, then see each construct in Make, CMake and BuildFlow | [docs/02_grammar_explained.md](docs/02_grammar_explained.md) |
| understand every test, its error and how to fix it | [docs/03_test_cases_explained.md](docs/03_test_cases_explained.md) |
| know which existing languages look like BuildFlow, and how we differ | [docs/04_similar_languages.md](docs/04_similar_languages.md) |
| use or modify the parser | [parser/README.md](parser/README.md) |
| build the report PDF | [report/README.md](report/README.md) |
| see every project decision and its reason | [Resources/PROJECT_MEMORY.md](Resources/PROJECT_MEMORY.md) |

---

## Building the report

```powershell
cd report
..\.venv\Scripts\python.exe sync_code.py   # refresh code/, rerun tests, rebuild ../report_overleaf.zip
```

Then upload `report_overleaf.zip` to Overleaf (New Project → Upload Project), set **Compiler = pdfLaTeX** and **Main document = main.tex**, and compile. See [report/README.md](report/README.md) for details.

---

## Status

| Item | State |
|---|---|
| Problem analysis and scope | Done ([docs/01](docs/01_problem_analysis_and_scope.md)) |
| Grammar (strict BNF, 31 rules, 0 LALR(1) conflicts) | **Frozen v1.0** |
| Parser + test suite | Done: **19/19 tests pass** |
| Report (LaTeX) | Written; compile and review on Overleaf |
| Slides and demo | Planned for the presentation (1 / 8 Dec 2026) |
| Semantic checker (undefined names, cycles) | Optional future work |

## Known limitations

- No semantic checks yet: `depends [ghost]` parses even if `ghost` is not declared.
- No platform-specific blocks (like CMake's `if(WIN32)`) and no external-library declarations (like `find_package`). Both are planned extensions.
- The Make and CMake comparison samples were written from the official documentation but not executed (neither tool is installed on our machines).
