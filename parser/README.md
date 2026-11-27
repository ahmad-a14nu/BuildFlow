# BuildFlow Parser

A parser that **recognises** BuildFlow (`.bflow`) build files. It accepts files that follow the BuildFlow grammar and rejects everything else, reporting the line, the column and what was expected.

It does **not** run or translate builds. The professor confirmed that the project is parse only.

- **Grammar:** [grammar/buildflow.bnf](grammar/buildflow.bnf), strict BNF, FROZEN v1.0. This is the exact text printed in the report.
- **Algorithm:** LALR(1), the same as Bison/Yacc. The grammar has 0 shift/reduce and 0 reduce/reduce conflicts.
- **Tool:** [Lark](https://github.com/lark-parser/lark) (Python), `pip install lark`.

## How the parser is built from the BNF

```
grammar/buildflow.bnf  --(bnf_to_lark.py)-->  Lark grammar  --(Lark, LALR(1))-->  parser
     (master copy)          notation only:                      tables built
                            <a-b> -> a_b, ::= -> :, ε -> empty
```

`parser.py` regenerates the Lark grammar from the `.bnf` every time it starts, so the parser can never drift from the BNF in the report. [grammar/buildflow.lark](grammar/buildflow.lark) is written only so it can be inspected; never edit it by hand.

## Setup (once)

From the project root (the folder that contains `.venv`):

```powershell
python -m venv .venv                 # already done; skip if .venv exists
.\.venv\Scripts\Activate.ps1
pip install lark
cd parser
```

## Usage

```powershell
python repl.py                                 # INTERACTIVE: type BuildFlow by hand, checked instantly
python parser.py FILE.bflow [MORE.bflow ...]   # accept or reject each file
python parser.py --tree FILE.bflow             # also print the parse tree
python run_tests.py                            # run the whole test suite
python bnf_to_lark.py --check                  # regenerate the grammar and check LALR(1) conflicts
```

### Interactive mode (for live demos)

```
bflow> target app : executable { sources ["main.cpp"]; }
ACCEPTED
  line   1: target app : executable

bflow> task tests {
  ...>     after [app];
  ...>     retry "two";
  ...> }
REJECTED
input:3:11: syntax error: unexpected string "two"
        retry "two";
              ^
  expected: a number
```

- Type any declaration. It can span several lines, and it is checked as soon as every `{` is closed.
- You don't need to type a `project` header: an invisible one is added, and line numbers still match what you typed. Input that starts with `project` is checked exactly as typed.
- Press Enter on an empty `...>` line to check incomplete input (e.g. a missing `}`).
- Commands: `:help`, `:example` (code you can copy), `:tree` (toggle parse trees), `:file PATH`, `:quit`.

Exit codes: `0` means every file was accepted, `1` means at least one was rejected, and `2` means a usage or file error.

### Example: accepted

```
ACCEPTED  tests/valid/01_demo.bflow
  line   3: project demo
  line   8: profile debug
  line  15: profile release
  line  22: target core : library
  line  27: target app : executable
  line  32: task tests
  line  37: workflow ci
  line  43: guard release_gate
```

### Example: rejected

```
REJECTED  tests/invalid/02_list_required.bflow
tests/invalid/02_list_required.bflow:4:13: syntax error: unexpected string "main.cpp"
        sources "main.cpp";
                ^
  expected: '['
```

## Tests

| Folder | Must be | Count |
|---|---|---|
| `tests/valid/` | accepted | 4: full demo, minimal file, every field used, layout freedom (tabs, one-liners, any order) |
| `tests/invalid/` | rejected | 15: each file's first line says why, e.g. `// expect: REJECT - Missing ';' after a field` |

`run_tests.py` prints a PASS/FAIL table and every rejection message. It also saves them to `tests/results.txt`, which the report quotes as evidence.

**Current result: 19 passed, 0 failed.**

## Files

| File | Purpose |
|---|---|
| `grammar/buildflow.bnf` | Master grammar (strict BNF) |
| `grammar/buildflow.lark` | Generated Lark version, for reference only |
| `bnf_to_lark.py` | BNF to Lark translator and LALR(1) conflict checker |
| `parser.py` | The parser: command-line tool plus `parse()` and `format_error()` |
| `repl.py` | Interactive mode: type BuildFlow at the terminal and get it checked live |
| `run_tests.py` | Test runner |
| `tests/` | Valid and invalid `.bflow` files, plus `results.txt` |

## What the parser does NOT check

These are semantic checks, outside a context-free grammar:
- whether `depends [x]` refers to an existing target
- dependency cycles
- the same field written twice in one block
- whether `steps` and `profile` refer to things that exist

See [../docs/02_grammar_explained.md](../docs/02_grammar_explained.md), section 6.
