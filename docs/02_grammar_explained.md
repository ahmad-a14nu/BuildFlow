# BuildFlow Grammar Explained: From Zero to Our Grammar

**Status:** grammar FROZEN as v1.0 on 27 Nov 2026
**Who should read this:** all group members, including anyone who has **never written a grammar**.

**How to use this file**

| If you... | Read |
|---|---|
| don't know what a grammar is | **Part 1** (grammars from zero, in small steps) |
| know grammars, but not how we built ours | **Part 2** (the recipe we followed) |
| want to see Make vs CMake vs BuildFlow | **Part 3** (each construct: Make code, CMake code, our code, our grammar, explanation) |
| need numbers for the report | **Part 4** (the same project in all three, measured) |

Related files:
- [01_problem_analysis_and_scope.md](01_problem_analysis_and_scope.md): **why** we designed it this way (problem codes MK1, CM2, X1 ...)
- [03_test_cases_explained.md](03_test_cases_explained.md): every parser test, with fixes
- [../parser/grammar/buildflow.bnf](../parser/grammar/buildflow.bnf): the master grammar (printed in the report)
- [samples/](samples/): the same project in Make, CMake and BuildFlow

---

# Part 1: Grammars from zero

## 1.1 What is a grammar?

Think of English. The sentence **"Ali eats rice."** follows a pattern:

```
sentence = subject + verb + object + "."
```

The sentence **"Eats rice Ali."** uses the same words, but breaks the pattern, so we call it *ungrammatical*.

A **grammar** is a precise list of such patterns. It decides, for any text, whether the text is **well-formed** or not.

Programming languages work the same way. In C, `x = 5;` is well-formed but `x = ;` is not. A computer cannot "feel" what's right, so the rules must be written down exactly. That written-down set of rules **is** the grammar.

**Important: a grammar checks form, not meaning.**
The linguist Noam Chomsky's famous example, *"Colorless green ideas sleep furiously"*, is grammatically perfect but means nothing. Likewise, our grammar accepts `depends [ghost];` even if no target `ghost` exists. The *form* is right; the *meaning* is checked by a later step called **semantic analysis** (see §1.10).

## 1.2 Where are grammars used?

Everywhere text has to be understood by a program:

| Where | What the grammar does there |
|---|---|
| **Compilers and interpreters** (C, Java, Python) | Decide whether your code is valid before running it. "SyntaxError" means "your text broke the grammar". |
| **Data formats** (JSON, XML, YAML) | `{"a": 1,}` is rejected by JSON because its grammar does not allow a trailing comma. |
| **Query languages** (SQL) | `SELECT name FROM users WHERE` is rejected: the grammar expects a condition after `WHERE`. |
| **Build files** (Make, CMake) | Make and CMake each have a grammar. CMake's manual (`cmake-language(7)`) even writes its syntax as grammar rules. |
| **Editors and IDEs** | Syntax colouring, red underlines and auto-complete all use the grammar. |
| **Our project** | BuildFlow's grammar decides which `.bflow` files are valid, and our parser applies it. |

## 1.3 The four pieces of every grammar

| Piece | Plain meaning | English example | BuildFlow example |
|---|---|---|---|
| **Terminal** (token) | A basic word or symbol that appears in the text as is | `Ali`, `eats`, `.` | `target`, `{`, `;`, `"main.cpp"` |
| **Non-terminal** | A *concept* made of smaller pieces; it never appears in the text itself | *subject*, *sentence* | `<target-decl>`, `<string-list>` |
| **Rule** (production) | "This concept is made of these pieces" | *sentence = subject verb object "."* | `<boolean> ::= "true" \| "false"` |
| **Start symbol** | The concept for "a whole valid text" | *sentence* | `<program>` |

## 1.4 How a computer uses a grammar (lexer, then parser)

Reading code happens in two stages:

```
 text (characters)            tokens                         parse tree
 ─────────────────  LEXER  ─────────────────────  PARSER  ─────────────────
 greet ali;          ───►   "greet"  IDENT(ali)  ";"  ───►      program
                                                                  │
                                                              statement
                                                            ┌─────┼─────┐
                                                          greet  who    ;
                                                                  │
                                                                 ali
```

1. The **lexer** (scanner) groups characters into **tokens**, like grouping letters into words. It also throws away spaces and comments.
2. The **parser** checks that the token sequence fits the grammar rules, and builds a **parse tree** that shows *which rule matched which part*.
3. If either stage gets stuck, it reports a **syntax error** at that line and column.

Our parser does exactly these two stages (see [../parser/parser.py](../parser/parser.py)).

## 1.5 BNF: the notation we write grammars in

**BNF** (Backus–Naur Form) is the standard way to write grammar rules. It was first used to define the language ALGOL 60.

| Notation | Meaning | Example |
|---|---|---|
| `<name>` | A non-terminal (a concept) | `<statement>` |
| `::=` | "is made of" | `<boolean> ::= "true" \| "false"` |
| `\|` | "or": another option | |
| `"word"` | A terminal: exactly this text | `"greet"`, `";"` |
| `IDENT` | A token class: *any* name, e.g. `ali`, `app`, `core_lib` | |
| `STRING` | A token class: text in quotes, e.g. `"main.cpp"` | |
| `INTEGER` | A token class: digits, e.g. `60` | |
| `ε` (epsilon) | "nothing": the empty option | |

## 1.6 Build a grammar in small steps

We will build a tiny language called **Greet**, step by step. Every grammar in this section was **tested with our own tools** (Lark, LALR(1), 0 conflicts).

### Step 1: one fixed sentence

We want to accept `greet ali;`.

```
<program> ::= "greet" IDENT ";"
```

| Input | Result | Why |
|---|---|---|
| `greet ali;` | ✅ | "greet", then a name, then ";" |
| `greet ali` | ❌ | the `";"` is missing |
| `hello ali;` | ❌ | only `"greet"` is allowed at the start |

**Lesson:** a rule is just "these pieces, in this order".

### Step 2: options with `|`

Now we also want `bye ali;`. We give the idea a name, `<statement>`, and list both options:

```
<program>   ::= <statement>
<statement> ::= "greet" IDENT ";"
              | "bye" IDENT ";"
```

**Lesson:** `|` means "or". Giving a concept its own name (`<statement>`) lets us reuse it.

### Step 3: many statements (repetition with recursion)

We want `greet ali; bye sara; greet umar;`, i.e. *any number* of statements. BNF has no "repeat" symbol, so we use **recursion**: a rule that refers to itself.

```
<program>   ::= <statement> <program>
              | ε
<statement> ::= "greet" IDENT ";"
              | "bye" IDENT ";"
```

Read it as: "a program is **one statement followed by a (shorter) program**, or **nothing**".

```
greet ali; bye sara;
└─statement─┘ └────── program ──────┘
              └─statement─┘ └program┘
                            = ε (nothing left)
```

**Lesson:** "zero or more X" is always written as `<xs> ::= <x> <xs> | ε`. Our BuildFlow grammar uses this shape in every `*-fields` rule.

### Step 4: lists with commas

We want `greet [ali, sara];`. This is a list: one or more names, **separated** by commas.

```
<statement> ::= "greet" <who> ";"
              | "bye" <who> ";"
<who>       ::= IDENT
              | "[" <idents> "]"
<idents>    ::= IDENT
              | IDENT "," <idents>
```

`<idents>` reads: "one name, **or** one name, a comma, then more names". That is why the comma must always be followed by another name:

| Input | Result | Why |
|---|---|---|
| `greet [ali, sara];` | ✅ | name, comma, name |
| `greet [ali,];` | ❌ | after `","` the rule needs another IDENT |

**Lesson:** "one or more X separated by commas" is written as `<xs> ::= X | X "," <xs>`. BuildFlow's `<idents>` and `<strings>` rules are exactly this.

### Step 5: named blocks with `{ }`

Finally, we want named groups: `group friends { greet ali; bye [sara, umar]; }`.

```
<program>    ::= <item> <program>
               | ε
<item>       ::= <statement>
               | <group>
<statement>  ::= "greet" <who> ";"
               | "bye" <who> ";"
<who>        ::= IDENT
               | "[" <idents> "]"
<idents>     ::= IDENT
               | IDENT "," <idents>
<group>      ::= "group" IDENT "{" <statements> "}"
<statements> ::= <statement> <statements>
               | ε
```

Tested results:

| Input | Result |
|---|---|
| `greet ali;` | ✅ |
| `greet ali; bye sara;` | ✅ |
| `greet [ali, sara];` | ✅ |
| `group friends { greet ali; bye [sara, umar]; }` | ✅ |
| *(empty file)* | ✅ (`<program> ::= ε`) |
| `greet ali` | ❌ missing `;` |
| `greet;` | ❌ missing name |
| `hello ali;` | ❌ unknown word |
| `greet [ali,];` | ❌ trailing comma |
| `group { greet ali; }` | ❌ the group has no name |
| `greet greet;` | ❌ `greet` is a keyword, not a name |

**You now know every technique used in the BuildFlow grammar.** BuildFlow is this same pattern made bigger:

| Greet (toy) | BuildFlow (real) |
|---|---|
| `group friends { ... }` | `target app : executable { ... }` |
| `<statements> ::= <statement> <statements> \| ε` | `<target-fields> ::= <target-field> <target-fields> \| ε` |
| `<idents> ::= IDENT \| IDENT "," <idents>` | the same rule, used in `depends [core, util]` |
| `"greet" <who> ";"` | `"depends" <ident-list> ";"` |

## 1.7 How the parser *proves* a text is valid (derivation and parse tree)

To prove `greet [ali, sara];` is valid, start from `<program>` and replace one concept at a time using the rules, until only the actual tokens are left. This is called a **derivation**:

```
<program>
⇒ <item> <program>                         using <program> ::= <item> <program>
⇒ <statement> <program>                    using <item> ::= <statement>
⇒ greet <who> ; <program>                  using <statement> ::= "greet" <who> ";"
⇒ greet [ <idents> ] ; <program>           using <who> ::= "[" <idents> "]"
⇒ greet [ ali , <idents> ] ; <program>     using <idents> ::= IDENT "," <idents>
⇒ greet [ ali , sara ] ; <program>         using <idents> ::= IDENT
⇒ greet [ ali , sara ] ;                   using <program> ::= ε
```

The text matches, so it is valid. The same steps drawn as a **parse tree** (this is the real tree Lark printed, with keywords hidden):

```
program
├── item
│   └── statement
│       └── who
│           └── idents
│               ├── ali
│               └── idents
│                   └── sara
└── program   (ε, empty)
```

If no sequence of replacements can produce the text, the text is **invalid**, and the parser reports where it got stuck.

## 1.8 Ambiguity: when a grammar is badly written

A grammar is **ambiguous** if one text can have **two different parse trees**. The classic example:

```
<e> ::= <e> "+" <e>
      | INTEGER
```

`1 + 2 + 3` can be read as `(1 + 2) + 3` **or** `1 + (2 + 3)`: two trees for one text. For addition the answer is the same, but for `-` it is not: `(5 - 2) - 1 = 2` while `5 - (2 - 1) = 4`. A parser must never have to guess.

**Fix:** rewrite the rule so only one reading is possible:

```
<e> ::= <e> "+" INTEGER
      | INTEGER
```

Now the right side of `+` can only be a single number, so `1 + 2 + 3` is always `(1 + 2) + 3`.

We tested both with our tool: the first gives a **shift/reduce conflict**; the fixed one gives **0 conflicts**. **The BuildFlow grammar has 0 conflicts**, so it is not ambiguous.

## 1.9 What "LR" and "LALR(1)" mean (in plain words)

Our parser, like Bison and Yacc, is an **LALR(1)** parser:

| Letter | Meaning |
|---|---|
| **L** | Reads the input **L**eft to right, one token at a time |
| **R** | Builds the tree bottom-up, which in theory is a **R**ightmost derivation done in reverse |
| **(1)** | Looks **1** token ahead before deciding what to do |
| **LA** | **L**ook-**A**head LR: a compact table version of LR, the kind Bison builds |

The parser uses a **stack** and two actions:
- **shift**: push the next token onto the stack;
- **reduce**: if the top of the stack matches the right side of a rule, replace it with the rule's name.

Trace for `greet ali;` with the Greet grammar (`$` means end of input):

| Stack | Remaining input | Action |
|---|---|---|
| *(empty)* | `greet ali ; $` | shift `greet` |
| `greet` | `ali ; $` | shift `ali` |
| `greet IDENT` | `; $` | reduce `<who> ::= IDENT` |
| `greet <who>` | `; $` | shift `;` |
| `greet <who> ;` | `$` | reduce `<statement> ::= "greet" <who> ";"` |
| `<statement>` | `$` | reduce `<item> ::= <statement>` |
| `<item>` | `$` | reduce `<program> ::= ε`, then `<program> ::= <item> <program>` |
| `<program>` | `$` | **accept** ✅ |

A **conflict** means that at some point the table cannot decide between two actions (shift or reduce, or two different reduces). "0 conflicts" means every decision is unique, which is exactly what we checked for BuildFlow.

## 1.10 Syntax vs semantics: what a grammar cannot do

| | Syntax (grammar) | Semantics (meaning) |
|---|---|---|
| Question | Is the text well-formed? | Does it make sense? |
| BuildFlow example | Does `depends` have a `[list]` of names? | Does target `core` actually exist? |
| Who checks it | The parser (our project) | A later checker (optional bonus, step 11) |

Some things are impossible for this kind of grammar (a *context-free* grammar), such as "every name used must be declared somewhere else". That is why compilers always have a semantic phase after parsing.

## 1.11 Glossary

| Term | Meaning |
|---|---|
| Token | The smallest meaningful unit: a keyword, a name, a symbol or a string |
| Lexer | Turns characters into tokens |
| Parser | Checks tokens against the grammar and builds a parse tree |
| Production / rule | One `<x> ::= ...` line |
| Derivation | A step-by-step proof that a text follows the rules |
| Parse tree | A picture of that derivation |
| ε | The empty option: "nothing here" |
| Recursion | A rule that uses itself; this is how BNF expresses repetition |
| BNF / EBNF | BNF is plain rules. EBNF adds shortcuts like `*` (zero or more), `+` (one or more) and `?` (optional). We use **strict BNF** only, so the grammar works in any tool |
| Ambiguous | One text has two parse trees (bad) |
| Conflict | The parser table cannot decide between two actions; a symptom of ambiguity or of a grammar the tool cannot handle |
| LALR(1) | The parsing method used by Bison, Yacc and our Lark parser |
| Reserved word | A keyword that cannot be used as a name (e.g. `target`, `run`) |

---

# Part 2: How we designed the BuildFlow grammar (the recipe)

These are the steps we followed. Use the same recipe for any DSL.

1. **Write example programs first, before any rules.** We wrote the demo project the way we *wished* it looked ([samples/demo.bflow](samples/demo.bflow)).
2. **Find the repeated pattern.** Every construct had the shape `keyword name { field value; ... }`.
3. **Name the concepts.** Each construct became a non-terminal: `<project-decl>`, `<target-decl>`, `<task-decl>` and so on.
4. **Decide the tokens.** Names (`IDENT`), file paths and commands (`STRING`), numbers (`INTEGER`), keywords and symbols.
5. **Write the rules top-down.** First `<program>`, then each declaration, then each field, then the shared pieces (lists, booleans).
6. **Make the values typed.** For example, `sources` takes a `<string-list>` and `depends` takes an `<ident-list>`, so the grammar itself catches mixed-up types.
7. **Test with valid and invalid examples**, and check for conflicts. We got 0 conflicts on the first try because every field starts with its own keyword.
8. **Review and freeze.** After the review we moved the target type into the header (`target app : executable`) so a missing type became a syntax error, and then froze the grammar (v1.0).

---

# Part 3: Construct by construct (Make, CMake, BuildFlow, grammar, explanation)

Each section follows the same order:
**① Make code → ② CMake code → ③ BuildFlow code → ④ BuildFlow grammar → ⑤ what it means → ⑥ which problem it fixes.**
All examples are taken from the complete sample project in Part 4.

## 3.0 The whole file

**① Make:** a Makefile is a flat list of variables and rules; nothing marks the "start" of a project.
**② CMake:** a list of commands, usually starting with `cmake_minimum_required(...)` and `project(...)`.
**③ BuildFlow:**
```
project demo { ... }
profile debug { ... }
target app : executable { ... }
task tests { ... }
workflow ci { ... }
guard release_gate { ... }
```
**④ Grammar:**
```
<program>   ::= <project-decl> <decl-list>
<decl-list> ::= <decl> <decl-list>
              | ε
<decl>      ::= <profile-decl> | <target-decl> | <task-decl> | <workflow-decl> | <guard-decl>
```
**⑤ Meaning:** a file starts with exactly one `project` block, followed by any number of other blocks in any order. This is the **Step 3** pattern (repetition) from Part 1. Every block has the same shape, `keyword name { field value; ... }`, which is the **Step 5** pattern.
**⑥ Fixes:** CM1 (several ways to do one thing) and CM5 (an imperative style). In the report this is the **orthogonality** argument (Sebesta): one form, used everywhere.

## 3.1 `project`: project metadata

**① Make:** has no concept of a project (at most a comment).
**② CMake:**
```cmake
cmake_minimum_required(VERSION 3.20)
project(demo VERSION 1.0 LANGUAGES CXX)
```
**③ BuildFlow:**
```
project demo {
    language "cpp";
    version  "1.0";
}
```
**④ Grammar:**
```
<project-decl>   ::= "project" IDENT "{" <project-fields> "}"
<project-fields> ::= <project-field> <project-fields>
                   | ε
<project-field>  ::= "language" STRING ";"
                   | "version" STRING ";"
                   | "description" STRING ";"
```
**⑤ Meaning:** the keyword `project`, a name, then zero or more fields inside `{ }`. Each field is a keyword, a string and `;`.
**⑥ Note:** in CMake, `VERSION` and `LANGUAGES` are keywords hidden inside one flat argument list, so you have to know which words are keywords. BuildFlow labels each value with a field name.

## 3.2 `profile`: debug and release settings

**① Make** (an ad-hoc variable plus a conditional; you choose it with `make BUILD=debug`):
```make
BUILD ?= release
ifeq ($(BUILD),debug)
  CXXFLAGS := -O0 -g -Wall -DDEBUG
else
  CXXFLAGS := -O2 -Wall -Werror -DNDEBUG
endif
```
**② CMake** (build types, with flags written as raw compiler strings):
```cmake
set(CMAKE_CXX_FLAGS_DEBUG   "-O0 -g -Wall -DDEBUG")
set(CMAKE_CXX_FLAGS_RELEASE "-O2 -Wall -Werror -DNDEBUG")
```
**③ BuildFlow:**
```
profile debug {
    optimize none;
    debug_info true;
    warnings all;
    defines ["DEBUG"];
}
profile release {
    optimize speed;
    debug_info false;
    warnings error;
    defines ["NDEBUG"];
}
```
**④ Grammar:**
```
<profile-decl>   ::= "profile" IDENT "{" <profile-fields> "}"
<profile-fields> ::= <profile-field> <profile-fields>
                   | ε
<profile-field>  ::= "optimize" <opt-level> ";"
                   | "debug_info" <boolean> ";"
                   | "warnings" <warning-level> ";"
                   | "flags" <string-list> ";"
                   | "defines" <string-list> ";"
                   | "description" STRING ";"
<opt-level>      ::= "none" | "speed" | "size"
<warning-level>  ::= "off" | "default" | "all" | "error"
```
**⑤ Meaning:** a named set of settings. `<opt-level>` and `<warning-level>` are **fixed word lists**, so `optimize fast;` is a syntax error because only `none`, `speed` and `size` exist. `flags [...]` remains as an escape hatch for compiler-specific options.
**⑥ Fixes:** MK5 and CM7. Profiles are part of the language, with checked values, instead of raw `-O2 -g` strings in variables.

## 3.3 `target`: something that produces a file

**① Make:**
```make
CORE_OBJS := src/core.o src/util.o

libcore.a: $(CORE_OBJS)
	ar rcs $@ $^

app: src/main.o libcore.a
	$(CXX) $(CXXFLAGS) $< -L. -lcore -o $@

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@
```
You must know that `$@` is the target, `$<` the first prerequisite and `$^` all prerequisites. Each recipe line **must** begin with a TAB.

**② CMake:**
```cmake
add_library(core STATIC src/core.cpp src/util.cpp)
target_include_directories(core PUBLIC include)
add_executable(app src/main.cpp)
target_link_libraries(app PRIVATE core)
```
This is clear, but one target is spread over several commands, each with its own name to remember.

**③ BuildFlow:**
```
target core : library {
    sources  ["src/core.cpp", "src/util.cpp"];
    includes ["include"];
}
target app : executable {
    sources ["src/main.cpp"];
    depends [core];
}
```
**④ Grammar:**
```
<target-decl>   ::= "target" IDENT ":" <target-type> "{" <target-fields> "}"
<target-type>   ::= "executable" | "library"
<target-fields> ::= <target-field> <target-fields>
                  | ε
<target-field>  ::= "sources" <string-list> ";"
                  | "depends" <ident-list> ";"
                  | "includes" <string-list> ";"
                  | "defines" <string-list> ";"
                  | "flags" <string-list> ";"
                  | "description" STRING ";"
```
**⑤ Meaning:** the **type is part of the header** (`: executable` or `: library`), so a target without a type cannot be written. File names are `STRING`s in a string list; dependencies are `IDENT`s (names of other targets) in a name list.

**Worked derivation** (the Part 1 method applied to real BuildFlow):
```
<target-decl>
⇒ target app : <target-type> { <target-fields> }
⇒ target app : executable { <target-fields> }                    <target-type> ::= "executable"
⇒ target app : executable { <target-field> <target-fields> }     repetition (Step 3)
⇒ target app : executable { sources <string-list> ; <target-fields> }
⇒ target app : executable { sources [ <strings> ] ; <target-fields> }
⇒ target app : executable { sources [ "main.cpp" ] ; <target-fields> }   <strings> ::= STRING
⇒ target app : executable { sources ["main.cpp"]; }               <target-fields> ::= ε
```

**⑥ Fixes:** MK1 (no tabs), MK2 (no `$@ $< $^`), MK4 and CM2 (typed values), and CM1 (one block instead of several commands).

## 3.4 `task`: an action, never a file

**① Make:**
```make
.PHONY: tests
tests: app
	./app --test
```
If you forget `.PHONY` and a file or folder named `tests` exists, Make thinks the job is already done and **silently does nothing**.

**② CMake:**
```cmake
add_custom_target(tests COMMAND app --test)
add_dependencies(tests app)
```
**③ BuildFlow:**
```
task tests {
    after [app];
    run "./app --test";
}
```
**④ Grammar:**
```
<task-decl>   ::= "task" IDENT "{" <task-fields> "}"
<task-fields> ::= <task-field> <task-fields>
                | ε
<task-field>  ::= "run" STRING ";"
                | "after" <ident-list> ";"
                | "timeout" INTEGER ";"
                | "retry" INTEGER ";"
                | "description" STRING ";"
```
**⑤ Meaning:** something you *do*. A task has **no type and no `sources`**, so it can never be mistaken for a file. `timeout` and `retry` must be numbers.
**⑥ Fixes:** MK3 (`.PHONY`) and X1 (tasks are first-class).

## 3.5 `workflow`: an ordered pipeline

**① Make** (make calling itself):
```make
ci:
	$(MAKE) BUILD=release app && $(MAKE) BUILD=release tests
```
**② CMake:** this **cannot be written in CMakeLists.txt**. It goes in a separate script ([samples/ci.sh](samples/ci.sh)) or a CI YAML file:
```sh
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target app
cmake --build build --target tests
```
**③ BuildFlow:**
```
workflow ci {
    profile release;
    steps [app, tests];
    on_failure stop;
}
```
**④ Grammar:**
```
<workflow-decl>   ::= "workflow" IDENT "{" <workflow-fields> "}"
<workflow-fields> ::= <workflow-field> <workflow-fields>
                    | ε
<workflow-field>  ::= "profile" IDENT ";"
                    | "steps" <ident-list> ";"
                    | "on_failure" <workflow-action> ";"
                    | "description" STRING ";"
<workflow-action> ::= "stop" | "continue"
```
**⑤ Meaning:** run these steps in this order, with this profile, and stop or continue when something fails. Note that `"profile"` is used both to start a declaration and as a field name here. The parser tells them apart by **where** it is (inside a workflow's `{ }`), and this causes no conflict.
**⑥ Fixes:** X1. **Honest note:** CMake 3.25+ has "workflow presets" in a separate JSON file (`CMakePresets.json`), so mention it if asked.

## 3.6 `guard`: a release precondition (kept small on purpose)

**① Make:**
```make
release: tests
	@echo "release allowed: tests passed"
```
**② CMake:**
```cmake
add_custom_target(release COMMAND ${CMAKE_COMMAND} -E echo "release allowed: tests passed")
add_dependencies(release tests)
```
**③ BuildFlow:**
```
guard release_gate {
    require [tests];
    on_failure block;
}
```
**④ Grammar:**
```
<guard-decl>   ::= "guard" IDENT "{" <guard-fields> "}"
<guard-fields> ::= <guard-field> <guard-fields>
                 | ε
<guard-field>  ::= "require" <ident-list> ";"
                 | "on_failure" <guard-action> ";"
                 | "description" STRING ";"
<guard-action> ::= "block" | "warn"
```
**⑤ Meaning:** "a release needs these tasks to pass; if they don't, block it (or just warn)". The same field name `on_failure` allows **different values** here than in a workflow, and `on_failure stop;` in a guard is rejected.
**⑥ Honest note:** Make and CMake can approximate this with dependencies. BuildFlow only makes the *intent* explicit and checks its form. We **do not claim** to enforce it at run time.

## 3.7 Shared pieces: lists and booleans

**① Make:** a list is just words separated by spaces: `SRCS = a.cpp b.cpp`.
**② CMake:** a list is **one string** with `;` inside: `"a.cpp;b.cpp"`, and quoting changes its meaning.
**③ BuildFlow:** `["a.cpp", "b.cpp"]` (file names) and `[core, util]` (target names).
**④ Grammar:**
```
<ident-list>  ::= "[" "]"
                | "[" <idents> "]"
<idents>      ::= IDENT
                | IDENT "," <idents>
<string-list> ::= "[" "]"
                | "[" <strings> "]"
<strings>     ::= STRING
                | STRING "," <strings>
<boolean>     ::= "true" | "false"
```
**⑤ Meaning:** this is the **Step 4** pattern from Part 1. A list is either empty `[]` or items separated by commas. Name lists and string lists are **different rules**, so `depends ["core"];` is rejected (`depends` needs names, not strings).
**⑥ Fixes:** CM2.

## 3.8 Lexical rules: how characters become tokens

| Token | Rule |
|---|---|
| `IDENT` | A letter or `_`, then letters, digits or `_`. Reserved words (`run`, `target` ...) are **not** names, but `runner` is fine |
| `STRING` | `"..."`, with `\"` and `\\` escapes allowed, on one line |
| `INTEGER` | Digits only |
| Comment | `//` to the end of the line; ignored |
| Whitespace | Spaces, **tabs** and newlines are all ignored, never significant (fixes MK1) |

---

# Part 4: One project in all three languages (measured)

**The project:** a static library `core` (2 sources, headers in `include/`) and an executable `app` that uses it. It has debug and release profiles, a `tests` task, a CI workflow (release build, then tests, stopping on failure) and a release guard (a release needs the tests to pass).

Full files: [samples/Makefile](samples/Makefile), [samples/CMakeLists.txt](samples/CMakeLists.txt) + [samples/ci.sh](samples/ci.sh), [samples/demo.bflow](samples/demo.bflow).

Counted by script; comments and blank lines are excluded. "Cryptic symbols" means Make's `$@ $< $^ $( := ?= +=`.

| Version | Code lines | Tokens | Cryptic symbols | Files needed |
|---|---|---|---|---|
| Make | 23 | 172 | 20 | 1 |
| CMake | 12 | 95 | 0 | 2 (+ `ci.sh`, 4 lines, 29 tokens for the workflow) |
| **BuildFlow** | 37 | 121 | 0 | 1 |

**How to read this honestly:**
- BuildFlow has the **most lines** because it puts one field per line, a style choice for readability. The same file could be written in fewer lines with exactly the same tokens.
- Tokens measure writing effort better than lines. BuildFlow needs **about 30% fewer tokens than Make** (121 vs 172) and about the **same as CMake plus its CI script** (121 vs 124).
- BuildFlow's real wins are **zero cryptic symbols**, **one file for everything**, and **mistakes caught as syntax errors** (see [03_test_cases_explained.md](03_test_cases_explained.md)).
- We **do not** claim BuildFlow is shorter than CMake, and Meson is shorter still for basic builds. Saying this openly makes the evaluation credible.

**Caveat:** Make, CMake and a compiler are not installed on our machines, so the Make and CMake samples were written from the official documentation and have **not been executed**. The BuildFlow sample **is** accepted by our parser.

---

# Part 5: Accepted vs rejected

The parser test suite has 4 valid and 15 invalid files, and **19/19 pass**. Each test, its error message, its fix and the Make/CMake comparison are in [03_test_cases_explained.md](03_test_cases_explained.md).

# Part 6: What the grammar deliberately does NOT check

These are semantic checks (§1.10), the optional bonus in step 11:
- `depends [ghost]` where no target `ghost` exists
- dependency cycles (`a` depends on `b`, `b` depends on `a`)
- the same field written twice in one block
- whether `steps [...]` refers to real targets or tasks, or `profile release;` to a real profile

# Part 7: Known limitations (and what to say in the viva)

| Limitation | What to say |
|---|---|
| **G1** No platform-specific settings (CMake `if(WIN32)`) | "Out of scope for v1.0. The planned extension is a `when windows { ... }` block inside a target, which fits the same block grammar." |
| **G2** No external libraries (CMake `find_package`) | "Future work: a `uses ["pthread", "fmt"];` field. That is one extra rule; package lookup itself is a runtime concern." |
| No variables or reuse | "Profiles cover the main reuse case (shared flags). Variables would bring back the string problems we criticise in CM2 and CM3." |
| No source globbing (`src/*.cpp`) | "Explicit file lists are deliberate. Even CMake's documentation advises against globbing for source files." |
| Longer than Meson for basic builds | "True. We trade a few tokens for typed, labelled fields and one consistent form." |
