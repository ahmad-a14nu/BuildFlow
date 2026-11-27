# BuildFlow Parser Tests Explained

**Who should read this:** all group members, before the demo and the viva.
**What it covers:** every test file in [../parser/tests/](../parser/tests/). For each one:
1. what it tests;
2. the BuildFlow input and the parser's **real output**, copied from `tests/results.txt`;
3. the corrected version that makes it valid (every corrected version was run through the parser and **accepted**);
4. what the same mistake or idea looks like in **Make** and **CMake**, and when they would notice it.

**Run the tests yourself** (from the project root):
```powershell
.\.venv\Scripts\Activate.ps1
cd parser
python run_tests.py                         # all 19 tests -> 19 passed, 0 failed
python parser.py tests\invalid\05_target_without_type.bflow   # one file
```

**How to read a parser error:**
```
tests/invalid/01_missing_semicolon.bflow:5:1: syntax error: unexpected '}'
                                         | |                  ^^^^^^^^^^^^^^ the token it found
                                    line-+ +-column
    }            <- the source line
    ^            <- points at the exact column
  expected: ';'  <- every token the grammar would have allowed at this point
```

**Caveat:** Make and CMake are not installed on our machines. The Make and CMake behaviour below comes from their documentation and well-known error messages; it was **not executed** by us.

---

## Part A: Valid tests (must be ACCEPTED)

| File | What it proves |
|---|---|
| `valid/01_demo.bflow` | The full sample project (2 profiles, 2 targets, a task, a workflow and a guard) is accepted. It is the same file as `docs/samples/demo.bflow`, which [02_grammar_explained.md](02_grammar_explained.md) §4 compares against the Make and CMake versions. |
| `valid/02_minimal.bflow` | The smallest legal program is just `project minimal { }`. Empty blocks are allowed (the `ε` alternative in every `*-fields` rule). |
| `valid/03_every_field.bflow` | Every field of every construct is used at least once, which shows the grammar has no unreachable parts. It also covers empty lists `[]`, an empty block `task lint { }`, and escaped quotes inside a string: `"./tool --self-test \"quick\""`. |
| `valid/04_layout_freedom.bflow` | Layout does not matter: **tabs** (in Make they are mandatory; for us they are just whitespace), blocks written on one line, declarations in any order (a task can appear before the target it uses), and names that only *start* with a keyword (`runner`, `target_x`) are fine. |

Output for the demo file:
```
ACCEPTED  tests\valid\01_demo.bflow
  line   3: project demo
  line   8: profile debug
  line  15: profile release
  line  22: target core : library
  line  27: target app : executable
  line  32: task tests
  line  37: workflow ci
  line  43: guard release_gate
```

---

## Part B: Invalid tests (must be REJECTED)

In each test, `project p { }` is the first line so that the file is otherwise valid. Only the mistake differs.

### 01: Missing semicolon
**Tests:** every field must end with `;`.

```
target app : executable {
    sources ["main.cpp"]          <- no ';'
}
```
```
tests/invalid/01_missing_semicolon.bflow:5:1: syntax error: unexpected '}'
    }
    ^
  expected: ';'
```
**Fix:** `sources ["main.cpp"];`

**Make:** there are no semicolons; a statement ends at the newline. The closest structural mistake is a recipe line starting with **spaces instead of a TAB**, which gives `*** missing separator.  Stop.` That message does not mention tabs, and the difference is invisible in most editors (MK1).
**CMake:** a missing `)` gives `Parse error. Function missing ending ")"`.
**Lesson:** all three tools catch structural mistakes. Ours says exactly which token was expected, at which line and column.

### 02: A list is required
**Tests:** typed values: `sources` takes a `[list]`, not a single string.

```
target app : executable {
    sources "main.cpp";
}
```
```
tests/invalid/02_list_required.bflow:4:13: syntax error: unexpected string "main.cpp"
        sources "main.cpp";
                ^
  expected: '['
```
**Fix:** `sources ["main.cpp"];` (a list, even with only one file)

**Make:** everything is a space-separated string, so `SRCS = main.cpp` and `SRCS = main.cpp util.cpp` look the same. A file name containing a space silently becomes two "files".
**CMake:** lists are strings separated by `;`. `set(SRCS "a.cpp b.cpp")` is **one** element (a file literally named `a.cpp b.cpp`), and you only find out later with `Cannot find source file: a.cpp b.cpp`.
**Lesson:** this is problem **MK4 / CM2**. In BuildFlow the difference between a list and a string is part of the grammar, so the mistake is caught before anything runs.

### 03: An integer is required
**Tests:** `retry` and `timeout` accept only numbers.

```
task tests {
    retry "two";
}
```
```
tests/invalid/03_integer_required.bflow:4:11: syntax error: unexpected string "two"
        retry "two";
              ^
  expected: a number
```
**Fix:** `retry 2;`

**Make / CMake:** neither has an integer type; every value is text. A wrong value like `two` is only noticed, if ever, when some command tries to use it.
**Lesson:** typed values (MK4, CM2).

### 04: Keyword used as a name
**Tests:** reserved words (`run`, `target`, `task` ...) cannot be names.

```
task run {
    run "make";
}
```
```
tests/invalid/04_keyword_as_name.bflow:3:6: syntax error: unexpected 'run'
    task run {
         ^
  expected: a name
```
**Fix:** choose a different name, e.g. `task build_all { run "make"; }`. A name that only *starts* with a keyword, like `runner`, is fine (see valid test 04).

**Make:** any name is allowed, but if a file with the same name exists (e.g. a folder called `test`), the rule silently stops running unless it is listed under `.PHONY` (MK3).
**CMake:** has reserved target names too, e.g. `all`, `clean`, `test`, `install` (policy CMP0037). For example, `add_custom_target(test ...)` is an error when testing is enabled.
**Lesson:** reserved words are normal in programming languages. Ours are checked by the grammar, and the error says that a name was expected.

### 05: Target without a type
**Tests:** gap G3. A target must say whether it is an `executable` or a `library`, in its header.

```
target app {
    sources ["main.cpp"];
}
```
```
tests/invalid/05_target_without_type.bflow:3:12: syntax error: unexpected '{'
    target app {
               ^
  expected: ':'
```
**Fix:** `target app : executable { sources ["main.cpp"]; }`

**Make:** has no concept of a type. Whether the output is a library or a program depends only on the command in the recipe (`ar rcs ...` vs `g++ -o ...`), which a reader has to interpret.
**CMake:** the type is in the command name (`add_library` vs `add_executable`), so CMake does require it too.
**Lesson:** we match CMake here, and improve on Make by making the type explicit and required by the grammar.

### 06: Unknown target type
**Tests:** only the fixed words `executable` and `library` are allowed after `:`.

```
target app : program {
    sources ["main.cpp"];
}
```
```
tests/invalid/06_unknown_target_type.bflow:3:14: syntax error: unexpected name 'program'
    target app : program {
                 ^
  expected: 'executable', 'library'
```
**Fix:** `target app : executable { ... }`

**CMake:** in `add_library(core WEIRD x.cpp)`, any word that is not a known keyword is treated as a **source file name**. The mistake is reported later as a missing source file instead of a wrong type.
**Lesson:** the error lists exactly which words are allowed.

### 07: Task given a type
**Tests:** a task is an **action, never a file**, so it cannot have `: executable`.

```
task tests : executable {
    run "./app --test";
}
```
```
tests/invalid/07_task_with_type.bflow:3:12: syntax error: unexpected ':'
    task tests : executable {
               ^
  expected: '{'
```
**Fix:** `task tests { run "./app --test"; }`

**Make:** files and actions use the **same** rule syntax. `tests:` is treated as a file unless you remember `.PHONY: tests` (MK3).
**CMake:** uses a separate command (`add_custom_target`), so actions are distinguished, but a custom target is still listed alongside the file-producing targets.
**Lesson:** this is problem **MK3**. In BuildFlow, `target` and `task` are different constructs, and the grammar enforces it.

### 08: Wrong guard action
**Tests:** each construct has its own allowed values. `stop` belongs to workflows; a guard allows only `block` or `warn`.

```
guard release_gate {
    require [tests];
    on_failure stop;
}
```
```
tests/invalid/08_guard_wrong_action.bflow:5:16: syntax error: unexpected 'stop'
        on_failure stop;
                   ^
  expected: 'block', 'warn'
```
**Fix:** `on_failure block;` (or `warn`)

**Make / CMake:** have no release-guard concept. The closest is a dependency: `release: tests` in Make, or `add_dependencies(release tests)` in CMake. There is nothing like "block vs warn" to check.
**Lesson:** the same field name (`on_failure`) allows different values depending on context, and LALR handles this without conflicts.

### 09: Missing project block
**Tests:** every file must start with exactly one `project` block.

```
target app : executable {
    sources ["main.cpp"];
}
```
```
tests/invalid/09_missing_project.bflow:2:1: syntax error: unexpected 'target'
    target app : executable {
    ^
  expected: 'project'
```
**Fix:** add `project p { }` as the first declaration.

**Make:** has no project concept.
**CMake:** a missing `project()` gives only a **warning** ("No project() command is present") and CMake continues.
**Lesson:** our grammar makes the project header mandatory (`<program> ::= <project-decl> <decl-list>`).

### 10: Unclosed block
**Tests:** every `{` needs a matching `}`.

```
target app : executable {
    sources ["main.cpp"];
                                 <- file ends, '}' missing
```
```
tests/invalid/10_unclosed_block.bflow:4:26: syntax error: unexpected end of file
        sources ["main.cpp"];
                             ^
  expected: 'defines', 'depends', 'description', 'flags', 'includes', 'sources', '}'
```
**Fix:** add `}` at the end.

**Make:** an `ifeq` without `endif` gives `*** missing 'endif'.  Stop.`
**CMake:** an `if()` without `endif()` gives `Flow control statements are not properly nested.`
**Lesson:** the "expected" list is useful in itself. It shows every field allowed in a target, plus `}`.

### 11: Unterminated string
**Tests:** a lexical error. A string must close on the same line.

```
task tests {
    run "./app --test;
}
```
```
tests/invalid/11_unterminated_string.bflow:4:9: syntax error: unexpected character '"'
        run "./app --test;
            ^
  hint: a string is missing its closing quote (strings cannot span lines)
```
**Fix:** `run "./app --test";`

**Make:** Make makes only a few changes to a recipe before handing it to the shell, so quotes are left for the shell. The mistake is reported **only when the recipe runs**, by the shell, possibly halfway through a build.
**CMake:** reports `Parse error. Function missing ending ")"` when configuring (CMake's own test suite shows this for an unterminated string).
**Lesson:** this error comes from the **lexer** (characters to tokens), not the parser. That is why it gives a hint instead of an expected-token list.

### 12: Trailing comma
**Tests:** list syntax is `[a, b]`; a comma must be followed by another item.

```
workflow ci {
    steps [app, tests,];
}
```
```
tests/invalid/12_trailing_comma.bflow:4:23: syntax error: unexpected ']'
        steps [app, tests,];
                          ^
  expected: a name
```
**Fix:** `steps [app, tests];`

**Make / CMake:** no comparable case. (We could not confirm in the official docs what CMake does with a trailing `;`, so we make no claim about it.)
**Lesson:** this follows directly from `<idents> ::= IDENT | IDENT "," <idents>`: after a comma, the grammar requires another IDENT.

### 13: depends given strings instead of names
**Tests:** `depends` refers to **other targets by name** (IDENT), not to files (STRING).

```
target app : executable {
    depends ["core"];
}
```
```
tests/invalid/13_depends_on_strings.bflow:4:14: syntax error: unexpected string "core"
        depends ["core"];
                 ^
  expected: ']', a name
```
**Fix:** `depends [core];` (no quotes), with `core` declared as a target.

**CMake:** `target_link_libraries(app PRIVATE core)` accepts either a target name **or** a plain library name. If you misspell the target (`cor`), CMake assumes it is a system library and the error only appears at **link time** (`cannot find -lcor`).
**Lesson:** names and file paths are different token kinds in BuildFlow. **Honest limit:** checking that `core` actually *exists* is a semantic check that our grammar does not do (see [02_grammar_explained.md](02_grammar_explained.md) §6).

### 14: Make syntax pasted into BuildFlow
**Tests:** Make's `target: prerequisites` + TAB recipe is not BuildFlow.

```
app: main.cpp
	g++ main.cpp -o app
```
```
tests/invalid/14_make_syntax.bflow:3:1: syntax error: unexpected name 'app'
    app: main.cpp
    ^
  expected: 'guard', 'profile', 'target', 'task', 'workflow', end of file
```
**Fix:** `target app : executable { sources ["main.cpp"]; }`

**Lesson:** at the top level only the five declaration keywords are allowed, and the error lists them. Good for the demo: "this is what the Make rule looks like in BuildFlow".

### 15: Invalid optimize level
**Tests:** `optimize` accepts only `none`, `speed` or `size`.

```
profile release {
    optimize fast;
}
```
```
tests/invalid/15_bad_optimize_level.bflow:4:14: syntax error: unexpected name 'fast'
        optimize fast;
                 ^
  expected: 'none', 'size', 'speed'
```
**Fix:** `optimize speed;`

**Make:** you write raw compiler flags (`-O2`, `-Ofast`), which are only checked by the compiler when it runs.
**CMake:** the `CMAKE_BUILD_TYPE` documentation says custom build types are allowed, so a name like `Fast` is not rejected as a typo.
**Lesson:** this is problem **MK5 / CM7**. Profile values are checked by the grammar, not discovered as a slow build later.

---

## Summary table (use it in the report and the slides)

| # | Mistake | BuildFlow | Make | CMake |
|---|---|---|---|---|
| 01 | Missing terminator | Parse error, exact token | `missing separator` (tabs) | Parse error |
| 02 | Single value instead of a list | **Parse error** | Not possible to express | Found later: missing source file |
| 03 | Text instead of a number | **Parse error** | No number type | No number type |
| 04 | Reserved word as a name | Parse error | Silent `.PHONY` problem | Error (CMP0037) |
| 05 | Target without a type | **Parse error** | No type concept | Required (command name) |
| 06 | Unknown target type | **Parse error** | No type concept | Treated as a file name, found later |
| 07 | Action written as a file | **Parse error** | Silent unless `.PHONY` | Separate command |
| 08 | Wrong action value | **Parse error** | No concept | No concept |
| 09 | No project header | Parse error | No concept | Warning only |
| 10 | Unclosed block | Parse error | `missing 'endif'` | Nesting error |
| 11 | Unterminated string | Lexer error + hint | Shell error **at run time** | Parse error |
| 12 | Trailing comma | Parse error | n/a | n/a |
| 13 | String instead of a target name | **Parse error** | n/a | Found later, **at link time** |
| 14 | Make syntax | Parse error | (valid Make) | n/a |
| 15 | Unknown optimisation level | **Parse error** | Compiler decides | Allowed (custom build types) |

**The message for the report:** in Make and CMake, many of these mistakes are found **late**: at generate time, at link time, while the build runs, or never. In BuildFlow they are **syntax errors**, found immediately, with the line, the column and the allowed alternatives. The bold cells are the cases where BuildFlow catches something earlier than at least one of the other tools.
