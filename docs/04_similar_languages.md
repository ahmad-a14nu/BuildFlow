# Build Languages That Look Like BuildFlow

**Who should read this:** all group members, before the viva.
**Why this file exists:** BuildFlow's block style (`keyword name { field value; }`) looks a bit like JSON, and some existing build languages use a similar style. An examiner may know them, so we must know them too and explain honestly how BuildFlow differs.

All facts below were checked online on 27 Nov 2026 (sources at the end).

---

## First: what "JSON-like" means here

**JSON** is a **data format**: it only holds information, e.g. `{"name": "app", "files": ["main.cpp"]}`. It cannot calculate anything.

Some build tools describe a build in the same **block + key/value** style because it is easy to read. BuildFlow is one of them. These are the existing ones.

---

## 1. GN ("Generate Ninja"): the closest to BuildFlow

- **Who made it:** Google, to build **Chromium** (the engine behind Chrome and Edge), one of the largest C++ projects in the world.
- **What it does:** you write `BUILD.gn` files; GN reads them and **generates Ninja files**, and Ninja does the actual compiling. This is the same idea as CMake generating Makefiles.
- **Why it exists:** Chromium was too large and slow for its old build setup, so Google made a simpler, faster language.

Our running example in GN:
```
static_library("core") {
  sources = [ "src/core.cpp", "src/util.cpp" ]
}

executable("app") {
  sources = [ "src/main.cpp" ]
  deps = [ ":core" ]
}
```
The same in BuildFlow:
```
target core : library    { sources ["src/core.cpp", "src/util.cpp"]; }
target app  : executable { sources ["src/main.cpp"]; depends [core]; }
```
They look almost the same: a type, a name, then a `{ }` block of fields with lists.

**Difference:** GN is a real **programming language**, with variables, `if` conditions, functions and templates. It has no first-class tasks, workflows or profiles. BuildFlow is only a description, with no logic.

---

## 2. Qbs ("Qt Build Suite")

- **Who made it:** the Qt Company (makers of the Qt GUI framework).
- **Its look:** it borrows the syntax of **QML**, Qt's language for user interfaces.
- **Status:** the Qt Company officially **deprecated** it on 29 October 2018. It still exists and has documentation, but Qt no longer promotes it.

```
CppApplication {
    name: "app"
    files: ["src/main.cpp"]
    Depends { name: "core" }
}
```
**Difference:** it is very readable and block-based too, but property values can be **JavaScript** expressions, so it is not purely declarative.

---

## 3. Nix

- **What it is:** a **package manager** (it builds and installs software) with its own small functional language, used mostly on NixOS Linux.
- **Why it is on this list:** its main structure looks a lot like ours: `{ key = value; key = value; }`, with a `;` after every field.

```
stdenv.mkDerivation {
  pname = "app";
  version = "1.0";
  buildInputs = [ zlib openssl ];
}
```
**Difference:** Nix builds **whole packages** (download, configure, compile, install). It does not describe "compile these files into this library" the way Make, CMake and BuildFlow do.

---

## 4. Cargo.toml (Rust)

- **What it is:** the build file of **Rust** projects, written in **TOML**, a configuration format like JSON but cleaner.

```
[package]
name = "app"
version = "1.0.0"

[dependencies]
serde = "1.0"
```
**Difference:** Cargo uses **conventions** instead of a full description: it finds source files by itself in the `src/` folder, so you never list them. It only works for Rust.

---

## 5. CMakePresets.json

- **What it is:** an optional JSON file **beside** `CMakeLists.txt` that stores named configurations (debug, release) and, since CMake 3.25, workflows.
- **Why it matters to us:** it shows that CMake itself needed a separate JSON-style file for profiles and workflows. BuildFlow puts those **inside** the main build file.

---

## How BuildFlow compares

| | GN | Qbs | Nix | Cargo | **BuildFlow** |
|---|---|---|---|---|---|
| Block style `{ }` | yes | yes | yes | TOML tables | **yes** |
| Has logic (if, variables, functions) | yes | yes (JavaScript) | yes | no | **no: purely declarative** |
| Mistakes caught by the grammar itself | partly | partly | partly | partly | **yes: typed values** |
| Tasks and workflows built in | no | no | no | no | **yes** |
| Profiles (debug/release) in the same file | no | partly | no | yes (`[profile]`) | **yes** |

---

## What to say in the viva

**"Isn't BuildFlow just GN (or Qbs)?"**
> "The *look* is similar, and we say so in our literature review. GN and Qbs are programming languages: GN has variables, conditions and templates, and Qbs uses JavaScript. BuildFlow is purely declarative, its value types are checked by the grammar itself, the target type is mandatory, and profiles, tasks and workflows are first-class. Our contribution is that combination, not a new look."

**"Why not just use JSON?"**
> "JSON has no fixed vocabulary: any key is allowed, so a typo like `"sorces"` is not a syntax error. A JSON Schema could add checks, but then the rules live in a second file. In BuildFlow the grammar itself defines which fields exist and what type each one takes, so a typo or a wrong type is caught by the parser, with the line and column."

---

## Where this is in the report

Section 3 (Literature Review), paragraph **"Closest syntactic relatives: GN and Qbs"**, with references `gn` and `qbs` in `report/references.bib`.

---

## Sources

- GN: [reference](https://gn.googlesource.com/gn/+show/refs/heads/main/docs/reference.md) · [quick start](https://gn.googlesource.com/gn/+/main/docs/quick_start.md)
- Qbs: [tutorial (CppApplication)](https://doc.qt.io/qbs/tutorial-1.html) · [overview](https://doc.qt.io/qbs/overview.html) · [Qt Wiki: deprecation note](https://wiki.qt.io/Qbs-Example)
- Nix: [language constructs](https://nix.dev/manual/nix/2.24/language/syntax) · [Nixpkgs stdenv (buildInputs)](https://github.com/NixOS/nixpkgs/blob/master/doc/stdenv/stdenv.chapter.md)
- Cargo: [manifest format](https://doc.rust-lang.org/cargo/reference/manifest.html)
- CMake presets: [cmake-presets(7)](https://cmake.org/cmake/help/v4.0/manual/cmake-presets.7.html) · [CMake 3.25 release notes](https://cmake.org/cmake/help/v4.0/release/3.25.html)
