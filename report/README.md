# BuildFlow Report (LaTeX)

## Structure

```
report/
  main.tex                 wiring only: preamble, title page, sections, bibliography
  preamble.tex             packages, macros (\BF, \code), listing styles (BuildFlow, BNF, GMake, CMake)
  titlepage.tex            team names and roll numbers, instructor
  sections/
    01_introduction.tex
    02_domain_overview.tex          concepts, stakeholders, dependency-graph figure
    03_literature_review.tex        DSLs, Make, CMake, Meson, Bazel, Gradle, Ninja, problem table
    04_proposed_language.tex        section 4 heading; inputs the five parts below
    04_proposed/a_features.tex      4.1 language features (syntax and semantics issues)
    04_proposed/b_bnf.tex           4.2 BNF (included verbatim from code/buildflow.bnf)
    04_proposed/c_examples.tex      4.3 usage examples
    04_proposed/d_parser.tex        4.4 parser implementation and real test output
    04_proposed/e_evaluation.tex    4.5 readability and writability evaluation
    05_conclusion.tex
  references.bib           section 6: real, checkable sources only (IEEEtran style)
  code/                    GENERATED, never edit by hand (see below)
  sync_code.py             regenerates code/
```

The six required sections are 1 Introduction, 2 Domain Overview, 3 Literature Review, 4 Proposed Language (features, BNF, examples), 5 Conclusion and 6 References.

## The `code/` folder is generated

`code/` holds the BNF, the sample files and **real parser output**. Refresh it after any change to the grammar, the samples or the tests:

```powershell
cd report
..\.venv\Scripts\python.exe sync_code.py
```

The script also reruns the full test suite (and exits with an error if any test fails), then rebuilds `../report_overleaf.zip` with forward-slash paths, ready to upload.

## Compile on Overleaf (recommended)

1. Upload `report_overleaf.zip` from the project root: Overleaf → **New Project** → **Upload Project**.
2. Menu → Settings: **Compiler = pdfLaTeX**, **Main document = main.tex**.
3. Click **Recompile**. Overleaf runs BibTeX automatically.

## Compile locally (if TeX Live or MiKTeX is installed)

```
pdflatex main
bibtex main
pdflatex main
pdflatex main
```
