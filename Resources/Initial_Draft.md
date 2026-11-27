# Theory of Programming Languages

**BuildFlow**

**Submitted by:**
Ahmed Ali 25L-7809
Sultan Faizan 26L-7813
Muhammad Umar 26L-7816

**Submitted To**
Dr. Farooq Ahmed

School of Computing
**FAST National University**
**Lahore, Pakistan**
November 2026

---

## Contents

* **1 Introduction and Domain Overview** — 1
  * 1.1 Project Objective — 1
  * 1.2 Domain Concepts, Stakeholders and Tasks — 1
  * 1.3 A Simple Build Process — 1
* **2 Literature Review: Existing Build Languages** — 1
  * 2.1 GNU Make — 1
  * 2.2 CMake — 1
  * 2.3 Meson — 2
  * 2.4 Bazel — 2
  * 2.5 Gradle — 2
* **3 Proposed DSL: BuildFlow** — 2
  * 3.1 Syntax Design — 2
  * 3.2 How the Components Fit Together — 3
  * 3.3 Example Program — 3
* **4 Syntax Comparison and Proposed Contributions** — 3
  * 4.1 A Common Build Target in Different Languages — 3
  * 4.2 What Is Stronger at the Syntax Level? — 4
  * 4.3 Feature Coverage Comparison — 4
* **5 Evaluation: Readability and Writability** — 5
  * 5.1 Readability — 5
  * 5.2 Writability — 5
* **6 BNF Grammar and Parser Design** — 6
  * 6.1 BNF and Lexical Rules — 6
  * 6.2 Parser Implementation and Demonstration — 6
* **7 Conclusion** — 6
* **A Complete BuildFlow 1.0 BNF Grammar** — 7
  * A.1 Lexical Conventions — 7

---

# 1 Introduction and Domain Overview

## 1.1 Project Objective

BuildFlow is a proposed domain-specific language (DSL) for **Software Build Management Systems**. It provides one readable syntax for build targets, dependencies, configurations, tasks, workflows, release requirements, and explanations. The goal is to design its syntax, write the BNF grammar, and recognize valid programs with a parser.

## 1.2 Domain Concepts, Stakeholders and Tasks

A build system turns source files into outputs (such as libraries or executables), determines dependencies, and coordinates operations such as tests and release preparation.

Table 1: Stakeholders, roles and typical tasks

| Stakeholder | Tasks in build management |
| :--- | :--- |
| Developer | Define source files, targets, dependencies and build profiles. |
| Tester | Define test commands and expected task ordering. |
| Build/Release Engineer | Specify workflows, conditions and release checks. |
| Maintainer | Read configurations and understand why components are built. |

**Motivation:** Existing systems are powerful, but they express related concepts using rules, functions or task APIs. BuildFlow explores a simpler *consistent specification syntax*; it is not claimed to be a replacement for mature build tools.

## 1.3 A Simple Build Process

In a typical project, the developer first lists the source files, then defines which files or libraries depend on others. The build tool uses this information to produce the application. Tests may run after the build, and release checks may run before delivery. BuildFlow gives each of these ideas a separate, clearly named declaration.

# 2 Literature Review: Existing Build Languages

Five related languages are considered. Their basic notation, strengths and limitations motivate the proposed design.

## 2.1 GNU Make

Make describes a target followed by prerequisites and a tab-indented command recipe [?].

```
app: main.cpp
    g++ main.cpp -o app
```

It is concise for rule-based builds. However, recipe indentation and shell commands are less self-describing for beginners.

## 2.2 CMake

CMake uses commands to create targets and connect libraries [?].

```
project(Demo LANGUAGES CXX)
add_executable(app main.cpp)
```

It has clear target operations but requires knowledge of CMake commands, scopes and configuration options.

## 2.3 Meson

Meson uses relatively simple, high-level function calls [?].

```
project('Demo', 'cpp')
executable('app', 'main.cpp')
```

Meson is already very readable and often shorter than BuildFlow for basic compilation. It is an important benchmark for writability.

## 2.4 Bazel

Bazel uses declarative Starlark rule calls and dependency labels [?].

```
cc_binary(name = "app", srcs = ["main.cpp"])
```

Its build rules are explicit and suitable for complex projects, although users must learn package labels and rule-specific attributes.

## 2.5 Gradle

Gradle supports task-based configuration through Kotlin or Groovy DSLs [?].

```
tasks.register("tests") {
    dependsOn("build")
}
```

It provides flexible build automation, but its underlying language and APIs add concepts that a beginner must learn.

Table 2: Literature review summary

| Language | Typical syntax | Main insight for BuildFlow |
| :--- | :--- | :--- |
| GNU Make | Target : prerequisites + recipe | Explicit dependencies are useful; special recipe rules can be avoided. |
| CMake | Function-style commands | Targets should be clearly named and typed. |
| Meson | Short function calls | Simple syntax is essential; verbosity must be justified. |
| Bazel | Declarative rules + labels | Structured fields communicate requirements. |
| Gradle | Task DSL and dependencies | Tasks and workflows are worth representing directly. |

# 3 Proposed DSL: BuildFlow

## 3.1 Syntax Design

A BuildFlow file starts with one `project` block. Named declarations use `keyword name { ... };` fields end in semicolons. Strings use quotation marks, lists use square brackets, and `//` introduces comments.

Table 3: BuildFlow's seven supported constructs

| Construct | Purpose and example field |
| :--- | :--- |
| `project` | Project metadata: `language "cpp";` |
| `profile` | Named build settings: `cache true;` |
| `target` | Output and dependencies: `depends [core];` |
| `task` | Custom operation: `retry 2;` |
| `workflow` | Ordered stages: `steps [app, tests];` |
| `guard` | Release preconditions: `require [tests];` |
| `explain` | Target description: `purpose "Main app";` |

## 3.2 How the Components Fit Together

A `project` identifies the software, while a `target` describes what to build. A `profile` selects settings such as optimization. A `task` describes an operation, and a `workflow` gives its order. Finally, `guard` states release requirements and `explain` records the purpose of a target. All seven use the same block-and-field style, which makes the syntax easier to learn.

## 3.3 Example Program

```
project "Demo" { language "cpp"; version "1.0"; }
profile release { optimize "speed"; cache true; }
target core { type library; sources ["core.cpp"]; }
target app {
    type executable;
    sources ["main.cpp"];
    depends [core];
}
task tests { after [app]; run "./app --test"; retry 2; timeout 60; }
workflow ci { profile release; steps [app, tests]; on_failure stop; }
guard release_gate {
    for release;
    require [tests];
    checks [clean_git, locked_dependencies];
    on_failure block;
}
explain app {
    purpose "Build the main executable";
    show [dependencies, rebuild_reasons];
}
```

# 4 Syntax Comparison and Proposed Contributions

## 4.1 A Common Build Target in Different Languages

The same basic task—declare an executable built from `main.cpp`—looks like this:

Table 4: Side-by-side target notation

| Language | Syntax (simplified) |
| :--- | :--- |
| GNU Make | `app: main.cpp` followed by an indented compiler command |
| CMake | `add_executable(app main.cpp)` |
| Meson | `executable('app', 'main.cpp')` |
| Bazel | `cc_binary(name="app", srcs=["main.cpp"])` |
| Gradle | Custom `Exec` task or a native software plugin |
| BuildFlow | `target app { type executable; sources ["main.cpp"]; }` |

BuildFlow uses more text than Meson in this example but makes the meaning of each field explicit.

## 4.2 What Is Stronger at the Syntax Level?

The most distinctive aspect is **first-class grammar constructs for policies and explanations**, combined with one block style for targets and workflows.

```
guard release_gate {
    for release;
    require [tests];
    checks [clean_git];
    on_failure block;
}
explain app {
    purpose "Build the application";
    show [dependencies, rebuild_reasons];
}
```

The `guard` and `explain` blocks make these intentions visible directly in the source. Other languages can express similar ideas through scripts, custom tasks, or diagnostic tools. **The ideas are not unique;** BuildFlow's proposal is a simple, unified syntax for expressing them.

For example, the `guard` declaration says that the `tests` task is required for a release and that a failed check should block it. The `explain` declaration tells a reader why `app` exists and what information would be useful when investigating its dependencies. Both intentions can be understood without reading a long script.

**Why this matters for the parser:** `guard` and `explain` have their own grammar rules. The parser can recognize their structure and reject misspelled fields or incorrect values. It does not execute checks or generate explanations.

## 4.3 Feature Coverage Comparison

Table 5: Existing mechanisms versus BuildFlow declarations

| Feature | Typical existing approach | BuildFlow syntax |
| :--- | :--- | :--- |
| Targets and dependencies | Rules, functions or plugins | `target`, `depends` |
| Build configuration | Presets, flags, properties | `profile` |
| Tasks / ordering | Recipes, custom targets or task dependencies | `task`, `workflow` |
| Cache preference | Backend settings or built-in caching | `cache true/false;` |
| Release checks | Custom policies, commands or scripts | `guard` |
| Explanations | Logs, tracing or queries | `explain` |

These are syntactic declarations. The submitted grammar/parser would not itself implement caching, building, or policy enforcement.

# 5 Evaluation: Readability and Writability

## 5.1 Readability

Readability means how easily a reader understands the meaning of the configuration. BuildFlow uses explicit words such as `sources`, `depends`, `require`, and `purpose`. For example:

```
target app {
    type executable;
    sources ["main.cpp"];
    depends [core];
}
```

It is clear that `app` is an executable that uses `core`, without first learning a specialized dependency-label format.

## 5.2 Writability

Writability means how easily users write a correct specification. BuildFlow's repeated block pattern reduces the number of forms to remember, but its explicit fields require extra typing compared with a concise Meson statement:

```
executable('app', 'main.cpp')
```

Thus BuildFlow aims to be *consistent for mixed specifications*, not necessarily shortest for every build task.

A second example is a test step. In BuildFlow, `task tests` groups its command, retry count, and timeout in one place. Gradle can describe similar steps with task APIs, but its exact syntax depends on the chosen task type. BuildFlow is therefore easier to scan for these particular fields, even if it is not shorter overall.

Table 6: Qualitative readability and writability comparison (design-based)

| Language | Readability | Writability |
| :--- | :--- | :--- |
| GNU Make | Compact but recipes have conventions | Short for simple rules |
| CMake | Named commands; more vocabulary | Efficient for C/C++ targets |
| Meson | Clear, high-level notation | Often shortest for ordinary builds |
| Bazel | Explicit rule attributes | Requires rule/label knowledge |
| Gradle | Readable with DSL familiarity | Flexible, larger API |
| **BuildFlow** | **Clear fields and repeated structure** | **Consistent, sometimes verbose** |

These are reasoned evaluations of syntax examples, not results from a controlled user study. BuildFlow's potential reliability benefit is early detection of malformed declarations; verifying referenced targets and task dependencies would need semantic checks beyond the basic parser.

To evaluate these claims more fairly, students could be asked to read a target definition and write a small test workflow in each language. Comparing correct answers, writing time, and syntax mistakes would provide evidence beyond personal opinion.

# 6 BNF Grammar and Parser Design

## 6.1 BNF and Lexical Rules

The full BNF in Appendix A defines every permitted construct. Terminals are quoted words/symbols, nonterminals appear in angle brackets, and $\varepsilon$ denotes the empty production. The lexer distinguishes identifiers, quoted strings, and integer literals.

## 6.2 Parser Implementation and Demonstration

Using ANTLR4 (or Bison/Yacc), the implementation should: (1) tokenize `.bflow` input, (2) parse declarations according to the BNF, and (3) report syntax errors with line numbers. The goal is to **recognize syntax**, not execute the statements.

Table 7: Proposed valid/invalid parser tests

| Input after a valid project declaration | Expected result |
| :--- | :--- |
| `target app { type executable; }` | Accept |
| `target app { type executable }` | Reject: missing `;` |
| `target app { sources "x.cpp"; }` | Reject: list required |
| `task tests { retry "two"; }` | Reject: integer required |

The grammar accepts empty blocks and repeated fields; it does not check whether identifiers exist, dependency cycles, or runtime rules. Those are semantic checks outside the current syntax-only scope.

**Demo idea:** Show one valid `.bflow` file, then remove a semicolon or a closing bracket and run the parser again. The change from accepted input to a syntax error demonstrates that the BNF rules are being applied.

# 7 Conclusion

BuildFlow meets the course's design goal by proposing a small DSL, a complete BNF grammar, a parser-oriented implementation plan, and an evaluation against existing build languages. Its strongest syntax choices are named `guard` and `explain` declarations plus one consistent block form for project, target, task and workflow specifications. Its advantage is *syntactic clarity for selected requirements*, not more execution features than established tools.

# A Complete BuildFlow 1.0 BNF Grammar

The following productions are the same as those in the BuildFlow starter grammar, with long alternatives wrapped for readability.

```
<program> ::= <project-declaration> <declaration-list>
<declaration-list> ::= <declaration> <declaration-list> | ε
<declaration> ::= <profile-declaration>
    | <target-declaration>
    | <task-declaration>
    | <workflow-declaration>
    | <guard-declaration>
    | <explain-declaration>

<project-declaration> ::= "project" STRING "{" <project-fields> "}"
<project-fields> ::= <project-field> <project-fields> | ε
<project-field> ::= "language" STRING ";" | "version" STRING ";"

<profile-declaration> ::= "profile" IDENT "{" <profile-fields> "}"
<profile-fields> ::= <profile-field> <profile-fields> | ε
<profile-field> ::= "optimize" STRING ";" | "warnings" STRING ";" | "cache" <boolean> ";"

<target-declaration> ::= "target" IDENT "{" <target-fields> "}"
<target-fields> ::= <target-field> <target-fields> | ε
<target-field> ::= "type" <target-type> ";"
    | "sources" <string-list> ";"
    | "depends" <identifier-list> ";"
    | "output" STRING ";"
    | "platforms" <identifier-list> ";"
    | "cache" <boolean> ";"
<target-type> ::= "executable" | "library"

<task-declaration> ::= "task" IDENT "{" <task-fields> "}"
<task-fields> ::= <task-field> <task-fields> | ε
<task-field> ::= "after" <identifier-list> ";"
    | "run" STRING ";"
    | "retry" INTEGER ";"
    | "timeout" INTEGER ";"

<workflow-declaration> ::= "workflow" IDENT "{" <workflow-fields> "}"
<workflow-fields> ::= <workflow-field> <workflow-fields> | ε
<workflow-field> ::= "profile" IDENT ";"
    | "steps" <identifier-list> ";"
    | "on_failure" <workflow-action> ";"
<workflow-action> ::= "stop" | "continue"

<guard-declaration> ::= "guard" IDENT "{" <guard-fields> "}"
<guard-fields> ::= <guard-field> <guard-fields> | ε
<guard-field> ::= "for" IDENT ";"
    | "require" <identifier-list> ";"
    | "checks" <identifier-list> ";"
    | "on_failure" <guard-action> ";"
<guard-action> ::= "block" | "warn"

<explain-declaration> ::= "explain" IDENT "{" <explain-fields> "}"
<explain-fields> ::= <explain-field> <explain-fields> | ε
<explain-field> ::= "purpose" STRING ";" | "show" <identifier-list> ";"

<identifier-list> ::= "[" <optional-identifiers> "]"
<optional-identifiers> ::= <identifiers> | ε
<identifiers> ::= IDENT <more-identifiers>
<more-identifiers> ::= "," IDENT <more-identifiers> | ε

<string-list> ::= "[" <optional-strings> "]"
<optional-strings> ::= <strings> | ε
<strings> ::= STRING <more-strings>
<more-strings> ::= "," STRING <more-strings> | ε

<boolean> ::= "true" | "false"
```

## A.1 Lexical Conventions

```
IDENT   = [A-Za-z_][A-Za-z_0-9]*, excluding reserved words
STRING  = double-quoted text with standard escapes
INTEGER = [0-9]+
COMMENT = // to end of line (ignored)
SPACE   = spaces, tabs, and newlines (ignored)
```