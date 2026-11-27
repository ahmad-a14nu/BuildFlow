# BuildFlow: Problem Analysis and Scope Decision

**Status:** APPROVED on 27 Nov 2026 by Ahmad Ali
**Who should read this:** all group members (Ahmad Ali, Sultan Faizan, Muhammad Umar)
**Why this file exists:** it records *what* we decided about the language and *why*, so each of us can explain and defend it in the report, presentation and viva.

---

## 1. The two tools we are improving on

### 1.1 GNU Make (1976, Stuart Feldman, Bell Labs)

**What it is for:** describing *files* and how to produce them. A rule says "this output depends on these inputs; here is the shell command that builds it". Make compares file timestamps and reruns only the commands whose output is out of date.

```make
app: main.o core.o
	g++ main.o core.o -o app        # this line MUST start with a TAB

main.o: main.cpp core.h
	g++ -c main.cpp
```

**Where it is used:** older C and C++ projects, the Linux kernel, embedded firmware. Many Python and Go repos also use it as a simple task runner (`make test`, `make deploy`).

**Strengths**
- The idea is tiny: target, prerequisites, recipe. You can learn it in ten minutes.
- It is installed on almost every Unix machine.
- It works with any language, because a recipe is just a shell command.
- It rebuilds only what changed, and `make -j` runs jobs in parallel.

### 1.2 CMake (2000, Kitware)

**What it is for:** it is a build-system *generator*. You describe the project once, and CMake writes Makefiles, Ninja files or Visual Studio projects for each platform.

```cmake
cmake_minimum_required(VERSION 3.20)
project(Demo LANGUAGES CXX)
add_library(core core.cpp)
add_executable(app main.cpp)
target_link_libraries(app PRIVATE core)
```

**Where it is used:** it is the standard for C and C++ today. LLVM, Qt 6, OpenCV and KDE use it, and so do most IDEs (CLion, VS Code, Visual Studio).

**Strengths**
- It is cross-platform: one description works on Windows, Linux and macOS.
- Targets are named and typed (library or executable).
- `find_package` gives access to a large ecosystem of libraries.
- It comes with testing (CTest) and packaging (CPack).

**How the two relate:** Make is the low-level engine. CMake is a higher-level layer that often *produces* Makefiles.

---

## 2. Where they hurt: the problem analysis

### 2.1 How we sorted the problems

Our deliverable is a **language plus a parser** (the professor confirmed: parse only, no translation). So we sorted every problem by what our project can actually fix:

| Class | Meaning | What we do with it |
|---|---|---|
| **S** (syntax) | The grammar fixes it, and a parser test can prove it | **IN SCOPE.** This is our main argument |
| **M** (model) | The language can express it, but checking it needs a semantic pass | Mention it in the design; possible bonus (semantic checker) |
| **R** (runtime) | Only a running build tool could fix it | **OUT OF SCOPE.** We say so honestly |

The rule this gives us: **only claim what the grammar enforces.**

### 2.2 GNU Make issues

| # | Issue | Class | Honest counter-point (expect this in the viva) |
|---|---|---|---|
| MK1 | A recipe line must start with a TAB. A space gives "missing separator", and you cannot see the difference | S | GNU Make 3.82+ has `.RECIPEPREFIX`, but it is opt-in and rarely used |
| MK2 | Cryptic automatic variables `$@ $< $^ $?` | S | Short once you learn them |
| MK3 | No difference between a file and an action. `test` and `clean` need `.PHONY`, or a stray file named `test` breaks them | S | `.PHONY` exists, but it is easy to forget |
| MK4 | Every value is an untyped string: no executable vs library, no list vs single value | S | |
| MK5 | No built-in debug/release profiles; people use ad-hoc variables | S/M | |
| MK6 | Header dependencies are not tracked automatically (workaround: `gcc -MMD -MP`) | R | |
| MK7 | Recipes are raw shell commands, so Makefiles depend on the platform | M/R | |
| MK8 | Recursive make gives an incomplete dependency graph (Miller, 1998, "Recursive Make Considered Harmful") | R | |
| MK9 | Rebuild decisions use timestamps only, not file content | R | |

### 2.3 CMake issues

| # | Issue | Class | Honest counter-point |
|---|---|---|---|
| CM1 | Several ways to do one thing: old directory-wide commands (`include_directories`) beside modern target ones (`target_include_directories`) | S | "Modern CMake" guides recommend the target-based style only |
| CM2 | Everything is a string; lists are strings separated by `;`; quoting rules surprise people | S | |
| CM3 | `if()` dereferences variables automatically, and the behaviour depends on policies (e.g. CMP0054) | S/M | Policies fix it per project |
| CM4 | Command names ignore case, but variable names do not | S | |
| CM5 | Written as a sequence of commands, although a build is really a description | S | |
| CM6 | Generator expressions `$<...>` are cryptic | S | They are powerful and needed for multi-config builds |
| CM7 | Confusion between `CMAKE_BUILD_TYPE` (single-config) and `--config` (multi-config) | S/M | `CMakePresets.json` (3.19+) partly addresses profiles |
| CM8 | Three stages (configure, generate, build); errors appear at configure time | R | |
| CM9 | Scoping rules for function, directory and cache variables | M | |

### 2.4 Problems both tools share

| # | Issue | Class |
|---|---|---|
| X1 | Test, package and deploy steps are second-class: phony targets, `add_custom_target`, or CI YAML | S |
| X2 | No way to declare release preconditions; they live in CI scripts | M (weak: arguably CI's job) |
| X3 | "Why does this target exist / why was it rebuilt" is answered by tools at run time (`make --trace`, `ninja -d explain`) | R |

---

## 3. The decision: BuildFlow scope (APPROVED)

### 3.1 Constructs

| Construct | Purpose | Fields |
|---|---|---|
| `project` | Project metadata | `language`, `version` |
| `profile` | Named build settings (debug, release) | optimisation, warnings, flags |
| `target` | Something that **produces an output**. Type is in the header: `target app : executable { ... }` | `sources`, `depends`, `includes`, `defines`, `flags`, `description` |
| `task` | An **action**, never a file | `run`, `after`, `description` |
| `workflow` | An ordered pipeline | `steps`, `profile`, `on_failure stop \| continue` |
| `guard` (small) | Release precondition | `require [tasks]`, `on_failure block \| warn` |

The grammar is frozen in [../parser/grammar/buildflow.bnf](../parser/grammar/buildflow.bnf) and explained rule by rule in [02_grammar_explained.md](02_grammar_explained.md).

**Change after review (27 Nov):** the target type moved into the header (`target app : executable { ... }`), so the grammar itself rejects a target with no type (gap G3). Platform-specific settings (G1) and external libraries (G2) are recorded as limitations / future work.

### 3.2 Rules the grammar enforces

1. **One block form everywhere:** `keyword name { field value; }`
2. **Typed values:** string, list, integer, boolean and fixed keywords are different things to the parser.
3. **Whitespace never matters:** tabs and spaces are interchangeable.

### 3.3 How each problem maps to a feature and to parser evidence

| Problem | BuildFlow answer | Parser evidence for the report |
|---|---|---|
| MK1 tabs | `{ }` and `;`; whitespace ignored | The same file parses with tabs or spaces |
| MK2 cryptic symbols | Named fields: `sources`, `depends`, `run` | Readability comparison |
| MK3 file vs action | `target` produces output (type required); `task` is an action | `target app { }` with no type is rejected; `task t : executable { }` is rejected |
| MK4 / CM2 everything is a string | Typed values | `sources "x.cpp";` rejected (list required); `retry "two";` rejected (integer required) |
| CM1 / CM5 many ways, imperative | One declarative block form | Orthogonality argument (Sebesta) |
| MK5 / CM7 profiles | First-class `profile` | `profile debug { ... }` accepted |
| X1 tasks second-class | `task` and `workflow` | Workflow sample accepted |
| X2 release checks | Small `guard` | `guard` with a bad `on_failure` value rejected |

### 3.4 What we dropped, and why

- **`explain` is dropped.** "Why was this rebuilt?" is something a tool answers while it runs, and that already exists (`ninja -d explain`, `make --trace`). In a parse-only project it would just be a structured comment, which is easy to attack. A `description "..."` field on targets and tasks replaces it.
- **`guard` is kept, but small and with modest claims.** Release checks are usually the CI system's job. Our argument is only: *"BuildFlow lets you declare build intent next to the build itself."* We do not claim to enforce anything.

### 3.5 Out of scope (say this openly in the report)

Header dependency tracking, recursive builds, content hashing vs timestamps, and actually running or translating builds. These are R-class problems: a parser cannot address them, and the project brief does not ask for it.

---

## 4. Defence: questions we should be ready for

| Likely question | Our answer |
|---|---|
| "Meson is already readable. Why BuildFlow?" | Meson is a strong precedent and we cite it openly. Meson uses function calls in a programming language; BuildFlow is purely declarative. BuildFlow also makes profiles, tasks and workflows first-class, all in one block style. |
| "GNU Make has `.RECIPEPREFIX`, so tabs are solved." | It is opt-in and rarely used; the default still requires a tab. Our grammar removes the problem by design. |
| "CMake Presets already handle profiles." | Presets live in a separate JSON file (CMake 3.19+). In BuildFlow, profiles are part of the language. |
| "Does your tool track header dependencies?" | No. That is a runtime problem (class R). BuildFlow is a specification language, and the brief asks for a parser only. |
| "Isn't `guard` just CI?" | Mostly, yes. We only claim that it lets you declare intent next to the build. We do not claim to enforce it. |
| "Your files are longer than Meson's." | True for tiny builds. We trade a little length for explicit, typed fields and one consistent form. The readability and writability section says this openly. |

---

## 5. What happens next

1. Local setup: Python, `pip install lark`, a hello-grammar test, Overleaf for LaTeX
2. Strict BNF for the constructs above, then freeze it
3. Lark grammar plus `parser.py`, with valid and invalid tests
4. LaTeX report using the parser output as evidence (due 27 Nov 2026)

Every source cited in the report must be real and checkable (official docs or published papers).
